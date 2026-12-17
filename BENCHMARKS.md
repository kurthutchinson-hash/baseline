# Executive report · Shooting & Scoring Efficiency · December 17, 2026

**Retain Model B as production default.** The lead depends on which scoring rule is used. Model B had the lowest pooled Brier score and calibration error. A had lower log loss. The 20 seasons give insufficient evidence of a stable improvement from replacing B. C did slightly better on final-win error but worse on both championship scoring rules.

[Dashboard](https://baseline.qsaf.net/#Shooting-&-Scoring-Efficiency) · [7,200 team forecasts](https://baseline.qsaf.net/eff/forecasts.csv) · [Results and intervals](https://baseline.qsaf.net/eff/validation.json) · [Methods](METHODOLOGY.md)

## Results

End-of-day checkpoints cover seasons ending in 2007 through 2026. Each of 240 primary forecasts used 50,000 simulation paths. The 12 million paths give 80 comparisons of models against 20 actual champions. No team rows were treated as independent champions. Each cell reports Brier / log loss. Lower is better.

| Checkpoint | A · Core | B · Existing | C · Efficiency | Lowest Brier / log loss |
|---|---:|---:|---:|---|
| 10 games | 0.8017 / 1.8962 | 0.8142 / 1.9372 | 0.7936 / 1.9165 | C / A |
| 25 games | 0.7304 / 1.6143 | 0.7318 / 1.6688 | 0.7811 / 1.7817 | A / A |
| 41 games | 0.7229 / 1.6228 | 0.7134 / 1.6302 | 0.7971 / 1.8383 | B / A |
| 60 games | 0.7732 / 1.5707 | 0.7494 / 1.5593 | 0.7983 / 1.7401 | B / B |
| Mean | 0.7570 / 1.6760 | 0.7522 / 1.6989 | 0.7925 / 1.8192 | B / A |

| Model | Champion ranked first | Calibration error | Regular winner | Win MAE | Playoff game accuracy | Series accuracy |
|---|---:|---:|---:|---:|---:|---:|
| A | 38.75% | 0.94 pp | 65.42% | 4.190 | 64.58% | 71.00% |
| B | 38.75% | 0.76 pp | 65.33% | 4.193 | 64.13% | 70.83% |
| C | 35.00% | 1.15 pp | 65.23% | 4.174 | 63.89% | 70.67% |

## What the evidence supports

1. **Three-point weighting.** No general overweighting is established. B minus A averaged −0.0048 Brier (paired season bootstrap 95% interval −0.0352 to +0.0275). B was worse by 0.0120 in the first decade and better by 0.0217 in the second. A avoids explicit regression but still observes actual scoring.
2. **Volume bias.** Among the five highest three-point attempts per game at each checkpoint, B overpredicted by 1.54 percentage points (−0.78 to +3.86). A overpredicted by 1.58 and C by 1.86 points. For B the adjusted bias per standard deviation of volume per 100 possessions was +0.43 points (−0.92 to +1.91). A systematic preference is unproven.
3. **Regression timing.** Adding the two adjustments worsened Brier at 10 and 25 and improved it at 41 and 60. It improved log loss only at 60.
4. **Volatility.** Historical offensive rating variability did not clearly predict playoff wins in either strength group. For playoff underdogs a one-SD increase in dependency corresponded to 0.45 more points of absolute deviation from the strength gap (0.18 to 0.75), while the win-rate association crossed zero. This is a secondary test among many and uses a proxy for forecast error. It gives no basis for a universal volatility penalty.
5. **Diversification.** The five highest-dependency teams actually won about 0.73 percentage points more often than B predicted (bias interval −3.06 to +1.28 points). Concentration bias after controls was also uncertain. A dependable championship advantage from diversification was not established.
6. **Opponent correction.** B minus own-only was +0.0028 Brier (−0.0188 to +0.0247) and +0.0319 log loss. The opponent term hurt average Brier early and helped slightly at 41 and 60. Own-only averaged 0.7494 Brier. Future validation is preferable to deleting either term now.
7. **Model selection.** C leads early Brier, A at 25, B at 41 and 60. A separate strategy trained only on earlier winners chose the prior mean Brier leader at each checkpoint after five warm-up seasons. It scored 0.7337 Brier and 1.6155 log loss, versus 0.7264 and 1.6133 for B over the same 15 seasons.
8. **Vegas.** No qualifying time-aligned 30-team board exists at the 80 primary checkpoints. No model-versus-market or market volume bias conclusion can be calculated. Keep the dated and preseason supplements separate.
9. **Boston.** At the December 16 snapshot B ranked Boston at 20.964% versus A at 19.274% and C at 16.554%. B is more optimistic. Neither these differences nor one team outcome establish overvaluation. At 43.30 attempts per game, five points of 3P accuracy change scoring by 6.49 PPG with fixed volume.
10. **Governance.** C minus B was +0.0403 Brier (−0.0163 to +0.0966). Its regular-season nominal 95% margin interval covered about 92.4% of games. Keep the prior versions and monitor the own-only adjustment and variance calibration prospectively. No feature is promoted from exploratory findings.

## Boston sensitivity

These scenarios are independent perturbations, with all 30 teams available in Model Comparison. Neutral terms remove fitted contributions individually. The first three rows are 50,000-path snapshots. The remaining rows use a separate 10,000-path browser simulation with approximate tiebreaks. Small changes can be simulation noise. Offensive and defensive ratings in the interface are observed or mechanically adjusted. Attributions overlap.

| Case | Wins | East | Title |
|---|---:|---:|---:|
| B | 57.37 | 42.78% | 20.96% |
| A | 57.85 | 41.68% | 19.27% |
| C | 58.21 | 36.73% | 16.55% |
| Own term neutral | 57.27 | 41.84% | 19.82% |
| Opponent term neutral | 57.89 | 33.90% | 14.11% |
| 3P −5 pp | 52.75 | 19.67% | 5.65% |
| 3P +5 pp | 61.35 | 65.43% | 43.78% |
| League-average attempt rate | 57.01 | 40.57% | 19.01% |
| Historical playoff volatility | 57.36 | 41.90% | 20.11% |

The large neutral-opponent change reflects a negative fitted playoff coefficient paired with Boston's negative opponent adjustment. The coefficient sign differs in regular-season play. This deserves monitoring for instability. [All cases and opponent series probabilities](eff/BOS-scenarios.json).

## Player and tracking validation

Attempt-weighted Brier within season and checkpoint, averaged across checkpoints, favored the player model over league mean for twos, threes and free throws in both prior-history groups. For players without previous-three-season records, three-point Brier was 0.2237 versus 0.2244. The [cohort file](https://baseline.qsaf.net/eff/player-checks.csv) reports attempts and sample sizes. Held-out tracking Brier was 0.2242 versus 0.2266 over 6,814 shots in one partial season. These are shot-level comparisons, not evidence of better championship predictions.
