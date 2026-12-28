/* The birth form's time source and #/birth/verified on a 360 px phone (implementation_plan.md phase 5; decision P8).

   node birth.js <base_url>
   Needs a server with the development login and the stub drivers (server/tests/test_birth_browser.py starts one).
   The stubs know one time for each recorded birth, so the record loses its time and gets it back from a record.
   One JSON line per check {check, ok, detail}. MC_SHOTS=<dir> saves screenshots. Chromium through
   require('playwright'); nothing is installed. */
"use strict";
const path = require("path");
const { chromium } = require("playwright");

const BASE = (process.argv[2] || "http://127.0.0.1:8750").replace(/\/$/, "");
const SHOTS = process.env.MC_SHOTS || "";
const PHONE = { viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1, timezoneId: "America/Los_Angeles" };
const SCORE = /score|fidelity|strength|confidence|\d+[ \t]*%/i;

let failed = 0;
function out(check, ok, detail) { if (!ok) failed++; console.log(JSON.stringify({ check, ok: !!ok, detail })); }
// what a phone must not show: sideways scroll, text under 12 px, a button under 44 px; and where focus is
async function look(page) {
  await page.waitForTimeout(600);  // the screen's entrance animation scales it
  return page.evaluate(() => {
    const screen = document.querySelector(".screen.active"), shown = (e) => e.getClientRects().length > 0;
    const small = [], targets = [];
    for (const e of screen.querySelectorAll("*")) {
      if (!shown(e) || e.closest(".sr-only")) continue;
      if ([...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) < 12) small.push(e.textContent.slice(0, 30));
      if (e.matches("a.btn, button, select, input:not([type=checkbox])") && e.getBoundingClientRect().height < 44) targets.push(e.id || e.textContent.slice(0, 30));
    }
    return { overflow: document.documentElement.scrollWidth - window.innerWidth, h1: screen.querySelector("h1").textContent,
      focused: document.activeElement === screen.querySelector("h1"), small, targets, text: screen.innerText };
  });
}
const clean = (l) => l.overflow <= 0 && !l.small.length && !l.targets.length && !SCORE.test(l.text);

(async () => {
  const browser = await chromium.launch();
  try {
    const ctx = await browser.newContext(PHONE), page = await ctx.newPage(), errs = [];
    page.on("pageerror", (e) => errs.push(e.message));
    const api = (p) => page.evaluate(async (p) => (await fetch(p, { headers: { Authorization: "Bearer " + localStorage.getItem("mc-live-token") } })).json(), p);
    const signIn = async (name) => {
      await page.goto(BASE + "/ui/prototype/live.html");
      await page.evaluate(() => localStorage.clear());
      await page.goto(BASE + "/ui/prototype/live.html#/signin");
      await page.reload();
      await page.fill("#devSubject", name);
      await page.click("#signinBox [data-dev] button");
      await page.waitForFunction(() => document.body.getAttribute("data-route") === "today", null, { timeout: 10000 });
    };
    const save = async () => {
      await page.evaluate(() => { document.querySelector("#birthOk").textContent = ""; });
      await page.click("#bSave");
      await page.waitForFunction(() => /Saved/.test(document.querySelector("#birthOk").textContent), null, { timeout: 30000 });
    };
    const fillBirth = async (date, time, source) => {
      await page.evaluate(() => { location.hash = "#/birth"; });
      await page.fill("#bDate", date);
      await page.fill("#bTime", time);
      await page.selectOption("#bSrc", source);
      await page.fill("#bPlace", "Seattle");
      // typed, not picked from the list: the server geocodes it to the point the stubs recorded
      await save();
    };
    const reload = async () => {
      await page.reload();
      await page.waitForFunction(() => document.querySelector("#bDate").value !== "", null, { timeout: 10000 });
    };

    await signIn("birth-phone");
    await fillBirth("1990-01-01", "12:00", "family");
    await reload();
    const kept = await page.inputValue("#bSrc");
    let l = await look(page);
    out("source_after_reload", kept === "family" && clean(l) && l.focused && /How do you know the time\?/.test(l.text), { kept, ...l });
    await save();
    let b = await api("/api/me/birth");
    out("resave_keeps_source", b.time_source === "family" && b.version === 2, b);

    // the record without its time, then the time from the certificate
    await page.check("#bNoTime");
    const hidden = !(await page.isVisible("#bSrc"));
    await save();
    b = await api("/api/me/birth");
    out("no_time", hidden && b.time === null && b.time_source === null, { hidden, b });
    await page.click("#bVerified a");
    await page.waitForSelector("#vTime");
    l = await look(page);
    out("verified_screen", clean(l) && l.focused && l.h1 === "A time from a record" && /Seattle/.test(l.text) &&
      (await page.getAttribute(".tab[aria-current=page]", "href")) === "#/birth", l);
    await page.click(".screen.active [type=submit]");
    const tied = await page.getAttribute("#vTime", "aria-describedby");
    await page.fill("#vTime", "12:00");
    await page.selectOption("#vSource", "birth_certificate");
    await page.fill("#vNote", "Seattle registry");
    await page.click(".screen.active [type=submit]");
    await page.waitForSelector(".screen.active [data-history] li", { timeout: 30000 });
    await page.waitForTimeout(3000);  // the toast and the entrance animation
    l = await look(page);
    const rows = await page.$$eval(".changes tbody tr", (x) => x.length), versions = await page.$$eval("[data-history] li", (x) => x.map((e) => e.innerText));
    out("what_changed", clean(l) && tied === "vErr" && rows > 0 && /What changed/.test(l.text) && /Nothing in this reading changed/.test(l.text) &&
      /date and place/.test(l.text) && versions.length === 4 && /Version 4.*12:00.*Birth certificate/.test(versions[0]), { rows, versions, ...l });
    if (SHOTS) {
      await page.evaluate(() => document.querySelector("[data-out] h2").scrollIntoView());
      await page.screenshot({ path: path.join(SHOTS, "birth-verified-360.png") });
    }

    // the Jyotish day card leads here too
    await page.evaluate(() => { location.hash = "#/sky/jyotish"; });
    await page.waitForSelector(".screen.active .sky-facts", { timeout: 30000 });
    await page.click(".screen.active a[href='#/birth/verified']");
    await page.waitForSelector("#vTime");
    out("from_day_card", (await look(page)).focused, {});

    // the stubs cannot move a period date, so the shift in days is drawn from a given answer
    await page.route("**/api/me/birth/time", async (r) => r.fulfill({ contentType: "application/json", body: JSON.stringify({
      birth: await api("/api/me/birth"), version: 4, jyotish: "computed", babylonian: "computed", changes: { babylonian: [],
        jyotish: [{ field: "mahadasha_2", label: "Start of the Venus period", before: "2031-05-02", after: "2031-04-11", shift_days: -21 }] } }) }));
    await page.fill("#vTime", "12:00");
    await page.selectOption("#vSource", "birth_certificate");
    await page.click(".screen.active [type=submit]");
    await page.waitForSelector(".changes tbody tr");
    l = await look(page);
    out("shift_in_days", clean(l) && /21 days earlier/.test(l.text), l);
    await page.unroute("**/api/me/birth/time");

    // an hour the clocks showed twice
    await signIn("birth-fold");
    await fillBirth("1990-10-28", "12:00", "memory");
    await page.click("#bVerified a");
    await page.waitForSelector("#vTime");
    await page.fill("#vTime", "01:30");
    await page.selectOption("#vSource", "hospital_record");
    await page.click(".screen.active [type=submit]");
    await page.waitForSelector("[data-fold] [data-f='1']");
    l = await look(page);
    await page.click("[data-fold] [data-f='1']");
    await page.waitForSelector(".screen.active [data-history] li", { timeout: 30000 });
    b = await api("/api/me/birth");
    out("repeated_hour", l.overflow <= 0 && b.utc === "1990-10-28T09:30Z" && b.time_source === "hospital_record", { b, ...l });
    out("no_page_errors", !errs.length, errs);
    await ctx.close();
  } catch (e) {
    out("run", false, String(e && e.stack || e).split("\n").slice(0, 6).join(" "));
  }
  await browser.close();
  process.exit(failed ? 1 : 0);
})();
