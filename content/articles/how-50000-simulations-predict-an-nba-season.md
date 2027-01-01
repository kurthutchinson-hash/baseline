---
title: How 50,000 Simulations Predict an NBA Season
state: published
category: Baseline Research
tags: [nba, monte-carlo, simulation, methodology, baseline-v1]
author: Last Word Hoops Analytics Desk
reviewed_by: Kurt Hutchinson (owner)
reviewed_on: 2027-01-01
featured_image: /og-default.png
meta_description: Inside Baseline v1.1: attack and defense ratings, 50,000 Monte Carlo replays of the season, and what comes out the other side.
---
Every number Last Word Hoops publishes about the title race comes from the same machine: Baseline v1.1 runs the remaining schedule — and a full postseason — 50,000 times per snapshot, data through Dec. 31. Here is what actually happens inside those trials, and what it does not.

Step one is the ratings. Each team gets an attack rating and a defense rating: points above or below league average. The San Antonio Spurs carry +3.2 attack and +6.9 defense; the Houston Rockets are +5.8 / +1.7; the Miami Heat are +1.3 / -2.4. A third input, schedule strength, records who a team has actually played — San Antonio's -1.3 says its strong record came against a softer docket than, say, Denver's +0.4. Current results feed the ratings, but the ratings, not the win-loss column, drive the simulation.

Step two is the replay. Each simulated game is resolved from the two teams' ratings, with a home-court effect (weight 0.354 in the regular-season fit). Games stack into standings, standings into seeds, seeds into a bracket, and the bracket into a champion. Baseline keeps a separate playoff-side fit, because the postseason behaves differently: home effect rises to 0.501, the attack weight rises from 0.306 to 0.338, and the defense weight falls from 0.307 to 0.186. Repeat 50,000 times and you get a distribution instead of a guess.

::forecast

What comes out is layered. The San Antonio Spurs win 36.6% of trials, reach the Finals in 49.7% and the conference finals in 64.5%. The Boston Celtics' title probability is lower (26.3%) but their Finals probability is higher (51.2%) — one is favored to win it, the other to survive longer in February and March. Single columns throw that away; the distribution keeps it. The seed detail gets stranger and more useful: Boston lands the No. 1 seed in 97.4% of trials, while the Oklahoma City Thunder's odds are spread almost flat across the middle seeds and 28.1% of trials end in the play-in. Miami's most likely single outcome is the 5th seed (24.1%) — a number no standings screenshot will ever show you.

Step three is grading. Game-level forecasts are bucketed into calibration bins: when Baseline says 55%, the games win 53.4% of the time (2,238 games). The model slightly overstates confidence in the 65-to-85% bands, and we say so because the bins say so. Season forecasts are scored with Brier and log loss against the archived 2013-2025 record, where the annual game-level Brier sits near 0.21.

What the 50,000 trials do not contain: injuries, trades, motivation, or prayers. A simulation is a disciplined way to be wrong less often — nothing more, and, on the evidence, considerably less than nothing less.

> **Disclosure:** AI-assisted draft derived from Baseline v1.1 model output, produced by the Last Word Hoops Analytics Desk and reviewed and approved for publication by the owner, Kurt Hutchinson, on Jan. 1, 2027.
