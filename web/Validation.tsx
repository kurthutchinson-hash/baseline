import React, { useState } from "react";
import { Chart, select, download, kpis } from "./Efficiency";
import { fmt, pct, num, score, date, descriptions } from "./effstats";
const names = {
  A: "A · Core performance",
  B: "B · Shooting regression",
  C: "C · Efficiency & variance",
  box: "C without location",
  own: "Own regression only",
  opp: "Opponent regression only",
};
const groupNames = {
  highthreeGame: "Most 3PA per game",
  highrate: "Highest 3PAr",
  highshare: "Largest three-point scoring share",
  lowdep: "Lowest dependency",
  highdep: "Highest dependency",
  highvol3: "Highest shooting SD",
  lowvol3: "Lowest shooting SD",
};
const models = ["A", "B", "C"];
const metricNames = {
  top1: "Top one",
  top3: "Top three",
  top5: "Top five",
  rank: "Mean rank",
  prob: "Champion probability",
  brier: "Brier",
  loss: "Log loss",
  mae: "Win MAE",
  rmse: "Win RMSE",
  regAcc: "Winner accuracy",
  regBrier: "Game Brier",
  regLoss: "Game log loss",
  regMargin: "Margin MAE",
  postAcc: "Game accuracy",
  postBrier: "Game Brier",
  postLoss: "Game log loss",
  series: "Series",
  conference: "Conference winners",
  final: "Finals",
  upset: "Upsets",
  seven: "Seven games",
  regScore: "Score MAE",
  shotError: "3P MAE (pp)",
  regSD: "Predicted SD",
  regActualSD: "Actual SD",
  regCoverage: "95% coverage",
  regCover80: "80% coverage",
  regPIT: "Mean PIT",
};
const tip = {
  prob: "Probability allocated to the eventual champion",
  rank: "Eventual champion rank with tied positions averaged",
  regMargin: "Absolute margin error in points",
  regScore: "Absolute scoring error per team game",
  regSD: "Root mean predicted game margin variance",
  regActualSD: "Observed standard deviation of margin residuals",
  regPIT:
    "Mean normal-reference cumulative probability at the actual margin. A calibrated center is 0.50.",
  upset: "Correctly forecast series among series lost by the Game 1 home team",
  seven: "Correct winner among series lasting seven games",
  conference:
    "Fraction of conference winners ranked first by conference probability",
  shotError:
    "Absolute error of future regular-season 3P%, in percentage points",
};
const render = (key, v) =>
  [
    "top1",
    "top3",
    "top5",
    "prob",
    "regAcc",
    "postAcc",
    "series",
    "conference",
    "final",
    "upset",
    "seven",
    "regCoverage",
    "regCover80",
  ].includes(key)
    ? pct(v)
    : [
          "rank",
          "mae",
          "rmse",
          "regMargin",
          "regScore",
          "shotError",
          "regSD",
          "regActualSD",
        ].includes(key)
      ? fmt(v)
      : score(v);
export function Validation({
  vegas,
  tab,
  validation: d,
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
}) {
  const [group, G] = useState("highthreeGame"),
    [metric, M] = useState("brier"),
    [view, V] = useState("championship"),
    [scope, S] = useState("all");
  const at = stage === "end" ? 60 : +stage,
    point = scope === "all" ? 0 : at;
  const data =
    year === 2027
      ? teams.map((team) => ({
          team,
          vegas: vegas ? vegas[team] : null,
          ...Object.fromEntries(
            models.flatMap((m) => {
              const z = live[m].rows[team];
              return [
                [m, z.title],
                [m + "po", z.playoffs],
                [m + "conf", z.finals],
                [m + "wins", z.projected_wins],
              ];
            }),
          ),
        }))
      : d.teams.filter((x) => x.year === year && x.stage === at);
  const shown = data
    .filter((r) => allowed.includes(r.team))
    .sort(
      (a, b) =>
        b[model === "Vegas" ? (vegas ? "vegas" : "B") : model] -
        a[model === "Vegas" ? (vegas ? "vegas" : "B") : model],
    );
  const z = data.find((x) => x.team === team);
  const market = (
    <p>
      Verified Vegas coverage · {d.coverage.available} of {d.coverage.expected}{" "}
      time-aligned checkpoints. No prices are inferred.{" "}
      <a href="/baseline-vs-vegas">
        Inspect market coverage and separate dated comparisons →
      </a>
    </p>
  );
  const metrics = {
    championship: ["top1", "top3", "top5", "rank", "prob", "brier", "loss"],
    regular: ["regAcc", "regBrier", "regLoss", "mae", "rmse", "regMargin"],
    playoffs: [
      "postAcc",
      "postBrier",
      "postLoss",
      "series",
      "conference",
      "final",
      "upset",
      "seven",
    ],
    scoring: [
      "regScore",
      "shotError",
      "regSD",
      "regActualSD",
      "regCoverage",
      "regCover80",
      "regPIT",
    ],
  };
  const summary = d.summary.filter((r) => r.stage === point);
  const active = summary.filter((r) => models.includes(r.model));
  const groupRows = d.groups.filter(
    (g) => g.group === group && g.stage === point,
  );
  const sample = d.teams.filter(
    (r) => r.stage === at && allowed.includes(r.team),
  );
  const chosen = model === "Vegas" ? "B" : model;
  const selected = active.find((r) => r.model === chosen);
  const byStage = [10, 25, 41, 60].map((k) => ({
    games: k,
    ...Object.fromEntries(
      models.map((m) => [
        m,
        d.summary.find((r) => r.model === m && r.stage === k)[metric][0],
      ]),
    ),
  }));
  if (tab === 8)
    return (
      <>
        <section className="lead">
          <small>
            {year === 2027
              ? "2026–27 SNAPSHOT · " + date(live.cut)
              : "HISTORICAL · " + date(z.cut) + " · " + z.gp + " GAMES PLAYED"}
          </small>
          <h2>{team} · Championship chances</h2>
          {kpis([
            ...models.map((m) => [names[m], pct(z[m])]),
            [
              vegas ? "DraftKings · No vig" : "Vegas",
              vegas ? pct(z.vegas) : "—",
            ],
          ])}
          <p>
            Production uses B. A excludes explicit shooting regression. C models
            scoring and game variance separately. Historical A and B use WF-3,
            current A and B use the live v1.1 engine. End-of-season and playoff
            selections use the last regular checkpoint. Dates and venues filter
            observations only.
          </p>
          <Chart
            rows={shown.map((r) => ({
              team: r.team,
              A: 100 * r.A,
              B: 100 * r.B,
              C: 100 * r.C,
              ...(vegas ? { Vegas: 100 * r.vegas } : {}),
            }))}
            keys={vegas ? [...models, "Vegas"] : models}
            pick={pick}
          />
          <p>
            Title probability (%) · Choose a team above. The model selector
            orders the table.{" "}
            {vegas
              ? "Vegas uses one sportsbook with the margin removed."
              : "Without a matching market, Vegas selection keeps B as the reference."}
          </p>
          <Table
            select={pick}
            key={model}
            data={shown}
            cols={[
              ["team", "Team"],
              ...models.map((m) => [m, m + " title", pct]),
              ["vegas", "Vegas", pct],
              ...models.flatMap((m) => [
                [m + "wins", m + " wins", num],
                [m + "po", m + " playoffs", pct],
                [m + "conf", m + " conf.", pct],
              ]),
              ...(year === 2027
                ? []
                : [
                    ["actualWins", "Actual wins"],
                    ["won", "Champion"],
                  ]),
            ]}
          />
          {market}
          <button
            onClick={() =>
              download("efficiency-comparison", {
                year,
                checkpoint: year === 2027 ? live.cut : at,
                teams: shown,
                coverage: d.coverage,
              })
            }
          >
            Export comparison JSON
          </button>
        </section>
        {year === 2027 && <CaseStudy {...{ team, base, live, Table }} />}
      </>
    );
  return (
    <>
      <section className="lead">
        <small>EFF-2 · 2006–07 THROUGH 2025–26</small>
        <h2>Historical validation</h2>
        <p>
          20 seasons · 240 of 240 forecasts complete · 7,200 team probabilities
          · 50,000 paths each. B reproduced all 80 WF-3 checkpoints. Four
          forecasts share each champion. Intervals resample seasons 10,000
          times.
        </p>
        <progress
          value={240}
          max={240}
          aria-label="Completed primary forecasts"
        />
        <div className="effFilters">
          {select("Study scope", scope, S, [
            ["all", "All checkpoints"],
            ["point", at + " games"],
          ])}
          {select("Outcome", view, V, [
            ["championship", "Championship"],
            ["regular", "Regular season"],
            ["playoffs", "Playoffs"],
            ["scoring", "Scoring distribution"],
          ])}
        </div>
        <p>
          All historical seasons. The season filter selects the linked team
          comparison. The selected checkpoint controls the scatterplots and
          single-checkpoint scope.
        </p>
        <Table
          key={view}
          data={active.map((x) => ({
            ...x,
            name: names[x.model],
            ece: x.cal.ece,
            ...Object.fromEntries(metrics[view].map((k) => [k, x[k][0]])),
          }))}
          cols={[
            ["name", "Model"],
            ...metrics[view].map((k) => [
              k,
              metricNames[k],
              (v) => render(k, v),
              tip[k] || descriptions[k] || metricNames[k],
            ]),
            ...(view === "championship"
              ? [
                  ["median", "Median rank", num],
                  ["ece", "Calibration error", score, descriptions.ece],
                ]
              : []),
          ]}
        />
        <p>
          Lower Brier, log loss and error are better. A and B only forecast game
          winners directly. Their implied margins and intervals use prior game
          spread and observed scoring pace as reference estimates. Scores for
          series condition on the actual matchup. See the methods below.
        </p>
        <div className="effFilters">
          {select("Chart metric", metric, M, Object.entries(metricNames))}
        </div>
        <Chart rows={byStage} keys={models} x="games" />
        <p>
          {metricNames[metric]} by league checkpoint · rates are plotted as
          fractions. {names[chosen]} estimate and 95% interval below.
        </p>
        {kpis([
          ["Estimate", render(metric, selected[metric][0])],
          ["Lower", render(metric, selected[metric][1])],
          ["Upper", render(metric, selected[metric][2])],
          ["Seasons", "20"],
        ])}
        <details>
          <summary>Probability calibration · {chosen}</summary>
          <Table
            data={selected.cal.bins}
            cols={[
              ["n", "Team observations"],
              ["p", "Predicted", pct],
              ["observed", "Actual", pct],
              ["wins", "Titles"],
            ]}
          />
        </details>
        {market}
      </section>
      <section>
        <h2>Did shooting help?</h2>
        <p>
          Paired differences subtract the right model from the left. Negative
          values favor the left model. An interval crossing zero leaves the
          result uncertain.
        </p>
        <Table
          data={d.paired
            .filter((r) => r.stage === point)
            .map((r) => ({
              name: names[r.left] + " − " + names[r.right],
              db: r.brier[0],
              lo: r.brier[1],
              hi: r.brier[2],
              dl: r.loss[0],
              l: r.loss[1],
              h: r.loss[2],
              first: r.first,
              last: r.last,
            }))}
          cols={[
            ["name", "Comparison"],
            ...[
              "Δ Brier",
              "Low",
              "High",
              "Δ Log loss",
              "Low",
              "High",
              "First decade Δ Brier",
              "Last decade Δ Brier",
            ].map((l, i) => [
              ["db", "lo", "hi", "dl", "l", "h", "first", "last"][i],
              l,
              score,
            ]),
          ]}
        />
        <Chart
          rows={summary.map((v) => ({
            feature: v.model,
            "Brier vs core": v.brier[0] - active[0].brier[0],
          }))}
          x="feature"
          keys={["Brier vs core"]}
        />
        <p>
          Own and opp retain one shooting correction at a time. Box excludes
          location features from C. No pooled model change has a paired Brier
          interval entirely below zero. B remains the default.
        </p>
      </section>
      <section>
        <h2>High-volume and diversified offenses</h2>
        <div className="effFilters">
          {select(
            "Five teams per season and checkpoint",
            group,
            G,
            Object.entries(groupNames),
          )}
        </div>
        <Table
          data={groupRows.map((r) => ({
            ...r,
            error: r.bias[0],
            low: r.bias[1],
            high: r.bias[2],
          }))}
          cols={[
            ["model", "Model"],
            ["n", "Team points"],
            ["wins", "Wins", num],
            ["actual", "Actual wins", num],
            ...[
              "Playoffs",
              "Made playoffs",
              "Title",
              "Actual",
              "Bias",
              "Low",
              "High",
              "Calibration error",
            ].map((s, i) => [
              ["po", "made", "title", "won", "error", "low", "high", "ece"][i],
              s,
              pct,
            ]),
          ]}
        />
        <Chart
          rows={groupRows.map((r) => ({
            model: r.model,
            "Title bias (pp)": 100 * r.bias[0],
          }))}
          keys={["Title bias (pp)"]}
          x="model"
        />
        <p>
          Positive means overprediction. Each ranking uses information available
          on that date. League-wide cohorts are fixed across team filters.
        </p>
        <details>
          <summary>
            Adjusted associations and favorite / underdog splits
          </summary>
          <p>
            Within-season coefficients for a one-standard-deviation increase.
            Controls include opponent-adjusted strength, venue for games,
            schedule and recent absences. Spread error is absolute deviation
            from the pregame strength gap. These are pooled descriptive tests.
          </p>
          <Table
            data={d.controls
              .filter((x) => x.model === chosen)
              .map((r) => ({
                feature: r.feature,
                bias: r.delta[0],
                lo: r.delta[1],
                hi: r.delta[2],
              }))}
            cols={[
              ["feature", "Feature"],
              ["bias", "Title bias", pct],
              ["lo", "Low", pct],
              ["hi", "High", pct],
            ]}
          />
          <Table
            data={d.controls
              .filter((x) => x.target)
              .map((r) => ({
                sample:
                  (r.post ? "Playoffs" : "Regular") +
                  (r.favorite ? " favorite" : " underdog"),
                target: r.target,
                dep: r.dep[0],
                lo: r.dep[1],
                hi: r.dep[2],
                sd: r.sd[0],
              }))}
            cols={[
              ["sample", "Sample"],
              ["target", "Outcome"],
              ["dep", "Dependency", score],
              ["lo", "Low", score],
              ["hi", "High", score],
              ["sd", "Volatility", score],
            ]}
          />
        </details>
      </section>
      <div className="pair">
        {[
          ["dep", "actualWins", "Dependency vs actual wins"],
          ["vol3", "madePlayoffs", "3P volatility vs playoff qualification"],
          ["predPPG", "futurePPG", "C neutral-opponent PPG vs actual PPG"],
          ["floor", "ceil", "Offensive floor vs ceiling"],
        ].map(([x, y, l]) => (
          <section key={x}>
            <h2>{l}</h2>
            <p>
              {at} games · all seasons · {x} on horizontal axis
            </p>
            <Chart
              scatter
              rows={sample.filter((r) => r[y] != null)}
              keys={[y]}
              x={x}
            />
          </section>
        ))}
      </div>
      <section>
        <h2>Study exports</h2>
        <p>
          A separate walk-forward strategy chose the prior Brier leader at each
          checkpoint after five seasons. Over the next 15 seasons it scored
          0.7337 versus 0.7264 for fixed B.{" "}
          <a href="/eff/strategy.csv" download>
            Checkpoint selections
          </a>{" "}
          ·{" "}
          <a href="/eff/player-checks.csv" download>
            Player validation
          </a>
        </p>
        <p>
          Full historical results include all team probabilities, outcome
          scores, calibration, grouped analyses and confidence intervals. CSV
          contains the three forecasts side by side.
        </p>
        <button onClick={() => download("EFF-2-validation", d)}>
          Download study JSON
        </button>{" "}
        ·{" "}
        <a href="/eff/forecasts.csv" download>
          Download study CSV
        </a>{" "}
        · <a href="/eff/methods.txt">Read methods</a>
      </section>
    </>
  );
}
