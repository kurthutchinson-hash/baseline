"""SL-1. Run as an isolated child of publish.py, never patch the official process."""
import json,sys
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
import model as m

VERSION='SL-1'
MODES={'growth':['growth'],'skill':['skill'],'both':['growth','skill']}
original=m.snapshot
columns=m.features.copy()
scale=m.scale.copy()

@lru_cache(None)
def profile(y,cut):
    g=m.games[(m.games.year==y)&(m.games.post==0)&(m.games.date<=cut)].sort_values(['date','game'])
    prior=m.games[(m.games.year.between(y-3,y-1))&(m.games.post==0)]
    assert prior.year.nunique()==3 and prior.date.max()<g.date.min()
    mu=prior.threes.sum()/prior.att.sum()
    p=m.players[(m.players.year==y)&(m.players.cut==cut)].copy()
    totals=p.groupby('pid')[['m','a']].transform('sum')
    p['expected']=p.a*(p.prior_m+totals.m+150*mu)/(p.prior_a+totals.a+150)
    by=g.groupby('team')
    late=by.cumcount()>=by.date.transform('size')//2
    def volume(sub):
        a=sub.groupby('team')
        return 100*a.att.sum()/a.pace.sum()
    f=pd.DataFrame(index=m.teams)
    f['growth']=volume(g[late])-volume(g[~late])
    f['skill']=100*p.groupby('team').expected.sum()/p.groupby('team').a.sum()
    assert np.isfinite(f).all().all()
    return f

def snapshot(y,cut=None):
    z,h,r=original(y,cut)
    if cut is None:cut=int(m.players.loc[m.players.year==y,'cut'].max())
    assert r.empty or r.date.min()>cut
    return z.join(profile(y,cut)),h,r

def configure(mode):
    extra=MODES.get(mode,[])
    m.snapshot=snapshot if extra else original
    m.features=columns+extra
    m.scale=np.r_[scale,[5. if k=='growth' else 2. for k in extra]]
    m.trainset.cache_clear()

def live():
    cut=int(m.games.date.max())
    result=dict(version=VERSION,cut=cut,trials=50000,seed=20261216,models={})
    for name in MODES:
        configure(name)
        z=m.simulate(2027,result['trials'],result['seed'])
        cols=['projected_wins','playoffs','playin','conf_finals','finals','title','growth','skill']
        assert np.isclose(z.projected_wins.sum(),1230) and z[cols].notna().all().all()
        assert (z.playoffs>=z.conf_finals).all() and (z.conf_finals>=z.finals).all()
        result['models'][name]=json.loads(z[cols].to_json(orient='index',double_precision=7))
    return result

def replay():
    rows=[]
    for name in ['base',*MODES]:
        configure(name)
        for y in range(2013,2027):
            z=m.simulate(y,10000,20261216+y)
            target=(z.index==m.champion(y)).astype(int)
            assert target.sum()==1 and np.isclose(z.title.sum(),1)
            rows.append(dict(model=name,year=y,cut=int(m.players.loc[m.players.year==y,'cut'].max()),winner=m.champion(y),pick=z.title.idxmax(),brier=float(((z.title-target)**2).sum()),p=float(z.loc[m.champion(y),'title'])))
    return rows

if __name__=='__main__':
    output=replay() if '--replay' in sys.argv else live()
    Path(sys.argv[1]).write_text(json.dumps(output,allow_nan=False))
