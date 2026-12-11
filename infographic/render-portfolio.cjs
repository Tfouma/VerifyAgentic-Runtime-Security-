#!/usr/bin/env node
/*
 * Renders ibm-ai-portfolio.html to
 *   ibm-ai-portfolio.png and .jpg   the still map, 2400 x 3600
 *   ibm-ai-portfolio.mp4            the animated flow for LinkedIn, 1080 x 1620, two seamless loops
 *
 * Run from anywhere:   node infographic/render-portfolio.cjs            (still + video)
 *                      node infographic/render-portfolio.cjs --no-video (still only)
 * Needs Playwright with Chromium (npm i -D playwright && npx playwright install chromium),
 * and ffmpeg on the PATH for the video.
 *
 * The video is not a screen recording: every frame is rendered by seeking the page's
 * animation clock to an exact time, so motion is smooth and the loop is seamless.
 */
const path = require("path");
const { spawn, spawnSync } = require("child_process");
const { chromium } = require("playwright");

const NAME = "ibm-ai-portfolio";
const SRC = path.join(__dirname, `${NAME}.html`);
const out = (ext) => path.join(__dirname, `${NAME}.${ext}`);
const FPS = 30;
const LOOPS = 2;
const CAPTURE_SCALE = 1.8;        // frames are captured at 2160 x 3240, then downscaled for sharp text
const WIDTH = 1080, HEIGHT = 1620;
const CLIP = { x: 0, y: 0, width: 1200, height: 1800 };
const LABELS = [".pill", ".tab", ".tab .t1", ".tab .t2", ".cpill", ".hub h3", ".hub p", ".qcard h4", ".pcol b",
  ".ocol h4", ".ocol li", ".ocard b", ".chip b", ".chip small", "h1", ".tagline", ".pos h3"].join(", ");

async function open(browser, mode, scale, problems) {
  const page = await browser.newPage({ viewport: { width: 1200, height: 1800 }, deviceScaleFactor: scale });
  page.on("pageerror", (e) => problems.push(`page error: ${e.message}`));
  page.on("console", (m) => { if (m.type() === "error") problems.push(`console: ${m.text()}`); });
  await page.goto(`file://${SRC}?${mode}`);
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 20000 });
  return page;
}

(async () => {
  const problems = [];
  const wantVideo = !process.argv.includes("--no-video");
  const haveFfmpeg = spawnSync("ffmpeg", ["-version"]).status === 0;
  const browser = await chromium.launch();

  // 1. The still map, with the flow layer switched off.
  const still = await open(browser, "still", 2, problems);
  const overflow = await still.evaluate((sel) =>
    [...document.querySelectorAll(sel)]
      .filter((el) => el.scrollWidth > el.clientWidth + 0.5)
      .map((el) => `"${el.textContent.trim()}" is ${el.scrollWidth - el.clientWidth}px too wide`)
      .concat([...document.querySelectorAll("svg.sub text")]
        .filter((t) => t.getComputedTextLength() > t.ownerSVGElement.width.baseVal.value - 2)
        .map((t) => `"${t.textContent.trim()}" is wider than its SVG box`)), LABELS);
  problems.push(...overflow.map((o) => `overflow: ${o}`));
  await still.screenshot({ path: out("png"), clip: CLIP });
  await still.screenshot({ path: out("jpg"), clip: CLIP, type: "jpeg", quality: 90 });
  await still.close();
  console.log(`Wrote ${out("png")} and ${out("jpg")}`);

  // 2. The animated flow, frame by frame.
  if (wantVideo && !haveFfmpeg) problems.push("ffmpeg was not found on the PATH, so the video was skipped");
  if (wantVideo && haveFfmpeg) {
    const page = await open(browser, "capture", CAPTURE_SCALE, problems);
    const period = await page.evaluate(() => window.__P);
    const frames = Math.round(period * LOOPS * FPS);
    const ff = spawn("ffmpeg", ["-y", "-loglevel", "error",
      "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-",
      "-vf", `scale=${WIDTH}:${HEIGHT}:flags=lanczos,format=yuv420p`,
      "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-profile:v", "high", "-level", "4.0",
      "-r", String(FPS), "-movflags", "+faststart", out("mp4")], { stdio: ["pipe", "inherit", "inherit"] });
    const finished = new Promise((resolve, reject) => {
      ff.on("error", reject);
      ff.on("close", (code) => (code === 0 ? resolve() : reject(new Error(`ffmpeg exited with code ${code}`))));
    });
    for (let i = 0; i < frames; i++) {
      await page.evaluate((t) => new Promise((r) => { window.__seek(t); requestAnimationFrame(() => requestAnimationFrame(r)); }), i / FPS);
      const jpg = await page.screenshot({ type: "jpeg", quality: 94, clip: CLIP });
      if (!ff.stdin.write(jpg)) await new Promise((r) => ff.stdin.once("drain", r));
      if (i % 30 === 0) process.stdout.write(`\rRendering frame ${i + 1} of ${frames}`);
    }
    ff.stdin.end();
    await finished;
    process.stdout.write("\n");
    console.log(`Wrote ${out("mp4")} (${frames} frames, ${(frames / FPS).toFixed(1)} s)`);
  }
  await browser.close();

  if (problems.length) {
    console.error(problems.join("\n"));
    process.exitCode = 1;
  }
})();
