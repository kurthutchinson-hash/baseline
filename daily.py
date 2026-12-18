"""Read-only upstream collectors. Publish only complete, verified snapshots."""
import json, re, urllib.request, subprocess, sys, os, tempfile
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from psycopg.types.json import Jsonb
from db import connect
from feed import get
CT=ZoneInfo('America/Chicago')
URL='https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/seasons/2027/futures?limit=100'
IDS=dict(enumerate('ATL BOS NOP CHI CLE DAL DEN DET GSW HOU IND LAC LAL MIA MIL MIN BKN NYK ORL PHI PHX POR SAC SAS OKC UTA WAS TOR MEM CHA'.split(),1))
BOOK='DraftKings via ESPN'

def parse_market(d):
    market,=[x for x in d['items'] if x.get('type')=='winLeague' and x.get('displayName')=='NBA Championship Winner']
    data,=[x for x in market['futures'] if x['provider']['name']=='DraftKings' and x['provider'].get('active')]
    board={}
    for b in data['books']:
        m=re.search(r'/nba/seasons/2027/teams/(\d+)(?:\?|$)',b['team']['$ref'])
        if not m:raise ValueError('unexpected ESPN team')
        t=IDS[int(m[1])]
        if t in board or not re.fullmatch(r'[+-]?\d+',str(b['value'])):raise ValueError('duplicate or invalid price')
        v=int(b['value'])
        if not 100<=abs(v)<=10000000:raise ValueError('invalid American price')
        board[t]=v
    if set(board)!=set(IDS.values()):raise ValueError('incomplete NBA title market')
    if not .95<sum(100/(v+100) if v>0 else -v/(100-v) for v in board.values())<2:raise ValueError('unexpected book margin')
    return board

def today():
    return int(datetime.now(CT).strftime('%Y%m%d'))

def schedule():
    import csv
    with open('engine/data/schedule.csv') as f:
        return list(csv.DictReader(f))

def expected_cut():
    day=today()
    return max(int(r['date']) for r in schedule() if int(r['date'])<day)

def require_cut(cut):
    expected=expected_cut()
    if cut!=expected:raise ValueError(f'waiting for completed games through {expected}')

def check_slate(day):
    from feed import code
    events=get('scoreboard?dates='+str(day))['events']
    expected={frozenset([r['away'],r['home']]) for r in schedule() if int(r['date'])==day}
    actual={frozenset(map(code,e['competitions'][0]['competitors'])) for e in events}
    if not expected.issubset(actual):raise ValueError('incomplete scoreboard')
    if any(e['status']['type']['state']!='pre' for e in events):
        return False
    return True

def vegas():
    with connect() as db:
        cut=db.execute('select max(cut) from forecasts').fetchone()[0]
    require_cut(cut)
    day=today()
    with urllib.request.urlopen(URL,timeout=25) as resp:
        board=parse_market(json.load(resp))
    stamp=datetime.now(timezone.utc)
    if not check_slate(day):return 'closed'
    if today()!=day:raise ValueError('day changed during capture')
    with connect() as db:
        if cut!=db.execute('select max(cut) from forecasts').fetchone()[0]:raise ValueError('cut changed')
        db.execute('insert into odds values(%s,%s,%s,%s) on conflict do nothing',(BOOK,stamp,cut,Jsonb(board)))
    print(json.dumps(dict(source=BOOK,cut=cut,teams=len(board),captured=stamp.isoformat())))

def shooting():
    with connect() as db:
        cut=db.execute('select max(cut) from forecasts').fetchone()[0]
        require_cut(cut)
        previous=db.execute("select (payload->'live'->>'missingPbp')::int from feeds where source='efficiency' and left(ref,8)=%s order by ref desc limit 1",(str(cut),)).fetchone()
        if previous and previous[0]==0:return
    with tempfile.TemporaryDirectory(dir='/models') as td:
        path=Path(td)
        env=dict(os.environ,PYTHONPATH='/app',QUALITY='1',EFF_DAILY='1')
        for cmd in [['eff/current.py'],['eff/refresh.py',td,str(cut)]]:
            subprocess.run([sys.executable,*cmd],env=env,timeout=900,check=True)
        obj=json.loads((path/'output.json').read_bytes())
        if obj['live']['cut']!=cut or obj['players-2027']['25']['cut']!=cut:raise ValueError('cut mismatch')
        with connect() as db:
            if db.execute('select max(cut) from forecasts').fetchone()[0]!=cut:raise ValueError('forecast changed')
            missing=obj['live']['missingPbp']
            if not previous or missing<previous[0]:
                ref=f'{cut}-{9999-missing:04}'
                db.execute("insert into feeds(source,ref,payload) values('efficiency',%s,%s) on conflict do nothing",(ref,Jsonb(obj)))
    if missing:raise ValueError('waiting for play-by-play')
    print(json.dumps(dict(source='efficiency',cut=cut,teams=30)))

delays=(5,15,45,120)
