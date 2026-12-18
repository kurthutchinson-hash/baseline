"""Feature preparation. Freeze team and player information on the league cutoff."""
import pandas as pd,numpy as np,json,sys,os
from pathlib import Path
from sklearn.linear_model import Ridge
from functools import lru_cache
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'bench'))
import engine as e
data=Path(os.environ['EFF_STAGE']) if os.getenv('EFF_STAGE') else R/'data'
G=pd.read_csv(data/'games.gz').sort_values(['date','game'])
P=pd.read_csv(data/'players.gz')
P['a2']=P.fa-P.a;P['m2']=P.fm-P.m
P['a3']=P.a;P['m3']=P.m;P['af']=P.ta;P['mf']=P.tm
reg={y:s for y,s in G[G.post==0].groupby('year')}
boxes={y:s for y,s in P[P.post==0].groupby('year')}
cols='a2 m2 a3 m3 af mf mins tov'.split()
hist=P[P.post==0].groupby(['year','pid'])[cols].sum()
if os.getenv('EFF_STAGE'):
 hist=pd.read_csv(R/'daily/hist.gz').set_index(['year','pid']).sort_index()
 boxes[2026]=pd.read_csv(R/'daily/last.csv')
def pool(y,cut,post=False):
 s=boxes[y];s=s[s.date<=cut]
 old=hist.loc[y-3:y-1].groupby('pid').sum()
 v=s.groupby('pid')[cols].sum().join(old.add_prefix('o')).fillna(0)
 v['exp']=hist.loc[y-3:y-1].groupby('pid').size().reindex(v.index,fill_value=0)
 age=y-s.groupby('pid').birth.first()
 v['age']=age.where(age.between(17,48),28)
 v['moved']=~s.groupby('pid').team.last().eq(boxes[y-1].groupby('pid').team.last().reindex(v.index))
 v['returning']=s.groupby('pid').team.nunique()>1
 coach=e.coach[e.coach.year==y].set_index('team').coach
 prev=e.coach[e.coach.year==y-1].set_index('team').coach
 v['system']=s.groupby('pid').team.last().map(coach.ne(prev.reindex(coach.index)))
 v['recent']=s[s.date>=s.team.map(reg[y][reg[y].date<=cut].groupby('team').tail(5).groupby('team').date.min())].groupby('pid').size().reindex(v.index,fill_value=0)
 v['usage']=48*(v.a2+v.a3+.44*v.af+v.tov)/(v.mins+10)
 v['role']=v.usage-48*(v.oa2+v.oa3+.44*v.oaf+v.otov)/(v.omins+10)
 v['gp']=s.groupby('pid').size()
 v['minutes']=v.mins/v.gp
 v['age2']=(v.age-27)**2
 v['new']=v.exp.eq(0)
 for k in '23f':
    mu=old['m'+k].sum()/old['a'+k].sum()
    v['prior'+k]=(v['om'+k]+100*mu)/(v['oa'+k]+100)
    v['now'+k]=(v['m'+k]+50*mu)/(v['a'+k]+50)
    v['blend'+k]=(v['m'+k]+v['om'+k]+100*mu)/(v['a'+k]+v['oa'+k]+100)
    v['vol'+k]=np.log1p(v['a'+k])
 return v,s
def estimates(y,cut,train):
 v,s=pool(y,cut)
 z=s.groupby(['team','pid'])[cols].sum().reset_index()
 z['name']=s.groupby(['team','pid']).name.last().values
 for key in ['age','exp','usage','role','recent','minutes','moved','system']:
    z[key]=z.pid.map(v[key])
 for k in '23f':
    features=['age','age2','exp','usage','role','recent','minutes','moved','system','new','returning']+[a+j for j in '23f' for a in ['prior','now','blend','vol']]
    a='a'+k;m='m'+k
    if train:
        b=pd.concat(train)
        b=b[b['f'+a]>0]
        x=b[features].astype(float).fillna(0)
        mean=x.mean();sd=x.std().replace(0,1)
        model=Ridge(alpha=500).fit((x-mean)/sd,b['f'+m]/b['f'+a],sample_weight=b['f'+a])
        prob=pd.Series(model.predict((v[features].astype(float).fillna(0)-mean)/sd),index=v.index).clip(.01,.99)
    else:prob=v['blend'+k]
    z['p'+k]=z.pid.map(prob)
    z['se'+k]=z.pid.map(np.sqrt(prob*(1-prob)/(v[a]+v['o'+a]+101)))
    z['old'+k]=z.pid.map(v['om'+k]/v['oa'+k].replace(0,np.nan))
    z['hist'+k]=z.pid.map(v['oa'+k])
    z['x'+k]=z[a]*z['p'+k]
    z['unc'+k]=(z[a]*z['se'+k])**2
    s=s.copy()
    s['expected'+k]=s.pid.map(prob)*s[a]
 return z,s,v
def team(y,cut,z,s):
 a=reg[y];a=a[a.date<=cut].copy()
 assert a.date.max()<=cut and s.date.max()<=cut
 by=a.groupby('team')
 t=by[['fa','fm','a','m','ta','tm','pts','pace','orb','tov','drb','blk']].sum()
 t['gp']=by.size()
 h=z.groupby('team')
 t['share']=3*t.m/t.pts
 t['rate']=t.a/t.fa
 t['volume']=100*t.a/t.pace
 t['hhi']=h.a3.agg(lambda x:(x**2).sum())/t.a**2
 t['top']=h.a3.max()/t.a
 t['two']=(t.fm-t.m)/(t.fa-t.a)
 t['free']=t.ta/t.fa
 t['reb']=t.orb/t.pace
 t['turn']=t.tov/t.pace
 t['speed']=t.pace/t.gp
 t['dr']=t.drb/t.pace
 t['blocks']=t.blk/t.pace
 t['rating']=100*t.pts/t.pace
 a['off']=100*a.pts/a.pace
 a['pct']=a.m/a.a.replace(0,np.nan)
 t['bad']=a[a.pct<.30].groupby('team').off.mean().fillna(t.rating)
 t['floor']=by.off.quantile(.1);t['ceil']=by.off.quantile(.9)
 t['sd']=by.off.std()
 t['vol3']=by.pct.std()
 t['excess']=t.vol3**2-(t.m/t.a)*(1-t.m/t.a)*by.a.agg(lambda x:(1/x.replace(0,np.nan)).mean())
 components=pd.concat([t[['rate','share','volume','hhi','top']],-t[['two','free','bad']]],axis=1)
 t['dep']=100*(components.rank()-1).mean(axis=1)/(len(t)-1)
 opp=a.groupby('opp')[['fm','fa','m','a','ta','pace','tov']].sum()
 t['oefg']=(opp.fm+.5*opp.m)/opp.fa
 t['orate']=opp.a/opp.fa;t['ofree']=opp.ta/opp.fa;t['forced']=opp.tov/opp.pace
 for k,w in zip('23f',[2,3,1]):
    t['x'+k]=h['x'+k].sum()/h['a'+k].sum()
    t['corr'+k]=w*(h['x'+k].sum()-h['m'+k].sum())/t.gp
    t['unc'+k]=w*np.sqrt(h['unc'+k].sum())/t.gp
    b=s.groupby('opp')[['expected'+k,'m'+k,'a'+k]].sum()
    t['opp'+k]=w*(b['expected'+k]-b['m'+k])/t.gp
    t['ox'+k]=b['expected'+k]/b['a'+k]
 t['inter']=t.dep*t.vol3
 return t.fillna(0)
def build(k):
 train=[];out=R/'cache';out.mkdir(exist_ok=True)
 for y in range(2000,2028):
    cut=e.cutoff(y,k) if y<2027 else int(reg[y].date.max())
    if y==2027 and k!='25':continue
    z,s,v=estimates(y,cut,train)
    t=team(y,cut,z,s)
    assert np.isfinite(t).all().all()
    suffix=f'{y}-{k}'
    t.to_csv(out/f'{suffix}.csv')
    if y>=2007:z.to_csv(out/f'{suffix}.gz',index=False,compression='gzip')
    if y<2027:
        rest=boxes[y].query('date>@cut').groupby('pid')[cols].sum()
        train.append(v.join(rest.add_prefix('f')))
    print(y,k,flush=True)
if __name__=='__main__':
 for k in sys.argv[1:] or e.steps:build(k)
