"""Separate descriptive studies: same shooter, distance bin and location continuity."""
import pandas as pd,numpy as np
from pathlib import Path
from stats import samples
out=Path('shot-extra')
x=pd.read_csv('research/shotlogs.zip')
x=x[(x.PTS_TYPE==3)&x.SHOT_DIST.between(21,30)&x.CLOSE_DEF_DIST.notna()].copy()
assert not x.duplicated(['GAME_ID','player_id','SHOT_NUMBER']).any()
x['distance']=x.SHOT_DIST.astype(int)
x['space']=pd.cut(x.CLOSE_DEF_DIST,[0,2,4,6,100],right=False)
table=x.groupby('space',observed=True).FGM.agg(['size','mean'])
table.to_csv(out/'defenders.csv')
print(table,x.GAME_ID.nunique(),len(x))
x=x[(x.CLOSE_DEF_DIST<4)|(x.CLOSE_DEF_DIST>=6)].copy()
x['open']=x.CLOSE_DEF_DIST>=6
v=x.groupby(['player_id','distance','open']).FGM.agg(['size','mean']).unstack().dropna()
w=1/(1/v['size'][True]+1/v['size'][False])
print('within',len(v),v.index.get_level_values(0).nunique(),np.average(v['mean'][True]-v['mean'][False],weights=w))
v.to_csv(out/'matched.csv')
z=pd.read_csv(out/'zones.csv.gz')
z=z.sort_values(['year','team','date'])
def summarize(a):
    b=a.groupby(['year','team'])[['corners','cm','n','m']].sum()
    return pd.DataFrame({'share':b.corners/b.n,'pct':b.m/b.n,'corner_pct':b.cm/b.corners,'other_pct':(b.m-b.cm)/(b.n-b.corners)})
print('corner pct vs other',z.cm.sum()/z.corners.sum(),(z.m.sum()-z.cm.sum())/(z.n.sum()-z.corners.sum()))
g=pd.read_csv('bench/data/games.gz')
g=g[g.post==0].sort_values(['year','team','date'])
g['first']=g.groupby(['year','team']).cumcount()<41
z=z.merge(g[['game','team','first']],on=['game','team'],validate='1:1')
t=summarize(z[z['first']]).join(summarize(z[~z['first']]).add_prefix('later_'))
assert len(t)==570 and not t.isna().any().any()
t.to_csv(out/'location_by_team.csv')
def report(v):
    a=np.array(v)
    return np.round([a.mean(),*np.percentile(samples(len(a))@a,[2.5,97.5])],4)
for x,y in [('share','later_share'),('pct','later_pct'),('corner_pct','later_corner_pct')]:
    print(x,report([a[x].corr(a[y]) for _,a in t.groupby(level=0)]))
print('conditional 10pp more corner share => later 3p pp',report([10*np.linalg.lstsq(np.c_[np.ones(len(a)),a.pct,a.share],a.later_pct,rcond=None)[0][2] for _,a in t.groupby(level=0)]))
