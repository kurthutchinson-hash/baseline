export const names =
  "Atlanta Hawks|Boston Celtics|Brooklyn Nets|Charlotte Hornets|Chicago Bulls|Cleveland Cavaliers|Detroit Pistons|Indiana Pacers|Miami Heat|Milwaukee Bucks|New York Knicks|Orlando Magic|Philadelphia 76ers|Toronto Raptors|Washington Wizards|Dallas Mavericks|Denver Nuggets|Golden State Warriors|Houston Rockets|LA Clippers|Los Angeles Lakers|Memphis Grizzlies|Minnesota Timberwolves|New Orleans Pelicans|Oklahoma City Thunder|Phoenix Suns|Portland Trail Blazers|Sacramento Kings|San Antonio Spurs|Utah Jazz".split(
    "|",
  );
export function run(D: any, t: number, change: number, home: number) {
  let seed = 20931;
  const rand = () =>
    (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
  const matrix = (data, w) =>
    data.map(
      (v, i) =>
        1 /
        (1 +
          Math.exp(
            -v -
              home * w * Number(Math.floor(i / 30) === t) -
              change *
                w *
                (Number(Math.floor(i / 30) === t) - Number(i % 30 === t)),
          )),
    );
  const reg = matrix(D.reg, D.weights[0]),
    post = matrix(D.post, D.weights[1]),
    wins = D.teams.map((s) => D.rows.find((x) => x.team === s).wins);
  const game = (a, b) => (rand() < post[a * 30 + b] ? a : b);
  function series(a, b) {
    let w = 0;
    for (let k = 0; k < 7; k++)
      w += Number(([0, 1, 4, 6].includes(k) ? game(a, b) : game(b, a)) === a);
    return w >= 4 ? a : b;
  }
  const seeds = D.teams.map((x, i) => i);
  const slots = Array(8).fill(0);
  let qualified = 0,
    sum = 0,
    finals = 0,
    title = 0;
  for (let j = 0; j < 10000; j++) {
    let s = wins.slice();
    for (const [a, b] of D.schedule) s[rand() < reg[30 * a + b] ? a : b]++;
    sum += s[t];
    for (let k = 0; k < 30; k++) s[k] += rand() * 0.0001;
    function conf(start) {
      const a = seeds.slice(start, start + 15).sort((x, y) => s[y] - s[x]);
      let x = game(a[6], a[7]),
        y = game(x === a[6] ? a[7] : a[6], game(a[8], a[9]));
      a[6] = x;
      a[7] = y;
      const slot = a.indexOf(t);
      if (slot >= 0 && slot < 8) {
        qualified++;
        slots[slot]++;
      }
      const better = (l, r) =>
        a.indexOf(l) < a.indexOf(r) ? series(l, r) : series(r, l);
      const q = (k) => series(a[k], a[7 - k]);
      return better(better(q(0), q(3)), better(q(1), q(2)));
    }
    let a = conf(0),
      b = conf(15);
    finals += Number(a === t || b === t);
    title += Number((s[a] > s[b] ? series(a, b) : series(b, a)) === t);
  }
  return [sum, qualified, finals, title, ...slots].map((x) => x / 10000);
}
