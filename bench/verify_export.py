"""Verify both download formats without private database access."""
import csv,json,math,statistics
from pathlib import Path
d=json.loads(Path('study.json').read_text())
a=[r for r in d['rows'] if r['stage'] in ['10','25','41','60']]
assert len(a)==80 and len({(x['year'],x['stage']) for x in a})==80
for r in a:
 assert len(r['gp'])==30 and sum(r['gp'])==2*r['games']
 assert r['games']>=15*int(r['stage'])
 for key,m in r['models'].items():
    p=m['p'];w=r['winner']
    assert len(p)==30 and math.isclose(sum(p),1)
    assert math.isclose(m['brier'],sum((v-int(i==w))**2 for i,v in enumerate(p)))
    assert math.isclose(m['loss'],-math.log((50000*p[w]+.5)/50015))
for key in ['10','25','41','60']:
 for metric in ['brier','loss','top1','top3','top5']:
    assert math.isclose(statistics.mean(r['models']['D'][metric] for r in a if r['stage']==key),d['panels'][key]['stats']['D'][metric])
with open('study.csv',encoding='utf8') as file:
 rows=list(csv.DictReader(file))
 assert len(rows)==30*sum(len(r['models']) for r in d['rows'])
 assert all(x['run']==d['id'] for x in rows)
 assert len([x for x in rows if x['model']=='D' and x['stage'] in ['10','25','41','60']])==2400
print(d['id'],len(rows),'export rows checked')
