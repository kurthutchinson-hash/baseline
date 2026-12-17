import React, { useState, useLayoutEffect, useRef } from "react";
import { run } from "./sim";
const initial = [0, 0, 0, 0, 0, 0, 0];
const signed = (x: number, n = 2) => (x > 0 ? "+" : "") + x.toFixed(n);
const labels = [
  "Offensive efficiency",
  "Defensive points allowed",
  "Own 3P (pp)",
  "Opponent 3P (pp)",
  "Scoring margin",
  "Home advantage",
  "Availability effect",
];
const metrics = ["Wins", "Playoffs", "Win conference", "Title"];
const fmt = (x: number, i: number) =>
  i === 0 ? x.toFixed(2) : (100 * x).toFixed(2) + "%";
const diff = (x: number, i: number) =>
  i === 0 ? signed(x) : signed(100 * x) + " pp";
type Result = { base: number[]; scenario: number[] };
export function Lab({ team, players, D }) {
  const [values, V] = useState(initial),
    [player, A] = useState(""),
    [out, R] = useState<Result | null>(null);
  const [manual, M] = useState(0),
    [error, E] = useState(false),
    [busy, B] = useState(true);
  const [count, N] = useState(0);
  const result = useRef<HTMLDivElement>(null);
  const [o, d, three, opp, margin, home, impact] = values;
  const v = D.volume.find((x) => x.team === team),
    r = D.rows.find((x) => x.team === team);
  const delta =
    o -
    d +
    margin +
    (3 * (three * v.own - opp * v.opp)) / 100 +
    (player ? impact : 0);
  const published = [r.projected_wins, r.playoffs, r.finals, r.title];
  const unchanged = delta === 0 && home === 0;
  const lastManual = useRef(0);
  useLayoutEffect(() => {
    const immediate = manual !== lastManual.current;
    lastManual.current = manual;
    let worker: Worker | undefined,
      active = true;
    B(true);
    E(false);
    const input = {
      teams: D.teams,
      rows: D.rows,
      schedule: D.schedule,
      reg: D.reg,
      post: D.post,
      weights: D.weights,
    };
    const index = D.teams.indexOf(team);
    function finish(res: Result) {
      if (!active) return;
      R(res);
      B(false);
      N((c) => c + 1);
      worker?.terminate();
    }
    function fallback() {
      worker?.terminate();
      if (!active) return;
      try {
        const base = run(input, index, 0, 0);
        finish({
          base,
          scenario: unchanged ? base : run(input, index, delta, home),
        });
      } catch {
        E(true);
        B(false);
      }
    }
    const timer = setTimeout(
      () => {
        try {
          worker = new Worker(
            new URL("./scenario.worker.ts", import.meta.url),
            { type: "module" },
          );
          worker.onmessage = (e) => finish(e.data);
          worker.onerror = (e) => {
            e.preventDefault();
            fallback();
          };
          worker.postMessage({ input, team: index, delta, home });
        } catch {
          fallback();
        }
      },
      immediate ? 0 : 220,
    );
    return () => {
      active = false;
      clearTimeout(timer);
      worker?.terminate();
    };
  }, [values, player, manual, team]);
  function change(i, n) {
    B(true);
    V(values.map((x, j) => (i === j ? n : x)));
  }
  return (
    <>
      <div className="lab">
        <section className="inputs">
          <div className="row">
            <h2>What if · {team}</h2>
            <button
              className="accent"
              onClick={() => {
                B(true);
                V([...initial]);
                A("");
              }}
            >
              Reset
            </button>
          </div>
          <p>
            Move a slider to update the forecast. Lower points allowed improves
            defense. Shooting changes use percentage points.
          </p>
          <div className="adjustments">
            {labels.map((l, i) => (
              <React.Fragment key={l}>
                {i === 6 && (
                  <>
                    <select
                      aria-label="Player scenario"
                      value={player}
                      onChange={(e) => {
                        A(e.target.value);
                        change(6, 0);
                      }}
                    >
                      <option value="">No player change</option>
                      {players.map((p) => (
                        <option key={p.pid}>{p.name}</option>
                      ))}
                    </select>
                    {player && (
                      <p>
                        Set your estimate for {player}. Use a negative value for
                        an absence or a positive value for a return. Zero keeps
                        the current lineup impact.
                      </p>
                    )}
                  </>
                )}
                {(i !== 6 || player) && (
                  <label>
                    {l}
                    <b>{signed(values[i], 1)}</b>
                    <input
                      aria-label={l}
                      type="range"
                      min="-6"
                      max="6"
                      step=".5"
                      value={values[i]}
                      onChange={(e) => change(i, +e.target.value)}
                    />
                  </label>
                )}
              </React.Fragment>
            ))}
          </div>
          <button
            className="primary"
            onClick={() => {
              B(true);
              M((n) => n + 1);
              result.current?.scrollIntoView({ block: "nearest" });
            }}
          >
            Run 10,000 simulations
          </button>
        </section>
        <div className="comparison" ref={result}>
          <section>
            <div className="row">
              <h2>{team} · Live comparison</h2>
            </div>
            <div className="summary">
              <strong>{signed(delta)} pts/game</strong>
              <span>Home extra {signed(home, 1)}</span>
            </div>
            <p role="status" className="runstatus">
              {error
                ? "Simulation failed. Try Run again or reload the page."
                : busy
                  ? "Updating 10,000 simulations…"
                  : "Run " +
                    count +
                    " complete · " +
                    (unchanged
                      ? "No net adjustment"
                      : "10,000 paired simulations")}
            </p>
            {out && !error && (
              <div aria-busy={busy} className="values">
                <table aria-label="Scenario comparison">
                  <thead>
                    <tr>
                      <th>Outcome</th>
                      <th>Baseline</th>
                      <th>Scenario</th>
                      <th>Change</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metrics.map((m, i) => {
                      const x = out.scenario[i] - out.base[i];
                      return (
                        <tr key={m}>
                          <td>{m}</td>
                          <td>{fmt(out.base[i], i)}</td>
                          <td>
                            <b>{fmt(out.scenario[i], i)}</b>
                          </td>
                          <td
                            className={x < 0 ? "orange" : x > 0 ? "accent" : ""}
                          >
                            {diff(x, i)}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
            <p>
              Both columns use the same 10,000 random draws. No adjustment gives
              identical results. Changes in probability are in percentage points
              (pp).
            </p>
            <details>
              <summary>Published forecast · 50,000 trials</summary>
              <p>
                {metrics
                  .map((label, i) => label + " " + fmt(published[i], i))
                  .join(" · ")}
                . The browser uses random tiebreaks and fewer trials, so its
                baseline can differ.
              </p>
            </details>
          </section>
        </div>
      </div>
      {out && !error && (
        <section aria-busy={busy}>
          <h2>{team} · Playoff seed probabilities</h2>
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  <th>Seed</th>
                  <th>Baseline</th>
                  <th>Scenario</th>
                  <th>Change</th>
                </tr>
              </thead>
              <tbody>
                {out.scenario.slice(4).map((x, i) => (
                  <tr key={i}>
                    <td>#{i + 1}</td>
                    <td>{fmt(out.base[i + 4], 1)}</td>
                    <td>{fmt(x, 1)}</td>
                    <td>{diff(x - out.base[i + 4], 1)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </>
  );
}
