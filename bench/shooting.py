"""SHOT-1. Standalone research process. Never publishes a production model."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import engine as e

def trends(g,cut):
    s=g[g.date<=cut].sort_values(['date','game']).copy()
    assert s.date.max()<=cut
    by=s.groupby('team')
    n=by.date.transform('size')
    # Attempt-weighted regression on normalized game number, slope in pp.
    x=by.cumcount()/(n-1)
    total=lambda v:v.groupby(s.team).transform('sum')
    xc=x-total(x*s.att)/total(s.att)
    slope=100*total(xc*s.threes)/total(xc**2*s.att)
    recent=by.cumcount(ascending=False)<np.minimum(10,n//2)
    rate=lambda mask:100*total(s.threes*mask)/total(s.att*mask)
    out=pd.DataFrame(dict(team=s.team,slope=slope,recent=rate(recent)-rate(~recent),pct=rate(True),last=rate(recent),early=rate(~recent),attempts=total(s.att)))
    assert np.isfinite(out.drop(columns='team')).all().all()
    return out.groupby('team').first().reindex(e.teams).fillna(0)

def run():
    e.players()
    original=e.variants['D'].copy()
    e.features=e.features+['slope','recent']
    e.scale=np.r_[e.scale,10.,5.]
    root=Path('/models/bench/WF-3-50000')
    dest=root.parent/'SHOT-1'
    dest.mkdir(exist_ok=True)
    for k in e.steps:
        train={}
        for y in range(2000,2027):
            cut=e.cutoff(y,k)
            obj=e.frame(y,cut)
            z,h=obj[:2]
            g=e.regular[y]
            t=trends(g,cut)
            z[['slope','recent']]=t[['slope','recent']]
            if y>=2007:
                assert z.gp.min()>0
                changed=g.copy()
                changed.loc[g.date>cut,'threes']=0
                pd.testing.assert_frame_equal(t,trends(changed,cut))
                path=dest/f'{y}-{k}.json'
                if not path.exists():
                    ref=json.loads((root/f'{y}-{k}-D.json').read_bytes())
                    assert ref['cut']==cut and ref['n']==50000 and max(train)==y-1
                    row=dict(year=y,stage=k,cut=cut,training_end=max(train),seed=ref['seed'],teams=e.teams,features=t.to_dict('records'),models={})
                    for feature in ['base','slope','recent']:
                        e.variants['D']=original+([] if feature=='base' else [feature])
                        model=e.fit(train,y,'D')
                        p=e.simulate(y,k,cut,50000,ref['seed'],obj,model)[:,5]
                        if feature=='base':
                            assert np.array_equal(p,np.asarray(ref['values'])[:,5]),(y,k)
                        row['models'][feature]=p.tolist()
                    e.write(path,row)
                    print(y,k,flush=True)
            train[y]=e.examples(y,cut,z,h)
if __name__=='__main__':run()
