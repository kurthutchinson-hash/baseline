"""Parse public chart tooltips and derive previous-day forecast dates."""
import json, re, datetime as dt, hashlib
from pathlib import Path
import pandas as pd

D=Path('bench/data')
def parse():
    file=Path('research/sportradar.json')
    raw=json.loads(file.read_bytes())
    names=re.search(r'"(Atlanta Hawks\|[^"]+)"',Path('web/sim.ts').read_text()).group(1).split('|')
    ids=dict(zip(names,'ATL BOS BKN CHA CHI CLE DET IND MIA MIL NYK ORL PHI TOR WAS DAL DEN GSW HOU LAC LAL MEM MIN NOP OKC PHX POR SAC SAS UTA'.split()))
    ids.update({'Los Angeles Clippers':'LAC','LA Clippers':'LAC','LA Lakers':'LAL'})
    dates={}
    for group in raw['series'].values():
        seen=set()
        for t in group:
            if not re.search(r'[A-Z]+ \d+, 20\d\d',t):continue
            day=dt.datetime.strptime(re.search(r'[A-Z]+ \d+, 20\d\d',t)[0],'%B %d, %Y').date().isoformat()
            assert day not in seen,day
            seen.add(day)
            prices=dates.setdefault(day,{})
            for name,a,p in re.findall(r'\n([^\n]+)\n([+-]\d+)\n([\d.]+)%',t):
                team=ids[name]
                a=int(a)
                assert team not in prices and abs(a)>=100,(day,name,a)
                if a>0: assert abs(float(p)-100*(100 if a>0 else -a)/(100+abs(a)))<.051,(day,name,a,p)
                prices[team]=a
    rows=[dict(year=2026,book='Sports Betting Dime / Sportradar',prices=v,url=raw['url'],date=k,market='NBA championship',published=None,effective=None,kind='dated',retrieved=raw['retrieved'],sha=hashlib.sha256(file.read_bytes()).hexdigest(),archive='https://www.sportsbettingdime.com/nba/futures/championship-odds/past-seasons/') for k,v in sorted(dates.items()) if v]
    (D/'sportradar.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(len(rows),sum(len(b['prices']) for b in rows),sum(len(b['prices'])==30 for b in rows))

def eligible(archive,g):
    regular=g[g.post==0]
    for b in archive:
        if b['kind']!='dated' or len(b['prices'])!=30:continue
        days=regular[regular.year==b['year']].date
        date=int(b['date'].replace('-',''))
        if days.min()<date<=days.max():
            yield b,'@'+(dt.date.fromisoformat(b['date'])-dt.timedelta(days=1)).strftime('%Y%m%d')

if __name__=='__main__':
    parse()
    print(' '.join(k for b,k in eligible(json.loads((D/'markets.json').read_bytes())+json.loads((D/'sportradar.json').read_bytes()),pd.read_csv(D/'games.gz'))))


