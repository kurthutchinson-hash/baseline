"""Rebuild all three current shooting resources off-line in one staging directory."""
import json,os,sys,urllib.request,shutil
from pathlib import Path
import numpy as np
import pandas as pd
from db import connect
from feed import get,code
R=Path(__file__).resolve().parent
D=R/'daily'
ids=dict(enumerate('ATL BOS CLE NOP CHI DAL DEN GSW HOU LAC LAL MIA MIL MIN BKN NYK ORL IND PHI PHX POR SAC SAS OKC TOR UTA MEM WAS DET CHA'.split(),1610612737))
rename=dict(game_id='nba',person_id='pid',field_goals_made='fm',field_goals_attempted='fa',three_pointers_made='m',three_pointers_attempted='a',free_throws_made='tm',free_throws_attempted='ta',rebounds_offensive='orb',rebounds_defensive='drb',assists='ast',turnovers='tov',blocks='blk')
def fetch(path,name,usecols=None):
    url='https://github.com/sportsdataverse/sportsdataverse-data/releases/download/'+name
    dest=path/name.split('/')[-1]
    with urllib.request.urlopen(url,timeout=45) as response,dest.open('wb') as f:
        shutil.copyfileobj(response,f)
    return pd.read_csv(dest,usecols=usecols,low_memory=False)

def boxes(path,kind):
    b=fetch(path,f'nba_stats_{kind}_boxscores/{kind}_boxscores_2027.csv').rename(columns=rename)
    b=b[b.season_type_id==2].copy()
    b['team']=b.team_id.map(ids)
    b['home']=b.side.eq('home').astype(int)
    return b

def context(g):
    # Keep the pinned official contextual totals and cache ESPN supplements.
    src=pd.read_csv(R/'data/games.gz').query('year==2027')
    cols=['bench','paint','fast','offTO','second']
    g=g.merge(src[['game','team',*cols]],on=['game','team'],how='left',validate='1:1')
    for gid in g.loc[g.game>400000000,'game'].unique():
        with connect() as db:
            saved=db.execute("select payload from feeds where source='eff-context' and ref=%s",(str(gid),)).fetchone()
        if saved:extra=saved[0]
        else:
            b=get('summary?event='+str(gid))['boxscore']
            extra={}
            for team in b['teams']:
                s={a['name']:a['displayValue'] for a in team['statistics']}
                extra[code(team)]={key:int(s[k]) for key,k in [('paint','pointsInPaint'),('fast','fastBreakPoints'),('offTO','turnoverPoints'),('second','secondChancePoints')] if k in s}
            for team in b['players']:
                group=team['statistics'][0]
                active=[a for a in group['athletes'] if a.get('stats')]
                if all('starter' in a for a in active) and sum(a['starter'] for a in active)==5:
                    extra[code(team)]['bench']=sum(int(a['stats'][group['keys'].index('points')]) for a in active if not a['starter'])
            with connect() as db:
                db.execute("insert into feeds(source,ref,payload) values('eff-context',%s,%s) on conflict do nothing",(str(gid),json.dumps(extra)))
        for t,v in extra.items():
            for k,a in v.items():g.loc[(g.game==gid)&(g.team==t),k]=a
    return g

def verified_zones(g):
    valid=(g.n==g.fa)&(g.made==g.fm)&(g.attempts3==g.a)
    if not (valid | (g.att==g.a)).all():
        raise ValueError('waiting for play-by-play to confirm revised three-point attempts')
    return valid

def zones(path,g):
    a=fetch(path,'nba_stats_pbp/nba_play_by_play_2027.csv.gz','game_id team_id shot_distance is_field_goal shot_value is_made_shot is_assisted is_pullup x_legacy y_legacy seconds_into_possession'.split())
    a=a[a.is_field_goal.eq(True)&a.shot_value.isin([2,3])].copy()
    a['team']=a.team_id.map(ids);a['nba']=a.game_id
    a=a.merge(g[['nba','team','game']],on=['nba','team'],validate='m:1')
    v=a.shot_value;d=a.shot_distance
    a['corner']=(v==3)&a.y_legacy.le(89)&a.x_legacy.abs().ge(219)
    a['above']=(v==3)&~a.corner&d.lt(40)
    a['rim']=(v==2)&d.lt(4)
    a['mid']=(v==2)&((a.x_legacy.abs()>80)|(a.y_legacy>137.5))
    a['midpts']=2*a.mid*a.is_made_shot
    a['rimM']=a.rim&a.is_made_shot
    a['ass3']=(v==3)&a.is_assisted
    a['pull3']=(v==3)&a.is_pullup
    a['half']=v*a.is_made_shot*a.seconds_into_possession.ge(8)
    a['half3']=a.half*(v==3)
    a['zone']=np.select([a.rim,a.mid,v==2,a.corner,a.above],[0,1,2,3,4],default=5)
    a['xpts']=v*a.zone.map(pd.read_csv(D/'zones.csv',index_col=0).prob)
    a['is3']=v.eq(3)
    z=a.groupby(['game','team'])
    t=z['corner above rim mid midpts rimM ass3 pull3 half half3 xpts'.split()].sum()
    t['attempts3']=z.is3.sum()
    t['dist']=z.shot_distance.mean()
    t['n']=z.size();t['made']=z.is_made_shot.sum()
    g=g.merge(t.reset_index(),on=['game','team'],how='left',validate='1:1')
    valid=verified_zones(g)
    if valid.mean()<.97:raise ValueError('play-by-play not current')
    g.loc[~valid,t.columns]=np.nan
    z=g[valid]
    x=z.groupby('team')[['fa','xpts','half','half3']].sum()
    u=z.groupby('opp')[['xpts','fa','rim','rimM']].sum()
    pd.DataFrame(dict(location=x.xpts/x.fa,againstLocation=u.xpts/u.fa,rimAllow=u.rimM/u.rim,halfShare=x.half3/x.half,stage=25,year=2027)).to_csv(path/'zone-features.csv',index_label='team')
    return g

def validate_scores(g):
    # Only a single reclassified miss is eligible. zones() must corroborate
    # it, and player totals must reconcile before a snapshot can publish.
    valid=(g.pts==g.points)&((g.att-g.a).abs()<=1)&(g.threes==g.m)&(g.pts==2*g.fm+g.m+g.tm)
    if not valid.all():raise ValueError('NBA and forecast totals differ')

def prepare(path,cut):
    g=pd.read_csv(Path('/models')/str(cut)/'games.csv.gz').query('year==2027 and post==0').sort_values(['date','game']).copy()
    assert g.date.max()==cut and not g.duplicated(['date','team']).any()
    t=boxes(path,'team')
    # Source IDs differ for ESPN additions. Require unique matching sides and both scores.
    home=t[t.home==1].set_index('nba');away=t[t.home==0].set_index('nba')
    mapped={}
    for r in g[g.home==1].itertuples():
        if r.game<400000000:mapped[r.game]=r.game;continue
        h=home[(home.team==r.team)&(home.points==r.pts)&(home.m==r.threes)]
        v=away[(away.team==r.opp)&(away.points==r.allowed)]
        keys=h.index.intersection(v.index)
        if len(keys)!=1:raise ValueError(f'waiting for NBA team box {r.game}')
        mapped[r.game]=keys[0]
    assert len(set(mapped.values()))==len(mapped)
    g['nba']=g.game.map(mapped)
    g=g.merge(t[['nba','team','home','points','fm','fa','m','a','ta','tm','orb','drb','ast','tov','blk']],on=['nba','team','home'],how='left',validate='1:1')
    validate_scores(g)
    g=zones(path,context(g))
    p=boxes(path,'player')
    p=p[p.minutes.notna()|(p.fa>0)|(p.ta>0)].copy()
    p['mins']=pd.to_numeric(p.minutes.str.split(':').str[0],errors='coerce').fillna(0)
    p['name']=p.first_name.fillna('')+' '+p.family_name.fillna('')
    p['birth']=p.pid.map(pd.read_csv(D/'birth.csv',index_col=0).birth).fillna(0)
    p=p.merge(g[['nba','game','home','team','year','date','opp','post']],on=['nba','home','team'],validate='m:1')
    cols=['fm','fa','a','m','tm','ta']
    if not np.array_equal(p.groupby(['game','team'])[cols].sum().sort_index().values,g.set_index(['game','team'])[cols].sort_index().values):raise ValueError('waiting for matching player totals')
    p=p['game home pid name birth mins fm fa m a tm ta tov year date team opp post'.split()].copy()
    p.to_csv(path/'players.gz',index=False,compression='gzip')
    p.assign(pts=2*p.fm+p.m+p.tm).to_csv(path/'live.csv',index=False)
    g.to_csv(path/'games.gz',index=False,compression='gzip')
    return g,p

def compact(a):return dict(cols=list(a.columns),data=json.loads(a.to_json(orient='values',double_precision=6)))
def main(path,cut):
    os.environ['EFF_STAGE']=str(path)
    live=json.loads(Path('/models/eff-current.json').read_bytes())
    assert live['cut']==cut
    g,p=prepare(path,cut)
    import features as f,fit
    train=pd.read_csv(D/'train.gz')
    z,s,_=f.estimates(2027,cut,[train])
    t=f.team(2027,cut,z,s)
    assert np.isfinite(t).all().all() and all(t.loc[k,'gp']==v['gp'] for k,v in live['base'].items())
    t.to_csv(path/'2027-25.csv')
    fit.e.players()
    history=[fit.inputs(y,'25')[2] for y in range(2000,2027)]
    obj,pred,_=fit.inputs(2027,'25')
    values,cdf,latent,_=fit.predict(history,pred,2027)
    v=fit.simulate(obj,2027,50000,2027000000+cut%10000,values,cdf,latent)
    assert live['teams']==fit.e.teams and np.isclose(v[:,0].sum(),1230)
    live['C']=dict(rows={team:dict(zip(['projected_wins','playoffs','finals','title'],[r[0],*r[3:6]])) for team,r in zip(live['teams'],v)})
    for phase,res in zip(['reg','post'],values):
        prob=res['prob'].clip(.001,.999)
        live['C'][phase]=np.log(prob/(1-prob)).tolist()
    original=json.loads(Path('dist/eff/live.json').read_bytes())
    live.update(missingPbp=int(g.n.isna().sum()),pbpThrough=int(g.loc[g.n.notna(),'date'].max()),adaptive=original['adaptive'],playRatio=original['playRatio'],rate=g.a.sum()/g.fa.sum())
    games=compact(g['date team opp home post pts pace fm fa m a tm ta orb drb ast tov blk bench fast offTO paint second corner above rim mid midpts rimM ass3 pull3 half half3 xpts dist'.split()])
    p['player']=pd.factorize(p.pid)[0]
    games['attempts']=compact(p[['date','team','player','a']])['data']
    players=dict(cut=cut,teams=json.loads(t.reset_index(names='team')['team x2 x3 xf ox2 ox3 oxf dep hhi top bad corr2 corr3 corrf opp3'.split()].to_json(orient='records',double_precision=6)),players=compact(z.drop(columns=['pid'])))
    result={'live':live,'2027':games,'players-2027':{'25':players}}
    (path/'output.json').write_text(json.dumps(result,allow_nan=False))
    print('validated',len(g)//2,'games',len(z),'players',g.n.notna().sum(),'play-by-play rows')
if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]))
