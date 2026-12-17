"""Read archived price tables without inventing intraday timestamps."""
import datetime as dt, json,csv,re,hashlib
from pathlib import Path
from bs4 import BeautifulSoup
import pandas as pd
R=Path('research')
out=[]
def add(year,book,prices,url,file,day=None,stamp=None,kind='dated'):
 out.append(dict(year=year,book=book,prices=prices,url=url,date=day,market='NBA championship',published=stamp,effective=None,kind=kind,
 retrieved=dt.datetime.fromtimestamp(file.stat().st_mtime,dt.timezone.utc).isoformat() if file else None,
 sha=hashlib.sha256(file.read_bytes()).hexdigest() if file else None))
alias=dict(BRK='BKN',PHO='PHX',CHA='CHA',CHO='CHA',NOK='NOP',NOH='NOP',NJN='BKN',SEA='OKC')
for y in range(2007,2027):
 file=R/(f'pre{y}.html' if y!=2019 else 'o2.html')
 url=f'https://www.basketball-reference.com/leagues/NBA_{y}_preseason_odds.html'
 if file.exists():
    rows=BeautifulSoup(file.read_bytes(),'lxml').select('tbody tr')
    prices={}
    for row in rows:
        a=row.select_one('th a');v=row.select_one('td[data-stat=odds_fmt]')
        if not a or not v:continue
        t=a['href'].split('/')[2]
        prices[alias.get(t,t)]=int(v.get_text(strip=True).replace('−','-'))
 else:
    file=None
    prices={x['team']:int(x['american']) for x in csv.DictReader(open('engine/data/preseason.csv')) if int(x['year'])==y}
 assert len(prices)==30,(y,prices)
 add(y,'Basketball Reference / Sports Odds History',prices,url,file,kind='preseason')
file=R/'o0.html'
s=file.read_text(encoding='utf8')
charts=[json.JSONDecoder().raw_decode(x)[0] for x in s.split('sbdChart.initChart(')[1:]]
names=re.search(r'"(Atlanta Hawks\|[^"]+)"',Path('web/sim.ts').read_text()).group(1).split('|')
ids=dict(zip(names,'ATL BOS BKN CHA CHI CLE DET IND MIA MIL NYK ORL PHI TOR WAS DAL DEN GSW HOU LAC LAL MEM MIN NOP OKC PHX POR SAC SAS UTA'.split()))
ids.update({'OKC Thunder':'OKC','Minnesota T-Wolves':'MIN','LA Lakers':'LAL'})
url='https://www.sportsbettingdime.com/nba/futures/championship-odds/past-seasons/'
for y,indices in [(2019,[8,9,10,12,13,14]),(2023,[5]),(2024,[4]),(2025,[1,2,3])]:
 prices={}
 for i in indices:
    chart=charts[i]
    roll=y-1; last=0
    for row in chart['data'][1:]:
        day=row[0]['c']
        if day=='---':continue
        if '-' in day and len(day)<9:
            d=dt.datetime.strptime(day,'%d-%b')
            if d.month<last:roll=y
            last=d.month
            day=d.replace(year=roll).date().isoformat()
        if not f'{y-1}-06-01'<=day<=f'{y}-06-30':continue
        for t,v in zip(chart['dataHeader'][1:],row[1:]):
            if not re.fullmatch(r'[+-]?\d+',str(v['c'])) or abs(int(v['c']))<100:continue
            prices.setdefault(day,{})[ids[t['c']]]=int(v['c'])
 for day,board in prices.items():add(y,'Sports Betting Dime average',board,url+'#'+str(y),file,day)
add(2015,'Bovada',dict(zip('CLE GSW SAS ATL CHI HOU LAC MEM DAL POR TOR WAS BOS NOP BKN MIL'.split(),[220,220,350,1200,1200,1600,1800,2800,4000,4000,5000,7500,15000,15000,20000,25000])),
'https://www.cbsnews.com/philadelphia/news/bovada-full-nba-playoffs-championship-odds/',None,'2015-04-16','2015-04-16T16:41:00Z','playoff-publication')
out[-1]['retrieved']=dt.datetime.now(dt.timezone.utc).isoformat()
out[-1]['effective']=out[-1]['published']
Path('bench/data/markets.json').write_text(json.dumps(out,indent=1))
print(len(out),sum(len(x['prices']) for x in out),[(x['date'],len(x['prices'])) for x in out if len(x['prices'])==30 and x['date']])


