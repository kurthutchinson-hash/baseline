"""Independent expanding-window title diagnostic, with no dependence on future box scores."""
from model import games,teams,champion,idx,np,softmax
from scipy.optimize import minimize
from scipy.special import log_softmax
import json
from pathlib import Path
def margin(g):
    return (g.pts-g.allowed).groupby(g.team).mean().reindex(teams,fill_value=0).values
def score():
    out=[]
    train={}
    for y in range(2007,2027):
        regular=games[(games.year==y)&(games.post==0)].sort_values('date')
        post=games[(games.year==y)&(games.post==1)]
        prev=margin(games[(games.year==y-1)&(games.post==0)])
        cuts={'Preseason':0}
        for k in [10,25,41,60]:
            cuts[str(k)+' games']=int(regular.date.iloc[k*30-1])
        cuts['Regular season end']=int(regular.date.max())
        for k in range(1,5):
            cuts['Round '+str(k)]=int(post[(post.game//100)%10==k].date.min())-1
        won=idx[champion(y)]
        for label,cut in cuts.items():
            played=regular[regular.date<=cut]
            prior=post[post.date<=cut]
            wins=prior.groupby('team').won.sum().reindex(teams,fill_value=0).values
            X=np.column_stack([prev,margin(played),wins,margin(prior)])/5
            history=train.setdefault(label,[])
            if y>=2013:
                def loss(b):
                    return .5*b@b-sum(log_softmax(x@b)[w] for x,w in history)
                fit=minimize(loss,np.zeros(4))
                assert fit.success or np.linalg.norm(fit.jac)<1e-4
                v=softmax(X@fit.x)
                rank=int(1+(v>v[won]).sum())
                out.append(dict(year=y,stage=label,team=teams[won],rank=rank,title=float(v[won]),brier=float(((v-np.eye(30)[won])**2).sum()),logloss=float(-np.log(v[won]))))
            history.append((X,won))
    return out
if __name__=='__main__':
    Path('engine/results/checkpoints.json').write_text(json.dumps(score()))
