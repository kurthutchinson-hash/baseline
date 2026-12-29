import time, os, json, ipaddress
from functools import lru_cache
from collections import deque, defaultdict
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.gzip import GZipMiddleware
from db import connect
import daily
from datetime import datetime,timedelta
from fastapi.responses import FileResponse,Response
app=FastAPI(openapi_url=None,docs_url=None,redoc_url=None)
app.add_middleware(GZipMiddleware, minimum_size=1024)
hits=defaultdict(deque)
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
    res=await call_next(req)
    res.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Content-Security-Policy':"default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'"})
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
app.mount('/',StaticFiles(directory='dist',html=True))
