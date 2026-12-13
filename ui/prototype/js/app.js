/* MatrixConformity prototype: routing, screens and interactions. Plain JS, no build step.
   Content comes from window.MC_DATA (js/data.js, generated from the repository by build_data.py). */
(function () {
  "use strict";
  var D = window.MC_DATA || {};
  var S = (D.samples || {}).sample_full || { modules: {} };
  var M = S.modules;
  // The sample as the outputs read it (build_data.py `gathered`): the gather's values, every take opened at
  // its passage (docs/design/essence.md section 9), and each namespace's earlier takes. A value the gather does
  // not carry is read from the stored take, as before.
  var G = (D.gathered || {}).sample_full || { values: {}, history: {} };
  var root = document.documentElement;

  // ------------------------------------------------------------------ helpers
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function val(k) {
    if (G.values && k in G.values && G.values[k] != null) return G.values[k];
    for (var m in M) { var v = M[m].values; if (v && k in v) return v[k]; } return undefined;
  }
  // every value of one namespace, the gather's over the stored take's
  function valsOf(m) {
    var out = {}, v = (M[m] || {}).values || {}, k;
    for (k in v) out[k] = v[k];
    for (k in (G.values || {})) if (k.indexOf(m + ".") === 0 && G.values[k] != null) out[k] = G.values[k];
    return out;
  }
  function fmt(x, n) { return typeof x === "number" ? x.toFixed(n == null ? 2 : n) : esc(x); }
  function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function day(s) { return new Date(s + "T00:00:00Z").getTime(); }
  function iso(t) { return new Date(t).toISOString().slice(0, 10); }
  function addDays(s, n) { return iso(day(s) + n * 864e5); }
  var toastTimer;
  function toast(msg) {
    var t = $("#toast"); t.textContent = msg; t.classList.add("show");
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { t.classList.remove("show"); }, 2600);
  }
  function download(name, data, type) {
    var a = document.createElement("a");
    a.href = typeof data === "string" && data.indexOf("data:") === 0 ? data : URL.createObjectURL(new Blob([data], { type: type || "text/plain" }));
    a.download = name; document.body.appendChild(a); a.click(); a.remove();
  }
  function tube(v, cls) { return '<span class="tube ' + (cls || "") + '" aria-hidden="true"><i style="--v:' + clamp(v * 100, 0, 100).toFixed(1) + '%"></i></span>'; }
  // the owner's decision: no numeric score reaches an end-user screen; magnitude is shown in form and words
  function word(v) { return v == null ? "" : v < .2 ? "faint" : v < .4 ? "light" : v < .6 ? "moderate" : v < .8 ? "strong" : "very strong"; }
  function clarityWord(f) { return f < .3 ? "faint" : f < .5 ? "forming" : f < .7 ? "clearing" : f < .85 ? "clear" : "sharp"; }
  function pips(v, cls) { var n = clamp(Math.round(v * 5), v > 0 ? 1 : 0, 5), h = '<span class="pips ' + (cls || "") + '" aria-hidden="true">'; for (var i = 0; i < 5; i++) h += "<i" + (i < n ? ' class="on"' : "") + "></i>"; return h + "</span>"; }
  function meter(label, v, cls) { return '<div class="b"><span>' + label + "</span>" + tube(v, "thin " + (cls || "")) + '<span class="v">' + word(v) + "</span></div>"; }
  function pasShape(f) { return String(f || "").replace(/^\d+\(?/, "").replace(/\)$/, ""); }
  function icon(id, size) { return '<svg width="' + (size || 18) + '" height="' + (size || 18) + '" aria-hidden="true"><use href="#' + id + '"/></svg>'; }

  // ------------------------------------------------------------------ settings and modes
  var prefs = {};
  try { prefs = JSON.parse(localStorage.getItem("mc-prefs") || "{}"); } catch (e) { prefs = {}; }
  function savePrefs() { try { localStorage.setItem("mc-prefs", JSON.stringify(prefs)); } catch (e) { /* file:// without storage */ } }
  function applyPrefs() {
    root.setAttribute("data-theme", prefs.dark ? "dark" : "light");
    if (prefs.motion) root.setAttribute("data-motion", "reduced"); else root.removeAttribute("data-motion");
    if (prefs.trans) root.setAttribute("data-transparency", "reduced"); else root.removeAttribute("data-transparency");
    root.style.fontSize = (prefs.size || 100) + "%";
    $("#themeBtn").innerHTML = icon(prefs.dark ? "i-sun" : "i-moon");
    $("#themeBtn").setAttribute("aria-label", prefs.dark ? "Switch to day theme" : "Switch to night theme");
    $("#setDark").checked = !!prefs.dark; $("#setMotion").checked = !!prefs.motion; $("#setTrans").checked = !!prefs.trans; $("#setSound").checked = !!prefs.sound;
    $("#setSize").value = prefs.size || 100;
    if (soul) soul.setReduced(reducedMotion());
    if (hero) hero.setReduced(reducedMotion());
  }
  function reducedMotion() { return !!prefs.motion || window.matchMedia("(prefers-reduced-motion: reduce)").matches; }
  $("#themeBtn").addEventListener("click", function () { prefs.dark = !prefs.dark; savePrefs(); applyPrefs(); });
  $("#setDark").addEventListener("change", function (e) { prefs.dark = e.target.checked; savePrefs(); applyPrefs(); });
  $("#setMotion").addEventListener("change", function (e) { prefs.motion = e.target.checked; savePrefs(); applyPrefs(); });
  $("#setTrans").addEventListener("change", function (e) { prefs.trans = e.target.checked; savePrefs(); applyPrefs(); });
  $("#setSound").addEventListener("change", function (e) { prefs.sound = e.target.checked; savePrefs(); });
  $("#setSize").addEventListener("input", function (e) { prefs.size = +e.target.value; savePrefs(); applyPrefs(); });

  // ambient bubbles
  (function () {
    var amb = $(".ambient"), r = 7;
    for (var i = 0; i < 12; i++) {
      r = (r * 9301 + 49297) % 233280; var u = r / 233280;
      var b = document.createElement("span"), size = 10 + Math.round(u * 54);
      b.className = "bubble";
      b.style.cssText = "width:" + size + "px;height:" + size + "px;left:" + Math.round((i / 12) * 100 + u * 6) + "%;animation-duration:" + (16 + u * 18).toFixed(1) + "s;animation-delay:-" + (u * 20).toFixed(1) + "s";
      amb.appendChild(b);
    }
  })();

  // bubble ripple on glossy controls
  document.addEventListener("pointerdown", function (e) {
    var t = e.target.closest(".btn, .opt, .navlink, .tab");
    if (!t || reducedMotion()) return;
    var r = t.getBoundingClientRect(), s = Math.max(r.width, r.height) * 1.6, sp = document.createElement("span");
    sp.className = "ripple"; sp.style.width = sp.style.height = s + "px";
    sp.style.left = (e.clientX - r.left - s / 2) + "px"; sp.style.top = (e.clientY - r.top - s / 2) + "px";
    if (getComputedStyle(t).position === "static") t.style.position = "relative";
    t.style.overflow = "hidden"; t.appendChild(sp); setTimeout(function () { sp.remove(); }, 700);
  });
  document.addEventListener("click", function (e) {
    var t = e.target.closest("[data-toast]"); if (t) toast(t.getAttribute("data-toast"));
  });

  // ------------------------------------------------------------------ fidelity (docs/visualizer/clarity-and-scene.md section 2)
  var W = { pas: .18, jyotish: .14, borderline: .14, anima_animus: .14, qcae: .11, raadsr: .11, soir: .10, journal: .08 };
  var NAMES = { jyotish: "Jyotish", pas: "PAS", qcae: "QCAE", raadsr: "RAADS-R", soir: "SOI-R", anima_animus: "Anima / Animus", journal: "Journal", borderline: "Borderline", consistency: "Consistency", symbol: "Symbols", intake: "Chat intake" };
  var ORB = { jyotish: "leaf", pas: "", qcae: "aqua", raadsr: "aqua", soir: "aqua", anima_animus: "pearl", journal: "leaf", borderline: "void" };
  var ICON = { jyotish: "i-birth", pas: "i-leaf", qcae: "i-exam", raadsr: "i-exam", soir: "i-exam", anima_animus: "i-soul", journal: "i-journal", borderline: "i-tree" };
  // Case 3 worked numbers (sample_full.json, as of 2026-12-10)
  var FID = {
    jyotish: { C: 1, R: .632, K: .857, Q: 1, F: .847, n: 2, T: null },
    pas: { C: 1, R: .632, K: .875, Q: .773, F: .761, n: 2, T: 180 },
    qcae: { C: 1, R: .777, K: .843, Q: .790, F: .802, n: 3, T: 14 },
    raadsr: { C: 1, R: .777, K: .871, Q: .877, F: .845, n: 3, T: 30 },
    soir: { C: 1, R: .777, K: .844, Q: .817, F: .813, n: 3, T: 30 },
    anima_animus: { C: 1, R: .632, K: .891, Q: .788, F: .772, n: 2, T: 30 },
    journal: { C: .909, R: 1, K: .5, Q: .694, F: .662, n: null, T: 30 },
    borderline: { C: 1, R: null, K: null, Q: .693, F: .554, n: null, T: null }
  };
  function Fm(c, r, k, q) { return c * (0.30 * r + 0.30 * k + 0.40 * q); }
  function Rn(n) { return 1 - Math.exp(-n / 2); }
  var TOTAL = 0.757; // documented total for the sample (clarity-and-scene.md 2.9, Case 3)
  var P = window.Soul.derive(TOTAL);
  var STAGE_TEXT = window.Soul.STAGE_TEXT;
  function lastObserved(m) { var o = M[m] && M[m].observation; return o ? (o.observed_at || "").slice(0, 10) : ""; }
  function stageLabel(n) { return n.replace("_", " "); }
  $("#clarityStage").textContent = stageLabel(P.stageName);

  // ------------------------------------------------------------------ Jyotish: Vimshottari from the sample (birth 1990-01-01 20:00 UTC, Rahu balance 8.035 y)
  var YRS = { Ketu: 7, Venus: 20, Sun: 6, Moon: 10, Mars: 7, Rahu: 18, Jupiter: 16, Saturn: 19, Mercury: 17 };
  var ORD = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"];
  var DISC = { Sun: "#c46a3a", Moon: "#f2f2ee", Mars: "#c2261c", Mercury: "#3f9e4d", Jupiter: "#e3b51e", Venus: "#f4f0ff", Saturn: "#2e3a7a", Rahu: "#3a3d4a", Ketu: "#5a5048" };
  var LIGHT = { Moon: 1, Venus: 1, Jupiter: 1 };
  var YEAR = 365.25 * 864e5, BIRTH = Date.UTC(1990, 0, 1, 20);
  function seq(start, lord, scale, count) { // periods under a parent of length scale (years per 120)
    var out = [], t = start, i = ORD.indexOf(lord);
    for (var k = 0; k < count; k++) { var L = ORD[(i + k) % 9], len = YRS[L] * scale * YEAR; out.push({ lord: L, s: t, e: t + len }); t += len; }
    return out;
  }
  var MD = seq(BIRTH - (18 - 8.035) * YEAR, "Rahu", 1, 9);
  function children(p, depthScale) { return seq(p.s, p.lord, depthScale, 9); }
  function dashaAt(t) {
    var md = MD.filter(function (p) { return t >= p.s && t < p.e; })[0]; if (!md) return null;
    var ad = children(md, YRS[md.lord] / 120).filter(function (p) { return t >= p.s && t < p.e; })[0];
    var pd = children(ad, YRS[md.lord] * YRS[ad.lord] / 14400).filter(function (p) { return t >= p.s && t < p.e; })[0];
    return { md: md, ad: ad, pd: pd };
  }
  var SADE = val("jyotish.saturn.sade_sati_cycles") || ((M.jyotish || {}).extra || {}).sade_sati_cycles || [];
  function sadeAt(t) {
    for (var i = 0; i < SADE.length; i++) {
      var s = day(SADE[i].start), e = SADE[i].end ? day(SADE[i].end) : s + 7.5 * YEAR;
      if (t >= s && t < e) { var u = (t - s) / (e - s); return u < 1 / 3 ? "rising (12th)" : u < 2 / 3 ? "peak (1st)" : "setting (2nd)"; }
    }
    return "none";
  }
  // snapshots: dates from the sample's observations; totals before "now" are prototype placeholders
  var SNAPS = [
    { d: "2025-06-02", f: 0.10, label: "PAS, first take" },
    { d: "2026-02-01", f: 0.18, label: "Birth data" },
    { d: "2026-03-04", f: 0.38, label: "QCAE, RAADS-R, SOI-R" },
    { d: "2026-05-10", f: 0.47, label: "Anima / Animus" },
    { d: "2026-07-20", f: 0.62, label: "Retakes (previous snapshot)" },
    { d: "2026-12-10", f: TOTAL, label: "Now" }
  ];
  function fidAt(t) { var f = 0; SNAPS.forEach(function (s) { if (t >= day(s.d)) f = s.f; }); return f; }

  // ------------------------------------------------------------------ router
  var renders = {}, rendered = {};
  function route() {
    var h = (location.hash || "#/welcome").replace(/^#\/?/, "");
    var parts = h.split("/"), name = parts[0] || "welcome";
    if (!document.querySelector('[data-route="' + name + '"]')) name = "welcome";
    $$(".screen").forEach(function (s) { s.classList.toggle("active", s.getAttribute("data-route") === name); });
    var navName = name === "exam" ? "exams" : name;
    $$(".navlink, .tab").forEach(function (a) {
      var target = a.getAttribute("href").replace("#/", "");
      var on = target === navName || (navName === "birth" || navName === "uploads") && a.closest(".tabbar") && target === "welcome";
      if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    if (renders[name]) renders[name](parts.slice(1), !rendered[name]);
    rendered[name] = true;
    if (name !== "soul") unmountSoul();
    if (name !== "welcome") unmountHero();
    if (name !== "soul") stopSound();
    if (parts[1] === "data" && name === "welcome") { setTimeout(function () { $("#dataUse").scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth" }); }, 50); }
    else window.scrollTo(0, 0);
    // every screen change puts focus on the new screen's heading and names the page in the title
    var h1 = $(".screen.active h1");
    if (h1) { h1.setAttribute("tabindex", "-1"); h1.focus({ preventScroll: true }); document.title = h1.textContent.replace(/\s+/g, " ").trim() + " · MatrixConformity"; }
  }
  window.addEventListener("hashchange", route);

  // ------------------------------------------------------------------ the soul renderer on the sample scene
  // (modules/visualizer/renderer through Soul.mount; the 2D view where WebGL2 is missing). A view is
  // mounted while its screen shows and disposed when it is left.
  var SCENE_URL = "../../modules/visualizer/renderer/scenes/sample_full.scene.json", sceneP = null;
  function sampleScene() {
    if (location.protocol === "file:") return Promise.resolve(null);  // opened from disk: the 2D view on the example chart
    return sceneP || (sceneP = fetch(SCENE_URL).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }));
  }
  function mounter(canvasSel, optsFn, onReady) {
    var m = { view: null, token: 0 };
    m.mount = function () {
      if (m.view || m.pending) return;
      var tok = ++m.token; m.pending = true;
      sampleScene().then(function (scene) { return window.Soul.mount($(canvasSel), scene, optsFn()); }).then(function (v) {
        if (tok !== m.token) { v.dispose(); return; }
        m.pending = false; m.view = v; if (onReady) onReady(v);
      });
    };
    m.unmount = function () { m.token++; m.pending = false; if (m.view) { m.view.dispose(); m.view = null; } };
    return m;
  }

  // ------------------------------------------------------------------ welcome
  // the porthole always shows the armillary as the dome overhead
  var heroM = mounter("#heroCanvas", function () { return { hero: true, view: "dome", emergence: window.Soul.emergenceFor(0.48), reduced: reducedMotion() }; }, function (v) { hero = v; showArmView(); });
  var hero = null;
  function unmountHero() { heroM.unmount(); hero = null; showArmView(); }
  renders.welcome = function () { heroM.mount(); };

  // ------------------------------------------------------------------ birth data
  renders.birth = function (_, first) {
    var jv = valsOf("jyotish"), ex = (M.jyotish || {}).extra || {};
    var pos = function (k) { var p = jv["jyotish.positions." + k]; return p ? p.sign_pos + " · " + p.nakshatra + " pada " + p.pada : "—"; };
    $("#chartKv").innerHTML = [
      ["Lagna", jv["jyotish.lagna"] + " (" + pos("Asc") + ")"],
      ["Moon", pos("Moon")], ["Sun", pos("Sun")], ["Ketu (mean)", pos("KetuMean")],
      ["Janma nakshatra", jv["jyotish.janma_nakshatra"]],
      ["Dasha now", (ex.current || {}).label + " until " + ((ex.current || {}).pratyantardasha_window || [])[1]],
      ["Sade Sati", jv["jyotish.sade_sati_phase"] + ", cycle ends 2028-02-23"],
      ["Ayanamsa", ex.ayanamsa + " " + ex.ayanamsa_deg + "°"],
      ["Balance at birth", ex.dasha_balance_at_birth]
    ].map(function (r) { return "<dt>" + esc(r[0]) + "</dt><dd>" + esc(r[1]) + "</dd>"; }).join("");
    if (first) {
      var upd = function () {
        var on = $("#bSure [aria-checked=true]"), u = +on.getAttribute("data-u"), n = +$("#bSources").value;
        $("#jAsc").textContent = "± " + (0.2507 * u / 2).toFixed(1) + "°";
        $("#jMoon").textContent = "± " + (0.00915 * u / 2).toFixed(2) + "°";
        var q = 1 - 0.6 * Math.min(1, u / 120), k = n >= 2 ? 0.857 : 0.5;
        $("#jF").textContent = clarityWord(Fm(1, Rn(n), k, q));
        $("#jitterText").textContent = u === 0
          ? "With a documented time the ascendant and the Moon are drawn exactly."
          : "With ± " + u + " minutes the ascendant is drawn as a " + (0.2507 * u).toFixed(1) + "° smear and the Moon as a " + (0.00915 * u).toFixed(2) + "° disc.";
      };
      $$("#bSure button").forEach(function (b) {
        b.addEventListener("click", function () {
          $$("#bSure button").forEach(function (x) { x.setAttribute("aria-checked", x === b); x.setAttribute("aria-selected", x === b); });
          upd();
        });
      });
      $("#bSources").addEventListener("change", upd); upd();
    }
  };

  // ------------------------------------------------------------------ uploads
  renders.uploads = function (_, first) {
    if (!first) return;
    var chats = [
      { name: "WhatsApp Chat with Sam.txt", kind: "WhatsApp (iOS)", size: "2.4 MB", n: 18412, p: 1 },
      { name: "message_1.json", kind: "Facebook / Instagram", size: "6.1 MB", n: 9320, p: 1 },
      { name: "export.xml", kind: "SMS XML", size: "880 KB", n: 2207, p: 0.62 }
    ];
    var journals = [
      { name: "journal/ (120 files)", kind: "Markdown, dated file names", size: "310 KB", n: 120, p: 1 },
      { name: "blog.WordPress.2026-11-30.xml", kind: "WordPress export (WXR)", size: "1.2 MB", n: 64, p: 1 }
    ];
    function fileRows(list, unit) {
      return list.map(function (f) {
        var done = f.p >= 1;
        return '<div class="file"><span class="orb s ' + (done ? "leaf" : "pearl") + '">' + icon(done ? "i-check" : "i-upload") + '</span>' +
          '<div><b>' + esc(f.name) + '</b><br><span class="small dim">' + esc(f.kind) + " · " + f.size + (done ? " · " + f.n.toLocaleString("en") + " " + unit : " · reading…") + '</span></div>' +
          '<span class="chip ' + (done ? "ok" : "info") + '">' + (done ? "Done" : Math.round(f.p * 100) + "%") + '</span>' +
          tube(f.p, done ? "leaf thin" : "thin") + '</div>';
      }).join("");
    }
    $("#chatFiles").innerHTML = fileRows(chats, "messages");
    $("#journalFiles").innerHTML = fileRows(journals, "entries");
    var jv = valsOf("journal");
    var words = jv["journal.words"] || 48000, cov = 1 - Math.exp(-words / 20000);
    $("#foundStats").innerHTML = [
      ["29,939", "messages"], ["4", "speakers"], ["11", "conversations"], ["2017-03 → 2026-11", "span"],
      ["1,206", "duplicates collapsed"], [String(jv["journal.entries_count"] || 120) + " + 64", "journal entries + blog posts"],
      [words.toLocaleString("en"), "words of your own"], ["2,310", "quoted words"], ["171", "active days"], ["9", "dates inferred from the file"],
      [clarityWord(cov), "how clearly the journal reads"]
    ].map(function (s) { return '<div class="stat"><b>' + esc(s[0]) + '</b><span class="small dim">' + esc(s[1]) + "</span></div>"; }).join("");
    $("#speakerList").innerHTML = [
      ["A", "You", "WhatsApp, Facebook, SMS", "14,880"], ["B", "Sam__+15550100", "WhatsApp, SMS", "9,960"],
      ["C", "Alex__user1001", "Facebook", "5,012"], ["·", "_system", "WhatsApp system lines", "87"]
    ].map(function (r) { return '<li class="speaker"><span class="avatar-letter">' + r[0] + '</span><div><b>' + esc(r[1]) + '</b><br><span class="small dim">' + esc(r[2]) + '</span></div><span class="spacer"></span><span class="small muted">' + r[3] + "</span></li>"; }).join("");
    $("#actorList").innerHTML = [
      ["Sam (WhatsApp) = +15550100 (SMS)", "412 shared messages"], ["You (WhatsApp) = you (Facebook)", "36 shared messages"]
    ].map(function (r) { return '<li><span class="orb s aqua">' + icon("i-chat") + '</span><div><b>' + esc(r[0]) + '</b><br><span class="small dim">' + esc(r[1]) + '</span></div><span class="spacer"></span><label class="toggle" style="border:0;min-height:0"><input type="checkbox" checked><span class="track"></span><span class="sr-only">Confirm</span></label></li>'; }).join("");
    ["#dropChat", "#dropJournal"].forEach(function (id) {
      var z = $(id), inp = z.querySelector("input");
      z.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); inp.click(); } });
      z.addEventListener("dragover", function (e) { e.preventDefault(); z.classList.add("over"); });
      z.addEventListener("dragleave", function () { z.classList.remove("over"); });
      z.addEventListener("drop", function (e) { e.preventDefault(); z.classList.remove("over"); toast((e.dataTransfer.files.length || 0) + " file(s) queued. This prototype does not read them."); });
      inp.addEventListener("change", function () { toast(inp.files.length + " file(s) queued. This prototype does not read them."); });
    });
  };

  // ------------------------------------------------------------------ exams
  var ITEMS = {};
  (D.items || []).forEach(function (it) { (ITEMS[it.exam] = ITEMS[it.exam] || []).push(it); });
  function examItems(id) {
    if (id === "raadsr") return (ITEMS.raadsr || []).filter(function (i) { return !/^cover\./.test(i.item); });
    return ITEMS[id] || [];
  }
  var EXAMS = [
    { id: "qcae", name: "QCAE", full: "Questionnaire of Cognitive and Affective Empathy", module: "qcae", scale: "4-point agreement", minutes: 8 },
    { id: "raadsr", name: "RAADS-R", full: "Ritvo Autism Asperger Diagnostic Scale, Revised", module: "raadsr", scale: "4 options, by time of life", minutes: 60 },
    { id: "soir", name: "SOI-R", full: "Revised Sociosexual Orientation Inventory", module: "soir", scale: "partner counts, 1-9 agreement, 1-9 frequency", minutes: 4 },
    { id: "pasq", name: "PASQ", full: "PAS Indirect Assessment Inventory, primitive level", module: "pas", scale: "choose (a) or (b)", minutes: 20 },
    { id: "anima", name: "Anima / Animus", full: "Routing questions: orientation, presentation (sex at birth and identity from About you)", module: "anima_animus", scale: "choices and a 1-7 presentation scale", minutes: 2, form: true },
    { id: "pas", name: "PAS scores", full: "Weighted Wechsler subtest scores (WAIS, WAIS-R, Wechsler-Bellevue)", module: "pas", scale: "10 scores from an existing assessment", minutes: 3, form: true }
  ];
  // answers for the demo: QCAE, SOI-R, anima complete; RAADS-R retake at item 44; PASQ at item 13
  var ANS = { qcae: {}, raadsr: {}, soir: {}, pasq: {} };
  (function () {
    var q = [3, 3, 4, 3, 3, 4, 3, 4, 3, 3, 3, 4, 3, 3, 3, 3, 2, 3, 3, 3, 2, 3, 2, 2, 2, 3, 2, 3, 3, 3, 2];
    q.forEach(function (v, i) { ANS.qcae[String(i + 1)] = v; });
    var ro = ["never", "only_young", "now_and_young", "never", "only_now", "now_and_young"];
    for (var i = 1; i <= 43; i++) ANS.raadsr[String(i)] = ro[i % ro.length];
    [3, 2, 2, 6, 6, 5, 5, 4, 4].forEach(function (v, i) { ANS.soir[String(i + 1)] = v; });
    for (var j = 1; j <= 12; j++) ANS.pasq[String(j)] = j % 3 ? "a" : "b";
  })();
  var CUR = { qcae: 0, raadsr: 43, soir: 0, pasq: 12 };
  // how each overlap is asked, for the demo; the registry itself still lists every decision as "undecided"
  var DECIDE = { "qcae7-raadsr68": "ask_once" };
  var THRESH = { "identical": .5, "near-identical": .5, "opposite pole": .5, "same construct": .67, "scale": .5 };
  var NOTES = {}, JUST = null; // JUST: the item answered in this session, the only one a divergence is checked for
  function label(it, v) {
    var a = (it.response_scale || {}).anchors || [];
    for (var i = 0; i < a.length; i++) if (String(a[i][0]) === String(v)) return a[i][1];
    if (it.exam === "pasq" && it.options) return "(" + v + ") " + it.options[v];
    return String(v);
  }
  function norm(it, v) {
    var id = (it.response_scale || {}).id;
    if (v == null) return null;
    if (id === "qcae4") return (v - 1) / 3;
    if (id === "raadsr4") return { now_and_young: 1, only_now: 1, only_young: 0, never: 0 }[v];
    if (id === "agree9" || id === "freq9" || id === "soir_count9") return (v - 1) / 8;
    if (id === "pasq_ab") return v === "a" ? 1 : 0;
    return null;
  }
  function itemOf(exam, no) { return examItems(exam).filter(function (i) { return i.item === String(no); })[0]; }
  function answered(id) { return Object.keys(ANS[id] || {}).length; }
  function examStatus(e) {
    var m = M[e.module], o = m && m.observation, takes = m ? 1 + ((m.history || []).length) : 0;
    if (e.id === "anima") return { done: 6, total: 6, state: "done", takes: takes, last: lastObserved("anima_animus") };
    if (e.id === "pas") return { done: 10, total: 10, state: "done", takes: takes, last: lastObserved("pas") };
    var total = examItems(e.id).length, done = answered(e.id) + (e.id === "raadsr" ? 1 : 0); // RAADS-R 68 carried over from QCAE 7
    if (e.id === "pasq") return { done: answered("pasq"), total: total, state: "progress", takes: 0, last: "" };
    if (e.id === "raadsr") return { done: done, total: total, state: "progress", takes: takes, last: lastObserved("raadsr"), retake: true };
    return { done: total, total: total, state: "done", takes: takes, last: o ? o.observed_at.slice(0, 10) : "" };
  }
  function overall() {
    var d = 0, t = 0; EXAMS.forEach(function (e) { var s = examStatus(e); d += s.done; t += s.total; }); return { d: d, t: t };
  }
  function nextRetake(mod) {
    var f = FID[mod]; if (!f || !f.T) return ""; var last = lastObserved(mod); if (!last) return "";
    var d = addDays(last, f.T); return d <= S.as_of ? "Retake counts in full now" : "Retake counts in full from " + d;
  }
  renders.exams = function () {
    var o = overall();
    $("#overallPct").textContent = o.d + " of " + o.t;
    $("#overallTube").style.setProperty("--v", (o.d / o.t * 100) + "%");
    $(".bubbles", $("#overallTube").parentNode).style.setProperty("--v", (o.d / o.t * 100) + "%");
    $("#overallText").textContent = "items answered in this round";
    var open = EXAMS.filter(function (e) { return examStatus(e).state !== "done"; }).length;
    $("#navExamCount").textContent = open ? open + " open" : "";
    $("#examGrid").innerHTML = EXAMS.map(function (e) {
      var s = examStatus(e), f = FID[e.module], pct = s.done / s.total;
      var chip = s.state === "done" ? '<span class="chip ok"><span class="dot"></span>Complete</span>' : '<span class="chip info"><span class="dot"></span>' + (s.retake ? "Retake in progress" : "In progress") + "</span>";
      return '<article class="glass pad exam-card">' +
        '<div class="row"><span class="orb ' + (ORB[e.module] || "") + '">' + icon(ICON[e.module] || "i-exam") + '</span><div><h3 style="margin:0">' + esc(e.name) + '</h3><span class="small dim">' + esc(e.full) + "</span></div></div>" +
        '<div class="meta">' + chip + '<span class="chip">' + s.total + (e.form ? " fields" : " items") + '</span><span class="chip">' + esc(e.scale) + '</span><span class="chip">about ' + e.minutes + " min</span></div>" +
        '<div class="small muted">' + (s.takes ? "Taken " + s.takes + (s.takes > 1 ? " times" : " time") + (s.last ? ", last " + s.last : "") + "." : "Not taken yet.") +
        (f ? " In the image: " + clarityWord(f.F) + "." : "") + (nextRetake(e.module) && s.state === "done" ? "<br>" + nextRetake(e.module) + "." : "") + "</div>" +
        '<div><div class="row between small"><span>' + s.done + " of " + s.total + '</span><span class="dim">' + (s.state === "done" ? "answered" : "so far") + "</span></div>" + tube(pct, s.state === "done" ? "leaf" : "") +
        '<div class="row" style="margin-top:12px"><a class="btn ' + (s.state === "done" ? "pearl" : "aqua") + ' small" href="#/exam/' + e.id + '">' + (s.state === "done" ? (e.form ? "Review" : "Retake") : "Continue") + " " + icon("i-arrow-r", 16) + "</a></div></div></article>";
    }).join("");
    var missing = (D.instruments_without_items || []).slice();
    Object.keys(D.exams || {}).forEach(function (k) { var x = D.exams[k]; if (!x.item_text_in_repo) missing.unshift({ instrument: x.label, missing: x.note }); });
    $("#missingList").innerHTML = missing.map(function (m) {
      return '<li><span class="orb s pearl">' + icon("i-exam") + '</span><div><b>' + esc(m.instrument) + '</b><br><span class="small dim">' + esc(m.missing || "") + "</span></div></li>";
    }).join("");
  };

  // runner
  var runnerExam = null;
  renders.exam = function (parts) {
    var id = parts[0] || "qcae", e = EXAMS.filter(function (x) { return x.id === id; })[0];
    if (!e) { location.hash = "#/exams"; return; }
    runnerExam = e;
    if (e.id === "pas") return renderPas();
    if (e.id === "anima") return renderAnima();
    if (parts[1]) { var k = examItems(id).map(function (i) { return i.item; }).indexOf(parts[1]); if (k >= 0) CUR[id] = k; }
    if (parts[2] === "diverge" && id === "raadsr" && parts[1] === "44") { ANS.raadsr["44"] = "now_and_young"; JUST = "raadsr.44"; }
    renderItem();
  };
  function runnerHead(e) {
    var o = overall();
    return '<div class="row between" style="margin-bottom:14px"><a class="btn ghost small" href="#/exams">' + icon("i-arrow-l", 16) + ' Exams</a>' +
      '<div class="glass thin pad-s" style="min-width:220px;padding:8px 14px"><div class="row between small"><span class="caption">All exams</span><b>' + o.d + " of " + o.t + "</b></div>" + tube(o.d / o.t, "thin") + "</div></div>" +
      '<div class="exam-dots" role="group" aria-label="Exams" style="margin-bottom:16px">' + EXAMS.map(function (x) {
        var s = examStatus(x);
        return '<a href="#/exam/' + x.id + '"' + (x.id === e.id ? ' aria-current="true"' : "") + '><span class="orb s ' + (ORB[x.module] || "") + '" style="--size:24px">' + icon(ICON[x.module] || "i-exam") + "</span>" + esc(x.name) + '<span class="mini" aria-hidden="true"><i style="width:' + Math.round(s.done / s.total * 100) + '%"></i></span></a>';
      }).join("") + "</div>";
  }
  function optionsHtml(it, cur) {
    var sc = it.response_scale || {}, id = sc.id, a = sc.anchors || [];
    function o(v, text, key, sub, cls, label) {
      return '<button class="opt' + (cls ? " " + cls : "") + '" role="radio" type="button" aria-checked="' + (String(cur) === String(v)) + '" data-v="' + esc(v) + '"' + (label ? ' aria-label="' + esc(label) + '"' : "") + ">" + key + "<span>" + esc(text) + (sub ? '<br><span class="sub">' + esc(sub) + "</span>" : "") + "</span></button>";
    }
    function k(n) { return '<span class="key" aria-hidden="true">' + n + "</span>"; }
    // a scale is one row of numbered chips when it fits, else one column in order; never two columns
    function scale(n, lo, hi) {
      var size = n <= 5 ? "n-s" : n <= 7 ? "n-m" : "n-l", pts = [];
      for (var v = 1; v <= n; v++) {
        var lab = v === 1 ? lo : v === n ? hi : "";
        pts.push('<button class="opt pt" role="radio" type="button" aria-checked="' + (String(cur) === String(v)) + '" data-v="' + v + '" aria-label="' + (lab ? v + ", " + lab.toLowerCase() : v + " of " + n) + '"><span class="pt-n" aria-hidden="true">' + v + "</span>" + (lab ? '<span class="pt-l" aria-hidden="true">' + esc(lab) + "</span>" : "") + "</button>");
      }
      return '<div class="scale-wrap"><div class="scale ' + size + '" style="--n:' + n + '" role="radiogroup" aria-label="Agreement, 1 to ' + n + '">' + pts.join("") + '</div><div class="scale-ends" aria-hidden="true"><span>' + esc(lo) + "</span><span>" + esc(hi) + "</span></div></div>";
    }
    if (id === "qcae4") return '<div class="options row" role="radiogroup" aria-label="Your answer" style="--n:4">' + a.map(function (x, i) { return o(x[0], x[1], k(i + 1)); }).join("") + "</div>";
    if (id === "raadsr4") return '<div class="options" role="radiogroup" aria-label="Your answer">' + a.map(function (x, i) { return o(x[0], x[1], k(i + 1)); }).join("") + "</div>";
    if (id === "soir_count9") return '<div class="options" role="radiogroup" aria-label="Number of partners">' + a.map(function (x, i) { return o(x[0], x[1], k(i + 1)); }).join("") + "</div>";
    if (id === "agree9") return scale(9, "Strongly disagree", "Strongly agree");
    if (id === "freq9") return '<div class="options" role="radiogroup" aria-label="How often">' + a.map(function (x) { return o(x[0], x[1], k(x[0])); }).join("") + "</div>";
    if (id === "pasq_ab") return '<div class="options" role="radiogroup" aria-label="Choose (a) or (b)">' + ["a", "b"].map(function (c) { return o(c, (it.options || {})[c] || c, k(c)); }).join("") + "</div>";
    return "";
  }
  function overlapPanels(it, cur) {
    var out = "", e = it.exam;
    (D.overlaps || []).forEach(function (g) {
      var me = g.members.filter(function (m) { return m.exam === e && m.item === it.item; })[0]; if (!me) return;
      g.members.forEach(function (m) {
        if (m === me || !ANS[m.exam]) return;
        var other = itemOf(m.exam, m.item), ov = ANS[m.exam][m.item]; if (!other || ov == null) return;
        var dec = DECIDE[g.id] || "ask_both";
        if (dec === "ask_once") {
          out += '<div class="answered-before" style="margin-top:18px"><span class="orb s leaf">' + icon("i-check") + '</span><div><b>Already answered in ' + esc(D.exams[m.exam].label.split(" (")[0]) + " item " + m.item + '</b><p class="small" style="margin:4px 0 0">“' + esc(other.text) + "” You answered <b>" + esc(label(other, ov)) + "</b>, so this item is carried over as <b>True only now</b>.</p>" +
            '<div class="row" style="margin-top:10px"><button class="btn leaf small" type="button" data-next>Keep and continue</button><button class="btn ghost small" type="button" data-unlock>Answer it here instead</button></div></div></div>';
          return;
        }
        if (cur == null || JUST !== e + "." + it.item) return;
        var a = norm(it, cur), b = norm(other, ov); if (a == null || b == null) return;
        if (m.flip) b = 1 - b; if (me.flip) a = 1 - a;
        if (Math.abs(a - b) >= (THRESH[g.relation] || .5)) {
          var key = g.id;
          var REL = { "identical": "the same thing", "near-identical": "nearly the same thing", "same construct": "closely related things", "opposite pole": "the same thing, worded in opposite directions" };
          out += '<div class="diverge" style="margin-top:18px" role="group" aria-labelledby="dv-' + key + '"><b id="dv-' + key + '">Two questions ask about ' + (REL[g.relation] || "closely related things") + ', and your answers to them point different ways</b>' +
            '<div class="pair"><div class="ans">1. ' + esc(D.exams[m.exam].label.split(" (")[0]) + ", question " + m.item + "<br>“" + esc(other.text) + "”<br>You answered:<b>" + esc(label(other, ov)) + "</b></div>" +
            '<div class="ans">2. ' + esc(D.exams[e].label.split(" (")[0]) + ", question " + it.item + "<br>“" + esc(it.text) + "”<br>You answered:<b>" + esc(label(it, cur)) + "</b></div></div>" +
            (m.flip || me.flip ? '<p class="small muted" style="margin:0 0 10px">The two statements are worded in opposite directions.</p>' : "") +
            '<div class="field" style="margin:0"><label for="note-' + key + '">In a few words, how do these two answers fit together for you?</label><textarea class="input" id="note-' + key + '" data-note="' + key + '" maxlength="280">' + esc(NOTES[key] || "") + "</textarea>" +
            '<span class="hint">Both answers are kept as given.</span></div></div>';
        }
      });
    });
    return out;
  }
  function renderItem() {
    var e = runnerExam, items = examItems(e.id), i = clamp(CUR[e.id], 0, items.length - 1), it = items[i];
    var cur = (ANS[e.id] || {})[it.item];
    var isCarried = (D.overlaps || []).some(function (g) { return DECIDE[g.id] === "ask_once" && g.members.some(function (m) { return m.exam === e.id && m.item === it.item && g.canonical !== g.members.indexOf(m); }); });
    var done = answered(e.id) + (e.id === "raadsr" ? 1 : 0), total = items.length;
    var intro = e.id === "raadsr" ? "Some life experiences and personality characteristics that may apply to you" : e.id === "pasq" ? (it.text && it.options ? "Choose the one that fits you better" : "") : "";
    $("#runner").innerHTML = runnerHead(e) +
      '<div class="glass run-card">' +
      '<div class="progress-line"><span class="item-no">' + esc(e.name) + " · item " + it.item + " of " + total + '</span><span class="small dim">' + done + " answered</span>" + '<div style="grid-column:1/-1">' + tube(done / total, "sky") + "</div></div>" +
      (intro ? '<p class="small dim" style="margin:18px 0 0">' + esc(intro) + "</p>" : "") +
      '<h1 class="stem" id="h-run">' + esc(it.text) + "</h1>" +
      (isCarried ? "" : optionsHtml(it, cur)) +
      '<div id="ovl">' + overlapPanels(it, isCarried ? null : cur) + "</div>" +
      '<div class="row between" style="margin-top:26px"><button class="btn ghost" type="button" data-prev' + (i === 0 ? " disabled" : "") + ">" + icon("i-arrow-l") + ' Back</button>' +
      '<div class="row"><button class="btn ghost" type="button" data-skip>Answer later</button><button class="btn aqua" type="button" data-next' + (cur == null && !isCarried ? ' aria-disabled="true"' : "") + ">Next " + icon("i-arrow-r") + "</button></div></div></div>" +
      '<p class="small dim keys-hint" style="text-align:center;margin-top:12px">Keys: number keys choose an answer, arrow keys move between items.</p>';
    wireRunner(it);
  }
  function wireRunner(it) {
    var e = runnerExam, items = examItems(e.id);
    $$("#runner .opt").forEach(function (b) {
      b.addEventListener("click", function () {
        var raw = b.getAttribute("data-v"), v = /^\d+$/.test(raw) && (it.response_scale || {}).id !== "soir_count9" ? +raw : raw;
        if ((it.response_scale || {}).id === "soir_count9") v = +raw || raw;
        ANS[e.id][it.item] = v; JUST = e.id + "." + it.item; renderItem();
        if (!$("#runner .diverge") && !reducedMotion()) setTimeout(function () { if (ANS[e.id][it.item] === v && !$("#runner .diverge")) go(1); }, 380);
      });
    });
    $$("#runner [data-note]").forEach(function (t) { t.addEventListener("input", function () { NOTES[t.getAttribute("data-note")] = t.value; }); });
    $$("#runner [data-next]").forEach(function (b) { b.addEventListener("click", function () { if (b.getAttribute("aria-disabled") === "true") { toast("Choose an answer, or answer later."); return; } go(1); }); });
    var p = $("#runner [data-prev]"); if (p) p.addEventListener("click", function () { go(-1); });
    var s = $("#runner [data-skip]"); if (s) s.addEventListener("click", function () { toast("Saved for later. You can come back to item " + it.item + "."); go(1); });
    var u = $("#runner [data-unlock]"); if (u) u.addEventListener("click", function () { DECIDE["qcae7-raadsr68"] = "ask_both"; renderItem(); });
    var q = $("#h-run"); if (q) { q.setAttribute("tabindex", "-1"); q.focus({ preventScroll: true }); }  // each question: focus on the question itself
  }
  function go(d) {
    var e = runnerExam, n = examItems(e.id).length;
    if (CUR[e.id] + d >= n) { finishExam(); return; }
    CUR[e.id] = clamp(CUR[e.id] + d, 0, n - 1); renderItem();
  }
  function finishExam() {
    var e = runnerExam;
    $("#runner").innerHTML = runnerHead(e) + '<div class="glass pad" style="text-align:center;padding:48px 24px"><span class="orb xl leaf reflect" style="margin-bottom:28px">' + icon("i-check", 60) + '</span><h1 id="h-run">' + esc(e.name) + " complete</h1>" +
      '<p class="muted">Your answers are saved as a new observation. The soul updates with the next snapshot.</p><div class="row" style="justify-content:center"><a class="btn aqua" href="#/soul">See the soul</a><a class="btn pearl" href="#/exams">Back to exams</a></div></div>';
  }
  document.addEventListener("keydown", function (ev) {
    if (!$('[data-route="exam"]').classList.contains("active") || !runnerExam || runnerExam.form) return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName)) return;
    var opts = $$("#runner .opt");
    if (/^[1-9]$/.test(ev.key) && opts[+ev.key - 1]) { opts[+ev.key - 1].click(); }
    else if ((ev.key === "a" || ev.key === "b") && runnerExam.id === "pasq") { var o = $('#runner .opt[data-v="' + ev.key + '"]'); if (o) o.click(); }
    else if ((ev.key === "ArrowRight" || ev.key === "ArrowLeft") && !ev.target.closest('[role="radiogroup"]') && !ev.ctrlKey && !ev.metaKey && !ev.altKey) go(ev.key === "ArrowRight" ? 1 : -1);
  });

  // PAS score entry with live NL29 and chart reading (docs/modules/pas.md; Table 2 WAIS, Table 1 WAIS-R rows)
  var T2 = {
    D: "E+ E E E I I I I+ I+ I+", A: "u+ u u u c c c c+ c+ c+", I: "u+ u+ u+ u u u c c c c+", BD: "F+ F+ F+ F F F R R R R+",
    S_R: "u+ u+ u+ u u u c c c c+", S_F: "c+ c+ c+ c c c u u u u+", C: "u+ u+ u+ u u u c c c c+", PA: "U+ U U U A A A A+ A+ A+",
    PC_A: "c+ c c c u u u u+ u+ u+", PC_U: "u+ u u u c c c c+ c+ c+", OA: "c+ c+ c c c u u u u+ u+", DSy: "l+ l+ l l m m m h h h+"
  };
  var T1 = { I: "u+ u+ u+ u u c c c c c+", S_R: "u+ u+ u+ u c c c c c c+", S_F: "c+ c+ c+ c u u u u u u+", C: "u+ u+ u+ u u c c c c c+", OA: "c+ c+ c c c c u u u+ u+" };
  var SUB = [["D", "Digit Span"], ["A", "Arithmetic"], ["I", "Information"], ["BD", "Block Design"], ["S", "Similarities"], ["C", "Comprehension"], ["PA", "Picture Arrangement"], ["PC", "Picture Completion"], ["OA", "Object Assembly"], ["DSy", "Digit Symbol"]];
  var PASV = { D: 11, A: 15, I: 15, BD: 11, S: 16, C: 17, PA: 15, PC: 12, OA: 9, DSy: 13 }; // PASF worked Case 1 (NL 15)
  function pasRead(v, form) {
    var sc = SUB.map(function (s) { return +v[s[0]]; }), sorted = sc.slice().sort(function (a, b) { return b - a; });
    var raw = (sorted[2] + 6 * sorted[3] + 2 * sorted[4] + +v.I + +v.S - +v.DSy - 2) / 10, nl = Math.floor(raw + 0.5);
    var tab = function (row) { return ((form === "WAIS-R" && T1[row]) || T2[row]).split(" "); };
    var col = function (k) { return clamp(+v[k] - nl, -6, 3) + 6; };
    var rd = {}; rd.D = tab("D")[col("D")]; rd.A = tab("A")[col("A")]; rd.I = tab("I")[col("I")]; rd.BD = tab("BD")[col("BD")];
    rd.S = tab(rd.BD.charAt(0) === "R" ? "S_R" : "S_F")[col("S")]; rd.C = tab("C")[col("C")]; rd.PA = tab("PA")[col("PA")];
    rd.PC = tab(rd.PA.charAt(0) === "A" ? "PC_A" : "PC_U")[col("PC")]; rd.OA = tab("OA")[col("OA")]; rd.DSy = tab("DSy")[col("DSy")];
    var letters = ["D", "A", "I", "BD", "S", "C", "PA", "PC", "OA"].map(function (k) { return rd[k].replace("+", ""); }).join("");
    return { raw: raw, nl: nl, rd: rd, formula: nl + "(" + letters + ")", shape: letters };
  }
  var RW = { E: "Externalizer", I: "Internalizer", R: "Rigid", F: "Flexible", A: "Acceptable", U: "Unacceptable", c: "compensated", u: "uncompensated", l: "low energy", m: "moderate energy", h: "high energy" };
  function readWord(x) { x = x || ""; return (RW[x.charAt(0)] || x) + (x.indexOf("+") > 0 ? ", marked" : ""); }
  function renderPas() {
    var e = runnerExam;
    $("#runner").innerHTML = runnerHead(e) + '<div class="glass pad"><p class="caption">PAS · scores from an existing assessment</p><h1 id="h-run">Weighted Wechsler subtest scores</h1>' +
      '<p class="muted">Enter the weighted (scaled) score of each subtest, as printed on your report. Vocabulary is not used. Each reading updates as you type.</p>' +
      '<div class="field" style="max-width:360px"><label for="pasForm">Test form</label><select class="input" id="pasForm"><option value="WAIS">WAIS (Table 2)</option><option value="WAIS-R">WAIS-R on WAIS-R norms (Table 1)</option><option value="WB">Wechsler-Bellevue (Table 2)</option></select></div>' +
      '<div class="pas-grid">' + SUB.map(function (s) { return '<div class="field"><label for="pas-' + s[0] + '">' + s[1] + '</label><input class="input" id="pas-' + s[0] + '" data-k="' + s[0] + '" type="number" min="0" max="19" inputmode="numeric" value="' + PASV[s[0]] + '"><span class="hint" id="rd-' + s[0] + '"></span></div>'; }).join("") + "</div>" +
      '<hr class="divider"><div class="row" style="gap:36px;align-items:flex-end"><div><div class="caption">Your PAS shape</div><div class="formula" id="pasFormula"></div><div class="small dim" id="pasWords"></div></div>' +
      '<div class="spacer"></div><button class="btn aqua" type="button" data-toast="Scores saved as a new PAS observation.">Save scores</button></div>' +
      '<p class="small dim" style="margin-top:14px">Last entered ' + lastObserved("pas") + ": " + esc(pasShape(val("pas.formula"))) + ".</p></div>";
    function upd() {
      $$("#runner [data-k]").forEach(function (i) { PASV[i.getAttribute("data-k")] = i.value; });
      var r = pasRead(PASV, $("#pasForm").value);
      $("#pasFormula").textContent = r.shape;
      $("#pasWords").textContent = [r.rd.D, r.rd.BD, r.rd.PA].map(readWord).join(" · ");
      SUB.forEach(function (s) { $("#rd-" + s[0]).textContent = readWord(r.rd[s[0]]); });
    }
    $$("#runner input, #runner select").forEach(function (i) { i.addEventListener("input", upd); });
    upd();
  }

  // Anima / Animus routing questions with the routing order from docs/OBJECTIVE.md 2.6
  var AA = { sex_at_birth: "male", sex_now: "unknown", gender_identity: "man", orientation: "heterosexual", presentation: 3, partner_presentation: 4 };
  function route6(a) {
    var steps = [];
    var asks = a.orientation === "homosexual" || a.orientation === "bisexual";
    steps.push(asks ? (a.partner_presentation < 4 ? "animus" : a.partner_presentation > 4 ? "anima" : null) : null);
    steps.push(a.presentation < 4 ? "anima" : a.presentation > 4 ? "animus" : null);
    var man = a.gender_identity === "man", woman = a.gender_identity === "woman", desire = null;
    if (a.orientation === "heterosexual") desire = man ? "anima" : woman ? "animus" : null;
    else if (a.orientation === "homosexual") desire = man ? "animus" : woman ? "anima" : null;
    else if (a.orientation === "bisexual") desire = "both";
    steps.push(desire);
    steps.push(man ? "anima" : woman ? "animus" : null);
    steps.push(a.sex_now === "male" ? "anima" : a.sex_now === "female" ? "animus" : null);
    steps.push(a.sex_at_birth === "male" ? "anima" : a.sex_at_birth === "female" ? "animus" : null);
    var op = null, basis = 7;
    for (var i = 0; i < 6; i++) if (steps[i] && steps[i] !== "both") { op = steps[i]; basis = i + 1; break; }
    if (!op) op = "both";
    var div = steps.some(function (s, i) { return i + 1 > basis && s && s !== "both" && s !== op; });
    return { steps: steps, op: op, basis: basis, div: div, asks: asks };
  }
  function renderAnima() {
    var e = runnerExam, sel = function (k, opts, lab) {
      return '<div class="field"><label for="aa-' + k + '">' + lab + '</label><select class="input" id="aa-' + k + '" data-k="' + k + '">' + opts.map(function (o) { return "<option" + (AA[k] === o ? " selected" : "") + ">" + o + "</option>"; }).join("") + "</select></div>";
    };
    var STEP = ["Preferred partner presentation", "Own presentation", "Gender of desired partners", "Gender identity", "Sex now", "Sex at birth"];
    $("#runner").innerHTML = runnerHead(e) + '<div class="grid c2"><div class="glass pad"><p class="caption">Anima / Animus</p><h1 id="h-run">About you</h1>' +
      '<dl class="kv"><dt>Sex at birth</dt><dd>' + AA.sex_at_birth + '</dd><dt>What sex or gender you identify with</dt><dd>' + AA.gender_identity +
      '</dd></dl><p class="small muted">Answered once on the About you screen; not asked again here.</p>' + sel("orientation", ["heterosexual", "homosexual", "bisexual", "asexual", "other", "unknown"], "Orientation") +
      '<div class="field"><label for="aa-presentation">How you present now</label><input class="slider" type="range" id="aa-presentation" data-k="presentation" min="1" max="7" step="1" value="' + AA.presentation + '"><div class="slider-labels"><span>1 very masculine</span><span>4 neither</span><span>7 very feminine</span></div></div>' +
      '<div class="field" id="pp"><label for="aa-partner_presentation">The presentation you honestly prefer in a partner</label><input class="slider" type="range" id="aa-partner_presentation" data-k="partner_presentation" min="1" max="7" step="1" value="' + AA.partner_presentation + '"><div class="slider-labels"><span>1 very masculine</span><span>4 neither</span><span>7 very feminine</span></div></div>' +
      '</div><div class="glass pad"><h2>Which figure</h2><p class="small muted">The rules are tried in order and the first that answers gives the operative figure. Every step is kept.</p><ol class="list" id="aaSteps" style="counter-reset:none"></ol><div id="aaOut" style="margin-top:12px"></div></div></div>';
    function upd() {
      $$("#runner [data-k]").forEach(function (i) { AA[i.getAttribute("data-k")] = i.type === "range" ? +i.value : i.value; i.style && i.type === "range" && i.style.setProperty("--p", ((i.value - 1) / 6 * 100) + "%"); });
      var r = route6(AA);
      $("#pp").style.display = r.asks ? "" : "none";
      $("#aaSteps").innerHTML = r.steps.map(function (s, i) {
        return '<li><span class="orb s ' + (i + 1 === r.basis ? "aqua" : "pearl") + '" style="--size:30px;font:700 .8rem/1 var(--font)">' + (i + 1) + '</span><span>' + STEP[i] + '</span><span class="spacer"></span><b class="' + (s ? "" : "dim") + '">' + (s || (i === 0 && !r.asks ? "not asked" : "no answer")) + "</b></li>";
      }).join("");
      $("#aaOut").innerHTML = '<div class="row"><span class="chip ok"><span class="dot"></span>Operative: ' + r.op + "</span>" + '<span class="chip">decided at step ' + (r.basis <= 6 ? r.basis : "7 (both)") + "</span>" + (r.div ? '<span class="chip warn"><span class="dot"></span>divergent</span>' : "") + "</div>";
    }
    $$("#runner [data-k]").forEach(function (i) { i.addEventListener("input", upd); });
    upd();
  }

  // ------------------------------------------------------------------ soul
  var soul = null, soulUserPaused = false, viewDate = S.as_of || "2026-12-10", zoom = "maha", channel = "form";
  var curF = TOTAL, curP = P, skyTimer = 0, armView = "dome";
  // the renderer shows the scene's own emergence at the latest snapshot, else the snapshot's point
  function soulEmergence() { return curF === TOTAL ? null : window.Soul.emergenceFor(curF); }
  var soulM = mounter("#soulCanvas", function () { return { emergence: soulEmergence(), reduced: reducedMotion(), paused: soulUserPaused, view: armView }; }, function (v) {
    soul = v; v.setEmergence(soulEmergence()); showSky(); showArmView(); clearInterval(skyTimer); skyTimer = setInterval(showSky, 30000);
  });
  function unmountSoul() { soulM.unmount(); soul = null; clearInterval(skyTimer); showArmView(); }
  // the Armillary toggle: the dome overhead (default) or the whole sphere; off while the welcome porthole shows
  function showArmView() {
    var b = $("#btnArmillary"); if (!b) return;
    var full = armView === "full", next = full ? "Back to the dome overhead" : "See the whole sphere";
    b.disabled = !soul || !!hero;
    b.setAttribute("aria-pressed", String(full)); b.setAttribute("aria-label", "Armillary: " + next.toLowerCase()); b.title = next;
  }
  var PHASE = { day: "Day sky", golden: "Golden hour", night: "Night sky" };
  function skyPhase() { return window.Soul.phaseName(soul && soul.timeOfDay()); }
  function showSky() {
    var ph = skyPhase(), el = $("#hudSky"); if (!el) return;
    el.textContent = PHASE[ph] || ""; el.hidden = !ph;
    if (channel === "sky") explain("sky");
  }
  var ZOOMS = {
    life: [Date.UTC(1990, 0, 1), Date.UTC(2050, 0, 1)],
    maha: [0, 0], antar: [0, 0]
  };
  (function () {
    var sat = MD.filter(function (p) { return p.lord === "Saturn"; })[0];
    ZOOMS.maha = [sat.s, sat.e];
    var ad = dashaAt(day("2026-12-10")).ad; ZOOMS.antar = [ad.s, ad.e];
  })();
  function bandRow(lbl, periods, range) {
    var w = range[1] - range[0];
    return '<div class="track-row"><span class="lbl">' + lbl + "</span>" + periods.filter(function (p) { return p.e > range[0] && p.s < range[1]; }).map(function (p) {
      var l = Math.max(0, (p.s - range[0]) / w * 100), r = Math.min(100, (p.e - range[0]) / w * 100), c = DISC[p.lord] || "#888";
      return '<span class="band" title="' + p.lord + " " + iso(p.s) + " → " + iso(p.e) + '" style="left:' + l + "%;width:" + (r - l) + "%;background:linear-gradient(180deg," + c + "cc," + c + ");" + (LIGHT[p.lord] ? "color:#0c2a3d;text-shadow:none" : "") + '">' + ((r - l) > 6 ? p.lord : "") + "</span>";
    }).join("") + "</div>";
  }
  function renderTimeline() {
    var range = ZOOMS[zoom], w = range[1] - range[0], t0 = day(viewDate);
    var md = MD, html = bandRow("Maha", md, range);
    var ads = []; md.forEach(function (p) { if (p.e > range[0] && p.s < range[1]) ads = ads.concat(children(p, YRS[p.lord] / 120)); });
    if (zoom !== "life") html += bandRow("Antar", ads, range);
    if (zoom === "antar") { var pds = []; ads.forEach(function (a) { if (a.e > range[0] && a.s < range[1]) { var m = dashaAt(a.s + 1).md; pds = pds.concat(children(a, YRS[m.lord] * YRS[a.lord] / 14400)); } }); html += bandRow("Pratyantar", pds, range); }
    html += '<div class="track-row"><span class="lbl">Sade Sati</span>' + SADE.map(function (c) {
      var s = day(c.start), e = c.end ? day(c.end) : s + 7.5 * YEAR; if (e < range[0] || s > range[1]) return "";
      var l = Math.max(0, (s - range[0]) / w * 100), r = Math.min(100, (e - range[0]) / w * 100);
      return '<span class="band sade" style="left:' + l + "%;width:" + (r - l) + '%">' + ((r - l) > 8 ? c.start.slice(0, 4) + "–" + (c.end || "").slice(0, 4) : "") + "</span>";
    }).join("") + "</div>";
    html += '<div class="track-row" style="overflow:visible"><span class="lbl">Snapshots</span>' + SNAPS.map(function (s) {
      var x = (day(s.d) - range[0]) / w * 100; if (x < 0 || x > 100) return "";
      return '<button class="snap" type="button" style="left:' + x + '%" data-d="' + s.d + '" aria-label="Snapshot ' + s.d + ", " + esc(s.label) + ", stage " + stageLabel(window.Soul.derive(s.f).stageName) + '" title="' + s.d + " · " + esc(s.label) + '"></button>';
    }).join("") + "</div>";
    html += '<div class="playhead" style="left:' + clamp((t0 - range[0]) / w * 100, 0, 100) + '%"></div>';
    $("#tracks").innerHTML = html;
    var yrs = (range[1] - range[0]) / YEAR, step = yrs > 30 ? 10 : yrs > 8 ? 2 : yrs > 3 ? 1 : 0;
    var ticks = "";
    if (step) { for (var y = Math.ceil(new Date(range[0]).getUTCFullYear() / step) * step; Date.UTC(y, 0, 1) < range[1]; y += step) { var x = (Date.UTC(y, 0, 1) - range[0]) / w * 100; if (x >= 2 && x <= 98) ticks += '<span style="left:' + x + '%">' + y + "</span>"; } }
    else { var d0 = new Date(range[0]); for (var m = 0; m < 16; m += 2) { var tm = Date.UTC(d0.getUTCFullYear(), d0.getUTCMonth() + m + 1, 1); if (tm >= range[1]) break; var xx = (tm - range[0]) / w * 100; ticks += '<span style="left:' + xx + '%">' + iso(tm).slice(0, 7) + "</span>"; } }
    $("#ticks").innerHTML = ticks;
    $("#tracks").setAttribute("aria-valuetext", viewDate);
    $$("#tracks .snap").forEach(function (b) { b.addEventListener("click", function (e) { e.stopPropagation(); setDate(b.getAttribute("data-d")); }); });
  }
  function setDate(d) {
    viewDate = d; var t = day(d), da = dashaAt(t), f = fidAt(t), p = window.Soul.derive(f);
    var label = da ? da.md.lord + "–" + da.ad.lord + "–" + da.pd.lord : "";
    $("#hudDate").textContent = d; $("#hudDasha").textContent = label;
    var future = d > S.as_of;
    $("#scrubReadout").innerHTML = '<span class="chip info"><span class="dot"></span>' + d + "</span>" +
      (da ? '<span class="chip">' + label + "</span>" + '<span class="chip">pratyantar ' + iso(da.pd.s) + " → " + iso(da.pd.e) + "</span>" : "") +
      '<span class="chip">Sade Sati: ' + sadeAt(t) + "</span>" + (future ? '<span class="chip warn"><span class="dot"></span>Ahead of the latest snapshot: timing only</span>' : "");
    curF = f; curP = p;
    if (soul) soul.setEmergence(soulEmergence());
    updateFid(p, f);
    renderTimeline();
  }
  function updateFid(p, f) {
    $("#fidStage").textContent = stageLabel(p.stageName);
    $("#hudStage").textContent = stageLabel(p.stageName);
    var prevStage = window.Soul.derive(0.62).stageName;
    $("#fidDelta").innerHTML = f === TOTAL ? '<span class="dot"></span>' + (prevStage !== p.stageName ? "Up from " + stageLabel(prevStage) + " since 2026-07-20" : "Clearer since 2026-07-20") : '<span class="dot"></span>snapshot view';
    $("#stages").innerHTML = window.Soul.STAGES.map(function (s, i) {
      var cls = i < p.stage ? "on" : i === p.stage ? "on here" : "";
      var x = i === p.stage ? (p.emergence - i) * 100 : 50;
      return '<span class="' + cls + '" style="--x:' + clamp(x, 6, 94) + '%">' + stageLabel(s.name) + "</span>";
    }).join("");
    $("#stageText").textContent = STAGE_TEXT[p.stageName];
  }
  function scrubFromEvent(ev) {
    var r = $("#tracks").getBoundingClientRect(), u = clamp((ev.clientX - r.left) / r.width, 0, 1), range = ZOOMS[zoom];
    setDate(iso(range[0] + u * (range[1] - range[0])));
  }
  var curve = P.curve;
  var CH = [
    ["form", "Texture and form"], ["base", "Base colour"], ["shift", "Colour shift"], ["rhythm", "Rhythm"],
    ["sound", "Sound"], ["metal", "Metal sheen"], ["sky", "Sky"], ["clarity", "Clarity"], ["familiar", "Familiar"]
  ];
  function hop(a, b) { return '<div class="hop"><span><b>' + a + "</b>" + (b ? '<br><span class="dim">' + b + "</span>" : "") + "</span></div>"; }
  function sw(c) { return '<span class="swatch" style="background:' + c + '"></span>'; }
  function explain(ch) {
    channel = ch; var p = curP, f = p.total;
    $$("#channelList button").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-ch") === ch); });
    var sym = ((val("symbol.active") || []).map(function (s) { return s.id; })).filter(function (x, i, a) { return a.indexOf(x) === i; });
    var B = {
      form: "<h3>Texture and form</h3>" + '<div class="trace">' +
        hop("PAS " + esc(pasShape(val("pas.formula"))), "E-I " + val("pas.ei.primitive") + " " + val("pas.ei.compensation") + " " + val("pas.ei.modification") + " · R-F " + val("pas.rf.primitive") + " " + val("pas.rf.compensation") + " " + val("pas.rf.modification") + " · A-U " + val("pas.au.primitive") + " " + val("pas.au.compensation") + " " + val("pas.au.modification")) +
        hop("RAADS-R sensory motor", "below its published cut point, so the surface stays smooth rather than grained") +
        hop("Form resolution: " + clarityWord(p.curve), "how far a form condenses out of the blob at this clarity") +
        hop("Symbols called up", sym.slice(0, 8).join(", ")) + "</div>",
      base: "<h3>Base colour</h3>" + '<div class="trace">' +
        hop(sw("#2e3a7a") + " Key light: Saturn mahadasha", "nilanjana, blue-black collyrium · from Saturn's natal place") +
        hop(sw("#8fb9b5") + " Rim light: lagna Meena", "colour of the fish, sea-pale · the dawn behind the soul") +
        hop(sw("#6b6f80") + " Accent: Moon in Shatabhisha", "the birth star's lord, Rahu: smoke") + "</div>",
      shift: "<h3>Colour shift</h3>" + '<div class="trace">' +
        hop(sw("#efe8ff") + " Antardasha Mars", "middle halo, lightning, 22°, until 2027-08-28") +
        hop(sw("#2e3a7a") + " Pratyantardasha Saturn", "shares its lord with the mahadasha, so it merges into the key light (+0.1)") +
        hop("Next: Mercury from 2027-02-06", "the small halo crossfades over the last 15% of the window") +
        hop("Sade Sati, setting (2nd)", "Saturn in Meena, the lagna sign; the phase ends 2028-02-23") + "</div>",
      rhythm: "<h3>Rhythm</h3>" + '<div class="bars">' + ["behavior", "attitude", "desire", "global"].map(function (k) { return meter("SOI-R " + k, (val("soir." + k) - 1) / 8, "sky"); }).join("") +
        meter("Borderline coordinate", val("borderline.coordinate")) + "</div>" +
        '<p class="small muted" style="margin-top:10px">The pulse steadies as clarity grows; at the ' + stageLabel(p.stageName) + " stage it barely drifts.</p>",
      sound: "<h3>Sound</h3>" + '<div class="bars">' + ["Eve", "Helen", "Mary", "Sophia"].map(function (n, i) { return meter("Anima: " + n, val("anima_animus.anima.stage." + (i + 1))); }).join("") +
        ["anxiety", "depressive", "autistic_overlap", "narcissistic"].map(function (k) { return meter("State: " + k.replace("_", " "), val("borderline.states." + k), "leaf"); }).join("") + "</div>" +
        '<p class="small muted" style="margin-top:10px">More voices join and the drone opens up as clarity grows; at the ' + stageLabel(p.stageName) + " stage it is nearly in tune.</p>",
      metal: "<h3>Metal sheen</h3>" + '<div class="trace">' + hop(sw("#7f8796") + " Lead, from Saturn", "the mahadasha lord's metal") + hop(sw("#8d8a88") + " Iron, from Mars", "the antardasha lord's metal") +
        hop("Sheen: " + word(p.sheen), "the metal sharpens with clarity; its own colour shows once the figure has formed") + "</div>",
      sky: "<h3>Sky</h3>" + '<div class="trace">' +
        hop("Time of day" + (skyPhase() ? ": " + esc(PHASE[skyPhase()].toLowerCase()) : ""), "the real Sun over the birth place, now: cobalt by day, a big red sun in an amber sky at sunrise and sunset, slate teal at night") +
        hop(sw(skyPhase() === "day" ? "#b3261e" : "#e8b44a") + " The armillary", "your own birth sky from Astrolog, drawn as the dome of the firmament overhead and turning with the real sky; the Armillary button shows the whole sphere") +
        hop("Rings red by day, gold by night", "the zodiac and planet glyphs are in Astrolog's colours") +
        hop("The Moon", "at its real place and phase, now") + hop("The Eye-moon", "a vast pale moon engraved with sweeping bands and an eye, washed into the day sky") +
        hop("Natal sky, Lahiri", "Asc Meena 24°29′: the lagna's dawn on the horizon behind the soul") + hop("Natal Moon", "Kumbha in Shatabhisha, a waxing crescent") +
        hop("Ketu at 240°", "a dark ring below the horizon on the left") + hop("Saturn's ghost ring", "on the horizon behind the soul: Sade Sati setting phase") + "</div>",
      clarity: "<h3>Clarity: " + stageLabel(p.stageName) + "</h3>" + '<p class="small muted">Every module adds to how far the soul has emerged; the better measured a module, the more it adds.</p>' + '<div class="bars">' +
        Object.keys(W).map(function (m) { return '<div class="b"><span>' + NAMES[m] + "</span>" + tube(FID[m].F, "thin") + '<span class="v">' + clarityWord(FID[m].F) + "</span></div>"; }).join("") + "</div>",
      familiar: "<h3>Familiar: a white tigress</h3>" + '<div class="trace">' + hop("Operative figure: " + val("anima_animus.figure.operative"), "decided by your own presentation, toward masculine") +
        hop("Species from the 7th point", "Kanya 24°29′, Chitra pada 1: the yoni is the female tiger") +
        hop("White coat", "albedo, from the Sade Sati setting phase") + hop("Facing", "positive face, introverted carrier: she lies still in front of the soul, facing it") +
        hop("Strongest stage: Helen", "face " + val("anima_animus.anima.face")) +
        hop("Carrier: inferior function " + esc(val("anima_animus.type.inferior")), "the least-deployed of the eight type modes") + "</div>"
    };
    $("#explainBody").innerHTML = B[ch] || "";
  }
  function polarityWords() {
    var g = val("anima_animus.polarity.gap"), sf = val("anima_animus.polarity.self"), ob = val("anima_animus.polarity.observer");
    if (g == null) return "not rated yet";
    return sf > ob ? "you see yourself as more feminine than your observer does" : sf < ob ? "you see yourself as more masculine than your observer does" : "you and your observer see you alike";
  }
  function familiarCard() {
    var st = ["Eve", "Helen", "Mary", "Sophia"], stx = ["physical power", "action", "word", "meaning"];
    $("#familiarCard").innerHTML = '<div class="row"><span class="orb aqua">' + icon("i-bubble") + '</span><div><h2 style="margin:0">Familiar: a tigress</h2><span class="small dim">The ' + esc(val("anima_animus.figure.operative")) + (val("anima_animus.figure.divergent") ? " (divergent)" : "") + ", from Chitra pada 1 · white · facing the soul</span></div></div>" +
      '<div class="grid c2" style="gap:14px;margin-top:14px"><div><div class="caption">Anima</div><div class="bars" style="margin-top:6px">' + st.map(function (n, i) { var v = val("anima_animus.anima.stage." + (i + 1)); return '<div class="b" style="grid-template-columns:52px 1fr auto"><span>' + n + "</span>" + tube(v, "thin") + pips(v) + "</div>"; }).join("") + "</div></div>" +
      '<div><div class="caption">Animus</div><div class="bars" style="margin-top:6px">' + stx.map(function (n, i) { var v = val("anima_animus.animus.stage." + (i + 1)); return '<div class="b" style="grid-template-columns:52px 1fr auto"><span>' + n.split(" ").pop() + "</span>" + tube(v, "thin sky") + pips(v, "sky") + "</div>"; }).join("") + "</div></div></div>" +
      '<dl class="kv" style="margin-top:14px"><dt>Polarity</dt><dd>' + polarityWords() + "</dd><dt>Type</dt><dd>dominant " + esc(val("anima_animus.type.dominant")) + " · auxiliary " + esc(val("anima_animus.type.auxiliary")) + " · inferior " + esc(val("anima_animus.type.inferior")) + "</dd></dl>";
  }
  // sound: a filtered drone whose focus follows clarity (clarity-and-scene.md 3.3)
  var audio = null;
  function startSound() {
    try {
      var AC = window.AudioContext || window.webkitAudioContext; if (!AC) { toast("Sound is not available in this browser."); return false; }
      var p = curP, ac = new AC(), out = ac.createGain(), lp = ac.createBiquadFilter();
      lp.type = "lowpass"; lp.frequency.value = p.lowpass_hz; out.gain.value = 0; out.gain.linearRampToValueAtTime(0.05, ac.currentTime + 1.5);
      lp.connect(out); out.connect(ac.destination);
      var ratios = [1, 1.5, 2, 2.5, 3], oscs = [];
      for (var i = 0; i < p.voice_count; i++) { var o = ac.createOscillator(); o.type = i ? "sine" : "triangle"; o.frequency.value = 154 * ratios[i]; o.detune.value = (Math.random() * 2 - 1) * p.detune_cents; var g = ac.createGain(); g.gain.value = 1 / (i + 1.5); o.connect(g); g.connect(lp); o.start(); oscs.push(o); }
      audio = { ac: ac, oscs: oscs }; return true;
    } catch (e) { toast("Sound could not start."); return false; }
  }
  function stopSound() { if (audio) { try { audio.ac.close(); } catch (e) { } audio = null; } var b = $("#btnSound"); if (b) b.setAttribute("aria-pressed", "false"); }
  renders.soul = function (_, first) {
    if (first) {
      $("#channelList").innerHTML = CH.map(function (c) { return '<button type="button" data-ch="' + c[0] + '" aria-pressed="false">' + c[1] + "</button>"; }).join("");
      $$("#channelList button").forEach(function (b) { b.addEventListener("click", function () { explain(b.getAttribute("data-ch")); }); });
      // tap to explain: listened on the tank, so it holds if the 2D view replaces the canvas
      $("#tank").addEventListener("click", function (e) {
        if (!soul || e.target.closest("button")) return;
        var reg = soul.regionAt(e.clientX, e.clientY), r = $("#tank").getBoundingClientRect(), pr = $("#probe");
        pr.style.left = (e.clientX - r.left) + "px"; pr.style.top = (e.clientY - r.top) + "px"; pr.style.display = "block";
        setTimeout(function () { pr.style.display = "none"; }, 1200);
        var ch = reg === "armillary" || reg === "moon" || reg === "eye_moon" ? "sky" : reg;
        if (!CH.some(function (c) { return c[0] === ch; })) return;
        explain(ch); if (window.innerWidth < 1180) $("#explain").scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "start" });
      });
      $("#btnPause").addEventListener("click", function () {
        soulUserPaused = !soulUserPaused; if (soul) { if (soulUserPaused) soul.pause(); else soul.play(); }
        this.setAttribute("aria-pressed", soulUserPaused); this.innerHTML = icon(soulUserPaused ? "i-play" : "i-pause", 14).replace("<svg", '<svg style="vertical-align:-2px"') + (soulUserPaused ? " Play" : " Pause");
      });
      $("#btnSound").addEventListener("click", function () { if (audio) stopSound(); else if (startSound()) this.setAttribute("aria-pressed", "true"); });
      $("#btnArmillary").addEventListener("click", function () {
        if (!soul || hero) return;
        armView = armView === "full" ? "dome" : "full"; soul.setView(armView); showArmView();
      });
      $("#btnStill").addEventListener("click", function () {
        if (!soul) return;
        soul.still().then(function (url) { download("soul-" + viewDate + ".png", url); toast("Still image saved."); });
      });
      $("#btnLoop").addEventListener("click", function () {
        var c = soul && soul.canvas;
        if (!c || !c.captureStream || typeof MediaRecorder === "undefined") { toast("Loop export needs a browser with canvas recording."); return; }
        var rec = new MediaRecorder(c.captureStream(30), { mimeType: MediaRecorder.isTypeSupported("video/webm") ? "video/webm" : "" }), chunks = [];
        rec.ondataavailable = function (e) { chunks.push(e.data); };
        rec.onstop = function () { download("soul-loop-" + viewDate + ".webm", new Blob(chunks, { type: "video/webm" }), "video/webm"); toast("Loop saved."); };
        rec.start(); toast("Recording a 4-second loop…"); setTimeout(function () { rec.stop(); }, 4000);
      });
      $$("#zoomTabs button").forEach(function (b) { b.addEventListener("click", function () { zoom = b.getAttribute("data-zoom"); $$("#zoomTabs button").forEach(function (x) { x.setAttribute("aria-selected", x === b); }); renderTimeline(); }); });
      var tr = $("#tracks"), drag = false;
      tr.addEventListener("pointerdown", function (e) { if (e.target.closest(".snap")) return; drag = true; tr.setPointerCapture(e.pointerId); scrubFromEvent(e); });
      tr.addEventListener("pointermove", function (e) { if (drag) scrubFromEvent(e); });
      tr.addEventListener("pointerup", function () { drag = false; });
      tr.addEventListener("keydown", function (e) {
        var stepDays = zoom === "life" ? 365 : zoom === "maha" ? 30 : 7;
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); setDate(addDays(viewDate, (e.key === "ArrowRight" ? 1 : -1) * stepDays * (e.shiftKey ? 10 : 1))); }
        if (e.key === "Home") setDate(iso(ZOOMS[zoom][0])); if (e.key === "End") setDate(S.as_of);
      });
      familiarCard(); explain("form"); setDate(viewDate);
      if (prefs.sound && startSound()) $("#btnSound").setAttribute("aria-pressed", "true");
    }
    soulM.mount();
  };

  // ------------------------------------------------------------------ insights (engine output, modules/insights)
  var GROUPS = [["now", "Now"], ["pattern", "Pattern"], ["relationship", "Relationship"], ["timing", "Timing"], ["next_step", "Next step"]];
  var insGroup = "all";
  renders.insights = function (_, first) {
    var I = D.insights || { groups: {} }, G = I.groups || {}, count = 0;
    GROUPS.forEach(function (g) { count += (G[g[0]] || []).length; });
    $("#navInsightCount").textContent = count || "";
    if (first) {
      $("#insTabs").innerHTML = '<button role="tab" aria-selected="true" data-g="all">All ' + count + "</button>" + GROUPS.map(function (g) { return '<button role="tab" aria-selected="false" data-g="' + g[0] + '">' + g[1] + " " + (G[g[0]] || []).length + "</button>"; }).join("");
      $$("#insTabs button").forEach(function (b) { b.addEventListener("click", function () { insGroup = b.getAttribute("data-g"); $$("#insTabs button").forEach(function (x) { x.setAttribute("aria-selected", x === b); }); renders.insights([], false); }); });
    }
    var html = "";
    GROUPS.forEach(function (g) {
      if (insGroup !== "all" && insGroup !== g[0]) return;
      var L = G[g[0]] || [];
      html += '<div class="group-head"><span class="orb s ' + (g[0] === "now" ? "leaf" : g[0] === "timing" ? "void" : g[0] === "relationship" ? "aqua" : g[0] === "next_step" ? "pearl" : "") + '">' + icon("i-insight") + '</span><h2 style="margin:0">' + g[1] + '</h2><span class="dim small">' + L.length + "</span></div>";
      if (!L.length) { html += '<div class="glass thin pad-s small muted">Nothing in this group for the latest snapshot.</div>'; return; }
      html += '<div class="grid c2">' + L.map(function (a, n) {
        var tm = a.timing, bar = "";
        if (tm && tm.start && tm.end) {
          var s0 = day(tm.start.slice(0, 10)), e0 = day(tm.end.slice(0, 10)), u = clamp((day(I.as_of || S.as_of) - s0) / (e0 - s0), 0, 1);
          bar = '<div class="timebar" aria-hidden="true"><i style="width:' + (u * 100).toFixed(1) + '%"></i><b style="left:' + (u * 100).toFixed(1) + '%"></b></div><div class="row between small dim"><span>' + tm.start.slice(0, 10) + "</span><span>" + tm.end.slice(0, 10) + "</span></div>";
        }
        return '<article class="glass pad insight' + (n === 0 && L.length > 2 ? " lead" : "") + '"><div class="row between" style="flex-wrap:nowrap;align-items:flex-start"><h3 style="margin:0">' + esc(a.title) + '</h3><span class="chip ' + (a.status === "sourced" ? "ok" : "") + '">' + esc(a.status || "") + "</span></div>" +
          "<p>" + esc(a.text) + "</p>" + (tm && tm.text ? '<p class="when"><b>When:</b> ' + esc(tm.text) + "</p>" + bar : "") +
          (a.actions && a.actions.length ? '<ul class="actions">' + a.actions.map(function (x, k) { var id = "act-" + a.id + "-" + k; return '<li><input type="checkbox" id="' + id + '"><label for="' + id + '">' + esc(x) + "</label></li>"; }).join("") + "</ul>" : "") +
          ((a.symbols || []).length ? '<div class="row" style="gap:6px">' + a.symbols.map(function (y) { return '<span class="chip info" title="' + esc(y.means) + '">' + esc(y.name || y.id) + "</span>"; }).join("") + "</div>" : "") +
          '<div class="row" style="margin-top:6px">' + (a.modules || []).map(function (m) { return '<span class="chip">' + esc(NAMES[m] || m) + "</span>"; }).join("") +
          '<span class="spacer"></span><span class="small dim">strength</span><span style="width:70px">' + tube(a.strength || 0, "thin leaf") + "</span></div>" +
          (a.basis ? '<details class="small dim"><summary style="cursor:pointer">Basis</summary><p style="margin:6px 0 0">' + esc(a.basis) + '</p><p class="mono" style="margin:4px 0 0">' + esc(a.id) + "</p></details>" : "") + "</article>";
      }).join("") + "</div>";
    });
    var sm = I.summary || {};
    html += '<p class="small dim" style="margin-top:20px">Drawn from snapshot ' + esc(I.snapshot_id || S.snapshot_id) + ".</p>";
    if ((I.unlock || []).length) html += '<div class="glass pad" style="margin-top:12px"><h3>What more exams would add</h3><ul class="list">' + I.unlock.map(function (u) { return '<li><span class="orb s pearl">' + icon("i-upload") + "</span><div><b>" + esc(u.exam) + '</b><br><span class="small dim">' + u.count + " more insight" + (u.count === 1 ? "" : "s") + '</span></div><span class="spacer"></span><a class="btn pearl small" href="' + (/chat|intake/i.test(u.exam) ? "#/uploads" : "#/exams") + '">Add</a></li>'; }).join("") + "</ul></div>";
    $("#insightList").innerHTML = html;
  };

  // ------------------------------------------------------------------ write-up
  function prevOf(m) {
    var g = (G.history || {})[m] || [];
    if (g.length) return g[g.length - 1];
    var h = (M[m] || {}).history || []; return h.length ? h[h.length - 1].values : {};
  }
  function delta(m, k) {
    var a = prevOf(m)[k], b = val(k); if (typeof a !== "number" || typeof b !== "number") return "";
    var d = b - a; if (!d) return ' <span class="dim">(unchanged)</span>';
    return ' <span class="' + (d > 0 ? "delta-up" : "delta-down") + '">(' + (d > 0 ? "up" : "down") + " since the last take)</span>";
  }
  function moved(m, k) { var a = prevOf(m)[k], b = val(k); return typeof a !== "number" || typeof b !== "number" ? "unchanged" : b > a ? "rose" : b < a ? "fell" : "held"; }
  renders.writeup = function (_, first) {
    if (!first) return;
    var sec = [];
    sec.push(["whole", "The whole profile", "<p>As of " + S.as_of + " the profile holds eight modules and the soul stands at the <b>" + stageLabel(P.stageName) + "</b> stage: a defined figure whose rare melts are shaken off at once. Since the previous snapshot (" + (S.previous_snapshot_id || "").replace(/^snap-full-synthetic-/, "") + ") QCAE, RAADS-R, SOI-R and Anima / Animus were each retaken, an observer rated polarity, the Borderline composite was run and " + (val("journal.entries_count") || 0) + " journal entries were added.</p>" +
      "<p>The strongest single reading is the PAS shape <b>" + esc(pasShape(val("pas.formula"))) + "</b>: a primitive Externalizer, Flexible and role-adaptive person who compensated on E-I and A-U and modified all three at the Contact level. Cognitive and affective empathy sit close together, RAADS-R sits below every published cut point, and the operative contrasexual figure is the anima, mostly at the Helen stage.</p>"]);
    sec.push(["timing", "Timing: dasha and Sade Sati", "<p>The running periods are <b>Saturn–Mars–Saturn</b>. The Saturn mahadasha runs 2014-01-14 to 2033-01-14, the Mars antardasha 2026-07-19 to 2027-08-28, and the Saturn pratyantardasha 2026-12-04 to 2027-02-06, followed by Mercury.</p><p>Saturn is in the <b>setting (2nd)</b> phase of Sade Sati: the current cycle began 2020-01-24 and ends 2028-02-23. The next begins 2049-03-06.</p>"]);
    sec.push(["pas", "PAS", "<p>Shape <b>" + esc(pasShape(val("pas.formula"))) + "</b>, with " + readWord(val("pas.digit_symbol")) + " on Digit Symbol. E-I: primitive " + readWord(val("pas.ei.primitive")) + ", " + readWord(val("pas.ei.compensation")) + " at the Basic level, " + readWord(val("pas.ei.modification")) + " at Contact. R-F: primitive " + readWord(val("pas.rf.primitive")) + ", " + readWord(val("pas.rf.compensation")) + " at Basic, " + readWord(val("pas.rf.modification")) + " at Contact. A-U: primitive " + readWord(val("pas.au.primitive")) + ", " + readWord(val("pas.au.compensation")) + " at Basic, " + readWord(val("pas.au.modification")) + " at Contact.</p><p>Between the 2025-06-02 and 2026-06-10 entries the R-F modification moved from uncompensated to compensated (" + esc(pasShape(prevOf("pas")["pas.formula"])) + " → " + esc(pasShape(val("pas.formula"))) + "): the adult surface on R-F acquired procedural control over an uncompensated Flexible base.</p>"]);
    sec.push(["qcae", "Empathy (QCAE)", '<div class="bars">' + [["perspective_taking", "Perspective taking", 10, 40], ["online_simulation", "Online simulation", 9, 36], ["emotion_contagion", "Emotion contagion", 4, 16], ["proximal_responsivity", "Proximal responsivity", 4, 16], ["peripheral_responsivity", "Peripheral responsivity", 4, 16]].map(function (r) { return meter(r[1], (val("qcae." + r[0]) - r[2]) / (r[3] - r[2])); }).join("") + "</div>" +
      "<p style=\"margin-top:14px\">Cognitive empathy" + delta("qcae", "qcae.cognitive") + " runs slightly ahead of affective empathy" + delta("qcae", "qcae.affective") + " on their own ranges; the two are close.</p>"]);
    sec.push(["raadsr", "RAADS-R", '<table class="data"><thead><tr><th>Subscale</th><th>Against its published cut point</th><th>Since the last take</th></tr></thead><tbody>' + [["social_relatedness", "Social relatedness", 31], ["circumscribed_interests", "Circumscribed interests", 15], ["language", "Language", 4], ["sensory_motor", "Sensory motor", 16], ["total", "Total", 65]].map(function (r) { var v = val("raadsr." + r[0]); return "<tr><td>" + r[1] + '</td><td><span class="chip ' + (v >= r[2] ? "warn" : "ok") + '"><span class="dot"></span>' + (v >= r[2] ? "at or above" : "below") + "</span></td><td>" + moved("raadsr", "raadsr." + r[0]) + "</td></tr>"; }).join("") + "</tbody></table><p style=\"margin-top:14px\">" + (function () { var above = [["social_relatedness", 31], ["circumscribed_interests", 15], ["language", 4], ["sensory_motor", 16], ["total", 65]].filter(function (r) { return val("raadsr." + r[0]) >= r[1]; }).length; return above ? "Some subscales are at or above their published cut points, as the table shows." : "Every subscale and the total are below their published cut points."; })() + "</p>"]);
    sec.push(["soir", "Sociosexual orientation (SOI-R)", '<div class="bars">' + ["behavior", "attitude", "desire", "global"].map(function (k) { return meter(k.charAt(0).toUpperCase() + k.slice(1), (val("soir." + k) - 1) / 8, "sky"); }).join("") + "</div><p style=\"margin-top:14px\">Attitude runs ahead of behavior and desire; desire runs ahead of behavior. Since the last take attitude " + moved("soir", "soir.attitude") + ", desire " + moved("soir", "soir.desire") + " and behavior " + moved("soir", "soir.behavior") + ".</p>"]);
    sec.push(["anima", "Anima / Animus", "<p>The operative figure is the <b>anima</b>, decided by your own presentation, which leans masculine; every later routing step agrees, so it is not divergent. Its weight sits mostly at the Helen stage, then Mary, with Eve and Sophia faint; its face is positive. " + polarityWords().charAt(0).toUpperCase() + polarityWords().slice(1) + ". The inferior function, " + esc(val("anima_animus.type.inferior")) + ", carries the figure; dominant " + esc(val("anima_animus.type.dominant")) + ", auxiliary " + esc(val("anima_animus.type.auxiliary")) + ".</p>"]);
    var states = ["anxiety", "depressive", "autistic_overlap", "narcissistic", "cptsd", "ptsd", "dissociative"];
    sec.push(["borderline", "Borderline composite", "<p>The composite sits <b>" + esc(word(val("borderline.coordinate"))) + "</b> on its axis. The strongest Bollas construct is the widening gyre. Contributing adjacent states:</p>" +
      '<div class="bars">' + states.map(function (k) { return meter(k.replace("_", " "), val("borderline.states." + k), "leaf"); }).join("") + "</div>" +
      '<p class="small dim" style="margin-top:10px">Fed by PAS contact, compensation, Digit Symbol and regression; SOI-R behavior and desire-behavior gap; RAADS-R social relatedness and sensory motor; QCAE contagion against perspective; Anima / Animus projection and stage; Jyotish dasha and Sade Sati.</p>']);
    sec.push(["changes", "Changes since the last snapshot", '<ul class="list">' +
      ["The soul moved from shake-off into the figure stage.", "QCAE perspective taking " + moved("qcae", "qcae.perspective_taking") + "; affective empathy " + moved("qcae", "qcae.affective") + ".", "RAADS-R total " + moved("raadsr", "raadsr.total") + " and stays below its cut point.", "SOI-R attitude " + moved("soir", "soir.attitude") + ".", "The Mars antardasha began on 2026-07-19; the Saturn pratyantardasha on 2026-12-04.", "Two cross-exam divergences were recorded, one with a note."].map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>"]);
    $("#writeup").innerHTML = '<p class="caption">Write-up · ' + S.as_of + "</p>" + sec.map(function (s) { return '<h2 id="wu-' + s[0] + '">' + s[1] + "</h2>" + s[2]; }).join("");
    $("#toc").innerHTML = sec.map(function (s) { return '<a href="#/writeup" data-wu="' + s[0] + '">' + s[1] + "</a>"; }).join("");
    $$("#toc a").forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); $("#wu-" + a.getAttribute("data-wu")).scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth" }); }); });
    $("#btnMd").addEventListener("click", function () {
      var md = "# Write-up, " + S.as_of + "\n\n" + sec.map(function (s) { var d = document.createElement("div"); d.innerHTML = s[2]; return "## " + s[1] + "\n\n" + d.textContent.replace(/\s+\n/g, "\n").trim(); }).join("\n\n") + "\n";
      download("write-up-" + S.as_of + ".md", md, "text/markdown");
    });
  };

  // ------------------------------------------------------------------ profile
  var profView = "cards";
  function moduleSummary(m) {
    switch (m) {
      case "jyotish": return "Lagna " + val("jyotish.lagna") + " · Moon " + val("jyotish.moon_sign") + " · " + val("jyotish.mahadasha") + "–" + val("jyotish.antardasha") + "–" + val("jyotish.pratyantardasha");
      case "pas": return "Shape " + esc(pasShape(val("pas.formula"))) + " · " + readWord(val("pas.digit_symbol"));
      case "qcae": return "Cognitive slightly ahead of affective · both " + word(((val("qcae.cognitive") - 19) / 57 + (val("qcae.affective") - 12) / 36) / 2);
      case "raadsr": return "Below every published cut point";
      case "soir": return "Attitude ahead of desire and behavior";
      case "anima_animus": return "Operative " + val("anima_animus.figure.operative") + " · mostly Helen · face " + val("anima_animus.anima.face");
      case "journal": return (val("journal.entries_count") || 0) + " entries over " + Math.round((val("journal.span_days") || 0) / 30.4) + " months";
      case "borderline": return "Composite " + esc(word(val("borderline.coordinate"))) + " · widening gyre strongest";
    }
    return "";
  }
  function cards() {
    return '<div class="grid c2">' + Object.keys(W).map(function (m) {
      var f = FID[m], comp = [["Coverage", f.C], ["Retakes", f.R], ["Consistency", f.K], ["Confidence", f.Q]];
      return '<article class="glass pad module-card"><div class="head"><span class="orb ' + (ORB[m] || "") + '">' + icon(ICON[m] || "i-exam") + '</span><div><h3 style="margin:0">' + NAMES[m] + '</h3><span class="small dim">' + (lastObserved(m) ? "last " + lastObserved(m) : "") + (f.n ? " · " + f.n + (m === "jyotish" ? " time sources" : " takes") : "") + '</span></div><div class="f">' + pips(f.F) + '<div class="caption" style="margin-top:4px">' + clarityWord(f.F) + "</div></div></div>" +
        '<div class="small muted">' + moduleSummary(m) + "</div>" +
        '<div class="ingredients">' + comp.map(function (c) { return "<span>" + c[0] + "</span>" + (c[1] == null ? '<span class="dim">inherited</span><span></span>' : tube(c[1], "thin") + '<span class="v">' + word(c[1]) + "</span>"); }).join("") + "</div></article>";
    }).join("") + "</div>";
  }
  function tree() {
    // stations as proposed in docs/audit/tree-of-life.md section 3.1 (as found); Hod also takes journal intake (section 4 proposal); Hod also holds the Babylonian reading (tree-council-4)
    var N = [
      ["Keter", 50, 6, "Inputs", null], ["Chokhmah", 82, 17, "Jyotish", "jyotish"], ["Binah", 18, 17, "PAS", "pas"],
      ["Chesed", 82, 40, "QCAE", "qcae"], ["Gevurah", 18, 40, "RAADS-R", "raadsr"], ["Tiferet", 50, 51, "Borderline", "borderline"],
      ["Netzach", 82, 67, "SOI-R", "soir"], ["Hod", 18, 67, "Babylonian sky; chat + journal", "journal"], ["Yesod", 50, 79, "Anima / Animus", "anima_animus"], ["Malkhut", 50, 94, "Profile, soul, write-up", null]
    ];
    var E = [[0, 1], [0, 2], [0, 5], [1, 2], [1, 3], [1, 5], [2, 4], [2, 5], [3, 4], [3, 5], [3, 6], [4, 5], [4, 7], [5, 6], [5, 7], [5, 8], [6, 7], [6, 8], [6, 9], [7, 8], [7, 9], [8, 9]];
    var svg = '<svg viewBox="0 0 100 100" style="width:100%;max-height:640px" role="img" aria-label="Modules arranged on the Tree of Life with their clarity">' +
      E.map(function (e) { var a = N[e[0]], b = N[e[1]]; return '<line x1="' + a[1] + '" y1="' + a[2] + '" x2="' + b[1] + '" y2="' + b[2] + '" stroke="currentColor" stroke-opacity=".22" stroke-width=".5"/>'; }).join("") +
      N.map(function (n) {
        var f = n[4] ? FID[n[4]].F : n[0] === "Malkhut" ? TOTAL : 1, r = 6.2, c = 2 * Math.PI * (r + 1.2);
        return '<a href="' + (n[4] ? "#/exams" : n[0] === "Keter" ? "#/welcome" : "#/soul") + '"><g transform="translate(' + n[1] + "," + n[2] + ')">' +
          '<circle r="' + (r + 1.2) + '" fill="none" stroke="rgba(11,64,95,.15)" stroke-width="1.2"/>' +
          '<circle r="' + (r + 1.2) + '" fill="none" stroke="#36d0c8" stroke-width="1.2" stroke-dasharray="' + (c * f).toFixed(2) + " " + c.toFixed(2) + '" transform="rotate(-90)" stroke-linecap="round"/>' +
          '<circle r="' + r + '" fill="url(#g-mark)" stroke="#0b78b2" stroke-opacity=".4" stroke-width=".3"/>' +
          '<ellipse cx="0" cy="' + (-r * 0.45) + '" rx="' + (r * 0.7) + '" ry="' + (r * 0.38) + '" fill="#fff" opacity=".6"/>' +

          '<text y="' + (r + 4.6) + '" text-anchor="middle" font-size="2.6" font-weight="600" fill="currentColor">' + n[3] + "</text>" +
          '<text y="' + (r + 7.4) + '" text-anchor="middle" font-size="2.1" fill="currentColor" opacity=".7">' + n[0] + "</text></g></a>";
      }).join("") + "</svg>";
    return '<div class="glass pad" style="color:var(--ink)">' + svg + '<p class="small dim" style="margin:0">Stations follow the proposed assignment in the Tree of Life audit. The fuller the ring around a sphere, the clearer that module is in the image.</p></div>';
  }
  renders.profile = function (_, first) {
    if (first) {
      $$("#profTabs button").forEach(function (b) { b.addEventListener("click", function () { profView = b.getAttribute("data-view"); $$("#profTabs button").forEach(function (x) { x.setAttribute("aria-selected", x === b); }); $("#profMain").innerHTML = profView === "tree" ? tree() : cards(); }); });
    }
    $("#profMain").innerHTML = profView === "tree" ? tree() : cards();
    // what to take next: gains from the fidelity formula with one more take (T_m respected)
    function gain(m, nf) { return W[m] * (nf - FID[m].F); }
    var steps = [
      { m: "pas", t: "Retake PAS", d: nextRetake("pas"), g: gain("pas", Fm(1, Rn(3), FID.pas.K, FID.pas.Q)), href: "#/exam/pas" },
      { m: "anima_animus", t: "Retake Anima / Animus", d: nextRetake("anima_animus"), g: gain("anima_animus", Fm(1, Rn(3), FID.anima_animus.K, FID.anima_animus.Q)), href: "#/exam/anima" },
      { m: "journal", t: "Add about 30,000 more words of writing", d: "Journal coverage rises with word count", g: gain("journal", Fm(1 - Math.exp(-78000 / 20000), 1, .5, .694)), href: "#/uploads" },
      { m: "qcae", t: "Retake QCAE", d: nextRetake("qcae"), g: gain("qcae", Fm(1, Rn(4), FID.qcae.K, FID.qcae.Q)), href: "#/exam/qcae" },
      { m: "raadsr", t: "Finish the RAADS-R retake", d: nextRetake("raadsr"), g: gain("raadsr", Fm(1, Rn(4), FID.raadsr.K, FID.raadsr.Q)), href: "#/exam/raadsr" }
    ].sort(function (a, b) { return b.g - a.g; });
    $("#nextIntro").textContent = "The soul is at the " + stageLabel(P.stageName) + " stage; manifest comes next. The steps are ordered by how much each would clear the image; the more bubbles, the bigger the lift.";
    var gmax = Math.max.apply(null, steps.map(function (s) { return s.g; }));
    $("#nextSteps").innerHTML = steps.map(function (s) {
      return '<div class="next-step"><span class="orb s ' + (ORB[s.m] || "") + '">' + icon(ICON[s.m] || "i-exam") + '</span><div><b>' + esc(s.t) + '</b><br><span class="small dim">' + esc(s.d) + '</span></div><a class="btn pearl small" href="' + s.href + '" aria-label="' + esc(s.t) + ", " + (s.g / gmax > .66 ? "large" : s.g / gmax > .33 ? "medium" : "small") + ' lift">' + pips(s.g / gmax, "lift") + "</a></div>";
    }).join("");
    var cv = valsOf("consistency");
    $("#consistencyBox").innerHTML = '<p class="small muted">Checked: ' + Object.keys(cv).filter(function (k) { return k.indexOf("consistency.score.") === 0 && k !== "consistency.score.total"; }).map(function (k) { var e = k.slice(18); e = { pasq: "pas", pasqb: "pas" }[e] || e; return NAMES[e] || e; }).join(", ") + ".</p>" + '<ul class="list">' +
      (cv["consistency.divergences"] || []).map(function (d) {
        return '<li><span class="orb s ' + (d.explanation ? "leaf" : "pearl") + '">' + icon(d.explanation ? "i-check" : "i-chat") + '</span><div><b>' + d.items.map(function (i) { return esc(typeof i === "string" ? i : (NAMES[i.exam] || i.exam) + " item " + i.item); }).join(" · ") + '</b><br><span class="small dim">' + (d.magnitude >= .67 ? "far apart" : d.magnitude >= .34 ? "apart" : "slightly apart") + (d.explanation ? " · “" + esc(d.explanation) + "”" : " · no note yet") + "</span></div>" + (d.explanation ? "" : '<span class="spacer"></span><button class="btn pearl small" type="button" data-toast="A note box opens beside both answers.">Add a note</button>') + "</li>";
      }).join("") + "</ul>" +
      '<p class="small dim" style="margin:10px 0 0">' + (D.overlaps || []).length + " overlapping questions are registered across the exams.</p>";
    var rows = [];
    Object.keys(M).forEach(function (m) {
      var mod = M[m]; if (!mod.observation) return;
      (mod.history || []).concat([{ observation: mod.observation }]).forEach(function (h) { var o = h.observation; rows.push([(o.observed_at || "").slice(0, 10), NAMES[m] || m, o.instrument || "", o.rater || o.source || "", o.confidence]); });
    });
    rows.sort(function (a, b) { return a[0] < b[0] ? 1 : -1; });
    $("#obsTable").innerHTML = "<thead><tr><th>Date</th><th>Module</th><th>Instrument</th><th>By</th></tr></thead><tbody>" + rows.map(function (r) { return "<tr><td>" + r[0] + "</td><td>" + esc(r[1]) + "</td><td>" + esc(r[2]) + "</td><td>" + esc(r[3]) + "</td></tr>"; }).join("") + "</tbody>";
    $("#obsCount").textContent = rows.length + " observations across " + Object.keys(W).length + " modules.";
  };

  // ------------------------------------------------------------------ settings
  renders.settings = function (_, first) {
    if (!first) return;
    renders.profile([], !rendered.profile); rendered.profile = true;
    $("#btnProfileJson").addEventListener("click", function () { download("universal-profile-" + S.as_of + ".json", JSON.stringify(S, null, 2), "application/json"); toast("Profile saved as JSON."); });
  };

  // ------------------------------------------------------------------ boot
  applyPrefs();
  renders.insights([], true); rendered.insights = true; // fills the nav count
  renders.exams(); rendered.exams = true;
  route();
})();
