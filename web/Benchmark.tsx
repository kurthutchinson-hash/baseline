import React, { useState, useEffect } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
  ReferenceLine,
} from "recharts";
import { Download } from "lucide-react";
const pc = (x) => (x == null ? "—" : (100 * x).toFixed(1) + "%"),
  num = (x, d = 4) => (x == null ? "—" : Number(x).toFixed(d));
const season = (y) => y - 1 + "–" + String(y).slice(-2);
const label = (k) =>
  ({ pre: "Preseason", end: "Season end", playoffs: "Playoffs" })[k] ||
  (!k
    ? "—"
    : k.startsWith("%")
      ? ((100 * +k.slice(1)) / 82).toFixed(1) + "%"
      : k + " games");
const names = {
  D: "Baseline",
  A: "Win rate",
  B: "Net rating",
  C: "Adjusted efficiency",
  E: "Without shooting",
  F: "Without absences",
  G: "Without coach",
  H: "Without playoff history",
  I: "Vegas",
  J: "50/50 hybrid",
  P: "Vegas · power",
};
const metrics = {
  brier: "Brier score",
  loss: "Log loss",
  top1: "Top one",
  top3: "Top three",
  top5: "Top five",
  rank: "Champion rank",
  prob: "Champion probability",
  mrr: "Reciprocal rank",
  ece: "Calibration error",
};
const tabs = [
  "Accuracy",
  "Season explorer",
  "Calibration",
  "Features",
  "Disagreements",
  "Data quality",
  "Live scorecard",
  "Dated odds",
];
function Grid({ heads, rows }) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            {heads.map((v, i) => (
              <th key={i}>{v}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((v, j) => (
                <td key={j}>{v ?? "—"}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
function Chart({ data, lines, x = "stage", numeric = false }) {
  return (
    <div style={{ height: 340 }}>
      <ResponsiveContainer>
        <LineChart
          data={data}
          margin={{ left: 0, right: 30, top: 20, bottom: 5 }}
        >
          <CartesianGrid stroke="var(--line)" strokeDasharray="4 4" />
          <XAxis
            dataKey={x}
            type={numeric ? "number" : "category"}
            domain={numeric ? [0, 1] : undefined}
            tick={{ fontSize: 11, fill: "var(--muted)" }}
          />
          <YAxis
            domain={numeric ? [0, 1] : ["auto", "auto"]}
            width={52}
            tick={{ fontSize: 11, fill: "var(--muted)" }}
          />
          <Tooltip
            contentStyle={{
              background: "var(--card)",
              borderColor: "var(--line)",
            }}
            formatter={(v) => num(v)}
          />
          <Legend />
          {numeric && (
            <ReferenceLine
              segment={[
                { x: 0, y: 0 },
                { x: 1, y: 1 },
              ]}
              stroke="var(--muted)"
              strokeDasharray="4 5"
            />
          )}
          {lines.map((l, i) => (
            <Line
              key={l}
              type="linear"
              dataKey={l}
              stroke={["var(--teal)", "var(--orange)", "#9c94fa", "#5f9ee9"][i]}
              strokeWidth={2.5}
              dot={{ r: 4 }}
              isAnimationActive={false}
              connectNulls={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
function DatedOdds({ d }) {
  const rows = d.dated || [];
  const [date, pick] = useState(rows.at(-1)?.date);
  const x = rows.find((r) => r.date === date);
  if (!x) return <p>No complete dated odds available.</p>;
  const groups = Array.from(new Set<number>(rows.map((r) => r.year))).map((y) =>
    rows.filter((r) => r.year === y),
  );
  const series = groups.find((g) => g[0].year === x.year);
  const mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
  const score = (m, k) =>
    num(mean(groups.map((g) => mean(g.map((r) => r.models[m][k])))));
  const csv = () => {
    const lines = [
      [
        "run",
        "season_end",
        "board_date",
        "games_through",
        "team",
        "gp",
        "champion",
        "american",
        "baseline",
        "market",
        "power",
        "hybrid",
        "source",
      ],
    ];
    for (const r of rows)
      d.teams.forEach((t, i) =>
        lines.push([
          d.id,
          r.year,
          r.date,
          r.cut,
          t,
          r.gp[i],
          Number(r.winner === i),
          r.prices[i],
          ...["D", "I", "P", "J"].map((m) => r.models[m].p[i]),
          r.url,
        ]),
      );
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob(
        [
          lines
            .map((line) =>
              line
                .map((v) => '"' + String(v).replaceAll('"', '""') + '"')
                .join(","),
            )
            .join("\r\n"),
        ],
        { type: "text/csv" },
      ),
    );
    a.download = "baseline-dated-odds.csv";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 30000);
  };
  const { D, I, J } = x.models;
  return (
    <>
      <section>
        <h2>
          Exploratory comparison · {rows.length} dates across {groups.length}{" "}
          seasons
        </h2>
        <p>
          These 30-team boards have no capture time. Baseline uses games through
          the previous calendar day. The market may reflect later news or
          results. All dates are excluded from the primary study.
        </p>
        <p>
          Each season counts equally after averaging its dates. Repeated
          forecasts share a champion, so these scores cannot establish an edge.
          Lower Brier and log loss are better.
        </p>
        <Grid
          heads={["Forecast", "Brier", "Log loss", "Champion ranked first"]}
          rows={["D", "I", "P", "J"].map((m) => [
            names[m],
            score(m, "brier"),
            score(m, "loss"),
            pc(+score(m, "top1")),
          ])}
        />
        <button onClick={csv}>
          <Download size={14} /> Download dated CSV
        </button>
      </section>
      <section>
        <h2>
          {season(x.year)} · {d.teams[x.winner]} championship probability
        </h2>
        <label>
          Board date{" "}
          <select value={date} onChange={(e) => pick(e.target.value)}>
            {groups.map((g) => (
              <optgroup key={g[0].year} label={season(g[0].year)}>
                {g.map((r) => (
                  <option key={r.date}>{r.date}</option>
                ))}
              </optgroup>
            ))}
          </select>
        </label>
        <p>
          Games through {x.cut} · {x.games} league games ·{" "}
          <a href={x.url} target="_blank" rel="noreferrer">
            {x.book}
          </a>
        </p>
        <Chart
          data={series.map((r) => ({
            stage: r.date.slice(5),
            "Baseline %": 100 * r.models.D.prob,
            "Market %": 100 * r.models.I.prob,
          }))}
          lines={["Baseline %", "Market %"]}
        />
        <Grid
          heads={[
            "Selected date",
            "Favorite",
            "Champion probability",
            "Champion rank",
            "Brier",
            "Log loss",
          ]}
          rows={["D", "I", "P", "J"].map((m) => {
            const v = x.models[m];
            return [
              names[m],
              v.fav.join(", "),
              pc(v.prob),
              v.rank,
              num(v.brier),
              num(v.loss),
            ];
          })}
        />
      </section>
      <section>
        <h2>All teams · {x.date}</h2>
        <p>
          Sorted by Baseline probability. Gap is Baseline minus the proportional
          no-vig market in percentage points.
        </p>
        <Grid
          heads={[
            "Team",
            "GP",
            "American",
            "Baseline",
            "Market",
            "Gap (pp)",
            "50/50",
          ]}
          rows={d.teams
            .map((t, i) => i)
            .sort((a, b) => D.p[b] - D.p[a])
            .map((i) => [
              d.teams[i],
              x.gp[i],
              (x.prices[i] > 0 ? "+" : "") + x.prices[i],
              pc(D.p[i]),
              pc(I.p[i]),
              num(100 * (D.p[i] - I.p[i]), 2),
              pc(J.p[i]),
            ])}
        />
      </section>
    </>
  );
}
export default function Benchmark() {
  const [d, set] = useState<any>(null),
    [tab, T] = useState(0),
    [year, Y] = useState(2026),
    [metric, M] = useState("brier"),
    [stage, S] = useState("25"),
    [variant, V] = useState("D"),
    [threshold, H] = useState(5),
    [source, B] = useState("Pre"),
    [progress, F] = useState(false);
  useEffect(() => {
    fetch("/api/benchmark")
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then(set)
      .catch(() => set(false));
  }, []);
  if (!d)
    return (
      <section role="status">
        {d === false
          ? "The study is unavailable. Reload to retry."
          : "Loading historical results…"}
      </section>
    );
  const stats = d.overall,
    c = stats.coverage,
    p = d.panels,
    keys = d.order.map((k) => (progress && Number(k) ? "%" + k : k));
  const fmt = ["top1", "top3", "top5", "prob", "ece"].includes(metric)
    ? pc
    : (x) => num(x);
  const best = (key) =>
    d.order
      .slice(1, 5)
      .filter((k) => p[k].stats[key])
      .sort((a, b) => p[a].stats[key].brier - p[b].stats[key].brier)[0];
  const years = d.actual,
    o = years.find((x) => x.year === year),
    rows = d.rows.filter((x) => x.year === year && keys.includes(x.stage));
  const obs = rows.find((r) => r.stage === stage) ?? rows[0];
  const select = (
    <select
      aria-label="Study checkpoint"
      value={stage}
      onChange={(e) => {
        S(e.target.value);
        V("D");
      }}
    >
      {keys.map((k) => (
        <option key={k} value={k}>
          {label(k)}
        </option>
      ))}
    </select>
  );
  const sc = p[stage],
    entry = sc.stats[variant] || sc.stats.D;
  const diff = (a) =>
    a ? num(a[0]) + " [" + num(a[1]) + ", " + num(a[2]) + "]" : "—";
  const discovery = (v) =>
    [1, 3, 5].map((n) =>
      label(rows.find((r) => r.models[v]?.rank <= n)?.stage),
    );
  const pair = d.signals.filter(
    (s) =>
      s.source === source && Math.abs(s.baseline - s.market) >= threshold / 100,
  );
  return (
    <div className="study">
      <div className="row">
        <small>Reconstructed · 2006–07 to 2025–26 · {d.version}</small>
        <div className="filters">
          <a href="/api/benchmark.csv" download>
            <Download size={14} /> CSV
          </a>
          <a href="/api/benchmark" download="benchmark.json">
            JSON
          </a>
        </div>
      </div>
      <section className="lead">
        <small>Primary study · 10, 25, 41 and 60 games</small>
        <h2>{stats.verdict}</h2>
        <p>
          {c.available} of 80 checkpoints have verified, aligned full boards.{" "}
          {c.available === 0
            ? "The historical odds cannot establish a winner. Preseason prices and date-only observations are shown separately."
            : "Only qualifying matched dates enter the comparison."}
        </p>
        <div className="kpis">
          {[
            ["Baseline top one", pc(stats.base[0])],
            ["Baseline Brier", num(stats.base[1])],
            ["Baseline log loss", num(stats.base[2])],
            ["Vegas coverage", pc(c.pct)],
          ].map(([k, v]) => (
            <div key={k}>
              {k}
              <strong>{v}</strong>
            </div>
          ))}
        </div>
        <p>
          Baseline’s lowest primary Brier came at {label(best("D"))}.
          {best("I")
            ? " Vegas peaked at " + label(best("I")) + "."
            : " No qualifying midseason Vegas scores."}{" "}
          Scores average checkpoints within 20 seasons. Lower Brier and log loss
          are better.
        </p>
        {c.available > 0 && (
          <Grid
            heads={["Matched set", "Top one", "Brier", "Log loss"]}
            rows={["matched", "market"].map((k) => [
              k === "market" ? "Vegas" : "Baseline",
              pc(stats[k].top1),
              num(stats[k].brier),
              num(stats[k].loss),
            ])}
          />
        )}
      </section>
      <div className="studyTabs">
        {tabs.map((s, i) => (
          <button
            className={tab === i ? "active" : ""}
            key={i}
            onClick={() => T(i)}
          >
            {s}
          </button>
        ))}
      </div>
      {tab < 4 && (
        <p>
          <label>
            <input
              type="checkbox"
              checked={progress}
              onChange={() => {
                S(progress ? "25" : "%25");
                F(!progress);
                V("D");
              }}
            />{" "}
            Use scheduled season percentages instead of game counts
          </label>
        </p>
      )}
      {tab === 7 && <DatedOdds d={d} />}
      {tab === 0 && (
        <>
          <section>
            <div className="row">
              <h2>Accuracy by season progress</h2>
              <select
                aria-label="Accuracy metric"
                value={metric}
                onChange={(e) => M(e.target.value)}
              >
                {Object.entries(metrics).map(([k, l]) => (
                  <option key={k} value={k}>
                    {l}
                  </option>
                ))}
              </select>
            </div>
            <Chart
              data={keys.map((k) => ({
                stage: label(k),
                Baseline: p[k].stats.D[metric],
                Vegas: p[k].stats.I?.[metric],
                Hybrid: p[k].stats.J?.[metric],
              }))}
              lines={["Baseline", "Vegas", "Hybrid"]}
            />
            <p>
              Vegas and hybrid points use available observations only. Preseason
              covers opening prices. Playoffs include one documented field.
              Missing values stay blank. The chart uses proportions for rates.
            </p>
            <Grid
              heads={[
                "Checkpoint",
                "Baseline",
                "95% interval",
                "Vegas",
                "Vegas interval",
                "Hybrid",
                "Boards",
              ]}
              rows={keys.map((k) => {
                const a = p[k].stats;
                return [
                  label(k),
                  fmt(a.D[metric]),
                  a.D.ci[metric]?.map(fmt).join(" – "),
                  fmt(a.I?.[metric]),
                  a.I?.ci[metric]?.map(fmt).join(" – "),
                  fmt(a.J?.[metric]),
                  a.I?.n ?? 0,
                ];
              })}
            />
          </section>
          <section>
            <div className="row">
              <h2>Checkpoint metrics</h2>
              {select}
            </div>
            <Grid
              heads={[
                "Model",
                "Seasons",
                "Top 1",
                "Top 3",
                "Top 5",
                "Mean rank",
                "Median",
                "Champion P",
                "Brier",
                "Log loss",
                "MRR",
                "ECE",
              ]}
              rows={Object.keys(names)
                .filter((k) => sc.stats[k])
                .map((k) => {
                  let a = sc.stats[k];
                  return [
                    names[k],
                    a.n,
                    pc(a.top1),
                    pc(a.top3),
                    pc(a.top5),
                    num(a.rank, 2),
                    a.median,
                    pc(a.prob),
                    num(a.brier),
                    num(a.loss),
                    num(a.mrr),
                    pc(a.ece),
                  ];
                })}
            />
            <p>
              {sc.comparison.verdict} · Paired Brier difference{" "}
              {diff(sc.comparison.brier)} · Log loss {diff(sc.comparison.loss)}{" "}
              · Exact favorite test p {num(sc.comparison.favoriteP)}.
            </p>
            <p>
              Intervals resample whole seasons 10,000 times. Fractional credit
              splits ties. A 50/50 hybrid is experimental. The sample contains
              only 20 champions.
            </p>
          </section>
        </>
      )}
      {tab === 1 && (
        <>
          <section>
            <div className="row">
              <h2>Historical season</h2>
              <select
                aria-label="Season"
                value={year}
                onChange={(e) => Y(+e.target.value)}
              >
                {years.map((x) => (
                  <option key={x.year} value={x.year}>
                    {season(x.year)}
                  </option>
                ))}
              </select>
            </div>
            <h2>{o.champion} won the title</h2>
            <p>Conference champions · {o.finals.join(" and ")}</p>
            <Grid
              heads={[
                "Checkpoint",
                "Cutoff",
                "Games",
                "Baseline pick",
                "Champion P",
                "Rank",
                "Vegas pick",
                "Champion P",
                "Rank",
              ]}
              rows={rows.map((r) => {
                const a = r.models.D,
                  b = r.models.I;
                return [
                  label(r.stage),
                  r.cut,
                  r.games,
                  a.fav.join("/"),
                  pc(a.prob),
                  a.rank,
                  b?.fav.join("/"),
                  pc(b?.prob),
                  b?.rank,
                ];
              })}
            />
          </section>
          <section>
            <h2>Champion discovery · first observed</h2>
            <Grid
              heads={["Model", "Top one", "Top three", "Top five"]}
              rows={[
                ["Baseline", ...discovery("D")],
                ["Vegas", ...discovery("I")],
              ]}
            />
            <p>
              {o.complete
                ? "Complete market timeline."
                : "Incomplete market timeline. The first observed appearance cannot establish who was earlier."}
            </p>
          </section>
          <section>
            <div className="row">
              <h2>All 30 teams</h2>
              {select}
            </div>
            <Grid
              heads={["Team", "Played", "Baseline", "Vegas", "Gap (pp)"]}
              rows={d.teams
                .map((t, i) => [
                  t,
                  obs.gp[i],
                  pc(obs.models.D.p[i]),
                  pc(obs.models.I?.p[i]),
                  obs.models.I
                    ? num(100 * (obs.models.D.p[i] - obs.models.I.p[i]), 2)
                    : "—",
                ])
                .sort((a, b) => Math.abs(+b[4]) - Math.abs(+a[4]))}
            />
          </section>
        </>
      )}
      {tab === 2 && (
        <section>
          <div className="row">
            <h2>Reliability diagram</h2>
            {select}
            <select
              aria-label="Calibration model"
              value={variant}
              onChange={(e) => V(e.target.value)}
            >
              {Object.keys(names)
                .filter((k) => sc.stats[k])
                .map((k) => (
                  <option value={k} key={k}>
                    {names[k]}
                  </option>
                ))}
            </select>
          </div>
          <p>
            Predicted probability → · Observed rate ↑ · ECE {pc(entry.ece)} ·
            Brier {num(entry.brier)} · Log loss {num(entry.loss)}
          </p>
          <Chart data={entry.bins} x="p" numeric lines={["observed"]} />
          <Grid
            heads={["Mean probability", "Observed", "Teams", "Champions"]}
            rows={entry.bins.map((a) => [pc(a.p), pc(a.observed), a.n, a.wins])}
          />
        </section>
      )}
      {tab === 3 && (
        <section>
          <div className="row">
            <h2>Feature contributions</h2>
            {select}
          </div>
          <p>
            Full model minus each alternative. Negative scores favor the full
            model. Brackets show paired 95% intervals across seasons. These are
            exploratory comparisons.
          </p>
          <Grid
            heads={["Alternative", "Δ Brier", "Δ Log loss", "Δ Champion rank"]}
            rows={Object.keys(sc.contributions).map((k) => {
              const a = sc.contributions[k];
              return [names[k], diff(a.brier), diff(a.loss), diff(a.rank)];
            })}
          />
          <p>
            Ratings, coach records, recent absences and shooting corrections are
            reconstructed at each cutoff. A missing feature can help at one
            checkpoint and hurt at another. No single-season outcome establishes
            causation.
          </p>
          {d.environments?.some((x) => x.stage === stage) && (
            <>
              <h2>League conditions</h2>
              <p>
                Seasons split at the observed median pace and three-point
                attempts per team game. These descriptive groups can also
                reflect changes between eras.
              </p>
              <Grid
                heads={[
                  "Measure",
                  "Group",
                  "Seasons",
                  "Brier",
                  "95% interval",
                  "Log loss",
                ]}
                rows={d.environments
                  .filter((x) => x.stage === stage)
                  .map((x) => [
                    x.feature === "att" ? "Three-point attempts" : "Pace",
                    (x.high ? "≥ " : "< ") + num(x.split, 2),
                    x.n,
                    num(x.brier),
                    x.ci.map((v) => num(v)).join(" – "),
                    num(x.loss),
                  ])}
              />
            </>
          )}
        </section>
      )}
      {tab === 4 && (
        <section>
          <div className="row">
            <h2>Market disagreements</h2>
            <select
              aria-label="Disagreement sample"
              value={source}
              onChange={(e) => B(e.target.value)}
            >
              {Object.keys(d.thresholds).map((g) => (
                <option value={g} key={g}>
                  {g === "Pre"
                    ? "Preseason"
                    : g === "A*"
                      ? "2015 playoff field"
                      : g}
                </option>
              ))}
            </select>
            <select
              aria-label="Gap threshold"
              value={threshold}
              onChange={(e) => H(+e.target.value)}
            >
              {[2, 5, 10, 15].map((x) => (
                <option value={x} key={x}>
                  {x} pp
                </option>
              ))}
            </select>
          </div>
          <p>
            Positive gaps mean Baseline assigned more probability. The groups
            are descriptive and do not establish market bias.
          </p>
          <Grid
            heads={[
              "Direction",
              "Teams",
              "Baseline",
              "Vegas",
              "Won title",
              "Conf. finals",
              "Finals",
              "Playoffs",
            ]}
            rows={d.thresholds[source]
              .filter((x) => Math.abs(x.threshold * 100) === threshold)
              .map((x) => [
                x.threshold > 0 ? "Higher" : "Lower",
                x.n,
                ...["baseline", "market", "won", "cf", "finals", "playoff"].map(
                  (k) => pc(x[k]),
                ),
              ])}
          />
          <Grid
            heads={[
              "Season",
              "Team",
              "Baseline",
              "Vegas",
              "Gap (pp)",
              "Playoff wins",
              "Result",
            ]}
            rows={pair
              .sort(
                (a, b) =>
                  Math.abs(b.baseline - b.market) -
                  Math.abs(a.baseline - a.market),
              )
              .map((x) => [
                season(x.year),
                x.team,
                pc(x.baseline),
                pc(x.market),
                num(100 * (x.baseline - x.market), 2),
                x.wins,
                x.won
                  ? "Champion"
                  : x.finals
                    ? "Finals"
                    : x.cf
                      ? "Conf. finals"
                      : x.playoff
                        ? "Playoffs"
                        : "Missed",
              ])}
          />
        </section>
      )}
      {tab === 5 && (
        <>
          <section>
            <h2>Market coverage</h2>
            <p>
              {c.available} available · {c.missing} missing · {c.teams} of 2,400
              team prices · {c.seasons} qualifying seasons · mean age in hours{" "}
              {num(c.age, 1)}.
            </p>
            <p>
              A is a complete checkpoint board. B is aligned within 72 hours. C
              is sensitivity only within seven days. D is excluded. Pre
              identifies opening boards with unknown exact times. A* identifies
              the 2015 playoff publication covering all 16 eligible teams.
            </p>
            <Grid
              heads={["Season", ...d.order.map(label)]}
              rows={years.map((x) => [
                season(x.year),
                ...d.rows
                  .filter((r) => r.year === x.year && d.order.includes(r.stage))
                  .map((r) => r.grade),
              ])}
            />
          </section>
          <section>
            <h2>Date-only sensitivity checks</h2>
            <p>
              These published averages lack capture times. The model stops
              before the listed day. Neither enters the primary comparison.
            </p>
            <Grid
              heads={[
                "Season",
                "Point",
                "Games through",
                "Quality",
                "Baseline Brier",
                "Market Brier",
                "Champion rank B / V",
              ]}
              rows={d.checks.map((x) => [
                season(x.year),
                label(x.stage),
                x.cut,
                x.reason,
                num(x.base.brier),
                num(x.market.brier),
                x.base.rank + " / " + x.market.rank,
              ])}
            />
            <h2>Source inventory</h2>
            <Grid
              heads={[
                "Season",
                "Source",
                "Board date",
                "Prices",
                "Overround",
                "Quality",
              ]}
              rows={d.boards.map((b) => [
                season(b.year),
                <a href={b.url} target="_blank" rel="noreferrer">
                  {b.book}
                </a>,
                b.date,
                b.n,
                pc(b.overround),
                b.quality,
              ])}
            />
          </section>
          <section>
            <h2>Reconstruction limits</h2>
            <p>
              Training starts with 1999–2000 and ends before each evaluated
              season. Historical fixture pairings approximate the schedule known
              at the time. Before the 2020 suspension the engine completes an
              82-game plan without assuming a bubble. Complicated tiebreaks are
              approximate. The 2012 and 2021 shortened schedules have separate
              percentage checkpoints. No sportsbook odds enter the independent
              fit.
            </p>
            <p>
              Run {d.id} · {d.trials.toLocaleString()} simulations per forecast.
            </p>
          </section>
        </>
      )}
      {tab === 6 && (
        <section>
          <h2>2026–27 · Prospective scorecard</h2>
          <p>
            Only observations saved at publication appear here. Tracking began
            December 17 after 395 games. The first two milestones passed before
            tracking started. Championship accuracy is pending the Finals.
          </p>
          <Grid
            heads={[
              "Day",
              "Games through",
              "Games",
              "Milestone",
              "Version",
              "Favorite",
              "Probability",
              "Books",
            ]}
            rows={d.prospective.map((a) => {
              let t = Object.keys(a.p).sort((x, y) => a.p[y] - a.p[x])[0];
              return [
                a.day,
                a.cut,
                a.games,
                a.checkpoints.join(", ") || "—",
                a.version,
                t,
                pc(a.p[t]),
                a.books,
              ];
            })}
          />
        </section>
      )}
    </div>
  );
}
