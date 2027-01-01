---
title: How Accurate Is Baseline Compared With Vegas?
state: published
category: Baseline Research
tags: [nba, model-vs-market, calibration, brier-score, baseline-v1]
author: Last Word Hoops Analytics Desk
reviewed_by: Kurt Hutchinson (owner)
reviewed_on: 2027-01-01
featured_image: /og-default.png
meta_description: Baseline v1.1 against 17 captured odds boards: where the model beats the market, where the market wins, and the calibration bins that grade both.
---
Every serious model claim has to survive one question: by comparison to what? For Baseline v1.1, the comparison is the market — 17 odds boards captured through Dec. 31, normalized into title probabilities. This is a scoreboard, not a sportsbook: no picks, no advice, just two sets of numbers graded in public.

Game level first, because it is measurable. Baseline's forecasts are bucketed into calibration bins — when the model says a team wins a certain percentage of games, what actually happens? Games priced near 25.7% won 25.8% (539 games). At 45.2%, they won 44.4% (1,620 games). At 74.9%, 70.3% (1,990 games); at 84.1%, 81.8% (1,206). The pattern is honest and slightly embarrassing: Baseline overstates confidence in the 65-to-85% band, overshooting by 3 to 5 percentage points. The annual game-level Brier score — lower is better — has stayed near 0.21 since 2013 (0.215 in 2013, across 840 games), with accuracy around 66%.

::vegas

Season level, the model and the market split the sheet. Baseline sits 16.3 points above the market on the Boston Celtics (26.3% versus 10.0%) and 13.5 points above it on the San Antonio Spurs (36.6% versus 23.1%). It sits below the market on the Minnesota Timberwolves by 5.4 points, the New York Knicks by 4.5 and the Oklahoma City Thunder by 4.4. The largest agreeable spots: Houston, where the model says 8.2% and the market 8.4%; the Lakers, 4.0% against 3.9%.

Which side is closer to right is not settled by vibes, and the week's tape cuts both ways. Over the most recent week of captured boards the market moved San Antonio +0.78 percentage points, Denver +0.62, and cut the Knicks -1.03, Houston -0.33 and Minnesota -0.34. That drift nudges the market toward several of Baseline's judgments — an argument the model will happily borrow today and must re-earn at the next checkpoint.

The archive is the referee. Baseline keeps preseason, 10-game, 25-game and later checkpoints of every team's title probability for every season from 2013 through 2025, scored with Brier and log loss per team-season. In the test rows on file, its 25-game numbers pointed at the 2014 Spurs (19.0%) and 2015 Warriors (32.4%) before the rings arrived, while the record also preserves its misses for the public to use.

So, who wins? On games, the market remains the benchmark to beat and Baseline's calibration says it is beatable where books shade for handle. On the title board, the honest answer is that they disagree loudly, and only June gets to grade it. We will have the receipts either way.

> **Disclosure:** AI-assisted draft derived from Baseline v1.1 model output, produced by the Last Word Hoops Analytics Desk and reviewed and approved for publication by the owner, Kurt Hutchinson, on Jan. 1, 2027.
