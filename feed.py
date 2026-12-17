import datetime as dt, json, time, urllib.request, csv
from zoneinfo import ZoneInfo
from db import connect
from psycopg.types.json import Jsonb
from pathlib import Path

def get(path):
    for i in range(3):
        time.sleep(2**i)
        try:
            with urllib.request.urlopen('https://site.api.espn.com/apis/site/v2/sports/basketball/nba/'+path,timeout=16) as r:
                return json.load(r)
        except Exception as e:
            if getattr(e,'code',0) in (401,403,429) or i==2:raise

def code(x):
    a=x['team']['abbreviation']
    return dict(WSH='WAS',SA='SAS',NY='NYK',NO='NOP',GS='GSW',UTAH='UTA',PHO='PHX').get(a,a)

def box(event):
    b=get('summary?event='+event['id'])['boxscore']
    teams={}
    for c in event['competitions'][0]['competitors']:
        teams[code(c)]=dict(home=int(c['homeAway']=='home'),pts=int(c['score']),players=[])
    for t in b['teams']:
        s={x['label']:x['displayValue'] for x in t['statistics']}
        a=lambda k:int(s[k].split('-')[1])
        to=next(int(x['displayValue']) for x in t['statistics'] if x['name'] in ('totalTurnovers','turnovers'))
        teams[code(t)].update(pace=a('FG')+.44*a('FT')-int(s['Offensive Rebounds'])+to,att=a('3PT'),threes=int(s['3PT'].split('-')[0]))
    for t in b['players']:
        r=teams[code(t)]
        group=t['statistics'][0]
        for p in group['athletes']:
            if not p.get('stats'):continue
            s=dict(zip(group['keys'],p['stats']))
            shots=[list(map(int,v.split('-'))) for k,v in s.items() if 'Attempted' in k]
            fg,three,ft=shots
            r['players'].append(dict(name=p['athlete']['displayName'],espn=p['athlete']['id'],pts=int(s['points']),minutes=int(s['minutes']),m=three[0],a=three[1],fg=fg,ft=ft))
        for col,k in [('att','a'),('threes','m'),('pts','pts')]:
            assert sum(p[k] for p in r['players'])==r[col],(code(t),col)
    assert len(teams)==2 and all(x['players'] and 50<x['pace']<180 for x in teams.values())
    return teams

def scores():
    today=int(dt.datetime.now(ZoneInfo('America/Chicago')).strftime('%Y%m%d'))
    schedule=list(csv.DictReader(open('engine/data/schedule.csv')))
    with connect() as db:
        done={x[0] for x in db.execute("select ref from feeds where source='ESPN'")}
    for day in sorted({x['date'] for x in schedule if 20261216<=int(x['date'])<today}-done):
        expected={(x['home'],x['away']) for x in schedule if x['date']==day}
        events=get('scoreboard?dates='+day)['events']
        data={}
        for e in events:
            if not e['status']['type']['completed']:continue
            c=sorted(e['competitions'][0]['competitors'],key=lambda x:x['homeAway'],reverse=True)
            if tuple(map(code,c)) in expected:data[e['id']]=box(e)
        assert len(data)==len(expected) and {tuple(sorted(t,key=lambda a:-t[a]['home'])) for t in data.values()}==expected,day
        with connect() as db:
            db.execute("insert into feeds(source,ref,payload) values('ESPN',%s,%s) on conflict do nothing",(day,Jsonb(data)))
        print(json.dumps(dict(day=day,boxes=len(data))))
if __name__=='__main__':scores()
def save(source,ref,data):
    assert data
    with connect() as db:
        db.execute("insert into feeds(source,ref,payload) values(%s,%s,%s) on conflict do nothing",(source,ref,Jsonb(data)))

def injuries():
    d=get('injuries')
    assert d['season']['year']==2027 and d['status']=='success'
    rows=[dict(team=t['displayName'],name=p['athlete']['displayName'],status=p['status'],date=p['date']) for t in d['injuries'] for p in t['injuries']]
    save('injuries',d['timestamp'],rows)

def transactions():
    d=get('transactions')
    save('transactions',d['timestamp'],[dict(date=t['date'],description=t['description']) for t in d['transactions']])

def rosters():
    league=get('teams')['sports'][0]['leagues'][0]
    assert league['season']['year']==2027
    data={}
    for t in league['teams']:
        d=get('teams/'+t['team']['id']+'/roster')
        assert len(d['athletes'])>=8
        data[code(t)]=[a['displayName'] for a in d['athletes']]
    assert set(data)=={x['home'] for x in csv.DictReader(open('engine/data/schedule.csv'))}
    save('rosters',dt.datetime.now(dt.timezone.utc).date().isoformat(),data)
