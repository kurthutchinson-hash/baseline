---
title: "Baseline: the prediction engine"
type: page
state: published
category: Baseline Research
author: Last Word Hoops Editorial
meta_description: What Baseline is, how it works, how data is collected, how simulations and backtesting run, and what its limitations are.
---

Baseline is the statistical engine that powers Last Word Hoops. The
publication writes; Baseline measures. This page is the plain-language
overview — the full technical documentation lives in the
[methodology section](/#Methodology) and in the project's research record.

## What Baseline is

Baseline is a season-long NBA forecasting system built on verified box
scores. It estimates how good each team is, re-estimates that estimate every
day, and then simulates the rest of the season tens of thousands of times to
produce probabilities: final records, playoff seeds, conference
advancement, and the championship.

## How data is collected

Baseline ingests daily results and box-score feeds from public data sources
and keeps a permanent, content-hashed archive of every input it uses (each
stored with its SHA-256 digest). Nothing enters the model from informal
sources. Where feeds disagree, the pipeline verifies against the canonical
game log before anything publishes. All statistics published on this site
are derived from that verified record or clearly labeled as model output.

## How the model works

1. **Team profiles.** A regression model converts game outcomes and margin
   data into attack and defense ratings, schedule strength, and continuity
   features (returning production, coaching situation, rest).
2. **Calibration.** Forecasts are calibrated against the model's own
   historical out-of-sample performance, not fitted to look confident.
3. **Shooting regression (SL-1).** Scoring-efficiency features — shot mix,
   volume and shooter-quality signals — adjust how well a team's scoring
   profile is expected to carry forward.
4. **Monte Carlo simulation.** The remaining schedule is simulated with
   50,000 trials per run, sampling game outcomes from calibrated team
   profiles, producing probability distributions for every downstream
   outcome.
5. **Publish-or-keep.** A daily run either replaces the published snapshot
   (same date, same version) or fails validation and leaves the previous
   snapshot intact. A bad build cannot corrupt the live forecast.

## How backtesting and accuracy work

Baseline keeps an archived checkpoint of championship probabilities for every
team from 2013 onward at fixed season stages (preseason, 10 games, 25 games,
…): that is its own out-of-sample record. Game-level forecasts are tracked
in calibration bins — predicted win probability versus what actually
happened — and season-level forecasts are scored with Brier and log-loss
metrics. The [model performance section](/#Historical-Performance) shows the
current tables.

## Known limitations

- Baseline uses verified public data. It does not use tracking data or
  injury reports as model inputs beyond what the box score reveals.
- Roster trades, minutes designations and unmeasurable locker-room effects
  are absorbed only through past performance features.
- Championship probabilities are long-tail quantities: small differences at
  the top are meaningful; the fourth decimal place is not.
- A model calibrated to history assumes the rules of history keep applying.
  Rule changes, schedule anomalies and unprecedented roster constructions are
  outside that assumption.

## Model version history

- **v1.1 (current).** Current production version: daily refresh pipeline
  with roster/transaction awareness and the SL-1 shooting & scoring
  efficiency features active.
- **v1.0.** The production version immediately preceding v1.1. Version
  numbers change only when a statistical change is validated independently
  before promotion.

Every published number names its version and data cutoff. Historical
snapshots remain queryable so claims can be checked against the run that
produced them.
