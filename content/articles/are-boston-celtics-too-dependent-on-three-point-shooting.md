---
title: Are the Boston Celtics Too Dependent on Three-Point Shooting?
state: published
category: Team Breakdowns
tags: [nba, boston-celtics, three-point-shooting, sl-1, ablation]
author: Last Word Hoops Analytics Desk
reviewed_by: Kurt Hutchinson (owner)
reviewed_on: 2027-01-01
featured_image: /og-default.png
meta_description: Strip the shooting features from Baseline v1.1 and Boston's title odds barely move. The Celtics' floor is defense, not the three.
---
Every January somebody asks whether the Boston Celtics live and die by the three. Baseline v1.1 can answer a sharper version of the question: how much of Boston's championship probability actually depends on the model's shooting features?

Not much. Baseline carries a shooting and scoring-efficiency feature set called SL-1, with variants that isolate skill and growth. For every team it also computes a title probability with shooting features removed — the no-shooting variant. For Boston: 25.5% without shooting, 26.3% with it. The entire three-point story is worth 0.8 percentage points (Baseline v1.1, games through Dec. 31).

That is the headline, and the rest of the line explains why it is not one. Boston is 25-8 through 33 games, with a +10.5 point margin and 60.2 projected wins. Its attack rating is +3.3 and its defense rating +6.8 — the best or second-best defensive profile in the sample, trading places with San Antonio's +6.9. The model's confidence shows up in the boring columns: 97.4% chance of the No. 1 seed, 100% of the playoffs, 67.5% of the conference finals, 51.2% of the Finals.

::trend:BOS

A 0.8-point swing matters less than one playoff series' worth of variance, and far less than the 18.1-point chasm between Boston (26.3%) and the next tier, Houston (8.2%). If the Celtics are "dependent" on the three, Baseline cannot find the dependence in the title market.

The contrast case makes the method clearer. For the Miami Heat, adding the same shooting features lowers title probability, from 0.44% in the no-shooting variant to 0.26%. The shooting block does not uniformly flatter good shooting teams; it interacts with the rest of a roster's profile. That is why the ablations are published: they show which parts of a forecast are load-bearing and which are decoration.

Two honest caveats. First, an ablation measures one model's sensitivity, not the world; if Boston's defense were partly three-point shooting in disguise, the split could be misattributed — though a +10.5 margin and a 97.4% share of the No. 1 seed suggest the floor is real, whatever paints it. Second, Baseline does not forecast hot shooting. Volatility is expressed as spread across 50,000 trials, not predicted, so a cold April would not be in the forecast; it would land inside the uncertainty the forecast already admits.

Verdict: the Celtics are about as dependent on the three as their title odds are dependent on one feature set — perceptibly, and less than the argument assumes. Everybody has an opinion. The ablation has the last word.

> **Disclosure:** AI-assisted draft derived from Baseline v1.1 model output, produced by the Last Word Hoops Analytics Desk and reviewed and approved for publication by the owner, Kurt Hutchinson, on Jan. 1, 2027.
