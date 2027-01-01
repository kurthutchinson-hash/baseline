---
title: Does Vegas Accurately Predict NBA Championships?
state: published
category: Statistical Research
tags: [nba, betting-markets, model-vs-market, calibration]
author: Last Word Hoops Analytics Desk
reviewed_by: Kurt Hutchinson (owner)
reviewed_on: 2027-01-01
featured_image: /og-default.png
meta_description: What 17 captured odds boards say about the title race — and where Baseline v1.1 disagrees with the market, in both directions, with receipts.
---
The sportsbooks are the loudest opinion in the building, so Baseline treats them as data. Seventeen odds boards were captured through Dec. 31 and normalized into title probabilities (Baseline v1.1, market data through Dec. 31). One ground rule first: this is analysis, not advice. Odds appear here as market observations, never as picks.

The normalized consensus reads: San Antonio Spurs 23.1%, Boston Celtics 10.0%, Houston Rockets 8.4%, Oklahoma City Thunder 7.8%, Minnesota Timberwolves 7.7%, New York Knicks 6.9%, Detroit Pistons 4.1%, Los Angeles Lakers 3.9%, Miami Heat 3.7%, Denver Nuggets 2.0%, Atlanta Hawks 1.0%.

::vegas

That is a coherent board. It respects records, star power and story, and it prices a 20-14 Miami team at 3.7%. It is also a price, not a proof — formed partly by information, partly by the money that has to move it.

Where Baseline and the market part ways is the instructive part. The model sits 16.3 points above the market on Boston and 13.5 points above it on San Antonio. It sits 5.4 points below the market on Minnesota, 4.5 below on the Knicks and 4.4 below on Oklahoma City. Much of that traces to one modeling habit: Baseline leans hard on defense ratings, and the two best in the sample — San Antonio at +6.9 and Boston at +6.8 — are the two the market discounts most. Minnesota, conversely, pairs a +5.3 defense with a league-average attack (+0.0), a combination the model's arithmetic will not pay for and the market appears to.

Markets earn their reputation. They aggregate scattered information and stay roughly right more often than not. The machine being graded here has a scorecard of its own, though: game-level Brier scores have held near 0.21 every year since 2013 — 0.215 across 840 games in 2013 — with accuracy around 66% (Baseline v1.1, annual game-level scoring).

The market also drifts. Over the most recent week of captured boards, title probability moved +0.78 points for San Antonio, +0.62 for Denver, +0.15 for Boston, and -1.03 for New York (percentage points). Baseline updates on played basketball rather than perceived basketball, which is precisely why the gap tables look the way they do.

So does Vegas predict championships? Better than most columnists, worse than most people assume. It is the single strongest benchmark in the building — and a benchmark is something to measure against, not something to obey. The archived 2013-2025 checkpoints exist so the honest question can be answered over time: not who was closer this week, but whose errors compound and whose don't.

> **Disclosure:** AI-assisted draft derived from Baseline v1.1 model output, produced by the Last Word Hoops Analytics Desk and reviewed and approved for publication by the owner, Kurt Hutchinson, on Jan. 1, 2027.
