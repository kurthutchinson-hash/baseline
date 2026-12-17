import { chromium } from "playwright";
import assert from "node:assert/strict";
const b = await chromium.launch({ channel: "msedge", headless: true });
const url = process.env.URL || "https://baseline.qsaf.net/";
try {
  for (const width of [1440, 390]) {
    const p = await b.newPage({ viewport: { width, height: 940 } });
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text());
    });
    await p.goto(url + "baseline-vs-vegas");
    await p
      .getByText("Insufficient historical data", { exact: true })
      .first()
      .waitFor({ timeout: 10000 });
    await p.waitForTimeout(800);
    await p.screenshot({ path: "../study-" + width + ".png" });
    const tabs = p.locator(".studyTabs button");
    assert.equal(await tabs.count(), 8);
    for (let i = 0; i < 8; i++) {
      await tabs.nth(i).click();
      await p.locator(".study table").first().waitFor({ timeout: 3000 });
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        "overflow " + i,
      );
      if (i === 0) {
        await p.getByLabel("Accuracy metric").selectOption("top3");
        await p.getByRole("checkbox").check();
        await p.getByLabel("Study checkpoint").selectOption("%10");
        await p.getByRole("checkbox").uncheck();
      }
      if (i === 1) {
        await p.getByLabel("Season", { exact: true }).selectOption("2013");
        assert.equal(
          await p.locator(".study table").last().locator("tbody tr").count(),
          30,
        );
      }
      if (i === 2) {
        await p.getByLabel("Study checkpoint").selectOption("pre");
        await p.getByLabel("Calibration model").selectOption("I");
      }
      if (i === 4) await p.getByLabel("Gap threshold").selectOption("2");
      if (i === 5)
        assert.equal(
          await p.locator(".study table").first().locator("tbody tr").count(),
          20,
        );
      if (i === 6)
        assert((await p.locator(".study table tbody tr").count()) > 0);
      if (i === 7) {
        await p.getByLabel("Board date").selectOption("2018-11-02");
        await p.getByText(/Games through 2018-11-01/).waitFor();
        await p.getByLabel("Board date").selectOption("2025-11-10");
        await p.getByText(/Games through 2025-11-09/).waitFor();
        assert.equal(
          await p.locator(".study table").last().locator("tbody tr").count(),
          30,
        );
        const [file] = await Promise.all([
          p.waitForEvent("download"),
          p.getByText("Download dated CSV").click(),
        ]);
        assert.equal(await file.failure(), null);
        await file.saveAs("../dated.csv");
      }
    }
    if (width === 1440)
      for (const text of ["CSV", "JSON"]) {
        const [file] = await Promise.all([
          p.waitForEvent("download", { timeout: 15000 }),
          p.getByRole("link", { name: text, exact: true }).click(),
        ]);
        assert.equal(await file.failure(), null);
      }
    if (width === 390)
      await p.getByLabel("Navigation", { exact: true }).click();
    await p.getByRole("button", { name: "Overview", exact: true }).click();
    await p.locator(".bar").first().waitFor();
    await p.goBack();
    await p.locator(".study").waitFor();
    console.log(width, errors);
    assert.deepEqual(errors, []);
    await p.close();
  }
} finally {
  await b.close();
}
