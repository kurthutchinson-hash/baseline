# MONETIZATION.md — advertising, analytics, and the money roadmap

Everything is feature-flagged OFF by default. Nothing ad-related loads
until configured, and the app serves fine with ads never enabled.

## Environment flags (set in /opt/baseline/.env on Labs)

```
ADSENSE_ENABLED=false            # master switch (also requires valid PUB id)
ADSENSE_PUBLISHER_ID=            # bare form: pub-XXXXXXXXXXXXXXXX (no ca-)
ADSENSE_VERIFICATION_ENABLED=false  # injects google-adsense-account meta only
ADSENSE_AUTO_ADS_ENABLED=false   # loads the Google async client tag
ADSENSE_HOME_SLOT=               # data-ad-slot ids per placement
ADSENSE_ARTICLE_SLOT=
ADSENSE_SIDEBAR_SLOT=
ADSENSE_TEAM_SLOT=
ADSENSE_FOOTER_SLOT=
GA4_ENABLED=false
GA4_MEASUREMENT_ID=              # G-XXXXXXXXXX
GOOGLE_SITE_VERIFICATION=        # Search Console token (independent of ads)
CONSENT_GRANTED_DEFAULTS=false   # ONLY outside EEA/UK/CH; see PRIVACY.md
NEWSLETTER_ENABLED=false         # UI block only; no backend until consent-ready
PUBLIC_SITE_URL=https://lastwordhoops.com   # after cutover
CANONICAL_HOST=                  # interim: baseline.qsaf.net (optional)
REDIRECT_OLD_HOST=false          # stage 301s only at cutover
```

Verified against Google's current docs (Dec 2026): the client tag is
`adsbygoogle.js?client=ca-pub-…` async + `crossorigin="anonymous"`;
`<ins class="adsbygoogle">` + `(adsbygoogle=window.adsbygoogle||[]).push({})`;
verification meta is `google-adsense-account` with the `ca-pub-…` value.
ads.txt uses the bare `pub-…` id. The code assembles both forms from the
single `ADSENSE_PUBLISHER_ID` env value (validated `pub-\d{6,20}`).

## Ad slots

`web/pages.tsx` `AdSlot` renders nothing unless enabled AND the slot id is
configured. Placements: after the homepage lead story (`home`), mid/end of
articles (`article`, `footer`), team pages (`team`), reserved-height box
with an "Advertisement" label (CLS-safe). No slots on: the
Baseline-vs-Vegas comparison page (gambling-policy default OFF — see spec
§13), admin/error pages, or any page not opted in. CSP gains Google ad
origins only when `ADSENSE_ENABLED` + valid id; GA4 origins only when
`GA4_ENABLED`.

## ads.txt

`GET /ads.txt` serves `google.com, pub-…, DIRECT, f08c47fec0942fa0`
(text/plain) only when a valid publisher id is set; otherwise a 404 in
plain text — never an HTML fallback. Update = set the env var and restart
web. Additional sellers: extend `adstxt()` in api.py.

## GA4 events

`consent.js` (same-origin) sets consent defaults to denied before any
gtag loader; `gtag.js` registers config; events `article_view`,
`team_view` (no PII, no custom user ids). Set
`CONSENT_GRANTED_DEFAULTS=true` only if you choose not to run a CMP and
accept that only for non-EEA audiences — see PRIVACY.md for the CMP plan.

## Future tiers (architecture reserved, nothing implemented)

Free (ads-supported) → Baseline Pro (ad-free, exports, deeper sims) →
Baseline API (rate-limited, key-per-tenant; the `hits` limiter in api.py
is the seed). Feature flags, not forks. No payment integration without
explicit owner decision.
