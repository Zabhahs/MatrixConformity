/* node journal_signout.js <base_url>: prints "ok" when signing out leaves no journal text in the page
   (tests/test_journal.py). */
const { chromium } = require("playwright");
(async () => {
  const base = process.argv[2], browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(base + "/ui/prototype/live.html");
  await page.evaluate(async () => {
    const r = await fetch("/api/auth/dev", { method: "POST", body: JSON.stringify({ subject: "writer" }), headers: { "Content-Type": "application/json" } });
    const d = await r.json();
    localStorage.setItem("mc-live-token", d.token);
    localStorage.setItem("mc-live-me", JSON.stringify({ subject_id: "writer" }));
    await fetch("/api/me/journal", { method: "POST", body: JSON.stringify({ text: "a private page" }), headers: { "Content-Type": "application/json", Authorization: "Bearer " + d.token } });
  });
  await page.goto(base + "/ui/prototype/live.html#/journal");
  await page.reload();
  await page.waitForSelector("[data-journal] .page-text", { state: "attached" });
  await page.evaluate(() => { document.querySelector("#jnText").value = "half written"; });
  // what live.js signOut() does: forget who it is, then leave for the sign-in screen
  await page.evaluate(() => { localStorage.removeItem("mc-live-token"); localStorage.removeItem("mc-live-me"); location.hash = "#/signin"; });
  await page.waitForTimeout(500);
  const left = await page.evaluate(() => document.querySelector("[data-journal]").textContent +
    Array.from(document.querySelectorAll("[data-journal] textarea, [data-journal] input")).map((e) => e.value).join(""));
  console.log(left === "" ? "ok" : "left: " + left.slice(0, 300));
  await browser.close();
})().catch((e) => { console.log("error " + e); process.exit(1); });
