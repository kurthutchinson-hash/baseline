# Baseline vs. Vegas
## Executive report · December 17, 2026

**The available evidence cannot establish a midseason advantage for either forecaster.** Baseline has 80 reconstructed forecasts from 2006–07 through 2025–26. None of the 80 checkpoints had a verified full market with a matching information cutoff or an eligible earlier snapshot within 72 hours. The study has 20 championship outcomes. There are 2,400 team observations, but they share those outcomes.

[Interactive dashboard](https://baseline.qsaf.net/baseline-vs-vegas) · [CSV](https://baseline.qsaf.net/api/benchmark.csv) · [JSON](https://baseline.qsaf.net/api/benchmark)

### What Baseline knew at each point

| League average | Champion first | Top three | Top five | Mean rank | Mean champion probability | Brier | Log loss | Verified Vegas boards |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 games | 7/20 | 75% | 85% | 2.95 | 22.3% | 0.8142 | 1.9372 | 0/20 |
| 25 games | 8/20 | 90% | 90% | 2.55 | 26.9% | 0.7318 | 1.6688 | 0/20 |
| 41 games | 9/20 | 80% | 95% | 2.50 | 29.1% | 0.7134 | 1.6302 | 0/20 |
| 60 games | 7/20 | 75% | 95% | 2.60 | 28.9% | 0.7494 | 1.5593 | 0/20 |

The best Brier score and top pick accuracy occurred at 41 games. Log loss continued to improve through 60 games. The results give different answers because log loss heavily penalizes assigning very little probability to the champion. Accuracy did not improve uniformly. The best sportsbook checkpoint is unknown.

Across all four stages, Baseline's top pick won 38.75% of the time. The 95% season bootstrap interval is 22.5%–55.0%. Mean Brier was 0.7522 (0.6211–0.8787) and log loss was 1.6989 (1.3383–2.1027). The full range of possible paired Brier differences with missing prices runs from −1.2478 to +0.7522. Either ordering remains possible.

### Where actual market prices are available

The separate preseason benchmark uses 20 complete [Basketball Reference opening boards](https://www.basketball-reference.com/leagues/NBA_2019_preseason_odds.html), credited to Sports Odds History. Individual capture times were unavailable. Both sides had zero games played. Opening rosters and news could still differ. These results describe a preseason comparison only.

| Preseason forecast | Top pick | Top three | Brier | Log loss | Calibration error |
|---|---:|---:|---:|---:|---:|
| Baseline | 35% | 55% | 0.8724 | 2.8490 | 1.28 pp |
| Market, proportional | 35% | 62.5% | 0.8110 | 2.1503 | 1.09 pp |
| Equal blend | 35% | 60% | 0.8252 | 2.2146 | 1.34 pp |
| Market, power method | 35% | 62.5% | 0.8061 | 2.1178 | 1.11 pp |

Baseline posted a lower preseason Brier in six seasons, ending in 2010, 2014, 2015, 2019, 2021 and 2024. The market had the lower average. Baseline minus market was +0.0615 in Brier (95% interval −0.0250 to +0.1410) and +0.6987 in log loss (−0.0037 to +1.5561). The exact test of discordant untied favorites gave p = 1.00. Neither model demonstrated statistical superiority. A 50/50 blend improved on Baseline alone but failed to beat the market average. This does not settle whether Baseline contains independent predictive information.

Baseline alone had the 2014 Spurs and 2019 Raptors in its preseason top three by midrank. The market alone had the 2007 Spurs, 2016 Cavaliers and 2020 Lakers there. Missing later boards prevent a reliable comparison of discovery dates. One [Bovada playoff publication](https://www.cbsnews.com/philadelphia/news/bovada-full-nba-playoffs-championship-odds/) covers all 16 eligible teams in 2015. It is a single observation and cannot support a general conclusion.

[Sports Betting Dime's historical charts](https://www.sportsbettingdime.com/nba/futures/championship-odds/past-seasons/) provided two illustrative full boards. The November 2, 2018 board against a November 1 model had Brier scores of 1.1295 for the market and 1.1643 for Baseline. The December 15, 2024 board against a December 14 model had scores of 0.8190 and 0.5651. Neither board specifies a capture time. The second is dated after the target day. Both are excluded from primary inference.

### Date-only comparisons across three seasons

The [Sportradar chart](https://w.genai.sportradar.com/w/UyXmvRQgs6RaVI6bv4Gw?season_id=sr%3Astage%3A1285547) added 10 regular-season dates to the 18 complete dates from earlier charts. Each forecast stops the day before the displayed date. The market could already reflect additional games or news.

| Season | Dates | Champion | Baseline Brier | Market Brier | 50/50 Brier |
|---|---:|---|---:|---:|---:|
| 2018–19 | 12 | Toronto | 0.8290 | 1.1123 | 0.9536 |
| 2024–25 | 6 | Oklahoma City | 0.5087 | 0.7548 | 0.6064 |
| 2025–26 | 10 | New York | 1.1258 | 1.0493 | 1.0772 |
| Equal season weights | 28 | | **0.8212** | **0.9722** | **0.8791** |

Baseline had the lower Brier in two seasons. The market scored better in 2025–26. Average log loss was 1.7224 for Baseline, 2.3172 for the proportional market and 1.9457 for the blend. The 28 comparisons cover only three championship outcomes. Timing remains uncertain, so these differences cannot establish a reliable advantage. Select **Dated odds** on the dashboard to review individual dates or download all 840 team rows.

### Features and disagreements

Previous playoff experience had the largest favorable Brier change among the four feature removals at 10, 25 and 41 games. At 41 games it reduced Brier by 0.0266. Shooting regression increased Brier by 0.0126 and log loss by 0.0409 after 10 games. It reduced Brier by 0.0238 and log loss by 0.0114 at 60 games. The evidence does not support an early shooting advantage. No feature cleared the multiple-comparison rule. Keep the live model unchanged pending more evidence.

In 47 preseason cases where Baseline rated a team at least five percentage points above the market, Baseline averaged 19.7%, the market averaged 8.2% and 10.6% won. In the reverse group of 29, Baseline averaged 6.9%, the market averaged 17.9% and 24.1% won. These descriptive results give little support to a systematic market mispricing claim. No market-size or superstar bias was established. At 41 games the higher-pace group had a lower Brier (0.594 vs. 0.833). The same split occurred for three-point volume, so era and style are hard to separate.

### Operational status

Run WF-3-34f3198804803c is a historical reconstruction. Each independent variant used 50,000 paths per checkpoint. The published live model remains v1.1. Immutable daily tracking began on December 17, 2026 with 395 games completed. The earlier 10- and 25-game milestones were already past. No paid source was activated. See [benchmark methodology](BENCHMARK.md) for data revisions, eligibility and limitations.
