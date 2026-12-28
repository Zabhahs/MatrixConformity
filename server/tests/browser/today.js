/* Today and the two sky cards on a 360 px phone (implementation_plan.md phase 4; ux-audit.md O8 and the phone rules).

   node today.js <base_url>
   Needs a server with the development login and the clock pinned to the stub drivers' day
   (server/tests/test_today_browser.py starts one). One JSON line per check {check, ok, detail}.
   MC_SHOTS=<dir> saves screenshots. Chromium through require('playwright'); nothing is installed. */
"use strict";
const path = require("path");
const { chromium } = require("playwright");

const BASE = (process.argv[2] || "http://127.0.0.1:8750").replace(/\/$/, "");
const SHOTS = process.env.MC_SHOTS || "";
const PHONE = { viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1, timezoneId: "America/Los_Angeles" };
const SCORE = /score|fidelity|strength|\d+[ \t]*%/i;

let failed = 0;
function out(check, ok, detail) { if (!ok) failed++; console.log(JSON.stringify({ check, ok: !!ok, detail })); }
async function call(method, p, body, token) {
  const h = { "Content-Type": "application/json" };
  if (token) h.Authorization = "Bearer " + token;
  const r = await fetch(BASE + p, { method, headers: h, body: body == null ? undefined : JSON.stringify(body) });
  const data = await r.json();
  if (r.status !== 200) throw new Error(p + ": " + r.status + " " + JSON.stringify(data));
  return data;
}
// what a phone must not show: sideways scroll, text under 12 px, a target under 44 px; and where focus is
async function look(page) {
  await page.waitForTimeout(600);  // the screen's entrance animation scales it
  return page.evaluate(() => {
    const screen = document.querySelector(".screen.active"), shown = (e) => e.getClientRects().length > 0;
    const small = [], targets = [];
    for (const e of screen.querySelectorAll("*")) {
      if (!shown(e) || e.closest(".sr-only")) continue;
      if ([...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) < 12) small.push(e.textContent.slice(0, 30));
      // links inside a sentence are exempt (WCAG 2.5.8)
      if (e.matches("a, button") && !e.closest("p") && e.getBoundingClientRect().height < 44) targets.push(e.textContent.slice(0, 30));
    }
    return { overflow: document.documentElement.scrollWidth - window.innerWidth, h1: screen.querySelector("h1").textContent,
      focused: document.activeElement === screen.querySelector("h1"), small, targets, text: screen.innerText };
  });
}
const clean = (l) => l.overflow <= 0 && l.focused && !l.small.length && !l.targets.length && !SCORE.test(l.text);
const ready = (page) => page.waitForFunction(() => { const s = document.querySelector(".screen.active[data-route=today]");
  return s && !s.querySelector("[aria-busy]") && s.querySelector(".today-card, .sky-facts, [role=alert]"); }, null, { timeout: 30000 });
const shot = async (page, name) => { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, name + ".png") }); };

async function person(browser, name, birth) {
  const ctx = await browser.newContext(PHONE), page = await ctx.newPage(), errs = [], calls = [];
  page.on("pageerror", (e) => errs.push(e.message));
  page.on("request", (r) => { if (r.url().includes("/api/me/")) calls.push(r.url().slice(BASE.length)); });
  if (birth) {
    const { token } = await call("POST", "/api/auth/dev", { subject: name });
    await call("PUT", "/api/me/demographics", { sex_at_birth: "female", gender_identity: "woman" }, token);
    await call("PUT", "/api/me/birth", { date: "1990-01-01", time: "12:00", place: { query: "Seattle" } }, token);
  }
  await page.goto(BASE + "/ui/prototype/live.html");
  await page.fill("#devSubject", name);
  await page.click("#signinBox [data-dev] button");
  await page.waitForFunction(() => document.body.getAttribute("data-route") === "today", null, { timeout: 10000 });
  await ready(page);
  return { ctx, page, errs, calls };
}

(async () => {
  const browser = await chromium.launch();
  try {
    const a = await person(browser, "today-full", true), page = a.page;
    await page.waitForTimeout(4000);  // the soul's still frame settles
    let l = await look(page);
    const cards = await page.$$eval(".today a[href^='#/sky/']", (x) => x.map((e) => e.getAttribute("href")));
    const nav = await page.getAttribute(".tab[aria-current=page]", "href");
    const soul = await page.textContent(".today-soul");
    out("landing", clean(l) && l.h1 === "Today" && cards.join() === "#/sky/babylonian,#/sky/jyotish" && nav === "#/today" &&
      /Stage: \S/.test(soul) && /It took shape since yesterday/.test(soul) && (await page.$$(".today-soul canvas")).length === 1 &&
      (await page.$$(".today-nudge")).length <= 1 && (await page.innerHTML("#todayHands")) === "",
      { ...l, cards, nav, soul });
    out("today_call", a.calls.filter((u) => u.startsWith("/api/me/today?tz=America%2FLos_Angeles")).length === 1, a.calls);
    await shot(page, "today-360");
    for (const [kind, title] of [["babylonian", "Today in the Babylonian sky"], ["jyotish", "Your Jyotish today"]]) {
      await page.click(".today a[href='#/sky/" + kind + "']");
      await page.waitForSelector(".screen.active .sky-facts", { timeout: 30000 });
      l = await look(page);
      const insights = (await page.$$(".screen.active .ins-card")).length;
      out(kind, clean(l) && l.h1 === title && (kind === "jyotish") === (insights > 0), { ...l, text: l.text.slice(0, 300), insights });
      await shot(page, "sky-" + kind + "-360");
      await page.click(".screen.active a[href='#/today']");
      await ready(page);
    }
    out("back", (await look(page)).focused, {});
    out("no_page_errors", !a.errs.length, a.errs);
    await a.ctx.close();

    // nothing in the profile: no soul picture, and the Jyotish card asks for the birth data
    const b = await person(browser, "today-empty", false);
    l = await look(b.page);
    const ask = await b.page.getAttribute(".today a.today-card:has-text('Add your birth time and place')", "href");
    await b.page.evaluate(() => { location.hash = "#/sky/jyotish"; });
    await b.page.waitForSelector(".screen.active a[href='#/birth']");
    const refused = await look(b.page);
    out("no_birth_data", clean(l) && ask === "#/birth" && clean(refused) && /needs your birth time and place/.test(refused.text) &&
      !b.errs.length, { today: l, ask, refused, errs: b.errs });
    // the server refuses the browser's zone: Today is asked again without it
    await b.page.route("**/api/me/today?tz=*", (r) => r.fulfill({ status: 400, contentType: "application/json", body: '{"error": "tz"}' }));
    await b.page.evaluate(() => { location.hash = "#/today"; });
    await ready(b.page);
    out("unknown_zone", (await b.page.$$(".today a.today-card")).length >= 2, {});
    await b.ctx.close();
  } catch (e) {
    out("run", false, String(e && e.stack || e).split("\n").slice(0, 6).join(" "));
  }
  await browser.close();
  process.exit(failed ? 1 : 0);
})();
