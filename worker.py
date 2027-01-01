from pathlib import Path
import csv,hashlib,json,os,shutil,subprocess,sys,tempfile,traceback
from datetime import datetime,timedelta,timezone
import daily
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
from cms import ingest as cms_ingest
from psycopg.types.json import Jsonb
from db import connect
from feed import scores, injuries, transactions, rosters
root=Path('/models')
def initialize():
    with connect() as db:
        db.execute(Path('schema.sql').read_text())
        for f in Path('engine/data').iterdir():
            raw=f.read_bytes()
            db.execute('insert into inputs values(%s,%s,%s) on conflict do nothing',(f.name,hashlib.sha256(raw).hexdigest(),raw))

def publish(test=False):
    with tempfile.TemporaryDirectory(dir=root) as td:
        path=Path(td)
        shutil.copytree('engine',path/'engine')
        shutil.copy('publish.py',path)
        shutil.copy('update.py',path)
        env=dict(os.environ,PYTHONPATH='/app')
        def run(*a): subprocess.run([sys.executable,*a],cwd=path,env=env,check=True,timeout=1800)
        run('update.py')
        if test or not (root/'checkpoints.json').exists():
            run('engine/checkpoints.py')
            os.replace(path/'engine/results/checkpoints.json',root/'checkpoints.json')
        run('engine/run.py',*(['--test'] if test else []))
        run('publish.py')
        d=json.loads((path/'result.json').read_text())
        if not test:daily.require_cut(d['last'])
        d['checkpoints']=json.loads((root/'checkpoints.json').read_text())
        target=root/str(d['last'])
        target.mkdir(exist_ok=True)
        for name in ['result.json','engine/results/coefficients.csv','engine/results/metrics.json','engine/data/games.csv.gz','engine/data/players.csv.gz']:
            os.replace(path/name,target/Path(name).name)
        with connect() as db:
            db.execute('insert into forecasts(cut,version,payload) values(%s,%s,%s) on conflict(cut,version) do update set payload=excluded.payload,created=now()',(d['last'],d['version'],Jsonb(d)))
            db.execute("insert into odds values('DraftKings','2026-12-15T15:02:00Z',20261214,%s) on conflict do nothing",(Jsonb({r['team']:r['american'] for r in d['rows']}),))

def odds():
    for f in root.glob('*.csv'):
        rows=list(csv.DictReader(f.open()))
        book,stamp,cut=map(rows[0].get,['book','observed','cut'])
        assert all((r['book'],r['observed'],r['cut'])==(book,stamp,cut) for r in rows)
        assert book in ('DraftKings','FanDuel','BetMGM','Caesars','The Odds API')
        assert datetime.fromisoformat(stamp).tzinfo
        board={r['team']:int(r['american']) for r in rows}
        assert len(rows)==30 and all(100<=abs(v)<=10000000 for v in board.values())
        with connect() as db:
            data=db.execute('select payload from forecasts where cut=%s order by created desc limit 1',(int(cut),)).fetchone()
            assert data and set(data[0]['teams'])==set(board)
            db.execute('insert into odds values(%s,%s,%s,%s) on conflict do nothing',(book,stamp,int(cut),Jsonb(board)))
        f.rename(f.with_suffix('.processed'))

delays=daily.delays
def job(name,fn,attempt=0):
    state='ok'
    try:
        if fn()=='closed':state='closed'
    except Exception as e:
        traceback.print_exc()
        state=f'failed: {type(e).__name__} {min(attempt+1,len(delays))}'
    print(json.dumps(dict(job=name,state=state)))
    with connect() as db:
        db.execute("""insert into jobs(name,state,succeeded) values(%s,%s,case when %s then now() end)
        on conflict(name) do update set state=excluded.state,attempted=now(),succeeded=coalesce(excluded.succeeded,jobs.succeeded)""",(name,state,state=='ok'))

def retry_due(state,attempted,now):
    if not state.startswith('failed'):return False
    n=int(state.split()[-1]) if state.split()[-1].isdigit() else 1
    return now-attempted>=timedelta(minutes=delays[min(n,len(delays))-1])

def recover():
    now=datetime.now(daily.CT)
    with connect() as db:
        jobs={name:(at,ok,state) for name,at,ok,state in db.execute('select * from jobs')}
    midnight=now.replace(hour=0,minute=0,second=0,microsecond=0)
    for name,fn,slots in [('scores',scores,[240]),('forecast',publish,[300]),('vegas',daily.vegas,[310,670,910]),('shooting',daily.shooting,[320])]:
        due=max((midnight+timedelta(minutes=m) for m in slots if m<=now.hour*60+now.minute),default=None)
        if not due:continue
        at,ok,state=jobs.get(name,(None,None,''))
        if not at or at<due:job(name,fn)
        elif retry_due(state,at,now):
            job(name,fn,int(state.split()[-1]) if state.split()[-1].isdigit() else 1)

def pulse(): (root/'pulse').touch()
if __name__=='__main__':
    initialize()
    try:print('cms ingested articles:',cms_ingest())
    except Exception as e:print('cms ingest failed:',e)
    pulse()
    with connect() as db: fresh=not db.execute('select 1 from forecasts').fetchone()
    if fresh:job('validation',lambda:publish(True))
    s=BlockingScheduler(timezone='America/Chicago',executors={'default':ThreadPoolExecutor(1),'heartbeat':ThreadPoolExecutor(1)})
    s.add_job(pulse,'interval',seconds=60,executor='heartbeat')
    s.add_job(recover,'interval',minutes=1,id='daily-refresh',next_run_time=datetime.now(timezone.utc),misfire_grace_time=3600)
    for name,fn,t in [('odds',odds,dict(hour='*/6')),('validation',lambda:publish(True),dict(day_of_week='sun',hour=3)),('injuries',injuries,dict(hour='*/2',minute=10)),('rosters',rosters,dict(hour=4,minute=30)),('transactions',transactions,dict(hour=4,minute=20)),('cms',cms_ingest,dict(minutes=30))]:
        s.add_job(job,'cron',args=[name,fn],id=name,misfire_grace_time=3600,**t)
    print([(x.id,str(x.trigger)) for x in s.get_jobs()])
    if fresh:job('scores',scores)
    s.start()
