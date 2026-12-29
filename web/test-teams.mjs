import { chromium } from "playwright";
import assert from "node:assert/strict";
const url = process.env.URL || "https://baseline.qsaf.net/";
const b = await chromium.launch({ channel: "msedge" });
try {
  for (const width of [390, 1440]) {
    const p = await b.newPage({ viewport: { width, height: 900 } });
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.setDefaultTimeout(12000);
    await p.goto(url + "#Shooting-&-Scoring-Efficiency");
    const area = p.locator(".efficiency");
    const select = area.getByRole("combobox", { name: "Team", exact: true });
    await select.waitFor();
    const codes = await select
      .locator("option")
      .evaluateAll((opts) => opts.map((o) => o.value));
    assert.equal(new Set(codes).size, 30);
    const d = await (await p.request.get(url + "api/forecast")).json();
    const games = await (
      await p.request.get(
        url + "eff/2027.json?revision=" + d.freshness.shooting.revision,
      )
    ).json();
    for (const t of codes) {
      await select.selectOption(t);
      assert.equal(
        await area.locator(".lead h2").innerText(),
        "How " + t + " scores",
      );
      const rows = games.data.filter((r) => r[1] === t);
      const sum = (i) => rows.reduce((n, r) => n + r[i], 0);
      assert.equal(
        await area.locator(".lead .kpis strong").first().innerText(),
        ((100 * (sum(7) + 0.5 * sum(9))) / sum(8)).toFixed(1) + "%",
      );
    }
    await area.getByLabel("Conference", { exact: true }).selectOption("East");
    await select.selectOption("MIN");
    assert.equal(
      await area.getByLabel("Conference", { exact: true }).inputValue(),
      "All",
    );
    assert.equal(
      await select.locator("option:checked").innerText(),
      "Minnesota Timberwolves",
    );
    await area.getByLabel("Next team").click();
    assert.notEqual(await select.inputValue(), "MIN");
    await area.getByLabel("Previous team").click();
    assert.equal(await select.inputValue(), "MIN");
    await area.getByText("Reset filters", { exact: true }).click();
    await p.reload();
    await select.waitFor();
    assert.equal(await select.inputValue(), "MIN");
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    assert.deepEqual(errors, []);
    console.log(
      width,
      "PASS all 30 teams and eFG, conference, next/previous, reset, reload",
    );
    await p.close();
  }
} finally {
  await b.close();
}
