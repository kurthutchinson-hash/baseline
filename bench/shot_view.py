from pathlib import Path
import pandas as pd
root=Path('SHOT-1')
d=pd.read_csv(root/'teams.csv')
g=pd.read_csv('bench/data/games.gz')
g=g[(g.year>=2007)&(g.post==0)].sort_values(['date','game'])
g['block']=g.groupby(['year','team']).cumcount()//10
b=g.groupby(['year','team','block']).agg(m=('threes','sum'),a=('att','sum'),n=('date','size')).reset_index()
page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Baseline • Shooting study</title>
<style>body{background:#091721;color:#eaf1f4;font:16px/1.5 system-ui;margin:5% auto;padding:0 4%;max-width:920px}header,small{color:#5cd6c3;letter-spacing:2px}h1{font-size:clamp(30px,5vw,50px);letter-spacing:-1px;margin:12px 0}p{color:#bdcad4}select{font:inherit;background:#142934;color:inherit;border:1px solid #395663;padding:8px;border-radius:6px;margin:5px}section{padding:4%;border:1px solid #28424e;border-radius:14px;margin:24px 0;background:#10222e}h2{margin:0 0 10px}table{border-collapse:collapse;width:100%}td,th{text-align:right;padding:10px;border-bottom:1px solid #28424e}td:first-child,th:first-child{text-align:left}#bars{display:flex;align-items:end;height:200px;gap:2%;font-size:clamp(10px,2vw,14px)}#bars div{flex:1;text-align:center}b{display:block;color:#09212b;padding:4px 0;border-radius:5px 5px 0 0}article{overflow:auto}</style>
<header>BASELINE &nbsp; / &nbsp; SHOT–1</header><h1>Does shooting improvement last?</h1>
<p>Explore 20 NBA seasons. Each bar covers up to ten consecutive regular-season games. The table shows how adding shooting information changed championship probabilities at each league checkpoint.</p>
<label>Season <select id=y></select></label> <label>Team <select id=t></select></label>
<section><h2 id=title></h2><small>THREE-POINT ACCURACY</small><div id=bars></div><p>Game ranges run from left to right. Hover over a bar for makes and attempts. The full season is shown for context. Forecasts only use games completed by their cutoff.</p></section>
<section><h2>Title probability</h2><article><table><thead><tr><th>Through</th><th>GP</th><th>3P%</th><th>Baseline</th><th>+ Trend</th><th>+ Recent</th></tr></thead><tbody id=results></tbody></table></article>
<p>Trend measures the slope of three-point accuracy across all games played, weighted by attempts. Recent compares the last ten games with prior games, using half the games when fewer than twenty have been played. Each signal was tested separately.</p></section>
<script>const data=DATA, blocks=BLOCKS;
const el=id=>document.getElementById(id),year=el('y'),team=el('t');
for(const y of [...new Set(data.map(x=>x.year))].sort((a,b)=>b-a))year.add(new Option((y-1)+'–'+String(y).slice(-2),y))
for(const t of [...new Set(data.map(x=>x.team))].sort())team.add(new Option(t,t))
function draw(){
let match=x=>x.year==year.value&&x.team==team.value,rows=data.filter(match).sort((a,b)=>a.stage-b.stage)
el('title').textContent=team.value+(rows[0].champion?' · NBA champions':'')
el('bars').innerHTML=blocks.filter(match).map(x=>{let pct=100*x.m/x.a;return '<div title="'+x.m+' of '+x.a+'"><b style="height:'+pct*3+'px;background:#5cd6c3">'+pct.toFixed(1)+'%</b>'+(x.block*10+1)+'–'+(x.block*10+x.n)+'</div>'}).join('')
el('results').innerHTML=rows.map(x=>'<tr>'+[x.cut,x.gp,x.pct.toFixed(1)+'%',...[x.base_title,x.slope_title,x.recent_title].map(v=>(100*v).toFixed(2)+'%')].map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')}
year.onchange=()=>{team.value=data.find(x=>x.year==year.value&&x.champion).team;draw()};team.onchange=draw;year.onchange()
</script>"""
(root/'shooting.html').write_text(page.replace('DATA',d.to_json(orient='records')).replace('BLOCKS',b.to_json(orient='records')),encoding='utf8')
