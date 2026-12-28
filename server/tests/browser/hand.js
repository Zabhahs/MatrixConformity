/* The hand of cards (ui/prototype/js/live/hand.js) in headless Chromium: by touch, by keys and as a plain list.

   node hand.js <base_url> <cards.json>
   cards.json: seven real questions and an instruction card, in the shape of docs/design/daily-loop-api.md §4.2
   (server/tests/test_hand_browser.py writes it). The hand's routes are answered here, by class Fake, whether or not
   the server has them. Each check prints one JSON line {check, ok, ms, detail}. MC_SHOTS=<dir> saves screenshots. */
"use strict";
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const BASE = process.argv[2].replace(/\/$/, ""), UI = BASE + "/ui/prototype/live.html";
const CARDS = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const QS = CARDS.filter((c) => c.kind === "question"), SID = "s-fake";
const SHOTS = process.env.MC_SHOTS || "";
const phone = (width, height, more) => Object.assign({ viewport: { width, height }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }, more);
const DESK = { viewport: { width: 1280, height: 800 } };
const PICK = [1, 3, 3, 2, 4, 6, 0];   // the option each question gets; the last question also gets Yes for its second part
const LAST = QS.length;
const key = (c) => c.exam + "." + c.item;
const RESULT = {
  hand: 1, cards: { answered: 7, skipped: 0, carried_over: 0 },
  groups_closed: [{ id: "g1", exam: "soir", idea: "Sex and commitment", reading: { band: "leaning open", text: "Your answers lean toward closeness first." } },
    { id: "g2", exam: "qcae", idea: "Reading a room", reading: null }],
  instruments_completed: [{ exam: "soir", title: "SOI-R" }], stations_fed: [{ id: "netzach", name: "Netzach", cards: 4 }, { id: "chesed", name: "Chesed", cards: 3 }],
  stage: { before: "A first outline", after: "Taking shape", changed: true }, previous: "2026-12-26T09:00:02Z", prompts: []
};

class Fake {
  constructor(o) { Object.assign(this, { presentation: "cards", result: RESULT, canDeal: true, course: true, absent: false, asked: 0, answers: [], finishes: [], deals: 0, courses: 0, scenes: [], settings: [], hands: {}, refuse: null, providers: ["guest"] }, o); }
  hand(n) {
    if (!this.hands[n]) this.hands[n] = { local_date: "2026-12-26", session_id: SID, number: n, cap: 3, status: "open", presentation: this.presentation, dealt_at: "2026-12-26T09:00:02Z", done_at: null, cards: JSON.parse(JSON.stringify(CARDS)), result: null, can_deal_next: false };
    const h = this.hands[n], q = h.cards.filter((c) => c.kind === "question");
    h.progress = { answered: q.filter((c) => c.saved).length, total: q.length };
    return h;
  }
  take(exam, item, b) {
    if (this.refuse) return { status: 400, body: { error: this.refuse } };
    this.answers.push(Object.assign({ key: exam + "." + item }, b));
    Object.values(this.hands).forEach((h) => h.cards.forEach((c) => { if (c.kind === "question" && c.exam === exam && c.item === item) c.saved = { answer: b.skip ? null : b.answer, skipped: !!b.skip }; }));
    return { status: 200, body: { saved: { exam, item, answer: b.answer, before_16: b.before_16 || null, skipped: !!b.skip, revision: 1 } } };
  }
  answer(method, url, body, signedIn) {
    const p = url.pathname, now = Math.max(1, ...Object.keys(this.hands).map(Number));
    let m;
    if (!signedIn && p === "/api/me/hand") { this.asked++; return this.absent ? { status: 404, body: { error: "not found" } } : { status: 401, body: { error: "sign in first" } }; }
    if (this.expired) return { status: 401, body: { error: "sign in" } };
    if (p === "/api/me") return { status: 200, body: this.account };
    if (p === "/api/me/scene") { this.scenes.push(url.search); return { status: 404, body: { error: "no profile" } }; }
    if (this.absent) return { status: 404, body: { error: "no such route" } };
    if (p === "/api/me/course") { this.course = true; this.courses++; return { status: 201, body: { session_id: SID } }; }
    if (p === "/api/me/settings") { this.settings.push(body); return { status: 200, body: { presentation: body.presentation } }; }
    if (p === "/api/me/today") return { status: 200, body: { settings: { presentation: this.today || null } } };
    if (!this.course) return { status: 409, body: { error: "x", reason: "no_course" } };
    if (p === "/api/me/hand" && method === "GET") return { status: 200, body: this.hand(+url.searchParams.get("number") || now) };
    if (p === "/api/me/hand") {
      if (this.dealError) return { status: 409, body: { error: "x", reason: this.dealError } };
      this.deals++; return { status: 201, body: this.hand(now + 1) };
    }
    if ((m = /^\/api\/me\/hand\/(\d)\/finish$/.exec(p))) {
      this.finishes.push(+m[1]); this.atFinish = this.answers.length;
      const h = this.hand(+m[1]); Object.assign(h, { status: "done", result: this.result, can_deal_next: this.canDeal });
      return { status: 200, body: h };
    }
    if ((m = /\/answers\/([^/]+)\/([^/]+)$/.exec(p))) return this.take(decodeURIComponent(m[1]), decodeURIComponent(m[2]), body);
    if (/\/answers:batch$/.test(p)) return { status: 200, body: { results: body.ops.map((o) => { const r = this.take(o.exam, o.item, o); return { op_id: o.op_id, ok: r.status === 200, status: r.status, saved: r.body.saved, error: r.body.error }; }) } };
    return { status: 404, body: { error: "not faked: " + p } };
  }
  values() { const v = {}; this.answers.forEach((a) => { v[a.key] = a.skip ? "skip" : [a.answer, a.before_16 || null]; }); return v; }
}

let user, browser;
const errors = [];
async function open(fake, opts, where, init) {
  const ctx = await browser.newContext(opts), page = await ctx.newPage();
  fake.account = Object.assign({}, user.account, { providers: fake.providers, birth_data: true, demographics: true });
  await ctx.addInitScript(([t, a]) => { localStorage.setItem("mc-live-token", t); localStorage.setItem("mc-live-me", JSON.stringify(a)); }, [user.token, fake.account]);
  if (init) await ctx.addInitScript(init);
  page.on("pageerror", (e) => errors.push(e.message));
  await page.route((u) => u.pathname === "/api/me" || /^\/api\/me\/(hand|course|settings|today|scene)/.test(u.pathname) || u.pathname.startsWith("/api/exam-sessions/" + SID), async (route) => {
    if (fake.offline) return route.abort();  // an intercepted request does not feel the browser going offline
    const r = route.request(), a = fake.answer(r.method(), new URL(r.url()), r.postData() ? r.postDataJSON() : null, r.headers().authorization);
    await route.fulfill({ status: a.status, contentType: "application/json", body: JSON.stringify(a.body) }).catch(() => {});
  });
  const cdp = await ctx.newCDPSession(page);
  page.touch = (type, x, y) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y }] });
  page.fake = fake;
  await page.goto(UI + (where || "#/hand"));
  return page;
}
const shot = async (page, name) => { if (SHOTS) { await page.waitForTimeout(700); await page.screenshot({ path: path.join(SHOTS, name + ".png") }); } };
const count = (page) => page.textContent("#handCount");
const at = (page, n) => page.waitForFunction((t) => (document.querySelector("#handCount") || {}).textContent === t && !document.querySelector("#handCard .gone"), typeof n === "number" ? "Card " + n + " of 7" : n, { timeout: 5000 }).then(() => page.waitForTimeout(280));
// focus is never left on a card that has gone: it is on the new card's question, or on the heading of the laid hand
const focusOn = async (page, sel) => { const f = await page.evaluate((s) => document.activeElement === document.querySelector(s) || document.activeElement.outerHTML.slice(0, 200), sel); if (f !== true) throw new Error("focus is not on " + sel + " but on " + f); };
const done = (page) => page.waitForSelector("#handSoul", { timeout: 6000 }).then(() => focusOn(page, "#h-hand"));
const tap = (page, sel) => page.locator(sel).tap();
const begin = async (page) => { await at(page, "Before card 1 of 7"); await (page.viewportSize().width < 700 ? tap(page, ".tc-begin") : page.click(".tc-begin")); await at(page, 1); };
const lit = (page) => page.evaluate(() => { const b = document.querySelector('#handCard [aria-checked="true"]'); return b && b.textContent; });

// one act on the card: a swipe where the face takes one, else a tap
async function touchAct(page, i) {
  const o = await page.evaluate((i) => {
    const card = document.querySelector("#handCard .tc"), b = card.querySelector('[data-i="' + i + '"]'), t = card.querySelector(".tc-text").getBoundingClientRect(), w = card.offsetWidth;
    const col = b.parentNode, two = b.classList.contains("half"), left = (two ? b : col).classList.contains("left");
    if (!two && !b.classList.contains("stone")) return null;
    return { x: innerWidth / 2, y: t.top + t.height / 2, dx: (left ? -1 : 1) * w * (two ? 0.27 : [0.22, 0.38][[].indexOf.call(col.children, b)]) };
  }, i);
  if (!o) return tap(page, '#handCard [data-i="' + i + '"]');
  await page.touch("touchStart", o.x, o.y);
  for (let k = 1; k <= 5; k++) await page.touch("touchMove", o.x + o.dx * k / 5, o.y);
  await page.touch("touchEnd");
}
async function keyAct(page, i) {
  for (let k = 0; k < 14; k++) {
    const s = await page.evaluate((i) => { const c = document.querySelector("#handCard .tc"), b = c.querySelector('[aria-checked="true"]'), t = c.querySelector('[data-i="' + i + '"]'); return { at: b ? +b.getAttribute("data-i") : null, left: !!t.closest(".left") }; }, i);
    if (s.at === i) return page.keyboard.press("Enter");
    await page.keyboard.press(s.at == null ? (s.left ? "ArrowLeft" : "ArrowRight") : s.at < i ? "ArrowRight" : "ArrowLeft");
  }
  throw new Error("the keys never reached choice " + i);
}
// question k (from 0) gets option n, on its card
async function card(page, k, n, act) {
  const q = QS[k], face = await page.evaluate((q) => window.Cards.faceOf(q).face, q), turned = () => page.waitForSelector("#handCard .tc[data-turned]").then(() => page.waitForTimeout(420));
  const half = (label) => page.evaluate((l) => +[].find.call(document.querySelectorAll("#handCard [data-i]"), (b) => b.querySelector("span").textContent === l).getAttribute("data-i"), label);
  if (face === "turning") { await act(page, n < 2 ? 1 : 0); await turned(); await act(page, n % 2 ? 0 : 1); }
  else if (face === "halves") await act(page, await half(q.response.options[n].label));
  else await act(page, n);
  if (q.part_b) { await turned(); await act(page, 1); }
}
async function plainPick(page, k, n) {
  await page.click('#handCard [data-group="main"] [role="radio"] >> nth=' + n);
  if (QS[k].part_b) { await page.click('#handCard [data-group="b"] [role="radio"] >> nth=0'); await page.click("#handCard .tp-keep"); }
}
async function through(page, act, from, to) {
  for (let k = from || 0; k < (to || LAST); k++) { await at(page, k + 1); await focusOn(page, "#handCard h2"); await (act === plainPick ? plainPick(page, k, PICK[k]) : card(page, k, PICK[k], act)); }
}
const fits = (page) => page.evaluate(() => {
  const W = innerWidth, bad = [];
  if (W !== screen.width || document.documentElement.scrollWidth > W || document.body.scrollWidth > W) bad.push("page " + document.documentElement.scrollWidth + "/" + W);
  document.querySelectorAll(".hand-pile, .hand-acts button:not([hidden]), .hand-leave, .hand-end .btn").forEach((e) => { const r = e.getBoundingClientRect(); if (getComputedStyle(e).visibility !== "hidden" && (r.left < 0 || r.right > W || r.width < 43.5 || r.height < 43.5)) bad.push("target " + (e.id || e.className) + " " + [r.left, r.right, r.width, r.height].join()); });
  const c = document.querySelector("#handCard .has-crown .tc-pole");
  if (c && c.getBoundingClientRect().bottom > innerHeight) bad.push("a crowned card runs " + Math.round(c.getBoundingClientRect().bottom - innerHeight) + " px past the screen");
  const card = document.querySelector("#handCard .tc, #handCard .tp"), top = document.querySelector(".hand-play .hand-pile.deck");
  if (card && top && card.getBoundingClientRect().bottom > top.getBoundingClientRect().top + 1 && W < 700) bad.push("the card lies over the deck");
  return bad;
});

const values = {}, checks = {};
checks.touch = async () => {
  const f = new Fake({ course: false }), page = await open(f, phone(360, 740)), bad = [];
  await at(page, "Before card 1 of 7"); await shot(page, "360-instruction"); await begin(page);
  await shot(page, "360-first");
  await through(page, touchAct, 0, 3); await at(page, 4); await shot(page, "360-middle");
  await through(page, touchAct, 3);
  await done(page); await shot(page, "360-spread");
  if (SHOTS) await page.screenshot({ path: path.join(SHOTS, "360-spread-full.png"), fullPage: true });
  values.touch = f.values();
  if (f.courses !== 1) bad.push("course started " + f.courses);
  f.answers.forEach((a) => { const m = a.meta || {}; if (m.hand !== 1 || m.presentation !== "cards" || !(m.ms_on_card > 0) || !(m.changes >= 0) || !a.op_id) bad.push(a); });
  if (f.answers.length !== LAST) bad.push("answers " + f.answers.length);
  await page.waitForTimeout(400);
  if (f.finishes.join() !== "1" || f.atFinish !== LAST) bad.push({ finishes: f.finishes, atFinish: f.atFinish });
  return bad;
};
checks.keyboard = async () => {
  const f = new Fake(), page = await open(f, DESK), bad = [];
  await at(page, "Before card 1 of 7"); await page.keyboard.press("f"); await at(page, 1); await shot(page, "desk-first");
  await through(page, keyAct, 0, 3);
  await at(page, 4); await shot(page, "desk-middle");
  await page.keyboard.press("b"); await at(page, 3); if (!(await lit(page))) bad.push("B did not reopen the card before");
  await page.keyboard.press("f"); await at(page, 4);
  await through(page, keyAct, 3);
  await done(page); await shot(page, "desk-spread"); values.keyboard = f.values();
  // the shortcuts can be turned off
  const off = new Fake(), p2 = await open(off, DESK, "#/profile");
  await p2.locator("#handKeys").uncheck();
  await p2.evaluate(() => window.Hand.open()); await begin(p2);
  await p2.keyboard.press("s"); await p2.waitForTimeout(400);
  if ((await count(p2)) !== "Card 1 of 7") bad.push("a shortcut acted while off");
  return bad;
};
checks.plain_list = async () => {
  const f = new Fake({ presentation: "list" }), page = await open(f, phone(360, 740)), bad = [];
  await begin(page); await shot(page, "360-list");
  await through(page, plainPick); await done(page);
  values.list = f.values();
  if (f.answers.some((a) => a.meta.presentation !== "list")) bad.push("presentation not echoed");
  // the person's own setting, on a hand dealt as cards; digits choose
  const g = new Fake(), p2 = await open(g, DESK, "#/profile");
  await p2.waitForTimeout(300); await shot(p2, "desk-settings"); await p2.selectOption("#handShow", "list"); await p2.waitForFunction(() => document.querySelector("#handSet").textContent === "Saved.");
  await p2.evaluate(() => window.Hand.open()); await begin(p2); await shot(p2, "desk-list");
  if (!(await p2.locator("#handCard .tp").count())) bad.push("the setting did not show the list");
  await p2.keyboard.press("2"); await at(p2, 2);
  if (JSON.stringify(g.settings) !== '[{"presentation":"list"}]' || g.answers[0].meta.presentation !== "list" || g.answers[0].answer !== QS[0].response.options[1].value) bad.push({ settings: g.settings, first: g.answers[0] });
  g.today = "cards";  // chosen since on another device
  await p2.evaluate(() => { location.hash = "#/profile"; });
  await p2.waitForFunction(() => document.querySelector("#handShow").value === "cards", null, { timeout: 3000 }).catch(() => bad.push("the account's setting is not shown"));
  return bad;
};
checks.same_values = async () => {
  const want = {}; QS.forEach((q, k) => { want[key(q)] = [q.response.options[PICK[k]].value, q.part_b ? "Yes" : null]; });
  return Object.keys(values).length === 3 ? Object.keys(values).filter((m) => QS.some((q) => JSON.stringify(values[m][key(q)]) !== JSON.stringify(want[key(q)]))).map((m) => [m, values[m], want]) : ["a run is missing"];
};
checks.back = async () => {
  const f = new Fake(), page = await open(f, phone(360, 740)), bad = [], label = (k) => QS[k].response.options[PICK[k]].label;
  await begin(page); await through(page, touchAct, 0, 3); await at(page, 4);
  await tap(page, "#handBack"); await at(page, 3); if (!(await lit(page) || "").includes(label(2))) bad.push("the pile: " + await lit(page));
  await shot(page, "360-reopened");
  await page.goBack(); await at(page, 2); if (!(await lit(page) || "").includes(label(1))) bad.push("the back gesture: " + await lit(page));
  const n = f.answers.length;
  await touchAct(page, 0); await page.waitForTimeout(700); await at(page, 2);  // changed: sent again, and the card stays
  if (f.answers.length !== n + 1 || f.answers[n].answer !== QS[1].response.options[0].value || !(await lit(page) || "").includes(QS[1].response.options[0].label)) bad.push({ changed: f.answers.slice(n) });
  await tap(page, "#handOn"); await at(page, 3); await tap(page, "#handOn"); await at(page, 4);
  if (!(await page.locator("#handOn").isDisabled())) bad.push("the deck lets an open card be passed");
  // a reload in the middle opens the same card, and Back still goes one card back
  await page.reload(); await at(page, 4); await page.goBack(); await at(page, 3);
  // the hand opened afresh in the middle: Back goes to the card before, not out of the hand
  const p2 = await open(f, phone(360, 740)); await at(p2, 4); await p2.goBack(); await at(p2, 3);
  return bad;
};
checks.set_aside_and_skip = async () => {
  const f = new Fake({ result: null }), page = await open(f, phone(360, 740)), bad = [];
  await begin(page); await tap(page, "#handAside"); await at(page, 2); await page.waitForTimeout(300);
  if (f.answers.length) bad.push(f.answers);
  await tap(page, "#handSkip"); await at(page, 3); await page.waitForTimeout(300);
  if (f.answers.length !== 1 || f.answers[0].skip !== true) bad.push({ skip: f.answers });
  await page.reload(); await at(page, 3);  // a card set aside is not asked again in this hand
  for (let k = 3; k <= LAST; k++) { await at(page, k); await tap(page, "#handAside"); }
  await done(page);
  if (f.answers.length !== 1 || f.finishes.join() !== "1") bad.push({ n: f.answers.length, finishes: f.finishes });
  const t = await page.innerText("#hand"); if (!/1 skipped, 6 set aside for a later hand/.test(t) || /fed|undefined|null/.test(t)) bad.push(t);
  await shot(page, "360-spread-aside");
  return bad;
};
checks.offline = async () => {
  const f = new Fake(), page = await open(f, phone(360, 740)), bad = [];
  await begin(page); f.offline = true; await page.context().setOffline(true);
  await through(page, touchAct);
  await page.waitForFunction(() => /You are offline/.test((document.querySelector("#handResult") || {}).textContent || ""), null, { timeout: 5000 });
  if (f.answers.length || f.finishes.length) bad.push("something was sent while offline");
  await shot(page, "360-offline");
  f.offline = false; await page.context().setOffline(false); await done(page);
  if (JSON.stringify(f.values()) !== JSON.stringify(values.touch) || f.answers.some((a) => !a.meta || a.meta.hand !== 1) || f.finishes.join() !== "1" || f.atFinish !== LAST) bad.push({ v: f.values(), finishes: f.finishes, atFinish: f.atFinish });
  return bad;
};
checks.sign_in_ends = async () => {
  const f = new Fake(), page = await open(f, phone(360, 740)), bad = [];
  await begin(page); f.expired = true;
  await card(page, 0, PICK[0], touchAct); await page.waitForSelector("#authSheet:not([hidden]) [data-dev]:not(.live-hidden)"); await at(page, 2);
  f.expired = false; await page.fill("#s-devSubject", "hand"); await tap(page, "#authSheet [data-dev] button");
  await page.waitForSelector("#authSheet", { state: "hidden" }); await at(page, 2);
  for (let i = 0; i < 20 && !f.answers.length; i++) await page.waitForTimeout(100);
  if (f.answers.length !== 1) bad.push({ answers: f.answers });
  await card(page, 1, PICK[1], touchAct); await at(page, 3);  // the hand goes on where it was
  return bad;
};
checks.refused = async () => {
  const f = new Fake({ refuse: "not one of the options" }), page = await open(f, phone(360, 740)), bad = [];
  await begin(page); await card(page, 0, PICK[0], touchAct);
  await page.waitForFunction(() => /was not saved/.test(document.querySelector("#toast").textContent));
  await at(page, 1);  // the refused card is open again
  if (await lit(page)) bad.push("a refused answer is still lit");
  f.refuse = null; await card(page, 0, PICK[0], touchAct); await at(page, 2);
  return bad;
};
checks.end_of_hand = async () => {
  const f = new Fake(), page = await open(f, phone(360, 740)), bad = [];
  await page.evaluate(() => { window.ends = []; window.Hand.loopEnd = (h) => window.ends.push(h.number); });
  await begin(page); await through(page, touchAct); await done(page);
  const t = await page.innerText(".hand-end"), laid = await page.locator(".hand-spread li").allTextContents();
  if (laid.join() !== QS.map((q, i) => "Card " + (i + 1) + ": answered").join()) bad.push(laid);
  for (const w of ["7 cards answered", "A first outline", "Taking shape", "Netzach and Chesed", "Sex and commitment", "leaning open", "Your answers lean toward closeness first.", "Reading a room", "Too few of these cards", "all of SOI-R"]) if (!t.includes(w)) bad.push("missing: " + w);
  if ((t.match(/\d+/g) || []).join() !== "7") bad.push({ numbers: t.match(/\d+/g) });  // the count of cards and nothing else
  if (JSON.stringify(await page.evaluate(() => window.ends)) !== "[1]") bad.push("the end of the loop was not called once");
  // the soul gets what changed
  await tap(page, "#handSoul"); await page.waitForFunction(() => location.hash === "#/soul"); await page.waitForTimeout(200);
  if (f.scenes.join() !== "?previous=" + encodeURIComponent(RESULT.previous)) bad.push(f.scenes);
  await page.goBack(); await done(page);
  // another hand, when there is one
  await tap(page, "#handMore"); await at(page, "Before card 1 of 7");
  if (f.deals !== 1 || !/#\/hand\/2\/1$/.test(page.url()) || f.finishes.join() !== "1") bad.push({ deals: f.deals, url: page.url(), finishes: f.finishes });
  await page.goBack(); await done(page);  // back from the second hand: the end of the first
  // the refusals, in words
  for (const [reason, words] of [["cap", "every hand of today"], ["hand_open", "still open"], ["nothing_to_deal", "no cards left"], ["no_course", "not begun"]]) {
    const g = new Fake({ dealError: reason }); g.hand(1); Object.assign(g.hands[1], { status: "done", result: null, can_deal_next: true });
    const p = await open(g, phone(360, 740)); await tap(p, "#handMore"); await p.waitForFunction((w) => document.querySelector("#handMsg").textContent.includes(w), words, { timeout: 3000 }).catch(() => bad.push("no words for " + reason));
    if (g.finishes.length) bad.push("a closed hand was closed again");
    await p.context().close();
  }
  const last = new Fake({ canDeal: false }); last.hand(3); Object.assign(last.hands[3], { status: "done", result: null });
  const p3 = await open(last, phone(360, 740)); await done(p3);
  if (await p3.locator("#handMore").count() || !/opens again tomorrow/.test(await p3.textContent("#handMsg"))) bad.push("another hand is offered past the last");
  return bad;
};
checks.paths = async () => {
  const bad = [], phoneSize = phone(360, 740), LINKS = { exams: 'a[href="#/exams"]', hand: 'a[href="#/hand"]' };
  // the screen, every screen drawn since the page loaded, and how many ways to each there are in the navigation and the settings
  const on = (p) => p.evaluate((L) => { const n = (sel) => [].filter.call(document.querySelectorAll(sel), (a) => a.closest(".rail, .tabbar, .hand-settings") && !a.closest(".live-hidden")).length; return { route: document.body.getAttribute("data-route"), drawn: window.drawn.join(), exams: n(L.exams), hand: n(L.hand) }; }, LINKS);
  const watch = () => { window.drawn = []; new MutationObserver(() => { const r = document.body && document.body.getAttribute("data-route"); if (r && window.drawn[window.drawn.length - 1] !== r) window.drawn.push(r); }).observe(document, { attributes: true, subtree: true, attributeFilter: ["data-route"] }); };
  // no routes for hands: a guest reaches the exams, opens one, and is not offered a hand
  const f = new Fake({ absent: true }), page = await open(f, phoneSize, "#/home", watch);
  await page.waitForSelector("#examList input", { state: "attached" }); await shot(page, "360-no-hands");
  let s = await on(page); if (s.drawn !== "exams" || s.exams !== 2 || s.hand) bad.push(["no hands", s]);
  await page.evaluate(() => { location.hash = "#/hand"; }); await page.waitForTimeout(150); s = await on(page); if (s.route !== "exams") bad.push(["no hands, #/hand", s]);
  await page.locator('#examList input[value="aacs"]').check(); await tap(page, "#examStart");
  await page.waitForFunction(() => /Question 1 of /.test((document.querySelector("#runCap") || {}).textContent || ""));
  s = await on(page); if (s.route !== "run" || f.asked !== 1) bad.push(["no hands, an exam", s, f.asked]);
  await shot(page, "360-aacs");
  // offline, what the device last learned holds
  f.offline = true; await page.evaluate(() => { location.hash = "#/exams"; }); await page.reload(); await page.waitForFunction(() => document.body.getAttribute("data-route") === "exams").catch(() => bad.push("offline: the exams are gone"));
  // hands: the same guest's way to the exams leads to the hand, and nothing else is drawn first
  const g = new Fake({ course: false }), p2 = await open(g, phoneSize, "#/exams", watch); await at(p2, "Before card 1 of 7");
  s = await on(p2); if (s.drawn !== "hand" || s.exams || s.hand !== 2 || g.asked !== 1 || g.courses !== 1) bad.push(["hands", s, g.asked]);
  await p2.evaluate(() => { location.hash = "#/run/s-old"; }); await p2.waitForTimeout(150); s = await on(p2); if (s.route !== "hand") bad.push(["hands, #/run", s]);
  // the runner stays for testing: owner access, or the address
  for (const [fake, where] of [[new Fake({ providers: ["owner"] }), "#/exams"], [new Fake(), "?runner=1#/exams"]]) {
    const p = await open(fake, DESK, where, watch); await p.waitForSelector("#examList input", { state: "attached" }); s = await on(p);
    if (s.route !== "exams" || s.exams !== 2 || s.hand !== 2) bad.push([where, s]);
  }
  return bad;
};
checks.fits = async () => {
  const bad = [];
  const sizes = [[360, 740], [360, 640], [320, 568]];
  await Promise.all(["cards", "list"].flatMap((p) => sizes.map((s) => [p].concat(s))).map(async ([presentation, w, h]) => {
    const f = new Fake({ presentation }), page = await open(f, phone(w, h)), name = presentation + "-" + w + "x" + h;
    const look = async (what) => { const r = await fits(page); if (r.length) bad.push([name, what, r]); };
    await at(page, "Before card 1 of 7"); await look("instruction"); await tap(page, ".tc-begin");
    for (let k = 1; k <= LAST; k++) { await at(page, k); await look("card " + k); if (h < 700) await shot(page, name + "-" + k); await tap(page, "#handAside"); }
    await done(page); await look("spread"); await page.context().close();
  }));
  return bad;
};
checks.no_page_errors = async () => errors;

(async () => {
  const r = await fetch(BASE + "/api/auth/dev", { method: "POST", headers: { "Content-Type": "application/json" }, body: '{"subject":"hand"}' });
  user = await r.json();
  browser = await chromium.launch();
  let failed = 0;
  for (const name of Object.keys(checks)) {
    const t0 = Date.now();
    let bad;
    try { bad = await checks[name](); } catch (e) { bad = [String(e && e.stack || e).split("\n").slice(0, 6).join(" ")]; }
    if (bad.length) failed++;
    console.log(JSON.stringify({ check: name, ok: !bad.length, ms: Date.now() - t0, detail: bad }));
    for (const c of browser.contexts()) await c.close();
  }
  await browser.close();
  process.exit(failed ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
