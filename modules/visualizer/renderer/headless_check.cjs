// headless_check.cjs -- render both sample scenes in headless Chromium (SwiftShader WebGL2),
// fail on any console error or page error, and save screenshots to ./screens/.
// The day / golden / night shots pin the clock (Seattle, 47.6 N 122.3 W: local noon, just before
// sunset, midnight) and render the scene's own scene.armillary (the resolver's chart sphere); they
// also check the controller's timeOfDay() against the expected hour and regionAt() at a few points.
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

const SEATTLE = { lat: 47.6, lon: -122.3 };
const SHOTS0 = [
  // [scene, label, emergence (null = the scene's own), seconds of play before the shot, hour options]
  ["sample_full", "day", null, 3, { clock: "2026-12-10T20:03:00Z", ...SEATTLE, expect: "day" }],
  ["sample_full", "golden", null, 3, { clock: "2026-12-10T23:50:00Z", ...SEATTLE, expect: "golden" }],
  ["sample_full", "night", null, 3, { clock: "2026-12-10T08:00:00Z", ...SEATTLE, expect: "night" }],
  ["sample_full", "night-cover", null, 2, { clock: "2026-12-10T08:00:00Z", ...SEATTLE, expect: "night", fit: "cover" }],
  ["sample_full", "own", null, 3],
  ["sample_full", "membrane", 0.4, 3],
  ["sample_full", "struggle", 1.3, 3],
  ["sample_full", "melt", 2.5, 3],
  ["sample_full", "shake_off", 3.4, 3],
  ["sample_full", "manifest", 5.5, 3],
  ["sample_jyotish_only", "own", null, 3],
  ["sample_jyotish_only", "figure", 4.5, 3],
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
    for (const [scene, label, e, secs, hour] of SHOTS) {
      const page = await browser.newPage({ viewport: { width: 960, height: 600 }, deviceScaleFactor: 1 });
      const mine = [];
      page.on("pageerror", (err) => mine.push("pageerror: " + (err.stack || err.message)));
      page.on("console", (m) => { if (m.type() === "error") mine.push("console.error: " + m.text()); });
      const q = new URLSearchParams({ scene });
      if (e !== null) q.set("e", String(e));
      if (hour) {
        q.set("clock", hour.clock); q.set("lat", String(hour.lat)); q.set("lon", String(hour.lon));
        if (hour.armillary) q.set("armillary", hour.armillary);
        if (hour.fit) q.set("fit", hour.fit);
      }
      await page.goto(`http://127.0.0.1:${port}/modules/visualizer/renderer/index.html?${q}`);
      await page.waitForFunction(() => window.__soulReady === true || document.getElementById("err").textContent, null, { timeout: 60000 });
      await page.waitForTimeout(secs * 1000);
      const info = await page.evaluate(() => ({
        err: document.getElementById("err").textContent,
        stage: document.getElementById("stage").textContent,
        frames: window.__soul ? window.__soul.renderer.frameNo : 0,
        hdr: window.__soul ? window.__soul.renderer.hdr : null,
        glErr: window.__soul ? window.__soul.renderer.gl.getError() : -1,
        tod: window.__soul ? window.__soul.timeOfDay() : null,
        armTris: window.__soul ? window.__soul.renderer.armTris : 0,
        sceneSphere: !!(window.__soul && window.__soul.scene().armillary && window.__soul.scene().armillary.vertices),
        regions: (() => {
          // the soul at the picture's centre, the armillary's top ring, the ground, the far sky corner
          const s = window.__soul;
          if (!s) return null;
          const r = s.renderer, v = r.view, c = r.canvas.getBoundingClientRect();
          if (!v) return null;
          const at = (ix, iy) => {                // internal pixels (origin bottom-left) to client
            const [dx, dy, dw, dh] = v.box, [W, H] = v.res;
            const cx = dx + (ix / W) * dw, cy = dy + (iy / H) * dh;
            return [c.left + cx * (c.width / r.canvas.width), c.top + (r.canvas.height - cy) * (c.height / r.canvas.height)];
          };
          const [W, H] = v.res;
          const top = (() => {                    // projection of the north point of the armillary's horizon ring
            const M = v.armFixedM, p = [-M[0] + M[12], -M[1] + M[13], -M[2] + M[14]];
            const k = [v.vp[0] * p[0] + v.vp[4] * p[1] + v.vp[8] * p[2] + v.vp[12], v.vp[1] * p[0] + v.vp[5] * p[1] + v.vp[9] * p[2] + v.vp[13],
              0, v.vp[3] * p[0] + v.vp[7] * p[1] + v.vp[11] * p[2] + v.vp[15]];
            return [(k[0] / k[3] * 0.5 + 0.5) * W, (k[1] / k[3] * 0.5 + 0.5) * H];
          })();
          const pts = { centre: [W / 2, H * 0.5], ground: [W * 0.5, H * 0.06], armillaryNorth: top, corner: [W * 0.02, H * 0.97] };
          const out = {};
          for (const k in pts) out[k] = s.regionAt(...at(...pts[k]));
          out.outside = s.regionAt(c.left + 1, c.top + c.height - 1);
          return out;
        })(),
      }));
      if (hour && hour.fit === "cover" && info.regions && info.regions.outside === null) mine.push("fit cover: regionAt is null inside the canvas");
      if (hour && hour.expect && info.tod) {
        const w = info.tod, top = ["day", "golden", "night"].reduce((a, b) => (w[b] > w[a] ? b : a));
        if (top !== hour.expect) mine.push(`timeOfDay() says ${top} (${JSON.stringify(w)}), expected ${hour.expect}`);
        if (!(info.armTris > 1000)) mine.push("armillary mesh missing (" + info.armTris + " triangles)");
        if (!info.sceneSphere) mine.push("scene.armillary is missing: the shot fell back to the rings");
      }
      if (info.err) mine.push("page reported: " + info.err);
      if (info.glErr !== 0) mine.push("gl.getError() = 0x" + info.glErr.toString(16));
      if (info.frames < 2) mine.push("only " + info.frames + " frames rendered");
      const file = path.join(OUT, `${scene}-${label}.png`);
      await page.screenshot({ path: file });
      shots++;
      const extra = hour ? `, sun ${info.tod.sunAltitude.toFixed(1)} deg (day ${info.tod.day.toFixed(2)}, golden ${info.tod.golden.toFixed(2)}, night ${info.tod.night.toFixed(2)}), armillary ${info.armTris} tris, regions ${JSON.stringify(info.regions)}` : "";
      console.log(`${scene} ${label}: stage ${info.stage}, ${info.frames} frames, hdr ${info.hdr}${extra}${mine.length ? "\n  " + mine.join("\n  ") : ", no console errors"}`);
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
