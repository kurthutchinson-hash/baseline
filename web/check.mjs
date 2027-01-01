import { chromium } from "playwright";
import assert from "node:assert/strict";
const b = await chromium.launch({ channel: "msedge", headless: true });
try {
  for (const width of [1440, 390]) {
    const p = await b.newPage({ viewport: { width, height: 940 } });
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("console", (m) => {
      if (m.type() !== "error") return;
      const u = (m.location() && m.location().url) || "";
      if (/\/api\/(articles|config|article\/)/.test(u)) return;
      errors.push(m.text());
    });
    await p.goto(process.env.URL || "http://10.11.12.6:8095/");
    await p.waitForSelector("h1", { timeout: 10000 });
    await p.waitForTimeout(900);
    await p.screenshot({ path: "../check" + width + ".png" });
    assert.equal(await p.locator(".bar").count(), 10);
    await p.getByLabel("Metric", { exact: true }).selectOption("finals");
    await p.getByRole("button", { name: "East", exact: true }).click();
    await p.getByRole("button", { name: "All", exact: true }).click();
    await p.getByLabel("Change theme").click();
    if (width >= 1000) {
      await p.getByRole("button", { name: "Analysis", exact: true }).click();
      await p.getByRole("heading", { level: 1, name: "Analysis" }).waitFor({ timeout: 3000 });
      await p.getByRole("button", { name: "Teams", exact: true }).click();
      await p.getByRole("heading", { level: 1, name: "Teams" }).waitFor({ timeout: 3000 });
      await p.getByRole("link", { name: "Miami Heat" }).first().click();
    } else {
      await p.goto((process.env.URL || "http://10.11.12.6:8095/") + "analysis");
      await p.getByRole("heading", { level: 1, name: "Analysis" }).waitFor({ timeout: 3000 });
      await p.goto((process.env.URL || "http://10.11.12.6:8095/") + "teams");
      await p.getByRole("heading", { level: 1, name: "Teams" }).waitFor({ timeout: 3000 });
      await p.goto((process.env.URL || "http://10.11.12.6:8095/") + "teams/miami-heat");
    }
    await p.getByRole("heading", { level: 1, name: "Miami Heat" }).waitFor({ timeout: 3000 });
    assert((await p.locator(".team .mini tr").count()) > 0, "team table");
    assert(
      await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      "team page overflow",
    );
    await p.goto(process.env.URL || "http://10.11.12.6:8095/");
    await p.waitForSelector("h1");
    for (let i = 1; i < 10; i++) {
      if (width < 1000)
        await p.getByLabel("Navigation", { exact: true }).click();
      let btn = p.locator("nav button").nth(i + 2);
      const name = await btn.textContent();
      await btn.click();
      await p
        .getByRole("heading", { level: 1, name, exact: true })
        .waitFor({ timeout: 3000 });
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        name + " overflow",
      );
      if (i === 2) await p.getByRole("checkbox").uncheck();
      if (i === 4) {
        await p.getByRole("searchbox").fill("Doncic");
        assert((await p.locator("tbody tr").count()) > 0);
      }
      if (i === 6) await p.getByRole("checkbox").check();
      if (i === 7) {
        await p.locator("input[type=range]").first().press("ArrowRight");
        await p.getByText("Run 10,000 simulations").click();
        await p
          .getByRole("status")
          .filter({ hasText: "paired simulations" })
          .waitFor();
        console.log(
          await p
            .getByRole("table", { name: "Scenario comparison" })
            .innerText(),
        );
      }
    }
    console.log(width, errors);
    assert.deepEqual(errors, []);
    await p.close();
  }
} finally {
  await b.close();
}
