// Last Word Hoops publication pages: analysis list, article reader,
// team directory, team pages, homepage editorial blocks, ad slots.
// All pages read the same Baseline forecast payload (D) as the SPA;
// editorial content comes from /api/articles (published state only).
import React, { useEffect, useState } from "react";
import { names } from "./sim";
import "./pages.css";

export const TEAM: string[] = Array.isArray(names) ? names : (names as any).split("|");
export const ABBRS = [
  "ATL","BOS","BKN","CHA","CHI","CLE","DET","IND","MIA","MIL",
  "NYK","ORL","PHI","TOR","WAS","DAL","DEN","GSW","HOU","LAC",
  "LAL","MEM","MIN","NOP","OKC","PHX","POR","SAC","SAS","UTA",
];
const slug = (n: string) =>
  n.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
export const slugOf = (abbr: string) => {
  const i = ABBRS.indexOf(abbr);
  return i >= 0 ? slug(TEAM[i]) : abbr.toLowerCase();
};
export const teamOf = (s: string) => ABBRS[TEAM.findIndex((n) => slug(n) === s)];
export const confOf = (abbr: string) => (ABBRS.indexOf(abbr) < 15 ? "East" : "West");
export function parseView(p: string) {
  if (p === "/analysis") return { kind: "analysis" };
  let m = p.match(/^\/analysis\/([a-z0-9-]{3,80})$/);
  if (m) return { kind: "article", slug: m[1] };
  if (p === "/teams") return { kind: "teams" };
  m = p.match(/^\/teams\/([a-z0-9-]+)$/);
  if (m) return { kind: "team", slug: m[1] };
  const stat = p.match(
    /^\/(about|baseline|contact|privacy|terms|cookies|disclaimer|editorial-policy|corrections|advertise)$/,
  );
  if (stat) return { kind: "article", slug: stat[1] };
  return null;
}

const pct = (x: number) =>
  x == null ? "—" : x > 0 && x < 0.0005 ? "<0.05%" : (100 * x).toFixed(1) + "%";
const sgn = (x: number) => (x > 0 ? "+" : "") + x.toFixed(1);
const dateStr = (iso: string | null) =>
  iso ? new Date(iso).toLocaleDateString("en-US", { dateStyle: "long" }) : "";
const track = (n: string, p?: any) => {
  try {
    (window as any).gtag && (window as any).gtag("event", n, p || {});
  } catch {}
};

function Link({ to, goto, children }: any) {
  return (
    <a
      href={to}
      onClick={(e) => {
        e.preventDefault();
        goto(to);
      }}
    >
      {children}
    </a>
  );
}

// ---- runtime config (non-secret feature flags) -----------------------------
let CONFIG: any = null;
async function getConfig() {
  if (!CONFIG)
    try {
      CONFIG = await (await fetch("/api/config")).json();
    } catch {
      CONFIG = {};
    }
  return CONFIG;
}
export function AdSlot({ name, label = "Advertisement" }: any) {
  const [cfg, setCfg] = useState(CONFIG || {});
  useEffect(() => {
    if (!CONFIG) getConfig().then(setCfg);
  }, []);
  const a = cfg.adsense || {};
  const slot = a.enabled && a.slots && a.slots[name];
  if (!slot) return null;
  return (
    <div className="adslot">
      <small>{label}</small>
      <ins
        className="adsbygoogle"
        style={{ display: "block" }}
        data-ad-client={a.client}
        data-ad-slot={slot}
        data-ad-format="auto"
        data-full-width-responsive="true"
      />
      <AdPush />
    </div>
  );
}
function AdPush() {
  useEffect(() => {
    try {
      ((window as any).adsbygoogle = (window as any).adsbygoogle || []).push({});
    } catch {}
  }, []);
  return null;
}

// ---- markdown rendering -----------------------------------------------------
const esc = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const inl = (s: string) =>
  esc(s)
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/\*([^*]+)\*/g, "<i>$1</i>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(
      /\[([^\]]+)\]\(([^)\s]+)\)/g,
      '<a href="$2" rel="noopener">$1</a>',
    );

function Spark({ pts, label }: { pts: number[]; label: string }) {
  if (pts.length < 2) return null;
  const w = 280,
    h = 64,
    mx = Math.max(...pts),
    mn = Math.min(...pts);
  const P = pts.map(
    (p, i) =>
      `${8 + (i * (w - 16)) / (pts.length - 1)},${h - 6 - ((p - mn) * (h - 12)) / (mx - mn || 1)}`,
  );
  return (
    <svg viewBox={`0 0 ${w} ${h}`} style={{ width: "100%", maxWidth: w }} role="img" aria-label={label}>
      <polyline points={P.join(" ")} fill="none" stroke="var(--teal)" strokeWidth="2" />
    </svg>
  );
}

function Embedded({ tag, D, goto }: any) {
  const rows = [...D.rows].sort((a: any, b: any) => b.title - a.title);
  if (tag === "forecast")
    return (
      <div className="tscroll">
      <table className="mini">
        <thead>
          <tr><th>Team</th><th>Proj. wins</th><th>Title</th><th>Conf. finals</th><th>Playoffs</th><th>Market</th></tr>
        </thead>
        <tbody>
          {rows.slice(0, 10).map((r: any) => (
            <tr key={r.team}>
              <td><Link to={"/teams/" + slugOf(r.team)} goto={goto}>{TEAM[ABBRS.indexOf(r.team)]}</Link></td>
              <td>{r.projected_wins.toFixed(1)}</td>
              <td>{pct(r.title)}</td>
              <td>{pct(r.conf_finals)}</td>
              <td>{pct(r.playoffs)}</td>
              <td>{pct(r.market)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
    );
  if (tag === "vegas")
    return (
      <div className="tscroll">
      <table className="mini">
        <thead>
          <tr><th>Team</th><th>Model</th><th>Market</th><th>Gap</th></tr>
        </thead>
        <tbody>
          {rows
            .sort((a: any, b: any) => Math.abs(b.title - b.market) - Math.abs(a.title - a.market))
            .slice(0, 8)
            .map((r: any) => (
              <tr key={r.team}>
                <td>{TEAM[ABBRS.indexOf(r.team)]}</td>
                <td>{pct(r.title)}</td>
                <td>{pct(r.market)}</td>
                <td>{pct(r.title - r.market)}</td>
              </tr>
            ))}
        </tbody>
      </table>
      </div>
    );
  const m = tag.match(/^trend:([A-Z]{3})$/);
  if (m) {
    const cuts = (D.history || []).slice(-30);
    const pts = cuts.map((h: any) => (h[1] || {})[m[1]] ?? 0);
    return (
      <figure>
        <Spark pts={pts} label={`Baseline championship probability for ${TEAM[ABBRS.indexOf(m[1])]}`} />
        <figcaption>
          Baseline championship probability, {cuts.length} daily model runs
          through {String(D.last)}. Powered by Baseline.
        </figcaption>
      </figure>
    );
  }
  return null;
}

function Markdown({ body, D, goto }: any) {
  const blocks = [];
  const lines = body.split("\n");
  let i = 0;
  while (i < lines.length) {
    const L = lines[i];
    if (/^::\w/.test(L)) {
      blocks.push(
        <div className="embed" key={i}>
          <Embedded tag={L.slice(2).trim()} D={D} goto={goto} />
        </div>,
      );
      i++;
      continue;
    }
    if (/^### /.test(L)) { blocks.push(<h3 key={i} dangerouslySetInnerHTML={{ __html: inl(L.slice(4)) }} />); i++; continue; }
    if (/^## /.test(L)) { blocks.push(<h2 key={i} dangerouslySetInnerHTML={{ __html: inl(L.slice(3)) }} />); i++; continue; }
    if (/^> /.test(L)) {
      const q = [];
      while (i < lines.length && /^> /.test(lines[i])) q.push(lines[i++].slice(2));
      blocks.push(<blockquote key={i} dangerouslySetInnerHTML={{ __html: inl(q.join(" ")) }} />);
      continue;
    }
    if (/^[-*] /.test(L)) {
      const q = [];
      while (i < lines.length && /^[-*] /.test(lines[i])) q.push(lines[i++].slice(2));
      blocks.push(
        <ul key={i}>{q.map((x, j) => <li key={j} dangerouslySetInnerHTML={{ __html: inl(x) }} />)}</ul>,
      );
      continue;
    }
    if (!L.trim()) { i++; continue; }
    const p = [lines[i++]];
    while (i < lines.length && lines[i].trim() && !/^([-*]>?|::|#)/.test(lines[i])) p.push(lines[i++]);
    blocks.push(<p key={i} dangerouslySetInnerHTML={{ __html: inl(p.join(" ")) }} />);
  }
  return <>{blocks}</>;
}

// ---- shared chrome -----------------------------------------------------------
function Crumbs({ goto, items }: any) {
  return (
    <nav className="crumbs" aria-label="Breadcrumb">
      {items.map((x: any, j: number) => (
        <span key={x.to}>
          {j > 0 && <span aria-hidden="true"> › </span>}
          {j < items.length - 1 ? <Link to={x.to} goto={goto}>{x.t}</Link> : x.t}
        </span>
      ))}
    </nav>
  );
}

// ---- analysis list -----------------------------------------------------------
function AnalysisPage({ goto }: any) {
  const [list, setList] = useState(null as any);
  useEffect(() => {
    document.title = "Analysis — Last Word Hoops";
    fetch("/api/articles").then((r) => (r.ok ? r.json() : [])).then((x) => setList(Array.isArray(x) ? x : [])).catch(() => setList([]));
  }, []);
  const cat = ["NBA Analysis","Championship Forecasts","Statistical Research","Team Breakdowns","Player Breakdowns","Historical Comparisons","Baseline Research","The Last Word"];
  return (
    <section>
      <h1>Analysis</h1>
      <p className="lede">
        Original research from the Last Word Hoops desk. Every claim links to
        the model run, data cut, and method behind it. Everybody has an
        opinion. Let the numbers have the last word.
      </p>
      {!list || list.length === 0 ? (
        <>
          <p>
            The first pieces are in final review. Subscribe-ready headlines
            will appear here the moment editors approve them.
          </p>
          <p className="sub">
            In the meantime: <Link to="/#Championship-Forecast" goto={goto}>championship forecasts</Link>,{" "}
            <Link to="/#Power-Rankings" goto={goto}>power rankings</Link> and the{" "}
            <Link to="/baseline-vs-vegas" goto={goto}>Baseline vs. Vegas</Link>{" "}
            benchmark are already live.
          </p>
          <h2>Editorial lineup</h2>
          <ul>{cat.map((c) => <li key={c}>{c}</li>)}</ul>
        </>
      ) : (
        <div className="cards">
          {list.map((a: any) => (
            <article className="card" key={a.slug}>
              <small>{a.category || "Analysis"}</small>
              <h2><Link to={"/analysis/" + a.slug} goto={goto}>{a.title}</Link></h2>
              <p>{a.dek}</p>
              <footer>
                {a.author} · {dateStr(a.published_at)}
              </footer>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}

// ---- article -----------------------------------------------------------------
function ArticlePage({ slug: s, D, goto }: any) {
  const [a, setA] = useState(null as any);
  const [err, setErr] = useState(false);
  useEffect(() => {
    fetch("/api/article/" + s)
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then((x) => {
        setA(x);
        document.title = x.title + " — Last Word Hoops";
        track("article_view", { article: x.slug, category: x.category });
      })
      .catch(() => setErr(true));
  }, [s]);
  if (err)
    return (
      <section>
        <h1>Article not found</h1>
        <p><Link to="/analysis" goto={goto}>Back to Analysis</Link></p>
      </section>
    );
  if (!a) return <section><h1>Loading…</h1></section>;
  const bodyBlocks = a.body.split("\n");
  const half = Math.floor(bodyBlocks.length / 2);
  const first = bodyBlocks.slice(0, half).join("\n");
  const rest = bodyBlocks.slice(half).join("\n");
  return (
    <article className="article">
      <Crumbs goto={goto} items={[{ to: "/", t: "Home" }, { to: "/analysis", t: "Analysis" }, { t: a.category || "Article" }]} />
      <small>{a.category}</small>
      <h1>{a.title}</h1>
      <p className="lede">{a.dek}</p>
      <p className="byline">
        {a.author} · Published {dateStr(a.published_at)}
        {a.updated_at && a.updated_at !== a.published_at ? " · Updated " + dateStr(a.updated_at) : ""}
      </p>
      <Markdown body={first} D={D} goto={goto} />
      <AdSlot name="article" />
      <Markdown body={rest} D={D} goto={goto} />
      <p className="foot">
        Statistics from the Baseline v{D.version} model run, games through{" "}
        {String(D.last).slice(0, 4)}-{String(D.last).slice(4, 6)}-{String(D.last).slice(6)}.
        Powered by Baseline.
      </p>
      <AdSlot name="footer" />
    </article>
  );
}

// ---- teams -------------------------------------------------------------------
function TeamsPage({ D, goto }: any) {
  useEffect(() => { document.title = "Teams — Last Word Hoops"; }, []);
  const rows = [...D.rows].sort((a: any, b: any) => b.title - a.title);
  return (
    <section>
      <Crumbs goto={goto} items={[{ to: "/", t: "Home" }, { t: "Teams" }]} />
      <h1>Teams</h1>
      <p className="lede">
        Model outlooks for all 30 franchises — projections, probability lines
        and efficiency profiles, updated daily from verified box scores.
      </p>
      <div className="tscroll">
      <table className="mini">
        <thead>
          <tr><th>#</th><th>Team</th><th>Record</th><th>Proj. wins</th><th>Playoffs</th><th>Title</th></tr>
        </thead>
        <tbody>
          {rows.map((r: any, i: number) => (
            <tr key={r.team}>
              <td>{i + 1}</td>
              <td><Link to={"/teams/" + slugOf(r.team)} goto={goto}>{TEAM[ABBRS.indexOf(r.team)]}</Link></td>
              <td>{r.wins}-{r.losses}</td>
              <td>{r.projected_wins.toFixed(1)}</td>
              <td>{pct(r.playoffs)}</td>
              <td>{pct(r.title)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
    </section>
  );
}

function rankOf(rows: any[], key: string, team: string) {
  const s = [...rows].sort((a: any, b: any) => b[key] - a[key]);
  return s.findIndex((r: any) => r.team === team) + 1;
}
function tier(n: number) {
  return n <= 5 ? "top-5" : n <= 10 ? "top-10" : n <= 15 ? "above the league median" : n <= 20 ? "below the league median" : "bottom-10";
}

function TeamPage({ slug: s, D, goto }: any) {
  const abbr = teamOf(s);
  const [related, setRelated] = useState([] as any[]);
  useEffect(() => {
    fetch("/api/articles").then((r) => (r.ok ? r.json() : []))
      .then((l) => setRelated((Array.isArray(l) ? l : []).filter((x: any) =>
        (x.title + " " + (x.tags || []).join(" ")).includes(TEAM[ABBRS.indexOf(abbr)]) ||
        (x.tags || []).includes(abbr))))
      .catch(() => {});
    if (abbr) {
      document.title = TEAM[ABBRS.indexOf(abbr)] + " — Team page — Last Word Hoops";
      track("team_view", { team: abbr });
    }
  }, [abbr]);
  if (!abbr)
    return (
      <section>
        <h1>Team not found</h1>
        <p><Link to="/teams" goto={goto}>Back to Teams</Link></p>
      </section>
    );
  const name = TEAM[ABBRS.indexOf(abbr)];
  const r: any = D.rows.find((x: any) => x.team === abbr);
  const conf = confOf(abbr);
  const confRows = D.rows.filter((x: any) => confOf(x.team) === conf);
  const hist = (D.history || []).slice(-30);
  const pts = hist.map((h: any) => (h[1] || {})[abbr] ?? 0);
  const oR = rankOf(D.rows, "attack", abbr), dR = rankOf(D.rows, "defense", abbr);
  const tR = rankOf(D.rows, "title", abbr), wR = rankOf(D.rows, "projected_wins", abbr);
  const cT = rankOf(confRows, "title", abbr), cW = rankOf(confRows, "projected_wins", abbr);
  const seeds = ["seed1","seed2","seed3","seed4","seed5","seed6","seed7","seed8"].map((k, j) => [j + 1, r[k]]);
  const mxSeed = Math.max(...seeds.map((x: any) => x[1]), 0.001);
  return (
    <article className="team">
      <Crumbs goto={goto} items={[{ to: "/", t: "Home" }, { to: "/teams", t: "Teams" }, { t: name }]} />
      <h1>{name}</h1>
      <p className="lede">
        {r.wins}-{r.losses} through {r.gp} games ({pct(r.winrate)} win rate,{" "}
        {sgn(r.margin)} points per game). Baseline projects{" "}
        {r.projected_wins.toFixed(1)} wins — {wR}
        {wR === 1 ? "st" : wR === 2 ? "nd" : wR === 3 ? "rd" : "th"} in the league and{" "}
        {cW}
        {cW === 1 ? "st" : cW === 2 ? "nd" : cW === 3 ? "rd" : "th"} in the {conf} —
        with a {pct(r.title)} championship probability ({tR}
        {tR === 1 ? "st" : tR === 2 ? "nd" : tR === 3 ? "rd" : "th"} overall, {cT}
        {cT === 1 ? "st" : cT === 2 ? "nd" : cT === 3 ? "rd" : "th"} in the {conf}).
      </p>
      <div className="tscroll">
      <table className="mini">
        <thead><tr><th>Playoffs</th><th>Play-in</th><th>Conference Finals</th><th>NBA Finals</th><th>Championship</th><th>Market title</th></tr></thead>
        <tbody><tr>
          <td>{pct(r.playoffs)}</td><td>{pct(r.playin)}</td><td>{pct(r.conf_finals)}</td>
          <td>{pct(r.finals)}</td><td>{pct(r.title)}</td><td>{pct(r.market)}</td>
        </tr></tbody>
      </table>
      </div>
      <h2>How the profile reads</h2>
      <p>
        The {name} carry a {tier(oR)} attack rating ({sgn(r.attack)}) and a{" "}
        {tier(dR)} defense rating ({sgn(r.defense)}), on a{" "}
        {r.sos > 0 ? "tougher" : "softer"}-than-average schedule ({sgn(r.sos)}).
        Their margin of {sgn(r.margin)} points per game{" "}
        {r.projected_wins > r.gp * ((r.wins + r.losses) ? r.wins / (r.wins + r.losses) : 0.5)
          ? "tracks behind a projection the model rates as better than the raw record suggests"
          : "is close to what the underlying profile would predict"}
        . The market prices their title odds at {pct(r.market)}; Baseline lands
        at {pct(r.title)}, a gap of {pct(r.title - r.market)}.
      </p>
      <div className="cols">
        <figure>
          <Spark pts={pts} label={`Championship probability trend for ${name}`} />
          <figcaption>
            Championship probability across the last {pts.length} daily
            Baseline runs (v{D.version}, 50,000 trials per run).
          </figcaption>
        </figure>
        <figure>
          <div className="bars" role="img" aria-label="Projected playoff seed distribution">
            {seeds.map(([sd, p]: any) => (
              <div key={sd} className="bar">
                <span>{sd}</span>
                <i style={{ width: (40 + 60 * (p / mxSeed)).toFixed(0) + "%" }} />
                <em>{pct(p)}</em>
              </div>
            ))}
          </div>
          <figcaption>Probability of each final playoff seed (1–8).</figcaption>
        </figure>
      </div>
      <p className="foot">
        Ratings are per-100-possession style profiles relative to league
        average, produced by the Baseline v{D.version} model from verified
        box scores through {String(D.last).slice(0, 4)}-{String(D.last).slice(4, 6)}-{String(D.last).slice(6)}.
        Powered by Baseline.
      </p>
      {related.length > 0 && (
        <>
          <h2>Related analysis</h2>
          <ul>
            {related.map((x) => (
              <li key={x.slug}><Link to={"/analysis/" + x.slug} goto={goto}>{x.title}</Link></li>
            ))}
          </ul>
        </>
      )}
      <AdSlot name="team" />
    </article>
  );
}

// ---- homepage editorial blocks -----------------------------------------------
export function HomeEditorial({ D, goto }: any) {
  const [list, setList] = useState([] as any[]);
  const [cfg, setCfg] = useState(CONFIG || {});
  useEffect(() => {
    fetch("/api/articles").then((r) => (r.ok ? r.json() : [])).then((x) => setList(Array.isArray(x) ? x : [])).catch(() => {});
    if (!CONFIG) getConfig().then(setCfg);
  }, []);
  const feats = list.filter((x) => x.category === "The Last Word" || x.category === "NBA Analysis");
  const lead = list[0];
  const hist = D.history || [];
  let risers: any[] = [], fallers: any[] = [];
  if (hist.length >= 2) {
    const [a, b] = [hist[hist.length - 2][1] || {}, hist[hist.length - 1][1] || {}];
    const d = D.rows.map((x: any) => [x.team, (b[x.team] ?? 0) - (a[x.team] ?? 0)]);
    d.sort((x: any, y: any) => y[1] - x[1]);
    risers = d.slice(0, 3).filter((x: any) => x[1] > 0);
    fallers = d.slice(-3).filter((x: any) => x[1] < 0).reverse();
  }
  const delta = (x: any) => (x[1] > 0 ? "+" : "") + (100 * x[1]).toFixed(2) + " pts";
  if (!lead && !risers.length && !fallers.length) return null;
  return (
    <>
      {lead && (
        <section className="lead">
          <small>{lead.category || "The Last Word"}</small>
          <h2><Link to={"/analysis/" + lead.slug} goto={goto}>{lead.title}</Link></h2>
          <p>{lead.dek}</p>
          <p className="byline">{lead.author} · {dateStr(lead.published_at)} · <Link to={"/analysis/" + lead.slug} goto={goto}>Read the analysis →</Link></p>
        </section>
      )}
      <AdSlot name="home" />
      {(risers.length > 0 || fallers.length > 0) && (
        <section>
          <h3>Trending in the forecast</h3>
          <div className="cards three">
            {risers.map((x) => (
              <div className="card" key={x[0]}>
                <small>Riser</small>
                <p><Link to={"/teams/" + slugOf(x[0])} goto={goto}>{TEAM[ABBRS.indexOf(x[0])]}</Link></p>
                <b className="up">{delta(x)} title odds</b>
              </div>
            ))}
            {fallers.map((x) => (
              <div className="card" key={x[0]}>
                <small>Decliner</small>
                <p><Link to={"/teams/" + slugOf(x[0])} goto={goto}>{TEAM[ABBRS.indexOf(x[0])]}</Link></p>
                <b className="down">{delta(x)} title odds</b>
              </div>
            ))}
          </div>
        </section>
      )}
      {feats.length > 1 && (
        <section>
          <h3>From the desk</h3>
          <div className="cards">
            {feats.slice(0, 3).map((x) => (
              <article className="card" key={x.slug}>
                <small>{x.category}</small>
                <p><Link to={"/analysis/" + x.slug} goto={goto}>{x.title}</Link></p>
                <footer>{dateStr(x.published_at)}</footer>
              </article>
            ))}
          </div>
        </section>
      )}
      {cfg.newsletter && (
        <section className="newsletter">
          <h3>The Last Word, by email</h3>
          <p>Championship projections and desk analysis, once a week.</p>
          <p>Newsletter sign-up is not yet enabled.</p>
        </section>
      )}
    </>
  );
}

// ---- router outlet -------------------------------------------------------------
export function Pages({ view, D, goto }: any) {
  if (view.kind === "analysis") return <AnalysisPage goto={goto} />;
  if (view.kind === "article") return <ArticlePage key={view.slug} slug={view.slug} D={D} goto={goto} />;
  if (view.kind === "teams") return <TeamsPage D={D} goto={goto} />;
  return <TeamPage key={view.slug} slug={view.slug} D={D} goto={goto} />;
}
