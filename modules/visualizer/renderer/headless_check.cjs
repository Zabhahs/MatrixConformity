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
// The garden-* shots lay a garden into sample_full (at local noon but for the night one), made by the
// resolver's own build() (python3) for 1, 30 and 365 days, on a desktop and a phone-sized page. They
// check the plant cap, the idle motion, that reduced motion stops it, and that a scene without a garden
// draws none, and they print the frame time with and without the garden.
// The garden view check sets the gardens of VIEW_SEEDS accounts into two scenes (a clear soul and a wide, hazy
// one) and projects them with the renderer's own camera: on day 1 the plant must stand inside the opening shot
// (t = 0) and clear of the soul, on a desktop and two phone frames; at day 365 every plant and creature must be
// in frame. It prints the shares, and the share of plants seen from the camera's other angles.
//
//   NODE_PATH=$(npm root -g) node modules/visualizer/renderer/headless_check.cjs [--gl=swiftshader|angle]
//
// Needs the playwright package and its Chromium (npx playwright install chromium).

const http = require("http");
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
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
const GARDEN_SEED = "sample-21";
const VIEW_SEEDS = 3000;
const PHONE = { width: 390, height: 844 };
const VIEWS = [["desktop", { width: 1280, height: 900 }], ["phone", PHONE], ["phone 4:5", { width: 390, height: 707 }]];     // the last: the canvas shape of the app's Soul screen on a phone (this page's bar takes 219)
const GARDENS0 = [                  // [label, days, page size, clock]
  ["garden-day-1", 1, null, NOON],
  ["garden-day-30", 30, null, NOON],
  ["garden-day-365", 365, null, NOON],
  ["garden-day-365-night", 365, null, MIDNIGHT_MOON],
  ["garden-day-1-phone", 1, PHONE, NOON],
  ["garden-day-365-phone", 365, PHONE, NOON],
];
const GARDENS = GARDENS0.filter((g) => !process.env.ONLY || ("sample_full-" + g[0]).includes(process.env.ONLY));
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

// scene.garden for the first `days` days of 2026, one login a day, from resolver/garden.py
function gardenFor(days, seeds = [GARDEN_SEED]) {
  const code = `import json, sys, datetime as d
from visualizer.resolver import garden
n = int(sys.argv[1])
dates = [(d.date(2026, 1, 1) + d.timedelta(i)).isoformat() for i in range(n)]
cap = garden.load()["density"]
print(json.dumps({"gardens": [garden.build({"seed": s, "days": dates, "streak": n}) for s in sys.argv[2].split(",")], "cap": cap["daily"] + 3 * cap["each_specialty"]}))`;
  return JSON.parse(execFileSync("python3", ["-c", code, String(days), seeds.join(",")], { cwd: path.join(ROOT, "modules"), maxBuffer: 1 << 26 }));
}

async function gardenShot(browser, port, [label, days, phone, clock]) {
  const { gardens: [garden], cap } = gardenFor(days);
  const page = await browser.newPage({ viewport: phone || { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  const mine = [];
  page.on("pageerror", (err) => mine.push("pageerror: " + (err.stack || err.message)));
  page.on("console", (m) => { if (m.type() === "error") mine.push("console.error: " + m.text()); });
  await page.emulateMedia({ reducedMotion: "reduce" });
  const q = new URLSearchParams({ scene: "sample_full", clock, t: "3", paused: "1", lat: String(SEATTLE.lat), lon: String(SEATTLE.lon) });
  if (phone) q.set("fit", "cover");
  await page.goto(`http://127.0.0.1:${port}/modules/visualizer/renderer/index.html?${q}`);
  await page.waitForFunction(() => window.__soulReady === true || document.getElementById("err").textContent, null, { timeout: 60000 });
  const info = await page.evaluate(async ([g, days]) => {
    const s = window.__soul, r = s.renderer, gl = r.gl, bare = s.scene();
    const settle = async () => { const n = r.frameNo; s.time = 3; while (r.frameNo < n + 8) await new Promise(requestAnimationFrame); };
    const ms = { bare: [], garden: [] }, px = new Uint8Array(4);
    const time = (k) => {            // 5 frames, each finished before the next, after 2 to settle
      for (let i = 0; i < 7; i++) {
        const t0 = performance.now();
        r.render(3 + i / 30, 1 / 30);
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        if (i > 1) ms[k].push(performance.now() - t0);
      }
    };
    const median = (a) => a.sort((x, y) => x - y)[a.length >> 1];
    await settle();
    for (let i = 0; i < 5; i++) { r.setScene(bare); time("bare"); r.setScene({ ...bare, garden: g }); time("garden"); }     // in turns, so the machine's other work falls on both
    const without = median(ms.bare), withIt = median(ms.garden);
    const at = () => r.garden.g.plants.position.slice();
    const same = (a, b) => a.every((v, i) => v === b[i]);
    r.render(3, 1 / 30); const a = at();
    r.render(4, 1 / 30); const b = at();
    const t0 = performance.now(); for (let i = 0; i < 50; i++) r.garden.update(5 + i, [0, 0, 4]);
    const cpu = (performance.now() - t0) / 50;
    // reduced motion, as the app mounts it (this page's own mount is told whether to play): once is enough
    let still = true;
    if (days === 30) {
      const canvas = document.body.appendChild(document.createElement("canvas"));
      canvas.style.cssText = "position:fixed;left:0;top:0;width:320px;height:180px";
      const { mountSoul } = await import(new URL("embed.js", location.href));
      const calm = await mountSoul(canvas, { ...bare, garden: g }, {}), q = calm.renderer;
      const later = async () => { const n = q.frameNo; while (q.frameNo < n + 4) await new Promise(requestAnimationFrame); return q.garden.g.plants.position.slice(); };
      const c = await later(); still = calm.reducedMotion && same(c, await later());
      calm.dispose(); canvas.remove();
    }
    const tris = Object.values(r.garden.mesh).reduce((n, m) => n + m.count / 3, 0);
    const out = { without, withIt, cpu, tris, moves: !same(a, b), still, mark: !!r.garden.newest, glErr: gl.getError(), err: document.getElementById("err").textContent };
    s.setScene(bare); await settle(); out.gone = r.garden === null;
    s.setScene({ ...bare, garden: g }); await settle();
    return out;
  }, [garden, days]);
  if (garden.plants.length > cap) mine.push(`${garden.plants.length} plants, over the cap of ${cap}`);
  if (!info.moves) mine.push("the plants do not sway");
  if (!info.still) mine.push("the garden moves under reduced motion");
  if (!info.mark) mine.push("the newest plant has no mark");
  if (!info.gone) mine.push("a scene without a garden still has one");
  if (info.err) mine.push("page reported: " + info.err);
  if (info.glErr !== 0) mine.push("gl.getError() = 0x" + info.glErr.toString(16));
  await page.locator("#soul").screenshot({ path: path.join(OUT, `sample_full-${label}.png`) });
  await page.close();
  console.log(`sample_full ${label}: ${garden.plants.length} plants of at most ${cap}, ${garden.creatures.length} creatures, ${info.tris} tris, `
    + `frame ${info.without.toFixed(1)} ms without, ${info.withIt.toFixed(1)} ms with (${info.cpu.toFixed(2)} ms of it moving the garden)`
    + (mine.length ? "\n  " + mine.join("\n  ") : ", no console errors"));
  return mine.map((m) => `sample_full/${label}: ${m}`);
}

async function gardenView(browser, port) {
  const seeds = Array.from({ length: VIEW_SEEDS }, (_, i) => "view-" + i);
  const first = gardenFor(1, seeds).gardens, full = gardenFor(365, seeds.slice(0, 6)).gardens, bad = [];
  for (const scene of ["sample_full", "sample_jyotish_only", "sample_babylonian_only", "sample_babylonian_place"]) for (const [name, size] of VIEWS) {
    const page = await browser.newPage({ viewport: size, deviceScaleFactor: 1 });
    const q = new URLSearchParams({ scene, clock: NOON, t: "0", paused: "1", lat: String(SEATTLE.lat), lon: String(SEATTLE.lon) });
    if (name !== "desktop") q.set("fit", "cover");
    await page.goto(`http://127.0.0.1:${port}/modules/visualizer/renderer/index.html?${q}`);
    await page.waitForFunction(() => window.__soulReady === true || document.getElementById("err").textContent, null, { timeout: 60000 });
    const s = await page.evaluate(([first, full]) => {
      const soul = window.__soul, r = soul.renderer, box = r.canvas.getBoundingClientRect(), kx = box.width / r.canvas.width, ky = box.height / r.canvas.height;
      // is a point of the world in the picture, and is the soul (or its familiar) in front of it?
      const see = (p) => {
        const { vp: m, res: [W, H], box: [dx, dy, dw, dh] } = r.frame;
        const [x, y, w] = [0, 1, 3].map((i) => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i]);
        const cx = dx + (x / w * 0.5 + 0.5) * dw, cy = dy + (y / w * 0.5 + 0.5) * dh, W0 = r.canvas.width, H0 = r.canvas.height;
        const inside = w > 0 && cx > Math.max(0, dx) && cx < Math.min(W0, dx + dw) && cy > Math.max(0, dy) && cy < Math.min(H0, dy + dh);
        return { inside, clear: inside && !["form", "metal", "familiar"].includes(soul.regionAt(box.left + cx * kx, box.top + (H0 - cy) * ky)) };
      };
      const count = (g, all) => {          // of the garden g, how many stand in frame, and clear
        const a = r.openAz, c = Math.cos(a), s = Math.sin(a), n = { of: 0, inside: 0, clear: 0 };
        for (const { position: [x, z] } of all ? [...g.plants, ...g.creatures] : g.plants) {
          const X = c * x + s * z, Z = c * z - s * x, y = r.terrainH(X, Z);
          const foot = see([X, y + 0.05, Z]), top = see([X, y + 0.7, Z]);
          n.of++; n.inside += foot.inside && top.inside; n.clear += foot.clear && top.clear;
        }
        return n;
      };
      const share = (gs, t, all) => {
        r.render(t);
        const n = gs.map((g) => count(g, all)), sum = (k) => n.reduce((m, o) => m + o[k], 0);
        return { inside: sum("inside") / sum("of"), clear: sum("clear") / sum("of") };
      };
      const out = { day1: share(first, 0), full: share(full, 0, true), angles: {} };
      const pole = r.armPole;                      // the same person born as far south: the camera turns the other way
      r.armPole = [-pole[0], pole[1], pole[2]]; out.south = share(first, 0); r.armPole = pole;
      const every = r.scene.style.cam_cut_interval_s;
      if (every > 0) r.scene.style.cam_angles.forEach((a, i) => { out.angles[a] = [share(first, every * i + 1).clear, share(full, every * i + 1).clear]; });
      return out;
    }, [first, full]);
    await page.close();
    const pc = (v) => Math.round(v * 100) + "%";
    console.log(`garden view, ${scene}, ${name}: day 1 in view for ${pc(s.day1.clear)} of ${VIEW_SEEDS} accounts (born south ${pc(s.south.clear)}); `
      + `day 365: ${pc(s.full.inside)} in frame, ${pc(s.full.clear)} clear of the soul`
      + Object.entries(s.angles).map(([a, [one, all]]) => `; ${a} ${pc(one)} of day 1, ${pc(all)} of day 365`).join(""));
    if (s.day1.clear < 1 || s.south.clear < 1) bad.push(`garden view/${scene}/${name}: a first plant is out of the opening shot or behind the soul`);
    if (name !== "phone" && s.full.inside < 1) bad.push(`garden view/${scene}/${name}: a plant or creature is out of the opening shot at day 365`);
  }
  return bad;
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
    for (const g of GARDENS) { errors.push(...await gardenShot(browser, port, g)); shots++; }
    if (!process.env.ONLY || "garden-view".includes(process.env.ONLY)) errors.push(...await gardenView(browser, port));
  } finally {
    await browser.close();
    server.close();
  }
  console.log(`${shots} screenshots in ${OUT}`);
  if (errors.length) { console.error(errors.length + " error(s)"); process.exit(1); }
})().catch((e) => { console.error(e); process.exit(1); });
