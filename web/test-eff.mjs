import { chromium } from "playwright";
import assert from "node:assert/strict";
import path from "node:path";
import { readFile } from "node:fs/promises";
const url = process.env.URL || "https://baseline.qsaf.net/";
const browser = await chromium.launch({ channel: "msedge" });
try {
  for (const width of [1440, 390]) {
    const p = await browser.newPage({ viewport: { width, height: 960 } }),
      bad = [];
    if (process.env.PREVIEW)
      await p.route(url + "**", async (r) => {
        const f = new URL(r.request().url()).pathname;
        if (f.startsWith("/api/")) return r.continue();
        return r.fulfill({
          path: path.resolve("dist", f === "/" ? "index.html" : f.slice(1)),
        });
      });
    p.on("pageerror", (e) => {
      bad.push(e.message);
      console.log(e.message);
    });
    p.on("console", (m) => {
      if (m.type() === "error") bad.push(m.text());
    });
    p.setDefaultTimeout(15000);
    await p.goto(url + "#Shooting-&-Scoring-Efficiency");
    const area = p.locator(".efficiency");
    const tab = (i) =>
      area.locator(".studyTabs").first().locator("button").nth(i).click();
    const choose = (label, value) =>
      area
        .getByRole("combobox", { name: label, exact: true })
        .selectOption(value);
    const check = async (i) => {
      assert.deepEqual(bad, []);
      const body = await area.innerText();
      assert(!/NaN|undefined|Infinity/.test(body), body.slice(-350));
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        "overflow " + i,
      );
      console.log(width, i, await area.locator("table").count());
    };
    await area.locator("table").first().waitFor();
    await p.screenshot({ path: "../eff/view-" + width + ".png" });
    for (let i = 0; i < 10; i++) {
      await tab(i);
      if (i === 2 || i === 8) {
        await area
          .getByText("Export scenario JSON", { exact: false })
          .or(area.getByText("Scenario JSON", { exact: false }))
          .first()
          .waitFor();
        if (i === 2) {
          const [f] = await Promise.all([
            p.waitForEvent("download"),
            area.getByText("Scenario JSON").click(),
          ]);
          const r = JSON.parse(await readFile(await f.path(), "utf8"));
          assert.equal(r.rows.length, 12);
          assert.equal(r.sweep.length, 9);
          assert(Math.abs(r.sweep[6].change - r.sweep[6].att * 0.15) < 0.001);
          const live = await (
            await p.request.get(url + "eff/live.json")
          ).json();
          for (const [index, model] of [
            [0, "B"],
            [1, "A"],
            [4, "C"],
          ])
            assert.equal(r.rows[index].title, live[model].rows.BOS.title);
          assert(
            r.rows[5].title < r.rows[0].title &&
              r.rows[6].title > r.rows[0].title,
          );
          await f.saveAs("../eff/BOS-scenarios.json");
          console.log(
            "BOS",
            r.rows.slice(0, 9).map((x) => x.title),
          );
          await choose("Offense mode", "Adaptive offense");
          await choose("Sensitivity", "mix");
          await area.getByText("Scenario JSON").waitFor();
        }
      }
      if (i === 4) await choose("Cold-game threshold", "five");
      if (i === 8) await choose("Model version", "C");
      if (i === 9) {
        await choose("Outcome", "playoffs");
        await choose("Study scope", "point");
        await choose("Chart metric", "loss");
        await choose("Five teams per season and checkpoint", "highdep");
      }
      await check(i);
    }
    await tab(0);
    await choose("Season", "2012");
    await area.locator("table").first().waitFor();
    await choose("Checkpoint", "10");
    await choose("Conference", "West");
    await choose("Team", "SAS");
    await choose("Venue", "Away");
    await check("2012");
    await choose("Phase", "Playoffs");
    await check("playoffs");
    await tab(8);
    await check("historic");
    await tab(10);
    await area.getByText("Live model replay", { exact: false }).waitFor();
    await check("SL1");
    await p.close();
  }
} finally {
  await browser.close();
}
