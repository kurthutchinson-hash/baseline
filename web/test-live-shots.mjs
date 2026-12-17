import { chromium } from "playwright";
import assert from "node:assert/strict";
const browser = await chromium.launch({ channel: "msedge", headless: true });
const url = process.env.URL || "https://baseline.qsaf.net/";
try {
  for (const width of [390, 1440]) {
    const p = await browser.newPage({ viewport: { width, height: 900 } });
    const errors = [];
    p.on("pageerror", (e) => {
      console.log(e.message);
      errors.push(e.message);
    });
    p.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text());
    });
    p.setDefaultTimeout(10000);
    const data = await (await p.request.get(url + "api/forecast")).json();
    const lab = data.shootingLab;
    assert.equal(lab.cut, data.last);
    assert.equal(lab.trials, 50000);
    const nav = async (name) => {
      if (width < 1000)
        await p.getByLabel("Navigation", { exact: true }).click();
      await p.locator("nav").getByRole("button", { name, exact: true }).click();
    };
    const fit = async () =>
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        "overflow " + p.url(),
      );
    await p.goto(url);
    const mode = p.getByLabel("Forecast model");
    assert.equal(await mode.inputValue(), "base");
    const original = await p.locator(".heroNum").innerText();
    for (const id of ["growth", "skill", "both"]) {
      await mode.selectOption(id);
      const teams = Object.values(lab.models[id]);
      assert.equal(teams.length, 30);
      const best = Math.max(...teams.map((x) => x.title));
      assert(
        (await p.locator(".heroNum").innerText()).includes(
          (100 * best).toFixed(1) + "%",
        ),
      );
      await fit();
    }
    await mode.selectOption("base");
    assert.equal(await p.locator(".heroNum").innerText(), original);
    await nav("Shooting & Scoring Efficiency");
    await p.getByText("Shooting Lab · SL-1", { exact: true }).click();
    await p.getByText("Live model replay", { exact: false }).waitFor();
    await p.getByLabel("Compare with Baseline").selectOption("growth");
    assert.equal(
      await p.locator(".shots table").first().locator("tbody tr").count(),
      30,
    );
    await fit();
    await p.getByText("Open championship forecast", { exact: false }).click();
    assert.equal(await mode.inputValue(), "growth");
    const [file] = await Promise.all([
      p.waitForEvent("download"),
      p.getByText("Export CSV").first().click(),
    ]);
    const csv = await (
      await import("node:fs/promises")
    ).readFile(await file.path(), "utf8");
    assert.equal(csv.trim().split("\n").length, 31);
    for (const line of csv.trim().split("\n").slice(1)) {
      const fields = line.replaceAll('"', "").split(",");
      assert.equal(Number(fields[7]), lab.models.growth[fields[0]].title);
    }
    await p.locator("tbody tr button").first().click();
    assert.equal(await mode.inputValue(), "growth");
    await nav("Shooting & Scoring Efficiency");
    await p.getByText("Shooting Lab · SL-1", { exact: true }).click();
    for (const name of ["Historical tests", "Team explorer", "Shot quality"]) {
      await p.getByRole("button", { name, exact: true }).click();
      if (name === "Historical tests") {
        await p
          .getByRole("combobox", { name: "Checkpoint" })
          .selectOption("10");
        await p.getByLabel("Future sample").selectOption("next");
        assert.equal(await p.locator(".shots tbody tr").count(), 10);
      }
      if (name === "Team explorer") {
        await p.locator(".shots .shots").getByLabel("Season").selectOption("2012");
        await p.locator(".shots .shots").getByLabel("Team").selectOption("MIA");
        assert(
          (await p.locator(".shots .shots").innerText()).includes("NBA champions"),
        );
      }
      await fit();
      assert(!/NaN|undefined/.test(await p.locator(".shots .shots").innerText()));
    }
    await p.reload();
    await p.getByText("Shooting Lab · SL-1", { exact: true }).click();
    await p.getByText("Live model replay", { exact: false }).waitFor();
    await nav("Overview");
    assert.equal(await mode.inputValue(), "base");
    assert.deepEqual(errors, []);
    console.log("PASS live shooting", width, lab.version, lab.cut);
    await p.close();
  }
} finally {
  await browser.close();
}

