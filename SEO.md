# SEO.md

## Canonical strategy (domain transition)

Every HTML response gets `<link rel="canonical">` injected by api.py:

1. `PUBLIC_SITE_URL` set → canonical is that origin (set at cutover:
   `https://lastwordhoops.com`).
2. else `CANONICAL_HOST` set → `https://<host>` (optional interim).
3. else the request host → self-canonical on baseline.qsaf.net.

This prevents baseline.qsaf.net vs lastwordhoops.com vs www duplicate
indexing at every stage; final dedup comes with the staged 301s
(`REDIRECT_OLD_HOST=true`, enabled only at authorized cutover).

## Indexable surface

- Real URLs: `/`, `/baseline-vs-vegas`, `/analysis`, `/analysis/<slug>`,
  `/teams`, `/teams/<slug>` (30), and page slugs (about, baseline, …).
- Legacy section views stay as `/#Section-Name` hash routes (hashes are
  not separate documents) — documented tradeoff, no framework rewrite.
- `sitemap.xml` is generated: static list + every published article/page.
  Drafts, `/api/*`, `/eff/` are excluded; robots.txt disallows them and
  points at the sitemap only when a canonical base is configured.
- `ads.txt`, `robots.txt`, `sitemap.xml` are real server routes (no SPA
  HTML fallback; unknown dotted paths return true 404s).

## Structured data (server-injected, matches visible content only)

- Article pages: `Article` (headline, description, author org,
  datePublished) + og:type/title/description.
- Team pages: `SportsTeam` + `BreadcrumbList` + og tags.
- No fake ratings, no aggregateOffer, no FAQ schema we can't back with
  on-page content.

## SSR/static-generation evaluation

Full SSR rejected: the SPA is the product surface and interactive tools
dominate. Googlebot executes JS; the crawlable surfaces that matter
(articles, teams, metadata, sitemap, structured data) are either
server-injected (meta/JSON-LD/canonical) or client-rendered with correct
canonicals. If rankings work later demand prerendering, a snapshot
prerender route in api.py is the low-cost upgrade — no framework change.

## Performance (Core Web Vitals)

- Hashed assets immutable-cached; HTML no-cache; gzip on.
- Fonts: self-hosted Archivo variable woff2, `font-display: swap`,
  subset unicode-ranges — no third-party font blocking.
- Charts: recharts only on interactive pages; team pages use SVG spark +
  CSS bars. Article pages fetch one JSON each.
- Ad slots reserve height (CLS); ads off by default anyway.
- Lighthouse field measurement pending cutover (lab runs on the public
  domain when live); internal numbers look fine but the spec's LCP/INP/
  CLS targets are flagged in ADSENSE-READINESS as PENDING FIELD MEASURE.

## Hygiene

Unique `<title>`/description per publication page (client + server
injection), breadcrumbs on tiered pages, OG card at `/og-default.png`
(1200×630), `rel="noopener"` external links, no noindex anywhere public,
404s real, redirects staged.
