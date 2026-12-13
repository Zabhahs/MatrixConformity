/* Headless checks of the explorer on its compact bundled sample, before any file is open, and in a narrow
   window. One JSON line {check, ok, detail} per check, as explorer_flow.js.

   node compact_flow.js --dir <explorer directory> [check ...]
     compact_sample   the bundled sample (sample/sample.js) opens from disk with no console error, its test
                      vectors pass, every take equals the export, every person is marked generated; each of
                      the seven groups and the PAS view draws its people and its six pole names, and so do the
                      sphere, free, timeline and fit views, Solo and Compare
     no_file          (run on a copy with no sample folder) the page says no file is open, and every control,
                      the stage's mouse and the keyboard do nothing and throw nothing; Play starts no timer
     narrow           at 420 x 820 the scene keeps the window's width, nothing is off screen sideways, every
                      header button is inside the window, and the side panels open over the scene
   Chromium through require('playwright'). */
"use strict";
const path = require("path");
const { chromium } = require("playwright");

const args = process.argv.slice(2);
let DIR = path.resolve(__dirname, "..");
const ONLY = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--dir") DIR = path.resolve(args[++i]);
  else ONLY.push(args[i]);
}
const PAGE = "file://" + path.join(DIR, "index.html");

function watch(page, errors) {
  page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
  page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text()); });
}
async function open(browser, viewport) {
  const ctx = await browser.newContext({ viewport: viewport || { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const errors = [];
  watch(page, errors);
  page.on("dialog", (d) => d.dismiss());
  await page.goto(PAGE);
  return { ctx, page, errors };
}
async function ready(page) {
  await page.waitForFunction(() => window.EXPLORER && window.EXPLORER.ready, null, { timeout: 120000 });
  await page.waitForTimeout(800);
}
async function poles(page) {
  return page.evaluate(() => (window.EXPLORER.labelBoxes || []).filter((b) => b.line).map((b) => b.text));
}

const checks = {};

checks.compact_sample = async (browser) => {
  const { ctx, page, errors } = await open(browser);
  await ready(page);
  await page.waitForFunction(() => window.EXPLORER.checks.takes.done, null, { timeout: 120000 });
  const head = await page.evaluate(() => {
    const S = window.EXPLORER;
    return { source: S.source, people: S.people.length, generated: S.people.every((p) => p.generated) && !!S.doc.export.generated,
      badge: !document.getElementById("genBadge").hidden, vectors: S.checks.vectors.errors, takes: S.checks.takes,
      lines_version: S.doc.export.lines_version, seed: S.doc.export.generator && S.doc.export.generator.seed };
  });
  const views = {};
  let ok = head.people > 0 && head.generated && head.badge && head.vectors.length === 0 && head.takes.differ === 0 &&
    head.takes.checked === head.takes.total && head.takes.total > 0;
  const groups = await page.evaluate(() => window.EXPLORER.model.triads.map((t) => t.id));
  for (const g of groups) {
    await page.click('#groupBtns button[data-view="group:' + g + '"]');
    await page.waitForTimeout(900);
    const d = await page.evaluate(() => ({ view: window.EXPLORER.view.id, shown: window.EXPLORER.place.size, frames: window.EXPLORER.frames }));
    d.poles = await poles(page);
    views[g] = { shown: d.shown, poles: d.poles.length };
    if (d.view !== g || d.shown < 1 || d.poles.length !== 6) ok = false;
  }
  await page.click("#groupBtns button.inst");
  await page.waitForTimeout(900);
  const pas = await page.evaluate(() => ({ kind: window.EXPLORER.view.kind, shown: window.EXPLORER.place.size }));
  pas.poles = (await poles(page)).length;
  views.PAS = pas;
  if (pas.kind !== "pas" || pas.shown < 1 || pas.poles !== 6) ok = false;
  for (const k of ["sphere", "free", "time", "pca"]) {
    await page.click('#viewBtns button[data-view="' + k + '"]');
    await page.waitForTimeout(1000);
    const d = await page.evaluate(() => ({ kind: window.EXPLORER.view.kind, shown: window.EXPLORER.place.size, onScreen: window.EXPLORER.screen.length }));
    views[k] = d;
    if (d.kind !== k || d.shown < 1 || d.onScreen < 1) ok = false;
  }
  // Solo and Compare on the sample's people
  await page.click('#groupBtns button[data-view="group:T1"]');
  await page.waitForTimeout(900);
  await page.evaluate(() => { window.PX.app.select(0); });
  await page.click('#modeBtns button[data-mode="solo"]');
  await page.waitForTimeout(800);
  const solo = await page.evaluate(() => ({ mode: window.EXPLORER.mode, selected: window.EXPLORER.selected.slice(), person: document.getElementById("tab-person").textContent.indexOf("PAS poles entered") >= 0 }));
  await page.click('#modeBtns button[data-mode="compare"]');
  await page.evaluate(() => { window.PX.app.select(1, true); });
  await page.waitForTimeout(800);
  const compare = await page.evaluate(() => ({ mode: window.EXPLORER.mode, selected: window.EXPLORER.selected.length, panels: (window.EXPLORER.panels || []).length }));
  views.solo = solo; views.compare = compare;
  if (solo.mode !== "solo" || solo.selected.length !== 1 || !solo.person || compare.selected !== 2 || compare.panels !== 3) ok = false;
  await ctx.close();
  return { ok: ok && errors.length === 0, detail: { head: Object.assign({}, head, { takes: { checked: head.takes.checked, total: head.takes.total, differ: head.takes.differ } }), views, errors } };
};

checks.no_file = async (browser) => {
  const { ctx, page, errors } = await open(browser);
  await page.waitForFunction(() => /no file open/.test(document.getElementById("status").textContent), null, { timeout: 30000 });
  const said = await page.evaluate(() => ({ source: document.getElementById("source").textContent, status: document.getElementById("status").textContent,
    msg: document.getElementById("msg").hidden ? "" : document.getElementById("msg").textContent }));
  // every button of the header, the left panel, the time bar and the tabs
  const ids = ["btnPng", "btnCsv", "btnPrint", "btnLeft", "btnLeft", "btnRight", "btnRight", "btnReset", "btnMarkA", "btnMarkB",
    "btnMarkClear", "btnClearFilters", "btnNow", "btnPlay"];
  for (const id of ids) await page.click("#" + id);
  for (const m of ["solo", "compare", "cloud"]) await page.click('#modeBtns button[data-mode="' + m + '"]');
  for (const t of ["lines", "list", "parallel", "legend", "check", "person"]) await page.click('#tabs button[data-tab="' + t + '"]');
  await page.evaluate(() => { const d = document.getElementById("chanBlock"); d.open = true; });
  for (const id of ["optAllLines", "optTrails", "optTrailsAll", "optSpikesAll", "optGhosts", "optContext"]) await page.click("#" + id);
  for (const id of ["selSize", "selOpacity", "selHaze"]) {
    const v = await page.evaluate((id) => { const s = document.getElementById(id); return s.options[s.options.length - 1].value; }, id);
    await page.selectOption("#" + id, v);
  }
  await page.evaluate(() => { const a = document.getElementById("asof"); a.value = "0"; a.dispatchEvent(new Event("input")); });
  const r = await page.evaluate(() => { const b = document.getElementById("gl").getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; });
  await page.mouse.move(r[0], r[1]);
  await page.mouse.down(); await page.mouse.move(r[0] + 60, r[1] + 30); await page.mouse.up();
  await page.mouse.wheel(0, 300);
  await page.mouse.dblclick(r[0], r[1]);
  await page.keyboard.press("Escape");
  await page.waitForTimeout(1500);  // a Play timer would have stepped three times by now
  const after = await page.evaluate(() => ({ play: document.getElementById("btnPlay").textContent, ready: window.EXPLORER.ready }));
  await ctx.close();
  // the one expected message: the browser's own note that sample/sample.js could not be loaded
  const notFound = errors.filter((e) => /ERR_FILE_NOT_FOUND/.test(e));
  const other = errors.filter((e) => !/ERR_FILE_NOT_FOUND/.test(e));
  const ok = other.length === 0 && notFound.length <= 1 && said.source === "no file open" && /no file open/.test(said.status) && /not there/.test(said.msg) &&
    /python3 -m polar synth/.test(said.msg) && after.play === "Play" && !after.ready;
  return { ok, detail: { said, after, errors: other, not_found: notFound } };
};

checks.narrow = async (browser) => {
  const W = 420;
  const { ctx, page, errors } = await open(browser, { width: W, height: 820 });
  await ready(page);
  const m = await page.evaluate(() => {
    const rect = (id) => { const b = document.getElementById(id).getBoundingClientRect(); return { left: b.left, right: b.right, top: b.top, w: b.width, h: b.height }; };
    const btns = [...document.querySelectorAll("#top .btn")].map((b) => { const r = b.getBoundingClientRect(); return { text: b.textContent.trim(), left: r.left, right: r.right, w: r.width }; });
    return { stage: rect("stage"), scroll: document.documentElement.scrollWidth, bodyScroll: document.body.scrollWidth, btns,
      left: getComputedStyle(document.getElementById("left")).display, right: getComputedStyle(document.getElementById("right")).display, shown: window.EXPLORER.place.size };
  });
  await page.click("#btnLeft");
  await page.waitForTimeout(400);
  const withLeft = await page.evaluate(() => ({ left: getComputedStyle(document.getElementById("left")).display, stageW: document.getElementById("stage").getBoundingClientRect().width,
    leftRight: document.getElementById("left").getBoundingClientRect().right }));
  await page.click("#btnLeft");
  await page.click("#btnRight");
  await page.waitForTimeout(400);
  const withRight = await page.evaluate(() => ({ right: getComputedStyle(document.getElementById("right")).display, stageW: document.getElementById("stage").getBoundingClientRect().width,
    rightLeft: document.getElementById("right").getBoundingClientRect().left }));
  await ctx.close();
  const off = m.btns.filter((b) => b.left < 0 || b.right > W + 0.5 || b.w <= 0);
  const ok = errors.length === 0 && m.stage.w >= W - 1 && m.scroll <= W && m.bodyScroll <= W && off.length === 0 && m.left === "none" && m.right === "none" &&
    m.shown > 0 && withLeft.left !== "none" && withLeft.stageW >= W - 1 && withLeft.leftRight <= W && withRight.right !== "none" && withRight.stageW >= W - 1 && withRight.rightLeft >= 0;
  return { ok, detail: { m, off, withLeft, withRight, errors } };
};

(async () => {
  const browser = await chromium.launch();
  try {
    for (const name of Object.keys(checks)) {
      if (ONLY.length && ONLY.indexOf(name) < 0) continue;
      let rec;
      try { rec = await checks[name](browser); } catch (e) { rec = { ok: false, detail: { error: String(e && e.stack || e) } }; }
      process.stdout.write(JSON.stringify({ check: name, ok: rec.ok, detail: rec.detail }) + "\n");
    }
  } finally {
    await browser.close();
  }
})();
