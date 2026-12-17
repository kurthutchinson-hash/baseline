# Does improving three-point shooting predict an NBA championship?

Across 2006–07 through 2025–26, a rising three-point percentage gave little evidence of a durable edge. Keep WF-3 unchanged. The two new forecasts supplement its existing player shooting regression and opponent adjustment. Neither test removes those features. This analysis concerns three-point conversion, not two-point shooting, shot creation or defensive shot quality.

## Design

At each league checkpoint, fit a straight line through each team's game three-point rates, weighted by attempts. Trend is the fitted percentage-point change from first to last game. Recent is the last ten games' combined percentage minus all earlier games' combined percentage. Use the last floor(n/2) when fewer than 20 games have been played. Add each variable separately, scaled by 10 and 5 percentage points respectively. The model learns the direction from prior seasons. A positive trend can lower its forecast.

For every season and stage, train on seasons ending in 2000 through the preceding season. Zeroing future regular-season threes left all trend inputs unchanged. All 80 paired baseline runs reproduced the published WF-3-34f3198804803c title probabilities exactly. Each of 240 forecasts used 50,000 simulations with the same seed within each comparison. Results reflect reconstructed historical schedules and data. No live settings changed.

| League games per team | Original Brier | Trend | Recent | Champions improving | All teams improving |
|---|---:|---:|---:|---:|---:|
| 10 | .81425 | .83101 | .82337 | 7/20 | 316/600 |
| 25 | .73180 | .71684 | .73552 | 9/20 | 343/600 |
| 41 | .71335 | .70685 | .73235 | 12/20 | 359/600 |
| 60 | .74938 | .74536 | .75491 | 11/20 | 326/600 |

Lower scores are better. Across checkpoints, adding trend changed Brier by −0.00218 (95% interval −0.01184 to +0.00705) and log loss by +0.00651 (−0.02121 to +0.03556). Recent changed Brier by +0.00934 (+0.00360 to +0.01535) and log loss by +0.02969 (+0.01281 to +0.04685). Average differences within season before drawing 10,000 bootstrap samples of seasons. Intervals are exploratory, without multiple-test adjustment. Twenty winners limit precision. Simulation noise may influence close calls.

## Persistence

For each season and checkpoint regress next-ten regular-season three-point percentage on season-to-date percentage and one trend measure with an intercept. Average slopes within season then across seasons. A five-point higher fitted trend was associated with 0.00 percentage points in the next ten games (95% interval −0.115 to +0.115). For recent form the estimate was −0.05 (−0.227 to +0.136). Of 2,400 team checkpoints, 38 lacked ten remaining games in 2012 and 2020. They remain in championship scoring. The comparison is observational and does not isolate injuries, lineup changes, opponent strength or shot selection.

## Files and reproduction

Open shooting.html offline. teams.csv uses percentages for shooting and fractions for title odds. scores.csv and summary.csv contain scoring results and paired differences. persistence.csv holds the season-level regression estimates. The JSON files retain each simulation's inputs for the new variables, seed and probabilities.

Use the [WF-3 release](../Baseline-WF3-dated.tar.gz) with its original study.json and regenerated WF-3 volume. Place the three accompanying scripts under bench. Run python bench/shooting.py inside the same isolated study image with compiled bench/sim.so and the study volume mounted at /models. Use a fresh SHOT-1 output directory for a new run. Copy /models/bench/SHOT-1 to the project root. Run python bench/score_shooting.py then python bench/shot_view.py there.

[Shot trajectory research](https://www.lukebornn.com/papers/dalygrafstein_jqas_2019.pdf) shows how tracking data improved individual shooting estimates. [Lantis and Nesson](https://www.nber.org/system/files/working_papers/w26510/w26510.pdf) studied successive attempts within games. Both provide context. Neither directly tests team championship forecasts.
