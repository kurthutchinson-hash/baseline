"""NBA forecasting. All years refer to the June ending the season."""
import numpy as np,pandas as pd
from pathlib import Path
from scipy.special import expit,softmax
from sklearn.linear_model import LogisticRegression
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
D=ROOT/'data'
games=pd.read_csv(D/'games.csv.gz')
players=pd.read_csv(D/'players.csv.gz')
east='ATL BOS BKN CHA CHI CLE DET IND MIA MIL NYK ORL PHI TOR WAS'.split()
teams=east+sorted(set(games.team)-set(east))
assert len(teams)==30
idx={t:i for i,t in enumerate(teams)}
features=['attack','defense','winrate','last_year','playoff_wins','own','against','absent','coach_form']
games['won']=(games.pts>games.allowed).astype(int)
coaches=pd.read_csv(D/'coaches.csv')
records=games[games.post==0].groupby(['year','team']).won.agg(['sum','size']).reset_index().merge(coaches)
@lru_cache(None)
def snapshot(y,cut=None):
 p=players[players.year==y]
 if cut is None:cut=int(p.cut.max())
 p=p[p.cut==cut].copy()
 assert p.team.nunique()==30
 s=games[(games.year==y)&(games.post==0)&(games.date<=cut)].copy()
 g=s.groupby('team')
 z=pd.DataFrame(index=pd.Index(teams,name='team'))
 z['wins']=g.won.sum();z['gp']=g.size();z['losses']=z.gp-z.wins
 z['margin']=g.pts.mean()-g.allowed.mean()
 past=records[records.year.between(y-3,y-1)].groupby('coach')[['sum','size']].sum()
 z['coach_form']=coaches[coaches.year==y].set_index('team').coach.map((past['sum']-.5*past['size'])/(past['size']+82)).fillna(0)
 z['winrate']=(z.wins/z.gp-.5)*10
 # Iterative opponent adjustment to ratings in points per 100 estimated possessions.
 M=pd.crosstab(s.team,s.opp).reindex(index=teams,columns=teams,fill_value=0).values/z.gp.values[:,None]
 avg=100*s.pts.sum()/s.pace.sum()
 a=100*g.pts.sum()/g.pace.sum()-avg
 b=avg-100*g.allowed.sum()/g.pace.sum()
 ha=(2*g.home.mean()-1)*1.1
 x=(a-ha).loc[teams].values;v=(b-ha).loc[teams].values
 o,d=x,v
 for _ in range(12):o,d=x+.75*M@d,v+.75*M@o
 z['attack']=o;z['defense']=d;z['sos']=M@(o+d)
 prev=games[(games.year==y-1)&(games.post==0)].groupby('team')
 z['last_year']=prev.pts.mean()-prev.allowed.mean()
 z['playoff_wins']=games[(games.year.between(y-2,y-1))&(games.post==1)].groupby('team').won.sum().reindex(teams,fill_value=0)
 z['own']=p.groupby('team').own.sum()/z.gp
 z['against']=p.groupby('team').against.first()/z.gp
 # Recent absence proxy, never a diagnosis.
 z['absent']=p[p.last5.eq(0)].groupby('team').pts.sum().reindex(teams,fill_value=0)/z.gp
 h=pd.crosstab(s.team,s.opp,values=s.pts-s.allowed,aggfunc='sum').reindex(index=teams,columns=teams).fillna(0).values
 n=M*z.gp.values[:,None]
 h=(h-(np.subtract.outer(o+d,o+d))*n)/(n+4)
 r=games[(games.year==y)&(games.date>cut)&(games.home==1)]
 return z,h,r
scale=np.array([5,5,2,5,10,2,2,4,0.1])
def design(z,h,i,j):
 f=z[features].values/scale
 return np.column_stack([np.ones(len(i)),f[i]-f[j],h[i,j]/5])
@lru_cache(None)
def trainset(y):
 z,h,r=snapshot(y)
 X=design(z,h,r.team.map(idx).values,r.opp.map(idx).values)
 if y==2020:X[r.date.values>=20200730,0]=0
 return X,r.won.values,r.post.values
def fit(y,shooting=True):
 X,t,b=[np.concatenate(a) for a in zip(*(trainset(k) for k in range(2007,y)))]
 if not shooting:X[:,[features.index(k)+1 for k in ("own","against")]]=0
 # Postseason games share base slopes, plus shrinkage toward regular-season slopes.
 Z=np.c_[X,X*b[:,None]]
 m=LogisticRegression(C=.035,fit_intercept=False,max_iter=500,tol=1e-8).fit(Z,t)
 c,r=np.split(m.coef_[0],2)
 return c,c+r
def fair(s):
 v=np.where(s>0,100/(100+s),-s/(100-s))
 return v/v.sum()
def champion(y):
 g=games[(games.year==y)&games.post.eq(1)]
 return g[g.won==1].iloc[-1].team
def test():
 log=[];futures=[]
 prices=pd.read_csv(D/'preseason.csv')
 for y in range(2013,2027):
  c,r=fit(y);no3=fit(y,False);X,t,b=trainset(y)
  for post,w in enumerate((c,r)):
   q=b==post;pred=expit(X[q]@w);actual=t[q]
   base=np.concatenate([trainset(k)[1][trainset(k)[2]==post] for k in range(2007,y)]).mean()
   log.append([y,post,len(pred),np.mean((actual-pred)**2),np.mean((actual-base)**2),np.mean((actual-expit(X[q]@no3[post]))**2),np.mean((pred>=.5)==actual),-np.mean(np.log(np.where(actual,pred,1-pred)))])
  if y in prices.year.values:
   from scipy.optimize import minimize_scalar
   # Separate, genuinely preseason title benchmark. Only previous full season margins.
   def prior(k):
    g=games[(games.year==k-1)&(games.post==0)].groupby('team')
    return (g.pts.mean()-g.allowed.mean()).loc[teams].values
   pairs=[(prior(k),idx[champion(k)]) for k in range(2007,y)]
   slope=minimize_scalar(lambda s:-sum(np.log(softmax(s*v)[i]) for v,i in pairs),bounds=(0,1),method='bounded').x
   model=softmax(prior(y)*slope)
   odds=prices[prices.year==y].set_index('team').loc[teams].american.values
   market=fair(odds);win=champion(y)
   for i,name in enumerate(teams):futures.append([y,name,odds[i],market[i],model[i],int(name==win)])
 return pd.DataFrame(log,columns='year postseason games brier home_brier no_shooting_brier accuracy logloss'.split()),pd.DataFrame(futures,columns='year team american market prior_model champion'.split())

def simulate(y,n,seed,cut=None,adjust=None,shooting=True):
 z,h,tail=snapshot(y,cut)
 z=z.copy()
 reg,post=fit(y,shooting)
 i,j=np.indices((30,30))
 X=design(z,h,i.ravel(),j.ravel())
 rng=np.random.default_rng(seed)
 boost=np.zeros(30)
 for t,pts in (adjust or {}).items():boost[idx[t]]=pts
 def prob(c):
  # Scenario change in margin, split between offense and defense.
  return expit((X@c).reshape(30,30)+np.subtract.outer(boost,boost)*(c[1]+c[2])/10)
 pr,pp=prob(reg),prob(post)
 if y==2027:
  s=pd.read_csv(D/'schedule.csv')
  remaining=s[s.date>(cut or games.date.max())].sort_values('date')
  pairs=list(zip(remaining.home.map(idx),remaining.away.map(idx)))
 else:
  s=tail[tail.post==0]
  pairs=list(zip(s.team.map(idx),s.opp.map(idx)))
 w=np.tile(z.wins.to_numpy(),(n,1)).astype(int)
 modern=y==2027
 if modern:
  played=games[(games.year==y)&(games.post==0)&(games.date<=(cut or games.date.max()))]
  head=np.zeros((n,30,30),dtype=np.uint8)
  for g in played[played.won==1].itertuples():head[:,idx[g.team],idx[g.opp]]+=1
 gp=z.gp.to_numpy().copy()
 for a,b in pairs:
  win=rng.random(n)<pr[a,b];w[:,a]+=win;w[:,b]+=~win;gp[[a,b]]+=1
  if modern:
   head[:,a,b]+=win;head[:,b,a]+=~win
 if y==2027:assert np.all(gp==82)
 score=w/gp+rng.random(w.shape)*1e-6
 row=np.arange(n)
 def game(a,b):
  home=rng.random(n)<pp[a,b]
  return np.where(home,a,b),np.where(home,b,a)
 def series(a,b):
  # Draw all seven. The team reaching four first also wins the padded series.
  wins=np.zeros(n,int)
  for home in (1,1,0,0,1,0,1):
   wins+=rng.random(n)<(pp[a,b] if home else 1-pp[b,a])
  return np.where(wins>=4,a,b)
 def freq(a):return np.bincount(a.ravel(),minlength=30)/n
 finalists=[]
 for side in (0,15):
  rank=np.argsort(-score[:,side:side+15],axis=1)+side
  sl=teams[side:side+15]
  if modern:
   ordered=w[row[:,None],rank]
   tied=np.diff(ordered)==0
   for k in range(14):
    isolated=tied[:,k].copy()
    if k:isolated &= ~tied[:,k-1]
    if k<13:isolated &= ~tied[:,k+1]
    l,r=rank[:,k],rank[:,k+1]
    flip=isolated & (head[row,l,r]<head[row,r,l])
    rank[flip,k:k+2]=rank[flip,k:k+2][:,::-1]
   z.loc[sl,'playin']=freq(rank[:,6:10])[side:side+15]
  if y>=2021:
   seven,loser=game(rank[:,6],rank[:,7]);winner,_=game(rank[:,8],rank[:,9])
   eight,_=game(loser,winner)
   rank[:,6]=seven;rank[:,7]=eight
  elif y==2020:
   a,b=rank[:,7],rank[:,8]
   rank[:,7]=np.where(((score[row,a]-score[row,b])*gp[a]<=4.001)&(game(a,b)[0]==b)&(game(b,a)[0]==b),b,a)
  z.loc[teams[side:side+15],'playoffs']=freq(rank[:,:8])[side:side+15]
  if modern:
   for k in range(8):z.loc[sl,'seed'+str(k+1)]=freq(rank[:,k])[side:side+15]
  seedrank=np.argsort(rank,axis=1)
  if modern:seedrank[row[:,None],rank[:,:8]-side]=np.arange(8)
  def higher(a,b):
   first=seedrank[row,a-side]<seedrank[row,b-side]
   return series(np.where(first,a,b),np.where(first,b,a))
  q=[series(rank[:,k],rank[:,7-k]) for k in range(4)]
  left,right=higher(q[0],q[3]),higher(q[1],q[2])
  z.loc[sl,'conf_finals']=(freq(left)+freq(right))[side:side+15]
  finalists.append(higher(left,right))
 a,b=finalists
 first=score[row,a]>score[row,b]
 if modern:
  first=np.where((w[row,a]==w[row,b])&(head[row,a,b]!=head[row,b,a]),head[row,a,b]>head[row,b,a],first)
  assert np.allclose(z.playin.sum(),8) and np.allclose(z.conf_finals.sum(),4)
  assert np.allclose(z[['seed'+str(k) for k in range(1,9)]].sum(axis=1),z.playoffs)
 z['projected_wins']=w.mean(0);z['finals']=freq(a)+freq(b)
 z['title']=freq(series(np.where(first,a,b),np.where(first,b,a)))
 assert np.allclose(z[['playoffs','finals','title']].sum(),[16,2,1])
 assert (z.playoffs>=z.finals).all() and (z.finals>=z.title).all()
 return z
