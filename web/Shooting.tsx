import React, { useState, useEffect } from "react";
export const modes = {
  base: "Baseline",
  growth: "Experimental · Volume change",
  skill: "Experimental · Shooter history",
  both: "Experimental · Both signals",
};
const labels = {
  base: "Baseline",
  growth: "Volume change",
  skill: "Shooter history",
  both: "Both signals",
  depth: "Shooting depth",
  volume: "Attempt volume",
  consistency: "Consistency",
  luck: "Opponent gap",
  joint: "All six signals",
  slope: "Accuracy trend",
  recent: "Recent accuracy",
};
const fmt = (n, d = 2) => (n == null ? "—" : Number(n).toFixed(d)),
  pc = (x) => (x == null ? "—" : fmt(x * 100, 1) + "%"),
  percent = (x) => (x == null ? "—" : fmt(x, 1) + "%"),
  sign = (x) => (x > 0 ? "+" : "") + fmt(x),
  score = (x) => fmt(x, 4);
const avg = (a, key) => a.reduce((v, r) => v + r[key], 0) / a.length;
const season = (y) => y - 1 + "–" + String(y).slice(-2);
const menu = [
  "Live comparison",
  "Historical tests",
  "Team explorer",
  "Shot quality",
];
function Bars({ rows }) {
  return (
    <>
      {rows.map(([key, n]) => (
        <div className="shotBar" key={key}>
          <span>{key}</span>
          <div>
            <i style={{ width: Math.max(0, n * 2) + "%" }} />
          </div>
          <b>{percent(n)}</b>
        </div>
      ))}
    </>
  );
}
export function Shooting({ Table, lab, data, openForecast }) {
  const [d, set] = useState<any>(null),
    [error, fail] = useState(false),
    [tab, T] = useState(0),
    [stage, S] = useState("all"),
    [year, Y] = useState(2026),
    [team, F] = useState("NYK"),
    [point, P] = useState("60"),
    [mode, M] = useState("both"),
    [window, W] = useState("play");
  useEffect(() => {
    fetch("/shooting-sl1.json")
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then(set)
      .catch(() => fail(true));
  }, []);
  const current = lab?.models[mode];
  const live = current
    ? data.rows
        .map((r) => ({
          team: r.team,
          base: r.title,
          ...current[r.team],
          delta: 100 * (current[r.team].title - r.title),
        }))
        .sort((a, b) => b.title - a.title)
    : [];
  const replay = d
    ? Object.keys(modes).map((id) => {
        const a = d.replay.filter((x) => x.model === id);
        return {
          name: labels[id],
          brier: avg(a, "brier"),
          hits: a.filter((x) => x.pick === x.winner).length,
          prob: avg(a, "p"),
        };
      })
    : [];
  const hist = d?.teams.find(
    (x) => x.year === year && x.team === team && x.stage == point,
  );
  const future = (m) =>
    d.future.find(
      (r) => r.stage == stage && r.window === window && r.metric === m,
    ).avg;
  const selector = (value, change, label, opts) => (
    <label>
      {label}{" "}
      <select value={value} onChange={(e) => change(e.target.value)}>
        {opts.map(([v, k]) => (
          <option key={v} value={v}>
            {k}
          </option>
        ))}
      </select>
    </label>
  );
  const stages = ["10", "25", "41", "60"].map((s) => [s, s + " games"]);
  return (
    <div className="study shots">
      <div className="studyTabs">
        {menu.map((m, i) => (
          <button
            key={m}
            className={tab === i ? "active" : ""}
            onClick={() => T(i)}
          >
            {m}
          </button>
        ))}
      </div>
      {error ? (
        <p role="alert">Historical results could not load. Refresh to retry.</p>
      ) : !d ? (
        <p role="status">Loading shooting studies…</p>
      ) : null}
      {tab === 0 && (
        <>
          {current ? (
            <>
              <section className="lead">
                <div className="row">
                  {selector(
                    mode,
                    M,
                    "Compare with Baseline",
                    Object.entries(modes).slice(1),
                  )}
                  <button className="accent" onClick={() => openForecast(mode)}>
                    Open championship forecast →
                  </button>
                </div>
                <small>
                  EXPERIMENTAL · SL-1 · {lab.trials.toLocaleString()}{" "}
                  SIMULATIONS
                </small>
                <h2>
                  {live[0].team} leads with {pc(live[0].title)} title odds
                </h2>
                <p>
                  {mode !== "skill" &&
                    "Volume change compares three-point attempts per 100 possessions in the later half of games played with the earlier half. "}
                  {mode !== "growth" &&
                    "Shooter history weights individual three-point estimates by current team attempts, with three previous seasons and a league-average prior. "}
                  The same schedule and seed are used for every forecast.
                </p>
                <div className="kpis">
                  {[
                    ["Baseline leader", data.rows[0].team],
                    ["Experimental leader", live[0].team],
                    [
                      "Biggest increase",
                      live.reduce((a, b) => (a.delta > b.delta ? a : b)),
                    ],
                    [
                      "Biggest decrease",
                      live.reduce((a, b) => (a.delta < b.delta ? a : b)),
                    ],
                  ].map(([k, v]) => (
                    <div key={k}>
                      {k}
                      <strong>
                        {typeof v === "string"
                          ? v
                          : v.team + " " + sign(v.delta) + " pp"}
                      </strong>
                    </div>
                  ))}
                </div>
                <Table
                  key={mode}
                  data={live}
                  cols={[
                    ["team", "Team"],
                    ["base", "Baseline", pc],
                    ["title", labels[mode], pc],
                    ["delta", "Change (pp)", sign],
                    ["projected_wins", "Wins", (x) => fmt(x, 1)],
                    ["playoffs", "Playoffs", pc],
                    ["finals", "Finals", pc],
                    ["growth", "Δ 3PA/100", sign],
                    ["skill", "Expected 3P%", percent],
                  ]}
                />
              </section>
            </>
          ) : (
            <section>
              Live experiments are unavailable for this date. Baseline remains
              available.
            </section>
          )}
          {d && (
            <section>
              <h2>Live model replay · 2012–13 to 2025–26</h2>
              <p>
                Each model used only earlier seasons for training, then
                simulated 10,000 paths per season at roughly 25 games per team.
                Fourteen champions are too few to establish a reliable
                advantage. Lower Brier is better.
              </p>
              <Table
                data={replay}
                cols={[
                  ["name", "Model"],
                  ["hits", "Correct picks / 14"],
                  ["prob", "Mean champion probability", pc],
                  ["brier", "Brier", score],
                ]}
              />
              <p>
                These models extend the live engine. The historical tests use a
                separate research model, WF-3, with different inputs and four
                checkpoints.
              </p>
            </section>
          )}
        </>
      )}
      {tab === 1 && d && (
        <>
          <section>
            <div className="row">
              <h2>Championship accuracy · 20 seasons</h2>
              {selector(stage, S, "Checkpoint", [
                ["all", "All checkpoints"],
                ...stages,
              ])}
            </div>
            <p>
              2006–07 through 2025–26 · 50,000 simulations per forecast. Each
              feature is added separately to WF-3. All six combines volume
              change, shooter history, depth, volume, consistency and opponent
              gap. Negative Brier changes favor the addition.
            </p>
            <Table
              key={stage}
              data={d.summary
                .filter((x) => x.stage == stage)
                .map((x) => ({ ...x, name: labels[x.model] }))}
              cols={[
                ["name", "Feature"],
                ["brier", "Brier", score],
                ["delta_brier", "Change", score],
                ["lo_brier", "95% low", score],
                ["hi_brier", "95% high", score],
                ["loss", "Log loss", score],
                ["top1", "Top pick won", pc],
                ["changed", "Picks changed"],
              ]}
            />
            <p>
              Bounds are unadjusted season bootstrap intervals for the change in
              Brier. Repeated forecasts share the same 20 champions. Neither
              live candidate showed a conclusive championship advantage.
            </p>
          </section>
          <section>
            <div className="row">
              <h2>Does shooting carry forward?</h2>
              {selector(window, W, "Future sample", [
                ["play", "First four playoff games"],
                ["next", "Next ten regular-season games"],
              ])}
            </div>
            <p>
              {window === "play"
                ? "Only the 16 playoff teams per season qualify."
                : "Teams with fewer than ten games remaining are excluded."}{" "}
              Correlations compare each measure before and after the selected
              checkpoint. Average absolute errors are percentage points.
            </p>
            <div className="kpis">
              {[
                ["Volume correlation", "volume_corr"],
                ["Accuracy correlation", "pct_corr"],
                ["Team 3P% error", "raw_mae"],
                ["Shooter history error", "skill_mae"],
              ].map(([l, m]) => (
                <div key={l}>
                  {l}
                  <strong>{fmt(future(m))}</strong>
                </div>
              ))}
            </div>
          </section>
        </>
      )}
      {tab === 2 && hist && (
        <>
          <section>
            <div className="shotControl">
              {selector(
                year,
                (x) => Y(+x),
                "Season",
                Array.from({ length: 20 }, (_, i) => [
                  2026 - i,
                  season(2026 - i),
                ]),
              )}
              {selector(
                team,
                F,
                "Team",
                [...data.teams].sort().map((t) => [t, t]),
              )}
              {selector(point, P, "Checkpoint", stages)}
            </div>
            <h2>
              {team} · {season(year)} {hist.champion ? "· NBA champions" : ""}
            </h2>
            <p>
              {hist.gp} games through {hist.cut}. A dash indicates the team
              lacked ten remaining games or missed the playoffs.
            </p>
            <Table
              data={["", "next_", "play_"].map((k, i) => ({
                sample: ["Through cutoff", "Next 10", "Playoff games 1–4"][i],
                pct: hist[k + "pct"],
                volume: hist[k || "volume"] ?? hist[k + "rate"],
                opp: hist[k + "oppPct"],
              }))}
              cols={[
                ["sample", "Sample"],
                ["pct", "3P%", percent],
                ["volume", "3PA / 100", (x) => fmt(x)],
                ["opp", "Opponent 3P%", percent],
              ]}
            />
            <p>
              Volume change {sign(hist.growth)} attempts per 100 possessions ·
              Expected accuracy {percent(hist.skill)} · Effective shooters{" "}
              {fmt(hist.depth, 1)} · Opponent gap {sign(hist.luck)} pp.
            </p>
            <h2>Reconstructed title probabilities</h2>
            <Table
              data={Object.keys(labels)
                .filter((m) => m !== "both")
                .map((m) => ({
                  name: labels[m],
                  prob: hist[m + "_title"],
                  delta: 100 * (hist[m + "_title"] - hist.base_title),
                }))}
              cols={[
                ["name", "WF-3 variant"],
                ["prob", "Title", pc],
                ["delta", "Change (pp)", sign],
              ]}
            />
            <p>
              Depth estimates the equivalent number of equally productive
              shooters. Opponent gap compares expected and observed three-point
              accuracy. It can reflect defensive pressure, shot selection and
              chance.
            </p>
          </section>
        </>
      )}
      {tab === 3 && (
        <>
          <div className="pair">
            <section>
              <h2>Nearest defender</h2>
              <p>33,098 three-point attempts · 2014–15</p>
              <Bars
                rows={[
                  ["Under 2 ft", 23.31],
                  ["2 to <4 ft", 31.54],
                  ["4 to <6 ft", 34.91],
                  ["6 ft or more", 38.89],
                ]}
              />
              <p>
                At least six feet of space was associated with 8.6 percentage
                points higher accuracy than under four feet after matching
                shooter and shot distance.
              </p>
              <a href="https://www.kaggle.com/datasets/dansbecker/nba-shot-logs">
                Tracking source ↗
              </a>
            </section>
            <section>
              <h2>Shot location</h2>
              <p>1,174,592 three-point attempts · 2006–07 to 2024–25</p>
              <Bars
                rows={[
                  ["Corner", 38.79],
                  ["Other threes", 34.9],
                ]}
              />
              <p>
                Corner attempt share was more consistent between the first 41
                games and the rest of the season than corner accuracy. Average
                correlations were 0.74 and 0.15.
              </p>
              <a href="https://github.com/DomSamangy/NBA_Shots_04_25">
                Location source ↗
              </a>
            </section>
          </div>
          <p>
            These observational samples are separate from all championship
            forecasts.
          </p>
        </>
      )}
    </div>
  );
}
