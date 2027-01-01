# Changes

## Last Word Hoops · January 1, 2027

Rebrand of the public product as Last Word Hoops; Baseline preserved as the engine name and mark. Added: original LWH logo system (monogram/lockups/favicon/OG card, self-hosted Archivo), publication routes (/analysis, /analysis/&lt;slug&gt;, /teams, /teams/&lt;slug&gt; for 30 franchises, static pages), Markdown-file CMS with draft/scheduled/published states and revision history, homepage editorial blocks with trending from daily model runs, SEO layer (canonical injection, sitemap, robots, JSON-LD/og per path, staged 301s behind a flag), AdSense/GA4/consent framework fully env-flag-gated and verified against current Google formats (ca-pub- ad code, bare pub- in ads.txt), teams.json, docs (BRANDING/EDITORIAL/MONETIZATION/SEO/PRIVACY). check.mjs extended to the publication pages; passes at 1440 and 390. Ten data-grounded article drafts await owner approval; legal pages draft-only. No statistical model changes: v1.1, WF-3 and SL-1 are untouched.

## 1.1 · December 17, 2026
- Deployed isolated internal application, SQL schema, cached predictions, scheduled jobs and private volumes on Labs.
- Added ten React views, themes, interactive charts, CSV exports, browser scenarios, seed frequencies, conference finals and model diagnostics.
- Imported six source datasets, reran the original benchmark, corrected current postseason seed ordering and added partial head-to-head tiebreaks.
- Verified all ten views in Edge at 1440 and 390 pixels, both themes, search, regression toggle and the scenario engine. The same adjustment gave 62.3 wins and 28.4% title probability on both screens.
- Verified health routes, read-only behavior, container recovery after application restart, isolated synthetic next-day import, mock valid and incomplete market files, initial database restore and response codes on eight pre-existing ports. A whole-host reboot, external routing and elapsed scheduled trigger times were not tested.

## Roadmap
1. Confirm the proxy address, forwarding and source redistribution permissions before public launch. Separate database roles, automate encrypted backups, add alerting and migration tooling.
2. Acquire licensed full box-score history, stable player identity mappings, official availability and lineup data, schedule revisions and a complete contemporary tiebreak implementation. Add live postseason state and season rollover.
3. Validate richer shooting, replacement impact and development features with true historical snapshots. Compare the full model at every checkpoint. Preserve the original model and keep sportsbook inputs isolated.
4. Enable licensed odds adapters when available and accumulate matched history. No paid subscriptions were created.
## UI 1.1.1 · December 17, 2026
- Playoff Simulator updates automatically, with a manual rerun, visible progress, Reset, explicit deltas and scenario seed probabilities. Slider changes cancel superseded calculations. The visitor's inputs remain in the browser.
- Local baseline and scenario use identical seeded draws. The 50,000-trial published forecast remains separate. Team filters carry the selection into the simulator.
- Run node test-scenario.mjs in web to verify all seven adjustments, repeatability, team changes and reset at desktop and mobile widths.

## Historical benchmarking · December 17, 2026
Added /baseline-vs-vegas and read-only exports. WF-2 preserved the first complete run. WF-3 removed unresolved Cup opponents and aligned extra historical fits by game count. Added protected daily snapshots and milestone capture beginning at 395 games. No existing live model predictions were used as historical replays.


## December 17, 2026 · WF-3-34f3198804803c

Added 38 chart dates and 708 prices, previous-day forecasts across three seasons, a Dated odds dashboard and an independently tested CSV. Verified primary coverage remains 0/80. Live forecasts are unchanged.

## December 17, 2026 · SL-1

Added optional live shooting forecasts, a 14-season rolling replay, Shooting Lab and CSV comparisons. See [SL-1](SHOOTING-LIVE.md).

## December 17, 2026 · Shooting & Scoring Efficiency

Renamed the shooting page and added game filters, scoring shares, cold-game records, player estimates, team scenarios, validation charts and exports. Preserved SL-1 and the old URL. Completed 240 historical forecasts plus isolated feature replays. Static research assets deploy alongside the unchanged FastAPI and PostgreSQL services.

## December 18, 2026 · Daily refresh 1

The worker refreshes shooting and pregame championship prices automatically. The overview uses the selected board, and the shooting comparison shows normalized DraftKings probabilities for matching game dates. Added last-good snapshots, stale warnings and scheduled retries. Preserved live model v1.1, SL-1, EFF-2 historical findings and WF-3.
