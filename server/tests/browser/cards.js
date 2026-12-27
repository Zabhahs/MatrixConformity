/* The card faces and the plain controls (ui/prototype/js/live/cards.js, controls.js) in headless Chromium, by touch.

   node cards.js <base_url> <questions.json>
   questions.json: {formats: [{format, question}], blocks: [question]}, one real question per response format and one
   per block, in the shape Runner.present returns (server/tests/test_cards_browser.py writes it).
   Each check prints one JSON line {check, ok, detail}. The checks run side by side, each on its own page.
   MC_SHOTS=<dir> saves a screenshot of each face. */
"use strict";
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const BASE = process.argv[2].replace(/\/$/, "");
const { formats: QUESTIONS, blocks: BLOCKS } = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
QUESTIONS.forEach((x, i) => { x.question.position = i % 7 + 1; });  // a hand numbers its cards 1 to 7
const SHOTS = process.env.MC_SHOTS || "";
const phone = (width, height, more) => Object.assign({ viewport: { width, height }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }, more);
const errors = [];
let failed = 0;
function out(check, bad, detail) { if (bad.length) failed++; console.log(JSON.stringify({ check, ok: !bad.length, detail: bad.length ? bad : detail })); }

async function open(browser, opts) {
  const ctx = await browser.newContext(opts), page = await ctx.newPage();
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(BASE + "/ui/prototype/live.html");
  await page.evaluate(() => {
    document.querySelectorAll(".main > *").forEach((s) => { s.style.display = "none"; });
    document.querySelector(".main").insertAdjacentHTML("beforeend", '<div id="host"></div>');
  });
  const cdp = await ctx.newCDPSession(page);
  page.touch = (type, x, y) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y }] });
  return page;
}
async function mount(page, how, q, opt) {
  await page.evaluate(([how, q, opt]) => {
    window.got = []; window.scrollTo(0, 0);
    window.ctl = window.Cards[how](document.querySelector("#host"), q, (v) => window.got.push(v), opt);
  }, [how, q, opt || { seed: "xs-test" }]);
}
const got = (page) => page.evaluate(() => window.got);
const value = (v) => ({ answer: v.answer, before_16: v.before_16 });
const settle = (page) => page.waitForTimeout(450);

// ---- touch: a swipe is held at `rest` before the finger lifts, so a screenshot can show it
async function swipe(page, dx, dy, o) {
  o = o || {};
  const b = await page.locator("#host .tc-text").boundingBox();
  const x = o.x != null ? o.x : Math.round(page.viewportSize().width / 2), y = b.y + b.height / 2, n = o.steps || 6;
  await page.touch("touchStart", x, y);
  for (let i = 1; i <= n; i++) await page.touch("touchMove", x + dx * i / n, y + dy * i / n);
  if (o.shot) { await page.waitForTimeout(80); await shot(page, o.shot); }
  await page.touch("touchEnd");
}
async function tap(page, sel) {
  await page.locator(sel).scrollIntoViewIfNeeded();
  const b = await page.locator(sel).boundingBox();
  await page.touch("touchStart", b.x + b.width / 2, b.y + b.height / 2); await page.touch("touchEnd");
}
async function shot(page, name) { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, name + ".png") }); }

// where choice i of the face on screen lies: {side, mark, marks} for a swipe
const whereIs = (page, i) => page.evaluate((i) => {
  const b = document.querySelector('#host [data-i="' + i + '"]'), w = document.querySelector("#host .tc").offsetWidth;
  if (b.classList.contains("crown")) return { side: "up", w };
  if (b.classList.contains("half")) return { side: b.classList.contains("left") ? "left" : "right", mark: 0, marks: 1, w };
  const col = b.parentNode;
  return { side: col.classList.contains("left") ? "left" : "right", mark: [].indexOf.call(col.children, b), marks: col.children.length, w };
}, i);
async function swipeTo(page, i, o) {
  const p = await whereIs(page, i);
  if (p.side === "up") return swipe(page, 0, -0.26 * p.w, o);
  const d = (p.marks === 1 ? 0.26 : [0.22, 0.38][p.mark]) * p.w;
  return swipe(page, p.side === "left" ? -d : d, 0, o);
}
const byLabel = (page, label) => page.evaluate((l) => +[].find.call(document.querySelectorAll("#host [data-i]"), (b) => b.querySelector("span").textContent === l).getAttribute("data-i"), label);

// answer option n of the question on its card, by touch or by keys
async function onCard(page, q, face, n, partB, act) {
  const o = q.response.options[n];
  if (face === "turning") {
    const now = n < 2, young = n === 0 || n === 2;
    await act(page, now ? 1 : 0); await settle(page);
    await act(page, young ? 1 : 0);
  } else if (face === "seal") {
    if (o.value === q.prefill) await act(page, 1);
    else { await act(page, 0); await settle(page); await act(page, await byLabel(page, o.label)); }
  } else if (face === "halves") await act(page, await byLabel(page, o.label));
  else await act(page, n);
  if (partB != null) { await settle(page); await act(page, partB === "Yes" ? 1 : 0); }
}
async function touchAct(page, i) {
  const f = await page.getAttribute("#host .tc", "data-face");
  if (f === "dial" || f === "ladder") return tap(page, '#host [data-i="' + i + '"]');
  return swipeTo(page, i);
}
async function keyAct(page, i) {  // arrows only, then Enter, starting from the question
  await page.evaluate(() => { if (!document.querySelector("#host .tc").contains(document.activeElement)) window.ctl.focus(); });
  for (let k = 0; k < 14; k++) {
    const at = await page.evaluate(() => { const b = document.querySelector('#host [aria-checked="true"]'); return b ? +b.getAttribute("data-i") : null; });
    if (at === i) return page.keyboard.press("Enter");
    const p = await page.evaluate(() => !!document.querySelector("#host .left"));
    const side = p && (await whereIs(page, i)).side, left = side === "left";
    if (side === "up") { await page.keyboard.press("ArrowUp"); continue; }
    await page.keyboard.press(at == null ? (left ? "ArrowLeft" : "ArrowRight") : at < i ? "ArrowRight" : "ArrowLeft");
  }
  throw new Error("the keys never reached choice " + i);
}
async function onPlain(page, q, n, partB) {
  await mount(page, "mountPlain", q);
  await tap(page, '#host [data-group="main"] [role="radio"] >> nth=' + n);
  if (partB != null) { await tap(page, '#host [data-group="b"] [role="radio"] >> nth=' + (partB === "Yes" ? 0 : 1)); await tap(page, "#host .tp-keep"); }
  return (await got(page))[0];
}

(async () => {
  const browser = await chromium.launch();
  const first = await open(browser, phone(360, 740));
  const faces = {}, parts = [];
  const broke = (e) => { failed++; console.error(e); };  // the other checks still report
  const part = (fn, opts) => parts.push((async () => { const p = await open(browser, opts || phone(360, 740)); await fn(p); await p.context().close(); })().catch(broke));
  for (const x of QUESTIONS) x.row = await first.evaluate((q) => window.Cards.faceOf(q), x.question), faces[x.format] = x.row.face;
  const carded = QUESTIONS.filter((x) => x.row.face !== "plain");
  const swiped = carded.filter((x) => ["halves", "pole", "turning", "seal"].includes(x.row.face));

  // the table names every format by the definitions' own name for it
  out("face_table", QUESTIONS.filter((x) => x.row.format !== (x.row.face === "plain" && !x.row.format ? null : x.format)).map((x) => [x.format, x.row]), faces);

  // (1) card and plain list save the same value, for every choice of every format, by touch and by keys
  const same = [], keys = [], saved = [], queue = carded.slice();
  const answers = async (page) => { for (let x; (x = queue.shift());) {
    const { format, question: q, row } = x;
    for (let n = 0; n < q.response.options.length; n++) {
      for (const partB of q.part_b ? ["Yes", "No"] : [null]) {
        const plain = value(await onPlain(page, q, n, partB) || {});
        for (const [act, list] of [[touchAct, same], [keyAct, keys]]) {
          await mount(page, "mount", q);
          await onCard(page, q, row.face, n, partB, act);
          const g = await got(page);
          if (g.length !== 1 || JSON.stringify(value(g[0])) !== JSON.stringify(plain) || plain.answer !== q.response.options[n].value || !(g[0].ms >= 0) || g[0].changes !== 0) list.push({ format, n, partB, plain, card: g });
        }
        saved.push({ format, answer: plain.answer, before_16: plain.before_16 });
      }
    }
  } };
  parts.push(Promise.all([1, 2].map(async () => { const p = await open(browser, phone(360, 740)); await answers(p); await p.context().close(); })).then(() => {
    out("same_value", same, saved);
    out("keyboard", keys, { answers: saved.length });
  }).catch(broke));

  part(async (page) => {
  // formats that are typed or not dealt mount the plain control through the same call
  const typed = [];
  for (const { format, question: q } of QUESTIONS.filter((x) => x.row.face === "plain")) {
    await mount(page, "mount", q);
    if (await page.locator("#host #ans").count()) {
      const t = q.response.type, v = t === "date" ? "2001-02-03" : t === "integer" || t === "number" ? "7" : "words";
      await page.fill("#host #ans", v); await tap(page, "#host .tp-keep");
      const g = await got(page);
      if (g.length !== 1 || g[0].answer !== (t === "integer" || t === "number" ? 7 : v)) typed.push({ format, g });
    } else {
      await tap(page, '#host [role="radio"] >> nth=1');
      const g = await got(page);
      if (g.length !== 1 || g[0].answer !== q.response.options[1].value) typed.push({ format, g });
    }
  }
  out("plain_formats", typed);
  });

  const dial = carded.find((x) => x.row.face === "dial").question, pole = carded.find((x) => x.format === "agree5").question;
  const ab = carded.find((x) => x.row.face === "halves").question;
  const middle = async (page, i) => { const b = await page.locator('#host [data-i="' + i + '"]').boundingBox(); return [b.x + b.width / 2, b.y + b.height / 2]; };

  part(async (page) => {
  // (2) letting go before the first mark saves nothing, however fast the finger was; the card comes back and still answers
  const early = [];
  for (const { format, question: q } of swiped) {
    await mount(page, "mount", q);
    for (const [dx, dy, steps] of [[40, 0, 1], [-40, 0, 1], [40, 0, 8], [0, -50, 2], [-150, 0, 0]]) {
      if (steps) await swipe(page, dx, dy, { steps });
      else {  // out past the marks and back again
        const b = await page.locator("#host .tc-text").boundingBox();
        await page.touch("touchStart", 200, b.y + 10); await page.touch("touchMove", 60, b.y + 10); await page.touch("touchMove", 195, b.y + 10); await page.touch("touchEnd");
      }
      await settle(page);
      const left = await page.evaluate(() => { const c = document.querySelector("#host .tc"); return { n: window.got.length, dx: c.style.getPropertyValue("--dx"), lit: c.classList.contains("lit"), front: !c.hasAttribute("data-turned") }; });
      if (left.n || left.dx !== "0px" || left.lit || !left.front) early.push({ format, dx, dy, left });
    }
  }
  await mount(page, "mount", dial);
  const a = await page.locator("#host .tc-arc").boundingBox();
  await page.touch("touchStart", a.x + a.width / 2, a.y + a.height * 0.14); await page.touch("touchMove", a.x + a.width / 2, a.y + a.height * 0.86); await page.touch("touchEnd");
  if ((await got(page)).length) early.push("the dial saved after the finger left the arc");
  out("early_release", early);
  });

  part(async (page) => {
  // a slide along the dial saves the point under the finger; a change of mind is counted
  const ways = [];
  await mount(page, "mount", dial);
  const a = await page.locator("#host .tc-arc").boundingBox();
  await page.touch("touchStart", a.x + a.width * 0.08, a.y + a.height * 0.8);
  for (let d = 180; d >= 60; d -= 15) await page.touch("touchMove", a.x + a.width * (0.5 + 0.42 * Math.cos(d * Math.PI / 180)), a.y + a.width * (0.5 - 0.42 * Math.sin(d * Math.PI / 180)));
  await page.waitForTimeout(80);
  const lit = await page.textContent('#host [aria-checked="true"] span');
  await page.touch("touchEnd");
  let g = await got(page);
  if (g.length !== 1 || String(g[0].answer) !== lit) ways.push({ dial: g, lit });
  await mount(page, "mount", pole);
  await swipe(page, 60, 0); await swipe(page, 40, 0); await swipe(page, -70, 0);
  g = await got(page);
  if (g.length !== 0 && g.length !== 1) ways.push({ g });
  await mount(page, "mount", pole);
  const t = await page.locator("#host .tc-text").boundingBox();
  await page.touch("touchStart", 180, t.y + 10); for (const x of [200, 250, 190, 110]) await page.touch("touchMove", x, t.y + 10);
  await page.touch("touchEnd");
  g = await got(page);
  if (g.length !== 1 || g[0].answer !== 2 || g[0].changes !== 1) ways.push({ turned_round: g });
  await mount(page, "mount", pole, { current: { answer: 4 } });
  if ((await page.textContent("#host .tc-said")) !== "Agree") ways.push("the stored answer is not lit");
  await swipe(page, 0, -100);
  g = await got(page);
  if (g.length !== 1 || g[0].answer !== 3) ways.push({ revised: g });
  // the back of a turning card turns back
  const raads = carded.find((x) => x.row.face === "turning").question;
  await mount(page, "mount", raads);
  await swipeTo(page, 1); await settle(page); await tap(page, "#host .tc-back"); await settle(page);
  await swipeTo(page, 0); await settle(page); await swipeTo(page, 0);
  g = await got(page);
  if (g.length !== 1 || g[0].answer !== "never" || g[0].changes !== 1) ways.push({ turned_back: g });
  // the sides of the halves are fixed by the session and the item
  const sides = {};
  for (const seed of ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s1"]) {
    await mount(page, "mount", ab, { seed });
    const l = await page.textContent("#host .half.left span");
    if (sides[seed] && sides[seed] !== l) ways.push("the sides moved for one seed");
    sides[seed] = l;
  }
  if (new Set(Object.values(sides)).size !== 2) ways.push("the sides are not seeded");
  // the table alone changes a face: every option of any scale can be a ladder, "I don't know" included
  const setFace = (format, face) => page.evaluate(([format, face]) => { window.Cards.FACES.find((f) => f.format === format).face = face; }, [format, face]);
  for (const [format, last] of [["presentation7", "unknown"], ["raadsr4", "never"], ["agree5", 5]]) {
    const x = QUESTIONS.find((x) => x.format === format);
    await setFace(format, "ladder"); await mount(page, "mount", x.question);
    await tap(page, "#host .rung >> nth=-1");
    g = await got(page);
    if (g.length !== 1 || g[0].answer !== last) ways.push({ as_ladder: format, g });
    await setFace(format, x.row.face);
  }
  // the tap after a swipe is heard: the browser must not take the swipe for a fling and swallow it
  let lost = 0;
  for (let i = 0; i < 12; i++) {
    await mount(page, "mount", ab); await swipe(page, 130, 0, { steps: 2 }); await settle(page);
    await mount(page, "mount", ab); await tap(page, "#host .half.left");
    if ((await got(page)).length !== 1) lost++;
  }
  if (lost) ways.push({ taps_lost_after_a_swipe: lost });
  out("ways_of_answering", ways);
  });

  part(async (page) => {
  // (3) a swipe that starts within 24 px of a screen edge belongs to the system
  const edge = [];
  for (const { format, question: q } of swiped) for (const [x, dx] of [[20, 200], [341, -200]]) {
    await mount(page, "mount", q);
    await swipe(page, dx, 0, { x }); await settle(page);
    if ((await got(page)).length || await page.locator("#host .tc[data-turned]").count()) edge.push({ format, x });
    await swipe(page, dx, 0, { x: x + Math.sign(dx) * 8 });
    if (!(await got(page)).length && !(await page.locator("#host .tc[data-turned]").count())) edge.push({ format, x, note: "a swipe from inside the margin was ignored too" });
  }
  out("edge_swipe", edge);
  });

  // (4) with reduced motion the cards do not spin or fly, and still save
  part(async (calm) => {
  const still = [];
  await mount(calm, "mount", pole);
  await swipeTo(calm, 3); await settle(calm);
  const end = await calm.evaluate(() => getComputedStyle(document.querySelector("#host .tc")).transform);
  if (end !== "none" || (await got(calm)).length !== 1) still.push({ end });
  out("reduced_motion", still);
  }, phone(360, 740, { reducedMotion: "reduce" }));

  // the instruction card takes the hand's shape (daily-loop-api.md 4.2), which has no response
  part(async (page) => {
    const bad = [];
    for (const block_title of [null, "The block's own title"]) {
      const text = await page.evaluate((c) => { window.begun = 0; window.Cards.mountInstruction(document.querySelector("#host"), c, () => window.begun++); return document.querySelector("#host").innerText; },
        { kind: "instruction", exam: "soir", exam_title: "SOI-R", block: "main", block_title, instructions: "Please respond honestly to the following statements." });
      await tap(page, "#host .tc-begin");
      if (!text.includes(block_title || "SOI-R") || !text.includes("Please respond honestly") || await page.evaluate(() => window.begun) !== 1) bad.push(text);
    }
    out("contract_instruction", bad);
  });

  // every choice is readable, chosen or not, in both themes: 4.5 to 1 against every colour of its background
  part(async (page) => {
    const bad = [], least = {};
    for (const theme of ["light", "dark"]) {
      await page.evaluate((t) => { document.documentElement.dataset.theme = t; }, theme);
      for (const { format, question: q, row } of carded) {
        const marks = await (async () => { await mount(page, "mount", q); return page.locator("#host [data-i]").count(); })();
        for (let i = 0; i < marks; i++) {
          await page.evaluate((i) => document.querySelectorAll("#host [data-i]").forEach((b) => b.setAttribute("aria-checked", String(+b.dataset.i === i))), i);
          const low = await page.evaluate(() => {
            const lum = (c) => c.slice(0, 3).map((v) => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((a, v, i) => a + v * [.2126, .7152, .0722][i], 0);
            const colours = (s) => (s.match(/rgba?\([^)]+\)/g) || []).map((c) => c.match(/[\d.]+/g).map(Number)).filter((c) => c[3] !== 0);
            return [].map.call(document.querySelectorAll("#host [data-i]"), (b) => {
              const words = b.querySelector("span"), box = b.classList.contains("pip") ? words : b, s = getComputedStyle(box);
              const back = colours(s.backgroundImage).concat(colours(s.backgroundColor)), ink = lum(colours(getComputedStyle(words).color)[0]);
              return { choice: words.textContent, on: b.getAttribute("aria-checked"), side: b.className, ratio: back.length ? Math.min(...back.map((c) => { const l = lum(c); return (Math.max(l, ink) + .05) / (Math.min(l, ink) + .05); })) : 0 };
            }).sort((a, b) => a.ratio - b.ratio)[0];
          });
          least[theme + " " + row.face] = Math.min(least[theme + " " + row.face] || 99, +low.ratio.toFixed(1));
          if (low.ratio < 4.5) bad.push({ theme, format, low });
        }
      }
    }
    out("chosen_contrast", bad, least);
  });

  // a crowned card taller than the screen scrolls under the finger and saves nothing; where it fits, up is the midpoint
  part(async (page) => {
    const bad = [];
    for (const [w, h, text] of [[568, 320, "100%"], [740, 360, "100%"], [360, 740, "200%"]]) {
      await page.setViewportSize({ width: w, height: h });
      await page.evaluate((t) => { document.documentElement.style.fontSize = t; }, text);
      for (const from of [".tc-text", ".tc-pole"]) {
        await mount(page, "mount", pole);
        const b = await page.locator("#host " + from).boundingBox(), x = w / 2, y = Math.min(b.y + b.height / 2, h - 20);
        await page.touch("touchStart", x, y);
        for (let i = 1; i <= 10; i++) { await page.touch("touchMove", x, y - i * 14); await page.waitForTimeout(16); }
        await page.touch("touchEnd"); await settle(page);
        const s = await page.evaluate(() => ({ y: Math.round(window.scrollY), n: window.got.length, lit: document.querySelector("#host .tc").classList.contains("lit"), tall: document.querySelector("#host .tc").offsetHeight }));
        if (s.tall <= h - 60 || s.y < 60 || s.n || s.lit) bad.push({ w, h, from, s });
      }
      await tap(page, "#host .crown");
      if ((await got(page)).map((g) => g.answer).join() !== "3") bad.push({ w, h, crown_tap: await got(page) });
      await mount(page, "mount", pole); await swipe(page, 0.22 * await page.evaluate(() => document.querySelector("#host .tc").offsetWidth), 0);  // sideways still answers
      if ((await got(page)).map((g) => g.answer).join() !== "4") bad.push({ w, h, sideways: await got(page) });
    }
    await page.evaluate(() => { document.documentElement.style.fontSize = ""; });
    for (const [w, h] of [[360, 740], [360, 640], [320, 568]]) {
      await page.setViewportSize({ width: w, height: h });
      for (const { format, question: q } of carded.filter((x) => x.row.face === "pole" && x.question.response.options.length === 5)) {
        await mount(page, "mount", q); await swipe(page, 0, -100);
        if ((await got(page)).map((g) => g.answer).join() !== String(q.response.options[2].value) || await page.evaluate(() => window.scrollY)) bad.push({ w, h, format, up: await got(page) });
      }
    }
    out("tall_card", bad);
  });

  // a digit key picks the number a numbered scale shows, and the option whose hint it is on a list
  part(async (page) => {
    const bad = [];
    const press = (format, key) => page.evaluate(([q, key]) => {
      let v = null;
      const c = window.Controls.render(document.querySelector("#host"), q, {}, { pick: (x) => { v = x; }, change: () => {}, enter: () => {} });
      return [c.pickKey(key), v];
    }, [QUESTIONS.find((x) => x.format === format).question, key]);
    for (const [format, key, want] of [["aacs11", "5", 5], ["aacs11", "0", 0], ["polarity7", "3", 3], ["polarity7", "0", null], ["polarity7", "8", null], ["agree9", "3", 3], ["presentation7", "7", 7],
      ["freq5_2y", "1", 0], ["freq5_2y", "5", 4], ["freq5_2y", "0", null], ["freq5_2y", "6", null], ["soir_count9", "1", 1]]) {
      const r = await press(format, key);
      if (r[1] !== want || r[0] !== (want != null)) bad.push({ format, key, want, r });
    }
    // and in the live runner, by the real keyboard, to the server
    const call = async (method, path, body, token) => (await fetch(BASE + path, { method, headers: Object.assign({ "Content-Type": "application/json" }, token && { Authorization: "Bearer " + token }), body: body && JSON.stringify(body) })).json();
    const me = await call("POST", "/api/auth/dev", { subject: "cards-keys" }), sid = (await call("POST", "/api/exam-sessions", { exams: ["aacs"] }, me.token)).session_id;
    await page.evaluate(([t, a]) => { localStorage.setItem("mc-live-token", t); localStorage.setItem("mc-live-me", JSON.stringify(a)); }, [me.token, me.account]);
    await page.goto(BASE + "/ui/prototype/live.html#/run/" + sid); await page.reload();
    for (const [n, key] of [[1, "5"], [2, "0"]]) {
      await page.waitForFunction((n) => (document.querySelector("#runCap") || {}).textContent?.includes("Question " + n + " of"), n, { timeout: 15000 });
      await settle(page); await page.keyboard.press(key);
    }
    let stored;
    for (let i = 0; i < 50; i++) {
      stored = (await call("GET", "/api/exam-sessions/" + sid + "/script", null, me.token)).items.slice(0, 2).map((x) => x.state && x.state.answer);
      if (stored[1] != null) break;
      await page.waitForTimeout(100);
    }
    if (JSON.stringify(stored) !== "[5,0]") bad.push({ stored });
    out("number_keys", bad);
  }, { viewport: { width: 1280, height: 800 } });

  // the question comes before its choices for a screen reader; no dead strip at the foot; the dial's words are clear of its needle
  part(async (page) => {
    const bad = [];
    for (const { format, question: q } of carded) {
      await mount(page, "mount", q);
      const r = await page.evaluate(() => {
        const box = (s) => document.querySelector("#host " + s).getBoundingClientRect(), p = document.querySelector("#host .tc-page"), em = document.querySelector("#host .tc-dial em");
        const shown = [].filter.call(p.children, (e) => !e.matches(".sr-only")), order = [].map.call(p.querySelectorAll("h2, [data-i]"), (e) => e.tagName);
        return { first: order[0], strip: Math.round(p.getBoundingClientRect().bottom - Math.max(...shown.map((e) => e.getBoundingClientRect().bottom))),
          crownAbove: !document.querySelector("#host .crown") || box(".crown").bottom <= box("h2").top, wordsClear: !em || em.getBoundingClientRect().bottom <= box(".tc-arc").top,
          number: (document.querySelector("#host .tc-no") || {}).textContent };
      });
      if (r.first !== "H2" || r.strip > 20 || !r.crownAbove || !r.wordsClear || r.number !== ["", "I", "II", "III", "IV", "V", "VI", "VII"][q.position]) bad.push({ format, r });
    }
    out("layout", bad);
  });

  // each block of the definitions has its own colours and its own emblem, the same every time
  part(async (page) => {
    const bad = [], suits = {};
    for (const q of BLOCKS) {
      const look = async () => { await mount(page, "mount", q); return page.evaluate(() => { const c = document.querySelector("#host .tc"); return c && { colours: ["top", "mid", "low", "land"].map((k) => c.style.getPropertyValue("--suit-" + k)), mark: c.querySelector(".tc-mark").toDataURL() }; }); };
      const a = await look();
      if (!a) continue;  // a typed block shows no card
      if (JSON.stringify(a) !== JSON.stringify(await look())) bad.push(q.block + " changes");
      suits[q.exam + "/" + q.block] = a;
    }
    const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.substr(i, 2), 16)), names = Object.keys(suits);
    names.forEach((a, i) => names.slice(i + 1).forEach((b) => {
      const far = suits[a].colours.reduce((s, c, k) => s + Math.hypot(...rgb(c).map((v, j) => v - rgb(suits[b].colours[k])[j])), 0) / 4;
      if (far < 30) bad.push([a, b, "colours too near", far]);
      if (suits[a].mark === suits[b].mark) bad.push([a, b, "one emblem"]);
    }));
    if (names.length < 18) bad.push("only " + names.length + " blocks have a card");
    out("suits", bad, names);
  });

  // (5) nothing scrolls sideways or is cut off, at rest and in a drag
  const wide = [];
  parts.push(Promise.all([[360, 740], [360, 640], [320, 568]].map(async ([w, h]) => {
    const p = await open(browser, phone(w, h));
    const at = w + (h === 640 ? "x640" : "");
    const fits = async (what) => {
      const r = await p.evaluate(() => {
        const W = window.innerWidth, bad = [];
        if (W !== screen.width || document.documentElement.scrollWidth > W || document.body.scrollWidth > W) bad.push("page " + document.documentElement.scrollWidth + "/" + W);
        window.scrollTo(50, 0); if (window.scrollX) bad.push("scrolls to " + window.scrollX); window.scrollTo(0, 0);
        document.querySelectorAll("#host .tc-page, #host .tc button, #host .tc h2, #host .tc p:not(.sr-only), #host .tc-ends span, #host .tc-dial em").forEach((e) => {
          if (e.scrollWidth > e.clientWidth + 1 || (e.matches(".tc-page, button") && e.scrollHeight > e.clientHeight + 2)) bad.push("cut: " + (e.className || e.tagName) + " " + e.textContent.slice(0, 40));
          if (parseFloat(getComputedStyle(e).fontSize) < 14) bad.push("small text: " + e.className);
        });
        const said = document.querySelector("#host .tc-said:not(:empty)"), s = said && said.getBoundingClientRect();
        if (s && (s.left < 0 || s.right > W || s.top < document.querySelector(".topbar").getBoundingClientRect().bottom - 1)) bad.push("the label is off the screen");
        // a card with a crown is swiped up only when all its choices are on the screen: on a phone held upright they are
        const crowned = document.querySelector("#host .has-crown .tc-pole");
        if (crowned && crowned.getBoundingClientRect().bottom > window.innerHeight) bad.push("a crowned card runs " + Math.round(crowned.getBoundingClientRect().bottom - window.innerHeight) + " px past the screen");
        const opts = [].map.call(document.querySelectorAll("#host .tc:not([data-face=dial]) .tc-opt"), (e) => e.getBoundingClientRect());
        if (Math.abs(+getComputedStyle(document.querySelector("#host .tc") || document.body).getPropertyValue("--pull")) === 0)
          opts.forEach((a, i) => opts.slice(i + 1).forEach((b) => { if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1) bad.push("choices overlap"); }));
        document.querySelectorAll("#host .tc button").forEach((e) => { const r = e.getBoundingClientRect(); if (r.width < 30 || r.height < 34) bad.push("small target " + e.className + " " + r.width + "x" + r.height); });
        return bad;
      });
      if (r.length) wide.push({ at, what, r });
    };
    for (const { format, question: q, row } of QUESTIONS) {
      await mount(p, "mount", q); await fits(format); await shot(p, at + "-" + format);
      if (["halves", "pole", "turning", "seal"].includes(row.face)) {
        const b = await p.locator("#host .tc-text").boundingBox();
        await p.touch("touchStart", w / 2, b.y + b.height / 2); await p.touch("touchMove", w / 2 + 40, b.y + b.height / 2); await p.touch("touchMove", w - 30, b.y + b.height / 2);
        await p.waitForTimeout(60); await fits(format + " in a drag"); await shot(p, at + "-" + format + "-drag"); await p.touch("touchEnd"); await settle(p);
        if (row.face === "turning" || q.part_b) { await fits(format + " back"); await shot(p, at + "-" + format + (q.part_b ? "-part_b" : "") + "-back"); }
      } else if (row.face !== "plain") {
        await p.evaluate(() => window.ctl.focus()); await p.keyboard.press("ArrowRight"); await p.keyboard.press("ArrowRight"); await p.waitForTimeout(250);
        await fits(format + " lit"); await shot(p, at + "-" + format + "-lit");
      }
      await p.evaluate((q) => { window.begun = 0; window.Cards.mountInstruction(document.querySelector("#host"), q, () => window.begun++); }, q);
      await fits(format + " instruction"); if (q.instructions) await shot(p, at + "-" + format + "-instruction");
      await p.evaluate(() => window.scrollTo(0, 9999)); await tap(p, "#host .tc-begin");
      if (await p.evaluate(() => window.begun) !== 1) wide.push({ at, what: format, r: "the instruction card did not begin" });
    }
    await p.context().close();
  })).then(() => out("fits", wide)).catch(broke));
  await Promise.all(parts);
  out("no_page_errors", errors);
  await browser.close();
  process.exit(failed ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
