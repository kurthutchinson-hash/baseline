from pathlib import Path
import sys, json
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'engine'))
from model import *
r=ROOT/'results'
z,h,_=snapshot(2027)
a,b=np.indices((30,30));X=design(z,h,a.flatten(),b.flatten())
c,u=fit(2027)
s=pd.read_csv(D/'schedule.csv').sort_values('date')
last=int(games.date.max());s=s[s.date>last]
assert len(s)*2+sum(z.gp)==2460
f=pd.read_csv(r/'forecast.csv')
assert np.all(f.set_index('team').loc[teams].gp.values==z.gp.values)
def pack(df):return json.loads(df.to_json(orient='records',double_precision=6))
assert f.team.nunique()==30 and np.isclose(f.title.sum(),1) and np.isclose(f.projected_wins.sum(),1230)
assert not f.isna().any().any()
p=pd.read_csv(r/'shooters.csv')
t=pd.read_csv(r/'title_tests.csv')
t['rank']=t.groupby('year').title.rank(ascending=False)
d=dict(teams=teams,rows=pack(f),players=pack(p),test=pack(t[t.champion==1]),stats=json.loads((r/'metrics.json').read_text()),last=last,reg=(X@c).round(7).tolist(),post=(X@u).round(7).tolist(),weights=[(v[1]+v[2])/10 for v in (c,u)],schedule=[[idx[x.home],idx[x.away]] for x in s.itertuples()])

d.update(version="1.1",seed=20261216,trials=50000,coefficients=pack(pd.read_csv(r/'coefficients.csv')),annual=pack(pd.read_csv(r/'game_tests.csv')))
current=games[(games.year==2027)&(games.post==0)]
d['volume']=pack(current.groupby("team").att.mean().to_frame("own").join(current.groupby("opp").att.mean().rename("opp")).reset_index())
cal=[]
for y in range(2013,2027):
    x,target,phase=trainset(y)
    for k,coef in enumerate(fit(y)):
        mask=phase==k
        cal.extend(zip([k]*mask.sum(),expit(x[mask]@coef),target[mask]))
df=pd.DataFrame(cal,columns=['post','p','actual'])
d['calibration']=pack(df.groupby(['post',(df.p*10).astype(int).rename("bin")]).agg(predicted=('p','mean'),observed=('actual','mean'),games=('p','size')).reset_index())
# The exploratory child has no access to the official in-memory model.
import subprocess,traceback
try:
    target=root/'shooting-live.json'
    subprocess.run([sys.executable,str(root/'engine/shot_live.py'),str(target)],check=True,timeout=180)
    candidate=json.loads(target.read_bytes())
    assert candidate['cut']==last and candidate['trials']==d['trials'] and candidate['seed']==d['seed']
    assert set(candidate['models'])=={'growth','skill','both'}
    assert all(set(rows)==set(teams) for rows in candidate['models'].values())
    d['shootingLab']=candidate
except Exception:
    traceback.print_exc()
(root/'result.json').write_text(json.dumps(d,allow_nan=False))
