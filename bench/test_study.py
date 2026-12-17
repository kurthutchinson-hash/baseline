import sys,os
sys.path.append('/app')
from engine import *
from stats import *
from report import outcome,match
import datetime as dt
def tests():
 players()
 import engine
 for y in range(2007,2027):
    g=regular[y]
    for k in steps:
        d=cutoff(y,k)
        assert len(g[g.date<d])<int(k)*30<=len(g[g.date<=d])
    assert len(outcome(y)['cf'])==4
 assert cutoff(2012,'%41')!=cutoff(2012,'41')
 for year in [2024,2025,2026]:
    d=cutoff(year,'10')
    known=fixture(year,d)
    g=regular[year]
    regular[year]=g.copy()
    regular[year].loc[g.game%100000>1200,['team','opp']]='MIA'
    assert np.array_equal(fixture(year,d),known)
    regular[year]=g
    assert (g[g.date<=d].groupby('team').size().reindex(teams).values+np.bincount(known.ravel(),minlength=30)==82).all()
 for year in [2007,2020,2026]:
    cut=cutoff(year,'25')
    before=frame(year,cut)
    original=engine.boxes[year]
    engine.boxes[year]=original.copy()
    engine.boxes[year].loc[original.date>cut,['m','a','pts']]=99999
    g=regular[year]
    regular[year]=g.copy()
    regular[year].loc[g.date>cut,['pts','allowed','won','pace']]=-9999
    after=frame(year,cut)
    for i in (0,4):pd.testing.assert_frame_equal(before[i],after[i])
    for i in (1,2,3):assert np.array_equal(before[i],after[i])
    regular[year]=g;engine.boxes[year]=original
 p={t:2900 for t in teams}
 assert board(dict(list(p.items())[1:]),teams)==None
 assert np.allclose(board(p,teams)['power'],1/30)
 m=metrics(np.ones(30)/30,1);assert np.isclose(m['top3'],.1)
 assert np.isfinite(metrics(np.eye(30)[0],2)['loss'])
 assert compare([(2007,np.eye(30)[1],np.eye(30)[0],1)]*4)['n']==1
 sample=dict(year=2025,verified_cut=20241214,effective='2024-12-15T14:00:00Z',prices=p)
 assert match(sample,2025,'25',20241214)[0]=='A'
 assert match(dict(sample,verified_cut=20241215),2025,'25',20241214)[0]=='D'
 assert match(dict(sample,effective='2024-12-17T12:00:00Z'),2025,'25',20241214)[0]=='D'
 assert match(dict(sample,verified_cut=20241213,effective='2024-12-14T12:00:00Z'),2025,'25',20241214)[0]=='B'
 assert match(dict(sample,verified_cut=20241209,effective='2024-12-10T12:00:00Z'),2025,'25',20241214)[0]=='C'
 print('PASS: 80 cutoff boundaries, season outcomes, 3 future-result and player perturbations, shortened season, odds windows, normalization, scoring and clusters')
if __name__=='__main__':tests()
