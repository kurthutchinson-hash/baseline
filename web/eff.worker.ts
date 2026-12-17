import { run } from "./sim";
const clip = (x) => Math.max(0, Math.min(1, x));
function seriesLoss(a, b) {
  let p = [1];
  for (let g = 0; g < 7; g++) {
    const q = [0, 1, 4, 6].includes(g) ? a : b;
    p = Array.from(
      { length: p.length + 1 },
      (_, i) => (p[i] || 0) * (1 - q) + (p[i - 1] || 0) * q,
    );
  }
  return p.slice(0, 4).reduce((x, y) => x + y, 0);
}
self.onmessage = ({ data: { live: L, team, t, adaptive, signal, delta } }) => {
  const i = L.teams.indexOf(team),
    b = L.base[team];
  const contenders = L.teams
    .filter((a) => a !== team)
    .sort((a, b) => L.B.rows[b].title - L.B.rows[a].title)
    .slice(0, 4);
  const D = {
    ...L,
    rows: L.teams.map((team) => ({ team, wins: L.base[team].wins })),
  };
  function adjust(kind, amount) {
    let [two, three, ft] = [t.two, t.three, t.ft],
      rate = t.rate,
      ftr = t.ftr,
      orb = t.orb / t.fa,
      to = (t.tov * (1 + 0.44 * t.ftr)) / (1 - t.tov);
    const init = 1 + 0.44 * ftr - orb + to;
    if (kind === "two") two = clip(two + amount);
    if (kind === "three") three = clip(three + amount);
    if (kind === "ft") ft = clip(ft + amount);
    if (kind === "mix") rate = clip(rate + amount);
    if (kind === "attempts") rate = clip(rate + amount / t.fa);
    if (kind === "league") rate = L.rate;
    let makes = (1 - rate) * two + rate * three;
    if (adaptive || kind === "league") {
      const changes = L.adaptive.map(
        (v) =>
          v[0] * (three - t.three) + v[1] * (two - t.two) + v[2] * (ft - t.ft),
      );
      rate = clip(rate + changes[0]);
      makes = (1 - rate) * two + rate * three;
      ftr = Math.max(0, ftr + changes[1]);
      orb = clip(t.orb / (t.fa * (1 - t.fg)) + changes[2]) * (1 - makes);
      to = Math.max(0, to + (changes[3] * t.pace) / t.fa);
    }
    const fa = (t.fa * init) / (1 + 0.44 * ftr - orb + to);
    const pts = fa * (2 * (1 - rate) * two + 3 * rate * three + ftr * ft);
    return { pts, att: fa * rate };
  }
  const logistic = (x) => 1 / (1 + Math.exp(-x));
  function sim(name, model = "B", kind = "", amount = 0, key = "") {
    const adj = adjust(kind, amount),
      change = adj.pts - t.pts;
    const matrix = (phase, k) =>
      L[model][phase].map((v, h) => {
        const home = Math.floor(h / 30),
          away = h % 30,
          dir = Number(home === i) - Number(away === i);
        if (!dir) return v;
        if (key === "variance") return k ? v / L.playRatio : v;
        if (key === "conference") {
          const other = home === i ? away : home;
          if ((other + 15) % 30 === i) return v;
          return L[model][phase][
            home === i
              ? 30 * i + ((other + 15) % 30)
              : ((other + 15) % 30) * 30 + i
          ];
        }
        if (key) return v - dir * b[key] * L.effect[key][k];
        return v + dir * change * L.weights[k];
      });
    const reg = matrix("reg", 0),
      post = matrix("post", 1);
    const actual = !kind && !key ? L[model].rows[team] : null;
    const [wins, po, conf, title] = actual
      ? [actual.projected_wins, actual.playoffs, actual.finals, actual.title]
      : run({ ...D, reg, post }, i, 0, 0);
    const line = contenders.map((a) => {
      const j = L.teams.indexOf(a);
      return [
        a,
        seriesLoss(logistic(post[i * 30 + j]), logistic(-post[j * 30 + i])),
      ];
    });
    const off = kind
      ? (100 * adj.pts) / t.pace
      : t.off -
        (key === "attack"
          ? b.attack
          : key === "own"
            ? (100 * b.own) / t.pace
            : 0);
    const def =
      t.def +
      (key === "defense"
        ? b.defense
        : key === "against"
          ? (100 * b.against) / t.pace
          : 0);
    return {
      name,
      wins,
      po,
      conf,
      title,
      off,
      def,
      margin: ((off - def) * t.pace) / 100,
      pts: (off * t.pace) / 100,
      att: adj.att,
      change,
      ...Object.fromEntries(line),
    };
  }
  const rows = [
    sim("B · Baseline"),
    sim("A · Core", "A"),
    sim("Neutral own", "B", "", 0, "own"),
    sim("Neutral opponent", "B", "", 0, "against"),
    sim("C · Efficiency", "C"),
    sim("3P −5 pp", "B", "three", -0.05),
    sim("3P +5 pp", "B", "three", 0.05),
    sim("League 3P rate", "B", "league"),
    sim("Playoff volatility", "B", "", 0, "variance"),
    sim("Neutral attack", "B", "", 0, "attack"),
    sim("Neutral defense", "B", "", 0, "defense"),
    sim("Conference swap proxy", "B", "", 0, "conference"),
  ];
  const sweep = [-10, -7.5, -5, -2.5, 0, 2.5, 5, 7.5, 10].map((x) =>
    sim(
      (x > 0 ? "+" : "") + x + (signal === "attempts" ? " 3PA" : " pp"),
      "B",
      signal,
      signal === "attempts" ? x : x / 100,
    ),
  );
  self.postMessage({ rows, sweep, contenders, adaptive, signal, team });
};
