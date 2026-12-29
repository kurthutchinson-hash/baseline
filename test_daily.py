from datetime import datetime, timedelta
from unittest.mock import patch
import daily, worker, api
now=datetime.now(daily.CT)
prices=[dict(team={'$ref':f'/nba/seasons/2027/teams/{i}'},value=2400) for i in daily.IDS]
data=dict(items=[dict(type='winLeague',displayName='NBA Championship Winner',futures=[dict(provider=dict(name='DraftKings',active=True),books=prices)])])
assert len(daily.parse_market(data))==30
prices.pop()
try:daily.parse_market(data)
except ValueError:pass
else:raise AssertionError('incomplete board accepted')
for n,delay in enumerate([5,15,45,120,120],1):
    state=f'failed: TimeoutError {n}'
    assert worker.retry_due(state,now,now+timedelta(minutes=delay))
    assert not worker.retry_due(state,now,now+timedelta(minutes=delay-1))
assert not worker.retry_due('ok',now,now+timedelta(days=1))
assert not api.warnings(now,1,1,now,(1,now,'1',0),(1,now),now)
assert len(api.warnings(now,2,2,now,(1,now,'1',6),(2,now-timedelta(hours=20)),now))==3
with patch.object(daily,'get',return_value={'events':[]}):
    try:daily.check_slate(20261218)
    except ValueError:pass
    else:raise AssertionError('empty slate accepted')
with patch.object(daily,'schedule',return_value=[]),patch.object(daily,'get',return_value={'events':[dict(competitions=[dict(competitors=[])],status={'type':{'state':'in'}})]}):
    assert not daily.check_slate(20261218)
print('Market validation, late slate, freshness and retry timing passed')

# Replay startup and scheduling against in-memory rows only.
with patch.object(worker,'connect') as connection, patch.object(worker,'datetime') as clock, patch.object(worker,'job') as called:
    query=connection.return_value.__enter__.return_value.execute
    morning=datetime(2026,12,18,8,0,tzinfo=daily.CT)
    clock.now.return_value=morning
    query.return_value=[]
    worker.recover()
    names=['scores','forecast','vegas','shooting']
    assert [c.args[0] for c in called.call_args_list]==names
    called.reset_mock()
    query.return_value=[(n,morning,morning,'ok') for n in names]
    worker.recover()
    called.assert_not_called()
    clock.now.return_value=morning.replace(hour=11,minute=10)
    worker.recover()
    called.assert_called_once_with('vegas',daily.vegas)
    called.reset_mock()
    query.return_value[-1]=('shooting',morning,None,'failed: ValueError 1')
    clock.now.return_value=morning+timedelta(minutes=4)
    worker.recover()
    called.assert_not_called()
    clock.now.return_value=morning+timedelta(minutes=5)
    worker.recover()
    called.assert_called_once_with('shooting',daily.shooting,1)
print('Missed runs, duplicate suppression, scheduled market refresh and restart retries passed')
