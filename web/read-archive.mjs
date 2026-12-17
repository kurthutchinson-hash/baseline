import { chromium } from "playwright";
import { writeFile } from "node:fs/promises";
const url =
  "https://w.genai.sportradar.com/w/UyXmvRQgs6RaVI6bv4Gw?season_id=sr%3Astage%3A1285547";
const browser = await chromium.launch({ channel: "msedge" });
try {
  const page = await browser.newPage({
    viewport: { width: 1280, height: 720 },
  });
  await page.goto(url, { waitUntil: "domcontentloaded" });
  const all = { url, retrieved: new Date().toISOString(), series: {} };
  for (const label of ["Top 8", "#9 to 16", "#17 to 30"]) {
    await page.getByText(label, { exact: true }).click();
    await page.waitForTimeout(600);
    const x = await page
      .locator("svg circle[cx]")
      .evaluateAll((c) =>
        Array.from(new Set(c.map((v) => +v.getAttribute("cx")))).sort(
          (a, b) => a - b,
        ),
      );
    console.log(label, x.length, x.slice(0, 3), x.slice(-3));
    const rows = [];
    for (const n of x.length === 38
      ? x
      : Array.from({ length: 38 }, (_, i) => 72 + (i * 1188) / 37)) {
      await page.mouse.move(Math.min(1259, Math.max(73, n)), 280);
      await page.waitForTimeout(55);
      rows.push(await page.locator("body").innerText());
    }
    console.log(rows[10].slice(-600));
    all.series[label] = rows;
  }
  await writeFile("../research/sportradar.json", JSON.stringify(all));
} finally {
  await browser.close();
}
