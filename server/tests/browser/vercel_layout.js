/* The live edition through the Vercel layout (docs/DEPLOY.md): the page from the static site, every /api/
   call through the vercel.json route to the server, as tools/vercel_standin.py stands in for Vercel.

   node vercel_layout.js <site_base_url>
   Needs the stand-in on <site_base_url> in front of a server with guest sign-in on
   (server/tests/test_vercel_layout.py starts both). One JSON line per check {check, ok, detail}.
   Chromium through require('playwright'); nothing is installed. */
"use strict";
const fs = require("fs");
const { chromium } = require("playwright");

const BASE = (process.argv[2] || "http://127.0.0.1:8080").replace(/\/$/, "");
const DESK = { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, acceptDownloads: true };
// a score on screen: "score" near a number on the same line, or a percentage (TODO.md section 2: never shown
// to the subject). Same line: a heading such as "PAS (weighted Wechsler subtest scores)" is followed by its
// own line "43 more insights", which is a count, not a score.
const SCORE = /score[^\d\n]{0,12}\d|\d+[ \t]*%/gi;

function out(check, ok, detail) { console.log(JSON.stringify({ check, ok: !!ok, detail })); return !!ok; }

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext(DESK);
  const page = await ctx.newPage();
  const errs = [], requests = [], responses = [], screens = {};
  page.on("pageerror", (e) => errs.push("pageerror: " + e.message));
  // the browser logs every refused request; the page asks once whether the server has hands of cards, and 401 or 404 is the answer
  page.on("console", (m) => { if (m.type() === "error" && !m.location().url.endsWith("/api/me/hand")) errs.push("console: " + m.text() + " " + m.location().url); });
  page.on("request", (r) => requests.push(r.url()));
  page.on("response", (r) => responses.push({ url: r.url(), status: r.status() }));
  const text = () => page.evaluate(() => document.querySelector("main").innerText);
  const scoreOn = async (name) => {
    const t = await text(), hits = [];
    for (const m of t.matchAll(SCORE)) hits.push(t.slice(Math.max(0, m.index - 60), m.index + m[0].length + 30));
    screens[name] = hits;
  };
  const goto = async (route, h1) => {
    await page.evaluate((r) => { location.hash = "#/" + r; }, route);
    await page.waitForFunction((id) => document.activeElement && document.activeElement.id === id, h1, { timeout: 10000 }).catch(() => {});
  };
  let failed = 0;
  const step = async (name, fn) => {
    try { if (!(await fn())) failed++; } catch (e) { failed++; out(name, false, String(e && e.stack || e).split("\n").slice(0, 4).join(" ")); }
  };

  // 1. the address of the site opens the live edition (the / redirect of vercel.json)
  await step("redirect", async () => {
    const r = await page.goto(BASE + "/");
    const chain = [];
    for (let q = r.request(); q; q = q.redirectedFrom()) chain.unshift(q.url());
    return out("redirect", page.url().startsWith(BASE + "/ui/prototype/live.html") && r.status() === 200,
      { url: page.url(), chain });
  });

  // 2. Continue as guest
  await step("guest_signin", async () => {
    await goto("signin", "h-signin");
    await page.waitForSelector("[data-guest] button", { state: "visible", timeout: 10000 });
    await page.click("[data-guest] button");
    await page.waitForFunction(() => !!localStorage.getItem("mc-live-token"), null, { timeout: 10000 });
    const who = await page.textContent("#who");
    return out("guest_signin", /Guest/.test(who || ""), { who });
  });

  // 3. About you and birth data, with a place from the fixture list
  await step("birth", async () => {
    await goto("birth", "h-birth");
    await page.selectOption("#aSex", "female");
    await page.selectOption("#aGender", "woman");
    await page.click("#aSave");
    await page.waitForFunction(() => /Saved/.test(document.querySelector("#aboutOk").textContent), null, { timeout: 10000 });
    await page.fill("#bDate", "1990-01-01");
    await page.fill("#bTime", "12:00");
    await page.click("#bPlace");
    await page.keyboard.type("Seattle", { delay: 30 });
    await page.waitForSelector("#bCands [role=option]", { timeout: 10000 });
    await page.click("#bCands [role=option] >> nth=0");
    await page.click("#bSave");
    await page.waitForFunction(() => /Saved/.test(document.querySelector("#birthOk").textContent), null, { timeout: 20000 });
    const ok = await page.textContent("#birthOk"), kv = await page.textContent("#birthKv");
    await scoreOn("birth");
    return out("birth", /Seattle/.test(kv) && /America\/Los_Angeles/.test(kv), { ok, kv: kv.slice(0, 300) });
  });

  // 4. one SOI-R exam (nine questions) to Finish
  await step("exam", async () => {
    await goto("exams", "h-exams");
    await page.waitForSelector('#examList input[value="soir"]', { state: "attached", timeout: 10000 });
    await page.check('#examList input[value="soir"]');
    await page.click("#examStart");
    await page.waitForFunction(() => /Question 1 of 9/.test((document.querySelector("#runCap") || {}).textContent || ""), null, { timeout: 15000 });
    await page.waitForTimeout(450);
    for (let k = 1; k <= 9; k++) {
      await page.locator('#runCtl [data-group="main"] [role="radio"]').nth(k % 4).click();
      if (k < 9) await page.waitForFunction((n) => new RegExp("Question " + n + " of ").test((document.querySelector("#runCap") || {}).textContent || ""), k + 1, { timeout: 8000 });
    }
    await page.waitForFunction(() => /All questions answered/.test((document.querySelector("#h-run") || {}).textContent || ""), null, { timeout: 10000 });
    await page.waitForFunction(() => document.querySelector("#runNext").getAttribute("aria-disabled") === "false", null, { timeout: 10000 });
    await page.click("#runNext");
    await page.waitForFunction(() => /Session finished/.test((document.querySelector("#h-run") || {}).textContent || ""), null, { timeout: 30000 });
    await scoreOn("finished");
    return out("exam", true, { finished: (await page.textContent("#h-run")).trim() });
  });

  // 5. Insights
  await step("insights", async () => {
    await goto("insights", "h-ins");
    await page.waitForFunction(() => (document.querySelector("#insightList").innerText || "").trim().length > 20, null, { timeout: 15000 });
    const t = (await page.textContent("#insightList")).trim();
    await scoreOn("insights");
    return out("insights", t.length > 20, { chars: t.length, start: t.slice(0, 120) });
  });

  // 6. Write-up, and its Markdown download
  await step("writeup", async () => {
    await goto("writeup", "h-wu");
    await page.waitForFunction(() => (document.querySelector("#writeup").innerText || "").trim().length > 50, null, { timeout: 15000 });
    const [dl] = await Promise.all([page.waitForEvent("download", { timeout: 15000 }), page.click("#wuMd")]);
    const md = fs.readFileSync(await dl.path(), "utf8");
    await scoreOn("writeup");
    return out("writeup", dl.suggestedFilename() === "writeup.md" && md.length > 50,
      { file: dl.suggestedFilename(), bytes: md.length, first: md.split("\n")[0] });
  });

  // 7. Soul: the renderer module and its six shaders come from the site, WebGL or the 2D view draws
  await step("soul", async () => {
    await page.evaluate(() => {
      const m = window.Soul.mount;
      window.Soul.mount = function () { return m.apply(this, arguments).then((c) => { window.__soulKind = c && c.kind; return c; }); };
    });
    await goto("soul", "h-soul");
    await page.waitForFunction(() => !!window.__soulKind || /could not|Nothing to show/.test(document.querySelector("#soulMsg").textContent), null, { timeout: 30000 });
    await page.waitForTimeout(1500);
    const kind = await page.evaluate(() => window.__soulKind || null), msg = await page.textContent("#soulMsg");
    const mine = responses.filter((r) => /\/modules\/visualizer\/(renderer|shaders)\//.test(r.url));
    const shaders = mine.filter((r) => /\.glsl$/.test(r.url));
    const embed = mine.find((r) => /renderer\/embed\.js$/.test(r.url));
    const bad = mine.filter((r) => r.status !== 200 || !r.url.startsWith(BASE + "/"));
    const scene = responses.find((r) => /\/api\/me\/scene$/.test(r.url));
    await scoreOn("soul");
    const ok = (kind === "webgl" || kind === "2d") && scene && scene.status === 200 && !bad.length &&
      (kind === "2d" || (embed && new Set(shaders.map((s) => s.url)).size === 6));
    return out("soul", ok, { kind, msg, scene: scene && scene.status, embed: embed && embed.status,
      shaders: shaders.map((s) => s.url.split("/").pop() + " " + s.status), bad });
  });

  // 8. Profile & export: the JSON download
  await step("export", async () => {
    await goto("profile", "h-prof");
    await page.waitForTimeout(500);
    const [dl] = await Promise.all([page.waitForEvent("download", { timeout: 15000 }), page.click("#btnExport")]);
    const doc = JSON.parse(fs.readFileSync(await dl.path(), "utf8"));
    await scoreOn("profile");
    return out("export", dl.suggestedFilename() === "matrixconformity-export.json" && typeof doc === "object",
      { file: dl.suggestedFilename(), keys: Object.keys(doc).slice(0, 12) });
  });

  // 9. no score on any screen; every /api/ call went to the site's own origin; no page errors
  await step("no_score_on_screen", async () => {
    const hits = Object.entries(screens).filter(([, v]) => v.length);
    return out("no_score_on_screen", !hits.length && Object.keys(screens).length >= 6, { screens: Object.keys(screens), hits });
  });
  await step("same_origin_api", async () => {
    const api = requests.filter((u) => /\/api\//.test(u));
    const elsewhere = api.filter((u) => !u.startsWith(BASE + "/api/"));
    return out("same_origin_api", api.length > 10 && !elsewhere.length, { api_calls: api.length, elsewhere: elsewhere.slice(0, 10) });
  });
  await step("no_page_errors", async () => out("no_page_errors", !errs.length, { errs: errs.slice(0, 10) }));

  await browser.close();
  process.exit(failed ? 1 : 0);
})();
