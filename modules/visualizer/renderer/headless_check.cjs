// headless_check.cjs -- render the sample scenes in headless Chromium (SwiftShader WebGL2),
// fail on any console error or page error, and save screenshots to ./screens/.
// The dome-* shots pin the clock at Seattle (47.6 N 122.3 W) and render the scene's own
// scene.armillary (the resolver's chart sphere, with its glyphs) as the dome of the firmament:
//   dome-day     2026-12-10 12:03 PST, local noon
//   dome-golden  2026-12-10 15:50 PST, just before sunset
//   dome-night   2026-12-29 00:00 PST, midnight; the waning gibbous Moon is up in the east (about 11 deg)
//   full-night   the same moment, setView("full") after loading: the camera eases out to the whole globe
//   full-day     local noon, the full view from the start (opts.view)
//   moon-eye-night  the same midnight, a narrower lens on the eastern sky: the Moon and the Eye-moon,
//                   the Eye-moon anchored at its sky place beside the Moon (eye_moon_anchor "moon")
//   eye-moon-day    2026-12-18 13:30 PST: the Eye-moon (75% lit) by day, a pale veil on the cobalt
// The dome shots show the Eye-moon at its default anchor ("fixed"): hung low in the sky behind the
// soul, off to one side, its foot in the haze and the cloud bank; a powder-blue veil by day, a pale
// peach one at the golden hour, a faint silver-blue presence at night.
// The tree-* shots show the soul's rise (tree.js) on every sample scene, at local noon unless named:
//   tree-raised   part-way: lifted, the arms going out, the circle lighting
//   tree-open     risen: the circle and the spheres
//   tree-open-night, tree-open-phone (a 360 x 450 canvas, filled)
// They check the state, that every sphere and a path are found by regionAt() at their own places, and
// print the time one frame takes at rest and in the pose shown (rendered and read back, the median of 7).
// They check the controller's timeOfDay() against the expected hour, view(), skyBodies(), the dome's
// triangle budget, and regionAt() at a few points (the soul, the ground, a sign glyph, the Moon, the
// Eye-moon, the far sky corner).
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
const NOON = "2026-12-10T20:03:00Z", GOLDEN = "2026-12-10T23:50:00Z", MIDNIGHT_MOON = "2026-12-29T08:00:00Z";
const EYE_DAY = "2026-12-18T21:30:00Z";
const DOME_MAX_TRIS = 40000;
// contract keys of style.sky_bodies under review: the values proposed for maps/style.json (and the
// scenes the resolver writes), laid over the sample scenes' own until those carry them
const SHOTS0 = [
  // [scene, label, emergence (null = the scene's own), seconds of play before the shot, hour options]
  ["sample_full", "dome-day", null, 3, { clock: NOON, ...SEATTLE, expect: "day", view: "dome", eyeMoon: true }],
  // golden: the camera turned toward the setting Sun (azimuth about 231): the red disc in the amber sky,
  // the young Moon above it
  ["sample_full", "dome-golden", null, 3, { clock: GOLDEN, ...SEATTLE, expect: "golden", view: "dome", angle: "regard", yaw: -124, eyeMoon: true }],
  ["sample_full", "dome-night", null, 3, { clock: MIDNIGHT_MOON, ...SEATTLE, expect: "night", view: "dome", moonUp: true, bodies: true }],
  ["sample_full", "full-night", null, 1, { clock: MIDNIGHT_MOON, ...SEATTLE, expect: "night", setView: "full", view: "full" }],
  ["sample_full", "full-day", null, 2, { clock: NOON, ...SEATTLE, expect: "day", start: "full", view: "full" }],
  ["sample_full", "moon-eye-night", null, 3, { clock: MIDNIGHT_MOON, ...SEATTLE, expect: "night", view: "dome", moonUp: true, fov: 36, pitch: 8, turn: 0, anchor: "moon", angle: "regard", yaw: -3, bodies: true }],
  ["sample_full", "eye-moon-day", null, 3, { clock: EYE_DAY, ...SEATTLE, expect: "day", view: "dome", angle: "regard", yaw: 13, eyeMoon: true, bodies: true }],
  ["sample_full", "night-cover", null, 2, { clock: MIDNIGHT_MOON, ...SEATTLE, expect: "night", fit: "cover" }],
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
  ...["sample_full", "sample_jyotish_only", "sample_babylonian_only", "sample_babylonian_place"].flatMap((s) => [
    [s, "tree-raised", null, 1, { clock: NOON, ...SEATTLE, tree: 0.55 }],
    [s, "tree-open", null, 1, { clock: NOON, ...SEATTLE, tree: 1 }],
  ]),
  ["sample_full", "tree-open-night", null, 1, { clock: MIDNIGHT_MOON, ...SEATTLE, tree: 1 }],
  ["sample_full", "tree-open-phone", null, 1, { clock: NOON, ...SEATTLE, tree: 1, fit: "cover", size: [360, 450] }],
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
        if (hour.start) q.set("view", hour.start);
        if (hour.fov) q.set("fov", String(hour.fov));
        if (hour.anchor) q.set("anchor", hour.anchor);
        if (hour.pitch !== undefined) q.set("pitch", String(hour.pitch));
        if (hour.turn !== undefined) q.set("turn", String(hour.turn));
        if (hour.angle) q.set("angle", hour.angle);
        if (hour.yaw !== undefined) q.set("yaw", String(hour.yaw));
      }
      await page.goto(`http://127.0.0.1:${port}/modules/visualizer/renderer/index.html?${q}`);
      await page.waitForFunction(() => window.__soulReady === true || document.getElementById("err").textContent, null, { timeout: 60000 });
      if (hour && hour.setView) {
        await page.waitForTimeout(1000);
        await page.evaluate((v) => window.__soul.setView(v), hour.setView);
        const secsView = await page.evaluate(() => window.__soul.renderer.armCfg.full_view_seconds);
        await page.waitForTimeout(secsView * 1000 + 500);
      }
      await page.waitForTimeout(secs * 1000);
      let rise = null;
      if (hour && hour.tree) {
        if (hour.size) {
          await page.setViewportSize({ width: hour.size[0], height: hour.size[1] });
          await page.addStyleTag({ content: "#soul { position: fixed !important; inset: 0; width: 100vw !important; height: 100vh !important; z-index: 9; }" });
          await page.waitForTimeout(500);
        }
        rise = await page.evaluate(async (p) => {
          const s = window.__soul, r = s.renderer, gl = r.gl, px = new Uint8Array(4);
          const cost = () => {
            const ms = [];
            for (let i = 0; i < 8; i++) { const t0 = performance.now(); r.render(s.time, 1 / 30); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); ms.push(performance.now() - t0); }
            return Math.round(ms.slice(1).sort((a, b) => a - b)[3]);
          };
          const wait = async (ok) => { for (let i = 0; i < 600 && !ok(); i++) await new Promise((f) => setTimeout(f, 50)); };
          const rest = cost();
          s.setMode("tree");
          const states = [s.treeState()];
          if (p < 1) r.tree.anim = { from: p, to: 1, start: performance.now(), dur: 1e9 };     // held part-way
          else await wait(() => s.treeState() === "open");
          const n = r.frameNo;
          await wait(() => r.frameNo > n + 12);
          states.push(s.treeState());
          const here = cost(), out = { states, rest, here, missed: [] };
          if (p < 1) return out;
          const v = r.frame, T = r.tree, c = r.canvas.getBoundingClientRect();
          const x = (m, q) => [0, 1, 2, 3].map((i) => m[i] * q[0] + m[4 + i] * q[1] + m[8 + i] * q[2] + m[12 + i]);
          const at = (q) => {
            const k = x(v.vp, x(T.model, q)), [dx, dy, dw, dh] = v.box;
            const cx = dx + (k[0] / k[3] * 0.5 + 0.5) * dw, cy = dy + (k[1] / k[3] * 0.5 + 0.5) * dh;
            return [c.left + cx * c.width / r.canvas.width, c.top + (r.canvas.height - cy) * c.height / r.canvas.height];
          };
          for (const m of T.nodes) { const g = s.regionAt(...at(m.at)); if (g !== "sefirah:" + m.id) out.missed.push([m.id, g]); }
          const l = T.links.find((k) => k.id === "keter-chokhmah"), g = s.regionAt(...at(l.a.at.map((a, i) => (a + l.b.at[i]) / 2)));
          if (g !== "path:" + l.id) out.missed.push([l.id, g]);
          return out;
        }, hour.tree);
        const want = hour.tree < 1 ? "rising,rising" : "rising,open";
        if (rise.states.join() !== want) mine.push(`the rise went ${rise.states.join()}, expected ${want}`);
        if (rise.missed.length) mine.push("regionAt missed " + JSON.stringify(rise.missed));
      }
      // a software GL renders a frame in a second or so: give the slower shots time for a few
      await page.waitForFunction(() => window.__soul && window.__soul.renderer.frameNo >= 3, null, { timeout: 20000 }).catch(() => {});
      const info = await page.evaluate(() => ({
        err: document.getElementById("err").textContent,
        stage: document.getElementById("stage").textContent,
        frames: window.__soul ? window.__soul.renderer.frameNo : 0,
        hdr: window.__soul ? window.__soul.renderer.hdr : null,
        glErr: window.__soul ? window.__soul.renderer.gl.getError() : -1,
        tod: window.__soul ? window.__soul.timeOfDay() : null,
        armTris: window.__soul ? window.__soul.renderer.armTris : 0,
        sceneSphere: !!(window.__soul && window.__soul.scene().armillary && window.__soul.scene().armillary.vertices),
        view: window.__soul ? window.__soul.view() : null,
        bodies: window.__soul ? window.__soul.skyBodies() : null,
        glyphs: !!(window.__soul && window.__soul.scene().armillary && window.__soul.scene().armillary.glyphs),
        regions: (() => {
          const s = window.__soul;
          if (!s) return null;
          const r = s.renderer, v = r.frame, c = r.canvas.getBoundingClientRect();
          if (!v) return null;
          const [W, H] = v.res;
          const at = (ix, iy) => {                // internal pixels (origin bottom-left) to client
            const [dx, dy, dw, dh] = v.box;
            const cx = dx + (ix / W) * dw, cy = dy + (iy / H) * dh;
            return [c.left + cx * (c.width / r.canvas.width), c.top + (r.canvas.height - cy) * (c.height / r.canvas.height)];
          };
          const proj = (p) => {                   // world point to internal pixels, or null off the picture
            const m = v.vp, k = [0, 1, 3].map((i) => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i]);
            if (k[2] <= 0) return null;
            const q = [(k[0] / k[2] * 0.5 + 0.5) * W, (k[1] / k[2] * 0.5 + 0.5) * H];
            return q[0] > 2 && q[0] < W - 2 && q[1] > 2 && q[1] < H - 2 ? q : null;
          };
          // the soul's centre, the ground a few units in front of the soul toward the camera, the
          // top corner of the frame
          const e = v.eye, g = Math.hypot(e[0], e[2]) || 1;
          const pts = { corner: [W * 0.02, H * 0.97] };
          const soul = proj([0, 0.1, 0]);
          if (soul) pts.centre = soul;
          const gx = -e[0] / g * 10 + e[2] / g * 5, gz = -e[2] / g * 10 - e[0] / g * 5;     // beyond the soul, to its side
          const gp = proj([gx, r.terrainH(gx, gz) - 0.05, gz]);
          if (gp && v.full < 0.5) pts.ground = gp;
          // a sign glyph that shows (above the horizon fade, or anywhere in the full view), and not
          // behind a sky body (the bodies are drawn over the dome from inside)
          const R = v.armR, minY = v.full > 0.5 ? -2 : Math.sin(((r.armCfg.horizon_fade_deg || 25) * 0.6) * Math.PI / 180);
          const behindBody = (w) => {
            if (!v.bodies || v.full > 0.5) return false;
            const d = [w[0] - v.eye[0], w[1] - v.eye[1], w[2] - v.eye[2]], l = Math.hypot(...d);
            return ["moon", "eye_moon"].some((k) => {
              const b = v.bodies[k];
              if (!b || !b.visible) return false;
              const c = (d[0] * b.dir[0] + d[1] * b.dir[1] + d[2] * b.dir[2]) / l;
              return Math.acos(Math.max(-1, Math.min(1, c))) * 180 / Math.PI < b.radius_deg * 1.15;
            });
          };
          for (const g of r.armGlyphPick || []) {
            const w = [g.c[0] * R, g.c[1] * R, g.c[2] * R];
            const q = g.c[1] > minY && !behindBody(w) ? proj(w) : null;
            if (q) { pts.glyph = q; break; }
          }
          // else a ring or tick that shows: the midpoint of a fixed-frame segment high enough
          if (!pts.glyph) for (const [A, B] of r.armPick.fixed) {
            const m = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2];
            const q = m[1] > minY && !behindBody([m[0] * R, m[1] * R, m[2] * R]) ? proj([m[0] * R, m[1] * R, m[2] * R]) : null;
            if (q) { pts.glyph = q; break; }
          }
          if (v.bodies) for (const k of ["moon", "eye_moon"]) {
            const b = v.bodies[k];
            const q = b.visible ? proj([v.eye[0] + b.dir[0] * 1000, v.eye[1] + b.dir[1] * 1000, v.eye[2] + b.dir[2] * 1000]) : null;
            if (q) pts[k] = q;
          }
          const out = {};
          for (const k in pts) out[k] = s.regionAt(...at(...pts[k]));
          // a dome line may cross a body's centre (the dome is in front): try a few points on its face
          for (const k of ["moon", "eye_moon"]) {
            if (!pts[k] || out[k] === k) continue;
            const rpx = (v.bodies[k].radius_deg * Math.PI / 180) / v.fovy * H * 0.5;
            for (const [ox, oy] of [[0.4, 0], [-0.4, 0], [0, 0.4], [0, -0.4], [0.3, 0.3], [-0.3, -0.3]]) {
              const hit = s.regionAt(...at(pts[k][0] + ox * rpx, pts[k][1] + oy * rpx));
              if (hit === k) { out[k] = k; break; }
            }
          }
          out.outside = s.regionAt(c.left + 1, c.top + c.height - 1);
          return out;
        })(),
      }));
      if (hour && hour.fit === "cover" && info.regions && info.regions.outside === null) mine.push("fit cover: regionAt is null inside the canvas");
      if (hour && hour.expect && info.tod) {
        const w = info.tod, top = ["day", "golden", "night"].reduce((a, b) => (w[b] > w[a] ? b : a));
        if (top !== hour.expect) mine.push(`timeOfDay() says ${top} (${JSON.stringify(w)}), expected ${hour.expect}`);
        if (!(info.armTris > 1000)) mine.push("armillary mesh missing (" + info.armTris + " triangles)");
        if (info.armTris > DOME_MAX_TRIS) mine.push(`dome over budget: ${info.armTris} triangles`);
        if (!info.sceneSphere) mine.push("scene.armillary is missing: the shot fell back to the rings");
        if (!info.glyphs) mine.push("scene.armillary.glyphs is missing");
        const rg = info.regions || {};
        if (hour.view && info.view !== hour.view) mine.push(`view() is ${info.view}, expected ${hour.view}`);
        if (hour.view === "dome") {
          if (rg.glyph !== "armillary") mine.push(`regionAt on a sign glyph is ${rg.glyph}, expected armillary`);
          // (a narrow lens on the sky may leave the soul and the ground out of the frame)
          if (rg.ground !== undefined && rg.ground !== "base") mine.push(`regionAt on the ground is ${rg.ground}, expected base`);
          if (rg.centre !== undefined && rg.centre !== "form" && rg.centre !== "metal") mine.push(`regionAt on the soul is ${rg.centre}, expected form`);
          if (rg.centre === undefined && !hour.fov) mine.push("the soul is out of the frame");
        }
        if (hour.moonUp && !(info.bodies && info.bodies.moon.altitude > 0)) mine.push("the Moon is not up: " + JSON.stringify(info.bodies && info.bodies.moon));
        if (hour.bodies) {
          if (rg.moon !== "moon") mine.push(`regionAt on the Moon is ${rg.moon}, expected moon`);
        }
        if (hour.moonUp && !rg.moon) {
          mine.push("the Moon is up but not in the frame");
        }
        if (hour.bodies || hour.eyeMoon) {
          if (rg.eye_moon !== "eye_moon") mine.push(`regionAt on the Eye-moon is ${rg.eye_moon}, expected eye_moon`);
        }
      }
      if (info.err) mine.push("page reported: " + info.err);
      if (info.glErr !== 0) mine.push("gl.getError() = 0x" + info.glErr.toString(16));
      if (info.frames < 2) mine.push("only " + info.frames + " frames rendered");
      const file = path.join(OUT, `${scene}-${label}.png`);
      await page.screenshot({ path: file });
      shots++;
      const mo = info.bodies && info.bodies.moon;
      const extra = rise ? `, a frame ${rise.rest} ms at rest, ${rise.here} ms ${hour.tree < 1 ? "raised" : "open"}` : hour ? `, sun ${info.tod.sunAltitude.toFixed(1)} deg (day ${info.tod.day.toFixed(2)}, golden ${info.tod.golden.toFixed(2)}, night ${info.tod.night.toFixed(2)}), view ${info.view}, dome ${info.armTris} tris`
        + (mo ? `, moon alt ${mo.altitude.toFixed(1)} az ${mo.azimuth.toFixed(1)} lit ${(mo.illumination * 100).toFixed(0)}% ${mo.waxing ? "waxing" : "waning"}` : "")
        + `, regions ${JSON.stringify(info.regions)}` : "";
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
