import { chromium } from "playwright";
import assert from "node:assert/strict";
const url = process.env.URL || "https://baseline.qsaf.net/";
const browser = await chromium.launch({ channel: "msedge" });
try {
  const p = await browser.newPage({ viewport: { width: 390, height: 900 } });
  p.setDefaultTimeout(10000);
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  const d = await (await p.request.get(url + "api/forecast")).json();
  const { shooting, vegas } = d.freshness;
  const board = d.boards.find(
    (b) => b[0] === vegas.book && b[1] === vegas.updated,
  );
  assert.equal(board[2], shooting.cut);
  assert.equal(Object.keys(board[3]).length, 30);
  const [live, games, players] = await Promise.all(
    ["live", "2027", "players-2027"].map(async (k) =>
      (
        await p.request.get(
          url + "eff/" + k + ".json?revision=" + shooting.revision,
        )
      ).json(),
    ),
  );
  assert.equal(live.cut, d.last);
  assert.equal(players["25"].cut, d.last);
  assert.equal(
    games.data.length,
    d.rows.reduce((n, r) => n + r.gp, 0),
  );
  assert(games.data.every((r) => r[5] === 2 * r[7] + r[9] + r[11]));
  for (const r of d.rows) assert.equal(live.B.rows[r.team].title, r.title);
  await p.goto(url + "#Shooting-&-Scoring-Efficiency");
  const a = p.locator(".efficiency");
  await a.getByLabel("Model version").selectOption("Vegas");
  const raw = (v) => (v > 0 ? 100 / (100 + v) : -v / (100 - v));
  const boston =
    (100 * raw(board[3].BOS)) /
    Object.values(board[3]).reduce((s, v) => s + raw(v), 0);
  await a
    .getByText("DraftKings title " + boston.toFixed(1) + "%", { exact: false })
    .first()
    .waitFor();
  await a.locator(".studyTabs").first().locator("button").nth(8).click();
  await a.getByText("DraftKings · No vig").first().waitFor();
  await p.route("**/api/forecast", (r) =>
    r.fulfill({
      json: {
        ...d,
        freshness: {
          ...d.freshness,
          warnings: ["Vegas odds are stale.", "Shooting data is stale."],
        },
      },
    }),
  );
  await p.reload();
  await p
    .getByRole("alert")
    .filter({ hasText: "Vegas odds are stale." })
    .waitFor();
  assert(
    (await p.getByRole("alert").first().innerText()).includes(
      "Shooting data is stale.",
    ),
  );
  assert.deepEqual(errors, []);
  console.log(
    "PASS",
    d.last,
    games.data.length / 2,
    "games, 30 forecasts and prices, BOS no-vig",
    boston.toFixed(1),
    "% and stale warnings",
  );
} finally {
  await browser.close();
}
