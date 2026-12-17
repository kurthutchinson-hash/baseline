from fit import *
from stats import metrics,calibration,samples
from scipy.stats import norm
from scipy.special import logit
from sklearn.linear_model import LinearRegression
S=json.loads((R.parent/'study.json').read_bytes())
out=R.parent/'web/public/eff'
out.mkdir(exist_ok=True,parents=True)
def ci(x):
 x=np.array(x,dtype=float);x=x[np.isfinite(x)]
 if not len(x):return [None]*3
 return [float(x.mean()),*np.percentile(samples(len(x))@x,[2.5,97.5]).tolist()]
def load(y,k,m):
 p=R/('replays2' if m=='C' else 'replays')/f'{y}-{k}-{"C" if m=="box" else m}.json'
 r=json.loads(p.read_bytes())
 assert r['n']==50000 and r['train'][1]<y and r['cut']==e.cutoff(y,k)
 return r
def series(q):
 d=np.array([1.])
 for p in q:d=np.convolve(d,[1-p,p])
 return d[4:].sum()
def detail(y,k,m,f,obj,t):
 cut=f['cut']
 g=e.seasons[y];g=g[(g.date>cut)&(g.home==1)].copy()
 i=g.team.map(e.ix).values;j=g.opp.map(e.ix).values
 post=g.post.values
 margin=(g.pts-g.allowed).values
 if m=='C':
    get=lambda key:np.array([v[key] for v in f['games']])[post,30*i+j]
    pred=get('prob');mean=get('margin');sd=get('sd');total=get('total')
    p=np.array(f['games'][1]['prob']).reshape(30,30)
 else:
    a,b=np.indices((30,30))
    x=e.design(obj[0],obj[1],a.flatten(),b.flatten())[:,f['columns']]
    both=np.array([x@f[v] for v in ['reg','post']])
    p=expit(both[1]).reshape(30,30)
    logodds=both[post,30*i+j];pred=expit(logodds)
    # A/B supply game odds, not score distributions. Use prior-season SD and current pace as a diagnostic bridge.
    prev=e.games[e.games.year.between(y-3,y-1)]
    sd=np.full(len(g),np.std(prev.pts-prev.allowed))
    mean=norm.ppf(pred)*sd
    total=np.full(len(g),2*e.regular[y].query('date<=@cut').pts.mean())
 g['pred']=pred;g['err']=margin-mean
 r={}
 for b,name in [(0,'reg'),(1,'post')]:
    a=post==b;q=pred[a];w=(margin[a]>0).astype(int)
    r[name+'Acc']=((q>=.5)==w).mean()
    r[name+'Brier']=((q-w)**2).mean()
    r[name+'Loss']=-np.log(np.where(w,q,1-q)).mean()
    r[name+'Margin']=np.abs(margin[a]-mean[a]).mean()
    r[name+'Score']=np.abs(np.r_[g.pts.values[a]-(total[a]+mean[a])/2,g.allowed.values[a]-(total[a]-mean[a])/2]).mean()
    r[name+'SD']=np.sqrt(np.mean(sd[a]**2))
    r[name+'ActualSD']=np.std(margin[a]-mean[a])
    r[name+'Coverage']=(abs(margin[a]-mean[a])<=1.96*sd[a]).mean()
    r[name+'Cover80']=(abs(margin[a]-mean[a])<=1.28155*sd[a]).mean()
    r[name+'PIT']=np.mean(norm.cdf((margin[a]-mean[a])/sd[a]))
 a=g[g.post==1].copy()
 picks=[]
 for gid,sub in a.groupby(a.game//10):
    if sub.team.nunique()>2 or len(sub)<4:continue
    u=sub.team.iloc[0];v=sub.opp.iloc[0]
    l=e.ix[u];h=e.ix[v]
    actual=(sub.team.iloc[-1] if sub.won.iloc[-1] else sub.opp.iloc[-1])==u
    prob=series([p[l,h] if n in [0,1,6,5 if y<2014 and gid%100//10==4 else 4] else 1-p[h,l] for n in range(7)])
    picks.append(dict(correct=(prob>=.5)==actual,seven=len(sub)==7,final=sub.date.max()==a.date.max(),upset=not actual,pick=prob<.5))
 z=pd.DataFrame(picks)
 assert len(z)==15,(y,len(z))
 r.update(series=z.correct.mean(),seven=z[z.seven].correct.mean(),final=z[z.final].correct.mean(),upset=z[z.upset].correct.mean(),sevenN=int(z.seven.sum()),upsetN=int(z.upset.sum()))
 return r
def main():
 e.players()
 result=[];records=[];splits=[]
 for row in S['rows']:
    y,k=row['year'],row['stage']
    if k not in e.steps:continue
    w=row['winner'];cut=e.cutoff(y,k)
    t=pd.read_csv(R/'cache'/f'{y}-{k}.csv',index_col=0).loc[e.teams]
    obj=e.frame(y,cut)
    t['year']=y;t['stage']=int(k);t['cut']=cut;t['team']=e.teams
    t['won']=(np.arange(30)==w).astype(int)
    t['actualWins']=e.regular[y].groupby('team').won.sum()
    t['madePlayoffs']=t.index.isin(e.seasons[y].query('post==1').team).astype(int)
    for key in ['attack','defense','sos','absence','experience']:t[key]=obj[0][key]
    rest=e.regular[y].query('date>@cut')
    t['futurePct']=rest.groupby('team').threes.sum()/rest.groupby('team').att.sum()
    t['futurePPG']=rest.groupby('team').pts.mean()
    t['futureSD']=(100*rest.pts/rest.pace).groupby(rest.team).std()
    t['predPPG']=t.pts/t.gp
    t['threeGame']=t.a/t.gp
    t['before']=obj[0].win+.5
    for post in [0,1]:
        z=e.seasons[y].query('post==@post and date>@cut')
        for r in z.itertuples():
            edge=obj[0].loc[r.team,'attack']+obj[0].loc[r.team,'defense']-obj[0].loc[r.opp,'attack']-obj[0].loc[r.opp,'defense']
            splits.append([y,k,post,r.team,t.loc[r.team,'dep'],t.loc[r.team,'sd'],edge,r.home,r.won,abs(r.pts-r.allowed-edge),obj[0].loc[r.team,'sos'],obj[0].loc[r.team,'absence']])
    for m in ['A','B','C','own','opp','box']:
        f=load(y,k,m);a=np.array(f['values']);p=a[:,5]
        if m in ['A','B']: assert p.tolist()==row['models']['E' if m=='A' else 'D']['p']
        assert np.isclose(p.sum(),1)
        score=dict(year=y,stage=int(k),model=m,**metrics(p,w))
        if m in 'ABC':
            t[m]=p;t[m+'wins']=a[:,0];t[m+'po']=a[:,3];t[m+'conf']=a[:,4]
            diff=a[:,0]-t.actualWins
            conf=e.seasons[y].query('post==1').iloc[-1]
            score.update(detail(y,k,m,f,obj,t))
            score.update(mae=abs(diff).mean(),rmse=np.sqrt((diff**2).mean()),conference=np.mean([e.teams[i+np.argmax(a[i:i+15,4])] in (conf.team,conf.opp) for i in (0,15)]))
            q=t.m/t.a if m=='A' else (t.x3 if m=='C' else (t.m+obj[0].own*t.gp/3)/t.a)
            score['shotError']=100*abs(t.futurePct-q).mean()
            if m=='C':
                t['predPPG']=[np.mean([.5*(f['games'][0]['total'][30*i+j]+f['games'][0]['margin'][30*i+j]) for j in range(30) if i!=j]) for i in range(30)]
        records.append(score)
    result.append(t.reset_index(drop=True))
 d=pd.concat(result,ignore_index=True)
 a=pd.DataFrame(records)
 assert len(d)==2400
 a.to_csv(R/'scores.csv',index=False)
 d.to_csv(R/'teams.csv',index=False)
 summary=[];paired=[];groups=[];controls=[]
 for k in [0,10,25,41,60]:
    subset=a if not k else a[a.stage==k]
    b=d if not k else d[d.stage==k]
    for m in ['A','B','C','own','opp','box']:
        z=subset[subset.model==m]
        u=z.groupby('year').mean(numeric_only=True)
        r={c:ci(u[c]) for c in u if c!='stage'}
        r.update(stage=k,model=m,median=float(z['rank'].median()))
        if m in 'ABC':
            r['cal']=calibration([(g[m].to_numpy(),g.won.argmax()) for _,g in b.groupby(['year','stage'])])
            for c,asc in [('threeGame',False),('rate',False),('share',False),('dep',True),('vol3',False),('vol3',True),('dep',False)]:
                s=b[b.groupby(['year','stage'])[c].rank(ascending=asc,method='first')<=5]
                err=s[m]-s.won
                groups.append(dict(stage=k,model=m,group=('low' if asc else 'high')+c,n=len(s),wins=s[m+'wins'].mean(),actual=s.actualWins.mean(),po=s[m+'po'].mean(),made=s.madePlayoffs.mean(),title=s[m].mean(),won=s.won.mean(),bias=ci(err.groupby(s.year).mean()),ece=calibration([(g[m].to_numpy(),g.won.argmax()) for _,g in b.groupby(['year','stage'])])['ece'] if False else sum(abs(x.sum()) for _,x in err.groupby(np.digitize(s[m],[.01,.05,.1,.2,.4])))/len(s)))
        summary.append(r)
    for m,n in [('B','A'),('C','B'),('C','A'),('B','own'),('B','opp'),('C','box')]:
        x=subset[subset.model==m].groupby('year').mean(numeric_only=True)-subset[subset.model==n].groupby('year').mean(numeric_only=True)
        paired.append(dict(stage=k,left=m,right=n,brier=ci(x.brier),loss=ci(x.loss),first=x.brier.iloc[:10].mean(),last=x.brier.iloc[10:].mean()))
 for m in 'ABC':
    for key in ['dep','volume','vol3','hhi']:
        slopes=[]
        for _,g in d.groupby(['year','stage']):
            v=g[[key,'attack','defense','absence','sos','before','experience']]
            X=(v-v.mean())/v.std().replace(0,1)
            slopes.append([g.year.iloc[0],LinearRegression().fit(X,g[m]-g.won).coef_[0]])
        controls.append(dict(model=m,feature=key,delta=ci(pd.DataFrame(slopes).groupby(0)[1].mean())))
 games=pd.DataFrame(splits,columns='year stage post team dep sd edge home win error sos absence'.split())
 for phase in [0,1]:
    for target in ['win','error']:
        for fav in [True,False]:
            sl=[]
            for y,g in games[(games.post==phase)&((games.edge>0)==fav)].groupby('year'):
                x=g[['dep','sd','edge','home','sos','absence']]
                sl.append(LinearRegression().fit((x-x.mean())/x.std().replace(0,1),g[target]).coef_[:2])
            controls.append(dict(post=phase,target=target,favorite=fav,dep=ci(np.array(sl)[:,0]),sd=ci(np.array(sl)[:,1])))
 fields='year stage team cut gp won actualWins madePlayoffs futurePct futurePPG futureSD predPPG threeGame dep rate share hhi vol3 floor ceil sd corr2 corr3 corrf opp3 x3 ox3 A B C Awins Bwins Cwins Apo Bpo Cpo Aconf Bconf Cconf'.split()
 payload=dict(summary=summary,paired=paired,groups=groups,controls=controls,teams=json.loads(d[fields].to_json(orient='records',double_precision=7)),coverage=S['overall']['coverage'],run=S['id'])
 (out/'validation.json').write_text(json.dumps(payload,allow_nan=False,separators=(',',':')))
 print(a[a.model.isin(list('ABC'))].groupby(['stage','model'])[['top1','brier','loss']].mean().round(4))
if __name__=='__main__':main()
