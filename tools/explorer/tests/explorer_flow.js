/* Headless browser checks of the Pole Sphere explorer (tools/explorer; docs/design/polar-axes.md
   section d). Pattern of server/tests/browser/exam_flow.js: one JSON line {check, ok, detail} per check.

   node explorer_flow.js [--served <base_url>] [check ...]
   Opens index.html of MC_EXPLORER (default tools/explorer) from disk (file://) with its sample; with --served,
   also loads it over http with ?data=sample/population.json. Chromium through require('playwright').
   MC_SHOTS=<dir> saves screenshots (1440x900, deviceScaleFactor 1). MC_BIG=<export.json> also loads a
   large export through the file picker and times it. */
"use strict";
const path = require("path");
const { chromium } = require("playwright");

const args = process.argv.slice(2);
let SERVED = "";
const ONLY = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--served") SERVED = (args[++i] || "").replace(/\/$/, "");
  else ONLY.push(args[i]);
}
// MC_EXPLORER: the explorer directory to open (default the one above this file). The Python test points it
// at a copy holding the full generated population (313 people, seed 786): the repository keeps only the compact
// sample, and several checks here need more than 100 people on screen.
const EXPLORER_DIR = process.env.MC_EXPLORER ? path.resolve(process.env.MC_EXPLORER) : path.resolve(__dirname, "..");
const PAGE = "file://" + path.join(EXPLORER_DIR, "index.html");
const SHOTS = process.env.MC_SHOTS || "";
const BIG = process.env.MC_BIG || "";
const DESK = { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 };

function watch(page, errors) {
  page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
  page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text()); });
}
async function shot(page, name) { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, name + ".png") }); }
async function ready(page) {
  await page.waitForFunction(() => window.EXPLORER && window.EXPLORER.ready, null, { timeout: 120000 });
  await page.waitForTimeout(800);  // the first glide has settled
}
async function settle(page, ms) { await page.waitForTimeout(ms || 800); }
async function select(page, sel, value) {
  // the Channels block is closed by default: open it first
  await page.evaluate((sel) => { const d = document.querySelector(sel).closest("details"); if (d) d.open = true; }, sel);
  await page.selectOption(sel, value);
  await settle(page, 300);
}
// label boxes on the main panel: pole names placed this frame, and any two that overlap
async function labels(page) {
  return page.evaluate(() => {
    const b = window.EXPLORER.labelBoxes || [];
    const over = [];
    for (let i = 0; i < b.length; i++) for (let j = i + 1; j < b.length; j++) {
      const p = b[i], q = b[j];
      if (p.x < q.x + q.w && p.x + p.w > q.x && p.y < q.y + q.h && p.y + p.h > q.y) over.push([p.text, q.text]);
    }
    return { poles: b.filter((x) => x.line).map((x) => x.text), overlaps: over, n: b.length };
  });
}
async function clickPoint(page, k, shift) {
  const xy = await page.evaluate((k) => {
    const S = window.EXPLORER, r = document.getElementById("gl").getBoundingClientRect();
    const ro = document.getElementById("readout").getBoundingClientRect();
    const pts = S.screen.filter((q) => !(r.left + q.x > ro.left - 6 && r.left + q.x < ro.right + 6 && r.top + q.y > ro.top - 6 && r.top + q.y < ro.bottom + 6))
      .sort((a, b) => b.r - a.r || a.i - b.i);
    const q = pts[k % pts.length];
    return q ? [r.left + q.x, r.top + q.y, q.i] : null;
  }, k);
  if (!xy) throw new Error("no point on screen to click");
  await page.mouse.move(xy[0], xy[1]);
  if (shift) await page.keyboard.down("Shift");
  await page.mouse.click(xy[0], xy[1]);
  if (shift) await page.keyboard.up("Shift");
  await settle(page, 500);
  return xy[2];
}

async function openDisk(browser) {
  const ctx = await browser.newContext(DESK);
  const page = await ctx.newPage();
  const errors = [];
  watch(page, errors);
  const t0 = Date.now();
  await page.goto(PAGE);
  await ready(page);
  return { ctx, page, errors, ms: Date.now() - t0 };
}

const checks = {};

// open from disk with the bundled sample: draws, no console errors, the rule's test vectors pass, and
// the page's scorer gives the export's numbers at every take
checks.load_from_disk = async (browser) => {
  const { ctx, page, errors, ms } = await openDisk(browser);
  await page.waitForFunction(() => window.EXPLORER.checks.takes.done, null, { timeout: 300000 });
  const d = await page.evaluate(() => {
    const S = window.EXPLORER;
    return { people: S.people.length, vectors: S.checks.vectors, takes: S.checks.takes, generated: !document.getElementById("genBadge").hidden,
      view: S.view, frames: S.frames, shown: S.place.size, source: document.getElementById("source").textContent };
  });
  await shot(page, "explorer-01-default");
  await ctx.close();
  const ok = errors.length === 0 && d.people > 0 && d.vectors.errors.length === 0 && d.takes.differ === 0 && d.takes.checked === d.takes.total &&
    d.view.kind === "group" && d.view.id === "T1" && d.frames > 0 && d.shown > 0 && d.generated;
  return { ok, detail: { ms, errors, people: d.people, shown: d.shown, vectors: d.vectors, takes: { checked: d.takes.checked, total: d.takes.total, differ: d.takes.differ, examples: d.takes.examples } } };
};

// the default view is a plain 3-axis scatter of group 1, its six pole names placed without overlaps;
// every group switches, and so does the instrument's own view with its note
checks.switch_groups = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const out = {};
  let ok = true;
  const groups = await page.evaluate(() => window.EXPLORER.model.triads.map((t) => ({ id: t.id, lines: t.lines, poles: t.lines.flatMap((id) => [window.EXPLORER.model.line[id].pole_a, window.EXPLORER.model.line[id].pole_b]) })));
  for (const g of groups) {
    await page.click('#groupBtns button[data-view="group:' + g.id + '"]');
    await settle(page, 900);
    const L = await labels(page);
    const v = await page.evaluate(() => window.EXPLORER.view);
    const missing = g.poles.filter((p) => L.poles.indexOf(p) < 0);
    out[g.id] = { view: v.id, poles: L.poles.length, missing, overlaps: L.overlaps };
    if (v.id !== g.id || missing.length || L.overlaps.length || L.poles.length !== 6) ok = false;
    if (g.id === "T1" || g.id === "T7") await shot(page, "explorer-02-group-" + g.id);
  }
  // the PAS's own axes: after the seven, with its note; positions from PASQ answers; not in the sphere
  await page.click("#groupBtns button.inst");
  await settle(page, 900);
  const pas = await page.evaluate(() => {
    const S = window.EXPLORER, b = document.querySelector("#groupBtns button.inst");
    const btns = [...document.querySelectorAll("#groupBtns button")].map((x) => x.dataset.view);
    return { view: S.view, label: b.textContent, last: btns[btns.length - 1], readout: document.getElementById("readout").textContent, shown: S.place.size,
      note: document.getElementById("viewNote").textContent };
  });
  const L = await labels(page);
  await shot(page, "explorer-03-pas");
  out.PAS = { view: pas.view, label: pas.label, poles: L.poles, overlaps: L.overlaps, shown: pas.shown };
  if (pas.view.kind !== "pas" || pas.last !== "pas:PAS" || !/outside the 21 lines/.test(pas.label) || !/outside the 21 lines/.test(pas.readout) ||
    !/second line|count(s)? a second time|two lines/.test(pas.readout + pas.note) || L.poles.length !== 6 || L.overlaps.length || pas.shown === 0) ok = false;
  await ctx.close();
  return { ok: ok && errors.length === 0, detail: { out, errors } };
};

// the sphere view: all 21 lines, 42 pole names, none overlapping; each point with its fit
checks.sphere_view = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.click('#viewBtns button[data-view="sphere"]');
  await settle(page, 1000);
  const L = await labels(page);
  const d = await page.evaluate(() => ({ view: window.EXPLORER.view.kind, readout: document.getElementById("readout").textContent, shown: window.EXPLORER.place.size,
    fits: [...window.EXPLORER.place.values()].slice(0, 5).map((p) => p.fit) }));
  await shot(page, "explorer-04-sphere");
  // look along a line (double-click it) and drag a line (view only), then reset
  const end = await page.evaluate(() => {
    const S = window.EXPLORER, r = document.getElementById("gl").getBoundingClientRect();
    const e = S.lineEnds.find((l) => l.line === "PEOPLE" && l.end > 0);
    return { x: r.left + e.x, y: r.top + e.y, cx: r.left + r.width / 2, cy: r.top + r.height / 2 };
  });
  await page.mouse.move(end.x, end.y);
  await page.mouse.down();
  await page.mouse.move(end.x - 40, end.y - 60, { steps: 6 });
  await page.mouse.up();
  await settle(page, 400);
  const moved = await page.evaluate(() => !!(window.EXPLORER.dirsOverride && window.EXPLORER.dirsOverride.PEOPLE) && /moved by hand/.test(document.getElementById("readout").textContent));
  await shot(page, "explorer-05-sphere-line-moved");
  await page.click("#btnReset");
  await settle(page, 800);
  const reset = await page.evaluate(() => window.EXPLORER.dirsOverride === null);
  await page.evaluate(() => PX.app.lookAlong("MF"));
  await settle(page, 900);
  const look = await page.evaluate(() => { const S = window.EXPLORER; const v = PX.gl.R3.apply(S.scene.cam.R, S.model.dirs.MF); return v[2]; });
  await ctx.close();
  const ok = errors.length === 0 && d.view === "sphere" && L.poles.length === 42 && L.overlaps.length === 0 && /mean fit/i.test(d.readout) && d.shown > 0 &&
    d.fits.every((f) => typeof f === "number") && moved && reset && look > 0.99;
  return { ok, detail: { poles: L.poles.length, overlaps: L.overlaps, readout: d.readout.slice(0, 200), moved, reset, lookAlongZ: look, errors } };
};

// click a point: the panel shows 21 pole bars (and the PAS view's 3); click a bar: every answer behind it
checks.click_point = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const i = await clickPoint(page, 3);
  const d = await page.evaluate(() => ({ sel: window.EXPLORER.selected, bars: document.querySelectorAll("#tab-person .bar").length, head: (document.querySelector("#tab-person h3") || {}).textContent }));
  // the hover card for the point under the mouse
  const hover = await page.evaluate(() => { const h = document.getElementById("hover"); return h.hidden ? "" : h.textContent; });
  await page.click('#tab-person .bar[data-line="OPEN"]');
  await settle(page, 400);
  const b = await page.evaluate(() => {
    const S = window.EXPLORER, p = S.people[S.selected[0]];
    const r = S.model.score(p.rows, S.asOfIso, { behind: true }).lines.OPEN;
    const rows = [...document.querySelectorAll("#tab-person table.ans")][0];
    return { rows: rows ? rows.querySelectorAll("tr.arow").length : 0, answered: r.answered, title: (document.querySelector(".behindbox h3") || {}).textContent || "", series: !!document.querySelector("canvas.ts") };
  });
  await shot(page, "explorer-06-person");
  await ctx.close();
  const ok = errors.length === 0 && d.sel.length === 1 && d.sel[0] === i && d.bars === 24 && b.rows === b.answered && b.answered > 0 && /OPEN/.test(b.title) && b.series && hover.length > 0;
  return { ok, detail: { selected: d.sel, bars: d.bars, head: d.head, hover: hover.slice(0, 160), behind: b, errors } };
};

// filters: leave out one sex at birth, a birth-date range, an age range
checks.filters = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const before = await page.evaluate(() => window.EXPLORER.filtered.length);
  await page.click('#filters details[data-cat="sex_at_birth"] summary');
  await page.uncheck('#filters input[data-cat="sex_at_birth"][value="male"]');
  await settle(page, 500);
  const a = await page.evaluate(() => ({ n: window.EXPLORER.filtered.length, males: window.EXPLORER.filtered.filter((p) => p.about.sex_at_birth === "male").length, readout: document.getElementById("readout").textContent }));
  await page.fill("#fBirthFrom", "1970-01-01");
  await page.dispatchEvent("#fBirthFrom", "change");
  await page.fill("#fAgeMax", "45");
  await page.dispatchEvent("#fAgeMax", "change");
  await settle(page, 500);
  const b = await page.evaluate(() => ({ n: window.EXPLORER.filtered.length, bad: window.EXPLORER.filtered.filter((p) => !p.birthDate || p.birthDate < "1970-01-01" || p.age > 45 || p.about.sex_at_birth === "male").length }));
  await shot(page, "explorer-07-filtered");
  // sort the list by birth date: a timeline of dots
  await page.click('#tabs button[data-tab="list"]');
  await settle(page, 400);
  const list = await page.evaluate(() => ({ rows: document.querySelectorAll("#vspace .vrow").length, dots: (window.EXPLORER.timelinePts || []).length,
    sorted: window.EXPLORER.listOrder.map((p) => p.birthDate).every((d, k, arr) => k === 0 || !d || !arr[k - 1] || arr[k - 1] <= d) }));
  await shot(page, "explorer-08-list");
  await page.click("#btnClearFilters");
  await settle(page, 400);
  const c = await page.evaluate(() => window.EXPLORER.filtered.length);
  await ctx.close();
  const ok = errors.length === 0 && a.n < before && a.males === 0 && b.n < a.n && b.n > 0 && b.bad === 0 && c === before && list.rows > 0 && list.dots === b.n && list.sorted;
  return { ok, detail: { before, noMales: a.n, plusBirthAndAge: b.n, cleared: c, list, errors } };
};

// the as-of slider: earlier dates, fewer people with answers; trails for one person
checks.as_of = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const before = await page.evaluate(() => ({ iso: window.EXPLORER.asOfIso, started: window.EXPLORER.started }));
  await page.evaluate(() => { const a = document.getElementById("asof"); a.value = String(Math.round(+a.max * 0.5)); a.dispatchEvent(new Event("input")); });
  await page.waitForFunction((iso) => window.EXPLORER.asOfIso !== iso, before.iso, { timeout: 30000 });
  await settle(page, 600);
  const mid = await page.evaluate(() => ({ iso: window.EXPLORER.asOfIso, started: window.EXPLORER.started, label: document.getElementById("asofLabel").textContent }));
  await shot(page, "explorer-09-as-of");
  await page.click("#btnNow");
  await settle(page, 600);
  // one person with several takes, solo: the trail has points and the person's time series draws
  const tr = await page.evaluate(() => {
    const S = window.EXPLORER, p = S.people.find((q) => q.takes.length >= 4 && q.cur.sphere.lines_placed === 21);
    PX.app.select(p.i);
    PX.app.setMode("solo");
    return { id: p.id, weeks: PX.app.weekly(p).length, takes: p.takes.length };
  });
  await settle(page, 800);
  await shot(page, "explorer-10-solo-trail");
  const back = await page.evaluate(() => window.EXPLORER.asOfIso === window.EXPLORER.doc.export.as_of);
  await ctx.close();
  const ok = errors.length === 0 && mid.iso < before.iso && mid.started < before.started && back && tr.weeks > tr.takes;
  return { ok, detail: { before, mid, back, trail: tr, errors } };
};

// one or many, channels, the companion lines with brushing, histograms, parallel strip, legend, groups
checks.modes_and_panels = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const out = {};
  await clickPoint(page, 1);
  await clickPoint(page, 6, true);
  await page.click('#modeBtns button[data-mode="compare"]');
  await settle(page, 800);
  out.compare = await page.evaluate(() => ({ sel: window.EXPLORER.selected.length, panels: window.EXPLORER.panels.length, stars: window.EXPLORER.panels.filter((p) => p.star).length }));
  await shot(page, "explorer-11-compare");
  await page.click('#modeBtns button[data-mode="cloud"]');
  await settle(page, 600);
  await select(page, "#selHue", "birth");
  await select(page, "#selShape", "orientation");
  await select(page, "#selSize", "confidence");
  await select(page, "#selIsolate", "MIND");
  out.channels = await page.evaluate(() => ({ hue: window.EXPLORER.hue, shape: window.EXPLORER.shape, isolate: window.EXPLORER.isolate }));
  await select(page, "#selIsolate", "");
  await select(page, "#selHue", "line:MF");
  await select(page, "#selSplit", "sex_at_birth");
  await settle(page, 500);
  out.split = await page.evaluate(() => window.EXPLORER.panels.length);
  await shot(page, "explorer-12-split");
  await select(page, "#selSplit", "");
  // group markers
  await page.click("#btnMarkA");
  await page.click('#filters details[data-cat="sex_at_birth"] summary');
  await page.uncheck('#filters input[data-cat="sex_at_birth"][value="female"]');
  await settle(page, 400);
  await page.click("#btnMarkB");
  await settle(page, 400);
  out.markers = await page.evaluate(() => window.EXPLORER.markers.map((m) => ({ name: m.name, n: m.sc.n })));
  await page.click("#btnClearFilters");
  // the companion lines: brush OPEN from 0.2 to 0.9
  await page.click('#tabs button[data-tab="lines"]');
  await settle(page, 400);
  const box = await page.evaluate(() => { const r = document.querySelector('#tab-lines canvas[data-line="OPEN"]').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; });
  const X = (v) => box[0] + 4 + ((v + 1) / 2) * (box[2] - 8);
  await page.mouse.move(X(0.2), box[1] + box[3] / 2);
  await page.mouse.down();
  await page.mouse.move(X(0.9), box[1] + box[3] / 2, { steps: 5 });
  await page.mouse.up();
  await settle(page, 500);
  out.brush = await page.evaluate(() => ({ b: window.EXPLORER.f.brushes.OPEN, rows: document.querySelectorAll("#tab-lines canvas.lc").length }));
  await shot(page, "explorer-13-lines-brushed");
  await page.click('#tabs button[data-tab="parallel"]');
  await settle(page, 300);
  out.parallel = await page.evaluate(() => !!document.querySelector("#parallel"));
  await page.click('#tabs button[data-tab="legend"]');
  await settle(page, 300);
  out.legend = await page.evaluate(() => document.querySelectorAll("#tab-legend table.leg tr").length);
  // free view and the fit-to-these-people view
  await page.click('#viewBtns button[data-view="free"]');
  await settle(page, 800);
  const Lf = await labels(page);
  out.free = { view: await page.evaluate(() => window.EXPLORER.view), poles: Lf.poles.length, overlaps: Lf.overlaps.length };
  await page.click('#viewBtns button[data-view="pca"]');
  await settle(page, 900);
  const Lp = await labels(page);
  out.pca = { readout: await page.evaluate(() => document.getElementById("readout").textContent.slice(0, 120)), overlaps: Lp.overlaps.length, poles: Lp.poles.length };
  await shot(page, "explorer-14-fit-to-people");
  await ctx.close();
  const ok = errors.length === 0 && out.compare.sel === 2 && out.compare.panels === 3 && out.compare.stars === 2 && out.channels.hue === "birth" && out.channels.isolate === "MIND" && out.split > 1 &&
    out.markers.length === 2 && out.markers.every((m) => m.n > 0) && out.brush.b && out.brush.b[0] > 0.1 && out.brush.b[1] < 1 && out.brush.rows === 24 &&
    out.parallel && out.legend > 21 && out.free.view.kind === "free" && out.free.poles === 6 && out.free.overlaps === 0 && /view only/.test(out.pca.readout) && out.pca.overlaps === 0;
  return { ok, detail: Object.assign(out, { errors }) };
};

// exports: the view as PNG, the selection as CSV, the weekly star-map print
checks.exports = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await clickPoint(page, 2);
  const d = await page.evaluate(() => {
    const png = PX.app.viewPNG();
    const csv = PX.app.selectionCSV();
    const sm = PX.app.starmap(null);
    const head = csv.text.split("\n")[0].split(",");
    return { png: png.slice(0, 22), pngLen: png.length, csvRows: csv.text.trim().split("\n").length, which: csv.which, positions: head.filter((h) => /_position$/.test(h)).length,
      print: { id: sm.print_id, as_of: sm.as_of, stars: sm.stars.length, first: sm.stars[0], R: sm.rotation_R } };
  });
  // a download through the button
  const dl = await Promise.all([page.waitForEvent("download", { timeout: 10000 }), page.click("#btnCsv")]).then(([x]) => x.suggestedFilename()).catch((e) => "none: " + e.message);
  await ctx.close();
  const ok = errors.length === 0 && d.png === "data:image/png;base64," && d.pngLen > 20000 && d.csvRows === 2 && d.which === "selected" && d.positions === 24 &&
    /^\d{4}-W\d{2}$/.test(d.print.id) && d.print.stars > 0 && /T12:13:00Z$/.test(d.print.as_of) && /\.csv$/.test(dl);
  return { ok, detail: Object.assign(d, { download: dl, errors }) };
};

// ---------------------------------------------------------------- the fixes of the first full check
const fs = require("fs");
const os = require("os");
const TMP = process.env.MC_TMP || os.tmpdir();
const SAMPLE_JSON = path.join(EXPLORER_DIR, "sample", "population.json");
function overlapsOf(boxes) {
  const over = [];
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const p = boxes[i], q = boxes[j];
    if (p.x < q.x + q.w && p.x + p.w > q.x && p.y < q.y + q.h && p.y + p.h > q.y) over.push([p.text, q.text]);
  }
  return over;
}
// how much of the WebGL canvas is not the background colour (0..1)
async function inkShare(page) {
  return page.evaluate(() => {
    const c = document.getElementById("gl"), k = document.createElement("canvas");
    k.width = 200; k.height = 150;
    const x = k.getContext("2d");
    x.drawImage(c, 0, 0, 200, 150);
    const d = x.getImageData(0, 0, 200, 150).data;
    let n = 0;
    for (let i = 0; i < d.length; i += 4) if (Math.abs(d[i] - 14) + Math.abs(d[i + 1] - 18) + Math.abs(d[i + 2] - 23) > 24) n++;
    return n / (200 * 150);
  });
}

// a file whose rule's test vectors fail: the page clears the stage and the panels and names the file
checks.refuse_bad_vector = async (browser) => {
  const doc = JSON.parse(fs.readFileSync(SAMPLE_JSON, "utf8"));
  doc.rule.test_vectors[0].position = 0.5;
  doc.people = doc.people.slice(0, 20);
  const bad = path.join(TMP, "bad_vector.json");
  fs.writeFileSync(bad, JSON.stringify(doc));
  const { ctx, page, errors } = await openDisk(browser);
  const before = await inkShare(page);
  await page.setInputFiles("#file", bad);
  await page.waitForFunction(() => window.EXPLORER.refused, null, { timeout: 60000 });
  await settle(page, 400);
  const d = await page.evaluate(() => ({
    msg: document.getElementById("msg").hidden ? "" : document.getElementById("msg").textContent,
    source: document.getElementById("source").textContent, status: document.getElementById("status").textContent,
    readout: document.getElementById("readout").textContent, place: window.EXPLORER.place.size, labels: (window.EXPLORER.labelBoxes || []).length,
    groupBtns: document.querySelectorAll("#groupBtns button").length, person: document.getElementById("tab-person").textContent,
    checkTab: document.getElementById("tab-check").classList.contains("on"), check: document.getElementById("tab-check").textContent.slice(0, 200),
    gen: !document.getElementById("genBadge").hidden,
  }));
  const after = await inkShare(page);
  await shot(page, "explorer-30-refused");
  // a good file afterwards draws again
  await page.setInputFiles("#file", SAMPLE_JSON);
  await page.waitForFunction(() => window.EXPLORER.ready && !window.EXPLORER.refused, null, { timeout: 120000 });
  await settle(page, 900);
  const again = await page.evaluate(() => ({ place: window.EXPLORER.place.size, source: document.getElementById("source").textContent, msg: document.getElementById("msg").hidden }));
  await ctx.close();
  const ok = errors.length === 0 && /Refusing to draw bad_vector\.json/.test(d.msg) && /^refused: bad_vector\.json/.test(d.source) && /refused bad_vector\.json/.test(d.status) &&
    d.readout === "" && d.place === 0 && d.labels === 0 && d.groupBtns === 0 && /refused/.test(d.person) && d.checkTab && /Refused: bad_vector\.json/.test(d.check) &&
    !d.gen && before > 0.02 && after < 0.001 && again.place > 0 && /population\.json/.test(again.source) && again.msg;
  return { ok, detail: { refused: d, inkBefore: before, inkAfter: after, again, errors } };
};

// birth place region: a filter field and a split field
checks.region_filter = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const vals = await page.evaluate(() => [...document.querySelectorAll('#filters input[data-cat="birth_region"]')].map((c) => c.value));
  await page.click('#filters details[data-cat="birth_region"] summary');
  await page.uncheck('#filters input[data-cat="birth_region"][value="Europe"]');
  await settle(page, 500);
  const a = await page.evaluate(() => {
    const S = window.EXPLORER, f = S.catFields.find((c) => c.id === "birth_region");
    return { n: S.filtered.length, europe: S.filtered.filter((p) => f.get(p) === "Europe").length, london: S.filtered.filter((p) => p.place === "London").length,
      all: S.people.filter((p) => p.cur.latestCount > 0).length };
  });
  await shot(page, "explorer-31-region-filter");
  await page.click("#btnClearFilters");
  await select(page, "#selSplit", "birth_region");
  await settle(page, 600);
  const split = await page.evaluate(() => window.EXPLORER.panels.map((p) => p.title));
  await shot(page, "explorer-32-region-split");
  await ctx.close();
  const ok = errors.length === 0 && vals.indexOf("Europe") >= 0 && vals.indexOf("South Asia") >= 0 && a.europe === 0 && a.london === 0 && a.n < a.all && a.n > 0 &&
    split.length >= 5 && split.some((t) => /region.*Europe/.test(t));
  return { ok, detail: { values: vals, filtered: a, split, errors } };
};

// the timeline view: birth date (or age) across, two lines up and deep; the List's sort opens it
checks.timeline_view = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.click('#viewBtns button[data-view="time"]');
  await settle(page, 900);
  const L = await labels(page);
  const d = await page.evaluate(() => {
    const S = window.EXPLORER, rows = [];
    S.place.forEach((pl, i) => rows.push([S.people[i].birthMs, pl.w[0], pl.w[1], S.people[i].cur.lines[S.view.lines[0]].position]));
    rows.sort((a, b) => a[0] - b[0]);
    let mono = true;
    for (let k = 1; k < rows.length; k++) if (rows[k][1] < rows[k - 1][1] - 1e-9) mono = false;
    return { view: S.view, n: rows.length, mono, yExact: rows.every((r) => r[2] === r[3]), lo: rows[0][1], hi: rows[rows.length - 1][1],
      readout: document.getElementById("readout").textContent.slice(0, 160), picker: !document.getElementById("timePick").hidden,
      ticks: (S.labelBoxes || []).filter((b) => /^(19|20)\d\d$/.test(b.text)).map((b) => b.text) };
  });
  await shot(page, "explorer-33-timeline-birth");
  // age across, with a selected person's trail running along it
  await page.selectOption("#timeAxis", "age");
  await settle(page, 900);
  const age = await page.evaluate(() => {
    const S = window.EXPLORER, p = S.people.find((q) => q.takes.length >= 4 && q.birthMs !== null && S.place.has(q.i));
    PX.app.select(p.i);
    return { axis: S.view.axis, id: p.id };
  });
  await settle(page, 700);
  const ageTrail = await page.evaluate(() => (window.EXPLORER.trailEnds || []).map((e) => e.d[0]));
  await shot(page, "explorer-34-timeline-age-trail");
  // from the List: sort by birth date, then "show in 3-D"
  await page.keyboard.press("Escape");
  await page.click('#viewBtns button[data-view="sphere"]');
  await settle(page, 600);
  await page.click('#tabs button[data-tab="list"]');
  await settle(page, 300);
  await page.click("#sortIn3d");
  await settle(page, 900);
  const fromList = await page.evaluate(() => window.EXPLORER.view);
  await ctx.close();
  const ok = errors.length === 0 && d.view.kind === "time" && d.n > 0 && d.mono && d.yExact && d.lo <= -0.95 && d.hi >= 0.95 && L.poles.length === 6 && L.overlaps.length === 0 &&
    d.ticks.length >= 3 && d.picker && /Timeline/.test(d.readout) && age.axis === "age" && ageTrail.length === 2 && ageTrail[1] > ageTrail[0] &&
    fromList.kind === "time" && fromList.axis === "birth";
  return { ok, detail: { timeline: d, poles: L.poles, overlaps: L.overlaps, age, ageTrailX: ageTrail, fromList, errors } };
};

// the sphere view at 1100x700: narrower side panels, no pole names over each other, the bold group's six kept
checks.small_screen = async (browser) => {
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 700 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const errors = [];
  watch(page, errors);
  await page.goto(PAGE);
  await ready(page);
  const stageW = await page.evaluate(() => document.getElementById("stage").getBoundingClientRect().width);
  const out = { stageW };
  let ok = stageW >= 540;
  await page.click('#viewBtns button[data-view="sphere"]');
  await settle(page, 1000);
  const L = await labels(page);
  const bold = await page.evaluate(() => { const S = window.EXPLORER, t = S.model.triads.find((x) => x.id === (S.lastGroup || "T1")); return t.lines.flatMap((id) => [S.model.line[id].pole_a, S.model.line[id].pole_b]); });
  out.sphere = { poles: L.poles.length, overlaps: L.overlaps, missingBold: bold.filter((p) => L.poles.indexOf(p) < 0), readout: await page.evaluate(() => document.getElementById("readout").textContent) };
  await shot(page, "explorer-35-sphere-1100");
  if (L.overlaps.length || out.sphere.missingBold.length || L.poles.length < 12 || (L.poles.length < 42 && !/left out for room/.test(out.sphere.readout))) ok = false;
  // hovering near a line brings its names up
  const hov = await page.evaluate(() => {
    const S = window.EXPLORER, have = new Set((S.labelBoxes || []).filter((b) => b.line).map((b) => b.text));
    const missing = S.model.lineIds.find((id) => !have.has(S.model.line[id].pole_a) || !have.has(S.model.line[id].pole_b));
    if (!missing) return null;
    const m = S.scene.matrices(S.panels[0].rect, S.panels[0].cam), L = PX.app.visibleLines().find((l) => l.id === missing);
    const p = S.scene.project(m, PX.gl.scale(L.dir, 0.7 * L.len)), r = document.getElementById("gl").getBoundingClientRect();
    return { id: missing, x: r.left + p[0], y: r.top + p[1], poles: [S.model.line[missing].pole_a, S.model.line[missing].pole_b] };
  });
  if (hov) {
    await page.mouse.move(hov.x, hov.y);
    await settle(page, 400);
    const L2 = await labels(page);
    out.hover = { line: hov.id, shown: hov.poles.filter((p) => L2.poles.indexOf(p) >= 0).length, overlaps: L2.overlaps.length, hoverLine: await page.evaluate(() => window.EXPLORER.hoverLine) };
    await shot(page, "explorer-36-sphere-1100-hover-line");
    if (out.hover.hoverLine !== hov.id || out.hover.shown !== 2 || out.hover.overlaps) ok = false;
  }
  // both side panels hidden: the stage takes the width
  await page.mouse.move(5, 5);
  await settle(page, 300);
  await page.click("#btnLeft");
  await page.click("#btnRight");
  await settle(page, 600);
  const L3 = await labels(page);
  out.noPanels = { stageW: await page.evaluate(() => document.getElementById("stage").getBoundingClientRect().width), poles: L3.poles.length, overlaps: L3.overlaps.length };
  await shot(page, "explorer-37-sphere-1100-no-panels");
  if (out.noPanels.stageW < 1000 || L3.overlaps.length || L3.poles.length < L.poles.length) ok = false;
  await page.click("#btnLeft");
  await page.click("#btnRight");
  // every group at this size: six names, none over another
  out.groups = {};
  for (const g of ["T1", "T3", "T7"]) {
    await page.click('#groupBtns button[data-view="group:' + g + '"]');
    await settle(page, 900);
    const Lg = await labels(page);
    out.groups[g] = { poles: Lg.poles.length, overlaps: Lg.overlaps.length };
    if (Lg.poles.length !== 6 || Lg.overlaps.length) ok = false;
  }
  await shot(page, "explorer-38-group-1100");
  await ctx.close();
  return { ok: ok && errors.length === 0, detail: Object.assign(out, { errors }) };
};

// Solo and Compare with no one picked: a hint on the stage and a faint, clickable cloud
checks.solo_compare_empty = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.click('#modeBtns button[data-mode="solo"]');
  await settle(page, 700);
  const a = await page.evaluate(() => ({ hint: document.getElementById("hint").hidden ? "" : document.getElementById("hint").textContent, ctx: window.EXPLORER.context.size,
    onScreen: window.EXPLORER.screen.filter((q) => q.context).length }));
  await shot(page, "explorer-39-solo-empty");
  // click a faint point: that person is picked
  const xy = await page.evaluate(() => {
    const S = window.EXPLORER, r = document.getElementById("gl").getBoundingClientRect(), ro = document.getElementById("readout").getBoundingClientRect(), hb = document.getElementById("hint").getBoundingClientRect();
    const out = (q, b) => !(r.left + q.x > b.left - 8 && r.left + q.x < b.right + 8 && r.top + q.y > b.top - 8 && r.top + q.y < b.bottom + 8);
    // a faint point with no other point within 6 px
    const q = S.screen.filter((s) => s.context && out(s, ro) && out(s, hb)).find((s) => S.screen.every((t) => t === s || Math.hypot(t.x - s.x, t.y - s.y) > 6));
    return q ? [r.left + q.x, r.top + q.y, q.i] : null;
  });
  await page.mouse.click(xy[0], xy[1]);
  await settle(page, 900);
  const b = await page.evaluate(() => ({ sel: window.EXPLORER.selected.slice(), hint: !document.getElementById("hint").hidden, shown: window.EXPLORER.place.size }));
  await shot(page, "explorer-40-solo-picked");
  await page.keyboard.press("Escape");
  await settle(page, 400);
  const c = await page.evaluate(() => ({ sel: window.EXPLORER.selected.length, hint: !document.getElementById("hint").hidden }));
  // Compare: two clicks on faint points make a pair, side by side
  await page.click('#modeBtns button[data-mode="compare"]');
  await settle(page, 700);
  const hintCompare = await page.evaluate(() => document.getElementById("hint").textContent);
  const picks = [];
  for (let k = 0; k < 2; k++) {
    const q = await page.evaluate((k) => {
      const S = window.EXPLORER, r = document.getElementById("gl").getBoundingClientRect(), ro = document.getElementById("readout").getBoundingClientRect(), hb = document.getElementById("hint").getBoundingClientRect();
      const out = (q, b) => !(r.left + q.x > b.left - 8 && r.left + q.x < b.right + 8 && r.top + q.y > b.top - 8 && r.top + q.y < b.bottom + 8);
      const cand = S.screen.filter((s) => s.context && out(s, ro) && out(s, hb) && S.screen.every((t) => t === s || Math.hypot(t.x - s.x, t.y - s.y) > 6));
      const q = cand[(k * 7) % cand.length];
      return q ? [r.left + q.x, r.top + q.y, q.i] : null;
    }, k);
    await page.mouse.click(q[0], q[1]);
    picks.push(q[2]);
    await settle(page, 700);
  }
  const d = await page.evaluate(() => ({ sel: window.EXPLORER.selected.slice(), panels: window.EXPLORER.panels.length, hint: !document.getElementById("hint").hidden }));
  await shot(page, "explorer-41-compare-picked");
  await ctx.close();
  const ok = errors.length === 0 && /Solo: no one picked/.test(a.hint) && a.ctx > 100 && a.onScreen > 100 && b.sel.length === 1 && b.sel[0] === xy[2] && !b.hint && b.shown === 1 &&
    c.sel === 0 && c.hint && /Compare/.test(hintCompare) && d.sel.length === 2 && d.sel[0] === picks[0] && d.sel[1] === picks[1] && d.panels === 3 && !d.hint;
  return { ok, detail: { solo: a, picked: b, afterEsc: c, hintCompare, compare: d, errors } };
};

// the selected person's trail: thick, bright, a ringed marker per take, dated ends, spikes faded
checks.trail_selected = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const p = await page.evaluate(() => {
    const S = window.EXPLORER, p = S.people.find((q) => q.takes.length >= 5 && q.cur.sphere.lines_placed === 21) || S.people.find((q) => q.takes.length >= 4);
    PX.app.select(p.i);
    PX.app.setMode("solo");
    return { id: p.id, takes: p.takes.length };
  });
  await settle(page, 1000);
  const d = await page.evaluate(() => {
    const S = window.EXPLORER;
    return { ends: (S.trailEnds || []).length, dated: (S.labelBoxes || []).filter((b) => /^(first )?\d{4}-\d\d-\d\d$/.test(b.text)).map((b) => b.text) };
  });
  await shot(page, "explorer-42-solo-trail");
  await page.click('#groupBtns button[data-view="group:T3"]');
  await settle(page, 900);
  await shot(page, "explorer-43-solo-trail-T3");
  await ctx.close();
  const ok = errors.length === 0 && d.ends === 2 && d.dated.length >= 1;
  return { ok, detail: Object.assign(p, d, { errors }) };
};

// answers behind: a "reversed" tag on every d = -1 row, the column named contribution
checks.reversed_tag = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const pick = await page.evaluate(() => {
    const S = window.EXPLORER, M = S.model;
    for (const p of S.people) {
      if (!p.cur || !p.cur.latestCount) continue;
      const sc = M.score(p.rows, S.asOfIso, { behind: true });
      for (const id of M.lineIds) {
        if (M.idealLines.has(id)) continue;
        const rows = sc.lines[id].answers_behind || [];
        const neg = rows.filter((e) => e.d < 0).length;
        if (neg >= 2 && neg < rows.length) return { i: p.i, id, neg, n: rows.length };
      }
    }
    return null;
  });
  await page.evaluate((i) => PX.app.select(i), pick.i);
  await settle(page, 500);
  await page.click('#tab-person .bar[data-line="' + pick.id + '"]');
  await settle(page, 400);
  const d = await page.evaluate(() => {
    const t = document.querySelector("#tab-person table.ans");
    const head = [...t.querySelectorAll("th")].map((x) => x.textContent);
    const rows = [...t.querySelectorAll("tr.arow")];
    return { head, tagged: rows.filter((r) => /reversed/.test(r.textContent)).length, rows: rows.length, note: (document.querySelector(".behindbox .note:last-child") || {}).textContent };
  });
  await page.evaluate(() => { const b = document.querySelector(".behindbox"); if (b) b.scrollIntoView(); });
  await shot(page, "explorer-44-reversed-tag");
  await ctx.close();
  const ok = errors.length === 0 && d.head.indexOf("contribution") >= 0 && d.head.indexOf("pull") < 0 && d.tagged === pick.neg && d.rows === pick.n && /reversed/.test(d.note || "");
  return { ok, detail: { pick, table: d, errors } };
};

// the number boxes apply while typing, without leaving the box
checks.number_filter_typing = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const before = await page.evaluate(() => window.EXPLORER.filtered.length);
  await page.click("#fAgeMin");
  await page.keyboard.type("30");
  await settle(page, 700);
  const a = await page.evaluate(() => ({ n: window.EXPLORER.filtered.length, focus: document.activeElement.id, young: window.EXPLORER.filtered.filter((p) => p.age === null || p.age < 30).length }));
  await page.keyboard.press("Backspace");
  await page.keyboard.press("Backspace");
  await page.keyboard.type("50");
  await settle(page, 700);
  const b = await page.evaluate(() => ({ n: window.EXPLORER.filtered.length, young: window.EXPLORER.filtered.filter((p) => p.age === null || p.age < 50).length }));
  await ctx.close();
  const ok = errors.length === 0 && a.n < before && a.focus === "fAgeMin" && a.young === 0 && b.n < a.n && b.young === 0;
  return { ok, detail: { before, typed30: a, typed50: b, errors } };
};

// the parallel strip names both poles of every row
checks.parallel_poles = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.click('#tabs button[data-tab="parallel"]');
  await settle(page, 400);
  const d = await page.evaluate(() => {
    const S = window.EXPLORER, rows = S.parallelRows || [];
    return { n: rows.length, ok: rows.every((r) => r.pole_a === S.model.line[r.id].pole_a && r.pole_b === S.model.line[r.id].pole_b), first: rows[0] };
  });
  await shot(page, "explorer-45-parallel-poles");
  await ctx.close();
  return { ok: errors.length === 0 && d.n === 21 && d.ok, detail: Object.assign(d, { errors }) };
};

// the observer twin: a generated person with an observer form, in group 3 (MF on x) and the sphere view
checks.observer_twin = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const p = await page.evaluate(() => {
    const S = window.EXPLORER;
    // someone with an observer form who has a point in group 3 (MF, FITS, MANNER all with a position)
    const ps = S.people.filter((q) => q.cur.ghosts && q.cur.ghosts.observer_MF !== null && q.cur.ghosts.observer_MF !== undefined && q.cur.lines.MF.placed &&
      ["MF", "FITS", "MANNER"].every((id) => q.cur.lines[id].position !== null));
    const q = ps[0];
    PX.app.select(q.i);
    return { n: ps.length, id: q.id, observer: q.cur.ghosts.observer_MF, ideal: q.cur.ghosts.ideal_MF, mf: q.cur.lines.MF.position };
  });
  await page.click('#groupBtns button[data-view="group:T3"]');
  await settle(page, 1000);
  const t3 = await page.evaluate(() => (window.EXPLORER.labelBoxes || []).map((b) => b.text).filter((t) => /observer twin|ideal|before 16/.test(t)));
  await shot(page, "explorer-46-observer-twin-T3");
  await page.click('#viewBtns button[data-view="sphere"]');
  await settle(page, 1000);
  const sph = await page.evaluate(() => (window.EXPLORER.labelBoxes || []).map((b) => b.text).filter((t) => /observer twin/.test(t)));
  await shot(page, "explorer-47-observer-twin-sphere");
  const person = await page.evaluate(() => document.getElementById("tab-person").textContent);
  await ctx.close();
  const ok = errors.length === 0 && p.n >= 5 && t3.some((t) => /^observer twin MF/.test(t)) && sph.length === 1 && /observer MF/.test(person);
  return { ok, detail: { person: p, t3, sphere: sph, errors } };
};

// zoom toward the mouse; tick numbers off the lines; pole names clear of the end ticks
checks.zoom_and_ticks = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const L = await labels(page);
  const d0 = await page.evaluate(() => {
    const S = window.EXPLORER, b = S.labelBoxes || [];
    const ticks = b.filter((x) => /^[+−]\d(\.5)?$/.test(x.text)), poles = b.filter((x) => x.line);
    // the screen segments of the three axes; a tick number's box must not sit on any of them
    const m = S.scene.matrices(S.panels[0].rect, S.panels[0].cam);
    const segs = PX.app.visibleLines().map((l) => [S.scene.project(m, PX.gl.scale(l.dir, -1)), S.scene.project(m, PX.gl.scale(l.dir, 1))]);
    const crosses = (bx, a, c) => {
      for (let k = 0; k <= 40; k++) { const t = k / 40, x = a[0] + (c[0] - a[0]) * t, y = a[1] + (c[1] - a[1]) * t; if (x > bx.x + 1 && x < bx.x + bx.w - 1 && y > bx.y + 1 && y < bx.y + bx.h - 1) return true; }
      return false;
    };
    const onLine = ticks.filter((t) => segs.some(([a, c]) => a && c && crosses(t, a, c))).map((t) => t.text);
    // the screen points of the six end ticks; no pole name box covers one
    const ends = PX.app.visibleLines().flatMap((l) => [-1, 1].map((s) => S.scene.project(m, PX.gl.scale(l.dir, s))));
    const touch = poles.filter((p) => ends.some((e) => e && e[0] > p.x - 3 && e[0] < p.x + p.w + 3 && e[1] > p.y - 3 && e[1] < p.y + p.h + 3)).map((p) => p.text);
    return { ticks: ticks.length, onLine, touch };
  });
  await shot(page, "explorer-48-default-ticks");
  // zoom toward a point near the edge: it stays under the mouse
  const tgt = await page.evaluate(() => {
    const S = window.EXPLORER, r = document.getElementById("gl").getBoundingClientRect();
    const q = S.screen.filter((s) => s.x > r.width * 0.65 && s.y > r.height * 0.55 && s.y < r.height * 0.9).sort((a, b) => b.x - a.x)[0];
    return { x: r.left + q.x, y: r.top + q.y, i: q.i };
  });
  await page.mouse.move(tgt.x, tgt.y);
  for (let k = 0; k < 6; k++) { await page.mouse.wheel(0, -200); await page.waitForTimeout(60); }
  await settle(page, 500);
  const after = await page.evaluate((i) => { const S = window.EXPLORER, r = document.getElementById("gl").getBoundingClientRect(), q = S.screen.find((s) => s.i === i); return q ? { x: r.left + q.x, y: r.top + q.y, dist: S.scene.cam.dist } : null; }, tgt.i);
  await shot(page, "explorer-49-zoomed-to-mouse");
  await ctx.close();
  const drift = after ? Math.hypot(after.x - tgt.x, after.y - tgt.y) : 999;
  const ok = errors.length === 0 && L.overlaps.length === 0 && d0.ticks >= 8 && d0.onLine.length === 0 && d0.touch.length === 0 && after && after.dist < 4 && drift < 6;
  return { ok, detail: { ticks: d0, overlaps: L.overlaps, target: tgt, after, drift: Math.round(drift * 10) / 10, errors } };
};

// the star-map print: R from the frame, each of group 1's second poles on its skybox direction, and every
// star's dir = R x / |x|
checks.starmap_orientation = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const d = await page.evaluate(() => {
    const S = window.EXPLORER, sm = PX.app.starmap(null), R = sm.rotation_R;
    let worst = 0, n = 0;
    S.people.forEach((p) => {
      const sc = S.model.score(p.rows, sm.as_of, { behind: false, ghosts: false, views: false });
      const st = sm.stars.find((s) => s.star_id === p.star);
      if (!st || !sc.sphere.x) return;
      const r = Math.hypot(...sc.sphere.x), u = sc.sphere.x.map((v) => v / r);
      const want = R.map((row) => row[0] * u[0] + row[1] * u[1] + row[2] * u[2]);
      worst = Math.max(worst, Math.hypot(want[0] - st.dir[0], want[1] - st.dir[1], want[2] - st.dir[2]));
      n++;
    });
    // last week's print must be of an earlier week (as python3 -m polar starmap)
    let sameWeek = null;
    try { PX.app.starmap(sm); } catch (e) { sameWeek = e.message; }
    return { R, check: sm.rotation_check, rule: sm.rotation_rule, decided: sm.orientation_decided, orientation: sm.orientation, stars: sm.stars.length, n, worst,
      versions: [sm.key_version, sm.frame_version, sm.rule_version, sm.lines_version, sm.views_version], sameWeek };
  });
  await ctx.close();
  const ok = errors.length === 0 && d.check.determinant === 1 && d.check.poles.length === 3 && d.check.poles.every((c) => c.ok) &&
    d.check.poles.map((c) => c.to).join() === "south,up,west" && d.n === d.stars && d.n > 0 && d.worst < 2e-5 && /delegation/.test(d.decided) &&
    /P-18t/.test(d.decided) && d.versions.every(Boolean) && /earlier week/.test(d.sameWeek || "");
  return { ok, detail: Object.assign(d, { errors }) };
};

// ---------------------------------------------------------------- the fixes of the second full check
function boxOver(p, q) { return p.x < q.x + q.w && p.x + p.w > q.x && p.y < q.y + q.h && p.y + p.h > q.y; }
async function faintPoint(page, k) {
  return page.evaluate((k) => {
    const S = window.EXPLORER, r = document.getElementById("gl").getBoundingClientRect(), ro = document.getElementById("readout").getBoundingClientRect();
    const out = (q, b) => !(r.left + q.x > b.left - 8 && r.left + q.x < b.right + 8 && r.top + q.y > b.top - 8 && r.top + q.y < b.bottom + 8);
    const cand = S.screen.filter((s) => s.context && out(s, ro) && S.screen.every((t) => t === s || Math.hypot(t.x - s.x, t.y - s.y) > 6));
    const q = cand[(k * 7) % cand.length];
    return q ? [r.left + q.x, r.top + q.y, q.i] : null;
  }, k);
}

// Compare with two: an overview strip with the faint cloud (a click there adds a third person) over two
// large stars, each centred in its panel with its spikes drawn out to fill it; the hover card goes
checks.compare_stars = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.click('#modeBtns button[data-mode="compare"]');
  await settle(page, 600);
  const picks = [];
  for (let k = 0; k < 2; k++) {
    const q = await faintPoint(page, k + 1);
    await page.mouse.move(q[0], q[1]);
    await settle(page, 200);
    await page.mouse.click(q[0], q[1]);
    picks.push(q[2]);
    await settle(page, 800);
  }
  const d = await page.evaluate(() => {
    const S = window.EXPLORER;
    return { sel: S.selected.slice(), panels: S.panels.map((p) => ({ star: !!p.star, overview: !!p.overview, rect: p.rect })), ctxOnScreen: S.screen.filter((q) => q.context).length,
      stars: S.starInfo.map((s) => ({ i: s.i, dx: Math.round(Math.abs(s.cx - (s.rect.x + s.rect.w / 2))), dy: Math.round(Math.abs(s.cy - (s.rect.y + s.rect.h / 2))),
        reachShare: Math.round(s.reachPx / (Math.min(s.rect.w, s.rect.h) / 2) * 100) / 100, spikes: s.spikes, labels: s.labels })),
      hover: document.getElementById("hover").hidden, note: document.getElementById("modeNote").textContent };
  });
  await shot(page, "explorer-50-compare-stars");
  // a third person from the overview's faint cloud
  const q3 = await faintPoint(page, 5);
  await page.mouse.click(q3[0], q3[1]);
  await settle(page, 800);
  const e = await page.evaluate(() => ({ sel: window.EXPLORER.selected.slice(), panels: window.EXPLORER.panels.length }));
  await shot(page, "explorer-51-compare-third");
  await ctx.close();
  const ok = errors.length === 0 && d.sel.join() === picks.join() && d.panels.length === 3 && d.panels[0].overview && d.panels[1].star && d.panels[2].star &&
    d.ctxOnScreen > 100 && d.stars.length === 2 && d.stars.every((s) => s.dx <= 2 && s.dy <= 2 && s.reachShare >= 0.5 && s.spikes >= 15 && s.labels.length >= 3) &&
    d.hover && /overview/.test(d.note) && e.sel.length === 3 && e.sel[2] === q3[2] && e.panels === 1;
  return { ok, detail: { picks, compare2: d, third: e, errors } };
};

// all 21 lines in a group view at 1100x700: no pole name over another, the group's six kept, and the readout
// says how many were left out for room
checks.all_lines_group_small = async (browser) => {
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 700 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const errors = [];
  watch(page, errors);
  await page.goto(PAGE);
  await ready(page);
  const out = {};
  let ok = true;
  for (const g of ["T1", "T3", "T7"]) {
    await page.click('#groupBtns button[data-view="group:' + g + '"]');
    await page.check("#optAllLines");
    await settle(page, 900);
    const L = await labels(page);
    const d = await page.evaluate(() => {
      const S = window.EXPLORER, t = S.model.triads.find((x) => x.id === S.view.id);
      return { six: t.lines.flatMap((id) => [S.model.line[id].pole_a, S.model.line[id].pole_b]), readout: document.getElementById("readout").textContent, hidden: S.hiddenPoles };
    });
    out[g] = { poles: L.poles.length, overlaps: L.overlaps, missingSix: d.six.filter((p) => L.poles.indexOf(p) < 0), hidden: d.hidden, note: /left out for room/.test(d.readout) };
    if (L.overlaps.length || out[g].missingSix.length || (L.poles.length < 42 && !out[g].note) || L.poles.length + d.hidden !== 42) ok = false;
    if (g === "T1") await shot(page, "explorer-52-all21-group-1100");
  }
  await ctx.close();
  return { ok: ok && errors.length === 0, detail: Object.assign(out, { errors }) };
};

// a selected person's trail: pole names keep off the take markers and the selection ring, and the dated
// trail labels keep off the pole names
checks.labels_off_marks = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const out = [];
  const ppl = await page.evaluate(() => window.EXPLORER.people.filter((q) => q.takes.length >= 4 && q.cur.sphere.lines_placed === 21).slice(0, 6).map((q) => q.i));
  for (const i of ppl) {
    await page.evaluate((i) => { PX.app.select(i); PX.app.setMode("solo"); }, i);
    await settle(page, 900);
    const d = await page.evaluate(() => {
      const S = window.EXPLORER, b = S.labelBoxes || [], marks = S.markBoxes || [];
      const poles = b.filter((x) => x.line), dated = b.filter((x) => x.trail);
      const over = (p, q) => p.x < q.x + q.w && p.x + p.w > q.x && p.y < q.y + q.h && p.y + p.h > q.y;
      return { marks: marks.length, poleOnMark: poles.filter((p) => marks.some((m) => over(p, m))).map((p) => p.text), datedOnPole: dated.filter((t) => poles.some((p) => over(t, p))).map((t) => t.text), dated: dated.length };
    });
    out.push(Object.assign({ i }, d));
  }
  await shot(page, "explorer-53-solo-trail-labels");
  await ctx.close();
  const ok = errors.length === 0 && out.length >= 3 && out.every((d) => d.marks >= 2 && d.poleOnMark.length === 0 && d.datedOnPole.length === 0);
  return { ok, detail: { out, errors } };
};

// the fit view: every pole name has a leader to its line's end; the sphere view fades the far side's names
checks.fit_leaders_and_fade = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.click('#viewBtns button[data-view="pca"]');
  await settle(page, 1000);
  const fit = await page.evaluate(() => {
    const b = (window.EXPLORER.labelBoxes || []).filter((x) => x.line);
    const dist = (x) => { const lx = Math.max(x.x, Math.min(x.leadFrom[0], x.x + x.w)), ly = Math.max(x.y, Math.min(x.leadFrom[1], x.y + x.h)); return Math.hypot(lx - x.leadFrom[0], ly - x.leadFrom[1]); };
    return { poles: b.length, withLeader: b.filter((x) => x.leadFrom).length, far: b.filter((x) => x.leadFrom && dist(x) > 3).length, maxGap: Math.round(Math.max(0, ...b.filter((x) => x.leadFrom).map(dist))) };
  });
  const Lf = await labels(page);
  await shot(page, "explorer-54-fit-leaders");
  await page.click('#viewBtns button[data-view="sphere"]');
  await settle(page, 1000);
  const sph = await page.evaluate(() => {
    const b = (window.EXPLORER.labelBoxes || []).filter((x) => x.line);
    return { poles: b.length, faded: b.filter((x) => x.alpha < 0.6).length, full: b.filter((x) => x.alpha >= 0.99).length, leaders: b.filter((x) => x.leadFrom).length };
  });
  const Ls = await labels(page);
  await shot(page, "explorer-55-sphere-fade");
  await ctx.close();
  const ok = errors.length === 0 && fit.poles > 10 && fit.withLeader === fit.poles && Lf.overlaps.length === 0 && sph.faded >= 3 && sph.full >= 6 && sph.leaders >= 30 && Ls.overlaps.length === 0;
  return { ok, detail: { fit, sphere: sph, overlaps: [Lf.overlaps.length, Ls.overlaps.length], errors } };
};

// side panels and overlays: the answers table (wording on its own row, full dates), the List's headers,
// an opaque hover card, the Filters shortcut, Channels closed, the right panel's width by drag
checks.legibility = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const out = {};
  out.left = await page.evaluate(() => ({ chanOpen: document.getElementById("chanBlock").open, order: [...document.querySelectorAll("#left > section")].map((s) => s.id || (s.querySelector("details") || {}).id) }));
  await page.click('#jump button[data-jump="secFilters"]');
  await settle(page, 400);
  out.jump = await page.evaluate(() => { const L = document.getElementById("left").getBoundingClientRect(), f = document.getElementById("secFilters").getBoundingClientRect(); return { top: Math.round(f.top - L.top), visible: f.top >= L.top && f.top < L.bottom - 100 }; });
  await shot(page, "explorer-56-filters-shortcut");
  await page.click('#jump button[data-jump="chanBlock"]');
  await settle(page, 300);
  out.chanOpened = await page.evaluate(() => document.getElementById("chanBlock").open);
  // the hover card
  const q = await page.evaluate(() => { const S = window.EXPLORER, r = document.getElementById("gl").getBoundingClientRect(); const s = S.screen.filter((x) => x.x > 300 && x.y > 300)[0]; return [r.left + s.x, r.top + s.y]; });
  await page.mouse.move(q[0], q[1]);
  await settle(page, 300);
  out.hover = await page.evaluate(() => { const h = document.getElementById("hover"); return { shown: !h.hidden, bg: getComputedStyle(h).backgroundColor }; });
  await shot(page, "explorer-57-hover-opaque");
  // the answers behind a line
  await clickPoint(page, 3);
  await page.mouse.move(5, 5);
  await page.click('#tab-person .bar[data-line="OPEN"]');
  await settle(page, 400);
  out.answers = await page.evaluate(() => {
    const t = document.querySelector("#tab-person table.ans");
    const a = [...t.querySelectorAll("tr.arow")], w = [...t.querySelectorAll("tr.wrow")];
    const dates = a.map((r) => r.children[1].textContent);
    const tab = document.getElementById("tab-person").getBoundingClientRect(), tb = t.getBoundingClientRect();
    return { rows: a.length, wording: w.length, wordingNext: a.every((r) => r.nextElementSibling && r.nextElementSibling.classList.contains("wrow")), dates: dates.slice(0, 3),
      fullDates: dates.every((d) => /^\d{4}-\d\d-\d\d$/.test(d)), fits: tb.right <= tab.right + 1, rowH: Math.round(Math.max(...a.map((r) => r.getBoundingClientRect().height))) };
  });
  await page.evaluate(() => { const b = document.querySelector(".behindbox"); if (b) b.scrollIntoView(); });
  await shot(page, "explorer-58-answers-table");
  // the List: headers apart, and sorted by birth date the last column is not the birth date again
  await page.click('#tabs button[data-tab="list"]');
  await settle(page, 400);
  out.list = await page.evaluate(() => {
    const hd = [...document.querySelectorAll("#vlist .vrow.hd span")];
    const text = (s) => { const r = document.createRange(); r.selectNodeContents(s); return r.getBoundingClientRect(); };
    const gaps = [];
    for (let k = 1; k < hd.length; k++) gaps.push(Math.round(text(hd[k]).left - text(hd[k - 1]).right));
    return { heads: hd.map((s) => s.textContent), minGap: Math.min(...gaps), sorted: (document.querySelector("#vlist .vrow.hd .sorted") || {}).textContent };
  });
  await shot(page, "explorer-59-list-headers");
  // the right panel's edge, dragged 160 px to the left
  const g = await page.evaluate(() => { const r = document.getElementById("rightGrip").getBoundingClientRect(); return [r.left + r.width / 2, r.top + 300, document.getElementById("right").getBoundingClientRect().width]; });
  await page.mouse.move(g[0], g[1]);
  await page.mouse.down();
  await page.mouse.move(g[0] - 160, g[1], { steps: 8 });
  await page.mouse.up();
  await settle(page, 400);
  out.resize = await page.evaluate((w0) => ({ before: w0, after: Math.round(document.getElementById("right").getBoundingClientRect().width), stage: Math.round(document.getElementById("stage").getBoundingClientRect().width) }), g[2]);
  await page.click('#tabs button[data-tab="person"]');
  await settle(page, 300);
  await page.click('#tab-person .bar[data-line="OPEN"]');
  await settle(page, 300);
  await page.evaluate(() => { const b = document.querySelector(".behindbox"); if (b) b.scrollIntoView(); });
  await shot(page, "explorer-60-right-panel-wider");
  await ctx.close();
  const ok = errors.length === 0 && !out.left.chanOpen && out.left.order.indexOf("secFilters") >= 0 && out.left.order.indexOf("secFilters") < out.left.order.indexOf("chanBlock") &&
    out.jump.visible && out.chanOpened && out.hover.shown && /^rgb\(/.test(out.hover.bg) &&
    out.answers.rows > 0 && out.answers.wording === out.answers.rows && out.answers.wordingNext && out.answers.fullDates && out.answers.fits &&
    out.list.minGap >= 4 && out.list.heads[5] === "answers" && /birth date/.test(out.list.sorted || "") && out.resize.after >= out.resize.before + 150;
  return { ok, detail: Object.assign(out, { errors }) };
};

// a file dropped on the page, with a person born in a place the sample does not have
checks.drop_file = async (browser) => {
  const doc = JSON.parse(fs.readFileSync(SAMPLE_JSON, "utf8"));
  doc.people = doc.people.slice(0, 30);
  const who = doc.people.find((p) => (p.answers || []).length > 100) || doc.people[0];
  who.about_you.birth_place = { name: "Reykjavik", lat: 64.1466, lon: -21.9426 };
  const text = JSON.stringify(doc);
  const { ctx, page, errors } = await openDisk(browser);
  await page.evaluate((text) => {
    const dt = new DataTransfer();
    dt.items.add(new File([text], "dropped_export.json", { type: "application/json" }));
    const fire = (type) => document.body.dispatchEvent(new DragEvent(type, { dataTransfer: dt, bubbles: true, cancelable: true }));
    fire("dragenter"); fire("dragover");
    window.__dropShown = !document.getElementById("drop").hidden;
    fire("drop");
  }, text);
  await page.waitForFunction(() => window.EXPLORER.ready && /dropped_export\.json/.test(window.EXPLORER.source), null, { timeout: 120000 });
  await settle(page, 900);
  const d = await page.evaluate((id) => {
    const S = window.EXPLORER, p = S.people.find((q) => q.id === id);
    const reg = S.catFields.find((c) => c.id === "birth_region");
    PX.app.select(p.i);
    return { dropShown: window.__dropShown, dropHidden: document.getElementById("drop").hidden, people: S.people.length, source: document.getElementById("source").textContent,
      chips: [...document.querySelectorAll('#filters input[data-cat="birth_place"]')].map((c) => c.value).filter((v) => /Reykjavik/.test(v)),
      region: reg.get(p), placed: S.place.has(p.i) };
  }, who.person_id);
  await settle(page, 600);
  const person = await page.evaluate(() => document.getElementById("tab-person").textContent);
  await shot(page, "explorer-61-dropped-file");
  await ctx.close();
  const ok = errors.length === 0 && d.dropShown && d.dropHidden && d.people === 30 && /dropped_export\.json · 30 people/.test(d.source) && d.chips.length === 1 && d.region === "Europe" &&
    d.placed && /Reykjavik/.test(person);
  return { ok, detail: Object.assign(d, { errors }) };
};

// Play runs the as-of date forward to the end of the timeline, then stops
checks.play_to_end = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.evaluate(() => { const a = document.getElementById("asof"); a.value = String(+a.max - 30); a.dispatchEvent(new Event("input")); });
  await page.waitForFunction(() => window.EXPLORER.asOfIso !== window.EXPLORER.doc.export.as_of, null, { timeout: 30000 });
  const start = await page.evaluate(() => window.EXPLORER.asOfIso);
  await page.click("#btnPlay");
  await settle(page, 200);
  const playing = await page.evaluate(() => document.getElementById("btnPlay").textContent);
  const seen = [];
  for (let k = 0; k < 6; k++) { await settle(page, 450); seen.push(await page.evaluate(() => window.EXPLORER.asOfIso.slice(0, 10))); }
  await page.waitForFunction(() => document.getElementById("btnPlay").textContent === "Play", null, { timeout: 30000 });
  await settle(page, 600);
  const end = await page.evaluate(() => ({ iso: window.EXPLORER.asOfIso, exp: window.EXPLORER.doc.export.as_of, v: document.getElementById("asof").value, max: document.getElementById("asof").max, label: document.getElementById("asofLabel").textContent }));
  await shot(page, "explorer-62-play-ended");
  await ctx.close();
  const ok = errors.length === 0 && playing === "Pause" && end.iso === end.exp && end.v === end.max && /\(export\)/.test(end.label) && new Set(seen).size >= 3;
  return { ok, detail: { start, playing, seen, end, errors } };
};

// trails for everyone shown: each coloured by date, from violet (first take) to near white (the as-of date)
checks.trails_by_date = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.evaluate(() => { document.getElementById("chanBlock").open = true; });
  await page.check("#optTrailsAll");
  await settle(page, 800);
  const d = await page.evaluate(() => {
    const t = window.EXPLORER.trailStats || [];
    // each trail ends near white at the as-of date and starts darker and more violet; its first segment is
    // coloured at that segment's end, so a trail whose first take is long before the next starts paler
    const bad = t.filter((x) => !(x.last[0] > 0.9 && x.last[2] > 0.99 && x.first[0] < x.last[0] && x.first[2] - x.first[0] >= x.last[2] - x.last[0] - 1e-9));
    const violet = t.filter((x) => x.first[0] < 0.6 && x.first[2] > x.first[0] + 0.25).length;
    return { n: t.length, sample: t.slice(0, 2), bad: bad.slice(0, 3), violetStarts: violet, rampOk: bad.length === 0 && violet > t.length / 2 };
  });
  await shot(page, "explorer-63-trails-by-date");
  await ctx.close();
  return { ok: errors.length === 0 && d.n > 20 && d.rampOk, detail: Object.assign(d, { errors }) };
};

// the star-map print's "use last week's print" branch: confirm accepted, last week's file picked; the print
// names it, keeps each star's first print, and holds the direction of near-centre stars
checks.print_with_previous = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const prev = await page.evaluate(() => {
    const S = window.EXPLORER;
    PX.app.setAsOf(S.maxMs - 8 * 86400000, true);
    const sm = PX.app.starmap(null);
    PX.app.setAsOf(S.maxMs, true);
    return sm;
  });
  const prevFile = path.join(TMP, "starmap-" + prev.print_id + ".json");
  fs.writeFileSync(prevFile, JSON.stringify(prev));
  page.once("dialog", (dl) => dl.accept());
  const chooser = page.waitForEvent("filechooser", { timeout: 15000 });
  const dlp = page.waitForEvent("download", { timeout: 30000 });
  await page.click("#btnPrint");
  const fc = await chooser;
  await fc.setFiles(prevFile);
  const dl = await dlp;
  const file = path.join(TMP, dl.suggestedFilename());
  await dl.saveAs(file);
  const sm = JSON.parse(fs.readFileSync(file, "utf8"));
  const pmap = {};
  prev.stars.forEach((s) => { pmap[s.star_id] = s; });
  const held = sm.stars.filter((s) => s.held);
  const d = { prev: prev.print_id, print: sm.print_id, previous_print: sm.previous_print, stars: sm.stars.length, held: held.length,
    heldSameDir: held.every((s) => pmap[s.star_id] && pmap[s.star_id].dir.join() === s.dir.join()),
    heldUnderRadius: held.every((s) => s.lean < sm.hold_radius),
    nearNotHeld: sm.stars.filter((s) => !s.held && s.lean < sm.hold_radius && pmap[s.star_id]).length,
    firstKept: sm.stars.filter((s) => pmap[s.star_id]).every((s) => s.first_print === (pmap[s.star_id].first_print || prev.print_id)),
    status: await page.evaluate(() => document.getElementById("status").textContent) };
  await ctx.close();
  const ok = errors.length === 0 && d.prev !== d.print && d.previous_print === d.prev && d.heldSameDir && d.heldUnderRadius && d.nearNotHeld === 0 && d.firstKept &&
    new RegExp("held directions from " + d.prev).test(d.status);
  return { ok, detail: Object.assign(d, { errors }) };
};

// WCAG contrast ratio of two "rgb(r, g, b)" colours
function contrast(a, b) {
  const lum = (s) => {
    const c = s.match(/[\d.]+/g).slice(0, 3).map((v) => +v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)));
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  };
  const x = lum(a), y = lum(b);
  return Math.round((Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) * 100) / 100;
}

// the nearest-people links (Person tab) are a light colour on the panel, underlined on hover, and a click
// selects that person
checks.near_links_readable = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.evaluate(() => PX.app.select([...window.EXPLORER.place.keys()][5], false));
  await settle(page, 500);
  const a = await page.$("#tab-person a[data-near]");
  if (!a) { await ctx.close(); return { ok: false, detail: "no nearest-people link" }; }
  await a.scrollIntoViewIfNeeded();
  const before = await page.evaluate(() => {
    const a = document.querySelector("#tab-person a[data-near]"), cs = getComputedStyle(a);
    let el = a, bg = "rgba(0, 0, 0, 0)";
    while (el && /rgba\(0, 0, 0, 0\)|transparent/.test(bg)) { bg = getComputedStyle(el).backgroundColor; el = el.parentElement; }
    return { color: cs.color, bg, deco: cs.textDecorationLine, target: +a.dataset.near };
  });
  await a.hover();
  await settle(page, 150);
  const hoverDeco = await page.evaluate(() => getComputedStyle(document.querySelector("#tab-person a[data-near]:hover") || document.body).textDecorationLine);
  await shot(page, "explorer-70-near-links");
  await a.click();
  await settle(page, 500);
  const sel = await page.evaluate(() => window.EXPLORER.selected.slice());
  await ctx.close();
  const ratio = contrast(before.color, before.bg);
  const d = Object.assign(before, { ratio, hoverDeco, selected: sel });
  return { ok: errors.length === 0 && ratio >= 7 && before.deco === "none" && hoverDeco === "underline" && sel[0] === before.target, detail: Object.assign(d, { errors }) };
};

// at 1100x700 in the sphere view the readout card is folded to one line; "more" opens it (the full text, the
// selected person's line among it), "fold" folds it again; the PNG still writes the full readout; the
// group view keeps the card open
checks.readout_folds = async (browser) => {
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 700 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const errors = [];
  watch(page, errors);
  await page.goto(PAGE);
  await ready(page);
  await page.evaluate(() => PX.app.select([...window.EXPLORER.place.keys()][3], false));
  await page.click('#viewBtns button[data-view="sphere"]');
  await settle(page, 1300);
  const geo = () => page.evaluate(() => {
    const r = document.getElementById("readout").getBoundingClientRect(), s = document.getElementById("stage").getBoundingClientRect();
    return { h: Math.round(r.height), w: Math.round(r.width), share: Math.round(r.width * r.height / (s.width * s.height) * 1000) / 1000, text: document.getElementById("readout").innerText };
  });
  const folded = await geo();
  const L0 = await labels(page);
  await shot(page, "explorer-71-readout-folded-1100");
  await page.click("#readout a[data-fold]");
  await settle(page, 400);
  const open = await geo();
  const L1 = await labels(page);
  await shot(page, "explorer-72-readout-open-1100");
  await page.click("#readout a[data-fold]");
  await settle(page, 400);
  const refolded = await geo();
  const png = await page.evaluate(() => (window.EXPLORER.readoutLines || []).join(" | "));
  await page.click('#groupBtns button[data-view="group:T1"]');
  await settle(page, 1200);
  const group = await geo();
  await ctx.close();
  const d = { folded, open, refolded, group: { h: group.h, text: group.text.slice(0, 80) }, polesFolded: L0.poles.length, polesOpen: L1.poles.length, overlapsFolded: L0.overlaps, png: png.slice(0, 300) };
  const ok = errors.length === 0 && folded.h <= 32 && folded.share < 0.05 && /shown/.test(folded.text) && /mean fit/.test(folded.text) && !/Selected/.test(folded.text) &&
    open.h > 3 * folded.h && /Mean fit/.test(open.text) && /Selected/.test(open.text) && refolded.h === folded.h &&
    /Mean fit/.test(png) && /Selected/.test(png) && group.h > folded.h && !/more/.test(group.text) && L0.overlaps.length === 0 && L0.poles.length >= L1.poles.length;
  return { ok, detail: Object.assign(d, { errors }) };
};

// looking along a line: its two names go to the foot of the panel as "toward you" and "away from you"; the
// other names are pushed out from the centre along their lines (none piled on the middle); pole names carry
// a dark halo; at 5,000 people too if MC_BIG is given (screenshots)
checks.look_along_labels = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  await page.click('#viewBtns button[data-view="sphere"]');
  await settle(page, 1300);
  await shot(page, "explorer-73-sphere-halo");
  await page.evaluate(() => PX.app.lookAlong("FACE"));
  await settle(page, 1300);
  await shot(page, "explorer-74-look-along-FACE");
  const d = await page.evaluate(() => {
    const S = window.EXPLORER, sc = S.scene, pn = S.panels[0];
    const m = sc.matrices(pn.rect, pn.cam), c0 = sc.project(m, [0, 0, 0]);
    const placed = S.labelBoxes.filter((b) => b.line);
    const caps = placed.filter((b) => b.caption);
    const rest = placed.filter((b) => !b.caption);
    const dist = (b) => Math.hypot(b.x + b.w / 2 - c0[0], b.y + b.h / 2 - c0[1]);
    const minD = Math.min(...rest.map(dist));
    return { along: S.alongLine, captions: caps.map((b) => b.text), rest: rest.length, minDistFromCentre: Math.round(minD), panelMin: Math.round(Math.min(pn.rect.w, pn.rect.h)),
      halo: placed.every((b) => b.halo), capsAtFoot: caps.every((b) => b.y > pn.rect.y + pn.rect.h * 0.8) };
  });
  const L = await labels(page);
  await ctx.close();
  const ok = errors.length === 0 && d.along === "FACE" && d.captions.length === 2 && d.captions.some((t) => /^toward you: /.test(t)) && d.captions.some((t) => /^away from you: /.test(t)) &&
    d.capsAtFoot && d.halo && d.minDistFromCentre >= 0.25 * d.panelMin && L.overlaps.length === 0;
  return { ok, detail: Object.assign(d, { overlaps: L.overlaps, errors }) };
};

// a pole bar's flags (not yet placed, one-sided) sit on their own full-width line under the bar; the
// figures beside it stay on one line
checks.bar_flags_own_line = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const who = await page.evaluate(() => {
    const S = window.EXPLORER;
    for (const p of S.people) { const ls = Object.values(p.cur.lines); if (ls.some((l) => l.one_sided)) { PX.app.select(p.i, false); return p.id; } }
    return null;
  });
  await settle(page, 500);
  await page.evaluate(() => { const f = document.querySelector("#tab-person .bar .flags"); if (f) f.scrollIntoView({ block: "center" }); });
  await shot(page, "explorer-75-bar-flags");
  const bars = await page.evaluate(() => [...document.querySelectorAll("#tab-person .bar")].filter((b) => b.querySelector(".flags")).map((b) => {
    const br = b.getBoundingClientRect(), f = b.querySelector(".flags").getBoundingClientRect(), m = b.querySelector(".meta").getBoundingClientRect(), c = b.querySelector("canvas").getBoundingClientRect();
    return { id: b.dataset.line, barW: Math.round(br.width), flagsW: Math.round(f.width), metaH: Math.round(m.height), flagsBelow: f.top >= m.bottom - 1 && f.top >= c.bottom, oneSided: /one-sided/.test(b.textContent), flagsInMeta: !!b.querySelector(".meta .flag") };
  }));
  await ctx.close();
  const ok = errors.length === 0 && !!who && bars.length > 0 && bars.some((b) => b.oneSided) &&
    bars.every((b) => b.flagsW >= b.barW - 8 && b.metaH <= 16 && b.flagsBelow && !b.flagsInMeta);
  return { ok, detail: { who, bars: bars.slice(0, 6), n: bars.length, errors } };
};

// resolutions T7 and T5: a real person's line positions are the gathered ones of the take in force at the date (a line the
// gather made none of is not placed), the person panel words the missing-sphere mark "built without X", and a date before
// every take leaves the page's own score
checks.gathered_positions = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const r = await page.evaluate(() => {
    const S = window.EXPLORER, p = S.people[0], id = S.model.lineIds[0], other = S.model.lineIds[1];
    p.raw.generated = false;
    const g = { placed: true, position: 0.5, answered: 4, shown: 9, coverage: 0.4444, sd: 0.1, half_width: 0.2, confidence: 0.35, one_sided: false, missing_sphere: ["pas", "qcae"] };
    p.raw.takes.forEach((t) => { t.gathered = {}; t.gathered[id] = g; });
    const sc = { lines: { [id]: { placed: true, position: -0.9 }, [other]: { placed: true, position: 0.9 } } };
    const early = PX.data.withGathered(p.raw, sc, "1900-01-01T00:00:00Z") === sc;
    PX.app.setAsOf(S.asOfMs);
    PX.app.select(p.i, false);
    return { id, other, early, pos: p.cur.lines[id].position, otherPlaced: p.cur.lines[other].placed, star: (PX.app.starmap(null).stars.find((x) => x.star_id === p.star) || {}).built_without };
  });
  await settle(page, 500);
  const text = await page.evaluate(() => document.querySelector("#tab-person").textContent);
  await ctx.close();
  const ok = errors.length === 0 && r.early && r.pos === 0.5 && r.otherPlaced === false && (!r.star || r.star.join() === "pas,qcae") && /built without pas, qcae/.test(text);
  return { ok, detail: { r, mark: /built without pas, qcae/.test(text), errors } };
};

// resolution X2: a SOI-R answer marked 5-point is scaled as a 5-point answer (every SEX item answered 5: the top of the 5-point
// scale, the middle of the 9-point one); the generated population has no 5-point answers, so the page's reading is held here
checks.soir_form = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const r = await page.evaluate(() => {
    const S = window.EXPLORER, p = S.people.find((q) => q.raw.answers.some((a) => a.exam === "soir"));
    const sex = (form) => {
      const raw = JSON.parse(JSON.stringify(p.raw));
      raw.answers.forEach((a) => { if (a.exam === "soir") { a.answer = 5; a.skipped = false; if (form) a._meta = { form }; } });
      const rows = PX.data.prepPerson(S.model, raw, 0).rows;
      return S.model.score(rows, S.doc.export.as_of, { behind: false, ghosts: false, views: false }).lines.SEX.position;
    };
    return { nine: sex(null), five: sex("5-point") };
  });
  await ctx.close();
  return { ok: errors.length === 0 && r.nine === 0 && Math.abs(r.five - 0.7778) < 1e-3, detail: { r, errors } };
};

// the page's print at the export's date, for the Python side to compare with python3 -m polar starmap
// (test_explorer_browser.py runs the command line and compares star by star)
checks.print_matches_cli = async (browser) => {
  const { ctx, page, errors } = await openDisk(browser);
  const sm = await page.evaluate(() => ({ as_of_export: window.EXPLORER.doc.export.as_of, print: PX.app.starmap(null) }));
  await ctx.close();
  const P = sm.print;
  const head = {};
  ["key_version", "frame_version", "rule_version", "lines_version", "views_version", "orientation", "orientation_decided", "magnitude_rule", "hold_radius", "colour_line"]
    .forEach((k) => { head[k] = P[k]; });
  return { ok: errors.length === 0 && P.stars.length > 0, detail: { as_of_export: sm.as_of_export, print_id: P.print_id, as_of: P.as_of, head, stars: P.stars, errors } };
};

// served over http: ?data=URL loads the export
checks.served = async (browser) => {
  if (!SERVED) return { ok: true, detail: "skipped: no --served base URL" };
  const ctx = await browser.newContext(DESK);
  const page = await ctx.newPage();
  const errors = [];
  watch(page, errors);
  await page.goto(SERVED + "/index.html?data=sample/population.json");
  await ready(page);
  const d = await page.evaluate(() => ({ source: window.EXPLORER.source, people: window.EXPLORER.people.length, shown: window.EXPLORER.place.size }));
  await ctx.close();
  return { ok: errors.length === 0 && d.source === "sample/population.json" && d.people > 0 && d.shown > 0, detail: Object.assign(d, { errors }) };
};

// a large export through the file picker (MC_BIG), timed
checks.big = async (browser) => {
  if (!BIG) return { ok: true, detail: "skipped: MC_BIG not set" };
  const { ctx, page, errors } = await openDisk(browser);
  const t0 = Date.now();
  await page.setInputFiles("#file", BIG);
  await page.waitForFunction(() => window.EXPLORER.source !== "bundled sample (sample/sample.js)" && window.EXPLORER.ready && window.EXPLORER.people.length > 313, null, { timeout: 600000 });
  const loadMs = Date.now() - t0;
  // the check of every take runs in the background after loading; measure frames after it is done
  await page.waitForFunction(() => window.EXPLORER.checks.takes.done, null, { timeout: 600000 });
  await settle(page, 1000);
  // frames per second: a turn every frame for 3 s, with the haze as when idle, then as during a drag
  const fps = (interacting) => page.evaluate(async (interacting) => {
    const S = window.EXPLORER;
    S.interacting = interacting;
    const f0 = S.frames, t = performance.now();
    while (performance.now() - t < 3000) {
      S.scene.cam.R = PX.gl.R3.mul(PX.gl.R3.axisAngle([0, 1, 0], 0.01), S.scene.cam.R);
      PX.app.requestDraw();
      await new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0)));
    }
    S.interacting = false;
    return Math.round((S.frames - f0) / ((performance.now() - t) / 1000) * 10) / 10;
  }, interacting);
  const still = await page.evaluate(async () => {
    // a still camera: the haze texture is reused, frame after frame
    const S = window.EXPLORER, h0 = Object.assign({}, S.scene.hazeStats || {}), f0 = S.frames, t = performance.now();
    while (performance.now() - t < 2000) { PX.app.requestDraw(); await new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0))); }
    const h1 = S.scene.hazeStats || {};
    return { fps: Math.round((S.frames - f0) / ((performance.now() - t) / 1000) * 10) / 10, drawn: (h1.drawn || 0) - (h0.drawn || 0), reused: (h1.reused || 0) - (h0.reused || 0) };
  });
  const turningHaze = await fps(false);
  const dragging = await fps(true);
  await page.evaluate(() => { window.EXPLORER.haze = "off"; });
  const hazeOff = await fps(false);
  await page.evaluate(() => { window.EXPLORER.haze = "auto"; });
  // a real drag: 60 mouse moves
  const box = await page.evaluate(() => { const r = document.getElementById("gl").getBoundingClientRect(); return [r.left + r.width * 0.6, r.top + r.height * 0.6]; });
  const td = Date.now();
  await page.mouse.move(box[0], box[1]);
  await page.mouse.down();
  for (let k = 0; k < 60; k++) await page.mouse.move(box[0] + k * 3, box[1] + Math.sin(k / 6) * 20);
  await page.mouse.up();
  const dragMs = Date.now() - td;
  await settle(page, 600);
  const d = await page.evaluate(() => {
    const S = window.EXPLORER;
    return { people: S.people.length, shown: S.place.size, scoreMs: S.scoreMs, dropped: S.droppedBehind, haze: S.haze, hazeSkippedNow: S.hazeSkipped };
  });
  Object.assign(d, { fpsStillWithHaze: still.fps, hazeDrawn: still.drawn, hazeReused: still.reused, fpsTurningWithHaze: turningHaze, fpsDragging: dragging, fpsTurningHazeOff: hazeOff, drag60MovesMs: dragMs });
  await shot(page, "explorer-20-big");
  await page.click('#viewBtns button[data-view="sphere"]');
  await settle(page, 1200);
  await shot(page, "explorer-21-big-sphere");
  await page.waitForFunction(() => window.EXPLORER.checks.takes.done, null, { timeout: 600000 });
  const tk = await page.evaluate(() => window.EXPLORER.checks.takes);
  await ctx.close();
  return { ok: errors.length === 0 && d.shown > 0 && tk.differ === 0 && !d.hazeSkippedNow && d.hazeReused > 0,
    detail: Object.assign(d, { loadMs, takes: { checked: tk.checked, differ: tk.differ, examples: tk.examples }, errors }) };
};

(async () => {
  const browser = await chromium.launch();
  let failed = 0;
  const run = async (name) => {
    const t0 = Date.now();
    let res;
    try { res = await checks[name](browser); } catch (e) { res = { ok: false, detail: String((e && e.stack) || e).split("\n").slice(0, 4).join(" ") }; }
    if (!res.ok) failed++;
    console.log(JSON.stringify({ check: name, ok: !!res.ok, ms: Date.now() - t0, detail: res.detail }));
  };
  const names = Object.keys(checks).filter((n) => !ONLY.length || ONLY.indexOf(n) >= 0);
  // side by side, one per processor: each check opens its own browser context. "big" times frames, so it runs alone.
  const queue = names.filter((n) => n !== "big");
  await Promise.all(os.cpus().map(async () => { while (queue.length) await run(queue.shift()); }));
  if (names.indexOf("big") >= 0) await run("big");
  await browser.close();
  process.exit(failed ? 1 : 0);
})();
