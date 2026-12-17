"""Prepare aligned player and team histories. Run from release root."""
from pathlib import Path
import pandas as pd,numpy as np,hashlib,json
R=Path("research")
O=Path("bench/data")
O.mkdir(exist_ok=True)
codes="ATL BOS CLE NOP CHI DAL DEN GSW HOU LAC LAL MIA MIL MIN BKN NYK ORL IND PHI PHX POR SAC SAS OKC TOR UTA MEM WAS DET CHA".split()
ids=dict(enumerate(codes,1610612737))
alias=dict(NJN="BKN",VAN="MEM",CHH="NOP",NOH="NOP",SEA="OKC",WSB="WAS",PHO="PHX")
elo=pd.read_csv(R/'elo.csv',low_memory=False)
elo=elo[elo.year_id.between(1997,2003)&(elo.game_location!='A')].copy()
elo['date']=pd.to_datetime(elo.date_game,format='%m/%d/%Y').dt.strftime('%Y%m%d').astype(int)
elo['team']=elo.team_id.replace(alias)
elo['opp']=elo.opp_id.replace(alias)
elo['year']=elo.year_id
elo['allowed']=elo.opp_pts
g=pd.read_csv('engine/data/games.csv.gz')
prev=[]
players=[]
manifest={}
def record(path,url):
 manifest[path.name]=dict(url=url,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
record(R/'elo.csv','https://raw.githubusercontent.com/fivethirtyeight/data/master/nba-elo/nbaallelo.csv')
for y in range(1997,2027):
 for k,kind in ([('t','team'),('p','player')] if y<2004 else [('p','player')]):
    path=R/f'{k}{y}.csv'
    record(path,f'https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_{kind}_boxscores/{kind}_boxscores_{y}.csv')
    x=pd.read_csv(path,low_memory=False).rename(columns={'game_id':'game','points':'pts','three_pointers_made':'m','three_pointers_attempted':'a','person_id':'pid'})
    x['team']=x.team_id.map(ids).replace({'CHA':'NOP'})
    x['home']=(x.side=='home').astype(int)
    x['year']=y
    if k=='t':
        x=x[x.season_type_id.isin([2,4])].copy()
        x['post']=(x.season_type_id==4).astype(int)
        x['poss']=x.field_goals_attempted+.44*x.free_throws_attempted-x.rebounds_offensive+x.turnovers
        x['pace']=x.groupby('game').poss.transform('mean')
        x=x.merge(x[['game','home','team','pts']].assign(home=1-x.home).rename(columns={'team':'opp','pts':'allowed'}),on=['game','home'],validate='1:1')
        keys=['year','team','opp','pts','allowed']
        z=x[x.home==1].merge(elo[keys+['date']],on=keys,how='left')
        z=z.sort_values(['game','date']).drop_duplicates('game')
        z.loc[z.game==29600725,'date']=19970216
        z.loc[z.game==29600070,'date']=19961110
        print('dates',y,len(z),z.date.isna().sum(),flush=True)
        x=x.merge(z[['game','date']],on='game')
        x=x.dropna(subset=['date']).rename(columns={'m':'threes','a':'att'})
        prev.append(x[g.columns])
    else:
        x=x[(x.season_type_id==2)&(x.minutes.notna()|(x.pts>0)|(x.a>0))].copy()
        players.append(x[['year','game','home','pid','pts','m','a']].fillna(0).astype(int))
g=pd.concat(prev+[g[g.year<=2026]],ignore_index=True).sort_values(['date','game'])
g.date=g.date.astype(int)
# Correct two impossible draws corroborated by player totals and the independent game log.
for game,team,pts in [(20400090,'TOR',102),(21000028,'MEM',91)]:
 g.loc[(g.game==game)&(g.team==team),'pts']=pts
 g.loc[(g.game==game)&(g.opp==team),'allowed']=pts
assert not g.duplicated(['team','date']).any() and (g.pts!=g.allowed).all()
p=pd.concat(players,ignore_index=True)
p=p.merge(g[['year','game','home','date','team','opp']],on=['year','game','home'],validate='m:1')
s=p.groupby(['year','game','home']).a.sum().reindex(g[g.post==0].set_index(['year','game','home']).index)
print('missing',s.isna().groupby(level=0).sum().to_dict(),'errors',(g[g.post==0].set_index(['year','game','home']).att-s).abs().groupby(level=0).sum().to_dict())
g.to_csv(O/'games.gz',index=False,compression={'method':'gzip','mtime':0})
p.to_csv(O/'players.gz',index=False,compression={'method':'gzip','mtime':0})
(O/'sources.json').write_text(json.dumps(manifest,indent=2))

