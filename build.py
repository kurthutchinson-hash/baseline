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
p=pd.read_csv(r/'shooters.csv')
t=pd.read_csv(r/'title_tests.csv')
t['rank']=t.groupby('year').title.rank(ascending=False)
d=dict(teams=teams,rows=pack(f),players=pack(p[['team','name','gp','m','a','prior_pct','current_pct','ppg_change','last5']]),test=pack(t[t.champion==1]),stats=json.loads((r/'metrics.json').read_text()),last=last,reg=(X@c).round(7).tolist(),post=(X@u).round(7).tolist(),weights=[(v[1]+v[2])/10 for v in (c,u)],schedule=[[idx[x.home],idx[x.away]] for x in s.itertuples()])
out=root/'public/index.html'
html=(root/'ui.html').read_text().replace('DATA_HERE',json.dumps(d,separators=(',',':')).replace('<',r'\u003c'))
out.with_suffix('.tmp').write_text(html,encoding='utf-8')
out.with_suffix('.tmp').replace(out)
print(last,len(s),len(p),out)
