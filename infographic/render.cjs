#!/usr/bin/env node
/*
 * Renders ai-governance-with-ibm.html to a 2400x3000 PNG and JPEG (for LinkedIn)
 * and a vector PDF. Run from anywhere:   node infographic/render.cjs
 * Needs Playwright with Chromium:  npm i -D playwright && npx playwright install chromium
 */
const path = require("path");
const { chromium } = require("playwright");

const SRC = path.join(__dirname, "ai-governance-with-ibm.html");
const out = (ext) => path.join(__dirname, `ai-governance-with-ibm.${ext}`);

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 2 });
  const problems = [];
  page.on("pageerror", (e) => problems.push(`page error: ${e.message}`));
  page.on("console", (m) => { if (m.type() === "error") problems.push(`console: ${m.text()}`); });

  await page.goto("file://" + SRC);
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 20000 });

  // Flag any label that no longer fits its box after an edit.
  const overflow = await page.evaluate(() =>
    [...document.querySelectorAll(".pill, .tab, .cpill, .hub h3, .hub p, .card h4, .card li, .proof b, .proof span, .chip b, .chip small, h1")]
      .filter((el) => el.scrollWidth > el.clientWidth + 0.5)
      .map((el) => `"${el.textContent.trim()}" is ${el.scrollWidth - el.clientWidth}px too wide`)
      .concat([...document.querySelectorAll("svg.sub text")]
        .filter((t) => t.getComputedTextLength() > t.ownerSVGElement.width.baseVal.value - 2)
        .map((t) => `"${t.textContent.trim()}" is wider than its SVG box`))
  );
  problems.push(...overflow.map((o) => `overflow: ${o}`));

  const clip = { x: 0, y: 0, width: 1200, height: 1500 };
  await page.screenshot({ path: out("png"), clip });
  await page.screenshot({ path: out("jpg"), clip, type: "jpeg", quality: 92 });
  await page.pdf({ path: out("pdf"), printBackground: true, preferCSSPageSize: true });
  await browser.close();

  if (problems.length) {
    console.error(problems.join("\n"));
    process.exitCode = 1;
  }
  console.log(`Wrote ${out("png")}, ${out("jpg")} and ${out("pdf")}`);
})();
