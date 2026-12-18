from pathlib import Path
import sys,json,ctypes,os
import numpy as np,pandas as pd
from sklearn.linear_model import Ridge
from scipy.special import ndtr,expit
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'bench'))
import engine as e
extra='corr2 corr3 corrf share rate volume hhi two free reb turn speed dr blocks bad floor ceil sd excess dep oefg orate ofree forced unc2 unc3 uncf opp2 opp3 oppf inter'.split()
def inputs(y,k):
    stage=Path(os.environ['EFF_STAGE']) if os.getenv('EFF_STAGE') and y==2027 else None
    if y<2027:
        cut=e.cutoff(y,k)
        obj=e.frame(y,cut)
    else:
        g=pd.read_csv(stage/'games.gz' if stage else R.parent/'engine/data/games.csv.gz').query('year==2027').copy()
        g['won']=(g.pts>g.allowed).astype(int)
        e.regular[y]=g
        e.boxes[y]=pd.read_csv(stage/'live.csv' if stage else R/'data/live.csv')
        cut=int(g.date.max())
        sched=pd.read_csv(R.parent/'engine/data/schedule.csv').query('date>@cut')
        fixture=e.fixture
        e.fixture=lambda *args:np.array([[e.ix[t.home],e.ix[t.away]] for t in sched.itertuples()],dtype='i')
        obj=e.frame(y,cut)
        e.fixture=fixture
    z,h,pairs,played,b=obj
    t=pd.read_csv((stage or R/'cache')/f'{y}-{k}.csv',index_col=0).reindex(e.teams).fillna(0)
    assert np.allclose(t.gp,z.gp)
    parts=t[extra].copy()
    if os.getenv("QUALITY"):
        zone=pd.read_csv(stage/'zone-features.csv' if stage else R/'data/zone-features.csv')
        parts=parts.join(zone[(zone.year==y)&(zone.stage==int(k))].set_index('team')[['location','againstLocation','rimAllow','halfShare']])
        parts=parts.fillna(parts.mean()).fillna(0)
    other=parts.values
    other=(other-other.mean(0))/(other.std(0)+1e-8)
    def design(i,j,post):
        core=e.design(z,h,i,j)
        core=core[:,[0]+[e.features.index(c)+1 for c in e.variants['E']]+[core.shape[1]-1]]
        variance=other[i]+other[j]
        return core,other[i]-other[j],np.c_[post,variance],post
    i,j=np.indices((30,30))
    pred=[design(i.flatten(),j.flatten(),np.full(900,n)) for n in [0,1]]
    if y==2027:return obj,pred,None
    f=e.seasons[y].query('home==1 and date>@cut')
    x=design(f.team.map(e.ix).values,f.opp.map(e.ix).values,f.post.values)
    if y==2020:x[0][f.date.values>=20200730,0]=0
    return obj,pred,(*x,(f.pts-f.allowed).values,f.team.map(e.ix).values,f.opp.map(e.ix).values,np.full(len(f),y),f.pts.values+f.allowed.values)
def predict(train,pred,y):
    a,b,v,p,t,i,j,years,total=map(np.concatenate,zip(*train))
    assert years.max()<y
    transform=np.linalg.lstsq(a,b,rcond=None)[0]
    def design(a,b,p):
        base=np.c_[a,a*p[:,None]]
        u=(b-a@transform)*.13
        return np.c_[base,u,u*p[:,None]]
    X=design(a,b,p)
    fit=Ridge(alpha=120,fit_intercept=False).fit(X,t)
    pace=Ridge(alpha=300).fit(v,total-total.mean())
    err=t-fit.predict(X)
    variance=Ridge(alpha=1500).fit(v,err**2)
    var=lambda x:np.clip(variance.predict(x),.5*err.var(),2*err.var())
    # Repeated errors for the same team within a season estimate shared uncertainty.
    keys=np.r_[years*30+i,years*30+j]
    dev=np.r_[err,-err]
    n=np.bincount(keys);s=np.bincount(keys,dev)
    shared=np.clip((s@s-dev@dev)/(n@(n-1)),0,err.var()/8)
    # Symmetric empirical standardized margin distribution preserves joint game variation.
    residual=err/np.sqrt(var(v))
    samples=np.sort(np.r_[residual,-residual])
    cdf=(np.searchsorted(samples,np.linspace(-5,5,1001),side='left')+np.searchsorted(samples,np.linspace(-5,5,1001),side='right')+1)/(2*len(samples)+2)
    result=[]
    for ac,bc,vc,pc in pred:
        margin=fit.predict(design(ac,bc,pc))
        sd=np.sqrt(var(vc))
        rate=np.interp(margin/sd,np.linspace(-5,5,1001),cdf)
        result.append(dict(margin=margin,sd=sd,prob=rate,total=total[years>=y-3].mean()+pace.predict(vc)))
    return result,cdf,np.full(30,np.sqrt(shared)),float(np.linalg.cond(X.T@X+120*np.eye(X.shape[1])))
def simulate(obj,y,n,seed,values,cdf,latent):
    lib=ctypes.CDLL(str(R/'eff.so'));lib.paths.restype=None
    out=np.zeros((30,14))
    pairs=obj[2]
    args=[np.ascontiguousarray(pairs,dtype='i'),np.ascontiguousarray(obj[3],dtype='i'),*[v['margin'] for v in values],out,*[np.sqrt(v['sd']**2-2*latent[0]**2) for v in values],cdf,latent]
    assert all(a.flags.c_contiguous for a in args)
    lib.paths(y,0,n,ctypes.c_uint64(seed),len(pairs),*[ctypes.c_void_p(a.ctypes.data) for a in args])
    out/=n
    assert np.allclose(out[:,3:6].sum(0),[16,2,1]) and np.allclose(out[:,0]+out[:,1],obj[0].gp+np.bincount(pairs.ravel(),minlength=30))
    return out
def run():
    e.players()
    root=Path('/models/bench/EFF-2' if os.getenv("QUALITY") else '/models/bench/EFF-1')
    root.mkdir(exist_ok=True,parents=True)
    for k in e.steps:
        train=[]
        for y in range(2000,2028):
            if y==2027 and k!='25':continue
            obj,pred,target=inputs(y,k)
            path=root/f'{y}-{k}-C.json'
            if y>=2007 and not path.exists():
                values,cdf,latent,condition=predict(train,pred,y)
                cut=e.cutoff(y,k) if y<2027 else int(e.regular[y].date.max())
                seed=1000000*y+cut%10000
                out=simulate(obj,y,50000,seed,values,cdf,latent)
                row=dict(year=y,stage=k,version='EFF-1',model='C',train=[2000,y-1],cut=cut,seed=seed,n=50000,values=out.tolist(),latent=latent[0],condition=condition,cdf=cdf.tolist(),games=[{k:v.round(6).tolist() for k,v in r.items()} for r in values])
                if os.getenv("QUALITY"):row['version']='EFF-2'
                e.write(path,row)
                print(y,k,'C',flush=True)
            train.append(target)
if __name__=='__main__':run()
