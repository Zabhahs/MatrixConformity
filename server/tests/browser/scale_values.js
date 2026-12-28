/* Numbered scales show and key the stored value: AACS (0 to 10) and SOI-R (1 to 9) on the real live page.

   node scale_values.js <base_url>   (server/tests/test_scale_values_browser.py starts the server)
   Prints one JSON line {ok, detail}. */
"use strict";
const { chromium } = require("playwright");

const BASE = process.argv[2].replace(/\/$/, "");
const OPTS = '#runCtl [data-group="main"] [role="radio"]';

async function call(method, p, body, token) {
  const h = { "Content-Type": "application/json" };
  if (token) h.Authorization = "Bearer " + token;
  const r = await fetch(BASE + p, { method, headers: h, body: body == null ? undefined : JSON.stringify(body) });
  if (!r.ok) throw new Error(method + " " + p + ": " + r.status);
  return r.json();
}

(async () => {
  const browser = await chromium.launch();
  const detail = {};
  let ok = false;
  try {
    const u = (await call("POST", "/api/auth/dev", { subject: "scale-" + Date.now() }));
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });  // a fine pointer: digit keys act
    await ctx.addInitScript(([tok, acc]) => { localStorage.setItem("mc-live-token", tok); localStorage.setItem("mc-live-me", JSON.stringify(acc)); }, [u.token, u.account]);
    const page = await ctx.newPage();
    const waitQ = (n) => page.waitForFunction((n) => new RegExp("Question " + n + " of ").test((document.querySelector("#runCap") || {}).textContent || ""), n, { timeout: 8000 });
    const open = async (exam) => {
      const sid = (await call("POST", "/api/exam-sessions", { exams: [exam] }, u.token)).session_id;
      await page.goto(BASE + "/ui/prototype/live.html#/run/" + sid);
      await waitQ(1);
      return sid;
    };
    const stored = async (sid, i) => {
      for (let t = 0; t < 50; t++) {
        const st = (await call("GET", "/api/exam-sessions/" + sid + "/script", null, u.token)).items[i].state;
        if (st.answered) return st.answer;
        await page.waitForTimeout(100);
      }
      return "not stored";
    };
    const look = () => page.$$eval(OPTS, (bs) => bs.map((b) => [b.querySelector(".pt-n").textContent, b.getAttribute("aria-label")]));
    const tap = (label) => page.locator(OPTS).filter({ has: page.locator(".pt-n", { hasText: new RegExp("^" + label + "$") }) }).click();

    let sid = await open("aacs");
    detail.aacs = await look();
    await tap(5); await waitQ(2);
    detail.aacsTap = await stored(sid, 0);
    await page.keyboard.press("5"); await waitQ(3);
    detail.aacsKey5 = await stored(sid, 1);
    await page.keyboard.press("0"); await waitQ(4);
    detail.aacsKey0 = await stored(sid, 2);
    await page.locator(OPTS).first().focus();
    await page.keyboard.press("End");  // 10 has no digit key
    detail.aacsEnd = await stored(sid, 3);

    sid = await open("soir");
    for (let n = 2; n <= 4; n++) { await page.click("#runSkip"); await waitQ(n); }  // item 4 is the first 1-to-9 scale
    detail.soir = await look();
    await tap(3); await waitQ(5);
    detail.soirTap = await stored(sid, 3);
    await page.keyboard.press("3"); await waitQ(6);
    detail.soirKey = await stored(sid, 4);

    const seq = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => String(a + i));
    const labels = (x) => x.map((p) => p[0]).join();
    ok = labels(detail.aacs) === seq(0, 10).join() && detail.aacs.every((p) => ["0", "5", "10"].includes(p[0]) ? p[1].startsWith(p[0] + ", extremely") || p[1].startsWith(p[0] + ", equally") : p[1] === p[0] + ", on a scale from 0 to 10") &&
      labels(detail.soir) === seq(1, 9).join() && detail.soir.every((p) => p[1] === p[0] + " of 9" || p[1].startsWith(p[0] + ", ")) &&
      detail.aacsTap === 5 && detail.aacsKey5 === 5 && detail.aacsKey0 === 0 && detail.aacsEnd === 10 && detail.soirTap === 3 && detail.soirKey === 3;
  } catch (e) { detail.error = String(e && e.stack || e).split("\n").slice(0, 4).join(" "); }
  console.log(JSON.stringify({ ok, detail }));
  await browser.close();
})();
