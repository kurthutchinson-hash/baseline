# Shooting profiles and playoff translation · SHOT-2

The study covers the 2006–07 through 2025–26 NBA seasons. At each of the four league checkpoints, train from the 1999–2000 season through the season preceding the prediction. Refit Baseline with each new variable separately and all six together. Use the original WF-3 seed and 50,000 paths per forecast. Future shooting and playoff outcomes are scoring targets only. All additions are incremental to the historical player and opponent regression already present in Baseline.

## Definitions

- Shooter history combines each player's previous three seasons and current season through the cutoff, with 150 league-average attempts from the previous three seasons as a prior. Weight by current team attempts. The prior size is a research choice.
- Depth is the reciprocal of the sum of squared shares of expected made threes by shooter. A perfectly even five-shooter rotation scores five. Trades and injuries can make past contributors unrepresentative of the lineup ahead.
- Volume measures three-point attempts per 100 estimated possessions. Growth subtracts first-half volume from second-half volume within games already played.
- Consistency subtracts the average squared shooting deviations scaled by binomial variance from one, using games with at least one attempt and a degrees-of-freedom correction. Higher means steadier shooting given attempt counts.
- Opponent gap subtracts actual opponent accuracy from expected accuracy, excluding the opposing player's current-season attempts against the defense being assessed when estimating his ability. This captures shot quality and defense as well as chance.

## Checks and scope

The 80 rerun Baseline title vectors must equal archived values exactly. Truncating current team and player inputs at each cutoff must leave the new features unchanged. Across 55,374 regular-season team games since 2003–04 all three-point makes reconcile. Player totals fall one attempt short for Memphis on February 21, 2026 and San Antonio on February 26, 2026. Keep both original inputs with no imputation. Only the final season's 60-game features can include those discrepancies.

Compare forecasts using paired season averages with 10,000 season bootstrap draws. The primary comparison is pooled championship Brier. The summary includes unadjusted 95% intervals and Bonferroni intervals across seven pooled comparisons. Individual checkpoints and era splits are exploratory. There are 20 independent season units for resampling. The playoff sample includes only qualifiers and weights their first four games equally by team. Next-ten scoring skips the 38 team checkpoints without ten remaining regular-season games. Repeated checkpoints predict the same playoff sample.

## Separate shot-quality samples

[Shot locations](https://github.com/DomSamangy/NBA_Shots_04_25) cover 19 seasons ending in 2007–25. Keep 45,172 of 45,616 team games that agree on team makes and attempts. Divide each team's actual schedule after game 41. Compute correlations within season and average across seasons. Other attempts include long heaves.

[Defender distances](https://www.kaggle.com/datasets/dansbecker/nba-shot-logs) cover part of 2014–15. Restrict to threes from 21 through 30 feet. Compare at least six feet of space with under four feet within shooter and integer shot-distance bins. Weight each difference by the reciprocal of the sum of reciprocal group counts. These comparisons do not account for every difference in shot difficulty. Neither external sample enters the championship simulations.

## Reproduce

Use the WF-3 dated release with study.json and its regenerated simulation volume. Copy the included scripts to their matching folders. Run python bench/shot2.py in an isolated study container with the original compiled simulator and a fresh /models/bench/SHOT-2 output folder. Copy that folder to the release root. Run python bench/score_shot2.py and python bench/shot2view.py from there. Run node test-shot2.mjs from web with Playwright and Edge installed. To regenerate shot-quality tables, place the Kaggle ZIP at research/shotlogs.zip and the original sportsdataverse player box scores at research/p2026.csv. Run python bench/shotzones.py and python bench/shot_quality.py. Source hashes are in shot-extra/sources.csv. No production model or database publication is required.
