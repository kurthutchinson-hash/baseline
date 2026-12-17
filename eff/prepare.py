from pathlib import Path
import pandas as pd,numpy as np,json,hashlib
R=Path('research')
O=Path('eff/data')
O.mkdir(exist_ok=True)
g=pd.concat([pd.read_csv('bench/data/games.gz'),pd.read_csv('engine/data/games.csv.gz').query('year==2027')],ignore_index=True)
g=g.sort_values(['date','game'])
idx=['game','home']
assert not g.duplicated(idx).any()
ages=pd.read_csv(R/'ages.csv').drop_duplicates('personId').set_index('personId')
birth=pd.to_numeric(ages.birthDate.str[:4],errors='coerce')
rename=dict(field_goals_made='fm',field_goals_attempted='fa',three_pointers_made='m',three_pointers_attempted='a',free_throws_made='tm',free_throws_attempted='ta',rebounds_offensive='orb',rebounds_defensive='drb',assists='ast',turnovers='tov',blocks='blk',game_id='game',person_id='pid')
ps=[];ts=[]
for y in range(1997,2028):
 for t in (['p','t'] if y<2004 else ['p']):
    a=pd.read_csv(R/f'{t}{y}.csv',low_memory=False).rename(columns=rename)
    a['home']=(a.side=='home').astype(int)
    a=a[a.season_type_id.isin([2,4])]
    if t=='t':
        ts.append(a[idx+list(rename.values())[:-2]])
        continue
    a=a[a.minutes.notna()|(a.fa>0)|(a.ta>0)].copy()
    a['mins']=pd.to_numeric(a.minutes.str.split(':').str[0],errors='coerce').fillna(0)
    a['name']=a.first_name.fillna('')+' '+a.family_name.fillna('')
    a['birth']=a.pid.map(birth).fillna(0)
    ps.append(a[idx+['pid','name','birth','mins','fm','fa','m','a','tm','ta','tov']].fillna(0))
p=pd.concat(ps).merge(g[idx+['year','date','team','opp','post']],on=idx,validate='m:1')
p.to_csv(O/'players.gz',index=False,compression='gzip')
p[(p.year==2027)&(p.post==0)].assign(pts=lambda x:2*x.fm+x.m+x.tm).to_csv(O/'live.csv',index=False)
a=pd.read_csv(R/'ts.zip',compression=None,low_memory=False).rename(columns=dict(gameId='game',fieldGoalsMade='fm',fieldGoalsAttempted='fa',threePointersMade='m',threePointersAttempted='a',freeThrowsMade='tm',freeThrowsAttempted='ta',reboundsDefensive='drb',reboundsOffensive='orb',turnovers='tov',assists='ast',blocks='blk',benchPoints='bench',pointsFastBreak='fast',pointsFromTurnovers='offTO',pointsInThePaint='paint',pointsSecondChance='second'))
ts.append(a[idx+list(rename.values())[:-2]+['bench','fast','offTO','paint','second']])
t=pd.concat(ts).drop_duplicates(idx,keep='last')
backup=pd.read_csv(R/'t2026.csv').rename(columns=rename)
backup['home']=(backup.side=='home').astype(int)
t=pd.concat([t[t.fa.notna()],backup[idx+list(rename.values())[:-2]]]).drop_duplicates(idx)
g=g.merge(t,on=idx,how='left',validate='1:1')
print('gaps',g[g.fa.isna()].groupby('year').size().to_dict(),'score mismatch',(g.pts!=2*g.fm+g.m+g.tm).sum())
print('players',p.birth.gt(0).mean(),p.game.nunique(),g.game.nunique(),p.mins.mean())
for c in ['fm','fa','tm','ta','m','a']:
    v=p.groupby(idx)[c].sum().reindex(g.set_index(idx).index)
    print(c,v.isna().sum(),(v.to_numpy()!=g[c]).sum())
g.to_csv(O/'games.gz',index=False,compression='gzip')
inputs=[R/'ts.zip',R/'ages.csv',R/'p2027.csv',R/'t2026.csv']
(O/'sources.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs}))
