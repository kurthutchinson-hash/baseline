import { chromium } from "playwright";
import assert from "node:assert/strict";
import path from "node:path";
const browser = await chromium.launch({ channel: "msedge", headless: true });
const url = process.env.URL || "https://baseline.qsaf.net/";
try {
  for (const width of [1440, 390]) {
    const p = await browser.newPage({
      viewport: { width, height: width === 390 ? 820 : 900 },
      hasTouch: width === 390,
    });
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text());
    });
    if (process.env.LOCAL)
      await p.route("**/*", (r) => {
        const u = new URL(r.request().url());
        const file =
          u.pathname === "/api/forecast"
            ? "../forecast-20261216.json"
            : "dist" + (u.pathname === "/" ? "/index.html" : u.pathname);
        return r.fulfill({ path: path.resolve(file) });
      });
    await p.goto(url + "#Playoff-Simulator");
    const state = p.getByRole("status");
    const table = p.getByRole("table", { name: "Scenario comparison" });
    const done = async () => {
      await state.filter({ hasText: "complete" }).waitFor({ timeout: 6000 });
      assert(await table.isVisible());
    };
    const results = async () =>
      table
        .locator("tbody tr")
        .evaluateAll((rows) =>
          rows.map((r) => [...r.cells].map((x) => x.textContent)),
        );
    const reset = async () => {
      await p.getByRole("button", { name: "Reset" }).click();
      await done();
      assert((await results()).every((r) => r[1] === r[2]));
    };
    await done();
    await p.getByLabel("Team", { exact: true }).selectOption("MIA");
    await done();
    const sliders = p.getByRole("slider");
    for (let i = 0; i < 7; i++) {
      if (i === 6)
        await p.getByLabel("Player scenario").selectOption({ index: 1 });
      const slider = sliders.nth(i);
      await slider.press("End");
      await done();
      const rows = await results();
      console.log(width, i, rows[0], rows[3]);
      assert(
        (+rows[0][2] - Number(rows[0][1])) * ([1, 3].includes(i) ? -1 : 1) > 0,
      );
      if (i === 0) await p.screenshot({ path: "../sim-" + width + ".png" });
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await reset();
    }
    const slider = sliders.first();
    await slider.press("Home");
    await slider.press("End");
    await slider.press("Home");
    await done();
    const before = await results();
    assert(+before[0][2] < +before[0][1]);
    const msg = await state.innerText();
    await p.getByRole("button", { name: "Run 10,000 simulations" }).click();
    await p.waitForFunction(
      (old) => document.querySelector("[role=status]").textContent !== old,
      msg,
    );
    await done();
    assert.deepEqual(before, await results());
    await p.getByLabel("Team", { exact: true }).selectOption("BOS");
    await done();
    assert((await results()).every((r) => r[1] === r[2]));
    assert.deepEqual(errors, []);
    await p.close();
  }
} finally {
  await browser.close();
}
