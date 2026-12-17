# NBA championship forecast • December 17, 2026

Open **results/NBA-Forecast.html** in a browser. All data is embedded. Select a team or switch to the market and shooting tabs. No server, key, GPU or network connection is needed to read it.

## Run locally

Use Python 3.12. On macOS or Linux, open a terminal in this unzipped directory.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py --test
```

On Windows use `py -3.12 -m venv .venv` and call `.venv\Scripts\python.exe` instead of python for the last two commands. Normal runs use only the compact local inputs. Output goes in results. The random seed defaults to 20261216. A smaller smoke test can use `python run.py --sims 2000`. Run the full test again to restore the packaged estimates.

For a hypothetical sustained 2-point improvement in Miami's per-game margin and 1-point decline for Boston, run the following.

```sh
python run.py --adjust MIA=2 --adjust BOS=-1
```

Open scenario/NBA-Forecast.html. The scenario changes game probabilities through the fitted offense and defense slopes. The matched market tab always keeps the unmodified baseline. A scenario is an assumption and can double-count injuries already reflected in results. No live injury feed is connected.

## Data and forecast timing

Years are season-ending years. League results through December 16 include 395 games. The remaining 835 fixtures complete an 82-game schedule for each franchise. The December 15 morning DraftKings comparison uses a separate forecast through December 14, before that evening's games. All 30 team records agree with the quoted board. Divide each implied probability by the sum across the league to remove the sportsbook margin proportionally. The gap is model minus normalized market probability. It is not expected profit.

- [Eoin Moore, historical NBA data](https://www.kaggle.com/datasets/eoinamoore/historical-nba-data-and-player-box-scores) supplies TeamStatistics.csv and PlayerStatistics.csv. Integer game IDs beginning with 2 identify regular-season games including qualifying Cup games. IDs beginning with 4 identify playoffs. Franchise IDs link relocated teams. The bundle contains derived features and reduced game results. Home and game ID identify the team even where player team IDs are missing.
- [Basketball Reference schedule](https://www.basketball-reference.com/leagues/NBA_2027_games.html) supplies October through April matchups. [Historical preseason title prices](https://www.basketball-reference.com/leagues/NBA_2026_preseason_odds.html) use the corresponding pages for 2020 through 2026.
- [NBA guide](https://cdn.nba.com/manage/2026/10/2026-27-NBA-Guide_v2.pdf) team histories and [NBA coaching tracker](https://www.nba.com/news/2026-coaching-tracker) supply opening coaches. Franchise records are credited to the opening coach for that season, including seasons with a coaching change. This proxy cannot isolate coaching ability.
- [Scores and Stats](https://www.scoresandstats.com/blog/nba-championship-odds-predictions/) recorded the DraftKings board at 10:02 a.m. ET December 15. Live webpages may subsequently change.

To refresh during this regular season, download both complete source CSVs in the same schema and run `python prepare.py TeamStatistics.csv PlayerStatistics.csv` and then `python run.py --test`. Back up data first. The rebuild replaces the compressed tables. Update schedule.csv if games move. The historical market snapshot stays fixed. For a new market date, replace market.csv with all 30 prices and records and change the 20261214 cutoff in prepare.py and run.py plus the dashboard dates. This version is specific to 2026–27. It does not automatically ingest new odds, change seasons, model trades or simulate future injuries.

## What the model learns

The model fits 20 completed seasons from 2006–07 through 2025–26. Earlier games supply prior features. For each historical year, features freeze after the day containing the 380th league game. The remaining games supply labels. Each team has a slightly different game count. Team possessions are estimated with FGA + 0.44 × FTA − offensive rebounds + turnovers, averaged over both teams. Offense and defense are centered on league scoring and adjusted iteratively for opponent strength and home imbalance. Higher values are better. Other features include win rate, previous margin, playoff wins over two seasons, the opening coach's previous three seasons with shrinkage, and head-to-head scoring residuals. Recent absences use scoring contributions of players who appeared earlier but missed the last five games. That proxy misses players out all season and can include players who were traded, rested or benched.

Each player contributes 3 × (attempts × pooled hit rate − observed makes) divided by team games. Pooled rates combine up to three prior seasons and the current sample across teams. Players without prior attempts contribute zero. Opponent adjustment reverses the same calculation using attempts actually faced. The two changes are scenarios. Learned coefficients determine their influence. One historical attempt discrepancy appeared in the 2022–23 snapshot. Current attempts reconcile. The model makes no assumption that every missed shot represents bad luck.

A regularized logistic regression uses feature differences and home court with a separate block of postseason adjustments. Coefficients are on the scales in model.py. The regularization setting and feature scales are design choices. The game model never sees odds. Each simulation plays the remaining schedule, seeds conferences by win percentage with random tiebreaks, plays the play-in, then draws best-of-seven series with the 2-2-1-1-1 home pattern. A seven-game draw is equivalent for series winners even when a team clinches early. Team strengths stay fixed. Simulations do not represent parameter uncertainty. Near 25% title probability, 50,000 trials give roughly 0.19 percentage points of simulation standard error. Real forecast uncertainty is larger. Zero successes do not mean impossibility.

## Validation and limits

The first six seasons initialize the model. For each ending year 2013–26 the fit uses only earlier years. Game tests compare predictions to a historical home-win benchmark and a refit excluding both shooting adjustments. The game Brier score is mean squared probability error. The title score sums squared errors across all teams then averages over seasons. Lower is better. Different targets and dates require separate comparisons.

The 14 title replays use 10,000 trials apiece. Historical replays condition on the realized remaining schedule, including later calendar changes. The 2020 bubble and play-in are approximate. Simulated seeding uses modern conference ordering even for older formats. These retrospective tests have no independent prospective holdout. The preseason test compares a separate model trained on prior-season point margin with the opening market over seven years. It cannot show that the main December model beats a December book. Collect synchronized historical boards for that test.

## Outputs

- forecast.csv contains team ratings, outcome frequencies, the no-shooting refit, American odds and matched differences. Probabilities use the 0–1 scale. Shooting impacts are in points per game.
- shooters.csv contains the player-level inputs and hypothetical corrections. Historical fields pool attempts, including across trades.
- coefficients.csv, game_tests.csv, title_tests.csv, preseason_tests.csv and metrics.json contain the fitted values and scores.
- prepare.py builds features. model.py trains and simulates. run.py exports the dashboard and tables.
