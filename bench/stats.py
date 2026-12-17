from datetime import datetime,timezone,timedelta
from collections import defaultdict
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binomtest
from functools import lru_cache
def board(prices,universe):
 if set(prices)!=set(universe):return None
 a=np.array([prices[t] for t in universe],float)
 if not np.isfinite(a).all() or (abs(a)<100).any():raise ValueError("invalid prices")
 p=np.array([100/(x+100) if x>0 else -x/(100-x) for x in a])
 exponent=brentq(lambda b:sum(p**b)-1,.001,100)
 return dict(raw=p.tolist(),proportional=(p/p.sum()).tolist(),power=(p**exponent).tolist(),overround=p.sum()-1)
def classify(x,end,complete):
 if not complete or not x.get('effective') or not x.get('verified_cut'):return 'D',None
 stamp=datetime.fromisoformat(x['effective'])
 if stamp.tzinfo is None or x.get('in_progress'):return 'D',None
 age=(end-stamp).total_seconds()/3600
 if age<0:return 'D',None
 if x.get('same_window') and age<=24:return 'A',age
 return ('B' if age<=72 else 'C' if age<=168 else 'D'),age
def consensus(boards,teams):
 # One board per sportsbook, all at the same completed-game cutoff.
 assert len({b['verified_cut'] for b in boards})==1
 assert len({b['book'] for b in boards})==len(boards)
 rows=[board(b['prices'],teams) for b in boards]
 assert all(rows)
 return {k:np.mean([b[k] for b in rows],axis=0).tolist() for k in ('proportional','power')}
def metrics(p,w,n=50000):
 p=np.asarray(p,float)
 assert len(p)==30 and np.isclose(p.sum(),1) and (p>=0).all()
 v=p[w];above=int((p>v).sum());ties=int((p==v).sum())
 q=(n*p+.5)/(n+15)
 return dict(top1=max(0,min(1,(1-above)/ties)),top3=max(0,min(1,(3-above)/ties)),top5=max(0,min(1,(5-above)/ties)),
 rank=above+(ties+1)/2,mrr=float(np.mean(1/np.arange(above+1,above+1+ties))),prob=float(v),
 brier=float(p@p-2*v+1),loss=float(-np.log(q[w])))
def calibration(rows):
 p=np.concatenate([v for v,w in rows]);y=np.concatenate([np.eye(30)[w] for v,w in rows])
 b=np.digitize(p,[.01,.025,.05,.1,.2,.3,.5,.75])
 bins=[]
 for i in sorted(set(b)):
    a=b==i
    bins.append(dict(p=float(p[a].mean()),observed=float(y[a].mean()),n=int(a.sum()),wins=int(y[a].sum())))
 return dict(bins=bins,ece=sum(abs(v['p']-v['observed'])*v['n'] for v in bins)/len(p))
@lru_cache(None)
def samples(n):
 return np.random.default_rng(20261217).multinomial(n,[1/n]*n,size=10000)/n
def summary(rows):
 if not rows:return None
 rr=[metrics(p,w) for p,w in rows]
 a=np.array([list(r.values()) for r in rr]);avg=a.mean(0)
 ci=np.percentile(samples(len(a))@a,[2.5,97.5],axis=0)
 return dict(n=len(rows),**dict(zip(rr[0],avg)),median=float(np.median(a[:,3])),ci=dict(zip(rr[0],ci.T.tolist())) if len(a)>1 else {},**calibration(rows))
def compare(pairs,family=8):
 # Average paired differences within each season before resampling seasons.
 by=defaultdict(list);fav=[]
 for year,p,q,w in pairs:
    a,b=metrics(p,w),metrics(q,w)
    by[year].append([a[k]-b[k] for k in ['brier','loss','rank','top1']])
    if a['top1'] in (0,1) and b['top1'] in (0,1):fav.append(a['top1']-b['top1'])
 result=dict(n=len(by),verdict='Insufficient historical data')
 if not by:return result
 a=np.array([np.mean(g,axis=0) for g in by.values()])
 boot=samples(len(a))@a
 lo,hi=np.percentile(boot,[2.5,97.5],axis=0)
 for i,k in enumerate(['brier','loss','rank','top1']):
    result[k]=[float(a[:,i].mean()),float(lo[i]),float(hi[i])] if len(a)>1 else [float(a[:,i].mean()),None,None]
 if len(by)==len(pairs):
    diff=[v for v in fav if v!=0]
    result['favoriteP']=float(binomtest(diff.count(1),len(diff)).pvalue) if diff else 1.
 if len(by)>=10:
    result['verdict']='No statistically established difference'
    low,high=np.percentile(boot,[2.5/family,100-2.5/family],axis=0)
    if max(high[:2])<0:result['verdict']='Baseline statistically superior'
    if min(low[:2])>0:result['verdict']='Vegas statistically superior'
    result['simultaneous']=[low[:2].tolist(),high[:2].tolist()]
 return result
def disagreements(records):
 output=[]
 for t in [.02,.05,.10,.15]:
    for sign in [1,-1]:
        subset=[r for r in records if sign*(r['baseline']-r['market'])>=t]
        output.append(dict(threshold=t*sign,n=len(subset),**{key:float(np.mean([r[key] for r in subset])) if subset else None for key in ['baseline','market','won','cf','finals','playoff']}))
 return output
