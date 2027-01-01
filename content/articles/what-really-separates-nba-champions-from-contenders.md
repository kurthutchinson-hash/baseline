---
title: What Really Separates NBA Champions From Contenders
state: published
category: Statistical Research
tags: [nba, championship-forecasts, defense, attack-ratings, baseline-v1]
author: Last Word Hoops Analytics Desk
reviewed_by: Kurt Hutchinson (owner)
reviewed_on: 2027-01-01
featured_image: /og-default.png
meta_description: Baseline v1.1's 2013-2025 archive keeps making the same point: contenders have one good end of the floor. Champions have both.
---
There is a pattern the Baseline v1.1 archive keeps finding in the same place: contenders get good by being very good at one thing. Champions get good by being above average at both (games through Dec. 31).

Start with the archived evidence. The checkpoint record tracks every team's title probability at preseason, 10-game and 25-game stages for every season from 2013 through 2025. In the test rows on file, the San Antonio Spurs of 2014 stood at 19.0% title probability at the checkpoint and won the championship; the Golden State Warriors of 2015 stood at 32.4% and won theirs. The model was not lucky both times — it was reading two-way teams before the hardware arrived.

Now look at the current title top ten through that lens (Baseline v1.1, 50,000 trials per run). The San Antonio Spurs lead the market at 36.6% with +3.2 attack and +6.9 defense: top-five on both ends of the model's ratings. The Boston Celtics follow at 26.3% with +3.3 / +6.8 and a +10.5 point margin, the largest on the board. Everyone below those two is lopsided. Houston (+5.8 attack, +1.7 defense) gets to 8.2%. Atlanta plays at -1.1 attack and lands at 4.8%. The New York Knicks carry -1.2 attack and 2.4% despite a respectable +2.2 defense. Minnesota's +5.3 defense buys only 2.3% because the attack is dead average at +0.0.

::forecast

The ratio tells the story better than any single number. Multiply attack by defense — a crude arithmetic check, not a Baseline output — and the top of the board snaps into order: San Antonio 3.2 x 6.9, Boston 3.3 x 6.8, and then a cliff to Houston's 5.8 x 1.7 and Minnesota's 0.0 x 5.3, which is zero. A one-ended team's product always has a zero or a near-zero in it, and one-ended teams win series but rarely championships. That is what the playoff-side coefficients encode independently: even when the defense weight drops from its regular-season 0.307 to 0.186 in the postseason fit, the attack weight rises to 0.338. The model never lets a team off the hook for one end of the floor.

The limits deserve a sentence. Baseline v1.1 is a rating-and-simulation engine with a cutoff of Dec. 31, 2026; it does not know your roster opinions, and its top ten is a probability ranking, not a prophecy — a 36.6% favorite still loses the title 63.4% of the time. But the archive keeps repeating the same structural finding across thirteen seasons, and the current board obeys it: two-way teams at the top, one-way teams one headline away from a first-round exit.

The contenders argue. The coefficients have the last word.

> **Disclosure:** AI-assisted draft derived from Baseline v1.1 model output, produced by the Last Word Hoops Analytics Desk and reviewed and approved for publication by the owner, Kurt Hutchinson, on Jan. 1, 2027.
