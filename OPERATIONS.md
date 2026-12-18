# Operations

The running containers mount /opt/baseline on Labs. Confirm the mount before releasing code. Use PYTHONNOUSERSITE=1 for docker-compose. Inspect docker logs --tail=80 baseline_worker_1 and [job status](https://baseline.qsaf.net/api/status). Job timestamps are UTC. The schedules below use America/Chicago.

| Job | Schedule | Scope |
|---|---|---|
| Scores | 04:00 daily | ESPN completed boxes for unimported scheduled days through yesterday |
| Transactions | 04:20 daily | Latest ESPN page |
| Rosters | 04:30 daily | ESPN league and 30 team lists |
| Forecast | 05:00 daily | Regenerate the model from compact inputs and cached boxes |
| Injuries | Every even hour at :10 | ESPN secondary reports |
| Vegas | 05:10, 11:10, 15:10 | DraftKings championship futures via ESPN before the first game |
| Shooting | 05:20 daily | Team and player boxes, shot locations and forecasts A, B and C |
| Supplemental markets | 00:00, 06:00, 12:00, 18:00 | Local CSV inbox |
| Validation | Sunday 03:00 | Expanding-window replays and checkpoint diagnostics |

The worker checks the local season schedule. New game dates require updating engine/data/schedule.csv if the league reschedules a game. Preserve all 1,230 fixtures. An incomplete day stops the import. Box scores must reconcile player points and threes with team totals. Requests are spaced, have timeouts and retry transient failures up to three attempts. Authorization failures and rate limits stop the job. No credentials or paid feeds are used. The NBA CDN and official injury page returned 403, and NBA Stats timed out. ESPN availability and schema may change.

The worker checks persisted job timestamps every minute and at startup. It catches up the latest due scores, forecast, Vegas and shooting runs. Failed jobs in this group retry after 5, 15 and 45 minutes, then every two hours until the next scheduled run resets the sequence. A closed slate skips prices. Missed prices are never backdated. A worker heartbeat is checked every minute. Docker restarts exited containers, but a failed health check alone does not force a restart. Use the following manual retry commands only when the matching scheduled job is idle.

The dashboard checks status every five minutes. It prompts for a reload when a revision changes, preserving open simulations. Data warnings cover missing or lagging cutoffs, prices older than 18 hours, and forecast or shooting checks older than 26 hours. The previous scheduled game day becomes mandatory at 06:00. Review the fixed 2026–27 season inputs and market eligibility before postseason or season rollover.

The worker stores each shooting revision as one efficiency row in feeds. It keeps the previous snapshot if required checks fail. A snapshot with at least 97% reconciled team play-by-play rows can publish with a warning and retry. The browser pins all three resources to one revision. The active deployment requires bench/sim.so and eff/eff.so built for the worker, frozen eff/daily inputs, and the baseline model volume. Run python test_daily.py inside the worker and node test-daily.mjs from web against the deployed site.

```sh
docker exec baseline_worker_1 python -c 'import worker as w; w.job("scores",w.scores)'
docker exec baseline_worker_1 python -c 'import worker as w; w.job("forecast",w.publish)'
docker exec baseline_worker_1 python verify.py
```

## Importing odds

Create a UTF-8 CSV with header `team,american,book,observed,cut`. Each file needs 30 unique franchise codes, whole American prices with magnitude at least 100, one exact provider name, an ISO timestamp with offset and a matching YYYYMMDD completed-game cutoff. Supported labels are DraftKings, FanDuel, BetMGM, Caesars and The Odds API. The operator must verify no intervening game or material information change. Use a unique file name. Copy it to a staging name before making it visible.

```sh
docker exec -i baseline_worker_1 sh -c 'cat > /models/board.tmp && mv /models/board.tmp /models/board.csv' < board.csv
docker exec baseline_worker_1 python -c 'import worker as w; w.job("odds",w.odds)'
```

The worker accepts only existing game cutoffs, ignores duplicate book/timestamp pairs and renames completed files to .processed. Check logs and correct an invalid file before retrying. An empty inbox reports a successful check and does not imply fresh prices. The interface reads the latest 60 matched boards.

## Backup and restore

A private initial dump is in ~/baseline-backups/initial.dump. A test restore to a temporary database verified the forecast row. For a fresh backup use the commands below. Archive the release separately. Protect .env outside the release archive. Keep an encrypted off-host copy under owner control. No off-host transfer or scheduled backup service was configured.

```sh
umask 077
mkdir -p ~/baseline-backups
stamp=$(date -u +%Y%m%dT%H%M%SZ)
docker exec baseline_db_1 pg_dump -U postgres -Fc baseline > ~/baseline-backups/$stamp.dump
docker exec -i baseline_db_1 pg_restore -l < ~/baseline-backups/$stamp.dump
docker exec baseline_worker_1 tar -C /models -czf - . > ~/baseline-backups/$stamp.models.tgz
```

Restore into a new database and validate before switching. Substitute the desired dump path and a unique name for each rehearsal.

```sh
docker exec baseline_db_1 createdb -U postgres baseline_restore
docker exec -i baseline_db_1 pg_restore --exit-on-error -U postgres -d baseline_restore < ~/baseline-backups/initial.dump
docker exec baseline_db_1 psql -U postgres -d baseline_restore -c 'SELECT cut,version FROM forecasts'
```

For recovery only, stop web and worker, check that no other clients are connected to baseline, then use psql connected to postgres to rename baseline to an unused recovery name and baseline_restore to baseline. Keep the displaced database until the recovered service is validated. Restore the matching release and model files or regenerate from the original compact inputs and imported boxes. Start the services and verify all three endpoints. The public API reads PostgreSQL even if model files need regeneration.

## Research operations
Use sh bench/run.sh status for historical job progress. [BENCHMARK.md](BENCHMARK.md) covers launch, resume, validation and prospective monitoring. Existing backups include the research schema. The pre-migration and post-release backups on Labs are pre-benchmark-1797525287.dump and post-benchmark-wf3.dump.
