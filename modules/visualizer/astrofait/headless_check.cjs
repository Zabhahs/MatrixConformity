// Headless check of armillary.html: every sample loads with no page errors, and screenshots of the
// Babylonian samples are written next to this file.
//
//   node headless_check.cjs            (needs the playwright package and its Chromium; python3 serves the folder)
//
// Loads armillary.html with the default data (sphere.sample.json) and with ?src= for each
// armillary.babylonian.{date,place,full}.json, and with both readings of the 1990 birth (the Jyotish
// sphere and the Babylonian full one, switched with t), waits for window.__ready === true, fails on any page
// error, console error or failed request, and writes armillary.babylonian.<frame>.png at 1280x800,
// deviceScaleFactor 1.
"use strict";
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const net = require("net");
const path = require("path");

const DIR = __dirname;
const PAGES = [
  { src: null, shot: null },
  { src: "armillary.babylonian.date.json", shot: "armillary.babylonian.date.png" },
  { src: "armillary.babylonian.place.json", shot: "armillary.babylonian.place.png" },
  { src: "armillary.babylonian.full.json", shot: "armillary.babylonian.full.png" },
  { src: "sphere.sample.json,armillary.babylonian.full.json", shot: null, keys: ["t"] }, // both readings, t switches
];

const freePort = () => new Promise((res, rej) => {
  const s = net.createServer(); s.unref(); s.on("error", rej);
  s.listen(0, "127.0.0.1", () => { const p = s.address().port; s.close(() => res(p)); });
});

async function waitForServer(port, ms) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    const ok = await new Promise(res => { const c = net.connect(port, "127.0.0.1", () => { c.end(); res(true); }); c.on("error", () => res(false)); });
    if (ok) return;
    await new Promise(r => setTimeout(r, 100));
  }
  throw new Error("http server did not start");
}

(async () => {
  const port = await freePort();
  const server = spawn("python3", ["-m", "http.server", String(port), "--bind", "127.0.0.1", "--directory", DIR], { stdio: "ignore" });
  let failed = 0, browser;
  try {
    await waitForServer(port, 10000);
    browser = await chromium.launch();
    for (const pg of PAGES) {
      const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
      const errors = [];
      page.on("pageerror", e => errors.push("pageerror: " + e.message));
      page.on("console", m => { if (m.type() === "error") errors.push("console: " + m.text()); });
      page.on("requestfailed", r => errors.push("requestfailed: " + r.url()));
      page.on("response", r => { if (r.status() >= 400) errors.push(`http ${r.status()}: ${r.url()}`); });
      const url = `http://127.0.0.1:${port}/armillary.html` + (pg.src ? `?src=${encodeURIComponent(pg.src)}` : "");
      await page.goto(url);
      try {
        await page.waitForFunction(() => window.__ready === true || window.__ready === "error", null, { timeout: 30000 });
      } catch (e) { errors.push("timeout waiting for window.__ready"); }
      const ready = await page.evaluate(() => window.__ready);
      if (ready !== true) errors.push("window.__ready = " + JSON.stringify(ready) + ": " + await page.evaluate(() => document.getElementById("err").textContent));
      await page.waitForTimeout(1500); // a few frames, labels placed
      for (const k of pg.keys || []) { await page.keyboard.press(k); await page.waitForTimeout(500); }
      const hud = await page.evaluate(() => document.getElementById("hud").textContent);
      if (pg.shot) await page.screenshot({ path: path.join(DIR, pg.shot) });
      const name = pg.src || "(default) sphere.sample.json";
      if (errors.length) { failed++; console.log(`FAIL ${name}\n  ` + errors.join("\n  ")); }
      else console.log(`ok   ${name}${pg.shot ? "  -> " + pg.shot : ""}\n     ${hud.split("\n").join("\n     ")}`);
      await page.close();
    }
  } catch (e) { failed++; console.log("FAIL " + (e && e.stack || e)); }
  finally {
    if (browser) await browser.close();
    server.kill();
  }
  process.exit(failed ? 1 : 0);
})();
