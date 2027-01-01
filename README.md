# Last Word Hoops

**Basketball. Measured.** Independent NBA analytics, powered by the Baseline
prediction engine (v1.1) — read-only forecasting for 2026–27.

[Internal site](http://10.11.12.6:8095/) · [Job status](http://10.11.12.6:8095/api/status)

Current hostnames: baseline.qsaf.net (live) → lastwordhoops.com (owner-managed
cutover in progress; see DEPLOYMENT.md and SEO.md). Public routing, TLS and
DNS remain owner-managed.

## Start here
- [Architecture](ARCHITECTURE.md) covers the services and [schema](schema.sql).
- [Deployment](DEPLOYMENT.md) covers installation, the proxy and rollback.
- [Operations](OPERATIONS.md) covers jobs, backup, recovery and market imports.
- [Model](MODEL.md) covers the forecast, validation and limits.
- [Change history](CHANGELOG.md) records tests and the roadmap.

The current client is web/main.tsx. The server entry points are api.py and worker.py. The earlier offline builder and public folder are reference artifacts. Use the original Baseline-Labs.zip to reproduce v1.0. Do not publish this source directory.

## Coverage on December 17, 2026
The forecast uses 395 completed games and 835 scheduled games. Data includes 507 player-team rows for three-point analysis. ESPN coverage starts December 16 for detailed box scores and December 17 for roster, injury and transaction snapshots. The only supplied regular-season market is a December 15 DraftKings board. Daily snapshots accumulate by game date. No weekly movement appears until a matching prior date exists.

This release is season-specific. Review the data sources and redistribution permissions before external launch. Browser checks support the public HTTPS site.

## Historical accuracy study
[Baseline vs. Vegas](https://baseline.qsaf.net/baseline-vs-vegas) covers 2006–07 through 2025–26. See [the executive report](REPORT.md) and [reproduction guide](BENCHMARK.md). Study version WF-3 is separate from the active v1.1 forecast.


See [Dated odds](BENCHMARK.md#dated-odds-supplement--wf-3-34f3198804803c) for the exploratory 28-date comparison and [executive results](REPORT.md).

[Live shooting comparison and operations](SHOOTING-LIVE.md)

## December 17, 2026 · Shooting & Scoring Efficiency

[Shooting & Scoring Efficiency](https://baseline.qsaf.net/#Shooting-&-Scoring-Efficiency) includes ten sections and the preserved SL-1 panel. See [findings](BENCHMARKS.md) and [methods](METHODOLOGY.md). The current tab refreshes daily after the main forecast. [Operations](OPERATIONS.md) describes the automatic prices, shooting checks and retries.
