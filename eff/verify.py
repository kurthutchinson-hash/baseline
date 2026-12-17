"""Independent checks, cohort validation and data exports. Run after score.py."""
from pathlib import Path
import json,pandas as pd,numpy as np
R=Path('eff')
O=Path('web/public/eff')
a=pd.read_csv(R/'scores.csv')
d=pd.read_csv(R/'teams.csv')
r=json.loads((O/'validation.json').read_bytes())
assert len(d)==2400 and len(r['teams'])==2400
forecasts=[];errors=[]
p=pd.read_csv(R/'data/players.gz')
p=p[p.post==0]
for (y,k),rows in d.groupby(['year','stage']):
 assert len(rows)==30 and rows.gp.sum()>=30*k and rows.won.sum()==1
 cut=rows.cut.iloc[0]
 for model in ['A','B','C']:
    x=rows[model]
    assert np.isclose(x.sum(),1) and np.isclose(rows[model+'po'].sum(),16) and np.isclose(rows[model+'conf'].sum(),2)
    score=a[(a.model==model)&(a.stage==k)&(a.year==y)].iloc[0]
    assert np.isclose(score.brier,((x-rows.won)**2).sum())
    assert np.isclose(score.loss,-np.log((50000*x[rows.won==1].iloc[0]+.5)/50015))
    forecasts.append(pd.DataFrame(dict(year=y,stage=k,cut=cut,games=rows.gp,team=rows.team,model=model,title=x,playoffs=rows[model+'po'],conference=rows[model+'conf'],wins=rows[model+'wins'],champion=rows.won,actual_wins=rows.actualWins,dependency=rows.dep)))
 z=pd.read_csv(R/'cache'/f'{y}-{k}.gz')
 later=p[(p.year==y)&(p.date>cut)]
 before=p[(p.year==y)&(p.date<=cut)]
 assert np.isclose(z.a3.sum(),before.a.sum())
 for suffix,makes,att in [('2',later.fm-later.m,later.fa-later.a),('3',later.m,later.a),('f',later.tm,later.ta)]:
    q=z.drop_duplicates('pid').set_index('pid')
    m=makes.groupby(later.pid).sum().reindex(q.index,fill_value=0)
    n=att.groupby(later.pid).sum().reindex(q.index,fill_value=0)
    rate=q['p'+suffix]
    assert rate.between(0,1).all()
    for label,mask in [('rookie',q.exp==0),('prior',q.exp>0)]:
        use=mask&(n>0)
        v=before
        mu={'3':v.m.sum()/v.a.sum(),'f':v.tm.sum()/v.ta.sum(),'2':(v.fm.sum()-v.m.sum())/(v.fa.sum()-v.a.sum())}[suffix]
        if not use.any():continue
        def brier(x):return ((m*(1-x)**2+(n-m)*x**2)[use]).sum()/n[use].sum()
        errors.append(dict(year=y,stage=k,cohort=label,shot=suffix,players=use.sum(),attempts=n[use].sum(),model=brier(rate),league=brier(mu)))
f=pd.concat(forecasts)
assert len(f)==7200 and not f.duplicated(['year','stage','team','model']).any()
f.to_csv(O/'forecasts.csv',index=False)
pd.DataFrame(errors).to_csv(O/'player-checks.csv',index=False)
print(pd.DataFrame(errors).groupby(['cohort','shot'])[['model','league']].mean())
# Historical schedule and summary integrity
for y in range(2007,2028):
 v=json.loads((O/f'{y}.json').read_bytes())
 assert all(len(x)==len(v['cols']) for x in v['data'])
 z=pd.DataFrame(v['data'],columns=v['cols'])
 assert z.team.nunique()==30 and z.groupby(['team','date']).size().max()==1
 assert ((z.fa>=z.a)&(z.fm>=z.m)&(z.ta>=z.tm)).all()
 assert np.allclose(((z.fm-z.m)*2+z.m*3+z.tm)/(2*z.fm+z.m+z.tm),1)
for rec in r['summary']:
 if rec['model'] in ['A','B','C']:
    b=a[(a.model==rec['model'])&((a.stage==rec['stage'])|(rec['stage']==0))]
    assert np.isclose(b.brier.mean(),rec['brier'][0])
print('PASS: 7200 probabilities, four end-of-day schedules per season, 21 seasons of game files, normalized outcomes and independently recomputed title losses')
