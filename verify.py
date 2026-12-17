"""Run in the worker container. Never writes production data."""
from db import connect
from pathlib import Path
import tempfile,shutil,os,sys,subprocess,json,urllib.request
from unittest.mock import MagicMock,patch
from worker import odds
import worker,runpy,csv
with connect() as db:
    data=db.execute('select payload from forecasts order by cut desc limit 1').fetchone()[0]
    boxes=db.execute("select payload from feeds where source='ESPN' and ref='20261216'").fetchone()[0]
assert len(data['checkpoints'])==140 and len(data['test'])==14
assert len(data['rows'])==30
for k,v in [('title',1),('finals',2),('conf_finals',4),('playoffs',16),('playin',8),('projected_wins',1230),('market',1)]:
    assert abs(sum(r[k] for r in data['rows'])-v)<.0001,k
assert all(r['playoffs']>=r['finals']>=r['title'] for r in data['rows'])
print('forecast invariants OK')
with tempfile.TemporaryDirectory() as td:
    path=Path(td)
    worker.root=path
    f=path/'invalid.csv'
    f.write_text('team,book,observed,cut,american\nBOS,DraftKings,2026-12-17T12:00:00Z,20261216,600\n')
    try:odds()
    except AssertionError:pass
    else:raise RuntimeError('partial market accepted')
    rows=[dict(team=r['team'],book='FanDuel',observed='2026-12-17T12:00:00Z',cut=data['last'],american=r['american']) for r in data['rows']]
    with f.open('w') as out:
        w=csv.DictWriter(out,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    with patch('worker.connect') as mock:
        db=mock.return_value.__enter__.return_value
        db.execute.return_value.fetchone.return_value=[data]
        odds()
        assert db.execute.call_count==2 and not f.exists()
    print('mock market imports OK')
    shutil.copytree('engine',path/'engine')
    os.chdir(path)
    fixtures=[x for x in csv.DictReader(open('engine/data/schedule.csv')) if x['date']=='20261217']
    new={}
    for i,g in enumerate(fixtures):
        v=next(iter(boxes.values()))
        new[str(900000000+i)]={g['home' if x['home'] else 'away']:dict(x,players=[dict(q,name='Fixture'+q['name']) for q in x['players']]) for x in v.values()}
    with patch('db.connect') as mock:
        mock.return_value.__enter__.return_value.execute.return_value.fetchall.return_value=[(20261216,boxes),(20261217,new)]
        runpy.run_path('/app/update.py')
    subprocess.run([sys.executable,'engine/run.py','--sims','500'],check=True,stdout=subprocess.DEVNULL)
    print('isolated next-day ingestion and simulation OK')
