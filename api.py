import time, os, json, re, ipaddress
from functools import lru_cache
from collections import deque, defaultdict
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.gzip import GZipMiddleware
from db import connect
import daily
from datetime import datetime,timedelta
from fastapi.responses import FileResponse,Response,RedirectResponse
app=FastAPI(openapi_url=None,docs_url=None,redoc_url=None)
app.add_middleware(GZipMiddleware, minimum_size=1024)
hits=defaultdict(deque)
GT=['https://www.googletagmanager.com','https://www.google-analytics.com','https://*.googletagmanager.com','https://*.google-analytics.com','https://*.analytics.google.com']
ADS=['https://pagead2.googlesyndication.com','https://adservice.google.com','https://tpc.googlesyndication.com','https://*.googlesyndication.com','https://googleads.g.doubleclick.net','https://ade.googlesyndication.com','https://td.doubleclick.net']
def env(b):return os.getenv(b,'false').lower()=='true'
SITE=os.getenv('PUBLIC_SITE_URL','').rstrip('/')
CANON_HOST=os.getenv('CANONICAL_HOST','')
OLD_HOSTS=[x.strip().lower() for x in os.getenv('OLD_HOSTS','baseline.qsaf.net').split(',') if x.strip()]
PUB_ID=os.getenv('ADSENSE_PUBLISHER_ID','').strip()
PUB_OK=bool(re.fullmatch(r'pub-\d{6,20}',PUB_ID))
ADS_ON=env('ADSENSE_ENABLED') and PUB_OK
GA_ID=os.getenv('GA4_MEASUREMENT_ID','').strip()
GA_ON=env('GA4_ENABLED') and bool(re.fullmatch(r'[A-Za-z0-9-]{6,32}',GA_ID))
def sec():
    scr=["'self'"];con=["'self'"];img=["'self'","data:"];frm=[]
    if GA_ON:scr+=GT;con+=GT;img+=GT
    if ADS_ON:scr+=ADS;con+=ADS;img+=ADS;frm+=ADS
    return '; '.join(["default-src 'self'","script-src "+" ".join(scr),"style-src 'self' 'unsafe-inline'","img-src "+" ".join(img),"connect-src "+" ".join(con),"frame-src "+" ".join(frm or ["'none'"]),"frame-ancestors 'none'","base-uri 'none'","object-src 'none'"])
@app.middleware("http")
async def guard(req:Request,call_next):
    peer=req.client.host
    if peer in os.getenv('TRUSTED_PROXY','').split(','):
        try:
            peer=str(ipaddress.ip_address(req.headers.get('x-forwarded-for',peer).split(',')[-1].strip()))
        except ValueError:
            return JSONResponse({},400)
        if req.headers.get('x-forwarded-host')=='baseline.qsaf.net':
            req.scope['headers']=[(k,v) for k,v in req.scope['headers'] if k!=b'host']+[(b'host',b'baseline.qsaf.net')]
        if req.headers.get('x-forwarded-proto') in ('https','http'):
            req.scope['scheme']=req.headers['x-forwarded-proto']
    if req.url.path.startswith('/api/') and req.url.path!='/api/health':
        now=time.monotonic()
        if len(hits)>10000:
            for k in list(hits):
                if hits[k][-1]<now-60: del hits[k]
        q=hits[peer]
        while q and q[0]<now-60:q.popleft()
        if len(q)>=90:return JSONResponse({'error':'rate limit'},429)
        q.append(now)
    host=(req.headers.get('x-forwarded-host') or req.headers.get('host','')).split(':')[0].strip().lower()
    if env('REDIRECT_OLD_HOST') and SITE and host in OLD_HOSTS and not req.url.path.startswith(('/api/','/eff/')):
        r=RedirectResponse(SITE+req.url.path+(('?'+req.url.query) if req.url.query else ''),301)
        print(json.dumps(dict(path=req.url.path[:150],status=301)))
        return r
    res=await call_next(req)
    res.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Content-Security-Policy':sec()})
    print(json.dumps(dict(path=req.url.path[:150],status=res.status_code)))
    return res
@app.get('/health')
def health():return {'status':'ok'}
@app.get('/api/health')
def ready():
    with connect() as db:
        if not db.execute('select 1 from forecasts limit 1').fetchone():return JSONResponse({'status':'initializing'},503)
    return health()
def warnings(now,expected,cut,created,shot,board,checked):
    messages=[]
    late=now.hour>=6
    if late and cut<expected or now-created>timedelta(hours=26):
        messages.append('Forecast is stale. Showing the last published results.')
    if not shot or shot[0]<cut or late and shot[0]<expected or not checked or now-checked>timedelta(hours=26):
        messages.append('Shooting data is stale. Showing the last published snapshot.')
    if shot and shot[3]:
        messages.append(f'Play-by-play is incomplete for {shot[3]} team box scores. Shot location and possession metrics exclude those rows.')
    if not board or board[0]<cut or late and board[0]<expected or now-board[1]>timedelta(hours=18):
        messages.append('Vegas odds are stale or unavailable. Check the board date before comparing prices.')
    return messages

def freshness(db,cut,created):
    shot=db.execute("""select left(ref,8)::int,captured,ref,(payload->'live'->>'missingPbp')::int
        from feeds where source='efficiency' order by ref desc limit 1""").fetchone()
    board=db.execute('select cut,observed from odds where book=%s order by observed desc limit 1',(daily.BOOK,)).fetchone()
    jobs={n:(at,ok,state) for n,at,ok,state in db.execute('select * from jobs')}
    expected=daily.expected_cut()
    now=datetime.now(daily.CT)
    messages=warnings(now,expected,cut,created,shot,board,jobs.get('shooting',(None,None))[0])
    for name,(at,ok,state) in jobs.items():
        if not state.startswith('failed'):continue
        if name in ('scores','forecast','shooting','vegas'):
            n=int(state.split()[-1]) if state.split()[-1].isdigit() else 1
            delay=daily.delays[min(n,len(daily.delays))-1]
            messages.append(f'{name.capitalize()} refresh pending. Automatic retry scheduled {delay} min after the last attempt.')
        else:messages.append(f'{name.capitalize()} refresh failed. Showing the last available data.')
    return dict(expected=expected,warnings=messages,
        shooting=dict(cut=shot[0],updated=shot[1],revision=shot[2],missingPbp=shot[3]) if shot else None,
        vegas=dict(cut=board[0],updated=board[1],book=daily.BOOK) if board else None)

def snapshot(key):
    def read(revision:str=''):
        with connect() as db:
            row=db.execute("""select (payload -> %s::text)::text from feeds
                where source='efficiency' and (%s::text='' or ref=%s) order by ref desc limit 1""",(key,revision,revision)).fetchone()
        if row:return Response(row[0],media_type='application/json',headers={'Cache-Control':'no-cache'})
        if revision:return JSONResponse({},404)
        return FileResponse('dist/eff/'+key+'.json',headers={'Cache-Control':'no-cache'})
    return read
for key in ['live','2027','players-2027']:
    app.add_api_route('/eff/'+key+'.json',snapshot(key),methods=['GET'])

@app.get('/api/status')
def status():
    with connect() as db:
        r=db.execute('select cut,version,created from forecasts order by cut desc,created desc limit 1').fetchone()
        return dict(season='2026–27',forecast=r,freshness=freshness(db,r[0],r[2]) if r else None,jobs=db.execute('select * from jobs order by name').fetchall(),feeds=db.execute('select source,count(*),max(captured) from feeds group by source').fetchall())
@app.get('/api/forecast')
def data():
    return cached(int(time.time()//60))
@lru_cache(maxsize=1)
def cached(minute):
    with connect() as db:
        row=db.execute('select payload,created from forecasts order by cut desc,created desc limit 1').fetchone()
        if not row:return JSONResponse({},503)
        d,created=row
        d['generated']=created
        d['freshness']=freshness(db,d['last'],created)
        d['failures']=[x[0] for x in db.execute("select name from jobs where state like 'failed%'")]
        d['refresh']=db.execute("select succeeded from jobs where name='scores'").fetchone()
        d['recentShots']=db.execute("""with shots as (
            select ref, t.key team,p->>'name' player,p->>'espn' pid,
              (p->'fg'->>0)::int fm,(p->'fg'->>1)::int fa,(p->>'m')::int m,(p->>'a')::int a,
              (p->'ft'->>0)::int tm,(p->'ft'->>1)::int ta
            from feeds cross join lateral jsonb_each(case when source='ESPN' then payload else '{}'::jsonb end) g
            cross join lateral jsonb_each(g.value) t cross join lateral jsonb_array_elements(t.value->'players') p
            where source='ESPN' and ref<=%s
        ) select team,player,count(*),sum(fm),sum(fa),sum(m),sum(a),sum(tm),sum(ta)
          from shots group by team,pid,player order by sum(fa) desc""",(str(d['last']),)).fetchall()
        d['history']=db.execute("select cut,jsonb_object_agg(r->>'team',r->'title') from forecasts, lateral jsonb_array_elements(payload->'rows') r where version=%s group by cut order by cut",(d['version'],)).fetchall()
        d['boards']=db.execute("""select o.book,o.observed,o.cut,o.board,
          (select jsonb_object_agg(r->>'team',r->'title') from jsonb_array_elements(f.payload->'rows') r)
          from odds o left join forecasts f on f.cut=o.cut and f.version=%s
          where f.cut is not null or o.cut=20261214 order by observed desc limit 60""",(d['version'],)).fetchall()
        for source in ('rosters','transactions','injuries'):
            d[source]=db.execute('select captured,payload from feeds where source=%s order by captured desc limit 1',(source,)).fetchone()
        return d
from benchmark_api import router
app.include_router(router)
TEAMS={}
TSLUG={}
try:
    TEAMS=json.load(open('teams.json'))
    TSLUG={re.sub(r'-+','-',re.sub(r'[^a-z0-9]+','-',x['name'].lower())).strip('-'):k for k,x in TEAMS.items()}
except Exception:pass
def q(s):return (s or '').replace('&','&amp;').replace('"','&quot;').replace('<','&lt;')
def base_url(req):return SITE or ('https://'+CANON_HOST if CANON_HOST else 'https://'+(req.headers.get('x-forwarded-host') or req.headers.get('host','')).split(':')[0].strip().lower())
def head(req,path):
    h=['<link rel="canonical" href="%s%s">'%(base_url(req),path)]
    gsv=os.getenv('GOOGLE_SITE_VERIFICATION','').strip()
    if gsv:h.append('<meta name="google-site-verification" content="%s">'%gsv)
    if PUB_OK and env('ADSENSE_VERIFICATION_ENABLED'):h.append('<meta name="google-adsense-account" content="ca-%s">'%PUB_ID)
    if GA_ON:h.append('<script src="/consent.js"></script><script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script><script src="/gtag.js"></script>'%GA_ID)
    if ADS_ON and env('ADSENSE_AUTO_ADS_ENABLED'):h.append('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-%s" crossorigin="anonymous"></script>'%PUB_ID)
    if path.startswith('/analysis/'):
        try:
            with connect() as db:
                a=db.execute("""select title,meta_description,coalesce(published_at,now()),author from articles
                    where slug=%s and (state='published' or (state='scheduled' and publish_at<=now()))""",(path.split('/')[-1],)).fetchone()
            if a:
                h+=['<meta property="og:type" content="article">','<meta property="og:title" content="%s">'%q(a[0]),
                    '<meta property="og:description" content="%s">'%q(a[1] or a[0]),
                    '<script type="application/ld+json">%s</script>'%json.dumps({"@context":"https://schema.org","@type":"Article","headline":a[0],"description":a[1] or a[0],"author":{"@type":"Organization","name":a[3]},"datePublished":str(a[2]),"publisher":{"@type":"Organization","name":"Last Word Hoops","url":base_url(req)},"mainEntityOfPage":base_url(req)+path},ensure_ascii=False)]
        except Exception:pass
    elif path.startswith('/teams/') and len(path)>7:
        abbr=TSLUG.get(path.split('/')[-1])
        if abbr:
            n=TEAMS[abbr]['name']
            h+=['<meta property="og:title" content="%s — team outlook — Last Word Hoops">'%q(n),
                '<meta property="og:description" content="Baseline model projections, probability lines and efficiency profile for the %s."%q(n)',
                '<script type="application/ld+json">%s</script>'%json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":base_url(req)+"/"},{"@type":"ListItem","position":2,"name":"Teams","item":base_url(req)+"/teams"},{"@type":"ListItem","position":3,"name":n,"item":base_url(req)+path}]},ensure_ascii=False),
                '<script type="application/ld+json">%s</script>'%json.dumps({"@context":"https://schema.org","@type":"SportsTeam","name":n,"sport":"Basketball","url":base_url(req)+path},ensure_ascii=False)]
    return ''.join(h)
def page(req,path):
    html=open('dist/index.html',encoding='utf-8').read()
    return Response(html.replace('</head>',head(req,path)+'</head>',1),media_type='text/html',headers={'Cache-Control':'no-cache'})
@app.get('/robots.txt')
def robots():
    lines=['User-agent: *','Disallow: /api/','Disallow: /eff/']
    if SITE or CANON_HOST:lines.append('Sitemap: %s/sitemap.xml'%(SITE or 'https://'+CANON_HOST))
    return Response('\n'.join(lines)+'\n',media_type='text/plain')
@app.get('/ads.txt')
def adstxt():
    if not PUB_OK:return Response('not configured\n',404,media_type='text/plain')
    return Response('google.com, %s, DIRECT, f08c47fec0942fa0\n'%PUB_ID,media_type='text/plain')
@app.get('/sitemap.xml')
def sitemap():
    if not SITE and not CANON_HOST:return JSONResponse({'error':'set PUBLIC_SITE_URL or CANONICAL_HOST'},503)
    urls=['/','/baseline-vs-vegas','/teams']+['/teams/'+s for s in sorted(TSLUG)]
    try:
        with connect() as db:
            arts=[(r[0],r[1]) for r in db.execute("select slug,type from articles where state='published' and coalesce(published_at,now())<=now() order by published_at desc limit 10000")]
        if any(t=='article' for s,t in arts):urls.insert(1,'/analysis')
        urls+=['/'+s for s,t in arts]
    except Exception:pass
    body='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>%s%s</loc></url>'%(SITE or 'https://'+CANON_HOST,u) for u in urls)+'</urlset>'
    return Response(body,media_type='application/xml')
@app.get('/consent.js')
def consent():
    if not GA_ON:return Response('',404,media_type='application/javascript')
    js="window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('consent','default',{'ad_storage':'denied','ad_user_data':'denied','ad_personalization':'denied','analytics_storage':'denied','wait_for_update':500});"
    if env('CONSENT_GRANTED_DEFAULTS'):js+="gtag('consent','update',{'ad_storage':'granted','ad_user_data':'granted','ad_personalization':'granted','analytics_storage':'granted'});"
    return Response(js,media_type='application/javascript',headers={'Cache-Control':'no-cache'})
@app.get('/gtag.js')
def gtag():
    if not GA_ON:return Response('',404,media_type='application/javascript')
    return Response("if(window.dataLayer){gtag('js',new Date());gtag('config','%s',{'send_page_view':true})}"%GA_ID,media_type='application/javascript',headers={'Cache-Control':'no-cache'})
@app.get('/api/config')
def config():
    return {'adsense':{'enabled':ADS_ON,'client':'ca-'+PUB_ID if ADS_ON else '',
        'slots':dict(home=os.getenv('ADSENSE_HOME_SLOT',''),article=os.getenv('ADSENSE_ARTICLE_SLOT',''),
        sidebar=os.getenv('ADSENSE_SIDEBAR_SLOT',''),team=os.getenv('ADSENSE_TEAM_SLOT',''),
        footer=os.getenv('ADSENSE_FOOTER_SLOT',''))},
        'ga4':GA_ON,'newsletter':env('NEWSLETTER_ENABLED')}
@app.get('/api/articles')
def articles():
    try:
        with connect() as db:
            rows=db.execute("""select slug,title,dek,category,tags,author,
                coalesce(published_at,publish_at),meta_description,featured_image
                from articles where state='published'
                or (state='scheduled' and publish_at<=now())
                order by coalesce(published_at,publish_at) desc nulls last limit 60""").fetchall()
    except Exception:rows=[]
    return [dict(zip(('slug','title','dek','category','tags','author','published_at','meta_description','featured_image'),r)) for r in rows]
@app.get('/api/article/{slug}')
def article(slug:str):
    if not re.fullmatch(r'[a-z0-9-]{3,80}',slug):return JSONResponse({'error':'not found'},404)
    r=None
    try:
        with connect() as db:
            r=db.execute("""select slug,title,dek,body,category,tags,author,
                coalesce(published_at,publish_at),updated_at,featured_image,meta_description
                from articles where slug=%s and (state='published'
                or (state='scheduled' and publish_at<=now()))""",(slug,)).fetchone()
    except Exception:pass
    if not r:return JSONResponse({'error':'not found'},404)
    return dict(zip(('slug','title','dek','body','category','tags','author','published_at','updated_at','featured_image','meta_description'),r))
@app.get('/{path:path}')
def spa(req:Request,path:str):
    if path.startswith('api/'):return JSONResponse({'error':'not found'},404)
    f=os.path.normpath(os.path.join('dist',path))
    if os.path.isfile(f):return FileResponse(f,headers={'Cache-Control':'public,max-age=31536000,immutable' if path.startswith('assets/') else 'no-cache'})
    if '.' in os.path.basename(path):return Response('Not found',404)
    return page(req,'/'+path)
