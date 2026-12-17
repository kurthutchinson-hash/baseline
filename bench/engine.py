"""Independent checkpoint fits. The scoring module alone consumes outcomes."""
import json,hashlib,ctypes,os,sys,datetime as dt,time
from pathlib import Path
from functools import lru_cache
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
R=Path(__file__).resolve().parent
D=R/'data'
teams='ATL BOS BKN CHA CHI CLE DET IND MIA MIL NYK ORL PHI TOR WAS DAL DEN GSW HOU LAC LAL MEM MIN NOP OKC PHX POR SAC SAS UTA'.split()
ix={t:i for i,t in enumerate(teams)}
games=pd.read_csv(D/'games.gz')
games['won']=(games.pts>games.allowed).astype(int)
regular={y:g for y,g in games[games.post==0].groupby('year')}
seasons={y:g for y,g in games.groupby('year')}
coach=pd.read_csv(R.parent/'engine/data/coaches.csv')
rec=games[games.post==0].groupby(['year','team']).won.agg(['sum','size']).reset_index().merge(coach)
def players():
 global boxes,hist
 p=pd.read_csv(D/'players.gz')
 boxes={y:g for y,g in p.groupby('year')}
 hist=p.groupby(['year','pid'])[['m','a']].sum()
steps=['10','25','41','60']
stages=steps+['pre','end','playoffs']
version='WF-3'
features=['win','net','attack','defense','margin','sos','remaining','home','road','prior','experience','coach','own','against','absence','continuity']
scale=np.array([.2,10,5,5,10,5,5,.25,.25,5,10,.1,2,2,4,.25])
variants=dict(A=['win'],B=['net'],C=['attack','defense'])
for v,exclude in zip('DEFGH',[[],['own','against'],['absence'],['coach'],['experience']]):
 variants[v]=[f for f in features if f not in exclude+['net']]
def day(val,n):return int((pd.Timestamp(str(val))+pd.Timedelta(days=n)).strftime('%Y%m%d'))
def cutoff(y,k):
 g=regular[y]
 if k=='pre':return day(g.date.min(),-1)
 if k=='end':return int(g.date.max())
 if k=='playoffs':return day(seasons[y].query('post==1').date.min(),-1)
 if k.startswith('@'):return int(k[1:])
 target=int(k.lstrip('%'))*g.team.nunique()/2
 if k.startswith('%'):target*=({2012:66,2021:72}.get(y,82)/82)
 return int(g.date.iloc[int(np.ceil(target))*2-1])
def fixture(y,cut):
 g=regular[y]
 if y==2020 and cut<20200312:
    # Before suspension, use only the games already played and the 41/41 home-road plan.
    s=g[g.date<=cut]
    h=np.repeat(np.arange(30),41-s.groupby('team').home.sum().reindex(teams,fill_value=0).values)
    a=np.repeat(np.arange(30),41-s[s.home==0].groupby('team').size().reindex(teams,fill_value=0).values)
    rng=np.random.default_rng(2020+cut)
    rng.shuffle(a)
    for i in np.flatnonzero(a==h):
        j=rng.choice(np.flatnonzero((h!=a[i])&(a!=h[i])))
        a[i],a[j]=a[j],a[i]
    return np.stack([h,a],1).astype('i')
 f=g[(g.home==1)&(g.date>cut)][['team','opp']].copy()
 if y>=2024 and cut<(y-1)*10000+1125:
    # Thirty flexible Cup-week games are assigned later. Use a fixed cycle
    # in each conference, with one home and one away slot per franchise.
    f=f[g.loc[f.index,'game']%100000<=1200]
    rng=np.random.default_rng(80000+y)
    for start in [0,15]:
        order=rng.permutation(np.arange(start,start+15))
        for a,b in zip(order,np.roll(order,1)):f.loc[-1-int(a)]=[teams[a],teams[b]]
 if y==2013 and cut<20130416:f.loc[-1]=['BOS','IND']
 return np.array([[ix[a],ix[b]] for a,b in f.values],dtype='i').reshape(-1,2)
def frame(y,cut):
 g=regular[y];s=g[g.date<=cut];g=s.groupby('team')
 z=pd.DataFrame(index=pd.Index(teams,name='team'))
 z['gp']=g.size().reindex(teams,fill_value=0)
 z['wins']=g.won.sum().reindex(teams,fill_value=0)
 z['win']=g.won.mean()-.5
 z['margin']=g.pts.mean()-g.allowed.mean()
 for i,k in enumerate(['road','home']):z[k]=s[s.home==i].groupby('team').won.mean()-.5
 z['net']=100*(g.pts.sum()-g.allowed.sum())/g.pace.sum()
 def matrix(data,weight):
    m=np.zeros((30,30));np.add.at(m,(data.team.map(ix).values.astype(int),data.opp.map(ix).values.astype(int)),weight);return m
 n=matrix(s,1);M=n/z.gp.clip(lower=1).values[:,None]
 avg=100*s.pts.sum()/max(1,s.pace.sum())
 ha=(2*g.home.mean()-1)*1.1
 x=(100*g.pts.sum()/g.pace.sum()-avg-ha).reindex(teams).fillna(0).values
 v=(avg-100*g.allowed.sum()/g.pace.sum()-ha).reindex(teams).fillna(0).values
 o,d=x,v
 for _ in range(12):o,d=x+.75*M@d,v+.75*M@o
 z['attack']=o;z['defense']=d;z['sos']=M@(o+d)
 pairs=fixture(y,cut)
 rem=np.zeros((30,30));np.add.at(rem,(pairs[:,0],pairs[:,1]),1);rem+=rem.T.copy()
 z['remaining']=(rem@(o+d))/rem.sum(1).clip(1)
 prev=regular[y-1].groupby('team')
 z['prior']=prev.pts.mean()-prev.allowed.mean()
 past=rec[rec.year.between(y-3,y-1)].groupby('coach')[['sum','size']].sum()
 z['coach']=coach[coach.year==y].set_index('team').coach.map((past['sum']-.5*past['size'])/(past['size']+82))
 z['experience']=games[games.year.between(y-2,y-1)&(games.post==1)].groupby('team').won.sum()
 p=boxes[y];p=p[p.date<=cut].copy()
 a=hist.loc[y-3:y-1].groupby('pid').sum()
 p=p.join(a.add_prefix('old_'),on='pid').fillna({'old_m':0,'old_a':0})
 group=p.groupby('pid')
 p['expected']=(p.old_m+group.m.transform('sum'))/(p.old_a+group.a.transform('sum')).clip(lower=1)
 p['diff']=3*(p.a*p.expected-p.m)
 z['own']=p.groupby('team')['diff'].sum()/z.gp
 z['against']=-p.groupby('opp')['diff'].sum()/z.gp
 p['recent']=p.date>=p.team.map(g.tail(5).groupby('team').date.min())
 b=p.groupby(['team','pid']).agg(gp=('date','size'),last5=('recent','sum'),pts=('pts','sum'),m=('m','sum'),a=('a','sum'),prior_m=('old_m','first'),prior_a=('old_a','first'),rate=('expected','first')).reset_index()
 z['absence']=b[b.last5==0].groupby('team').pts.sum()/z.gp
 returning=boxes[y-1][['team','pid']].drop_duplicates()
 z['continuity']=b.merge(returning).groupby('team').gp.sum()/b.groupby('team').gp.sum()-.5
 h=(matrix(s,(s.pts-s.allowed).values)-np.subtract.outer(o+d,o+d)*n)/(n+4)
 z=z.fillna(0)
 return z,h,pairs,matrix(s,s.won.values).astype('i'),b
def design(z,h,i,j):
 f=z[features].values/scale
 return np.column_stack([np.ones(len(i)),f[i]-f[j],h[i,j]/5])
def examples(y,cut,z,h):
 g=seasons[y];g=g[(g.date>cut)&(g.home==1)]
 X=design(z,h,g.team.map(ix).values,g.opp.map(ix).values)
 if y==2020:X[g.date.values>=20200730,0]=0
 return X,g.won.values,g.post.values
def fit(training,y,variant):
 assert max(training)<y and len(training)>=5
 X,t,b=[np.concatenate(x) for x in zip(*training.values())]
 cols=[0]+[features.index(f)+1 for f in variants[variant]]+([X.shape[1]-1] if variant in 'DEFGH' else [])
 X=X[:,cols]
 Z=np.c_[X,X*b[:,None]]
 model=LogisticRegression(C=.035,fit_intercept=False,max_iter=500,tol=1e-8).fit(Z,t)
 c,r=np.split(model.coef_[0],2)
 return cols,c,c+r
def fixed_playin(year):
 g=pd.read_csv(D/'playin.csv')
 g=g[g.year==year]
 out=[]
 for side in [0,1]:
    a=g[g.team.map(ix)//15==side]
    if year==2020:
        rec=regular[year].groupby('team').won.mean().reindex(teams[15*side:15*side+15]).sort_values(ascending=False)
        out.extend([ix[rec.index[6]],ix[a.loc[a.points.idxmax()].team if len(a) else rec.index[7]]])
    else:
        assert a.game_id.nunique()==3
        out.extend([ix[q.loc[q.points.idxmax()].team] for _,q in list(a.groupby('game_id'))[::2]])
 return out
def simulate(year,stage,cut,n,seed,frame_data,model):
 z,h,pairs,played,_=frame_data
 i,j=np.indices((30,30));cols,c,r=model
 X=design(z,h,i.ravel(),j.ravel())[:,cols]
 bubble=year==2020 and cut>=20200730
 if bubble:X[:,0]=0
 pr,pp=expit(X@c),expit(X@r)
 assert np.isfinite(pr).all() and np.isfinite(pp).all()
 out=np.zeros((30,14))
 fixed=stage=='playoffs' and year>=2020
 schedule=np.append(pairs.ravel(),fixed_playin(year) if fixed else []).astype('i')
 args=[schedule,np.ascontiguousarray(played),pr,pp,out]
 lib=ctypes.CDLL(str(R/'sim.so'))
 lib.paths.restype=None
 lib.paths(year,int(bubble)+2*int(fixed),n,ctypes.c_uint64(seed),len(pairs),*[ctypes.c_void_p(a.ctypes.data) for a in args])
 out/=n
 assert np.allclose(out[:,3:6].sum(0),[16,2,1]) and np.allclose(out[:,6:].sum(1),out[:,3])
 assert np.allclose(out[:,0]+out[:,1],z.gp+np.bincount(pairs.ravel(),minlength=30))
 return out
def pack(f):return json.loads(f.to_json(orient='records',double_precision=8))
def stages_for(y):
 return stages+(['%'+k for k in steps] if y in (2012,2021) else [])
def write(path,obj):
 path.with_suffix('.part').write_text(json.dumps(obj,separators=(',',':'),allow_nan=False))
 path.with_suffix('.part').replace(path)
def main():
 players()
 n=int(os.getenv('TRIALS','50000'))
 root=Path(os.environ.get('OUT','/models/bench'))/f'{version}-{n}'
 root.mkdir(exist_ok=True,parents=True)
 start=time.time()
 digest=hashlib.sha256()
 for file in [R/'engine.py',R/'sim.cpp',*sorted(D.glob('*.gz')),D/'playin.csv',R.parent/'engine/data/coaches.csv']:digest.update(file.read_bytes())
 key=digest.hexdigest()
 if (root/'hash').exists():assert (root/'hash').read_text()==key,'change version for revised inputs'
 else:(root/'hash').write_text(key)
 for k in stages+['%'+v for v in steps]+sys.argv[1:]:
    training={}
    for y in range(2000,2027):
        stage=k
        if k.startswith('@'):
            if int(k[1:5]) not in (y-1,y):continue
            if not cutoff(y,'pre')<=int(k[1:])<=cutoff(y,'end'):continue
            # Train at the same league progress in each prior season.
            count=len(regular[y][regular[y].date<=int(k[1:])])
            training={}
            for yy in range(2000,y):
                dd=int(regular[yy].date.iloc[min(len(regular[yy]),count)-1]) if count else cutoff(yy,'pre')
                training[yy]=examples(yy,dd,*frame(yy,dd)[:2])
        cut=cutoff(y,k)
        obj=frame(y,cut);z,h,pairs,played,b=obj
        if y>=2007 and (k in stages_for(y) or k.startswith('@')):
            tag=f'{y}-{stage}'
            snap=root/(tag+'.json')
            if not snap.exists():
                write(snap,dict(year=y,stage=k,cut=cut,teams=pack(z.reset_index()),players=pack(b),head=h.tolist(),remaining=len(pairs),source=key))
            seed=1000000*y+cut%10000
            for variant in os.getenv('VARIANTS','DABCEFGH'):
                dest=root/(tag+'-'+variant+'.json')
                if dest.exists():continue
                model=fit(training,y,variant)
                if os.getenv('REUSE_WF2') and not k.startswith('@') and not (y>=2024 and k in ['pre','10']):
                    old=root.parent/f'WF-2-{n}'
                    assert (old/'hash').read_text()==os.environ['REUSE_WF2']
                    prior=json.loads((old/dest.name).read_text())
                    assert prior['cut']==cut and prior['columns']==model[0] and np.array_equal(prior['reg'],model[1]) and np.array_equal(prior['post'],model[2])
                    assert json.loads((old/snap.name).read_text())['teams']==pack(z.reset_index())
                    write(dest,dict(prior,reused='WF-2'))
                    continue
                values=simulate(y,stage,cut,n,seed,obj,model)
                write(dest,dict(year=y,stage=k,cut=cut,model=variant,train=[min(training),max(training)],seed=seed,n=n,values=values.tolist(),columns=model[0],reg=model[1].tolist(),post=model[2].tolist(),made=dt.datetime.now(dt.timezone.utc).isoformat()))
                print(json.dumps(dict(season=y,point=k,model=variant,elapsed=round(time.time()-start,2))),flush=True)
        training[y]=examples(y,cut,z,h)
if __name__=='__main__':main()
