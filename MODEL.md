# Baseline model card

## Provenance and versions
The unchanged v1.0 ZIP on Labs has SHA-256 ce8a93516cb1c4edb0644cde3dd0a25e5aa72b949bfd00ff8d67e2b3a97e2d0c. See engine/README.md for its original feature definitions, historical sources and assumptions. Version 1.1 retains its weights and changes current-season seeding and reporting. The published December 16 simulation has seed 20261216, 50,000 paths, 395 results, 835 remaining fixtures and 30 franchises.

The fit uses 2006–07 through 2025–26. Features include iterative opponent-adjusted offense and defense, win rate, previous margin, two years of playoff wins, shooting corrections, recent absences, coach performance and matchup residuals. Schedule strength enters via the adjustments. Logistic regression estimates regular-season coefficients and a shrunk postseason deviation. The title forecast comes from simulated results. Market prices never enter this fit.

The league uses conference play-ins, then best-of-seven rounds with the 2–2–1–1–1 home sequence. The new code fixes the ordering of teams promoted from ninth and tenth into the eight-team field. Isolated two-team ties use head-to-head results. Larger ties, remaining criteria and exact historical qualification rules are approximated. See [NBA standings rules](https://www.nba.com/standings). Browser scenarios retain the prototype's random tiebreaks and seed 20931. They run 10,000 paths. Reported standard errors describe Monte Carlo noise only. A zero simulated frequency is not proof of impossibility.

## Validation on Labs
Each test year uses earlier seasons only for fitting. The first six seasons initialize training. Main December-style features freeze at the end of the day containing the 380th game.

| Target | Games | Accuracy | Brier | Home Brier | Without shooting | Log loss |
|---|---:|---:|---:|---:|---:|---:|
| Regular season | 11,520 | 64.00% | 0.221194 | 0.245629 | 0.221115 | 0.632140 |
| Postseason | 1,174 | 63.54% | 0.230581 | 0.245053 | 0.230178 | 0.655076 |

The shooting refit slightly improves both Brier scores when those features are excluded. No statistical significance claim is warranted. The original model stays available for comparability. Public calibration bins report average forecast, observed outcome and count.

The original championship replay scores 0.761377 on multiclass Brier across 2013–26. The eventual champion ranked in the top three and top five in 12 of 14 years. The exceptions were sixth in 2013 and sixteenth in 2023. Replays use 10,000 paths and the realized remaining schedule. Historical seeding and the bubble are approximate. In the separate seven-season preseason study the prior-margin model scored 0.957263 versus 0.885155 for the market. These results do not establish a betting edge.

The checkpoint study contains 140 tests over the same 14 years. It fits a separate regularized softmax benchmark for each checkpoint using prior margin, current margin, postseason wins and postseason margin. League-average game counts freeze at day end. Playoff inputs stop before each round's opening date. Regular-season end and round one can coincide because play-in results are missing. This study cannot validate the complete player model at those dates.

## Information limits
Three-point expectations pool current and three prior seasons by attempts, across teams. No prior attempts means no historical correction. The supplied aggregates contain opponent corrections based on actual shooters. After December 16 the initial opponent adjustment is fixed and newly faced attempts use updated pooled rates. Initial last-five appearances have counts without order, so the transition approximates those games as the most recent appearances. After five new games the window contains observed games. Normalized-name joins may need manual reconciliation for trades or aliases. Full-season and career FG, 2P and FT histories are absent. These rates are calculated only over newly ingested box scores. Lineup impact, player development and injury duration are not fitted. The scenario availability effect is visitor-supplied.

The archived DraftKings observation at 2026-12-15 15:02 UTC uses games through December 14. Prices are converted to implied probabilities and divided by their sum across all teams. The market gap is the matched model probability minus the normalized board. The current forecast cannot replace an earlier cutoff. Date-level matching cannot identify all intraday news.

The original file and Linux rerun differ slightly in forecast frequencies. The v1.0 Linux rerun placed San Antonio at 26.506% versus 26.558% in the supplied file. Version 1.1 gives 26.296%, Boston 20.964%, Houston 16.252%. Do not interpret version differences as daily movement.

## Historical reconstruction
The distinct WF-3 benchmark uses checkpoint-specific walk-forward training and additional source histories. [Methods](BENCHMARK.md) and [results](REPORT.md) document information cutoffs and the limitations of market evidence. The historical extension does not change live coefficients.

## December 17, 2026 · Shooting & Scoring Efficiency

EFF-2 retains the archived WF-3 control and shooting models and adds residualized efficiency and variance forecasts. See [METHODOLOGY.md](METHODOLOGY.md) and [BENCHMARKS.md](BENCHMARKS.md). Model B remains in production. No league-wide dependency penalty is applied.
