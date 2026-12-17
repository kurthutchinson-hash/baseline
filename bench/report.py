"""Post-fit scoring only. No outcomes or prices are passed to estimation."""
from engine import D,R,teams,ix,regular,seasons,stages,steps,cutoff,day,version
from stats import *
from pathlib import Path
import os,json,hashlib,sys,math
import pandas as pd
root=Path(os.getenv('OUT','/models/bench'))/(version+'-50000')
years=list(range(2007,2027))
order=['pre',*steps,'end','playoffs']
def load(p):return json.loads(p.read_text())
def predictions(y,k,m='D'):return load(root/f'{y}-{k}-{m}.json')
def outcome(y):
 g=seasons[y];g=g[g.post==1]
 final=g.iloc[-1]
 return dict(year=y,champion=g[g.won==1].iloc[-1].team,finals=sorted([final.team,final.opp]),
 cf=sorted(g[(g.game//100)%10==3].team.unique()),field=sorted(g.team.unique()),
 wins=g.groupby('team').won.sum().to_dict())
def vec(y,k,m='D'):return [v[5] for v in predictions(y,k,m)['values']]
def iso(d):return pd.Timestamp(str(d)).date().isoformat()
def record(p,w):
 return dict(metrics(p,w),fav=[teams[i] for i,x in enumerate(p) if x==max(p)],p=p)
def disagreements_for(y,k,p,q,o,source):
 return [dict(year=y,stage=k,team=t,baseline=p[i],market=q[i],won=int(t==o['champion']),cf=int(t in o['cf']),finals=int(t in o['finals']),playoff=int(t in o['field']),wins=int(o['wins'].get(t,0)),source=source) for i,t in enumerate(teams) if abs(p[i]-q[i])>=.02]
def match(x,y,k,dd):
 # Operator imports must attest the last completed league date and no in-progress games.
 if x['year']!=y or not x.get('verified_cut') or not x.get('effective'):return 'D',None
 cut=int(x['verified_cut'])
 if cut>dd or cut<cutoff(y,'pre'):return 'D',None
 stamp=datetime.fromisoformat(x['effective'])
 if stamp.tzinfo is None:return 'D',None
 local=stamp.astimezone(__import__('zoneinfo').ZoneInfo('America/New_York'))
 if int(local.strftime('%Y%m%d'))<cut:return 'D',None
 epoch=datetime.fromisoformat(iso(day(dd,1))).replace(tzinfo=local.tzinfo)
 if (local-epoch).total_seconds()>86400:return 'D',None
 x={**x,'same_window':cut==dd}
 if cut!=dd and local>epoch:return 'D',None
 if cut!=dd and len(regular[y].query('date>@cut and date<@dd')) and local>=epoch:return 'D',None
 return classify(x,max(epoch,local),set(x['prices'])==set(teams))
def build():
 from sportradar import eligible
 from engine import games
 archive=load(D/'markets.json')
 archive.extend(load(D/'sportradar.json'))
 if (D/'verified.json').is_file():archive.extend(load(D/'verified.json'))
 meta=[];odds=[]
 for i,b in enumerate(archive):
    field=teams
    if b['kind']=='playoff-publication':field=outcome(b['year'])['field']
    p=board(b['prices'],field)
    quality='D'
    if b['kind']=='preseason':quality='D · preseason only'
    if b['date']=='2018-11-02' and p:quality='C · day only'
    if b['kind']=='playoff-publication' and p:quality='A · playoff field'
    if b.get('verified_cut') and p:
        for k in order:
            grade,_=match(b,b['year'],k,cutoff(b['year'],k))
            if grade<quality:quality=grade
    meta.append(dict(id=i,**{k:v for k,v in b.items() if k!='prices'},quality=quality,n=len(b['prices']),overround=p['overround'] if p else None))
    for t,a in b['prices'].items():
        raw=100/(a+100) if a>0 else -a/(100-a)
        odds.append([i,b['year'],t,b['book'],b['market'],a,1/raw,raw,p['proportional'][field.index(t)] if p else None,p['power'][field.index(t)] if p else None,b['url'],b['published'],b['effective'],b['retrieved'],b['date'],quality])
 rows=[];actual=[];signals=[];extras=[];ages=[]
 for y in years:
    o=outcome(y);actual.append(o)
    w=ix[o['champion']]
    for k in order+['%'+s for s in steps]:
        key=k if not k.startswith('%') or y in (2012,2021) else k[1:]
        s=load(root/f'{y}-{key}.json')
        dd=s['cut']
        models={v:vec(y,key,v) for v in 'ABCDEFGH'}
        data=dict(year=y,stage=k,cut=iso(dd),games=sum(t['gp'] for t in s['teams'])//2,gp=[t['gp'] for t in s['teams']],winner=w,grade='—',age=None)
        if k=='pre':
            b=next(x for x in archive if x['year']==y and x['kind']=='preseason')
            p=board(b['prices'],teams)
            models.update(I=p['proportional'],P=p['power'])
            data.update(grade='Pre',source=b['url'])
        elif k=='playoffs' and y==2015:
            b=next(x for x in archive if x['kind']=='playoff-publication')
            p=board(b['prices'],o['field'])
            assert p
            for v,label in [('I','proportional'),('P','power')]:
                models[v]=[p[label][o['field'].index(t)] if t in o['field'] else 0 for t in teams]
            data.update(grade='A*',source=b['url'])
        elif k in steps:
            options=[]
            for b in archive:
                rank,age=match(b,y,k,dd)
                if rank in ['A','B','C']:options.append((rank,age,b))
            if options:
                rank,age,b=min(options,key=lambda x:(x[0],x[1]))
                cut=int(b['verified_cut'])
                grouped={}
                for g,h,x in sorted(options,key=lambda a:a[1]):
                    if g==rank and int(x['verified_cut'])==cut:grouped.setdefault(x['book'],x)
                key2=k if dd==cut else '@'+str(cut)
                q=consensus(list(grouped.values()),teams)
                aligned=vec(y,key2)
                if rank!='C':
                    models.update(I=q['proportional'],P=q['power'],M=aligned)
                    data.update(grade=rank,age=age,source=b['url'],aligned=iso(cut));ages.append(age)
                else:extras.append(dict(year=y,stage=k,base=record(aligned,w),market=record(q['proportional'],w),cut=iso(cut),reason='C',url=b['url']))
        if 'I' in models:
            base=models.get('M',models['D'])
            models['J']=((np.array(base)+models['I'])/2).tolist()
            signals.extend(disagreements_for(y,k,base,models['I'],o,data['grade']))
        data['models']={v:record(p,w) for v,p in models.items()}
        rows.append(data)
 for y,k,day0,prior,why in [(2019,'10','2018-11-02','@20181101','C · date only, 4–5 days old'),(2025,'25','2024-12-15','25','D · next day, time unknown')]:
    b=next(x for x in archive if x['date']==day0 and x['year']==y)
    w=ix[outcome(y)['champion']]
    p=vec(y,prior);q=board(b['prices'],teams)['proportional']
    extras.append(dict(year=y,stage=k,base=record(p,w),market=record(q,w),cut=iso(predictions(y,prior)['cut']),reason=why,url=b['url']))
    signals.extend(disagreements_for(y,k,p,q,outcome(y),why))
 def paired(records,left,right):
    return [(x['year'],x['models'][left if left!='M' or 'M' in x['models'] else 'D']['p'],x['models'][right]['p'],x['winner']) for x in records if right in x['models']]
 def collect(records):
    stats={}
    for v in 'ABCDEFGHIJP':
        sub=[(x['models'][v]['p'],x['winner']) for x in records if v in x['models']]
        if sub:stats[v]=summary(sub)
    pairs=paired(records,'M','I')
    if pairs:stats['matched']=summary([(p,w) for y,p,q,w in pairs])
    return dict(stats=stats,comparison=compare(pairs,14),hybrid=compare(paired(records,'J','I'),14),
     contributions={v:compare(paired(records,'D',v),98) for v in 'ABCEFGH'})
 panels={k:collect([x for x in rows if x['stage']==k]) for k in order+['%'+s for s in steps]}
 primary=[x for x in rows if x['stage'] in steps]
 valid=[x for x in primary if 'I' in x['models']]
 overall=compare(paired(valid,'M','I'),14)
 # Overall standalone estimates resample whole seasons.
 records=np.array([[[r['models']['D'][v] for v in ['top1','brier','loss']] for r in primary if r['year']==y] for y in years]).mean(1)
 overall['base']=records.mean(0).tolist()
 overall['ci']=np.percentile(samples(len(records))@records,[2.5,97.5],axis=0).T.tolist()
 overall['coverage']=dict(expected=80,available=len(valid),missing=80-len(valid),pct=len(valid)/80,teams=len(valid)*30,seasons=len(set(x['year'] for x in valid)),age=sum(ages)/len(ages) if ages else None)
 if valid:
    overall['market']={v:float(np.mean([r['models']['I'][v] for r in valid])) for v in ('top1','brier','loss')}
    overall['matched']={v:float(np.mean([r['models'].get('M',r['models']['D'])[v] for r in valid])) for v in ('top1','brier','loss')}
 for o in actual:
    selected=[r for r in rows if r['year']==o['year'] and r['stage'] in order]
    for v in ['D','I']:
        o[v]=[next((r['stage'] for r in selected if v in r['models'] and r['models'][v]['rank']<=n),None) for n in [1,3,5]]
    o['complete']=all('I' in r['models'] for r in selected)
 result=dict(version=version,trials=50000,source=(root/'hash').read_text(),teams=teams,order=order,panels=panels,overall=overall,rows=rows,actual=actual,boards=meta,checks=extras,signals=signals,thresholds={g:disagreements([x for x in signals if x['source']==g]) for g in sorted({s['source'] for s in signals})})
 result['environments']=[]
 for k in steps:
    point=[x for x in primary if x['stage']==k]
    for field in ['pace','att']:
        observed=[float(regular[x['year']].loc[lambda g:g.date<=int(x['cut'].replace('-','')),field].mean()) for x in point]
        split=float(np.median(observed))
        for high in (False,True):
            sample=[x for x,a in zip(point,observed) if (a>=split)==high]
            a=summary([(x['models']['D']['p'],x['winner']) for x in sample])
            result['environments'].append(dict(stage=k,feature=field,split=split,high=high,n=a['n'],brier=a['brier'],loss=a['loss'],ci=a['ci']['brier']))
 for x in rows:
    if x['stage']=='pre':
        last=outcome(x['year']-1)['champion']
        for s in signals:
            if s['year']==x['year'] and s['source']=='Pre':s['defending']=s['team']==last
 result['sensitivity']={'eligibleSeasons':len(set(r['year'] for r in valid)),
    'completeSeasons':[y for y in years if sum(r['year']==y for r in valid)==4],
    'missingBrierBounds':[(sum(r['models']['D']['brier'] for r in primary)-sum(r['models']['I']['brier'] for r in valid)-v*(80-len(valid)))/80 for v in [2,0]]}
 dated=[]
 for b,key in eligible(archive,games):
    y=b['year']
    snap=load(root/f'{y}-{key}.json')
    gp=[t['gp'] for t in snap['teams']]
    w=ix[outcome(y)['champion']]
    q=board(b['prices'],teams)
    p=vec(y,key)
    assert snap['cut']==int(key[1:])==predictions(y,key)['cut']
    assert sum(gp)==len(regular[y][regular[y].date<=snap['cut']])
    models=dict(D=p,I=q['proportional'],P=q['power'],J=((np.array(p)+q['proportional'])/2).tolist())
    dated.append(dict(year=y,date=b['date'],cut=iso(snap['cut']),winner=w,games=sum(gp)//2,gp=gp,
        url=b['url'],book=b['book'],prices=[b['prices'][t] for t in teams],
        models={m:record(v,w) for m,v in models.items()}))
 result['dated']=dated
 return result,odds
if __name__=='__main__':
 result,odds=build()
 (root/'report.json').write_text(json.dumps(result,allow_nan=False))
 print(result['overall'])
 for k,p in result['panels'].items():
    print(k,[(v,round(s['top1'],3),round(s['brier'],5),round(s['loss'],4)) for v,s in p['stats'].items() if v in 'DIJ'])
