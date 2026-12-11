// headless_check.cjs -- render the sample scenes in headless Chromium (SwiftShader WebGL2),
// fail on any console error or page error, and save screenshots to ./screens/.
//
//   NODE_PATH=$(npm root -g) node modules/visualizer/renderer/headless_check.cjs [--gl=swiftshader|angle]
//
// Needs the playwright package and its Chromium (npx playwright install chromium).

const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "../../..");
const OUT = path.join(__dirname, "screens");
const GL = (process.argv.find((a) => a.startsWith("--gl=")) || "--gl=swiftshader").slice(5);
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".glsl": "text/plain", ".css": "text/css", ".png": "image/png" };

const SHOTS0 = [
  // [scene, label, emergence (null = the scene's own), seconds of play before the shot]
  ["sample_full", "own", null, 3],
  ["sample_full", "membrane", 0.4, 3],
  ["sample_full", "struggle", 1.3, 3],
  ["sample_full", "melt", 2.5, 3],
  ["sample_full", "shake_off", 3.4, 3],
  ["sample_full", "manifest", 5.5, 3],
  ["sample_jyotish_only", "own", null, 3],
  ["sample_jyotish_only", "figure", 4.5, 3],
  ["sample_babylonian_only", "own", null, 3],
  ["sample_babylonian_only", "figure", 4.5, 3],
  ["sample_babylonian_place", "own", null, 3],
  ["sample_babylonian_place", "figure", 4.5, 3],
];
const SHOTS = process.env.ONLY ? SHOTS0.filter((s) => (s[0] + "-" + s[1]).includes(process.env.ONLY)) : SHOTS0;

function serve() {
  const server = http.createServer((req, res) => {
    const u = decodeURIComponent(new URL(req.url, "http://x").pathname);
    const f = path.join(ROOT, u);
    if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { "content-type": TYPES[path.extname(f)] || "application/octet-stream" });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok) => server.listen(0, "127.0.0.1", () => ok(server)));
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const server = await serve();
  const port = server.address().port;
  const browser = await chromium.launch({ args: ["--use-gl=" + GL, "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const errors = [];
  let shots = 0;
  try {
    for (const [scene, label, e, secs] of SHOTS) {
      const page = await browser.newPage({ viewport: { width: 960, height: 600 }, deviceScaleFactor: 1 });
      const mine = [];
      page.on("pageerror", (err) => mine.push("pageerror: " + (err.stack || err.message)));
      page.on("console", (m) => { if (m.type() === "error") mine.push("console.error: " + m.text()); });
      const q = new URLSearchParams({ scene });
      if (e !== null) q.set("e", String(e));
      await page.goto(`http://127.0.0.1:${port}/modules/visualizer/renderer/index.html?${q}`);
      await page.waitForFunction(() => window.__soulReady === true || document.getElementById("err").textContent, null, { timeout: 60000 });
      await page.waitForTimeout(secs * 1000);
      const info = await page.evaluate(() => ({
        err: document.getElementById("err").textContent,
        stage: document.getElementById("stage").textContent,
        frames: window.__soul ? window.__soul.renderer.frameNo : 0,
        hdr: window.__soul ? window.__soul.renderer.hdr : null,
        glErr: window.__soul ? window.__soul.renderer.gl.getError() : -1,
      }));
      if (info.err) mine.push("page reported: " + info.err);
      if (info.glErr !== 0) mine.push("gl.getError() = 0x" + info.glErr.toString(16));
      if (info.frames < 2) mine.push("only " + info.frames + " frames rendered");
      const file = path.join(OUT, `${scene}-${label}.png`);
      await page.screenshot({ path: file });
      shots++;
      console.log(`${scene} ${label}: stage ${info.stage}, ${info.frames} frames, hdr ${info.hdr}${mine.length ? "\n  " + mine.join("\n  ") : ", no console errors"}`);
      errors.push(...mine.map((m) => `${scene}/${label}: ${m}`));
      await page.close();
    }
  } finally {
    await browser.close();
    server.close();
  }
  console.log(`${shots} screenshots in ${OUT}`);
  if (errors.length) { console.error(errors.length + " error(s)"); process.exit(1); }
})().catch((e) => { console.error(e); process.exit(1); });
