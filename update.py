"""Rebuild from the immutable bundle and complete, cached daily box scores."""
import unicodedata,re
import pandas as pd
from db import connect
from pathlib import Path
D=Path('engine/data')
g=pd.read_csv(D/'games.csv.gz')
p=pd.read_csv(D/'players.csv.gz')
base=int(g.date.max())
with connect() as db:
    days=db.execute("select ref::int,payload from feeds where source='ESPN' order by ref").fetchall()
def key(n):return re.sub('[^a-z]','',unicodedata.normalize('NFD',n.lower()))
a=p[p.cut==base].copy()
roster={(t,key(n)):r for (t,n),r in zip(zip(a.team,a.name),a.to_dict('records'))}
for r in roster.values():
    games=int(r['last5'])
    r['window']=[0]*(5-games)+[1]*games
against=a.groupby('team').against.first().to_dict()
new=[]
seen={}
for day,boxes in days:
    for gid,teams in boxes.items():
        for team,x in teams.items():
            other=next(k for k in teams if k!=team)
            if day<=base:
                old=g[(g.date==day)&(g.team==team)&(g.opp==other)].iloc[0]
                assert old.pts==x['pts'] and old.att==x['att'] and old.threes==x['threes'],team
                continue
            assert x['pts']!=teams[other]['pts']
            new.append(dict(year=2027,date=day,game=int(gid),post=0,team=team,opp=other,home=x['home'],pts=x['pts'],allowed=teams[other]['pts'],pace=round((x['pace']+teams[other]['pace'])/2,2),threes=x['threes'],att=x['att']))
            for r in list(roster.values()):
                if r['team']==team:
                    r['window']=r['window'][1:]+[0]
            for q in x['players']:
                k=(team,key(q['name']))
                if k not in roster:
                    prev=[v for (t,n),v in roster.items() if n==k[1]]
                    r=dict(team=team,name=q['name'],pid=-int(q['espn']),gp=0,m=0,a=0,pts=0,minutes=0,year=2027,prior_m=0,prior_a=0,window=[0]*5)
                    if len(prev)==1:
                        for f in ('pid','prior_m','prior_a'):r[f]=prev[0][f]
                    roster[k]=r
                r=roster[k]
                r['window'][-1]=1
                r['gp']+=1
                for f in ('m','a','pts','minutes'):r[f]+=q[f]
                seen.setdefault(other,[]).append((r['pid'],q['m'],q['a']))
if new:
    g=pd.concat([g,pd.DataFrame(new)],ignore_index=True)
    assert not g.duplicated(['team','date']).any()
    cut=int(g.date.max())
    s=pd.read_csv(D/'schedule.csv')
    assert len(g[(g.year==2027)&(g.home==1)])==len(s[s.date<=cut])
    z=pd.DataFrame(roster.values())
    z['last5']=[sum(r['window']) for r in roster.values()]
    z=z.drop(columns='window')
    z['cut']=cut
    h=z.groupby('pid').agg({'a':'sum','m':'sum','prior_a':'first','prior_m':'first'})
    rate=(h.m+h.prior_m)/(h.a+h.prior_a).clip(lower=1)
    z['own']=3*(z.a*z.pid.map(rate)-z.m)
    for t,attempts in seen.items():against[t]-=sum(3*(att*rate[pid]-m) for pid,m,att in attempts)
    z['against']=z.team.map(against)
    assert z.groupby('team').a.sum().sort_index().equals(g[g.year==2027].groupby('team').att.sum().astype(float).sort_index())
    pd.concat([p,z]).to_csv(D/'players.csv.gz',index=False)
    g.to_csv(D/'games.csv.gz',index=False)
