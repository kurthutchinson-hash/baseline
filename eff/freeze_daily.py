"""Precompute historical sufficient inputs once per season for daily imports."""
import features as f
import pandas as pd,numpy as np,sys
from pathlib import Path
D=Path('eff/daily')
D.mkdir(exist_ok=True)
train=[]
for y in range(2000,2027):
    cut=f.e.cutoff(y,'25')
    v,_=f.pool(y,cut)
    rest=f.boxes[y].query('date>@cut').groupby('pid')[f.cols].sum()
    train.append(v.join(rest.add_prefix('f')))
pd.concat(train).to_csv(D/'train.gz',index=False,compression='gzip')
f.hist.loc[2024:2026].reset_index().to_csv(D/'hist.gz',index=False,compression='gzip')
f.boxes[2026].groupby('pid').tail(1)[['pid','team']].to_csv(D/'last.csv',index=False)
f.P.groupby('pid').birth.last().to_csv(D/'birth.csv')
past=[]
for y in range(2024,2027):
    a=pd.read_csv(Path(sys.argv[1])/f'b{y}.gz',usecols=['game_id','shot_distance','is_field_goal','shot_value','is_made_shot','y_legacy','x_legacy'])
    a=a[a.game_id.isin(f.reg[y].game)&a.is_field_goal.eq(True)&a.shot_value.isin([2,3])]
    v=a.shot_value;d=a.shot_distance
    a['zone']=np.select([(v==2)&(d<4),(v==2)&((a.x_legacy.abs()>80)|(a.y_legacy>137.5)),v==2,(v==3)&a.y_legacy.le(89)&a.x_legacy.abs().ge(219),(v==3)&d.lt(40)],[0,1,2,3,4],default=5)
    past.append(a.groupby('zone').is_made_shot.agg(m='sum',n='size'))
b=pd.concat(past).groupby('zone').sum()
(b.m/b.n).rename('prob').to_csv(D/'zones.csv')
