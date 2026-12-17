"""Use the exact games and player cuts in the active model volume."""
import tempfile,shutil,json,sys
from pathlib import Path
from db import connect
with connect() as db:
 d=db.execute('select payload from forecasts order by cut desc,created desc limit 1').fetchone()[0]
with tempfile.TemporaryDirectory(dir='/models') as tmp:
 p=Path(tmp)/'engine'
 shutil.copytree('engine',p)
 for f in ['games.csv.gz','players.csv.gz']:shutil.copy(Path('/models')/str(d['last'])/f,p/'data'/f)
 sys.path.insert(0,str(p))
 import model as m
 import numpy as np
 z,h,_=m.snapshot(2027)
 i,j=np.indices((30,30));X=m.design(z,h,i.flatten(),j.flatten())
 out=dict(cut=d['last'],teams=m.teams)
 for key,shoot in [('B',True),('A',False)]:
    c,u=m.fit(2027,shoot)
    r=m.simulate(2027,d['trials'],d['seed'],shooting=shoot)
    assert all(np.isclose(r.loc[x['team'],'title'],x['title' if shoot else 'no_shooting_title']) for x in d['rows'])
    out[key]=dict(reg=(X@c).round(7).tolist(),post=(X@u).round(7).tolist(),rows=json.loads(r[['title','playoffs','finals','projected_wins']].to_json(orient='index')))
    if shoot:
        out['effect']={k:[float(v[m.features.index(k)+1]/m.scale[m.features.index(k)]) for v in (c,u)] for k in ('own','against','attack','defense')}
 out['schedule']=d['schedule']
 out['weights']=d['weights']
 out['base']={r['team']:{k:r[k] for k in ['own','against','attack','defense','wins','gp']} for r in d['rows']}
 Path('/models/eff-current.json').write_text(json.dumps(out,allow_nan=False))
 print(out['cut'],out['B']['rows']['BOS'],out['A']['rows']['BOS'])
