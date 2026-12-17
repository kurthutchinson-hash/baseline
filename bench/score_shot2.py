"""Post-fit scoring, never imported during feature construction."""
import pandas as pd,numpy as np,json
from pathlib import Path
from stats import samples,metrics
from shot2 import scales
root=Path('SHOT-2')
study=json.loads(Path('study.json').read_bytes())
g=pd.read_csv('bench/data/games.gz').sort_values(['date','game'])
a=g[['game','opp','threes','att']].rename(columns={'opp':'team','threes':'ot','att':'oa'})
g=g.merge(a,on=['game','team'],validate='1:1').sort_values(['date','game'])
def summarize(x):
    z=x.groupby('team').agg(gp=('game','size'),m=('threes','sum'),a=('att','sum'),oppM=('ot','sum'),oppA=('oa','sum'),poss=('pace','sum'))
    z['pct']=100*z.m/z.a
    z['oppPct']=100*z.oppM/z.oppA
    z['rate']=100*z.a/z.poss
    z['against']=100*z.oppA/z.poss
    return z
frames=[]
scores=[]
for row in study['rows']:
    y,k=row['year'],row['stage']
    if k not in ['10','25','41','60']:continue
    f=json.loads((root/f'{y}-{k}.json').read_bytes())
    assert f['models']['base']==row['models']['D']['p'] and f['teams']==study['teams']
    assert f['training_end']==y-1 and f['cut']==int(row['cut'].replace('-',''))
    s=g[g.year==y]
    pre=s[(s.post==0)&(s.date<=f['cut'])]
    nxt=s[(s.post==0)&(s.date>f['cut'])].groupby('team').head(10)
    post=s[s.post==1].groupby('team').head(4)
    assert len(post)==64 and post.date.min()>f['cut']
    t=pd.DataFrame(f['features'],index=f['teams']).join(summarize(pre))
    t['league']=100*pre.threes.sum()/pre.att.sum()
    t['shrunk']=100*(t.m+3*t.league)/(t.a+300)
    assert np.allclose(t.volume,t.rate) and t.gp.tolist()==row['gp']
    b=summarize(nxt)
    t=t.join(b[b.gp==10].add_prefix('next_')).join(summarize(post).add_prefix('play_'))
    t['year']=y;t['stage']=k;t['cut']=row['cut'];t['champion']=0
    w=row['winner']
    t.loc[f['teams'][w],'champion']=1
    for m,p in f['models'].items():
        assert np.isclose(sum(p),1) and min(p)>=0
        t[m+'_title']=p
        scores.append(dict(year=y,stage=k,model=m,favorite=f['teams'][np.argmax(p)],champion=f['teams'][w],**metrics(p,w)))
    frames.append(t.rename_axis('team').reset_index())
d=pd.concat(frames,ignore_index=True)
s=pd.DataFrame(scores)
assert len(d)==2400 and len(s)==640
d.to_csv(root/'teams.csv',index=False)
s.to_csv(root/'scores.csv',index=False)
def ci(x,alpha=2.5):
    x=np.array(x)
    return [x.mean(),*np.percentile(samples(len(x))@x,[alpha,100-alpha])]
results=[]
for k in ['all','10','25','41','60']:
    subset=s if k=='all' else s[s.stage==k]
    base=subset[subset.model=='base'].set_index(['year','stage'])
    for m in ['base',*scales,'joint']:
        test=subset[subset.model==m].set_index(['year','stage'])
        r=dict(stage=k,model=m,changed=(test.favorite!=base.favorite).sum())
        for score in ['brier','loss','top1']:
            delta=(test[score]-base[score]).groupby(level=0).mean()
            r[score]=test[score].mean()
            r['delta_'+score],r['lo_'+score],r['hi_'+score]=ci(delta)
            _,r['adj_lo_'+score],r['adj_hi_'+score]=ci(delta,2.5/7)
            r['first_'+score]=delta.loc[:2016].mean()
            r['second_'+score]=delta.loc[2017:].mean()
        results.append(r)
res=pd.DataFrame(results)
res.to_csv(root/'summary.csv',index=False)
print(res[res.stage=='all'][['model','brier','delta_brier','lo_brier','hi_brier','delta_loss','top1','changed','first_brier','second_brier']].round(5).to_string(index=False))
print(res.pivot(index='model',columns='stage',values='delta_brier').round(5))
# Association by season, using all 16 playoff entrants equally, or teams with 10 later games.
pairs=[]
for (y,k),v in d.groupby(['year','stage']):
    for window in ['next','play']:
        z=v.dropna(subset=[window+'_pct'])
        if len(z)<10:continue
        if window=='play':assert len(z)==16
        target=z[window+'_pct']
        r=dict(year=y,stage=k,window=window,n=len(z))
        for name,feature in dict(raw=z.pct,skill=z.skill,mean=z.league,shrunk=z.shrunk,defense=z.oppPct,adjusted=z.oppPct+z.luck).items():
            observed=z[window+'_oppPct'] if name in ('defense','adjusted') else target
            r[name+'_mae']=(feature-observed).abs().mean()
        r['skill_delta']=r['skill_mae']-r['raw_mae']
        r['def_delta']=r['adjusted_mae']-r['defense_mae']
        r['skill_vs_mean']=r['skill_mae']-r['mean_mae']
        r['skill_vs_shrunk']=r['skill_mae']-r['shrunk_mae']
        r['adjusted_vs_mean']=r['adjusted_mae']-r['mean_mae']
        for m in ['pct',*scales]:
            target_col=window+('_rate' if m=='volume' else '_oppPct' if m=='luck' else '_pct')
            r[m+'_corr']=z[m].corr(z[target_col])
        r['volume_accuracy_corr']=z.volume.corr(target)
        r['volume_growth_corr']=z.growth.corr(z[window+'_rate'])
        r['growth_volume_increment']=np.linalg.lstsq(np.c_[np.ones(len(z)),z.volume,z.growth],z[window+'_rate'],rcond=None)[0][2]
        r['growth_accuracy_increment']=np.linalg.lstsq(np.c_[np.ones(len(z)),z.pct,z.volume,z.growth],target,rcond=None)[0][3]
        pairs.append(r)
v=pd.DataFrame(pairs)
v.to_csv(root/'translation.csv',index=False)
rr=[]
for window in ['next','play']:
    for stage in ['all','10','25','41','60']:
        a=v[v.window==window]
        if stage!='all':a=a[a.stage==stage]
        for name in v.columns[4:]:
            avg,lo,hi=ci(a.groupby('year')[name].mean())
            rr.append(dict(window=window,stage=stage,metric=name,avg=avg,lo=lo,hi=hi))
r=pd.DataFrame(rr)
r.to_csv(root/'persistence.csv',index=False)
print(r[(r.stage=='60')&(r.window=='play')].round(4).to_string(index=False))
print(r[(r.stage=='all')&(r.metric.isin(['def_delta','skill_delta','raw_mae','skill_mae']))].round(4).to_string(index=False))
