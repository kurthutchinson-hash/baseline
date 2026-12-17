"""Attach only the new simulations for the current day, using the published input files."""
from pathlib import Path
from db import connect
import shutil,json,subprocess,sys,tempfile
from psycopg.types.json import Jsonb

with connect() as db:
    cut,version,data=db.execute('select cut,version,payload from forecasts order by cut desc,created desc limit 1').fetchone()
    assert version=='1.1' and cut==data['last']
    with tempfile.TemporaryDirectory(dir='/models') as tmp:
        p=Path(tmp)
        shutil.copytree('engine',p/'engine')
        for f in ('games.csv.gz','players.csv.gz'):
            shutil.copy(Path('/models')/str(cut)/f,p/'engine/data'/f)
        shutil.copy('publish.py',p)
        subprocess.run([sys.executable,'engine/run.py'],cwd=p,check=True,stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable,'publish.py'],cwd=p,check=True)
        new=json.loads((p/'result.json').read_bytes())
        assert new['rows']==data['rows'] and new['last']==cut
        lab=new['shootingLab']
        assert lab['version']=='SL-1'
        for mode,rows in lab['models'].items():
            print(mode,sorted([(v['title'],t) for t,v in rows.items()],reverse=True)[:3])
    if '--apply' in sys.argv:
        assert db.execute("""select 1 from prospective_daily where day=(now() AT TIME ZONE 'America/Chicago')::date and version=%s and cutoff=%s""",(version,cut)).fetchone()
        if 'shootingLab' in data:assert data['shootingLab']==lab
        else:
            updated=db.execute("""update forecasts set payload=payload || %s where cut=%s and version=%s and payload=%s and cut=(select max(cut) from forecasts) returning payload""",(Jsonb({'shootingLab':lab}),cut,version,Jsonb(data))).fetchone()
            assert updated and updated[0]==dict(data,shootingLab=lab)
    print('Official rows reproduced',cut)

