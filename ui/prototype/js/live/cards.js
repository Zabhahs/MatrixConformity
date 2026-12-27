/* MatrixConformity, live mode: the card faces of the hand (docs/audit/loop-council/retention-designer.md §2.1-2.2).
   A question goes in as the server's Runner.present returns it; the answer comes out in the form the answer
   routes take. Dealing, Back and Forward, and sending the answer belong to the hand, not to this file.

   Cards.mount(container, question, onSaved, opt)       the face the table below names for the question's format
   Cards.mountPlain(container, question, onSaved, opt)  the same question as a plain list or field
   Cards.mountInstruction(container, question, onBegin) the card that opens a block
     onSaved({answer, before_16?, ms, changes}) is called once, at the moment of release.
     ms: time on the card. changes: how many times the person turned round before letting go.
     opt.seed: the session id, which with the item fixes the sides of a two-halved card.
     opt.current: {answer, before_16}, the stored answer, shown lit.
   Each returns {focus()}. The container is the caller's to clear. */
window.Cards = (function () {
  "use strict";

  // ==== The face table: which face each response format shows. To change a format's face, change `face`. ====
  // faces: halves, pole (a swipe; with an odd number of points the midpoint is the crown, swiped up), turning,
  // dial, ladder (a tap on any labelled scale), seal, plain (the ordinary list or field).
  // A question belongs to the first row whose type, number of options, first label and prefill all fit; none: plain.
  var FACES = [
    { format: "pasq_ab",      type: "forced_choice",                                        face: "halves" },
    { format: "qcae4",        type: "likert", n: 4, first: "Strongly disagree",             face: "pole" },
    { format: "paibor4",      type: "likert", n: 4, first: "False, Not at all true",        face: "pole" },
    { format: "agree5",       type: "likert", n: 5, first: "Strongly disagree",             face: "pole" },
    { format: "freq5_2y",     type: "likert", n: 5, first: "Never",                         face: "pole" },
    { format: "freq5",        type: "likert", n: 5, first: "never",                         face: "pole" },
    { format: "stage5",       type: "likert", n: 5, first: "not at all true of me",         face: "pole" },
    { format: "raadsr4",      type: "choice", n: 4, first: "True now and when I was young", face: "turning" },
    { format: "presentation7", type: "likert", n: 7, first: "very masculine", unknown: true, face: "plain" },
    { format: "polarity7",    type: "likert", n: 7, first: "very masculine",                face: "dial" },
    { format: "aacs11",       type: "likert", n: 11, first: "extremely masculine",          face: "dial" },
    { format: "agree9",       type: "likert", n: 9, first: "strongly disagree",             face: "ladder" },
    { format: "freq9",        type: "likert", n: 9, first: "never",                         face: "ladder" },
    { format: "soir_count9",  type: "count_bands", n: 9,                                    face: "ladder" },
    { format: "soir_count5",  type: "count_bands", n: 5,                                    face: "ladder" },
    { format: "prefill",      type: "choice", n: 2, prefill: true,                          face: "seal" }
  ];
  function rowOf(q) {
    var r = q.response, o = r.options || [];
    return FACES.filter(function (f) {
      return f.type === r.type && (!f.n || f.n === o.length) && (!f.first || f.first === o[0].label) &&
        (!f.unknown || r.allow_unknown) && (!f.prefill || q.prefill != null);
    })[0] || { format: null, face: "plain" };
  }

  var EDGE = 24;      // px from a screen edge where a swipe is the system's, not the card's
  var SLOP = 8;       // px a finger may wander and still be a tap
  var esc = window.Controls.esc, uid = 0;

  // ---- the art: a small land and its light, drawn at low resolution and enlarged without smoothing ----
  // Seeded by the block (its colours, the suit) and the item (its shape); it says nothing about the answer.
  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822519); return (h ^ h >>> 13) >>> 0; }
  function dice(seed) { var a = hash(seed); return function () { a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  var SUITS = [  // sky from top to horizon, light, ridges from far to near
    [["#0f78b8", "#43b5ec", "#bae5fb"], "#fff3c4", ["#5fb7c9", "#3b8a1e", "#2d6a17"]],
    [["#08696a", "#12b2ad", "#b4f3ee"], "#ffffff", ["#5aa6c4", "#0b78b2", "#0a405f"]],
    [["#075b88", "#4aa9b8", "#ffe9ad"], "#ffc94a", ["#7fb08a", "#4d8a3a", "#2b5d2a"]],
    [["#0a405f", "#1797d6", "#d4f5b4"], "#fff3c4", ["#36a49d", "#0b7875", "#0a4a55"]]
  ];
  var YOUNG = [["#5b4a86", "#d9798a", "#ffd9a0"], "#ffe27a", ["#a7688f", "#6b4a80", "#3a2f5c"]];  // the same land at first light
  function poly(g, fill, pts) { g.fillStyle = fill; g.beginPath(); pts.forEach(function (p) { g.lineTo(p[0], p[1]); }); g.closePath(); g.fill(); }
  function shade(hex, k) { return "rgb(" + [1, 3, 5].map(function (i) { return Math.min(255, Math.round(parseInt(hex.substr(i, 2), 16) * k)); }).join(",") + ")"; }
  function disc(g, x, y, r, n, fill, turn) { for (var i = 0; i < n; i++) { var a = turn + i / n * 6.2832, b = turn + (i + 1) / n * 6.2832; poly(g, shade(fill, i % 2 ? .93 : 1), [[x, y], [x + r * Math.cos(a), y + r * Math.sin(a)], [x + r * Math.cos(b), y + r * Math.sin(b)]]); } }
  function suitOf(q) { return SUITS[hash(q.exam + "/" + q.block) % SUITS.length]; }
  function paintLand(c, q, young) {
    var g = c.getContext("2d"), W = c.width = 128, H = c.height = 48, d = dice(q.exam + "." + q.item), pal = young ? YOUNG : suitOf(q);
    pal[0].forEach(function (col, i) { g.fillStyle = col; g.fillRect(0, i * 12, W, H); });
    for (var y = 0; y < 36; y++) for (var x = y % 2; x < W; x += 2) if (y % 12 > 8 && y < 24) { g.fillStyle = pal[0][(y / 12 | 0) + 1]; g.fillRect(x, y, 1, 1); }  // ordered dither between the bands
    var lx = 24 + d() * 80; disc(g, lx, 17, 13, 9, shade(pal[0][2], 1), 0); disc(g, lx, 17, 8, 7, pal[1], .4);
    pal[2].forEach(function (col, k) {
      var base = 27 + k * 6, amp = 13 - k * 3, px = -6, py = base - d() * amp;
      while (px < W) {
        var nx = px + 9 + d() * 13, ny = base - d() * amp;
        poly(g, shade(col, 1.12), [[px, H], [px, py], [nx, ny]]);
        poly(g, shade(col, .9), [[px, H], [nx, ny], [nx, H]]);
        px = nx; py = ny;
      }
    });
  }
  function paintSigil(c, q) {  // the block's emblem: a cut star, its points and cut set by the block
    var g = c.getContext("2d"), S = c.width = c.height = 72, d = dice(q.exam + "/" + q.block), n = 5 + Math.floor(d() * 5), inner = 11 + d() * 8, pal = suitOf(q), m = S / 2;
    function at(r, a) { return [m + r * Math.sin(a), m - r * Math.cos(a)]; }
    disc(g, m, m, 35, 24, pal[0][2], 0); disc(g, m, m, 31, 24, pal[0][0], 0);
    for (var i = 0; i < n; i++) {
      var a = i / n * 6.2832, h = 3.1416 / n;
      poly(g, shade(pal[0][1], 1.15), [[m, m], at(28, a), at(inner, a + h)]);
      poly(g, shade(pal[2][1], .85), [[m, m], at(28, a), at(inner, a - h)]);
      poly(g, pal[1], [at(inner * .8, a), at(inner * .45, a + h), [m, m], at(inner * .45, a - h)]);
    }
  }

  // ---- the faces: each returns a step {text, art, choices, left, right, up, choose, html, ...} ----
  // choices are in the scale's own order (the arrow keys walk them); left / right name choices from the first mark outwards.
  function radio(cls, i, inner, name) {
    return '<button type="button" role="radio" aria-checked="false" tabindex="-1" class="tc-opt ' + cls + '" data-i="' + i + '"' + (name ? ' aria-label="' + esc(name) + '"' : "") + ">" + inner + "</button>";
  }
  function arrows(n, side) {  // one cut stone per mark to drag past
    var s = ""; for (var i = 0; i < n; i++) s += '<path d="M' + (i * 9) + ' 6l7-6v12z"/><path d="M' + (i * 9 + 7) + ' 0v12l-3-6z" opacity=".55"/>';
    return '<svg class="tc-ar ' + side + '" viewBox="0 0 ' + (n * 9) + ' 12" style="width:' + n * 14 + 'px" aria-hidden="true">' + s + "</svg>";
  }
  function name(o) { return o.label != null && o.label !== "" ? o.label : String(o.value); }
  function indexOfValue(o, v) { for (var i = 0; i < o.length; i++) if (v != null && String(o[i].value) === String(v)) return i; return null; }
  function timeLine(r) {
    var s = r.stem || "", t = r.time_frame || "";
    return s.toLowerCase().indexOf(t.toLowerCase()) >= 0 ? s : s ? s + " · " + t : t;
  }
  function halvesHtml(st) {
    return '<div class="tc-halves" role="radiogroup">' + [["left", st.left[0]], ["right", st.right[0]]].map(function (s) {
      return radio("half " + s[0], s[1], arrows(1, s[0]) + "<span>" + esc(name(st.choices[s[1]])) + "</span>");
    }).join("") + "</div>";
  }
  function twoWay(st, left, right) {  // a step with one choice on each side
    st.choices = [left, right]; st.left = [0]; st.right = [1]; st.html = halvesHtml; st.face = st.face || "halves";
    return st;
  }

  var MAKE = {
    halves: function (q, k) {
      var o = q.response.options, flip = k.seed != null && hash(k.seed + ":" + q.exam + "." + q.item) % 2;
      var st = twoWay({}, o[flip ? 1 : 0], o[flip ? 0 : 1]);
      st.cur = indexOfValue(st.choices, k.current.answer);
      st.choose = function (i) { return k.answer(st.choices[i].value); };
      return st;
    },
    pole: function (q, k) {
      var o = q.response.options, n = o.length, half = Math.floor(n / 2), st = { choices: o, left: [], right: [], up: n % 2 ? half : null };
      for (var i = 0; i < half; i++) { st.left.push(half - 1 - i); st.right.push(n - half + i); }
      st.face = "pole"; st.cur = indexOfValue(o, k.current.answer);
      st.choose = function (i) { return k.answer(o[i].value); };
      st.top = st.up == null ? "" : '<div class="tc-crown">' + radio("crown", st.up, '<svg viewBox="0 0 36 14" aria-hidden="true"><path d="M0 2l9 6 9-8 9 8 9-6-4 12H4z"/><path d="M18 0l9 8-9 6z" opacity=".5"/></svg><span>' + esc(name(o[st.up])) + "</span>") + "</div>";
      st.html = function () {
        function col(ids, side) { return '<div class="tc-col ' + side + '">' + ids.map(function (c, m) { return radio("stone", c, arrows(m + 1, side) + "<span>" + esc(name(o[c])) + "</span>"); }).join("") + "</div>"; }
        function notch(m, sign) { return '<i style="left:' + (50 + sign * markAt(m, half) * 125) + '%"></i>'; }
        return '<div class="tc-gauge" aria-hidden="true">' + st.left.map(function (c, m) { return notch(m, -1) + notch(m, 1); }).join("") + "<b></b></div>" +
          '<div class="tc-pole">' + col(st.left, "left") + col(st.right, "right") + "</div>";
      };
      return st;
    },
    turning: function (q, k) {  // the four answers are the four cells of two judgments: true now, true when young
      var o = q.response.options, cell = { now: ["now_and_young", "only_now"], then: ["only_young", "never"] };
      function pick(v) { return o[indexOfValue(o, v)]; }
      function was(row) { return cell[row].indexOf(k.current.answer) >= 0; }
      var front = twoWay({ face: "turning", ask: "Is this true of you now?" }, { label: "Not true of me now" }, { label: "True of me now" });
      front.cur = was("now") ? 1 : was("then") ? 0 : null;
      front.choose = function (i) {
        var row = i ? "now" : "then";
        var back = twoWay({ face: "turning", young: true, back: front, ask: "And when you were younger than 16?" }, pick(cell[row][1]), pick(cell[row][0]));
        back.cur = was(row) ? (cell[row][0] === k.current.answer ? 1 : 0) : null;
        back.choose = function (j) { return k.answer(back.choices[j].value); };
        return back;
      };
      return front;
    },
    dial: function (q, k) {
      var o = q.response.options, n = o.length, st = { face: "dial", choices: o, cur: indexOfValue(o, k.current.answer) }, mid = n % 2 ? o[(n - 1) / 2].label : null;
      st.angle = function (i) { return Math.PI * (1 - i / (n - 1)); };
      st.choose = function (i) { return k.answer(o[i].value); };
      st.html = function () {
        return '<div class="tc-dial"><div class="tc-arc' + (n > 7 ? " many" : "") + '" role="radiogroup">' +
          '<svg viewBox="0 0 100 58" aria-hidden="true"><path class="ring" d="M8 50A42 42 0 0 1 92 50"/><path class="ring in" d="M17 50A33 33 0 0 1 83 50"/><path class="needle" d="M50 47l-28 3 28 3 5-3z"/><path class="needle dark" d="M50 50H22l28 3 5-3z"/></svg>' +
          o.map(function (x, i) {
            var a = st.angle(i);
            return radio("pip", i, "<span>" + esc(x.value) + "</span>", x.value + (x.label ? ", " + x.label : " of " + o[n - 1].value))
              .replace("<button", '<button style="left:' + (50 + 42 * Math.cos(a)).toFixed(2) + "%;top:" + ((50 - 42 * Math.sin(a)) / 58 * 100).toFixed(2) + '%"');
          }).join("") + (mid ? '<em aria-hidden="true">' + esc(mid) + "</em>" : "") + "</div>" +
          '<div class="tc-ends" aria-hidden="true"><span>' + esc(o[0].label) + "</span><span>" + esc(o[n - 1].label) + "</span></div></div>";
      };
      return st;
    },
    ladder: function (q, k) {
      var o = q.response.options, bare = o.some(function (x) { return !x.label; }), end = o[o.length - 1].value;  // unlabelled points carry their number
      if (q.response.allow_unknown && indexOfValue(o, "unknown") == null) o = o.concat({ value: "unknown", label: "I don't know" });
      return { face: "ladder", choices: o, cur: indexOfValue(o, k.current.answer), choose: function (i) { return k.answer(o[i].value); },
        html: function () {
          return '<div class="tc-ladder" role="radiogroup">' + o.map(function (x, i) {
            return radio("rung", i, (bare && x.value !== "unknown" ? "<b>" + esc(x.value) + "</b>" : "") + "<span>" + esc(x.label) + "</span>", bare && x.value !== "unknown" ? x.value + (x.label ? ", " + x.label : " of " + end) : null);
          }).join("") + "</div>";
        } };
    },
    seal: function (q, k) {
      var o = q.response.options, held = k.current.answer != null ? k.current.answer : q.prefill;
      var st = twoWay({ face: "seal", ask: "It reads " + held + "." }, { label: "Choose again" }, { label: "Keep " + held });
      st.cur = k.current.answer != null ? 1 : null;
      st.top = '<div class="tc-seal" aria-hidden="true"><svg viewBox="0 0 100 100"><path d="M50 2l15 7 17 2 5 16 11 13-5 16 1 17-15 9-10 14-17-2-16 5-13-12-16-7-1-17L0 48l9-14 3-17 17-4z"/><path d="M50 2l15 7 17 2 5 16-37 23z" opacity=".75"/><path d="M36 99l-13-12-16-7-1-17 44-13z" opacity=".55"/><circle cx="50" cy="50" r="30"/></svg><b>' + esc(held) + "</b></div>";
      st.choose = function (i) {
        if (i) return k.answer(o[indexOfValue(o, held)].value);
        var two = twoWay({ back: st, ask: "Which is it?" }, o[0], o[1]);
        two.choose = function (j) { return k.answer(two.choices[j].value); };
        return two;
      };
      return st;
    }
  };

  // ---- turns: how many times the direction changed on the way to the answer (places along the scale, 0 = untouched) ----
  function turnCounter() {
    var at = 0, dir = 0, n = 0;
    return { to: function (p) { var d = Math.sign(p - at); if (d && dir && d !== dir) n++; if (d) dir = d; at = p; }, fresh: function () { at = dir = 0; }, add: function () { n++; }, count: function () { return n; } };
  }
  // where the marks of one side sit, as a share of the card's width
  function markAt(m, of) { return of === 1 ? 0.2 : 0.15 + 0.18 * m / (of - 1); }

  // ==== mounting a card ====
  function mount(container, q, onSaved, opt) {
    opt = opt || {};
    var row = rowOf(q);
    if (row.face === "plain") return mountPlain(container, q, onSaved, opt);
    var t0 = Date.now(), turns = turnCounter(), over = false, view;
    var k = { seed: opt.seed, current: opt.current || {}, answer: function (v) {
      if (!q.part_b) return save(v);
      var o = window.Controls.partBOptions(q.part_b), st = twoWay({ young: true, back: first, ask: window.Controls.partBText(q.part_b) }, o[1], o[0]);  // [yes, no]: yes to the right
      st.cur = indexOfValue(st.choices, k.current.before_16);
      st.choose = function (i) { return save(v, st.choices[i].value); };
      return st;
    } };
    function save(v, b16) {
      over = true;
      var out = { answer: v, ms: Date.now() - t0, changes: turns.count() };  // shortcut: counts time with the page hidden, use visibilitychange if that skews the comparison
      if (b16 != null) out.before_16 = b16;
      onSaved(out);
    }
    var first = MAKE[row.face](q, k);
    container.innerHTML = '<div class="tc-stage"></div>';
    var stage = container.firstChild;
    show(first);
    return { focus: function () { view.heading.focus({ preventScroll: true }); } };

    function show(st, turned) {
      var id = "tc" + (++uid), swipe = !!st.left, when = timeLine(q.response), lit = null, start = null, dragged = false, n = st.choices.length;
      stage.innerHTML = '<div class="tc-said" aria-hidden="true"></div><div class="tc" data-face="' + st.face + '"' + (turned ? " data-turned" : "") + (st.young ? " data-young" : "") + '><div class="tc-in"><div class="tc-page">' +
        (st.top || "") + '<canvas class="tc-art" aria-hidden="true"></canvas>' +
        (when ? '<p class="tc-time">' + esc(when) + "</p>" : "") +
        '<h2 class="tc-text' + (q.text.length > 110 ? " long" : "") + '" id="' + id + '" tabindex="-1">' + esc(q.text) + (st.ask ? ' <span class="tc-ask">' + esc(st.ask) + "</span>" : "") + "</h2>" + st.html(st) +
        '<p class="sr-only" id="' + id + 'k">Arrow keys choose, Enter keeps the answer.</p>' +
        (st.back ? '<button type="button" class="tc-back">Turn back</button>' : "") + "</div></div></div>";
      var said = stage.firstChild, card = said.nextSibling, arc = card.querySelector(".tc-arc"), radios = Array.prototype.slice.call(card.querySelectorAll("[data-i]"));
      var group = card.querySelector('[role="radiogroup"]') || card.querySelector(".tc-page");  // a pole's choices lie apart: the page groups them
      group.setAttribute("role", "radiogroup"); group.setAttribute("aria-labelledby", id); group.setAttribute("aria-describedby", id + "k");
      view = { heading: card.querySelector(".tc-text") };
      paintLand(card.querySelector("canvas"), q, st.young);
      if (st.up != null) card.classList.add("has-crown");
      turns.fresh();
      light(st.cur);

      function place(i) {  // the choice's place for the turn count
        if (i == null) return 0;
        if (!swipe) return i + 1;
        return st.left.indexOf(i) >= 0 ? -1 - st.left.indexOf(i) : 1 + st.right.indexOf(i);
      }
      function light(i) {
        lit = i;
        radios.forEach(function (b) { var on = +b.getAttribute("data-i") === i; b.setAttribute("aria-checked", String(on)); b.tabIndex = on ? 0 : -1; });
        if (i == null) card.querySelector('[data-i="' + (swipe ? st.left[st.left.length - 1] : 0) + '"]').tabIndex = 0;
        said.textContent = i == null ? "" : name(st.choices[i]);
        card.style.setProperty("--side", !swipe || i == null || i === st.up ? 0 : st.left.indexOf(i) >= 0 ? -1 : 1);
        if (arc && i != null) card.style.setProperty("--turn", (i / (n - 1) * 180) + "deg");
        card.classList.toggle("lit", i != null);
      }
      function choose(i) {
        if (over || !card.isConnected) return;
        light(i);
        var next = st.choose(i);
        if (next) { show(next, true); view.heading.focus({ preventScroll: true }); }
        else card.classList.add("gone", i === st.up ? "up" : !swipe ? "still" : st.left.indexOf(i) >= 0 ? "left" : "right");
      }
      function move(i) { if (i !== lit) { light(i); turns.to(place(i)); if (i != null && navigator.vibrate) navigator.vibrate(8); } }
      function shift(x, y) { card.style.setProperty("--dx", x + "px"); card.style.setProperty("--dy", y + "px"); card.style.setProperty("--pull", x / card.offsetWidth); }
      // the mark a finger at (x, y) from its start is past: the whole rule of the swipe; speed plays no part
      function past(x, y) {
        var w = card.offsetWidth, side = x < 0 ? st.left : st.right, at = null;
        if (st.up != null && -y > Math.abs(x)) return -y >= 0.2 * w ? st.up : null;
        side.forEach(function (c, m) { if (Math.abs(x) >= markAt(m, side.length) * w) at = c; });
        return at;
      }
      function pipAt(e) {  // the point of the dial under the finger, or none when it has left the arc
        var b = arc.getBoundingClientRect(), x = e.clientX - b.left - b.width / 2, y = b.height * 50 / 58 - (e.clientY - b.top), r = Math.hypot(x, y) / b.width;
        if (r < 0.24 || r > 0.6 || y < -30) return null;
        return Math.round((1 - Math.max(0, Math.min(Math.PI, Math.atan2(Math.max(y, 0), x))) / Math.PI) * (n - 1));
      }
      function follow(e) {
        if (arc) return move(pipAt(e));
        var x = e.clientX - start.x, y = e.clientY - start.y;
        move(past(x, y)); shift(x, st.up != null ? Math.max(-24, Math.min(0, y / 3)) : 0);
      }
      card.addEventListener("pointerdown", function (e) {
        if (over || !e.isPrimary || e.button) return;
        dragged = false;
        start = { x: e.clientX, y: e.clientY, id: e.pointerId, own: (swipe || (arc && arc.contains(e.target))) && e.clientX >= EDGE && e.clientX <= window.innerWidth - EDGE };
        if (arc && start.own) { dragged = true; card.setPointerCapture(e.pointerId); follow(e); }
      });
      card.addEventListener("pointermove", function (e) {
        if (!start || e.pointerId !== start.id) return;
        if (!dragged && Math.hypot(e.clientX - start.x, e.clientY - start.y) > SLOP) {
          dragged = true;
          if (start.own) { card.setPointerCapture(e.pointerId); card.classList.add("held"); light(null); }
        }
        if (dragged && start.own) follow(e);
      });
      // the browser must not read the same finger as a fling: it would swallow the next tap
      card.addEventListener("touchmove", function (e) { if (start && dragged && start.own && e.cancelable) e.preventDefault(); }, { passive: false });
      card.addEventListener("pointerup", function (e) { end(e, true); });
      card.addEventListener("pointercancel", function (e) { end(e, false); });
      function end(e, let_go) {
        if (!start || e.pointerId !== start.id) return;
        var own = dragged && start.own;
        if (own && let_go) follow(e);
        start = null; card.classList.remove("held");
        if (!own) return;
        if (let_go && lit != null) return choose(lit);
        shift(0, 0); turns.to(0); light(st.cur);  // let go before the first mark: back to where it was
      }
      card.addEventListener("click", function (e) {
        if (dragged && e.detail) return;  // the end of a drag is not also a tap (a screen reader's or key's click has detail 0)
        var b = e.target.closest("[data-i]");
        if (b) choose(+b.getAttribute("data-i"));
        else if (e.target.closest(".tc-back") && !over) { turns.add(); show(st.back, true); view.heading.focus({ preventScroll: true }); }
      });
      card.addEventListener("keydown", function (e) {
        if (e.ctrlKey || e.metaKey || e.altKey || over || e.target.closest(".tc-back")) return;
        dragged = false;
        var step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key], to;
        if (e.key === "Enter" || e.key === " ") {
          var b = e.target.closest("[data-i]");
          to = b ? +b.getAttribute("data-i") : lit;
          e.preventDefault(); e.stopPropagation();
          if (to != null && !e.repeat) choose(to);
          return;
        }
        if (!step || (swipe && e.key === "ArrowDown") || (swipe && e.key === "ArrowUp" && st.up == null)) return;
        e.preventDefault(); e.stopPropagation();
        if (swipe && e.key === "ArrowUp") to = st.up;
        else if (lit == null) to = swipe ? (step < 0 ? st.left[0] : st.right[0]) : (step < 0 ? n - 1 : 0);
        else to = Math.max(0, Math.min(n - 1, lit + step));
        move(to);
        card.querySelector('[data-i="' + to + '"]').focus({ preventScroll: true });
      });
    }
  }

  // ==== the plain form: the runner's own controls, saving through the same callback ====
  function mountPlain(container, q, onSaved, opt) {
    opt = opt || {};
    var id = "tp" + (++uid), t0 = Date.now(), turns = turnCounter(), over = false, ctl, when = timeLine(q.response), o = q.response.options || [];
    container.innerHTML = '<div class="glass run-card tp"><p class="run-instr" id="' + id + 'c">' + esc(when) + '</p><h2 class="stem" id="' + id + '" tabindex="-1">' + esc(q.text) + "</h2>" +
      '<div class="tp-ctl"></div><p class="small err run-err" id="' + id + 'e" role="alert"></p><button type="button" class="btn aqua tp-keep">Keep this answer</button></div>';
    var err = container.querySelector(".err");
    function keep() {
      var r = ctl.read();
      if (over) return;
      if (!r.ok) { err.textContent = r.msg || (ctl.kind === "input" ? "Give an answer." : "Choose an answer."); return; }
      over = true;
      var out = { answer: r.answer, ms: Date.now() - t0, changes: turns.count() };
      if (r.before_16 != null) out.before_16 = r.before_16;
      onSaved(out);
    }
    ctl = window.Controls.render(container.querySelector(".tp-ctl"), q, opt.current || {}, {
      pick: function (v, via) {
        if (v == null) return;
        turns.to(1 + (v === "unknown" && indexOfValue(o, v) == null ? o.length : indexOfValue(o, v)));
        if (ctl.kind !== "input" && !q.part_b && via !== "arrow") keep();
      },
      change: function () { err.textContent = ""; },
      enter: keep
    }, { ids: { q: id, cap: id + "c", err: id + "e" } });
    container.querySelector(".tp-keep").addEventListener("click", keep);
    return { focus: function () { container.querySelector(".stem").focus({ preventScroll: true }); } };
  }

  // ==== the card that opens a block: its emblem, its instructions, its time frame ====
  function mountInstruction(container, q, onBegin) {
    var id = "tc" + (++uid), say = q.instructions || "", tf = q.response.time_frame || "", when = !say ? timeLine(q.response) : say.indexOf(tf) < 0 ? tf : "";
    container.innerHTML = '<div class="tc-stage"><div class="tc" data-face="instruction"><div class="tc-in"><div class="tc-page">' +
      '<canvas class="tc-sigil" aria-hidden="true"></canvas><h2 class="tc-text" id="' + id + '" tabindex="-1">' + esc(q.block_title || q.exam_title) + "</h2>" +
      (say ? '<p class="tc-say">' + esc(say) + "</p>" : "") + (when ? '<p class="tc-time">' + esc(when) + "</p>" : "") +
      '<button type="button" class="tc-begin" aria-describedby="' + id + '">Begin</button></div></div></div></div>';
    paintSigil(container.querySelector("canvas"), q);
    container.querySelector(".tc-begin").addEventListener("click", onBegin, { once: true });
    return { focus: function () { container.querySelector(".tc-text").focus({ preventScroll: true }); } };
  }

  return { mount: mount, mountPlain: mountPlain, mountInstruction: mountInstruction, faceOf: function (q) { var r = rowOf(q); return { format: r.format, face: r.face }; }, FACES: FACES, paintLand: paintLand, paintSigil: paintSigil };
})();
