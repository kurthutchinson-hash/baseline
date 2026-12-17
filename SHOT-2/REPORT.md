# Which three-point signals improve championship forecasts?

**Keep the published model unchanged.** Changes in attempt volume produced the best average championship score. Player shooting history was more consistent across checkpoints. Neither had a conclusive championship advantage across 20 seasons.

| Addition | Brier ↓ | Change from Baseline | Correct favorites / 80 |
| --- | ---: | ---: | ---: |
| Baseline | 0.7522 | — | 31 |
| Change in attempts per 100 possessions | 0.7435 | −0.0087 | 36 |
| Shooter history | 0.7460 | −0.0062 | 31 |
| Attempt volume | 0.7558 | +0.0036 | 31 |
| All six | 0.7567 | +0.0045 | 31 |
| Opponent gap | 0.7572 | +0.0050 | 31 |
| Consistency | 0.7577 | +0.0055 | 31 |
| Shooting depth | 0.7599 | +0.0077 | 30 |

Each year contributes four forecasts of the same champion. The 95% paired season bootstrap interval for change in Brier was −0.0241 to +0.0063 for volume growth and −0.0243 to +0.0139 for shooter history. Neither excludes zero even before correcting for the seven comparisons.

## When did the picks change?

The volume-change model compares attempts per 100 possessions in the latter half of games played with the earlier half. Its forecasts improved most at 10 games (Brier change −0.0333), improved slightly at 25 and 41 (−0.0063 and −0.0010), and worsened at 60 (+0.0059). Across teams and seasons, the correlation between volume growth and the model's title probability adjustment was +0.40 at 10 games and between −0.33 and −0.28 thereafter. The direction varied. This is descriptive and cannot establish that changing a team's strategy would improve its chances.

| Season ending | Checkpoint | Original favorite | New favorite | Champion |
| --- | ---: | --- | --- | --- |
| 2007 | 10 | DET | SAS | SAS |
| 2012 | 41 | CHI | MIA | MIA |
| 2013 | 10 | NYK | MIA | MIA |
| 2014 | 10 | MIA | SAS | SAS |
| 2022 | 41 | PHX | GSW | GSW |
| 2026 | 10 | DEN | OKC | NYK |

The other 74 picks stayed the same. All six-feature forecasts combined performed worse on average than the original. The two individually promising features have not been validated as a pair.

## Shooting and the playoffs

Across 2,362 eligible next-ten team forecasts, shooter history reduced average absolute 3P% error from 2.99 to 2.65 percentage points when averaging checkpoints within seasons. A simpler estimate that adds 300 league-average attempts scored 2.70. The history estimate's advantage over this simpler approach was uncertain (−0.052 points, 95% interval −0.121 to +0.029). Opponent history reduced error from 2.94 to 2.55 points relative to observed opponent accuracy. Neither measure clearly reduced error for the first four playoff games relative to raw percentages.

Among 320 playoff team-seasons, attempt volume at 60 games correlated 0.65 with playoff volume. Accuracy correlated 0.26 with playoff accuracy. Those are averages of within-season correlations. Playoff qualification, short series and opponent matchups constrain interpretation.

## Shot quality

Corner threes went in 38.79% of the time versus 34.90% elsewhere. Teams' share of attempts from the corners was persistent (average correlation 0.74 from the first 41 games to the remaining games), while accuracy on corner attempts was less persistent (0.15). Controlling for first-41 accuracy, ten percentage points more corner share corresponded to +0.36 points of later accuracy (95% interval −0.17 to +0.89).

In a separate 2014–15 tracking sample, a six-foot or greater cushion versus under four feet was associated with an 8.62-point accuracy difference across 978 matched shooter-distance groups covering 212 players. These are observational results. See [methods, source links and data limitations](../SHOT2-METHODS.md).

## Decision

Validate the two candidates prospectively against unchanged Baseline. Record volume change by checkpoint and compare history with simple shrinkage. Treat the early-season result as a hypothesis because the study has already been used for feature selection. Keep [the explorer](shooting.html) separate from the production dashboard.
