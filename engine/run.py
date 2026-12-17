from model import *
import argparse,json
parser=argparse.ArgumentParser(description='Run the forecast and build an offline dashboard')
parser.add_argument('--sims',type=int,default=50000)
parser.add_argument('--seed',type=int,default=20261216)
parser.add_argument('--adjust',action='append',default=[],help='Scenario TEAM=points per game, e.g. MIA=1.5')
parser.add_argument('--test',action='store_true',help='Replay 2013–26 with expanding training windows')
args=parser.parse_args()
assert args.sims>0
adj={k:float(v) for k,v in (s.split('=') for s in args.adjust)}
out=ROOT/('scenario' if adj else 'results');out.mkdir(exist_ok=True)
n=args.sims
board=pd.read_csv(D/'market.csv',index_col='team').loc[teams]
base=simulate(2027,n,args.seed,20261214)
assert (board.w==base.wins).all() and (board.l==base.losses).all()
z=simulate(2027,n,args.seed,adjust=adj)
z["no_shooting_title"]=simulate(2027,n,args.seed,adjust=adj,shooting=False).title
z['market']=fair(board.american.values);z['american']=board.american
z['matched']=base.title;z['gap']=z.matched-z.market
z['scenario']=pd.Series(adj,dtype=float).reindex(teams,fill_value=0)
z=z.sort_values('title',ascending=False)
z.to_csv(out/'forecast.csv',float_format='%.7f')
p=players[players.cut==players.cut.max()].copy()
p['ppg_change']=p.own/p.team.map(z.gp)
p['current_pct']=p.m/p.a.replace(0,np.nan);p['prior_pct']=p.prior_m/p.prior_a.replace(0,np.nan)
p=p.drop(columns=['against','own','minutes']).sort_values('a',ascending=False)
p.to_csv(out/'shooters.csv',index=False,float_format='%.6f')
reg,post=fit(2027)
pd.DataFrame(dict(feature=['home']+features+['matchup'],regular=reg,playoffs=post)).to_csv(out/'coefficients.csv',index=False)
print(z[['wins','losses','projected_wins','playoffs','finals','title','matched','market']].head(14).round(5).to_string())
if args.test:
 scores,pre=test()
 scores.to_csv(out/'game_tests.csv',index=False);pre.to_csv(out/'preseason_tests.csv',index=False)
 replay=[]
 for y in range(2013,2027):
  x=simulate(y,10000,args.seed+y)
  x['year']=y;x['champion']=(x.index==champion(y)).astype(int)
  replay.append(x[['year','title','champion']])
 replay=pd.concat(replay);replay.to_csv(out/'title_tests.csv')
 def brier(df,col):return ((df[col]-df.champion)**2).groupby(df.year).sum().mean()
 stats={'replay':brier(replay,'title'),'prior':brier(pre,'prior_model'),'vegas':brier(pre,'market')}
 for label,g in scores.groupby('postseason'):
  stats[str(label)]={k:float(np.average(g[k],weights=g.games)) for k in ['accuracy','brier','home_brier','no_shooting_brier','logloss']}
  stats[str(label)]['games']=int(g.games.sum())
 (out/'metrics.json').write_text(json.dumps(stats,indent=2));print(stats)
metrics=json.loads((ROOT/'results/metrics.json').read_text()) if (ROOT/'results/metrics.json').exists() else {}
html=(ROOT/'template.html').read_text().replace('@@DATA@@',z.reset_index().to_json(orient='records')).replace('@@PLAYERS@@',p.to_json(orient='records')).replace('@@METRICS@@',json.dumps(metrics)).replace('@@COUNT@@',f'{n:,}').replace('@@ADJ@@',str(adj) if adj else 'Base case').replace('@@DATE@@',str(games.date.max()))
(out/'NBA-Forecast.html').write_text(html,encoding='utf-8')
