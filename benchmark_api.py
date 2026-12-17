"""Read-only materialized benchmark and prospective scorecard."""
import time,csv,io,json
from functools import lru_cache
from fastapi import APIRouter,HTTPException
from fastapi.responses import FileResponse,Response
from db import connect
router=APIRouter()
@router.get('/baseline-vs-vegas')
def study_page():
    return FileResponse('dist/index.html',headers={'Cache-Control':'no-cache'})
@lru_cache(maxsize=1)
def payload(minute):
    with connect() as db:
        row=db.execute("select report,created from benchmark_runs order by created desc limit 1").fetchone()
        if not row:raise HTTPException(503,'Benchmark pending')
        d,date=row
        d['computed']=date.isoformat()
        d['prospective']=[]
        for day,captured,cut,v,games,rows,market,avail,k in db.execute("""select d.day,captured,cutoff,d.version,games,data->'rows',market,availability->>'at',
        array(select checkpoint from prospective_checkpoints c where c.day=d.day and c.version=d.version and c.season=d.season)
        from prospective_daily d where d.season=2027 order by day desc"""):
            market=market or []
            books=[]
            for book in market:
                prices=book['prices']
                if set(prices)!=set(d['teams']):continue
                raw={t:100/(100+a) if a>0 else -a/(100-a) for t,a in prices.items()}
                books.append({t:p/sum(raw.values()) for t,p in raw.items()})
            p={r['team']:r['title'] for r in rows}
            consensus={t:sum(q[t] for q in books)/len(books) for t in p} if books else {}
            d['prospective'].append(dict(day=str(day),captured=captured.isoformat(),cut=cut,version=v,games=games,checkpoints=k,availability=avail,books=len(books),p=p,market=consensus,gaps={t:p[t]-consensus[t] for t in consensus}))
        return d
@router.get('/api/benchmark')
def benchmark():
    return payload(int(time.time()/60))
@router.get('/api/benchmark.csv')
def export():
    return Response(csv_bytes(benchmark()['id']),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="baseline-vegas.csv"'})
@lru_cache(maxsize=1)
def csv_bytes(run_id):
    with connect() as db:
        d=db.execute('select report from benchmark_runs where id=%s',(run_id,)).fetchone()[0]
    buffer=io.StringIO()
    w=csv.writer(buffer)
    w.writerow(['run','season_end','stage','game_cutoff','games','team','gp','champion','model','title','rank_mid','champion_probability','champion_rank','brier','log_loss','grade','matched_cutoff','source'])
    for r in d['rows']:
        for model,stats in r['models'].items():
            probs=stats['p']
            for i,t in enumerate(d['teams']):
                p=probs[i]
                rank=sum(x>p for x in probs)+(1+probs.count(p))/2
                w.writerow([d['id'],r['year'],r['stage'],r['cut'],r['games'],t,r['gp'][i],int(i==r['winner']),model,p,rank,stats['prob'],stats['rank'],stats['brier'],stats['loss'],r['grade'],r.get('aligned',r['cut']),r.get('source','')])
    return buffer.getvalue().encode()
