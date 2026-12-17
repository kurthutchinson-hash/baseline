"""Rebuild compact inputs from Eoin Moore's TeamStatistics and PlayerStatistics CSVs."""
import pandas as pd, numpy as np,sys
from pathlib import Path
D=Path(__file__).parent/'data'
teams='ATL BOS CLE NOP CHI DAL DEN GSW HOU LAC LAL MIA MIL MIN BKN NYK ORL IND PHI PHX POR SAC SAS OKC TOR UTA MEM WAS DET CHA'.split()
ids=dict(enumerate(teams,1610612737))
def prep(t,p):
 d=pd.read_csv(t,low_memory=False)
 d=d[(d.gameId.between(20300000,22699999)|d.gameId.between(40300000,42599999))&d.fieldGoalsAttempted.notna()].copy()
 d['team']=d.teamId.map(ids);d['opp']=d.opponentTeamId.map(ids)
 d['year']=d.gameId//100000%100+2001
 d['date']=d.gameDateTimeEst.str[:10].str.replace('-','').astype(int)
 d['post']=(d.gameId>=40000000).astype(int)
 d['poss']=d.fieldGoalsAttempted+.44*d.freeThrowsAttempted-d.reboundsOffensive+d.turnovers
 d['pace']=d.groupby('gameId').poss.transform('mean')
 d=d.sort_values(['date','gameId']);assert d.groupby('gameId').size().eq(2).all()
 d['game']=d.gameId;d['pts']=d.teamScore;d['allowed']=d.opponentScore
 d['threes']=d.threePointersMade;d['att']=d.threePointersAttempted
 stat='year date game post team opp home pts allowed pace threes att'.split()
 d=d[stat].copy()
 for c in 'home pts allowed threes att'.split():d[c]=d[c].astype(int)
 if str(p).endswith('.pkl'):a=pd.read_pickle(p)
 else:
  cols='firstName home lastName personId gameId playerteamId opponentteamId threePointersAttempted threePointersMade numMinutes points'.split()
  a=pd.concat(f[f.gameId.between(20300000,22699999)] for f in pd.read_csv(p,usecols=cols,chunksize=100000,low_memory=False))
 a=a.rename(columns=dict(gameId='game',threePointersAttempted='att',threePointersMade='made',numMinutes='mins',personId='pid'))
 a=a.merge(d[["game","home","team","opp"]],on=["game","home"],validate="many_to_one")
 a['name']=a.firstName.fillna('')+' '+a.lastName.fillna('')
 a=a.merge(d[d.home==1][['game','date','year']],on='game',validate='many_to_one')
 a=a[(a.mins.fillna(0)>0)|(a.att>0)|(a.points>0)].copy()
 a[['made','att']]=a[['made','att']].fillna(0)
 hist=a.groupby(['year','pid'])[['made','att']].sum()
 def lineup(y,cut):
  b=a[(a.year==y)&(a.date<=cut)].copy()
  prev=hist.loc[y-3:y-1].groupby('pid').sum()
  b=b.join(prev.add_prefix('old_'),on='pid').fillna({'old_att':0,'old_made':0})
  b['rate']=(b.old_made+b.groupby('pid').made.transform('sum'))/(b.old_att+b.groupby('pid').att.transform('sum')).clip(lower=1)
  b['diff']=3*(b.rate*b.att-b.made)
  last=d[(d.year==y)&(d.date<=cut)&(d.post==0)].groupby('team').tail(5)
  # A team plays at most once on a date. Count its own last five games only.
  b['recent']=(b.date>=b.team.map(last.groupby('team').date.min())).astype(int)
  z=b.groupby(['team','pid','name']).agg(gp=('game','size'),last5=('recent','sum'),minutes=('mins','sum'),pts=('points','sum'),m=('made','sum'),a=('att','sum'),prior_m=('old_made','first'),prior_a=('old_att','first'),own=('diff','sum')).reset_index()
  z['against']=z.team.map(-b.groupby('opp')['diff'].sum())
  z['year']=y;z['cut']=cut
  return z
 ls=[]
 for y in range(2007,2028):
  s=d[(d.year==y)&(d.post==0)]
  cuts=[s.date.iloc[759]] if y<2027 else [20261214,s.date.max()]
  for cut in sorted(set(cuts)):
   z=lineup(y,cut);r=s[s.date<=cut].groupby('team').att.sum()-z.groupby('team').a.sum()
   if r.abs().sum()>0:print('Attempt residual',y,r.abs().sum())
   ls.append(z)
 pd.concat(ls).to_csv(D/'players.csv.gz',index=False,float_format='%.6f')
 d.to_csv(D/'games.csv.gz',index=False,float_format='%.2f')
if __name__=='__main__':prep(*sys.argv[1:])
