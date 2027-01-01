# PRIVACY.md — actual data practices (owner review required before ads)

## What the deployed app collects today (all flags off)

- HAProxy + api.py structured request logs: path, status, peer IP (from
  `X-Forwarded-For` when `TRUSTED_PROXY` matches the Labs LAN peer),
  timestamps. No cookies, no fingerprinting, no analytics.
- The only client storage: theme preference in `localStorage`.
- No accounts, forms, or newsletter collection (newsletter UI stays hidden
  behind `NEWSLETTER_ENABLED=false` until a consent-aware backend exists).

## When enabled, what would collect

| Flag | Third party | Data |
| --- | --- | --- |
| `GA4_ENABLED` | Google Analytics 4 | pageviews, article_view/team_view events; no PII |
| `ADSENSE_*` | Google advertising | cookies per Google's policy; ad metrics |
| `GOOGLE_SITE_VERIFICATION` | Search Console | verification meta only, no tracking |

## Consent implementation (as shipped)

`/consent.js` sets gtag consent defaults to **denied** for
ad_storage / ad_user_data / ad_personalization / analytics_storage with a
500 ms wait before any loader fires. With `CONSENT_GRANTED_DEFAULTS=true`
the same file immediately grants — that choice is only defensible for
audiences outside EEA/UK/CH. A Google-certified CMP (e.g. Google's own
Consent Mode + a certified banner, or OneTrust/Cookiebot-class tool) must
be integrated before serving ads to EEA/UK/CH traffic. Status:
NOT YET INTEGRATED — flagged in ADSENSE-READINESS.md.

## Legal pages

Drafts in `content/articles/` (privacy, terms, cookies) + contact +
advertise. They contain `[OWNER]` placeholders: legal entity/owner name,
contact email, jurisdiction, log retention period, data-licensing stance.
They must be reviewed and published by the owner (state: published)
before AdSense submission. These are drafts by a non-lawyer: get real
review where stakes warrant.

## Sports betting policy position

Baseline-vs-Vegas content is comparative market research. No affiliate
links, no promos, no picks, no wager-size content; ads disabled on that
page by default. Google's gambling content policies vary by
jurisdiction — re-review at submission time.

## GDPR/CCPA posture

Solo-operated; minimal collection; no data sold. DSRs handled manually
via the (TBD) contact address. Keep it that way until volume demands
tooling.
