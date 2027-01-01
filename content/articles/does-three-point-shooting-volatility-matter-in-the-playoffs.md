---
title: Does Three-Point Shooting Volatility Matter in the Playoffs?
state: published
category: Statistical Research
tags: [nba, three-point-shooting, playoffs, sl-1, model-coefficients]
author: Last Word Hoops Analytics Desk
reviewed_by: Kurt Hutchinson (owner)
reviewed_on: 2027-01-01
featured_image: /og-default.png
meta_description: Baseline v1.1 refits its coefficients for the postseason, and its shooting ablations give the hot-hand folklore far less credit than advertised.
---
The playoff version of Baseline v1.1 is not the regular-season model with a tougher schedule. It is a refit, and the coefficient changes are the story.

Regular season to playoffs: home-court weight rises from 0.354 to 0.501. Attack rises from 0.306 to 0.338. Win rate barely moves, 0.189 to 0.171. Last year's team collapses as a predictor, 0.080 to 0.022. Prior playoff wins jump more than tenfold, 0.009 to 0.118. And the defense coefficient falls from 0.307 to 0.186 (Baseline v1.1, playoff-side fit).

Read that last number carefully. A smaller defense coefficient is not a claim that defense stops mattering; it is the fit's way of saying defensive ratings discriminate less among the teams that survive to a seven-game April. When the field is eight good teams instead of thirty, the floor is already bought. What rises in weight is home court, attack, and experience — the things that separate teams once quality clusters.

::trend:BOS

Where does three-point shooting enter? Through SL-1, the shooting and scoring-efficiency feature set, fitted in skill and growth variants. Its playoff weight can be measured directly by ablation, and the answer is not what the folklore predicts. Removing shooting features moves Boston's title probability by 0.8 points, from 26.3% to 25.5%. For Miami, including shooting features lowers the probability, from 0.44% to 0.26%. If the playoffs were coin flips from beyond the arc, shooting inputs should dominate the playoff model. In Baseline's fit, they inform it (Baseline v1.1, games through Dec. 31).

The series structure supports the same reading. The model gives Boston a 67.5% chance to reach the conference finals and San Antonio 64.5% — team-level probabilities that barely budge week to week, not streak-driven coin flips. A seven-game series is a large enough sample that ratings reassert themselves: volatility decides games, profiles decide series.

The honest limit: Baseline v1.1 does not forecast shooting variance, it represents it. The 50,000 trials carry a spread that allows for cold streaks, and the calibration record shows the model runs slightly overconfident in mid-to-high probability bands — games it calls 65% wins land closer to 61%. Playoff-side season forecasts are scored with Brier and log loss as they accumulate, and the archived 2013-2025 checkpoints keep the model honest about what a short sample can and cannot tell you.

> **Disclosure:** AI-assisted draft derived from Baseline v1.1 model output, produced by the Last Word Hoops Analytics Desk and reviewed and approved for publication by the owner, Kurt Hutchinson, on Jan. 1, 2027.
