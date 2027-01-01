# EDITORIAL.md — how content gets made and shipped

Content lives in the repo: `content/articles/<slug>.md` (Markdown +
frontmatter). Git is the editorial backend: drafts are reviewed in the repo,
and publishing is a commit. There is no public admin surface by design.

## Workflow

1. Draft the file with frontmatter (below). `state: draft` is the default —
   drafts are never served publicly.
2. Review (owner approval is mandatory; AI-assisted drafts follow the
   editorial-policy page rules — verified numbers only, no invented
   quotes/stats).
3. Flip to `state: published` (or `state: scheduled` + `publish_at:
   2027-01-20T12:00:00Z`) and push. The worker ingests `content/` at
   startup and every 30 minutes; scheduled pieces flip to published when
   their timestamp passes.
4. Revisions: every content change to an already-ingested article is
   archived in the `article_revisions` table (slug, rev, sha, timestamp).

## Frontmatter reference

```yaml
title: Headline                          # required
dek: One-line standfirst                 # optional
state: draft|scheduled|published         # default draft
type: article|page                       # pages get top-level URLs
category: NBA Analysis|Championship Forecasts|Statistical Research|
          Team Breakdowns|Player Breakdowns|Historical Comparisons|
          Baseline Research|The Last Word
tags: [nba, team:MIA, model]             # drives related-article links
author: Last Word Hoops Analytics Desk   # or an approved byline
featured_image: /og-default.png
meta_description: <=155 chars            # used for og:description
publish_at: ISO-8601                     # for state: scheduled
```

## Live model embeds

Inside the body, a line starting with `::` renders live model output at
read time (so numbers never go stale):

- `::forecast` — top-10 championship table
- `::vegas` — largest model-vs-market gaps
- `::trend:BOS` — probability trend chart for a team (ABBREV)

## Static pages

`type: page` articles get top-level URLs from their slug. Routed slugs:
about, baseline, contact, privacy, terms, cookies, disclaimer,
editorial-policy, corrections, advertise. Footer links only point at
published pages; add links in `web/main.tsx` when new pages go live.

## Legal pages

privacy/terms/cookies/contact/advertise ship as `state: draft` with
`[OWNER]` placeholders until the owner fills fields and reviews them.
Never flip legal pages to published without explicit owner approval.
