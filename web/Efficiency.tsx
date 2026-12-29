import React, { useEffect, useState, useMemo } from "react";
import {
  BarChart,
  Bar,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
  ScatterChart,
  Scatter,
  CartesianGrid,
} from "recharts";
import { Download } from "lucide-react";
import {
  aggregate,
  components,
  date,
  descriptions,
  fmt,
  games,
  league,
  mean,
  num,
  pct,
  score,
  stats,
  unpack,
} from "./effstats";
import { Shooting } from "./Shooting";
import { names as teamNames } from "./sim";
import { ChevronLeft, ChevronRight } from "lucide-react";
import "./team-picker.css";
import { Validation } from "./Validation";
const tabs = [
  "Shooting Overview",
  "Scoring Distribution",
  "Shooting Regression",
  "Shot Quality",
  "Shooting Dependency",
  "Offensive Volatility",
  "Defensive Sustainability",
  "Player Contributions",
  "Model Comparison",
  "Historical Validation",
];
const years = Array.from({ length: 21 }, (_, i) => 2027 - i);
const labels = {
  fg: "FG%",
  two: "2P%",
  three: "3P%",
  ft: "FT%",
  efg: "eFG%",
  ts: "TS%",
  pfa: "Points / FGA",
  ppp: "Points / possession",
  rate: "3PAr",
  ftr: "FTr",
  ast: "Assisted FG%",
  ast3: "Assisted 3P%",
  off: "Offensive rating",
  def: "Defensive rating",
  volume: "3PA / 100",
  half: "Half-court proxy",
  top: "Top shooter share",
  hhi: "Attempt concentration",
  bad: "Cold-game rating",
  share: "3P scoring share",
  dep: "Dependency",
  location: "Location xEFG%",
  oLoc: "Opponent location xEFG%",
  rim: "Opponent rim FG%",
  dr: "Defensive rebound rate",
  forced: "Forced TO / 100",
  tov: "TOV rate",
  xEfg: "Expected eFG%",
  xTs: "Expected TS%",
  pace: "Possessions / game",
  fa: "FGA / game",
  a: "3PA / game",
  ta: "FTA / game",
  a2: "2PA / game",
  pts: "Points / game",
  margin: "Margin",
  orb: "Offensive rebounds",
  o3: "Opponent 3P%",
  o2: "Opponent 2P%",
  oEfg: "Opponent eFG%",
  oRate: "Opponent 3PAr",
  oFtr: "Opponent FTr",
  rimRate: "Rim attempt rate",
  dist: "Shot distance (ft)",
  pull: "Pull-up 3PA share",
  corner: "Corner 3PA share",
  above: "Above-break 3PA share",
  paint: "Paint",
  midpts: "Midrange",
  bench: "Bench",
  offTO: "Off turnovers",
  fast: "Fast break",
  second: "Second chance",
};
const ratios =
  "fg two three ft efg ts rate ftr ast ast3 half top share location oLoc rim dr tov xEfg xTs o3 o2 oEfg oRate oFtr rimRate pull corner above paint midpts bench offTO fast second".split(
    " ",
  );
export const title = (k, l = labels[k] || k) => [
  k,
  l,
  ratios.includes(k)
    ? pct
    : k === "hhi" || k === "ppp"
      ? (x) => fmt(x, 3)
      : num,
  descriptions[k] || l,
];
const cache = new Map<string, Promise<any>>();
const resource = (asset, revision) => {
  const k =
    "/eff/" +
    asset +
    ".json" +
    (revision && ["2027", "players-2027", "live"].includes(String(asset))
      ? "?revision=" + encodeURIComponent(revision)
      : "");
  if (!cache.has(k))
    cache.set(
      k,
      fetch(k)
        .then((r) => {
          if (!r.ok) throw Error(k);
          return r.json();
        })
        .catch((e) => {
          cache.delete(k);
          throw e;
        }),
    );
  return cache.get(k);
};
export const select = (label, value, change, opts) => (
  <label>
    {label}
    <select
      aria-label={label}
      value={value}
      onChange={(e) => change(e.target.value)}
    >
      {opts.map((o) => {
        const [v, n] = Array.isArray(o) ? o : [o, o];
        return (
          <option value={v} key={v}>
            {n}
          </option>
        );
      })}
    </select>
  </label>
);
export function download(name, obj) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(obj)], { type: "application/json" }),
  );
  a.download = name + ".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 20000);
}
const season = (y) => y - 1 + "–" + String(y).slice(-2);
export const kpis = (items) => (
  <div className="kpis">
    {items.map(([k, v, h]) => (
      <div key={k} title={h || k}>
        {k}
        <strong>{v}</strong>
      </div>
    ))}
  </div>
);
const tc = ["team", "Team"];
export function Chart({
  rows,
  keys,
  x = "team",
  stack = false,
  pick = null,
  scatter = false,
}: any) {
  const Frame: any = scatter ? ScatterChart : BarChart;
  return (
    <div className="effChart">
      <ResponsiveContainer width="100%" height="100%">
        <Frame data={rows} margin={{ left: 0, right: 20, top: 12, bottom: 12 }}>
          <CartesianGrid vertical={false} stroke="var(--line)" />
          <XAxis
            type={scatter ? "number" : "category"}
            dataKey={x}
            tick={{ fill: "var(--muted)", fontSize: 11 }}
            domain={scatter ? ["auto", "auto"] : undefined}
            angle={stack ? -65 : 0}
            height={stack ? 55 : 34}
            textAnchor={stack ? "end" : "middle"}
          />
          <YAxis
            tick={{ fill: "var(--muted)", fontSize: 11 }}
            width={54}
            dataKey={scatter ? keys[0] : undefined}
            domain={scatter ? ["auto", "auto"] : undefined}
          />
          <Tooltip
            cursor={{ fill: "var(--soft)" }}
            contentStyle={{
              background: "var(--card)",
              borderColor: "var(--line)",
            }}
            formatter={(v) => fmt(v, 3)}
          />
          <Legend />
          {scatter ? (
            <Scatter
              data={rows}
              name={keys[0]}
              fill="var(--teal)"
              fillOpacity={0.65}
            />
          ) : (
            keys.map((k, i) => (
              <Bar
                key={k}
                name={k}
                dataKey={k}
                stackId={stack ? "s" : undefined}
                fill={
                  ["var(--teal)", "var(--orange)", "#9489e9", "#6ca5ed"][i % 4]
                }
                isAnimationActive={false}
                onClick={(v) => pick?.(v.payload.team)}
                cursor={pick ? "pointer" : "default"}
              />
            ))
          )}
        </Frame>
      </ResponsiveContainer>
    </div>
  );
}
function CaseStudy({ live, team, base, Table }) {
  const [mode, M] = useState("Fixed volume"),
    [signal, S] = useState("three"),
    [result, R] = useState<any>(null),
    [error, E] = useState(false);
  useEffect(() => {
    E(false);
    R(null);
    const worker = new Worker(new URL("./eff.worker.ts", import.meta.url), {
      type: "module",
    });
    worker.onmessage = (e) => R(e.data);
    worker.onerror = () => E(true);
    worker.postMessage({
      live,
      team,
      t: base,
      signal,
      adaptive: mode === "Adaptive offense",
    });
    return () => worker.terminate();
  }, [team, signal, mode, live, base]);
  const columns = [
    ["name", "Scenario"],
    ["att", "3PA", num],
    ["pts", "PPG", num],
    title("off"),
    title("def"),
    title("margin"),
    ["wins", "Wins", num],
    ["po", "Playoffs", pct],
    ["conf", "Conference", pct],
    ["title", "Title", pct],
  ];
  return (
    <section>
      <small>HYPOTHETICAL · FULL SEASON TO {date(live.cut)}</small>
      <h2>{team} · Scoring sensitivity</h2>
      <p>
        Uses the full {season(2027)} snapshot for every team, independent of the
        historical filters. The selected offense mode applies to the shooting
        changes.
      </p>
      <div className="effFilters">
        {select("Offense mode", mode, M, ["Fixed volume", "Adaptive offense"])}
        {select("Sensitivity", signal, S, [
          ["three", "Three-point accuracy"],
          ["two", "Two-point accuracy"],
          ["ft", "Free throws"],
          ["attempts", "Three-point attempts"],
          ["mix", "Three-point attempt share"],
        ])}
      </div>
      {error ? (
        <p role="alert">Simulation failed. Change the scenario to retry.</p>
      ) : !result ? (
        <p role="status">Simulating season and playoff outcomes…</p>
      ) : (
        <>
          <p>
            In the fixed-volume test, five percentage points on threes changes
            scoring by {fmt(base.a * 0.15)} points per game. Attempt changes
            trade twos for threes. Adaptive offense estimates changes in shot
            mix, free throws, rebounds and turnovers from earlier team seasons,
            then balances the possession budget.
          </p>
          <Chart
            rows={result.sweep.map((x) => ({
              step: x.name,
              "PPG change": x.change,
            }))}
            keys={["PPG change"]}
            x="step"
          />
          <Table data={result.sweep} cols={columns} />
          <h2>Case study · {team}</h2>
          <p>
            Last four columns give the probability of losing a seven-game series
            with home court. A, B and C use 50,000 season paths. Other rows use
            10,000 browser paths and approximate tiebreaks. Compare the sweep
            with its zero row. Ratings show observed scoring adjusted only for
            the named intervention. Series odds use fixed game probabilities.
          </p>
          <Table
            data={result.rows}
            cols={[
              ...columns,
              ...result.contenders.map((t) => [t, "Lose vs " + t, pct]),
            ]}
          />
          <p>
            Neutral rows zero one fitted team contribution. The conference proxy
            swaps opponents by conference index. The volatility case rescales
            playoff logits using the historical regular-to-playoff margin
            spread. Effects interact and cannot be added or interpreted as
            causal.
          </p>
          <Chart
            rows={result.rows.slice(1).map((x) => ({
              scenario: x.name,
              "Title shift (pp)": 100 * (x.title - result.rows[0].title),
            }))}
            keys={["Title shift (pp)"]}
            x="scenario"
          />
          <button onClick={() => download(team + "-scenarios", result)}>
            <Download size={15} />
            Scenario JSON
          </button>
        </>
      )}
    </section>
  );
}
export default function Efficiency(props) {
  const { data: D, Table } = props;
  const snapshot = D.freshness?.shooting;
  const get = (key) => resource(key, snapshot?.revision);
  const [tab, T] = useState(0),
    [year, Y] = useState(2027),
    [team, F] = useState(() => {
      const saved = localStorage.getItem("baseline.shootingTeam");
      return D.teams.includes(saved) ? saved : "BOS";
    }),
    [conf, C] = useState("All"),
    [stage, S] = useState("25"),
    [home, H] = useState("All venues"),
    [phase, P] = useState("Regular season"),
    [start, A] = useState(""),
    [end, B] = useState(""),
    [model, M] = useState("B"),
    [state, set] = useState<any>(null),
    [err, E] = useState(false),
    [order, O] = useState("dep"),
    [legacy, L] = useState(location.hash === "#Shooting-Lab"),
    [threshold, Q] = useState("30");
  const teams = D.teams,
    allowed = teams.filter(
      (t, i) => conf === "All" || (conf === "East") === i < 15,
    );
  useEffect(() => {
    localStorage.setItem("baseline.shootingTeam", team);
  }, [team]);
  const options = teams
    .map((t, i) => [t, teamNames[i]])
    .sort((a, b) => a[1].localeCompare(b[1]));
  const pick = (t) => {
    if (!teams.includes(t)) return;
    if (!allowed.includes(t)) C("All");
    F(t);
  };
  const step = (delta) => {
    const pool = options.filter(([t]) => allowed.includes(t));
    const index = pool.findIndex(([t]) => t === team);
    pick(pool[(index + delta + pool.length) % pool.length][0]);
  };
  const changeYear = (v) => {
    Y(+v);
    A("");
    B("");
    if (+v === 2027) {
      S("25");
      P("Regular season");
    }
  };
  useEffect(() => {
    let active = true;
    set(null);
    E(false);
    Promise.all([
      get(year),
      get("players-" + year),
      get(year - 1),
      get(year - 2),
      get(year - 3),
      get("tracking"),
      get("live"),
      get(2027),
      get("validation"),
    ])
      .then(([a, b, c, d, e, tracking, live, now, validation]) => {
        if (active)
          set({
            a: games(a),
            snap: b,
            prior: [games(c), games(d), games(e)],
            tracking,
            live,
            now: games(now),
            validation,
          });
      })
      .catch(() => {
        if (active) E(true);
      });
    return () => {
      active = false;
    };
  }, [year, snapshot?.revision]);
  const base = useMemo(
    () =>
      state
        ? aggregate(state.now.filter((x) => x.team === team && !x.post))
        : null,
    [state, team],
  );
  if (!state)
    return (
      <section role="status">
        {err
          ? "Study unavailable. Reload to retry."
          : "Loading shooting and scoring data…"}
      </section>
    );
  const { a, snap, prior, tracking, live, validation } = state;
  const board =
    year === 2027 &&
    D.boards.find((b) => b[2] === live.cut && b[0] === "DraftKings via ESPN");
  const implied = (v: number) => (v > 0 ? 100 / (100 + v) : -v / (100 - v));
  const total =
    board &&
    Object.values<number>(board[3]).reduce((s, v) => s + implied(v), 0);
  const vegas =
    board &&
    Object.fromEntries(teams.map((t) => [t, implied(board[3][t]) / total]));
  const ref = snap[stage === "end" ? "60" : stage];
  const cut = stage === "end" || phase === "Playoffs" ? 99999999 : ref.cut;
  const regular = phase === "Regular season";
  const filter = (r, dates = true) =>
    r.post === +!regular &&
    (home === "All venues" || r.home === +(home === "Home")) &&
    (!dates ||
      ((!start || date(r.date) >= start) &&
        (!end || date(r.date) <= end) &&
        r.date <= cut));
  const rows = a.filter((r) => filter(r)),
    selected = rows.filter((r) => r.team === team);
  const all = league(rows, teams),
    list = all.filter((t) => allowed.includes(t.team)),
    z = all.find((t) => t.team === team),
    p = ref.teams.find((t) => t.team === team);
  const prev = prior.map((g) =>
    g.filter((r) => r.team === team && filter(r, false)),
  );
  const expected = (t) => {
    const q = ref.teams.find((x) => x.team === t.team);
    const xEfg = (q.x2 * t.a2 + 1.5 * q.x3 * t.a) / t.fa;
    return {
      two: q.x2,
      three: q.x3,
      ft: q.xf,
      fg: (q.x2 * t.a2 + q.x3 * t.a) / t.fa,
      efg: xEfg,
      ts: (2 * xEfg * t.fa + q.xf * t.ta) / (2 * (t.fa + 0.44 * t.ta)),
      o3: q.ox3,
      o2: q.ox2,
    };
  };
  const comparison = (keys) => {
    const previous = aggregate(prev[0]),
      past = aggregate(prev.flat()),
      avg = aggregate(rows),
      x = expected(z);
    return (
      <Table
        key={tab}
        data={keys.map((k) => {
          const out = ratios.includes(k) ? pct : num;
          return {
            metric: labels[k],
            definition: descriptions[k] || labels[k],
            current: out(z[k]),
            previous: out(previous[k]),
            past: out(past[k]),
            avg: out(avg[k]),
            rank: Number.isFinite(z[k])
              ? 1 + all.filter((r) => r[k] > z[k]).length
              : "—",
            expected: out(x[k]),
            delta: out(z[k] - x[k]),
          };
        })}
        cols={[
          ["metric", "Metric", (v, r) => <abbr title={r.definition}>{v}</abbr>],
          ["current", team],
          ["previous", "Previous"],
          ["past", "Prior 3 years"],
          ["avg", "League"],
          ["rank", "Rank ↓"],
          ["expected", "Expected"],
          ["delta", "Gap"],
        ]}
      />
    );
  };
  const context = (
    <p>
      Observed games use the date and venue filters. Prior columns use complete
      prior seasons at the selected venue and phase. League ranks sort high to
      low. Expectations and player contributions are frozen at {date(ref.cut)},
      using all venues. End-of-season and playoff views use the 60-game
      estimate. A dash means unavailable.
    </p>
  );
  return (
    <div className="study shots efficiency">
      {!legacy && (
        <div className="teamPicker">
          <button aria-label="Previous team" onClick={() => step(-1)}>
            <ChevronLeft size={20} />
          </button>
          {select("Team", team, pick, options)}
          <button aria-label="Next team" onClick={() => step(1)}>
            <ChevronRight size={20} />
          </button>
          <span>
            {options.length} teams ·{" "}
            {teams.indexOf(team) < 15 ? "Eastern" : "Western"} Conference
          </span>
        </div>
      )}
      <div className="studyTabs">
        {tabs.map((m, i) => (
          <button
            key={i}
            className={tab === i && !legacy ? "active" : ""}
            onClick={() => {
              L(false);
              T(i);
            }}
          >
            {m}
          </button>
        ))}
        <button onClick={() => L(!legacy)} className={legacy ? "active" : ""}>
          Shooting Lab · SL-1
        </button>
      </div>
      {legacy ? (
        <Shooting {...props} team={team} pick={pick} options={options} />
      ) : (
        <>
          <section className="controls">
            <div className="effFilters">
              {select(
                "Conference",
                conf,
                (c) => {
                  C(c);
                  if (
                    c !== "All" &&
                    teams.indexOf(team) < 15 !== (c === "East")
                  )
                    F(c === "East" ? "BOS" : "DEN");
                },
                ["All", "East", "West"],
              )}
              {select(
                "Season",
                year,
                changeYear,
                years.map((y) => [y, season(y)]),
              )}
              {select(
                "Checkpoint",
                stage,
                (v) => {
                  S(v);
                  if (v !== "end") P("Regular season");
                },
                year === 2027
                  ? [["25", "Latest · " + date(ref.cut)]]
                  : [
                      ["10", "10 games"],
                      ["25", "25 games"],
                      ["41", "41 games"],
                      ["60", "60 games"],
                      ["end", "Season end"],
                    ],
              )}
              {select(
                "Phase",
                phase,
                (v) => {
                  P(v);
                  if (v === "Playoffs") S("end");
                },
                year === 2027
                  ? ["Regular season"]
                  : ["Regular season", "Playoffs"],
              )}
              {select("Venue", home, H, ["All venues", "Home", "Away"])}
              <label>
                From
                <input
                  type="date"
                  value={start}
                  onChange={(e) => A(e.target.value)}
                />
              </label>
              <label>
                Through
                <input
                  type="date"
                  value={end}
                  onChange={(e) => B(e.target.value)}
                />
              </label>
              {select("Model version", model, M, [
                ["A", "A · Core performance"],
                ["B", "B · Shooting regression"],
                ["C", "C · Efficiency & variance"],
                ["Vegas", vegas ? "Vegas · DraftKings" : "Vegas · Unavailable"],
              ])}
              <button
                className="accent"
                onClick={() => {
                  changeYear(2027);
                  C("All");
                  H("All venues");
                  M("B");
                }}
              >
                Reset filters
              </button>
            </div>
            <p>
              {team} · {selected.length} games ·{" "}
              {selected.length
                ? date(selected[0].date) + " – " + date(selected.at(-1).date)
                : "No games in this range"}{" "}
              · {list.length} teams ·{" "}
              {model === "Vegas"
                ? vegas
                  ? "DraftKings title " + pct(vegas[team]) + " (no vig)"
                  : "No aligned market"
                : model +
                  " title " +
                  pct(
                    year === 2027
                      ? live[model].rows[team].title
                      : validation.teams.find(
                          (r) =>
                            r.year === year &&
                            r.team === team &&
                            r.stage == (stage === "end" ? 60 : stage),
                        )[model],
                  )}{" "}
              · Forecasts use full checkpoint data.
            </p>
            {year === 2027 && (
              <p>
                Shooting through {date(live.cut)}
                {snapshot &&
                  " · Published " +
                    snapshot.updated.slice(0, 16).replace("T", " ") +
                    " UTC"}
                {board &&
                  " · DraftKings via ESPN fetched " +
                    board[1].slice(0, 16).replace("T", " ") +
                    " UTC"}
              </p>
            )}
            {year === 2027 && D.last !== live.cut && (
              <p role="status">
                Shooting data is stale through {date(live.cut)}. The official
                forecast has newer games.
              </p>
            )}
            <details>
              <summary>Metric definitions and sample limits</summary>
              <p>
                Selected dates filter game observations. Forecasts, player
                models and league backtests use their labeled checkpoints.
                Tracking and scenarios have separate dated samples. All accuracy
                percentages use recorded attempts.
              </p>
              <dl>
                {Object.entries(descriptions).map(([k, text]) => (
                  <div key={k}>
                    <dt>{labels[k] || k.toUpperCase()}</dt>
                    <dd>{text}</dd>
                  </div>
                ))}
              </dl>
            </details>
          </section>
          {tab >= 8 ? (
            <Validation
              {...{
                tab,
                validation,
                vegas,
                Table,
                model,
                year,
                team,
                stage,
                live,
                allowed,
                teams,
                pick,
                base,
                CaseStudy,
              }}
            />
          ) : !z ? (
            <section>
              No qualifying games for {team}. Change the filters or reset to the
              latest snapshot.
            </section>
          ) : (
            <>
              {tab === 0 && (
                <>
                  <section className="lead">
                    <small>
                      {season(year)} · {team} · {z.gp} GAMES
                    </small>
                    <h2>How {team} scores</h2>
                    {kpis([
                      ["Effective FG", pct(z.efg), descriptions.efg],
                      ["True shooting", pct(z.ts), descriptions.ts],
                      ["Points / 100", num(z.off), descriptions.off],
                      ["Three-point dependency", num(z.dep), descriptions.dep],
                    ])}
                    <Chart
                      rows={list.map((x) => ({
                        team: x.team,
                        "Actual eFG %": x.efg * 100,
                        "Expected eFG %": expected(x).efg * 100,
                      }))}
                      keys={["Actual eFG %", "Expected eFG %"]}
                      pick={pick}
                    />
                    <button className="accent" onClick={() => T(8)}>
                      Compare A, B and C and run scenarios →
                    </button>
                  </section>
                  <section>
                    <h2>Team shooting</h2>
                    {context}
                    {comparison(
                      "fg two three ft fa a2 a ta efg ts pfa ppp off pace rate ftr ast ast3 volume".split(
                        " ",
                      ),
                    )}
                  </section>
                </>
              )}
              {tab === 1 && (
                <section>
                  <div className="row">
                    <h2>Where the points come from</h2>
                    {select("Sort by", order, O, [
                      ["dep", "Dependency"],
                      ["share", "Threes"],
                      ["share2", "Twos"],
                      ["shareF", "Free throws"],
                    ])}
                  </div>
                  <p>
                    Choose a bar to explore a team. Shares use points accounted
                    for by recorded makes. {team} has a {z.unmatched} point
                    discrepancy with official totals. An asterisk marks a share
                    at least 1.5 standard deviations above the league mean.
                  </p>
                  <Chart
                    stack
                    keys={["Twos", "Threes", "Free throws"]}
                    rows={[...list]
                      .sort((a, b) => b[order] - a[order])
                      .map((r) => ({
                        team: r.team,
                        Twos: 100 * r.share2,
                        Threes: 100 * r.share,
                        "Free throws": 100 * r.shareF,
                      }))}
                    pick={pick}
                  />
                  <Table
                    select={pick}
                    data={[...list].sort((a, b) => b[order] - a[order])}
                    cols={[
                      tc,
                      title("dep"),
                      ...["share2", "share", "shareF"].map((k, i) => [
                        k,
                        ["Twos", "Threes", "Free throws"][i],
                        (v) =>
                          pct(v) +
                          (v >
                          mean(all.map((x) => x[k])) +
                            1.5 * stats(all.map((x) => x[k])).sd
                            ? " *"
                            : ""),
                      ]),
                      ["unmatched", "Unmatched pts"],
                    ]}
                  />
                  <h2>Overlapping scoring categories</h2>
                  <p>
                    Percent of points in games with coverage. These shares
                    overlap and should not be added.
                  </p>
                  <Table
                    select={pick}
                    data={list}
                    cols={[
                      tc,
                      ...[
                        "paint",
                        "midpts",
                        "fast",
                        "second",
                        "offTO",
                        "bench",
                      ].map((k) => title(k)),
                    ]}
                  />
                </section>
              )}
              {tab === 2 && (
                <>
                  <section>
                    <h2>Expected shooting · {team}</h2>
                    {kpis([
                      ["Expected eFG", pct(expected(z).efg), descriptions.xEfg],
                      [
                        "eFG above expected",
                        fmt(100 * (z.efg - expected(z).efg)) + " pp",
                      ],
                      ["Expected TS", pct(expected(z).ts), descriptions.xTs],
                      [
                        "TS above expected",
                        fmt(100 * (z.ts - expected(z).ts)) + " pp",
                      ],
                    ])}
                    {context}
                    {comparison(["two", "three", "ft", "efg", "ts"])}
                    <p>
                      At observed volume, the expected scoring difference is{" "}
                      {fmt((expected(z).ts - z.ts) * 2 * (z.fa + 0.44 * z.ta))}{" "}
                      PPG. Expected percentages use player attempts, three prior
                      seasons and fitted development and role adjustments. This
                      is a diagnostic, not a guarantee of regression.
                    </p>
                  </section>
                  <CaseStudy {...{ Table, team, base, live }} />
                </>
              )}
              {tab === 3 && (
                <>
                  <section>
                    <h2>Shot selection and conversion</h2>
                    <p>
                      {z.coverage} of {z.gp} team games match play-by-play
                      totals. Location estimates use earlier seasons’ zone
                      conversions. Catch-and-shoot labels and defender distances
                      are unavailable for this full cohort.
                    </p>
                    {comparison([
                      "location",
                      "efg",
                      "corner",
                      "above",
                      "pull",
                      "dist",
                      "ast",
                      "ast3",
                      "rim",
                    ])}
                  </section>
                  <section>
                    <h2>Defender tracking · 2014–15 only</h2>
                    <p>
                      Separate league sample of threes from 21–30 feet. Trained
                      on {tracking.train.toLocaleString()} shots before February
                      1, tested on {tracking.n.toLocaleString()} later attempts.
                      Brier {score(tracking.brier)} vs{" "}
                      {score(tracking.baseline)} at the training mean. Quality
                      holds shooter ability at league average.
                    </p>
                    <Table
                      data={tracking.rows}
                      cols={[
                        ["open", "Defender"],
                        ["attempts", "Attempts"],
                        ["space", "Space (ft)", num],
                        ["clock", "Clock (s)", num],
                        ["distance", "Shot (ft)", num],
                        ["quality", "Quality", pct],
                        ["expected", "With shooter", pct],
                        ["actual", "Actual", pct],
                      ]}
                    />
                  </section>
                </>
              )}
              {tab === 4 && (
                <>
                  <section>
                    <h2>Three-point dependency · {num(z.dep)} / 100</h2>
                    <p>
                      {descriptions.dep} The half-court proxy is shown
                      separately because possession timing is incomplete. No
                      automatic title penalty applies.
                    </p>
                    <Table
                      data={components.map((k) => ({
                        name: labels[k],
                        val: (ratios.includes(k)
                          ? pct
                          : k === "hhi"
                            ? score
                            : num)(z[k]),
                        rank: z["rank" + k],
                        detail: descriptions[k],
                      }))}
                      cols={[
                        ["name", "Indicator"],
                        ["val", "Observed"],
                        ["rank", "Dependency percentile", num],
                        ["detail", "Definition"],
                      ]}
                    />
                    <Table
                      data={list}
                      select={pick}
                      cols={[
                        tc,
                        ...[
                          "dep",
                          "rate",
                          "share",
                          "volume",
                          "half",
                          "top",
                          "hhi",
                          "two",
                          "ftr",
                          "bad",
                        ].map((k) => title(k)),
                      ]}
                    />
                  </section>
                  <Cold
                    {...{
                      rows,
                      selected,
                      list,
                      ref,
                      team,
                      p,
                      Table,
                      threshold,
                      Q,
                      pick,
                    }}
                  />
                </>
              )}
              {tab === 5 && (
                <Volatility {...{ rows, selected, list, z, Table }} />
              )}
              {tab === 6 && (
                <section>
                  <h2>Defensive sustainability · {team}</h2>
                  {context}
                  {kpis([
                    ["Opponent 3P%", pct(z.o3)],
                    ["Shooter expectation", pct(p.ox3)],
                    ["Location xEFG", pct(z.oLoc), descriptions.oLoc],
                    ["Actual opponent eFG", pct(z.oEfg)],
                  ])}
                  <p>
                    Allowing fewer rim attempts or less valuable shot locations
                    is distinct from opponents shooting below expectation. Box
                    scores cannot identify pressure, scheme or luck separately.
                  </p>
                  {comparison([
                    "o3",
                    "oRate",
                    "o2",
                    "oEfg",
                    "oFtr",
                    "rim",
                    "rimRate",
                    "dr",
                    "forced",
                    "oLoc",
                    "def",
                  ])}
                  <Table
                    data={list.map((r) => ({
                      ...r,
                      expect: ref.teams.find((q) => q.team === r.team).ox3,
                    }))}
                    select={pick}
                    cols={[
                      tc,
                      title("o3"),
                      ["expect", "Expected 3P%", pct],
                      title("oLoc"),
                      title("oEfg"),
                      title("def"),
                    ]}
                  />
                </section>
              )}
              {tab === 7 && <Players {...{ team, ref, Table }} />}
              <button
                className="sub"
                onClick={() =>
                  download("shooting-" + year + "-" + team, {
                    season: year,
                    checkpoint: ref.cut,
                    observed: list,
                    selected: team,
                    estimated: p,
                    players: unpack(ref.players).filter((r) => r.team === team),
                  })
                }
              >
                <Download size={15} /> Export JSON
              </button>
            </>
          )}
        </>
      )}
    </div>
  );
}
function Cold({
  rows,
  selected,
  list,
  ref,
  team,
  p,
  Table,
  threshold,
  Q,
  pick,
}) {
  const tests = [
    ["25", "Below 25%"],
    ["30", "Below 30%"],
    ["33", "Below 33%"],
    ["exp", "Below expected"],
    ["five", "5 pp below"],
    ["ten", "10 pp below"],
  ];
  const match = (s, key, exp) =>
    s.filter((x) =>
      key === "exp"
        ? x.three < exp
        : key === "five"
          ? x.three <= exp - 0.05
          : key === "ten"
            ? x.three <= exp - 0.1
            : x.three < +key / 100,
    );
  const pack = (a, name) => {
    const z = aggregate(a);
    return {
      ...z,
      team: name,
      record: z.gp ? z.wins + "–" + (z.gp - z.wins) : "—",
    };
  };
  const data = tests.map(([id, l]) => pack(match(selected, id, p.x3), l));
  const bins = [0, 0.25, 0.3, 0.33, 0.4, 1.01];
  const exclusive = bins.slice(1).map((v, i) =>
    pack(
      selected.filter((g) => g.three >= bins[i] && g.three < v),
      num(bins[i] * 100) + (i === 4 ? "%+" : " to <" + num(v * 100) + "%"),
    ),
  );
  const ranked = list
    .map((t) =>
      pack(
        match(
          rows.filter((r) => r.team === t.team),
          threshold,
          ref.teams.find((z) => z.team === t.team).x3,
        ),
        t.team,
      ),
    )
    .sort((a, b) => (b.win ?? -1) - (a.win ?? -1) || b.gp - a.gp);
  const cols = [
    ["team", "Group"],
    ["gp", "Games"],
    ["record", "W–L"],
    ["win", "Win %", pct],
    ...["margin", "off", "def", "two", "ftr", "orb", "tov", "paint"].map((k) =>
      title(k),
    ),
  ];
  return (
    <section>
      <h2>Can They Win When the Threes Aren't Falling?</h2>
      <p>
        {team} · Cumulative thresholds overlap. Expected rates are fixed at the
        selected checkpoint. These results describe outcomes and cannot
        establish causation.
      </p>
      <Table data={data} cols={cols} />
      <h2>Non-overlapping bands</h2>
      <Table data={exclusive} cols={cols} />
      <div className="effFilters">
        {select("Cold-game threshold", threshold, Q, tests)}
      </div>
      <p>
        Sorted by win percentage. Read game counts alongside the rankings.
        Missing bars indicate no qualifying games or no wins.
      </p>
      <Chart
        pick={pick}
        rows={ranked.map((x) => ({
          team: x.team,
          "Win %": x.gp ? 100 * x.win : null,
        }))}
        keys={["Win %"]}
      />
      <Table select={pick} data={ranked} cols={cols} />
    </section>
  );
}
function Volatility({ rows, selected, list, z, Table }) {
  const center = mean(rows.map((x) => x.off));
  const adjusted = selected.map((x) => {
    const other = rows.filter((g) => g.opp === x.opp && g.date !== x.date);
    const venue = rows.filter((g) => g.home === x.home);
    return (
      x.off -
      (other.length ? mean(other.map((r) => r.off)) - center : 0) -
      (mean(venue.map((r) => r.off)) - center)
    );
  });
  const keys = ["pts", "off", "efg", "ts", "two", "three", "a", "ta", "margin"];
  const values = keys.map((k) => ({
    name: labels[k].replace(" / game", ""),
    ...stats(selected.map((r) => r[k] * (ratios.includes(k) ? 100 : 1))),
  }));
  values.push({ name: "Adjusted rating", ...stats(adjusted) });
  const bin = Math.sqrt(
    z.three *
      (1 - z.three) *
      mean(selected.filter((x) => x.a > 0).map((x) => 1 / x.a)),
  );
  const v = values[1];
  return (
    <section>
      <h2>Offensive volatility</h2>
      {kpis([
        ["Floor", num(v.p10), "10th percentile of offensive rating"],
        ["Ceiling", num(v.p90), "90th percentile of offensive rating"],
        ["Consistency · MAD", num(v.mad), descriptions.mad],
        ["Downside", num(v.med - v.p10), "Median minus 10th percentile rating"],
      ])}
      <p>
        {z.gp} games. Efficiency rates use percentage points. Adjusted rating
        removes the mean venue effect and other teams’ performance against each
        opponent within the selected games. Pace is normalized to 100
        possessions.
      </p>
      <Table
        data={values}
        cols={[
          ["name", "Metric"],
          ...["sd", "iqr", "mad", "p10", "p25", "med", "p75", "p90"].map(
            (k) => [
              k,
              k.toUpperCase(),
              num,
              descriptions[k] || "Game percentile or median",
            ],
          ),
        ]}
      />
      <p>
        Three-point SD {fmt(values[5].sd)} pp · Binomial reference{" "}
        {fmt(bin * 100)} pp · Excess SD{" "}
        {fmt(Math.sqrt(Math.max(0, values[5].sd ** 2 - 10000 * bin ** 2)))} pp.
        Excess is the square root of positive excess variance. Short samples
        cannot establish persistent inconsistency.
      </p>
      <h2>Offensive floor versus ceiling</h2>
      <Chart
        rows={list.map((t) => {
          const a = stats(
            rows.filter((r) => r.team === t.team).map((r) => r.off),
          );
          return { team: t.team, Floor: a.p10, Ceiling: a.p90 };
        })}
        keys={["Floor", "Ceiling"]}
      />
    </section>
  );
}
function Players({ team, ref, Table }) {
  const players = unpack(ref.players)
    .filter((x) => x.team === team)
    .sort((a, b) => b.a3 - a.a3)
    .map((r) => {
      const fa = r.a2 + r.a3,
        den = 2 * (fa + 0.44 * r.af);
      const z = {
        ...r,
        efg: (r.m2 + 1.5 * r.m3) / fa,
        ts: (2 * r.m2 + 3 * r.m3 + r.mf) / den,
        xEfg: (r.x2 + 1.5 * r.x3) / fa,
        xTs: (2 * r.x2 + 3 * r.x3 + r.xf) / den,
        delta:
          (2 * (r.x2 - r.m2) + 3 * (r.x3 - r.m3) + r.xf - r.mf) /
          ref.teams.find((t) => t.team === team).gp,
      };
      for (const k of ["2", "3", "f"]) {
        z["actual" + k] = r["m" + k] / r["a" + k];
        z["interval" + k] =
          pct(Math.max(0, r["p" + k] - 1.96 * r["se" + k])) +
          " – " +
          pct(Math.min(1, r["p" + k] + 1.96 * r["se" + k]));
      }
      const se = Math.hypot(2 * r.a2 * r.se2, 3 * r.a3 * r.se3);
      z.efgBand = pct((1.96 * se) / (2 * fa));
      z.tsBand = pct((1.96 * Math.hypot(se, r.af * r.sef)) / den);
      return z;
    });
  return (
    <section>
      <h2>{team} · Player contributions</h2>
      <p>
        Player estimates cover all regular-season games through {date(ref.cut)}.
        Models use prior attempts, current minutes, age, recent availability,
        role and team changes. A missed game does not establish an injury.
        Intervals approximate sampling uncertainty and exclude role and model
        uncertainty.
      </p>
      <Table
        data={players}
        cols={[
          ["name", "Player"],
          ["mins", "Minutes"],
          ["age", "Season age"],
          ["exp", "Prior seasons (3y)"],
          [
            "usage",
            "Usage proxy",
            num,
            "Shot and turnover events per 48 minutes with a ten-minute stabilizer",
          ],
          title("efg"),
          title("xEfg"),
          ["efgBand", "eFG ±95%"],
          title("ts"),
          title("xTs"),
          ["tsBand", "TS ±95%"],
          [
            "delta",
            "Δ PPG",
            (x) => fmt(x),
            "Expected points minus recorded makes, per team game",
          ],
        ]}
      />
      {["3", "2", "f"].map((k, i) => (
        <div key={k}>
          <h2>
            {["Three-point shooting", "Two-point shooting", "Free throws"][i]}
          </h2>
          <Table
            data={players}
            cols={[
              ["name", "Player"],
              ["hist" + k, "Prior attempts"],
              ["old" + k, "Prior 3y", pct],
              ["a" + k, "Attempts"],
              ["actual" + k, "Actual", pct],
              ["p" + k, "Expected", pct],
              ["interval" + k, "Approx. 95% range"],
            ]}
          />
        </div>
      ))}
    </section>
  );
}
