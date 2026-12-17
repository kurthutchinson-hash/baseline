"""Export derived basketball indicators only. No feed payloads, database internals or player identifiers."""
from pathlib import Path
import json
import pandas as pd,numpy as np
from sklearn.linear_model import Ridge,LogisticRegression
R=Path('eff');out=Path('web/public/eff');out.mkdir(exist_ok=True,parents=True)
def save(name,obj):
 (out/(str(name)+'.json')).write_text(json.dumps(obj,allow_nan=False,separators=(',',':')),encoding='utf8')
def records(a):
 return json.loads(a.to_json(orient='records',double_precision=6))
def compact(a):
 return dict(cols=list(a.columns),data=json.loads(a.to_json(orient='values',double_precision=6)))
g=pd.read_csv(R/'data/games.gz').sort_values(['date','game'])
g=g.merge(pd.read_csv(R/'data/zones.gz').drop(columns=['fm','fa','n','made']),how='left',on=['game','team'],validate='1:1')
g['diff']=g.pts-g.allowed
g['rating']=100*g.pts/g.pace
g['triples']=g.a/g.fa
g['two']=(g.fm-g.m)/(g.fa-g.a)
g['three']=g.m/g.a.replace(0,np.nan)
g['ft']=g.tm/g.ta.replace(0,np.nan)
g['ftr']=g.ta/g.fa
g['oreb']=g.orb/(g.fa-g.fm).clip(lower=1)
g['toRate']=g.tov/g.pace
g['base']=g.groupby(['year','team','post']).rating.transform('mean')
g['oppbase']=g.groupby(['year','opp','post']).rating.transform('mean')
# Sensitivity coefficients estimated on previous regular seasons, centered within team-seasons.
a=g[(g.year>=2007)&(g.year<=2026)&(g.post==0)].dropna(subset=['three','two','ft'])
z=a[['three','two','ft','triples','ftr','oreb','toRate']]
v=z-z.groupby([a.team,a.year]).transform('mean')
ad=Ridge(alpha=10).fit(v.iloc[:,:3],v.iloc[:,3:]).coef_.tolist()
sig=g[g.year.between(2007,2026)].groupby('post').apply(lambda s:(s['diff']-s.groupby(['team','year'])['diff'].transform('mean')).std())
live=json.loads((R/'current.json').read_bytes());c=json.loads((R/'replays2/2027-25-C.json').read_bytes())
assert c['cut']==live['cut'] and live['teams']==('ATL BOS BKN CHA CHI CLE DET IND MIA MIL NYK ORL PHI TOR WAS DAL DEN GSW HOU LAC LAL MEM MIN NOP OKC PHX POR SAC SAS UTA'.split())
live['C']=dict(rows={t:dict(zip(['projected_wins','playoffs','finals','title'],[r[0],*r[3:6]])) for t,r in zip(live['teams'],c['values'])})
for key,f in zip(['reg','post'],c['games']):
 p=np.array(f['prob']).clip(.001,.999);live['C'][key]=np.log(p/(1-p)).tolist()
live.update(adaptive=ad,playRatio=float(sig[1]/sig[0]),rate=g[g.year==2027].a.sum()/g[g.year==2027].fa.sum())
save('live',live)
players=pd.read_csv(R/'data/players.gz')
for y in range(2004,2028):
 a=g[g.year==y].copy()
 keys='date team opp home post pts pace fm fa m a tm ta orb drb ast tov blk bench fast offTO paint second corner above rim mid midpts rimM ass3 pull3 half half3 xpts dist'.split()
 obj=compact(a[keys])
 saves={}
 if y>=2007:
    for k in ([25] if y==2027 else [10,25,41,60]):
        path=R/'cache'/f'{y}-{k}'
        t=pd.read_csv(path.with_suffix('.csv'))
        z=pd.read_csv(path.with_suffix('.gz'))
        cut=int(a.date.max() if y==2027 else a[a.post==0].date.iloc[k*30-1])
        assert t.gp.sum()==len(a[(a.post==0)&(a.date<=cut)])
        saves[k]=dict(cut=cut,teams=records(t[['team','x2','x3','xf','ox2','ox3','oxf','dep','hhi','top','bad','corr2','corr3','corrf','opp3']]),players=compact(z.drop(columns=['pid'])))
    b=players[players.year==y].copy()
    b['player']=pd.factorize(b.pid)[0]
    save('players-'+str(y),saves)
    obj['attempts']=json.loads(b[['date','team','player','a']].to_json(orient='values'))
 save(y,obj)
 print(y,flush=True)
# Chronological, single-season tracking validation. Prior shooter rates calculated in training only.
if not Path('research/shotlogs.zip').exists() and (out/'tracking.json').exists():
    print('Retaining released tracking validation')
    raise SystemExit(0)
x=pd.read_csv('research/shotlogs.zip')
x=x[(x.PTS_TYPE==3)&x.SHOT_DIST.between(21,30)&x.CLOSE_DEF_DIST.notna()].copy()
x['date']=pd.to_datetime(x.MATCHUP.str[:12].str.strip().str.rstrip('-').str.strip(),format='%b %d, %Y')
x['open']=pd.cut(x.CLOSE_DEF_DIST,[0,2,4,6,100],right=False,labels=['<2 ft','2–4 ft','4–6 ft','6+ ft'])
train=x[x.date<'2015-02-01'];test=x[x.date>='2015-02-01'].copy()
f=['CLOSE_DEF_DIST','SHOT_DIST','SHOT_CLOCK','DRIBBLES','TOUCH_TIME']
r=train.groupby('player_id').FGM.agg(['sum','size'])
mu=train.FGM.mean()
def mat(a,prior):
 z=a[f].fillna(train[f].median()).copy()
 z['shooter']=prior
 return z
u=train.player_id.map(r['sum']);n=train.player_id.map(r['size'])
model=LogisticRegression(max_iter=500).fit(mat(train,(u+50*mu-train.FGM)/(n+49)),train.FGM)
prior=test.player_id.map((r['sum']+50*mu)/(r['size']+50)).fillna(mu)
test['quality']=model.predict_proba(mat(test,mu))[:,1]
test['expected']=model.predict_proba(mat(test,prior))[:,1]
save('tracking',dict(n=len(test),train=len(train),brier=((test.FGM-test.expected)**2).mean(),baseline=((test.FGM-mu)**2).mean(),rows=records(test.groupby('open',observed=True).agg(attempts=('FGM','size'),actual=('FGM','mean'),distance=('SHOT_DIST','mean'),space=('CLOSE_DEF_DIST','mean'),clock=('SHOT_CLOCK','mean'),quality=('quality','mean'),expected=('expected','mean')).reset_index())))
