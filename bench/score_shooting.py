"""Score isolated SHOT-1 outputs against the archived study and future shooting."""
from pathlib import Path
import numpy as np
import pandas as pd
import json
from stats import metrics,compare,samples

root=Path('SHOT-1')
study=json.loads(Path('study.json').read_bytes())
g=pd.read_csv('bench/data/games.gz')
g=g[g.post==0].sort_values(['date','game'])
records=[]
scores=[]
for r in study['rows']:
    y,k=r['year'],r['stage']
    if k not in ['10','25','41','60']:continue
    d=json.loads((root/f'{y}-{k}.json').read_bytes())
    assert d['teams']==study['teams'] and d['cut']==int(r['cut'].replace('-','')) and d['training_end']==y-1
    assert d['models']['base']==r['models']['D']['p']
    win=r['winner']
    prior=g[(g.year==y)&(g.date<=d['cut'])].groupby('team')
    nxt=g[(g.year==y)&(g.date>d['cut'])].groupby('team').head(10).groupby('team')
    for i,t in enumerate(d['teams']):
        z=d['features'][i]
        a=prior.get_group(t)
        assert np.isclose(z['pct'],100*a.threes.sum()/a.att.sum()) and len(a)==r['gp'][i]
        b=nxt.get_group(t) if t in nxt.groups else []
        future=100*b.threes.sum()/b.att.sum() if len(b)==10 else np.nan
        records.append(dict(year=y,stage=k,cut=r['cut'],team=t,gp=len(a),champion=int(i==win),**z,next10=future,**{m+'_title':p[i] for m,p in d['models'].items()}))
    for model,p in d['models'].items():
        scores.append(dict(year=y,stage=k,model=model,champion=d['teams'][win],favorite=d['teams'][np.argmax(p)],**metrics(p,win)))
df=pd.DataFrame(records)
s=pd.DataFrame(scores)
assert len(df)==2400 and len(s)==240
df.to_csv(root/'teams.csv',index=False)
s.to_csv(root/'scores.csv',index=False)
stats=[]
for k in ['10','25','41','60','all']:
    sub=s if k=='all' else s[s.stage==k]
    base=sub[sub.model=='base'].set_index(['year','stage'])
    for model in ['slope','recent']:
        new=sub[sub.model==model].set_index(['year','stage'])
        out=dict(stage=k,model=model,changed=int((base.favorite!=new.favorite).sum()))
        for m in ['brier','loss','top1']:
            delta=(new[m]-base[m]).groupby(level=0).mean()
            ci=np.percentile(samples(len(delta))@delta,[2.5,97.5])
            out.update({m:new[m].mean(),'delta_'+m:delta.mean(),'lo_'+m:ci[0],'hi_'+m:ci[1]})
        stats.append(out)
summary=pd.DataFrame(stats)
summary.to_csv(root/'summary.csv',index=False)
print(summary.round(5).to_string(index=False))
# Within each season/checkpoint, compare shooting in the next ten games
# at the same season-to-date percentage. Resample seasons as clusters.
reg=[]
for (y,k),z in df.dropna().groupby(['year','stage']):
    if len(z)<20:continue
    for feature in ['slope','recent']:
        X=np.column_stack([np.ones(len(z)),z.pct,z[feature]])
        beta=np.linalg.lstsq(X,z.next10,rcond=None)[0]
        reg.append(dict(year=y,stage=k,model=feature,change_for_5pp=5*beta[2],n=len(z)))
reg=pd.DataFrame(reg)
reg.to_csv(root/'persistence.csv',index=False)
for m in ['slope','recent']:
    for k in ['10','25','41','60','all']:
        a=reg[reg.model==m]
        if k!='all':a=a[a.stage==k]
        v=a.groupby('year').change_for_5pp.mean()
        print(m,k,a.n.sum(),round(v.mean(),3),np.percentile(samples(len(v))@v,[2.5,97.5]).round(3))
print('champion improving',df[df.champion==1].groupby('stage').slope.apply(lambda x:(x>0).sum()).to_dict())
print('all improving',df.groupby('stage').slope.apply(lambda x:(x>0).sum()).to_dict())
print('changes',s.pivot(index=['year','stage','champion'],columns='model',values='favorite').loc[lambda x:(x.slope!=x.base)|(x.recent!=x.base)].to_string())
