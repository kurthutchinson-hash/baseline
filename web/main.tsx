import Benchmark from "./Benchmark";
import { ChartSpline, Crosshair, Newspaper, ShieldCheck } from "lucide-react";
import { modes } from "./Shooting";
import Efficiency from "./Efficiency";
import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import {
  LineChart,
  Line,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  ReferenceLine,
  LabelList,
} from "recharts";
import {
  ChartNoAxesCombined,
  Trophy,
  Users,
  UserRound,
  Scale,
  Swords,
  Network,
  History,
  BookOpen,
  LayoutGrid,
  Sun,
  Moon,
  Menu,
  X,
  ArrowUpRight,
  Download,
  ChevronRight,
} from "lucide-react";
import { Lab } from "./Lab";
import { Pages, parseView, HomeEditorial } from "./pages";
import { names } from "./sim";
import "./style.css";
const sections = [
  "Overview",
  "Power Rankings",
  "Championship Forecast",
  "Team Analytics",
  "Player Analytics",
  "Market Comparison",
  "Matchup Simulator",
  "Playoff Simulator",
  "Historical Performance",
  "Methodology",
  "Baseline vs. Vegas",
  "Shooting & Scoring Efficiency",
];
const icons = [
  LayoutGrid,
  ChartNoAxesCombined,
  Trophy,
  Users,
  UserRound,
  Scale,
  Swords,
  Network,
  History,
  BookOpen,
  ChartSpline,
  Crosshair,
];
const pct = (x: number) =>
    x == null
      ? "—"
      : x > 0 && x < 0.0005
        ? "<0.05%"
        : (100 * x).toFixed(1) + "%",
  f = (x: number) => x.toFixed(1),
  sign = (x) => (x > 0 ? "+" : "") + x.toFixed(2),
  date = (x) => String(x).replace(/(....)(..)(..)/, "$1-$2-$3");
let D: any;
const id = (t) => D.teams.indexOf(t),
  name = (t) => names[id(t)],
  side = (t) => (id(t) < 15 ? "East" : "West"),
  row = (t) => D.rows.find((r) => r.team === t);
const by = (a, k) => [...a].sort((x, y) => y[k] - x[k]);
const raw = (a) => (a > 0 ? 100 / (100 + a) : -a / (100 - a)),
  american = (p) =>
    !p
      ? "—"
      : p > 0.5
        ? Math.round((-100 * p) / (1 - p))
        : "+" + Math.round((100 * (1 - p)) / p);
function Table({ data, cols, select = null }: any) {
  const [s, S] = useState(["", 1] as [string, number]);
  const rows = s[0]
    ? [...data].sort(
        (a, b) =>
          s[1] *
          (typeof a[s[0]] === "string"
            ? a[s[0]].localeCompare(b[s[0]])
            : a[s[0]] - b[s[0]]),
      )
    : data;
  function download() {
    const csv = [
      cols.map((c) => c[1]),
      ...rows.map((r) => cols.map((c) => r[c[0]])),
    ]
      .map((a) =>
        a
          .map((v) => '"' + String(v ?? "").replaceAll('"', '""') + '"')
          .join(","),
      )
      .join("\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    a.download = "baseline.csv";
    a.click();
    URL.revokeObjectURL(a.href);
  }
  return (
    <>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {cols.map(([k, l, , tip]) => (
                <th key={k} title={tip}>
                  <button onClick={() => S([k, s[0] === k ? -s[1] : -1])}>
                    {l}
                    {k === s[0] ? (s[1] > 0 ? " ↑" : " ↓") : ""}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={i}>
                {cols.map(([k, l, fmt]) => (
                  <td key={k}>
                    {select && k === "team" ? (
                      <button className="accent" onClick={() => select(r.team)}>
                        {r.team}
                      </button>
                    ) : fmt ? (
                      fmt(r[k], r)
                    ) : (
                      r[k]
                    )}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <button className="sub" onClick={download}>
        <Download size={14} /> Export CSV
      </button>
    </>
  );
}
function Plot({
  data,
  x,
  y,
  line = false,
}: {
  data: any[];
  x: string;
  y: string;
  line?: boolean;
}) {
  const Chart: any = line ? LineChart : ScatterChart;
  return (
    <div style={{ height: 300 }}>
      <ResponsiveContainer>
        <Chart data={data} margin={{ top: 25, right: 28, bottom: 5, left: 0 }}>
          <CartesianGrid stroke="var(--line)" strokeDasharray="4 5" />
          <XAxis
            dataKey={x}
            type={line ? "category" : "number"}
            domain={["auto", "auto"]}
            tick={{ fontSize: 11, fill: "var(--muted)" }}
          />
          <YAxis
            dataKey={y}
            width={45}
            domain={["auto", "auto"]}
            tick={{ fontSize: 11, fill: "var(--muted)" }}
          />
          <Tooltip
            contentStyle={{
              background: "var(--card)",
              borderColor: "var(--line)",
            }}
            cursor={{ stroke: "var(--muted)" }}
          />
          {line ? (
            <Line dataKey={y} stroke="var(--teal)" strokeWidth={3} />
          ) : (
            <Scatter data={data} fill="var(--teal)">
              <LabelList
                dataKey="team"
                position="top"
                fill="var(--text)"
                fontSize={10}
              />
            </Scatter>
          )}
        </Chart>
      </ResponsiveContainer>
    </div>
  );
}
const tc = ["team", "Team"],
  win = ["projected_wins", "Wins", f],
  po = ["playoffs", "Playoffs", pct],
  fin = ["finals", "Finals", pct],
  title = ["title", "Title", pct];
function App() {
  const [alerts, setAlerts] = useState<string[]>(D.freshness?.warnings || []);
  React.useEffect(() => {
    const id = setInterval(async () => {
      try {
        const r = await fetch("/api/status", { cache: "no-store" });
        if (!r.ok) throw Error();
        const { forecast, freshness } = await r.json();
        const newer =
          Date.parse(forecast[2]) !== Date.parse(D.generated) ||
          freshness.shooting?.revision !== D.freshness?.shooting?.revision ||
          freshness.vegas?.updated !== D.freshness?.vegas?.updated;
        setAlerts([
          ...freshness.warnings,
          ...(newer
            ? ["New data available. Reload to see the latest snapshot."]
            : []),
        ]);
      } catch {
        setAlerts(["Unable to check freshness. Displayed data may be stale."]);
      }
    }, 300000);
    return () => clearInterval(id);
  }, []);
  const [page, P] = useState(
      location.pathname === "/baseline-vs-vegas"
        ? 10
        : Math.max(
            0,
            sections.findIndex(
              (s, i) =>
                location.hash === "#" + s.replaceAll(" ", "-") ||
                (i === 11 && location.hash === "#Shooting-Lab"),
            ),
          ),
    ),
    [light, L] = useState(localStorage.theme === "light"),
    [open, O] = useState(false),
    [conf, C] = useState("All"),
    [team, T] = useState(D.rows[0].team),
    [metric, M] = useState("title"),
    [search, Q] = useState(""),
    [shoot, H] = useState(true),
    [mode, setMode] = useState("base"),
    [filter, F] = useState(""),
    [board, B] = useState(0);
  const [view, V] = useState(parseView(location.pathname));
  function goto(url) {
    window.history.pushState(null, "", url);
    V(parseView(url));
    O(false);
    window.scrollTo(0, 0);
  }
  function go(i, t = "") {
    P(i);
    V(null);
    O(false);
    Q("");
    F("");
    if (t) T(t);
    window.history.pushState(
      null,
      "",
      i === 10 ? "/baseline-vs-vegas" : "/#" + sections[i].replaceAll(" ", "-"),
    );
    window.scrollTo(0, 0);
  }
  React.useEffect(() => {
    window.onpopstate = window.onhashchange = () => {
      const v = parseView(location.pathname);
      V(v);
      if (v) return;
      location.pathname === "/baseline-vs-vegas"
        ? P(10)
        : P(
            Math.max(
              0,
              sections.findIndex(
                (s, i) =>
                  location.hash === "#" + s.replaceAll(" ", "-") ||
                  (i === 11 && location.hash === "#Shooting-Lab"),
              ),
            ),
          );
    };
  }, []);
  const lab =
    D.shootingLab?.cut === D.last && D.shootingLab?.version === "SL-1"
      ? D.shootingLab
      : null;
  const variant = [0, 2, 3].includes(page) && lab?.models[mode];
  const all = by(
    D.rows.map((r) => ({
      ...r,
      ...variant?.[r.team],
      baseTitle: r.title,
      deltaTitle: variant ? 100 * (variant[r.team].title - r.title) : 0,
      strength: r.attack + r.defense,
      adjusted: r.margin + r.own + r.against,
      loss: 82 - (variant?.[r.team]?.projected_wins ?? r.projected_wins),
      se: Math.sqrt((r.title * (1 - r.title)) / D.trials),
    })),
    "title",
  );
  const selected = all.filter(
      (r) =>
        (conf === "All" || side(r.team) === conf) &&
        (!filter || filter === r.team),
    ),
    top = selected[0],
    r = all.find((x) => x.team === team);
  const select = (t) => go(3, t);
  const choose = (
    <select aria-label="Team" value={team} onChange={(e) => T(e.target.value)}>
      {D.teams.map((t) => (
        <option key={t} value={t}>
          {name(t)}
        </option>
      ))}
    </select>
  );
  const filters = (
    <div className="filters">
      <div className="tabs">
        {["All", "East", "West"].map((x) => (
          <button
            key={x}
            className={conf === x ? "active" : ""}
            onClick={() => {
              C(x);
              F("");
            }}
          >
            {x}
          </button>
        ))}
      </div>
      <select
        aria-label="Filter by team"
        value={filter}
        onChange={(e) => {
          F(e.target.value);
          if (e.target.value) T(e.target.value);
        }}
      >
        <option value="">All teams</option>
        {D.teams
          .filter((t) => conf === "All" || side(t) === conf)
          .map((t) => (
            <option key={t} value={t}>
              {name(t)}
            </option>
          ))}
      </select>
    </div>
  );
  const history = D.history.map(([d, v]) => ({
    date: date(d),
    Title: +(v[filter || team] * 100).toFixed(2),
  }));
  const week = D.history.find(
    ([d]) => Date.parse(date(D.last)) - Date.parse(date(d)) === 604800000,
  );
  const changes = week
    ? by(
        selected.map((x) => ({ ...x, delta: x.baseTitle - week[1][x.team] })),
        "delta",
      )
    : [];
  const market = D.boards[board],
    prices = market[3],
    sum = Object.values<number>(prices).reduce((s, v) => s + raw(v), 0);
  const book = selected.map((x) => {
    const a = prices[x.team],
      p = raw(a) / sum,
      m = market[2] === 20261214 ? x.matched : market[4][x.team];
    return {
      ...x,
      price: a,
      raw: raw(a),
      norm: p,
      model: m,
      diff: (m - p) * 100,
      fair: american(m),
      Market: +(100 * p).toFixed(2),
      Baseline: +(m * 100).toFixed(2),
    };
  });
  const gaps = by(
    book.map((x) => ({ ...x, gap: x.diff / 100 })),
    "gap",
  );
  const players = D.players.filter((p) => p.team === team);
  const playerTable = (list) => (
    <Table
      data={list.map((p) => ({
        ...p,
        expected: (p.prior_m + p.m) / (p.prior_a + p.a) || null,
        volume: p.a / p.gp,
      }))}
      cols={[
        ["name", "Player"],
        tc,
        ["gp", "GP"],
        ["last5", "Last 5"],
        ["m", "3PM"],
        ["a", "3PA"],
        ["volume", "3PA/G", f],
        ["current_pct", "3P%", pct],
        ["prior_pct", "Prior 3y", pct],
        ["expected", "Expected", pct],
        ["ppg_change", "Δ team PPG", sign],
      ]}
    />
  );
  const chart = (
    <section>
      <h2>Efficiency map</h2>
      <p>
        Offense → &nbsp; Defense ↑ &nbsp; · &nbsp; Points above average per 100
        possessions
      </p>
      <Plot data={selected} x="attack" y="defense" />
    </section>
  );
  const trend = (
    <section>
      <h2>Baseline title history · {filter || team}</h2>
      {!filter && choose}
      {history.length > 1 ? (
        <Plot data={history} x="date" y="Title" line />
      ) : (
        <p>One verified forecast date. A trend needs at least two dates.</p>
      )}
    </section>
  );
  const marketPlot = (
    <section>
      <h2>Market vs. model</h2>
      <p>Normalized book % → &nbsp; Baseline % ↑ · Through {date(market[2])}</p>
      <Plot data={book} x="Market" y="Baseline" />
    </section>
  );
  return (
    <div className={light ? "app light" : "app"}>
      <aside className={open ? "open" : ""}>
        <div className="brand">
          <img src="/monogram.svg" width="40" alt="" />
          Last&nbsp;Word Hoops
          <button
            className="mobile"
            aria-label="Close"
            onClick={() => O(false)}
          >
            <X />
          </button>
        </div>
        <p className="tag">Basketball. Measured.</p>
        <nav>
          <small>Publication</small>
          <button
            className={view && (view.kind === "analysis" || view.kind === "article") ? "active" : ""}
            onClick={() => goto("/analysis")}
          >
            <Newspaper size={17} />
            Analysis
          </button>
          <button
            className={view && (view.kind === "teams" || view.kind === "team") ? "active" : ""}
            onClick={() => goto("/teams")}
          >
            <ShieldCheck size={17} />
            Teams
          </button>
          {sections.map((s, i) => {
            let Icon = icons[i];
            return (
              <React.Fragment key={s}>
                {[0, 3, 6, 8].includes(i) && (
                  <small>
                    {
                      {
                        0: "League",
                        3: "Research",
                        6: "Simulators",
                        8: "Model",
                      }[i]
                    }
                  </small>
                )}
                <button
                  className={page === i ? "active" : ""}
                  onClick={() => go(i)}
                >
                  <Icon size={17} />
                  {s}
                </button>
              </React.Fragment>
            );
          })}
        </nav>
        <p className="version">Powered by Baseline v{D.version}</p>
      </aside>
      <main>
        <header>
          <button
            className="mobile"
            aria-label="Navigation"
            onClick={() => O(true)}
          >
            <Menu />
          </button>
          <b>
            <span className="mobile">Last Word Hoops</span> NBA{" "}
            <span>/</span> 2026–27
          </b>
          <div className="right">
            <span className="refresh">
              v{D.version} · Updated{" "}
              {D.generated.slice(0, 16).replace("T", " ")} UTC
            </span>{" "}
            Games through {date(D.last)}{" "}
            <button
              aria-label="Change theme"
              onClick={() => {
                L(!light);
                localStorage.theme = light ? "dark" : "light";
              }}
            >
              {light ? <Moon size={19} /> : <Sun size={19} />}
            </button>
          </div>
        </header>
        <div className="wrap">
          {view ? (
            <Pages view={view} D={D} goto={goto} />
          ) : (
            <>
          <div className="row">
            <h1>{sections[page]}</h1>
            {[0, 1, 2, 5].includes(page)
              ? filters
              : [3, 6, 7].includes(page)
                ? choose
                : null}
          </div>
          {alerts.length > 0 && (
            <div
              role="alert"
              style={{
                borderLeft: "3px solid #e99645",
                padding: "4px 12px",
                marginBottom: 12,
              }}
            >
              {alerts.map((msg) => (
                <p key={msg}>{msg}</p>
              ))}
              <button onClick={() => location.reload()}>Reload data</button>
            </div>
          )}
          {Date.now() - Date.parse(D.refresh?.[0] || D.generated) >
            36 * 3600000 && (
            <p role="alert">Scores have not been checked in over 36 hours.</p>
          )}
          {[0, 2, 3].includes(page) && (
            <div className="shotControl">
              <label>
                Forecast model{" "}
                <select
                  value={lab ? mode : "base"}
                  disabled={!lab}
                  onChange={(e) => {
                    setMode(e.target.value);
                    H(true);
                  }}
                >
                  {Object.entries(modes).map(([id, label]) => (
                    <option key={id} value={id}>
                      {label}
                    </option>
                  ))}
                </select>
              </label>
              <button className="accent" onClick={() => go(11)}>
                Explore shooting research <ChevronRight size={16} />
              </button>
              {!lab && (
                <p>
                  Experimental forecasts are unavailable for this date. Showing
                  Baseline.
                </p>
              )}
              {variant && (
                <p role="status">
                  Experimental SL-1 · 50,000 simulations.{" "}
                  {mode === "growth"
                    ? "Adds the change in three-point attempts per 100 possessions."
                    : mode === "skill"
                      ? "Adds attempt-weighted shooter history."
                      : "Adds volume change and shooter history."}{" "}
                  Applies to Overview, Championship Forecast and Team Analytics.
                  History, other pages and simulators use Baseline.
                </p>
              )}
            </div>
          )}
          {page === 0 && (
            <>
            <HomeEditorial D={D} goto={goto} />
              <div className="hero">
                <div>
                  <small>
                    <Trophy size={15} />{" "}
                    {filter
                      ? "Team forecast"
                      : conf === "All"
                        ? "Championship favorite"
                        : conf + " leader"}
                  </small>
                  <h3>{name(top.team)}</h3>
                  <p>
                    {top.wins}–{top.losses} &nbsp; / &nbsp; {side(top.team)}{" "}
                    &nbsp; / &nbsp; {f(top.projected_wins)} projected wins
                  </p>
                  <button onClick={() => select(top.team)}>
                    Explore team <ArrowUpRight size={17} />
                  </button>
                </div>
                <div className="heroNum">
                  {pct(top.title)}
                  <small>Title probability</small>
                  {variant && (
                    <small>
                      Baseline {pct(top.baseTitle)} · {sign(top.deltaTitle)} pp
                    </small>
                  )}
                </div>
              </div>
              <div className="grid">
                <section>
                  <div className="row">
                    <h2>Top 10 contenders</h2>
                    <select
                      aria-label="Metric"
                      value={metric}
                      onChange={(e) => M(e.target.value)}
                    >
                      <option value="title">Championship</option>
                      <option value="finals">Win conference</option>
                      <option value="projected_wins">Projected wins</option>
                    </select>
                  </div>
                  {by(selected, metric)
                    .slice(0, 10)
                    .map((x, i) => (
                      <button
                        className="bar"
                        key={x.team}
                        onClick={() => select(x.team)}
                      >
                        <span>{String(i + 1).padStart(2, "0")}</span>
                        <b>{x.team}</b>
                        <i>
                          <em
                            style={{
                              width:
                                (100 * x[metric]) /
                                  Math.max(
                                    0.00001,
                                    by(selected, metric)[0][metric],
                                  ) +
                                "%",
                            }}
                          />
                        </i>
                        <strong>
                          {metric === "projected_wins"
                            ? f(x[metric])
                            : pct(x[metric])}
                        </strong>
                      </button>
                    ))}
                  <button className="sub" onClick={() => go(2)}>
                    Full forecast <ChevronRight size={16} />
                  </button>
                </section>
                <div>
                  <section>
                    <h2>Conference favorites</h2>
                    {["East", "West"].map((c) => {
                      let x = by(
                        all.filter((y) => side(y.team) === c),
                        "finals",
                      )[0];
                      return (
                        <button
                          className="stat"
                          key={c}
                          onClick={() => select(x.team)}
                        >
                          <span>{c}</span>
                          <b>{x.team}</b>
                          <strong>{pct(x.finals)}</strong>
                        </button>
                      );
                    })}
                  </section>
                  <section>
                    <h2>Market gaps</h2>
                    <p>
                      {market[0]} · {market[1].slice(0, 16).replace("T", " ")}{" "}
                      UTC
                    </p>
                    {[gaps[0], gaps.at(-1)].map((x, i) => (
                      <button className="stat" key={i} onClick={() => go(5)}>
                        <b>{x.team}</b>
                        <strong className={x.gap < 0 ? "orange" : ""}>
                          {sign(x.gap * 100)} pp
                        </strong>
                      </button>
                    ))}
                  </section>
                  <section>
                    <h2>Baseline weekly movers</h2>
                    {week ? (
                      [changes[0], changes.at(-1)].map((x, i) => (
                        <p key={i}>
                          {x.team} {sign(100 * x.delta)} pp
                        </p>
                      ))
                    ) : (
                      <p>Waiting for forecasts seven days apart.</p>
                    )}
                  </section>
                </div>
              </div>
              <div className="pair">
                {chart}
                {marketPlot}
              </div>
              {trend}
            </>
          )}
          {page === 1 && (
            <>
              <section>
                <h2>Adjusted net efficiency</h2>
                <p>
                  Points per 100 possessions. Higher defensive values indicate
                  fewer points allowed.
                </p>
                <Table
                  data={by(selected, "strength")}
                  select={select}
                  cols={[
                    tc,
                    ["strength", "Net", sign],
                    ["attack", "Offense", sign],
                    ["defense", "Defense", sign],
                    ["sos", "Schedule", sign],
                    ["wins", "W"],
                    ["losses", "L"],
                    win,
                    title,
                  ]}
                />
              </section>
              {chart}
            </>
          )}
          {page === 2 && (
            <>
              <section>
                <div className="row">
                  <h2>Road to the title</h2>
                  {!variant && (
                    <label>
                      <input
                        type="checkbox"
                        checked={shoot}
                        onChange={() => H(!shoot)}
                      />{" "}
                      Shooting regression for title
                    </label>
                  )}
                </div>
                <p>
                  {variant
                    ? "Title change is measured in percentage points against Baseline."
                    : "Other columns use the original fit. SE measures simulation noise only."}
                </p>
                <Table
                  select={select}
                  key={mode + String(shoot)}
                  data={by(selected, shoot ? "title" : "no_shooting_title")}
                  cols={[
                    tc,
                    win,
                    ["loss", "Losses", f],
                    ["playin", "Play-in", pct],
                    po,
                    ["conf_finals", "Conf. finals", pct],
                    fin,
                    shoot
                      ? title
                      : ["no_shooting_title", "Title without 3P", pct],
                    ...(variant
                      ? [
                          ["baseTitle", "Baseline", pct],
                          ["deltaTitle", "Change (pp)", sign],
                          ["growth", "Δ 3PA/100", sign],
                          ["skill", "Expected 3P%", (x) => f(x) + "%"],
                        ]
                      : [["se", "Base SE", pct]]),
                  ]}
                />
              </section>
              {trend}
            </>
          )}
          {page === 3 && (
            <>
              <section>
                <h2>
                  {name(team)} · {r.wins}–{r.losses}
                </h2>
                <Table
                  data={[r]}
                  cols={[
                    tc,
                    win,
                    po,
                    fin,
                    title,
                    ...(variant
                      ? [
                          ["baseTitle", "Baseline", pct],
                          ["deltaTitle", "Change (pp)", sign],
                        ]
                      : [["no_shooting_title", "Without 3P", pct]]),
                  ]}
                />
                <h2>Shooting corrections</h2>
                <p>
                  Points per game if shooters on both sides return to their
                  pooled percentages.
                </p>
                <Table
                  data={[r]}
                  cols={[
                    ["margin", "Actual margin", sign],
                    ["own", "Offensive", sign],
                    ["against", "Defensive", sign],
                    ["adjusted", "Adjusted margin", sign],
                  ]}
                />
              </section>
              <section>
                <h2>Rotation · three-point shooting</h2>
                {playerTable(players)}
              </section>
              {trend}
            </>
          )}
          {page === 4 && (
            <section>
              <div className="row">
                <h2>Three-point shooting</h2>
                <input
                  type="search"
                  value={search}
                  onChange={(e) => Q(e.target.value)}
                  placeholder="Player or team"
                  aria-label="Player or team"
                />
              </div>
              <p>
                Last 5 counts appearances. Prior rates pool attempts from three
                seasons. Missing history is shown as a dash.
              </p>
              {playerTable(
                D.players.filter((x) =>
                  (x.name + " " + x.team)
                    .toLowerCase()
                    .includes(search.toLowerCase()),
                ),
              )}
            </section>
          )}
          {page === 5 && (
            <>
              <section>
                <h2>Title futures</h2>
                <select
                  aria-label="Board"
                  value={board}
                  onChange={(e) => B(+e.target.value)}
                >
                  {D.boards.map(([b, t], i) => (
                    <option key={i} value={i}>
                      {b} · {t.slice(0, 16)} UTC
                    </option>
                  ))}
                </select>
                <p>
                  {board > 0 ? "Archived · " : ""}
                  {market[0] === "DraftKings via ESPN"
                    ? "Single sportsbook · Time shown is when Baseline fetched prices. "
                    : ""}
                  Games through {date(market[2])}. Overround {pct(sum - 1)}. Gap
                  in percentage points.{" "}
                  {D.boards.length === 1
                    ? "One board available. No line movement yet."
                    : ""}
                </p>
                <Table
                  select={select}
                  data={by(book, "diff")}
                  cols={[
                    tc,
                    ["price", "American", (v) => (v > 0 ? "+" + v : v)],
                    ["raw", "Implied", pct],
                    ["norm", "No vig", pct],
                    ["model", "Baseline", pct],
                    ["diff", "Gap", sign],
                    ["fair", "Fair odds"],
                  ]}
                />
              </section>
              {marketPlot}
            </>
          )}
          {page === 5 && <Lines team={filter || team} book={market[0]} />}
          {page === 4 && D.recentShots?.length > 0 && (
            <section>
              <h2>Box scores since December 16, 2026</h2>
              <p>
                ESPN coverage through {date(D.last)}. This window covers only
                newly imported box scores. A dash indicates no attempts.
              </p>
              <Table
                data={D.recentShots
                  .map(([team, name, gp, fm, fa, m, a, tm, ta]) => ({
                    name,
                    team,
                    gp,
                    fa,
                    fg: fa ? fm / fa : null,
                    two: fa > a ? (fm - m) / (fa - a) : null,
                    three: a ? m / a : null,
                    ft: ta ? tm / ta : null,
                  }))
                  .filter((x) =>
                    (x.name + " " + x.team)
                      .toLowerCase()
                      .includes(search.toLowerCase()),
                  )}
                cols={[
                  ["name", "Player"],
                  tc,
                  ["gp", "GP"],
                  ["fa", "FGA"],
                  ["fg", "FG%", pct],
                  ["two", "2P%", pct],
                  ["three", "3P%", pct],
                  ["ft", "FT%", pct],
                ]}
              />
            </section>
          )}
          {[3, 4].includes(page) && <Reports team={page === 3 ? team : null} />}
          {page === 6 && <Match key={team} team={team} />}
          {page === 7 && (
            <Lab key={team} team={team} players={players} D={D} />
          )}{" "}
          {page === 8 && (
            <>
              <HistoryPanel />
              <Checkpoints />
            </>
          )}
          {page === 10 && <Benchmark />}
          {page === 11 && (
            <Efficiency
              Table={Table}
              lab={lab}
              data={D}
              openForecast={(id) => {
                setMode(id);
                H(true);
                C("All");
                go(2);
              }}
            />
          )}
          {page === 9 && (
            <section className="prose">
              <h2>How the forecast works</h2>
              <p>
                Twenty seasons from 2006–07 to 2025–26 train a regularized
                logistic model. Ratings adjust for opponents, home court and
                estimated possessions. The playoff model learns deviations from
                regular-season coefficients. Odds never enter the fit.
              </p>
              <h2>From games to a champion</h2>
              <p>
                Each of 50,000 paths plays the remaining schedule, seeds both
                conferences and runs the play-in and four best-of-seven rounds
                with a 2–2–1–1–1 home pattern. Two-team ties use head-to-head
                results. Unresolved and larger ties use seeded randomness.
                Strengths stay fixed. Seed {D.seed}.
              </p>
              <h2>Shooting and availability</h2>
              <p>
                Attempt-weighted shooting across the current and prior three
                seasons sets the expectation. Opponent corrections use the
                shooters actually faced. A player missing all five recent games
                contributes to an absence proxy. That does not confirm an
                injury. Opening coaches receive full-season credit. ESPN reports
                appear separately from the model.
              </p>
              <h2>Evidence and limitations</h2>
              <p>
                Historical replays use the realized remaining schedule and
                approximate older playoff formats. Player and team history comes
                from the supplied Eoin Moore extracts, schedules from Basketball
                Reference and the historical DraftKings board from Scores and
                Stats. New games use ESPN box scores. Forecasts are conditional
                estimates.
              </p>
              <Table
                data={D.coefficients}
                cols={[
                  ["feature", "Scaled input"],
                  ["regular", "Regular", (x) => x.toFixed(4)],
                  ["playoffs", "Playoffs", (x) => x.toFixed(4)],
                ]}
              />
            </section>
          )}
          </>
          )}
          <footer>
            {D.refresh?.[0] && (
              <>
                Scores checked {D.refresh[0].slice(0, 16).replace("T", " ")} UTC
                ·{" "}
              </>
            )}
            Powered by Baseline v{D.version} · 2026–27 · Last forecast refresh{" "}
            {D.generated.slice(0, 16).replace("T", " ")} UTC · Games through{" "}
            {date(D.last)} · Last Word Hoops · Independent basketball research
            <br />
            <span className="flinks">
              {[
                ["/about", "About"],
                ["/baseline", "The Baseline engine"],
                ["/editorial-policy", "Editorial policy"],
                ["/corrections", "Corrections"],
                ["/disclaimer", "Disclaimer"],
              ].map(([u, t]) => (
                <a
                  key={u}
                  href={u}
                  onClick={(e) => {
                    e.preventDefault();
                    goto(u);
                  }}
                >
                  {t}
                </a>
              ))}
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}
function Match({ team }) {
  const [opp, S] = useState(D.teams.find((t) => t !== team)),
    [post, P] = useState(false);
  const chance = (t, o) =>
    1 / (1 + Math.exp(-D[post ? "post" : "reg"][30 * id(t) + id(o)]));
  const a = chance(team, opp),
    b = 1 - chance(opp, team);
  let dist = [1];
  for (const prob of [a, a, b, b, a, b, a])
    dist = Array.from(
      { length: dist.length + 1 },
      (_, i) => (dist[i] || 0) * (1 - prob) + (dist[i - 1] || 0) * prob,
    );
  return (
    <section>
      <h2>
        {name(team)} vs.{" "}
        <select
          value={opp}
          aria-label="Opponent"
          onChange={(e) => S(e.target.value)}
        >
          {D.teams
            .filter((t) => t !== team)
            .map((t) => (
              <option value={t} key={t}>
                {name(t)}
              </option>
            ))}
        </select>
      </h2>
      <p>
        <label>
          <input type="checkbox" checked={post} onChange={() => P(!post)} /> Use
          playoff coefficients
        </label>
      </p>
      {[
        ["At home", a],
        ["On the road", b],
        [
          "Best of seven · home court",
          dist.slice(4).reduce((s, v) => s + v, 0),
        ],
      ].map(([k, v]) => (
        <div className="stat" key={k}>
          <b>
            {team} · {k}
          </b>
          <strong>{pct(+v)}</strong>
        </div>
      ))}
    </section>
  );
}
function HistoryPanel() {
  const [phase, P] = useState(0),
    s = D.stats[phase],
    n = (x) => x.toFixed(5);
  return (
    <>
      <section>
        <h2>Walk-forward tests · 2013–26</h2>
        <p>
          Each test uses earlier seasons for training. Features freeze at the
          close of the 380th league game’s day.
        </p>
        <div className="tabs">
          {["Regular season", "Playoffs"].map((x, i) => (
            <button
              className={i === phase ? "active" : ""}
              key={i}
              onClick={() => P(i)}
            >
              {x}
            </button>
          ))}
        </div>
        <p>
          {s.games.toLocaleString()} games · {pct(s.accuracy)} accuracy ·{" "}
          {n(s.logloss)} log loss
        </p>
        <p>
          Brier score, lower is better. Model {n(s.brier)} · Without shooting{" "}
          {n(s.no_shooting_brier)} · Home win benchmark {n(s.home_brier)}
        </p>
        <Table
          data={D.annual.filter((x) => x.postseason === phase)}
          cols={[
            ["year", "Year"],
            ["games", "Games"],
            ["accuracy", "Accuracy", pct],
            ["brier", "Brier", n],
            ["no_shooting_brier", "Without 3P", n],
            ["logloss", "Log loss", n],
          ]}
        />
        <h2>Calibration by probability band</h2>
        <Table
          data={D.calibration.filter((x) => x.post === phase)}
          cols={[
            ["predicted", "Predicted", pct],
            ["observed", "Observed", pct],
            ["games", "Games"],
          ]}
        />
      </section>
      <section>
        <h2>Where champions ranked</h2>
        <p>
          Top three in {D.test.filter((x) => x.rank <= 3).length} of 14 seasons
          · Top five in {D.test.filter((x) => x.rank <= 5).length} of 14. Title
          Brier {n(D.stats.replay)}. Historical benchmark, 10,000 trials per
          year.
        </p>
        <Table
          data={D.test}
          cols={[
            ["year", "Season end"],
            ["team", "Champion"],
            title,
            ["rank", "Rank"],
          ]}
        />
        <p>
          Separate 2020–26 preseason test · prior-margin model{" "}
          {n(D.stats.prior)} vs. market {n(D.stats.vegas)}. The market had the
          lower Brier score.
        </p>
      </section>
    </>
  );
}
const root = createRoot(document.getElementById("root")!);
fetch("/api/forecast")
  .then((res) => {
    if (!res.ok) throw Error();
    return res.json();
  })
  .then((d) => {
    D = d;
    root.render(<App />);
  })
  .catch(() =>
    root.render(
      <p>
        Forecast unavailable. <a href="/">Try again</a>
      </p>,
    ),
  );
function Checkpoints() {
  const [stage, S] = useState("25 games");
  const list = D.checkpoints?.filter((x) => x.stage === stage) || [];
  if (!list.length) return null;
  const mean = (fn) => list.reduce((s, x) => s + fn(x), 0) / list.length;
  return (
    <section>
      <h2>Checkpoint study · margin benchmark</h2>
      <p>
        Separate title model using prior and current scoring margins, postseason
        wins and postseason margin. Game counts are league averages at day end.
        Each round freezes before its first game. No future player statistics
        are imputed.
      </p>
      <select
        aria-label="Checkpoint"
        value={stage}
        onChange={(e) => S(e.target.value)}
      >
        {Array.from(new Set<string>(D.checkpoints.map((x) => x.stage))).map(
          (x) => (
            <option key={x}>{x}</option>
          ),
        )}
      </select>
      <p>
        Top pick {pct(mean((x) => +(x.rank === 1)))} · Top three{" "}
        {pct(mean((x) => +(x.rank <= 3)))} · Top five{" "}
        {pct(mean((x) => +(x.rank <= 5)))} · Brier{" "}
        {mean((x) => x.brier).toFixed(4)} · Log loss{" "}
        {mean((x) => x.logloss).toFixed(4)}
      </p>
      <Table
        data={list}
        cols={[
          ["year", "Year"],
          ["team", "Champion"],
          title,
          ["rank", "Rank"],
          ["brier", "Brier", (x) => x.toFixed(4)],
          ["logloss", "Log loss", (x) => x.toFixed(4)],
        ]}
      />
    </section>
  );
}
function Reports({ team }) {
  const injuries = D.injuries,
    roster = D.rosters;
  return (
    <>
      <section>
        <h2>Reported availability · ESPN</h2>
        <p>
          Secondary reports only. An unlisted player has no confirmed status
          here. These reports do not adjust the forecast.{" "}
          {injuries && "Retrieved " + injuries[0].slice(0, 16) + " UTC."}
        </p>
        {injuries && (
          <Table
            data={injuries[1].filter(
              (x) =>
                !team ||
                x.team === name(team) ||
                (team === "LAC" && x.team.includes("Clippers")),
            )}
            cols={[
              ["name", "Player"],
              tc,
              ["status", "Reported status"],
              ["date", "Report date", (x) => x.slice(0, 10)],
            ]}
          />
        )}
        {team && roster && (
          <>
            <h2>Roster · {team}</h2>
            <p>ESPN · {roster[0].slice(0, 10)}</p>
            <p>{roster[1][team]?.join(" · ")}</p>
          </>
        )}
      </section>
      {!team && D.transactions && (
        <section>
          <h2>Recent transactions · ESPN</h2>
          {D.transactions[1].slice(0, 8).map((x, i) => (
            <p key={i}>
              {x.date.slice(0, 10)} · {x.description}
            </p>
          ))}
        </section>
      )}
    </>
  );
}
function Lines({ team, book }) {
  const data = D.boards
    .filter((b) => b[0] === book)
    .reverse()
    .map((b) => ({ date: b[1].slice(0, 16), American: b[3][team] }));
  return data.length > 1 ? (
    <section>
      <h2>
        {team} · {book} price history
      </h2>
      <Plot data={data} x="date" y="American" line />
    </section>
  ) : null;
}
