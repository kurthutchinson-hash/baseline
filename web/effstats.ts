export const fmt = (x, d = 2) =>
  x == null || !Number.isFinite(+x) ? "—" : Number(x).toFixed(d);
export const pct = (x) =>
  x == null || !Number.isFinite(x) ? "—" : fmt(x * 100, 1) + "%";
export const num = (x) => fmt(x, 1),
  score = (x) => fmt(x, 4);
export const mean = (a) => a.reduce((n, v) => n + v, 0) / a.length;
export const unpack = (x) =>
  x.data.map((v) => Object.fromEntries(x.cols.map((k, i) => [k, v[i]])));
export const date = (x) => String(x).replace(/(....)(..)(..)/, "$1-$2-$3");
export function games(file) {
  const rows = unpack(file),
    lookup = new Map<string, any>(rows.map((r) => [r.team + r.date, r]));
  const attempts = new Map<string, any[]>();
  for (const [d, t, i, n] of file.attempts || []) {
    const k = t + d;
    if (!attempts.has(k)) attempts.set(k, []);
    attempts.get(k).push([i, n]);
  }
  return rows.map((r) => {
    const o = lookup.get(r.opp + r.date);
    return {
      ...r,
      o,
      shooters: attempts.get(r.team + r.date) || [],
      margin: r.pts - o.pts,
      won: +(r.pts > o.pts),
      off: (100 * r.pts) / r.pace,
      def: (100 * o.pts) / r.pace,
      efg: (r.fm + 0.5 * r.m) / r.fa,
      ts: r.pts / (2 * (r.fa + 0.44 * r.ta)),
      two: (r.fm - r.m) / (r.fa - r.a),
      three: r.m / r.a,
    };
  });
}
export function aggregate(rows) {
  const n = rows.length;
  if (!n) return { gp: 0 } as any;
  const sum = (k, a = rows) => a.reduce((v, r) => v + r[k], 0);
  const avg = (k) => sum(k) / n,
    fa = sum("fa"),
    a = sum("a"),
    ta = sum("ta"),
    fm = sum("fm"),
    m = sum("m"),
    tm = sum("tm"),
    pts = sum("pts"),
    pace = sum("pace");
  const o = rows.map((x) => x.o);
  const ratio = (key, den, b = rows) => {
    const s = b.filter((r) => r[key] != null);
    return sum(key, s) / sum(den, s);
  };
  const group = rows.filter((x) => x.ass3 != null);
  const players = {};
  for (const r of rows)
    for (const [id, v] of r.shooters) players[id] = (players[id] || 0) + v;
  const shares = Object.values<number>(players).map((v) => v / a);
  const bad = rows.filter((x) => x.three < 0.3);
  const q = rows.filter((r) => r.xpts != null);
  return {
    gp: n,
    pts: pts / n,
    pace: pace / n,
    fa: fa / n,
    a: a / n,
    ta: ta / n,
    a2: (fa - a) / n,
    fg: fm / fa,
    three: m / a,
    two: (fm - m) / (fa - a),
    ft: tm / ta,
    efg: (fm + 0.5 * m) / fa,
    ts: pts / (2 * (fa + 0.44 * ta)),
    pfa: pts / fa,
    ppp: pts / pace,
    off: (100 * pts) / pace,
    def: (100 * sum("pts", o)) / pace,
    margin: avg("margin"),
    rate: a / fa,
    ftr: ta / fa,
    ast: sum("ast") / fm,
    ast3: ratio("ass3", "m"),
    coverage: group.length,
    share: (3 * m) / (2 * fm + m + tm),
    share2: (2 * (fm - m)) / (2 * fm + m + tm),
    shareF: tm / (2 * fm + m + tm),
    unmatched: pts - 2 * fm - m - tm,
    volume: (100 * a) / pace,
    half: ratio("half3", "half"),
    top: Math.max(...shares),
    hhi: shares.reduce((n, v) => n + v * v, 0),
    bad: bad.length
      ? (100 * sum("pts", bad)) / sum("pace", bad)
      : (100 * pts) / pace,
    badN: bad.length,
    orb: avg("orb"),
    tov: sum("tov") / (fa + 0.44 * ta + sum("tov")),
    wins: sum("won"),
    win: avg("won"),
    o3: sum("m", o) / sum("a", o),
    o2: (sum("fm", o) - sum("m", o)) / (sum("fa", o) - sum("a", o)),
    oRate: sum("a", o) / sum("fa", o),
    oEfg: (sum("fm", o) + 0.5 * sum("m", o)) / sum("fa", o),
    oFtr: sum("ta", o) / sum("fa", o),
    dr: sum("drb") / (sum("drb") + sum("orb", o)),
    forced: (100 * sum("tov", o)) / pace,
    rim: ratio("rimM", "rim", o),
    rimRate: ratio("rim", "fa", o),
    location: ratio("xpts", "fa") / 2,
    oLoc: ratio("xpts", "fa", o) / 2,
    corner: ratio("corner", "a"),
    above: ratio("above", "a"),
    pull: ratio("pull3", "a"),
    dist: mean(q.map((x) => x.dist).filter(Number.isFinite)),
    ...Object.fromEntries(
      ["paint", "midpts", "bench", "second", "fast", "offTO"].map((k) => [
        k,
        ratio(k, "pts"),
      ]),
    ),
  };
}
export const components = [
  "rate",
  "share",
  "volume",
  "top",
  "hhi",
  "two",
  "ftr",
  "bad",
];
export function league(rows, teams) {
  const r = teams
    .map((team) => ({
      team,
      ...aggregate(rows.filter((x) => x.team === team)),
    }))
    .filter((z) => z.gp);
  for (const t of r) {
    const ranks = components.map((k, i) => {
      const less = r.filter((z) => (i < 5 ? z[k] < t[k] : z[k] > t[k])).length,
        ties = r.filter((z) => z[k] === t[k]).length;
      return (t["rank" + k] =
        (100 * (less + (ties - 1) / 2)) / Math.max(1, r.length - 1));
    });
    t.dep = r.length > 1 ? mean(ranks) : NaN;
  }
  return r;
}
export function stats(a) {
  const v = a.filter(Number.isFinite).sort((a, b) => a - b);
  const q = (p, s = v) => {
    const i = (s.length - 1) * p;
    return s[Math.floor(i)] + (s[Math.ceil(i)] - s[Math.floor(i)]) * (i % 1);
  };
  const m = mean(v),
    med = q(0.5);
  return {
    sd: Math.sqrt(v.reduce((n, x) => n + (x - m) ** 2, 0) / (v.length - 1)),
    iqr: q(0.75) - q(0.25),
    mad: q(
      0.5,
      v.map((x) => Math.abs(x - med)).sort((a, b) => a - b),
    ),
    p10: q(0.1),
    p25: q(0.25),
    med,
    p75: q(0.75),
    p90: q(0.9),
  };
}
export const descriptions = {
  fg: "Field goals made / attempted",
  two: "Two-point makes / two-point attempts",
  three: "Three-point makes / attempts",
  ft: "Free throws made / attempted",
  efg: "(FGM + 0.5 × 3PM) / FGA",
  ts: "PTS / (2 × (FGA + 0.44 × FTA))",
  pfa: "All points including free throws per field goal attempt",
  ppp: "Points per estimated possession",
  rate: "3PA / FGA",
  ftr: "FTA / FGA",
  ast: "Assists / field goals made",
  ast3: "Assisted made threes / made threes in verified play-by-play",
  off: "Points per 100 estimated possessions",
  def: "Opponent points per 100 estimated possessions",
  volume: "Three-point attempts per 100 estimated possessions",
  half: "Three-point field goal points / field goal points at least eight seconds into a possession. Half-court proxy.",
  top: "Largest share of three-point attempts by one shooter",
  hhi: "Sum of squared shooter attempt shares. One means a single shooter took every three.",
  bad: "Offensive rating in games below 30% from three. Overall rating substitutes if there are none.",
  share: "Points from threes / all points explained by recorded makes",
  dep: "Average league percentile of three-point rate, scoring share, attempts per 100, leading share, concentration and inverse two-point accuracy, FTr and poor-night scoring.",
  location:
    "Half the expected field goal points per attempt using prior three-season shot-zone conversions",
  oLoc: "Opponent location-only expected eFG based on prior seasons",
  rim: "Opponent conversion inside four feet",
  dr: "Defensive rebounds / (defensive rebounds + opponent offensive rebounds)",
  forced: "Opponent turnovers per 100 possessions",
  tov: "Turnovers / (FGA + 0.44 × FTA + turnovers)",
  xEfg: "Expected two-point makes plus 1.5 × expected threes, divided by FGA",
  xTs: "Expected points from the player model at observed attempts, divided by twice estimated shooting possessions",
  sd: "Sample standard deviation across games",
  iqr: "75th minus 25th percentile",
  mad: "Median absolute deviation from the game median",
  brier:
    "Sum of squared probability errors across all 30 teams. Lower is better.",
  loss: "Negative natural log of the eventual champion probability after half-count smoothing. Lower is better.",
  ece: "Weighted mean absolute gap between observed frequencies and forecast probability bins",
  rmse: "Root mean squared final win error",
  mae: "Mean absolute final win error",
  skill: "Prior-season trained player estimate weighted by attempts",
};
