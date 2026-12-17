"""Optional independent regular-season location and defender samples."""
import pandas as pd,numpy as np,zipfile,urllib.request,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R=Path('research')
out=Path('shot-extra')
out.mkdir(exist_ok=True)
def fetch(y):
    file=R/f'z{y}.zip'
    if not file.exists():
        urllib.request.urlretrieve(f'https://raw.githubusercontent.com/DomSamangy/NBA_Shots_04_25/main/NBA_{y}_Shots.csv.zip',file)
    return file
mapping=pd.read_csv(R/'p2026.csv',usecols=['team_id','team_tricode']).drop_duplicates().set_index('team_id').team_tricode.to_dict()
games=pd.read_csv('bench/data/games.gz')
rows=[]
with ThreadPoolExecutor(3) as worker:
 for y,file in zip(range(2007,2026),worker.map(fetch,range(2007,2026))):
    with zipfile.ZipFile(file) as z:
        f=next(n for n in z.namelist() if n.endswith('.csv') and not n.startswith('__'))
        d=pd.read_csv(z.open(f),usecols=['TEAM_ID','GAME_ID','SHOT_TYPE','BASIC_ZONE','SHOT_MADE'])
    d=d[d.SHOT_TYPE.str.startswith('3PT')].copy()
    d['team']=d.TEAM_ID.map(mapping)
    assert d.team.notna().all() and d.SHOT_MADE.dtype==bool
    d['corner']=d.BASIC_ZONE.str.contains('Corner')
    d['cm']=d.corner&d.SHOT_MADE
    a=d.groupby(['GAME_ID','team']).agg(n=('corner','size'),m=('SHOT_MADE','sum'),corners=('corner','sum'),cm=('cm','sum')).reset_index().rename(columns={'GAME_ID':'game'})
    g=games[(games.year==y)&(games.post==0)].merge(a,how='left',on=['team','game']).fillna(0)
    valid=(g.n==g.att)&(g.m==g.threes)
    print(y,len(g),valid.sum(),flush=True)
    rows.append(g[valid].copy())
pd.concat(rows).to_csv(out/'zones.csv.gz',index=False)
pd.DataFrame([(x.name,hashlib.sha256(x.read_bytes()).hexdigest()) for x in [R/'shotlogs.zip',*[fetch(y) for y in range(2007,2026)]]],columns=['file','sha256']).to_csv(out/'sources.csv',index=False)
