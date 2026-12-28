/* Headless browser checks of the soul's rise and the Tree of Life sheet on the live soul screen
   (ui/prototype/js/live/tree-sheet.js, modules/visualizer/renderer/tree.js).

   node tree_flow.js <base_url> <login.json>      login.json: the answer of POST /api/auth/dev
   Needs a running server whose subject holds the sample profile (server/tests/test_tree_browser.py starts one).
   Each check prints one JSON line {check, ok, detail}. MC_SHOTS=<dir> saves screenshots. */
"use strict";
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const BASE = process.argv[2].replace(/\/$/, "");
const LOGIN = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const UI = BASE + "/ui/prototype/live.html";
const SHOTS = process.env.MC_SHOTS || "";
const DESK = { viewport: { width: 1280, height: 800 } };
const PHONE = { viewport: { width: 360, height: 760 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 };

const results = [];
function report(check, ok, detail) { results.push(ok); console.log(JSON.stringify({ check, ok: !!ok, detail })); }
async function get(p) { return (await fetch(BASE + p, { headers: { Authorization: "Bearer " + LOGIN.token } })).json(); }
async function shot(page, name) { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, name + ".png") }); }

async function soulPage(browser, opts, flat) {
  const ctx = await browser.newContext(opts);
  if (flat) await ctx.addInitScript(() => {       // no WebGL2: the page falls back to the 2D view
    const get = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (k, ...a) { return /webgl/.test(k) ? null : get.call(this, k, ...a); };
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e.stack || e)));
  page.on("console", (m) => { if (m.type() === "error" && !/favicon|Failed to load resource/.test(m.text())) errors.push(m.text()); });
  await page.goto(UI + "#token=" + encodeURIComponent(LOGIN.token));
  // the soul's controller, kept as it is mounted, and every state it passes through
  await page.evaluate(() => {
    const mount = window.Soul.mount;
    window.__states = [];
    window.Soul.mount = (c, s, o) => {
      const told = o.onTree;
      o.onTree = (st) => { window.__states.push(st); told(st); };
      return mount(c, s, o).then((ctl) => (window.__ctl = ctl));
    };
    location.hash = "#/soul";
  });
  if (flat) await page.waitForFunction(() => window.__ctl, null, { timeout: 90000 });
  else await page.waitForFunction(() => window.__ctl && window.__ctl.kind === "webgl" && window.__ctl.controller.renderer.frame, null, { timeout: 90000 });
  await page.waitForSelector("#treeWords [data-station=keter]");
  return { ctx, page, errors };
}
const state = (page) => page.evaluate(() => window.__ctl.treeState());
const reach = (page, s) => page.waitForFunction((x) => window.__ctl.treeState() === x, s, { timeout: 60000 });
// the page point of a world point, through the last frame's camera
const at = (page, what) => page.evaluate((w) => {
  const r = window.__ctl.controller.renderer, v = r.frame, c = r.canvas, b = c.getBoundingClientRect(), T = r.tree;
  const x = (m, p) => [0, 1, 2, 3].map((i) => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i]);
  let p;
  if (w === "soul") p = [0, v.risen ? 0.9 : 0.3, 0];
  else if (w === "familiar") p = x(r.famModel, [0, 0.35, 0]);
  else p = x(T.model, T.nodes.find((n) => n.id === w).at);
  const q = x(v.vp, p), [dx, dy, dw, dh] = v.box;
  const cx = dx + (q[0] / q[3] * 0.5 + 0.5) * dw, cy = dy + (q[1] / q[3] * 0.5 + 0.5) * dh;
  return [b.left + cx * b.width / c.width, b.top + (c.height - cy) * b.height / c.height];
}, what);
async function settled(page) {     // the last frame drawn is the open pose
  await reach(page, "open");
  const n = await page.evaluate(() => window.__ctl.controller.renderer.frameNo);
  await page.waitForFunction((k) => window.__ctl.controller.renderer.frameNo > k + 2, n, { timeout: 60000 });
}
const tap = async (page, what) => { const [x, y] = await at(page, what); await page.mouse.click(x, y); };
const sheet = (page) => page.evaluate(() => document.getElementById("treeSheet").hidden ? null
  : { title: document.getElementById("h-tree").textContent, text: document.getElementById("treeSheetBody").textContent });
async function sheetReady(page) {
  await page.waitForFunction(() => !document.getElementById("treeSheet").hidden && !/Opening/.test(document.getElementById("treeSheetBody").textContent), null, { timeout: 30000 });
  return sheet(page);
}
const sideways = (page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
const flat = (s) => String(s).replace(/\s+/g, " ").trim();

const CHECKS = {
  async rise_and_sphere({ page, errors }) {
    await page.locator("#tank").scrollIntoViewIfNeeded();
    const before = await state(page);
    await tap(page, "soul");
    await settled(page);
    await shot(page, "desk-open");
    const states = await page.evaluate(() => window.__states);
    await tap(page, "chesed");
    const s = await sheetReady(page), want = await get("/api/me/tree/chesed");
    await shot(page, "desk-sheet");
    const words = [...want.insights.flatMap((i) => [i.title, i.text]), ...want.writeup.flatMap((w) => w.blocks.map((b) => b.text))];
    const missing = words.filter((w) => !flat(s.text).includes(flat(w)));
    await page.keyboard.press("Escape");
    const closed = await sheet(page), still = await state(page);
    return [before === "idle" && states.join() === "rising,open" && s.title === want.name && words.length > 0 && !missing.length && closed === null && still === "open" && !errors.length,
      { before, states, title: s.title, words: words.length, missing, still, errors }];
  },
  async figure_opens_yesod({ page }) {
    await tap(page, "familiar");
    const a = await sheetReady(page), yesod = await get("/api/me/tree/yesod");
    await page.keyboard.press("Escape");
    const words = yesod.insights.map((i) => i.text).concat(yesod.writeup.flatMap((w) => w.blocks.map((b) => b.text)));
    return [a.title === "Anima" && words.length > 0 && words.every((w) => flat(a.text).includes(flat(w))), { title: a.title, words: words.length }];
  },
  async path_names_both({ page }) {
    const [a, b] = [await at(page, "keter"), await at(page, "chokhmah")];
    await page.mouse.click((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
    const s = await sheetReady(page);
    await page.click('#treeSheetBody [data-station="chokhmah"]');
    await page.waitForFunction(() => document.getElementById("h-tree").textContent === "Chokhmah");
    await page.keyboard.press("Escape");
    return [s.title === "Keter and Chokhmah", { title: s.title }];
  },
  async tap_beside_returns({ page }) {
    const b = await page.locator("#tank").boundingBox();
    await page.mouse.click(b.x + 40, b.y + b.height * 0.5);
    await reach(page, "idle");
    return [await page.locator("#treeBack").isHidden(), { states: await page.evaluate(() => window.__states) }];
  },
  async keyboard({ page }) {
    await page.focus('#treeWords [data-rise]');
    await page.keyboard.press("Enter");
    await reach(page, "open");
    await page.focus('#treeWords [data-station="keter"]');
    for (let i = 0; i < 4; i++) await page.keyboard.press("Tab");
    const id = await page.evaluate(() => document.activeElement.getAttribute("data-station"));
    await page.keyboard.press("Enter");
    const s = await sheetReady(page), want = await get("/api/me/tree/" + id);
    const role = await page.evaluate(() => { const d = document.querySelector("#treeSheet [role=dialog]"); return [d.getAttribute("aria-modal"), d.contains(document.activeElement)]; });
    for (let i = 0; i < 6; i++) await page.keyboard.press("Tab");
    const kept = await page.evaluate(() => document.getElementById("treeSheet").contains(document.activeElement));
    await page.keyboard.press("Escape");
    const back = await page.evaluate(() => document.activeElement.getAttribute("data-station"));
    await page.keyboard.press("Escape");
    await reach(page, "idle");
    return [s.title === want.name && role[0] === "true" && role[1] && kept && back === id, { id, title: s.title, role, kept, back }];
  },
  // every sheet: words only, none of the profile's scores
  async no_scores({ page }) {
    const bad = [], ids = await page.$$eval("#treeWords [data-station]", (L) => L.map((b) => b.getAttribute("data-station")));
    for (const id of ids) {
      await page.click(`#treeWords [data-station="${id}"]`);
      const s = await sheetReady(page);
      const m = s.text.match(/\d+(\.\d+)?\s*(%|\/\s*\d|out of|points?\b)|\bscored?\b[^.]{0,20}\d|\b0\.\d+/i);
      if (m) bad.push([id, m[0]]);
      await page.keyboard.press("Escape");
    }
    return [ids.length === 11 && !bad.length, { ids, bad }];
  },
  async phone({ browser }) {
    const p = await soulPage(browser, PHONE), page = p.page;
    const rest = await sideways(page);
    await shot(page, "phone-rest");
    await page.locator("#tank").scrollIntoViewIfNeeded();
    await tap(page, "soul");
    await settled(page);
    const open = await sideways(page);
    await shot(page, "phone-open");
    // the nearest two spheres on the screen, and each one found by a fingertip's edge
    const gaps = await page.evaluate(() => window.__ctl.controller.renderer.tree.nodes.map((n) => n.id));
    const pts = {};
    for (const id of gaps) pts[id] = await at(page, id);
    const hits = await page.evaluate((P) => Object.entries(P).map(([id, [x, y]]) => [id, window.__ctl.regionAt(x, y)]), pts);
    let gap = Infinity;
    for (const a of gaps) for (const b of gaps) if (a < b) gap = Math.min(gap, Math.hypot(pts[a][0] - pts[b][0], pts[a][1] - pts[b][1]));
    await tap(page, "yesod");
    const s = await sheetReady(page);
    const withSheet = await sideways(page);
    await shot(page, "phone-sheet");
    await page.click("#treeSheetClose");
    await page.locator("#treeWords").scrollIntoViewIfNeeded();
    await shot(page, "phone-words");
    const small = await page.$$eval("#treeWords button", (L) => L.filter((b) => b.getBoundingClientRect().height < 44).length);
    await p.ctx.close();
    return [rest <= 0 && open <= 0 && withSheet <= 0 && /yesod/i.test(s.title) && hits.every(([id, r]) => r === "sefirah:" + id) && !small && !p.errors.length,
      { rest, open, withSheet, title: s.title, nearestSpheresPx: Math.round(gap), missed: hits.filter(([id, r]) => r !== "sefirah:" + id), small, errors: p.errors }];
  },
  // without WebGL there is no rise; a tap explains as before and the spheres are read under "In words"
  async flat_view({ browser }) {
    const p = await soulPage(browser, DESK, true), page = p.page;
    const kind = await page.evaluate(() => window.__ctl.kind);
    const b = await page.locator("#tank").boundingBox();
    await page.mouse.click(b.x + b.width / 2, b.y + b.height / 2);
    const opened = await sheet(page), button = await page.locator("#treeWords [data-rise]").count();
    await page.click('#treeWords [data-station="hod"]');
    const s = await sheetReady(page);
    await p.ctx.close();
    return [kind !== "webgl" && opened === null && button === 0 && s.title === "Hod" && !p.errors.length, { kind, opened, button, title: s.title, errors: p.errors }];
  },
  // reduced motion: no rise to watch; the open pose is there at once, faded in
  async reduced_motion({ browser }) {
    const p = await soulPage(browser, Object.assign({ reducedMotion: "reduce" }, DESK)), page = p.page;
    await page.locator("#tank").scrollIntoViewIfNeeded();
    await tap(page, "soul");
    await settled(page);
    const states = await page.evaluate(() => window.__states);
    await page.waitForTimeout(1500);
    await tap(page, "tiferet");
    const s = await sheetReady(page);
    await p.ctx.close();
    return [states.join() === "open" && /tiferet/i.test(s.title) && !p.errors.length, { states, title: s.title, errors: p.errors }];
  },
};

(async () => {
  const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const desk = await soulPage(browser, DESK);
  for (const [name, fn] of Object.entries(CHECKS)) {
    try { report(name, ...(await fn({ ...desk, browser }))); } catch (e) { report(name, false, String((e && e.stack) || e)); }
  }
  await browser.close();
  process.exit(results.every(Boolean) ? 0 : 1);
})().catch((e) => { console.error(e); process.exit(2); });
