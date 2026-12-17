from pathlib import Path
import pandas as pd,numpy as np,urllib.request,hashlib
from concurrent.futures import ThreadPoolExecutor
D=Path('eff/data')
R=Path('research')
teams=dict(enumerate('ATL BOS CLE NOP CHI DAL DEN GSW HOU LAC LAL MIA MIL MIN BKN NYK ORL IND PHI PHX POR SAC SAS OKC TOR UTA MEM WAS DET CHA'.split(),1610612737))
def get(y):
 f=R/f'b{y}.gz'
 if not f.exists():
    tmp=f.with_suffix('.tmp')
    urllib.request.urlretrieve(f'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_pbp/nba_play_by_play_{y}.csv.gz',tmp)
    tmp.replace(f)
 return y,f
g=pd.read_csv(D/'games.gz')
past=[];files=[];out=[]
with ThreadPoolExecutor(2) as pool:
 for y,f in pool.map(get,range(2004,2028)):
    a=pd.read_csv(f,usecols='game_id team_id person_id shot_distance is_field_goal shot_value is_made_shot is_assisted is_pullup x_legacy y_legacy seconds_into_possession'.split(),low_memory=False)
    a=a[a.is_field_goal.eq(True)&a.shot_value.isin([2,3])].copy()
    a['team']=a.team_id.map(teams)
    a['game']=a.game_id
    a=a.merge(g[g.year==y][['game','team','post']],on=['game','team'],validate='m:1')
    v=a.shot_value;d=a.shot_distance
    a['corner']=(v==3)&a.y_legacy.le(89)&a.x_legacy.abs().ge(219)
    a['above']=(v==3)&~a.corner&d.lt(40)
    a['rim']=(v==2)&d.lt(4)
    a['mid']=(v==2)&((a.x_legacy.abs()>80)|(a.y_legacy>137.5))
    a['midpts']=2*a.mid*a.is_made_shot
    a['rimM']=a.rim&a.is_made_shot
    a['ass3']=(v==3)&a.is_assisted
    a['pull3']=(v==3)&a.is_pullup
    a['half']=v*a.is_made_shot*a.seconds_into_possession.ge(8)
    a['half3']=a.half*(v==3)
    a['zone']=np.select([a.rim,a.mid,v==2,a.corner,a.above],[0,1,2,3,4],default=5)
    if past:
        b=pd.concat(past[-3:]).groupby('zone').sum()
        a['xpts']=v*a.zone.map(b.m/b.n)
    else:a['xpts']=np.nan
    past.append(a[a.post==0].groupby('zone').is_made_shot.agg(m='sum',n='size'))
    z=a.groupby(['game','team'])
    t=z['corner above rim mid midpts rimM ass3 pull3 half half3 xpts'.split()].sum()
    t['dist']=z.shot_distance.mean()
    t['n']=z.size();t['made']=z.is_made_shot.sum()
    t=t.reset_index().merge(g[g.year==y][['game','team','fa','fm']],on=['game','team'])
    t=t[(t.n==t.fa)&(t.made==t.fm)]
    print(y,len(t),flush=True)
    files.append([y,hashlib.sha256(f.read_bytes()).hexdigest()])
    out.append(t)
pd.concat(out).to_csv(D/'zones.gz',index=False,compression='gzip')
pd.DataFrame(files,columns=['year','sha256']).to_csv(D/'pbp.csv',index=False)
