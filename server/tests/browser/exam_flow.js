/* Headless browser checks of the live test runner and the phone shell
   (docs/research/daily-practice/exam-flow.md §5.2; ux-audit.md §7.2 row 24).

   node exam_flow.js <base_url> [check ...]
   Needs a running server with the development login (server/tests/test_exam_flow_browser.py starts one).
   Each check prints one JSON line {check, ok, detail}. Nothing is installed: Chromium through require('playwright').
   MC_SHOTS=<dir> (or 1 for docs/research/daily-practice/shots/) saves screenshots at 320×568, 390×844 and 844×390. */
"use strict";
const path = require("path");
const { chromium } = require("playwright");

const BASE = (process.argv[2] || "http://127.0.0.1:8750").replace(/\/$/, "");
const ONLY = process.argv.slice(3);
const UI = BASE + "/ui/prototype/live.html";
const SHOTS = process.env.MC_SHOTS === "1" ? path.join(__dirname, "..", "..", "..", "docs", "research", "daily-practice", "shots") : process.env.MC_SHOTS || "";
const RUN_ID = Date.now().toString(36);
const PHONE = { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 };
const SMALL = { viewport: { width: 320, height: 568 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 };
const LAND = { viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 };
const DESK = { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 };

// ---- the API, from Node ------------------------------------------------------------------------
async function call(method, p, body, token) {
  const h = { "Content-Type": "application/json" };
  if (token) h.Authorization = "Bearer " + token;
  const r = await fetch(BASE + p, { method, headers: h, body: body == null ? undefined : JSON.stringify(body) });
  const t = await r.text();
  let data; try { data = t ? JSON.parse(t) : {}; } catch (e) { data = { text: t }; }
  return { status: r.status, data };
}
async function login(name) {
  const r = await call("POST", "/api/auth/dev", { subject: name + "-" + RUN_ID });
  if (r.status !== 200) throw new Error("dev login failed: " + r.status + " " + JSON.stringify(r.data));
  return { token: r.data.token, account: r.data.account, name: name + "-" + RUN_ID };
}
async function newSession(u, exams) {
  const r = await call("POST", "/api/exam-sessions", { exams }, u.token);
  if (r.status !== 200 && r.status !== 201) throw new Error("session: " + r.status + " " + JSON.stringify(r.data));
  return r.data.session_id;
}
async function script(u, sid) { return (await call("GET", "/api/exam-sessions/" + sid + "/script", null, u.token)).data; }
async function stateOf(u, sid, key) {
  const s = await script(u, sid);
  const it = s.items.find((x) => x.exam + "." + x.item === key);
  return it ? it.state : null;
}
async function until(fn, ms, what) {
  const end = Date.now() + (ms || 5000);
  let last;
  while (Date.now() < end) { last = await fn(); if (last) return last; await new Promise((r) => setTimeout(r, 100)); }
  throw new Error("timed out: " + (what || "condition") + (last !== undefined ? " (last " + JSON.stringify(last) + ")" : ""));
}

// ---- the page ------------------------------------------------------------------------------------
async function signedContext(browser, u, opts) {
  const ctx = await browser.newContext(opts);
  // signed in as u, unless the page has already been signed in or out on its own
  await ctx.addInitScript(([tok, acc]) => {
    if (sessionStorage.getItem("mc-test-init")) return;
    sessionStorage.setItem("mc-test-init", "1");
    if (!localStorage.getItem("mc-live-token")) { localStorage.setItem("mc-live-token", tok); localStorage.setItem("mc-live-me", JSON.stringify(acc)); }
  }, [u.token, u.account]);
  return ctx;
}
function watch(page, errors) {
  page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
  page.on("console", (m) => { if (m.type() === "error" && !/Failed to load resource|ERR_INTERNET_DISCONNECTED|net::/.test(m.text())) errors.push("console: " + m.text()); });
}
// the screen's surfacing motion (--d-move) has finished; on a busy machine it starts late, so a fixed time is not enough
async function surfaced(page) {
  await page.waitForFunction(() => document.getAnimations().every((a) => a.animationName !== "surface" || a.playState === "finished"));
}
async function openRun(page, sid) {
  await page.goto(UI + "#/run/" + sid);
  await page.waitForFunction(() => /Question \d+ of \d+/.test((document.querySelector("#runCap") || {}).textContent || ""), null, { timeout: 15000 });
  await page.waitForTimeout(450);
  await surfaced(page);
}
async function cap(page) { return page.textContent("#runCap"); }
async function waitQ(page, n) {
  await page.waitForFunction((n) => new RegExp("Question " + n + " of ").test((document.querySelector("#runCap") || {}).textContent || ""), n, { timeout: 8000 });
}
async function tapOpt(page, i, touch) {
  const loc = page.locator('#runCtl [data-group="main"] [role="radio"]').nth(i);
  if (touch) await loc.tap(); else await loc.click();
}
async function outbox(page, sid) {
  return page.evaluate((sid) => {
    let n = 0;
    for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.indexOf("mc-outbox:") === 0 && k.endsWith(":" + sid)) n += JSON.parse(localStorage.getItem(k)).length; }
    return n;
  }, sid);
}
async function saveText(page) { return ((await page.textContent("#saveState")) || "").trim(); }
async function focused(page) { return page.evaluate(() => (document.activeElement || {}).id || (document.activeElement || {}).tagName); }
async function errText(page) { return page.evaluate(() => Array.prototype.map.call(document.querySelectorAll("#runner .err"), (e) => e.textContent.trim()).filter(Boolean).join(" | ")); }
async function shot(page, name) { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, name + ".png") }); }
// layout facts of the current page
function layout(page) {
  return page.evaluate(() => {
    const vis = (el) => { const r = el.getBoundingClientRect(), cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.visibility !== "hidden" && cs.display !== "none"; };
    const navs = Array.prototype.filter.call(document.querySelectorAll("nav"), vis).length;
    const small = [];
    document.querySelectorAll("a, button, input, select, textarea, [role=radio]").forEach((el) => {
      if (!vis(el) || el.closest("p, li, dd") && el.tagName === "A" && !el.classList.contains("btn")) return;  // inline text links: the 2.5.8 exception
      if (el.closest(".skip") || el.classList.contains("skip") || el.closest("[hidden]") || el.type === "hidden") return;
      const r = el.getBoundingClientRect();
      if (r.width < 23.5 || r.height < 23.5) small.push((el.id || el.className || el.tagName) + " " + Math.round(r.width) + "x" + Math.round(r.height));
    });
    return { sw: document.documentElement.scrollWidth, w: window.innerWidth, h: window.innerHeight, navs, small };
  });
}

// ---- checks ----------------------------------------------------------------------------------------
const checks = {};

checks.back_next = async (b) => {
  const u = await login("bn"), sid = await newSession(u, ["qcae"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage(), errs = []; watch(page, errs);
  await openRun(page, sid);
  const foci = [await focused(page)];
  for (let k = 1; k <= 3; k++) { await tapOpt(page, k % 4, true); await waitQ(page, k + 1); foci.push(await focused(page)); }
  for (let k = 3; k >= 1; k--) { await page.locator("#runBack").tap(); await waitQ(page, k); foci.push(await focused(page)); }
  const checked = await page.evaluate(() => Array.prototype.findIndex.call(document.querySelectorAll('#runCtl [role="radio"]'), (x) => x.getAttribute("aria-checked") === "true"));
  await tapOpt(page, 3, true);
  await page.waitForTimeout(600);
  const stayed = /Question 1 of /.test(await cap(page));
  await page.locator("#runNext").tap(); await waitQ(page, 2);
  await page.locator("#runNext").tap(); await waitQ(page, 3);
  const sc = await script(u, sid), want = sc.items[0].response.options[3].value;
  await until(async () => { const s = await stateOf(u, sid, "qcae.1"); return s && s.answer === want; }, 6000, "server has the changed answer");
  const s1 = await stateOf(u, sid, "qcae.1");
  await shot(page, "live-run-qcae-390x844");
  // reload resume at a revisited item: the cursor, not the frontier
  await page.locator("#runBack").tap(); await waitQ(page, 2);
  await page.waitForTimeout(150);
  await page.reload();
  await page.waitForFunction(() => /Question \d+ of/.test((document.querySelector("#runCap") || {}).textContent || ""));
  const resumed = await cap(page);
  await ctx.close();
  const ok = checked === 1 && stayed && s1.revision >= 2 && foci.every((f) => f === "h-run") && /Question 2 of /.test(resumed) && !errs.length;
  return { ok, detail: { checked, stayed, revision: s1.revision, foci, resumed, errs } };
};

checks.offline = async (b) => {
  const u = await login("off"), sid = await newSession(u, ["qcae"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage(), errs = []; watch(page, errs);
  await openRun(page, sid);
  await ctx.setOffline(true);
  await tapOpt(page, 0, true); await waitQ(page, 2);
  await tapOpt(page, 1, true); await waitQ(page, 3);
  await until(async () => /Offline · will sync/.test(await saveText(page)), 3000, "offline state");
  const queued = await outbox(page, sid);
  await shot(page, "live-run-offline-390x844");
  await ctx.setOffline(false);
  const t0 = Date.now();
  await until(async () => (await saveText(page)) === "Saved" && (await outbox(page, sid)) === 0, 5000, "synced within 5 s");
  const synced = Date.now() - t0;
  const a = await stateOf(u, sid, "qcae.1"), c = await stateOf(u, sid, "qcae.2");
  await ctx.close();
  return { ok: queued === 2 && a.answered && c.answered, detail: { queued, synced_ms: synced, errs } };
};

checks.killed_tab = async (b) => {
  const u = await login("kill"), sid = await newSession(u, ["qcae"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage();
  await openRun(page, sid);
  await ctx.setOffline(true);
  await tapOpt(page, 2, true); await waitQ(page, 2);
  const queued = await outbox(page, sid);
  await page.close();
  await ctx.setOffline(false);
  const p2 = await ctx.newPage();
  await openRun(p2, sid);
  await until(async () => { const s = await stateOf(u, sid, "qcae.1"); return s && s.answered; }, 6000, "answer reached the server");
  const at = await cap(p2);
  await ctx.close();
  return { ok: queued === 1 && /Question 2 of /.test(at), detail: { queued, at } };
};

checks.flaky = async (b) => {
  const u = await login("flaky"), sid = await newSession(u, ["qcae"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage(), errs = []; watch(page, errs);
  let n = 0;
  await page.route("**/answers**", (route) => { n++; if (n <= 2) route.abort("timedout"); else route.continue(); });
  await openRun(page, sid);
  await tapOpt(page, 1, true); await waitQ(page, 2);
  await until(async () => { const s = await stateOf(u, sid, "qcae.1"); return s && s.answered; }, 10000, "stored after retries");
  const s = await stateOf(u, sid, "qcae.1"), shown = await errText(page);
  await ctx.close();
  return { ok: s.revision === 1 && !shown && n >= 3, detail: { attempts: n, revision: s.revision, shown } };
};

checks.double_tap = async (b) => {
  const u = await login("dbl"), sid = await newSession(u, ["qcae"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage(), errs = []; watch(page, errs);
  await openRun(page, sid);
  await page.evaluate(() => { const o = document.querySelectorAll('#runCtl [role="radio"]')[1]; o.click(); o.click(); });
  await page.waitForTimeout(900);
  const at = await cap(page), shown = await errText(page);
  await until(async () => (await outbox(page, sid)) === 0, 5000, "sent");
  const sc = await script(u, sid), rows = sc.items.filter((x) => x.state.answered || x.state.skipped);
  await ctx.close();
  return { ok: /Question 2 of /.test(at) && !shown && rows.length === 1 && rows[0].state.revision === 1, detail: { at, shown, rows: rows.length } };
};

checks.auth_expiry = async (b) => {
  const u = await login("auth"), sid = await newSession(u, ["qcae"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage(), errs = []; watch(page, errs);
  await openRun(page, sid);
  await call("POST", "/api/auth/logout", {}, u.token);  // the sign-in row is gone server-side
  await tapOpt(page, 0, true);
  await page.waitForSelector("#authSheet:not([hidden])", { timeout: 8000 });
  const queued = await outbox(page, sid), state = await saveText(page);
  await shot(page, "live-run-signin-sheet-390x844");
  await page.waitForSelector("#authSheet [data-dev]:not(.live-hidden)");
  await page.fill("#s-devSubject", u.name);
  await page.locator("#authSheet [data-dev] button").tap();
  await page.waitForSelector("#authSheet", { state: "hidden" });
  await until(async () => (await outbox(page, sid)) === 0, 6000, "flushed after sign-in");
  const u2 = await login("auth");  // the old token is gone; the same subject signs in again
  const s = await stateOf(u2, sid, "qcae.1");
  const keep = await page.evaluate((sid) => location.hash.indexOf(sid) >= 0 && Object.keys(localStorage).some((k) => k.indexOf("mc-live-session:") === 0 && localStorage.getItem(k) === sid), sid);
  await ctx.close();
  return { ok: queued === 1 && s.answered && keep && /Sign in/.test(state), detail: { queued, state, keep } };
};

checks.branch_edit = async (b) => {
  const u = await login("branch"), sid = await newSession(u, ["pasqb"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage(), errs = []; watch(page, errs);
  await openRun(page, sid);
  for (let k = 1; k <= 3; k++) { await tapOpt(page, 0, true); await waitQ(page, k + 1); }  // primd1-3 = E
  await tapOpt(page, 0, true); await waitQ(page, 5);  // E1
  const of1 = await cap(page);
  for (let k = 4; k >= 1; k--) { await page.locator("#runBack").tap(); await waitQ(page, k); }
  await tapOpt(page, 1, true);  // primd1 = I: a revisit, so it stays
  await page.waitForTimeout(400);
  await page.locator("#runNext").tap();
  await waitQ(page, 4);
  const sc = await script(u, sid), i1 = sc.items.find((x) => x.item === "I1");
  const h = (await page.textContent("#h-run")).trim(), c = await cap(page);
  await ctx.close();
  return { ok: h === i1.text.trim() && /of 39$/.test(c) && /of 39$/.test(of1), detail: { caption: c, heading: h.slice(0, 60) } };
};

checks.phone_layout = async (b) => {
  const u = await login("lay"), sid = await newSession(u, ["anima_animus"]), sid2 = await newSession(u, ["pasq"]);
  const ctx = await signedContext(b, u, SMALL), page = await ctx.newPage(), errs = []; watch(page, errs);
  const out = {};
  async function measure(name) {
    const m = await page.evaluate(() => {
      const box = (s) => Array.prototype.map.call(document.querySelectorAll(s), (e) => { const r = e.getBoundingClientRect(); return { l: Math.round(r.left), t: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), b: Math.round(r.bottom) }; });
      const pts = box('#runCtl [role="radio"]'), nb = document.querySelector("#runNext").getBoundingClientRect();
      return { sw: document.documentElement.scrollWidth, pts, back: box("#runBack")[0], next: box("#runNext")[0], nextBottom: nb.bottom, ih: innerHeight };
    });
    const small = m.pts.concat([m.back, m.next]).filter((r) => r.w < 44 || r.h < 44);
    out[name] = { sw: m.sw, small: small.length, nextOnScreen: m.nextBottom <= m.ih + 0.5, n: m.pts.length };
    return m;
  }
  await openRun(page, sid);
  await measure("choice");
  await shot(page, "live-run-choice-320x568");
  for (let k = 1; k <= 4; k++) { await tapOpt(page, 0, true); await waitQ(page, k + 1); }  // to the 7-point presentation scale
  const m7 = await measure("likert7");
  const seven = m7.pts.slice(0, 7), row = seven.every((r) => r.t === seven[0].t), col = seven.every((r) => r.l === seven[0].l);
  out.likert7.oneLine = row || col; out.likert7.layout = row ? "row" : col ? "column" : "mixed";
  await shot(page, "live-run-likert7-320x568");
  // the bar never covers the last option: scrolled to the end, the last option sits above the bar
  out.likert7.lastClear = await page.evaluate(() => {
    window.scrollTo(0, document.documentElement.scrollHeight);
    const o = document.querySelectorAll('#runCtl [role="radio"]'), last = o[o.length - 1].getBoundingClientRect(), bar = document.querySelector("#runBar").getBoundingClientRect();
    return last.bottom <= bar.top + 0.5;
  });
  await openRun(page, sid2);
  await measure("pasq");
  await shot(page, "live-run-pasq-320x568");
  const css = await (await fetch(BASE + "/ui/prototype/css/aero.css")).text();
  const barRule = (css.match(/\.run-bar\s*\{[^}]*position:\s*sticky[^}]*\}/) || [""])[0];
  out.safeArea = /env\(safe-area-inset-bottom\)/.test(barRule);
  await ctx.close();
  const ok = ["choice", "likert7", "pasq"].every((k) => out[k].sw <= 320 && !out[k].small && out[k].nextOnScreen) && out.likert7.oneLine && out.likert7.lastClear && out.safeArea && !errs.length;
  return { ok, detail: Object.assign(out, { errs }) };
};

checks.landscape = async (b) => {
  const u = await login("land"), sid = await newSession(u, ["qcae"]);
  const ctx = await signedContext(b, u, LAND), page = await ctx.newPage();
  await openRun(page, sid);
  await shot(page, "live-run-qcae-844x390");
  const m = await page.evaluate(() => {
    const r = (s) => { const e = document.querySelector(s).getBoundingClientRect(); return { t: e.top, b: e.bottom, l: e.left, r: e.right }; };
    return { sw: document.documentElement.scrollWidth, ih: innerHeight, next: r("#runNext"), q: r("#h-run"), opt: r('#runCtl [role="radio"]') };
  });
  await ctx.close();
  const inside = (x) => x.t >= 0 && x.b <= m.ih + 0.5;
  return { ok: m.sw <= 844 && inside(m.next) && inside(m.q) && inside(m.opt), detail: m };
};

checks.soft_keyboard = async (b) => {
  const u = await login("kb"), sid = await newSession(u, ["raadsr"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage();
  await openRun(page, sid);
  const autoFocus = await focused(page);
  await page.locator("#ans").tap();
  await page.setViewportSize({ width: 390, height: 420 });
  await page.waitForFunction(() => document.body.classList.contains("kb-open"), null, { timeout: 4000 });
  const v = await page.evaluate(() => { const r = document.querySelector("#kbNext").getBoundingClientRect(); return { visible: r.height > 0 && r.bottom <= innerHeight + 0.5, bar: getComputedStyle(document.querySelector("#runBar")).display }; });
  await ctx.close();
  return { ok: autoFocus === "h-run" && v.visible && v.bar === "none", detail: Object.assign({ autoFocus }, v) };
};

checks.keyboard = async (b) => {
  const u = await login("keys"), sid = await newSession(u, ["qcae"]), sid2 = await newSession(u, ["raadsr"]);
  const ctx = await signedContext(b, u, DESK), page = await ctx.newPage();
  await openRun(page, sid);
  const foci = [];
  await page.keyboard.press("2");
  const picked = await page.evaluate(() => document.querySelectorAll('#runCtl [role="radio"]')[1].getAttribute("aria-checked"));
  await waitQ(page, 2); foci.push(await focused(page));
  await page.keyboard.press("ArrowLeft"); await waitQ(page, 1); foci.push(await focused(page));
  await page.keyboard.press("ArrowRight"); await waitQ(page, 2); foci.push(await focused(page));
  await page.keyboard.press("Tab");
  await page.keyboard.press("ArrowDown");  // within the options: moves and selects, no advance
  await page.waitForTimeout(400);
  const arrowStay = /Question 2 of /.test(await cap(page));
  await page.keyboard.press("Enter"); await waitQ(page, 3); foci.push(await focused(page));
  await shot(page, "live-run-qcae-1280x800");
  await page.goto(UI + "#/exams"); await page.waitForSelector("#h-exams");
  await openRun(page, sid2);
  await page.waitForTimeout(200);
  const textFocus = await focused(page);  // a fine pointer: the field takes focus
  await page.keyboard.type("A. Tester");
  await page.keyboard.press("Control+Enter"); await waitQ(page, 2);  // a textarea: Enter is a new line, Ctrl+Enter is Next
  for (let k = 2; k <= 4; k++) { await page.click("#runSkip"); await waitQ(page, k + 1); }
  const inputType = await page.evaluate(() => document.querySelector("#ans").tagName + ":" + document.querySelector("#ans").type);
  await page.keyboard.type("30");
  await page.keyboard.press("Enter"); await waitQ(page, 6);  // Enter in a single-line field is Next
  await ctx.close();
  return { ok: picked === "true" && foci.every((f) => f === "h-run") && arrowStay && textFocus === "ans" && inputType === "INPUT:number", detail: { picked, foci, arrowStay, textFocus, inputType } };
};

checks.reduced_motion = async (b) => {
  const u = await login("rm"), sid = await newSession(u, ["qcae"]);
  const ctx = await signedContext(b, u, Object.assign({ reducedMotion: "reduce" }, PHONE)), page = await ctx.newPage();
  await openRun(page, sid);
  await tapOpt(page, 2, true);
  await page.waitForTimeout(700);
  const at = await cap(page), checked = await page.evaluate(() => document.querySelectorAll('#runCtl [role="radio"]')[2].getAttribute("aria-checked"));
  await page.locator("#runNext").tap(); await waitQ(page, 2);
  await ctx.close();
  return { ok: /Question 1 of /.test(at) && checked === "true", detail: { at, checked } };
};

checks.finish_no_score = async (b) => {
  const u = await login("fin"), sid = await newSession(u, ["soir"]);
  const ctx = await signedContext(b, u, PHONE), page = await ctx.newPage(), errs = []; watch(page, errs);
  await openRun(page, sid);
  const bands = await page.evaluate(() => { const o = Array.prototype.map.call(document.querySelectorAll('#runCtl [role="radio"]'), (e) => e.getBoundingClientRect().left); return o.length === 9 && o.every((l) => Math.abs(l - o[0]) < 1); });
  await shot(page, "live-run-soir-bands-390x844");
  for (let k = 1; k <= 9; k++) {
    if (k === 4) await shot(page, "live-run-soir-scale9-390x844");
    await tapOpt(page, k % 3, true);
    if (k < 9) await waitQ(page, k + 1);
  }
  await page.waitForFunction(() => /All questions answered/.test((document.querySelector("#h-run") || {}).textContent || ""), null, { timeout: 8000 });
  await page.waitForFunction(() => document.querySelector("#runNext").getAttribute("aria-disabled") === "false", null, { timeout: 8000 });
  await shot(page, "live-run-review-390x844");
  await page.locator("#runNext").tap();
  await page.waitForFunction(() => /Session finished/.test((document.querySelector("#h-run") || {}).textContent || ""), null, { timeout: 20000 });
  const text = await page.evaluate(() => document.body.innerText);
  const bad = text.match(/score\D{0,12}\d|\d+\s*%/gi);
  await ctx.close();
  return { ok: bands && !bad && !errs.length, detail: { bands, bad, errs } };
};

checks.shell = async (b) => {
  const u = await login("shell");
  const out = {}, sizes = [["320x568", SMALL], ["360x740", { viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 }], ["844x390", LAND], ["768x1024", { viewport: { width: 768, height: 1024 }, hasTouch: true, deviceScaleFactor: 1 }], ["1280x800", DESK]];
  let ok = true;
  for (const [name, opts] of sizes) {
    const ctx = await signedContext(b, u, opts), page = await ctx.newPage(), errs = []; watch(page, errs);
    await page.goto(UI + "#/exams"); await page.waitForSelector("#examList input", { state: "attached" });
    for (const scr of ["exams", "birth", "insights", "writeup", "profile", "soul"]) {
      await page.evaluate((s) => { location.hash = "#/" + s; }, scr);
      await page.waitForTimeout(250);
      const l = await layout(page), f = await focused(page), h1 = await page.evaluate((s) => document.querySelector('.screen[data-route="' + s + '"] h1').id, scr);
      const r = { overflow: l.sw - l.w, navs: l.navs, focus: f === h1, small: l.small };
      if (l.sw > l.w || l.navs !== 1 || f !== h1 || l.small.length) ok = false;
      out[name + " " + scr] = r;
      if (scr === "exams" && SHOTS && name !== "1280x800" && name !== "768x1024") await shot(page, "live-shell-exams-" + name);
    }
    await ctx.close();
  }
  return { ok, detail: out };
};

(async () => {
  const browser = await chromium.launch();
  let failed = 0;
  // side by side: each check signs in its own account and opens its own browser context
  await Promise.all(Object.keys(checks).filter((n) => !ONLY.length || ONLY.indexOf(n) >= 0).map(async (name) => {
    const t0 = Date.now();
    let res;
    try { res = await checks[name](browser); } catch (e) { res = { ok: false, detail: String(e && e.stack || e).split("\n").slice(0, 4).join(" ") }; }
    if (!res.ok) failed++;
    console.log(JSON.stringify({ check: name, ok: !!res.ok, ms: Date.now() - t0, detail: res.detail }));
  }));
  await browser.close();
  process.exit(failed ? 1 : 0);
})();
