"""Check exported probabilities from American prices independently."""
import csv,datetime,json,math,statistics
from pathlib import Path
d=json.loads(Path('study.json').read_bytes())
dates=d['dated']
assert len(dates)==len(set(r['date'] for r in dates))==28
teams=d['teams']
boards=json.loads(Path('bench/data/markets.json').read_bytes())+json.loads(Path('bench/data/sportradar.json').read_bytes())
assert len(boards)==209 and sum(len(x['prices']) for x in boards)==2893
with open('dated.csv',encoding='utf8') as f:
    rows=list(csv.DictReader(f))
    by_key={(x['board_date'],x['team']):x for x in rows}
    assert len(rows)==len(by_key)==840
for r in dates:
    b=next(b for b in boards if b['date']==r['date'] and b['url']==r['url'])
    assert not b['effective'] and not b.get('verified_cut')
    assert datetime.date.fromisoformat(r['date'])-datetime.timedelta(days=1)==datetime.date.fromisoformat(r['cut'])
    assert r['prices']==[b['prices'][t] for t in teams]
    raw=[100/(100+a) if a>0 else -a/(100-a) for a in r['prices']]
    for m,name in zip('DIPJ',['baseline','market','power','hybrid']):
        v=r['models'][m]
        p=v['p']
        assert math.isclose(sum(p),1)
        assert math.isclose(v['brier'],sum((x-int(i==r['winner']))**2 for i,x in enumerate(p)))
        assert math.isclose(v['loss'],-math.log((50000*p[r['winner']]+.5)/50015))
        for i,t in enumerate(teams):
            x=by_key[r['date'],t]
            assert x['run']==d['id'] and float(x[name])==p[i] and int(x['american'])==r['prices'][i]
            if m=='I':assert math.isclose(p[i],raw[i]/sum(raw))
            if m=='J':assert math.isclose(p[i],(r['models']['D']['p'][i]+raw[i]/sum(raw))/2)
years=sorted(set(r['year'] for r in dates))
for m in 'DIPJ':
    for k in ('brier','loss','top1'):
        means=[statistics.mean(r['models'][m][k] for r in dates if r['year']==y) for y in years]
        print(m,k,round(statistics.mean(means),5),[round(a,4) for a in means])
print(d['id'],len(rows),'dated export rows verified')
