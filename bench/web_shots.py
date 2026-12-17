"""Build a public, read-only subset of the two shooting studies."""
import pandas as pd,json,numpy as np
from pathlib import Path
r=Path('SHOT-2')
s=Path('SHOT-1')
key=['year','stage','team','cut','gp','champion','base_title']
d=pd.read_csv(r/'teams.csv').merge(pd.read_csv(s/'teams.csv')[key+['slope','recent','slope_title','recent_title']],on=key,validate='1:1')
assert len(d)==2400
cols='year stage team cut gp champion growth skill depth volume luck consistency slope recent pct oppPct next_pct next_rate next_oppPct play_pct play_rate play_oppPct'.split()
summary=pd.concat([pd.read_csv(p/'summary.csv') for p in [r,s]])
replay=pd.read_json('shot-replay.json')
a=pd.read_csv('engine/results/title_tests.csv')
assert np.allclose(replay.query('model=="base"').brier,((a.title-a.champion)**2).groupby(a.year).sum())
def rows(d):return json.loads(d.to_json(orient='records',double_precision=7))
payload=dict(replay=rows(replay),summary=rows(summary),teams=rows(d[cols+[c for c in d if c.endswith('_title')]]),future=rows(pd.read_csv(r/'persistence.csv')))
Path('web/public/shooting-sl1.json').write_text(json.dumps(payload,separators=(',',':'),allow_nan=False))
