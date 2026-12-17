"""SHOT-2. Run in a separate process, no forecast publication."""
import engine as e
import numpy as np
import pandas as pd
from pathlib import Path
import json
scales={'skill':2,'depth':2,'volume':6,'consistency':.35,'luck':3,'growth':5}
def profile(g,p,old,cut):
    g=g[g.date<=cut].sort_values(['date','game']).copy()
    p=p[p.date<=cut].copy()
    prior=old.groupby('pid').sum()
    mu=prior.m.sum()/prior.a.sum()
    p=p.join(prior.add_prefix('prev_'),on='pid').fillna(0)
    totals=p.groupby('pid')[['a','m']].transform('sum')
    faced=p.groupby(['pid','opp'])[['a','m']].transform('sum')
    # Estimate each opponent shooter's rate without his shots against this defense.
    exp=(p.prev_m+totals.m-faced.m+150*mu)/(p.prev_a+totals.a-faced.a+150)
    p['gap']=p.a*exp-p.m
    p['skill']=p.a*(p.prev_m+totals.m+150*mu)/(p.prev_a+totals.a+150)
    z=pd.DataFrame(index=g.team.unique())
    z['luck']=100*p.groupby('opp').gap.sum()/p.groupby('opp').a.sum()
    z['skill']=100*p.groupby('team').skill.sum()/p.groupby('team').a.sum()
    # Inverse concentration of expected made threes across shooters.
    a=p.groupby(['team','pid']).skill.sum()
    z['depth']=a.groupby(level=0).sum()**2/(a*a).groupby(level=0).sum()
    by=g.groupby('team')
    z['volume']=100*by.att.sum()/by.pace.sum()
    late=by.cumcount()>=by.date.transform('size')//2
    def volume(s):
        b=s.groupby('team')
        return 100*b.att.sum()/b.pace.sum()
    z['growth']=volume(g[late])-volume(g[~late])
    r=by.threes.transform('sum')/by.att.transform('sum')
    errors=(g.threes-g.att*r)**2/(g.att*r*(1-r)).replace(0,np.nan)
    z['consistency']=1-errors.groupby(g.team).sum()/((g.att>0).groupby(g.team).sum()-1)
    assert np.isfinite(z).all().all()
    return z.reindex(e.teams).fillna(0)
def run():
    e.players()
    original=e.variants['D'].copy()
    e.features=e.features+list(scales)
    e.scale=np.r_[e.scale,list(scales.values())]
    root=Path('/models/bench/WF-3-50000')
    dest=root.parent/'SHOT-2'
    dest.mkdir(exist_ok=True)
    for k in e.steps:
        train={}
        for y in range(2000,2027):
            cut=e.cutoff(y,k)
            obj=e.frame(y,cut)
            z,h=obj[:2]
            g,p,old=e.regular[y],e.boxes[y],e.hist.loc[y-3:y-1]
            assert old.index.get_level_values('year').max()<y
            t=profile(g,p,old,cut)
            z[list(scales)]=t[list(scales)]
            if y>=2007:
                pd.testing.assert_frame_equal(t,profile(g[g.date<=cut],p[p.date<=cut],old,cut))
                path=dest/f'{y}-{k}.json'
                if not path.exists():
                    ref=json.loads((root/f'{y}-{k}-D.json').read_bytes())
                    assert ref['cut']==cut and ref['n']==50000 and max(train)==y-1
                    row=dict(year=y,stage=k,cut=cut,training_end=max(train),seed=ref['seed'],teams=e.teams,features=t.to_dict('records'),models={})
                    for feature in ['base',*scales,'joint']:
                        e.variants['D']=original+([] if feature=='base' else list(scales) if feature=='joint' else [feature])
                        model=e.fit(train,y,'D')
                        probs=e.simulate(y,k,cut,50000,ref['seed'],obj,model)[:,5]
                        if feature=='base':assert np.array_equal(probs,np.asarray(ref['values'])[:,5]),(y,k)
                        row['models'][feature]=probs.tolist()
                    e.write(path,row)
                    print(y,k,flush=True)
            train[y]=e.examples(y,cut,z,h)
if __name__=='__main__':run()
