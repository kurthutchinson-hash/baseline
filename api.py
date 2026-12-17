import time, os, json, ipaddress
from functools import lru_cache
from collections import deque, defaultdict
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.gzip import GZipMiddleware
from db import connect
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
@app.get('/api/status')
def status():
    with connect() as db:
        r=db.execute('select cut,version,created from forecasts order by cut desc,created desc limit 1').fetchone()
        return dict(season='2026–27',forecast=r,jobs=db.execute('select * from jobs order by name').fetchall(),feeds=db.execute('select source,count(*),max(captured) from feeds group by source').fetchall())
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
