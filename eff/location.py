import pandas as pd,numpy as np
from pathlib import Path
D=Path('eff/data')
g=pd.read_csv(D/'games.gz')
a=g.merge(pd.read_csv(D/'zones.gz'),on=['game','team'],validate='1:1',suffixes=('','_zone'))
a=a[a.post==0]
r=[]
for y in range(2007,2028):
 b=g[(g.year==y)&(g.post==0)]
 for k in ([25] if y==2027 else [10,25,41,60]):
    cut=b.date.max() if y==2027 else b.date.iloc[30*k-1]
    z=a[(a.year==y)&(a.date<=cut)]
    x=z.groupby('team')[['fa','xpts','half','half3']].sum()
    u=z.groupby('opp')[['xpts','fa','rim','rimM']].sum()
    t=pd.DataFrame(dict(location=x.xpts/x.fa,againstLocation=u.xpts/u.fa,rimAllow=u.rimM/u.rim,halfShare=x.half3/x.half,stage=k,year=y))
    r.append(t.rename_axis('team').reset_index())
pd.concat(r).to_csv(D/'zone-features.csv',index=False)
