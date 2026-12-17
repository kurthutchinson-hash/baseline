import sys
sys.path.append('/app')
from db import connect
from report import *
from psycopg.types.json import Jsonb
def publish():
 result,odds=build()
 digest=hashlib.sha256(json.dumps(result,sort_keys=True,allow_nan=False).encode()).hexdigest()
 rid=version+'-'+digest[:14]
 result['id']=rid
 files=sorted(root.glob('*.json'))
 with connect() as db:
    if db.execute('select 1 from benchmark_runs where id=%s',(rid,)).fetchone():print('Already stored',rid);return
    assert len(result['rows'])==220
    db.execute('insert into benchmark_runs(id,model_version,input_hash,trials,provenance,report) values(%s,%s,%s,%s,%s,%s)',(rid,version,result['source'],50000,Jsonb(dict(teams=teams,inputs=load(D/'sources.json'),markets=result['boards'])),Jsonb(result)))
    with db.cursor() as cur:
        cur.executemany('insert into historical_market_odds values('+','.join(['%s']*17)+')',[[rid,*r] for r in odds])
        cur.executemany('insert into historical_actual_outcomes values(%s,%s,%s)',[(rid,o['year'],Jsonb(o)) for o in result['actual']])
        n=0
        for file in files:
            if file.name.count('-')!=1:continue
            snap=load(file)
            db.execute('insert into evaluation_checkpoints values(%s,%s,%s,%s,%s)',(rid,snap['year'],snap['stage'],iso(snap['cut']),Jsonb(snap)))
            values=[]
            for m in 'ABCDEFGH':
                v=predictions(snap['year'],snap['stage'],m)
                assert v['n']==50000 and v['cut']==snap['cut'] and len(v['values'])==30 and v['train'][1]<snap['year']
                values.append((rid,v['year'],v['stage'],m,v['made'],*v['train'],v['n'],v['seed'],Jsonb(v)))
            cur.executemany('insert into historical_simulation_runs values('+','.join(['%s']*10)+')',values)
            n+=1
        assert n>=149
 print(json.dumps(dict(id=rid,snapshots=n,prices=len(odds),overall=result['overall'])))
if __name__=='__main__':publish()
