/* explorer.js -- the Pole Sphere explorer (docs/design/polar-axes.md section d; polar-spec.json
   "explorer"). Plain JavaScript and WebGL2, classic scripts, no build step. Data: the bundled sample
   (sample/sample.js), a file the owner picks or drops, or ?data=URL when served over http.

   State lives in one object (window.EXPLORER, read by the headless test). The lines, frame, rule and
   key all come from the export; the in-page scorer (js/scorer.js) works out positions for any as-of date. */
(function () {
  "use strict";
  const PX = window.PX, G = PX.gl, R3 = G.R3, D = PX.data;
  const $ = (id) => document.getElementById(id);
  const DAY = D.DAY;
  const SHAPES = ["circle", "square", "triangle", "diamond", "plus", "triangle down"];
  const SEL_COLOURS = ["#ffffff", "#ff7a7a", "#5fb4ff", "#ffd84d", "#c39bff"];
  const BIRTH_RAMP = ["#4b2a86", "#3b5ba5", "#2a8c8c", "#6cbf5a", "#e8d84a"];
  const NARROW = 900;  // px: below this the side panels start hidden and open over the scene (explorer.css)
  const SPHERE_MAX = 1.541;  // rule.sphere_view.max_radius, read from the export when present

  const S = (window.EXPLORER = {
    doc: null, model: null, people: [], source: "",
    asOfMs: 0, asOfIso: "", minMs: 0, maxMs: 0,
    view: { kind: "group", id: "T1" }, lastFrameBasis: R3.ident(),
    basisFrom: R3.ident(), basisTo: R3.ident(), camFrom: null, camTo: null, anim: null,
    hue: "line:MF", size: "answers", shape: "sex_at_birth", opacity: "auto", isolate: "", split: "",
    mode: "cloud", selected: [], hover: -1, focusLine: null,
    allLines: false, trails: true, trailsAll: false, spikesAll: true, ghosts: true, haze: "auto",
    contextOn: true, hoverLine: null, interacting: false, timeLines: null, timeAxis: "birth",
    f: null, markers: [], dirsOverride: null, pca: null,
    shown: [], placed: [], screen: [], posFrom: new Map(), posTo: new Map(), place: new Map(),
    readoutOpen: {},
    checks: { vectors: null, takes: { checked: 0, total: 0, differ: 0, examples: [] } },
    ready: false, refused: false, frames: 0,
  });
  PX.app = { S };

  // ---------------------------------------------------------------- small helpers
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mean = (a) => (a.length ? a.reduce((s, v) => s + v, 0) / a.length : null);
  const fmt = (v, n) => (v === null || v === undefined ? "–" : (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(n === undefined ? 2 : n));
  const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
  function esc(s) { return String(s === null || s === undefined ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }
  function status(t) { $("status").textContent = t; }
  function showMsg(t) { const m = $("msg"); m.textContent = t; m.hidden = !t; }
  function lightText(hex) { return G.rgbHex(G.mix(G.hexRgb(hex), [1, 1, 1], 0.4)); }

  function lineColour(id, p) {
    const L = S.model.line[id] || S.viewLine(id);
    const a = G.hexRgb(L.colour_a || "#1F8A8A"), b = G.hexRgb(L.colour_b || "#D99A1E"), c = G.hexRgb(L.colour_centre || "#A0A0A0");
    if (p === null || p === undefined) return [0.33, 0.35, 0.38];
    return p < 0 ? G.mix(c, a, clamp(-p, 0, 1)) : G.mix(c, b, clamp(p, 0, 1));
  }
  function ramp(stops, t) {
    t = clamp(t, 0, 1) * (stops.length - 1);
    const i = Math.min(stops.length - 2, Math.floor(t));
    return G.mix(G.hexRgb(stops[i]), G.hexRgb(stops[i + 1]), t - i);
  }
  PX.app.lineColour = lineColour;
  PX.app.fmt = fmt;
  PX.app.esc = esc;
  PX.app.lightText = lightText;

  // the PAS view's lines carry no colours of their own: they take the frame's pole pair
  S.viewLine = function (id) {
    for (const v of S.model.views) for (const l of v.lines) if (l.id === id) {
      const f = S.model.lines[0];
      return Object.assign({ colour_a: f.colour_a, colour_b: f.colour_b, colour_centre: f.colour_centre }, l);
    }
    return null;
  };
  function lineDef(id) { return id === "TIME" ? timeDef() : S.model.line[id] || S.viewLine(id); }
  PX.app.lineDef = lineDef;

  // ---------------------------------------------------------------- loading
  function boot() {
    wireStatic();
    const q = new URLSearchParams(location.search);
    const url = q.get("data");
    if (url && /^https?:$/.test(location.protocol)) {
      status("loading " + url + " …");
      fetch(url).then((r) => { if (!r.ok) throw new Error("HTTP " + r.status); return r.blob(); })
        .then((b) => D.readFileChunked(b, (n, tot) => status("reading " + url + ": " + Math.round(n / 1048576) + " of " + Math.round(tot / 1048576) + " MB …"))
          .catch((e) => { throw new Error(D.readError(e, { name: url, size: b.size })); }))
        .then((r) => { S.droppedBehind = r.dropped; start(r.doc, url); })
        .catch((e) => { showMsg("Could not load " + url + ": " + e.message + "\nShowing the bundled sample instead."); loadSample(); });
    } else {
      if (url) showMsg("?data= works only when the page is served over http; opened from disk, use Open file… or drop a file.\nShowing the bundled sample.");
      loadSample();
    }
  }
  function loadSample() {
    S.droppedBehind = 0;
    if (window.EXPLORER_SAMPLE) return start(window.EXPLORER_SAMPLE, "bundled sample");
    status("loading the bundled sample (sample/sample.js) …");
    const s = document.createElement("script");
    s.src = "sample/sample.js";
    s.onload = () => { if (window.EXPLORER_SAMPLE) start(window.EXPLORER_SAMPLE, "bundled sample (sample/sample.js)"); };
    s.onerror = () => {
      showMsg("The bundled sample (sample/sample.js) is not there. Open an export with Open file… or drop one on the page.\n" +
        "To make it: cd modules && python3 -m polar synth -n 12 --seed 313 --behind none -o /tmp/polar-sample.json --js ../tools/explorer/sample/sample.js");
      if (!S.ready) { $("source").textContent = "no file open"; status("no file open: the bundled sample (sample/sample.js) is not there"); }
    };
    document.head.appendChild(s);
  }
  // read a picked or dropped file in pieces (data.js readFileChunked): no browser string limit on the file
  function loadFile(file) {
    const mb = Math.round(file.size / 1048576);
    const was = S.ready ? S.source : "";
    const keep = was ? "; still showing " + was : "";
    status("reading " + file.name + " (" + mb + " MB) …");
    S.loading = file.name;
    D.readFileChunked(file, (n, tot) => status("reading " + file.name + ": " + Math.round(n / 1048576) + " of " + mb + " MB …")).then(
      (r) => {
        S.loading = null;
        S.droppedBehind = r.dropped;
        start(r.doc, file.name, file.size);
      },
      (e) => {
        S.loading = null;
        const m = D.readError(e, file);
        showMsg("Could not read " + file.name + ": " + m + (was ? "\nStill showing " + was + "." : ""));
        status("could not read " + file.name + keep);
      });
  }

  // refuse a file: clear the stage and the panels, say which file and why
  function refuse(label, text) {
    S.ready = false;
    S.refused = true;
    S.refusedLabel = label;
    S.place = new Map(); S.screen = []; S.labelBoxes = []; S.lineEnds = []; S.selected = [];
    S.scene.resize();
    S.scene.begin();
    $("readout").innerHTML = ""; S.readoutHtml = "";
    $("hover").hidden = true;
    $("hint").hidden = true;
    ["person", "lines", "list", "parallel", "legend"].forEach((t) => { $("tab-" + t).innerHTML = "<p class='note'>Nothing drawn: " + esc(label) + " was refused (see Check).</p>"; });
    ["groupBtns", "viewBtns", "freePick", "timePick", "filters", "markers"].forEach((id) => { $(id).innerHTML = ""; });
    $("source").textContent = "refused: " + label;
    $("genBadge").hidden = true;
    showMsg(text);
    status("refused " + label + ": nothing is drawn");
    // the Check tab shows why
    document.querySelectorAll("#tabs button").forEach((x) => x.classList.toggle("on", x.dataset.tab === "check"));
    document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("on", t.id === "tab-check"));
    S.tab = "check";
    PX.panels.check();
  }
  PX.app.refuse = refuse;

  function start(doc, label, bytes) {
    const t0 = performance.now();
    showMsg("");
    const was = S.ready ? S.source : "";
    const cannot = (m) => {
      showMsg("Could not open " + label + ": " + m + (was ? "\nStill showing " + was + "." : ""));
      status("could not open " + label + (was ? "; still showing " + was : ""));
    };
    try { D.checkDoc(doc); } catch (e) { cannot(e.message); return; }
    let model;
    try { model = new PX.Scorer.Model(doc); } catch (e) { cannot("the export's rule or key could not be read: " + e.message); return; }
    const tv = model.runTestVectors();
    S.checks.vectors = tv;
    S.checks.takes = { checked: 0, total: 0, differ: 0, examples: [], done: false };
    S.doc = doc; S.model = model; S.source = label;
    if (tv.errors.length) {
      refuse(label, "Refusing to draw " + label + ": the rule's test vectors do not come out with the page's scorer.\n" + tv.errors.join("\n"));
      return;
    }
    S.refused = false;
    S.refusedLabel = null;
    S.people = doc.people.map((p, i) => D.prepPerson(model, p, i));
    S.maxMs = D.msOf(doc.export.as_of) || Date.now();
    let mn = Infinity;
    S.people.forEach((p) => { if (p.firstMs !== null && p.firstMs < mn) mn = p.firstMs; });
    S.minMs = isFinite(mn) ? Math.floor(mn / DAY) * DAY : S.maxMs - 365 * DAY;
    const nd = Math.max(1, Math.round((S.maxMs - S.minMs) / DAY));
    $("asof").max = String(nd);
    $("asof").value = String(nd);
    S.f = emptyFilters();
    S.selected = []; S.hover = -1; S.markers = []; S.dirsOverride = null; S.pca = null; S.focusLine = null; S.timeRangeCache = null;
    S.view = { kind: "group", id: model.defaultTriad };
    S.hue = model.line.MF ? "line:MF" : "line:" + model.lineIds[0];
    buildControls();
    setAsOf(S.maxMs, true);
    const e = doc.export;
    $("source").textContent = label + " · " + S.people.length.toLocaleString() + " people · as of " + e.as_of.slice(0, 10) +
      " · " + [e.key_version, e.frame_version, e.rule_version, e.lines_version, e.views_version].filter(Boolean).join(", ");
    $("genBadge").hidden = !e.generated;
    S.loadMs = Math.round(performance.now() - t0);
    snapView(S.view, true);
    S.ready = true;
    PX.panels.all();
    verifyTakes();
  }

  // the scorer's positions at every take date, against the export's own (spec explorer step 2)
  function verifyTakes() {
    const c = (S.checks.takes = { checked: 0, total: 0, differ: 0, examples: [], done: false });
    const jobs = [];
    S.people.forEach((p) => (p.raw.takes || []).forEach((t) => jobs.push([p, t])));
    c.total = jobs.length;
    let k = 0;
    const F = ["placed", "position", "answered", "shown", "coverage", "confidence", "one_sided"];
    const step = () => {
      const end = Math.min(jobs.length, k + 400);
      for (; k < end; k++) {
        const [p, t] = jobs[k];
        const r = S.model.score(p.rows, t.as_of, { behind: false, ghosts: true, views: true });
        let bad = null;
        for (const id of S.model.lineIds) {
          const a = r.lines[id], b = t.lines[id];
          if (!b) continue;
          for (const f of F) {
            if (a[f] !== b[f] && !(typeof a[f] === "number" && typeof b[f] === "number" && Math.abs(a[f] - b[f]) <= 2e-4)) { bad = id + " " + f + ": page " + a[f] + ", export " + b[f]; break; }
          }
          if (bad) break;
        }
        if (!bad && t.sphere) {
          const x = r.sphere.x, y = t.sphere.x;
          if ((x === null) !== (y === null) || (x && x.some((v, i) => Math.abs(v - y[i]) > 2e-4))) bad = "sphere x: page " + JSON.stringify(x) + ", export " + JSON.stringify(y);
        }
        if (!bad && t.views) for (const v in t.views) for (const l in t.views[v].lines) {
          if (r.views[v] && r.views[v].lines[l].position !== t.views[v].lines[l].position) bad = v + " " + l + " position";
        }
        c.checked++;
        if (bad) { c.differ++; if (c.examples.length < 10) c.examples.push(p.id + " at " + t.as_of + ": " + bad); }
      }
      status(k < jobs.length ? "checking the export's takes against the page's scorer: " + k + " of " + jobs.length : checkStatus());
      if (k < jobs.length) setTimeout(step, 0); else { c.done = true; PX.panels.check(); }
    };
    setTimeout(step, 30);
  }
  function checkStatus() {
    const c = S.checks.takes;
    return c.differ ? c.differ + " of " + c.checked + " takes differ from the export (see Check)" : "all " + c.checked + " takes equal the export's numbers";
  }

  // ---------------------------------------------------------------- as-of
  function setAsOf(ms, quiet) {
    S.asOfMs = Math.min(ms, S.maxMs);
    S.asOfIso = S.asOfMs >= S.maxMs ? S.doc.export.as_of : D.endOfDayIso(S.asOfMs);
    $("asofLabel").textContent = S.asOfIso.slice(0, 10) + (S.asOfMs >= S.maxMs ? " (export)" : "");
    const t0 = performance.now();
    S.people.forEach((p) => {
      p.cur = D.withGathered(p.raw, S.model.score(p.rows, S.asOfIso, { behind: false }), S.asOfIso);
      p.nAns = p.cur.latestCount;
      p.age = D.age(p.birthMs, S.asOfMs);
    });
    S.markers.forEach((m) => { m.sc = groupScore(m.members); });
    S.scoreMs = Math.round(performance.now() - t0);
    if (S.view.kind === "pca") S.pca = null;
    if (!quiet) { relayout(300); PX.panels.all(); }
  }
  PX.app.setAsOf = setAsOf;

  // ---------------------------------------------------------------- filters
  function emptyFilters() {
    return { birthFrom: "", birthTo: "", ageMin: "", ageMax: "", cats: {}, ownMin: "", ownMax: "", partMin: "", partMax: "",
      takeFrom: "", takeTo: "", answersMin: "", confMin: 0, brushes: {}, brushFilter: false };
  }
  S.catFields = D.catFields();
  function passFilters(p) {
    const f = S.f;
    if (f.birthFrom && (!p.birthDate || p.birthDate < f.birthFrom)) return false;
    if (f.birthTo && (!p.birthDate || p.birthDate > f.birthTo)) return false;
    if (f.ageMin !== "" && (p.age === null || p.age < +f.ageMin)) return false;
    if (f.ageMax !== "" && (p.age === null || p.age > +f.ageMax)) return false;
    for (const fid in f.cats) {
      const ex = f.cats[fid];
      if (ex.size && ex.has(S.catFields.find((c) => c.id === fid).get(p))) return false;
    }
    const own = typeof p.ownPresentation === "number" ? p.ownPresentation : null;
    if (f.ownMin !== "" && (own === null || own < +f.ownMin)) return false;
    if (f.ownMax !== "" && (own === null || own > +f.ownMax)) return false;
    const pp = typeof p.filters.partner_presentation === "number" ? p.filters.partner_presentation : null;
    if (f.partMin !== "" && (pp === null || pp < +f.partMin)) return false;
    if (f.partMax !== "" && (pp === null || pp > +f.partMax)) return false;
    if (f.takeFrom || f.takeTo) {
      const lo = f.takeFrom ? D.msOf(f.takeFrom + "T00:00:00Z") : -Infinity, hi = f.takeTo ? D.msOf(f.takeTo + "T23:59:59Z") : Infinity;
      if (!p.takeMs.some((t) => t >= lo && t <= hi && t <= S.asOfMs)) return false;
    }
    if (f.answersMin !== "" && p.nAns < +f.answersMin) return false;
    if (f.brushFilter && !passBrushes(p)) return false;
    return true;
  }
  function passBrushes(p) {
    const b = S.f.brushes;
    for (const id in b) {
      const l = p.cur.lines[id] || viewLineScore(p.cur, id);
      if (!l || !l.placed || l.position < b[id][0] || l.position > b[id][1]) return false;
    }
    return true;
  }
  function viewLineScore(sc, id) {
    for (const v in sc.views || {}) if (sc.views[v].lines[id]) return sc.views[v].lines[id];
    return null;
  }
  PX.app.passFilters = passFilters;
  PX.app.passBrushes = passBrushes;
  PX.app.viewLineScore = viewLineScore;

  // ---------------------------------------------------------------- views and placing
  function triad(id) { return S.model.triads.find((t) => t.id === id); }
  function pasView() { return S.model.views[0] || null; }
  function viewAxes(v) {
    v = v || S.view;
    if (v.kind === "group") return triad(v.id).lines.slice();
    if (v.kind === "free" || v.kind === "time") return v.lines.slice();
    if (v.kind === "pas") return pasView().lines.map((l) => l.id);
    return null;
  }
  function isFrameView(v) { return v.kind === "group" || v.kind === "sphere"; }
  PX.app.viewAxes = viewAxes;

  function curDirs() {
    if (!S.dirsOverride) return S.model.dirs;
    return Object.assign({}, S.model.dirs, S.dirsOverride);
  }

  // the timeline view's x: birth date (earliest born at -1) or age at a date (youngest at -1), over the
  // range of everyone in the export, so the sort by birth date is a position in the scatter
  function timeRange(axis) {
    if (axis === "age") {
      const ag = S.people.map((p) => D.age(p.birthMs, S.minMs)).concat(S.people.map((p) => D.age(p.birthMs, S.maxMs))).filter((a) => a !== null);
      return ag.length ? [Math.min(...ag), Math.max(...ag)] : [0, 1];
    }
    return [S.birthLo, S.birthHi];
  }
  function timeX(axis, who, atMs) {
    if (!who || who.birthMs === null || who.birthMs === undefined) return null;
    const v = axis === "age" ? D.age(who.birthMs, atMs === undefined ? S.asOfMs : atMs) : who.birthMs;
    const r = S.timeRangeCache && S.timeRangeCache.axis === axis ? S.timeRangeCache.r : (S.timeRangeCache = { axis, r: timeRange(axis) }).r;
    return clamp(-1 + 2 * (v - r[0]) / Math.max(1e-9, r[1] - r[0]), -1.05, 1.05);
  }
  function timeDef(v) {
    v = v || S.view;
    const axis = v.axis || "birth", r = timeRange(axis);
    const yr = (ms) => new Date(ms).getUTCFullYear();
    return {
      id: "TIME", colour_a: BIRTH_RAMP[0], colour_b: BIRTH_RAMP[4], colour_centre: BIRTH_RAMP[2],
      pole_a: axis === "age" ? "age " + Math.floor(r[0]) : "born " + yr(r[0]),
      pole_b: axis === "age" ? "age " + Math.ceil(r[1]) : "born " + yr(r[1]),
      meaning: axis === "age" ? "age at the as-of date (a trail moves along it as the person ages)" : "birth date, earliest born at the left",
      tick: (t) => {
        const x = r[0] + (t + 1) / 2 * (r[1] - r[0]);
        return axis === "age" ? String(Math.round(x)) : String(yr(x));
      },
    };
  }
  PX.app.timeDef = timeDef;

  // place one score object (a person's take, a group marker) in a view -> {w, partial, conf, fit} or null;
  // who: {birthMs} for the timeline view, atMs: the date of that score (age axis)
  function placeScore(sc, v, who, atMs) {
    v = v || S.view;
    if (v.kind === "time") {
      const x = timeX(v.axis, who, atMs);
      if (x === null) return null;
      const ls = v.lines.map((id) => sc.lines[id]);
      if (ls.some((l) => !l || l.position === null || l.position === undefined)) return null;
      return { w: [x, ls[0].position, ls[1].position], partial: ls.some((l) => !l.placed), conf: mean(ls.map((l) => l.confidence || 0)), fit: sc.sphere ? sc.sphere.fit : null };
    }
    if (v.kind === "group" || v.kind === "free" || v.kind === "pas") {
      const ids = viewAxes(v);
      const ls = ids.map((id) => (v.kind === "pas" ? sc.views && sc.views[pasView().id] && sc.views[pasView().id].lines[id] : sc.lines[id]));
      if (ls.some((l) => !l || l.position === null || l.position === undefined)) return null;
      const partial = ls.some((l) => !l.placed);
      const conf = mean(ls.map((l) => l.confidence || 0));
      let w;
      if (v.kind === "group") {
        w = [0, 0, 0];
        ids.forEach((id, i) => { w = G.add(w, G.scale(S.model.dirs[id], ls[i].position)); });
      } else w = ls.map((l) => l.position);
      return { w, partial, conf, fit: sc.sphere ? sc.sphere.fit : null };
    }
    if (v.kind === "sphere") {
      let sp = sc.sphere;
      if (S.dirsOverride || !sp) {
        const pl = {};
        S.model.lineIds.forEach((id) => { if (sc.lines[id] && sc.lines[id].placed) pl[id] = sc.lines[id].position; });
        sp = S.model.sphere(pl, curDirs());
      }
      if (!sp.x) return null;
      const conf = mean(S.model.lineIds.filter((id) => sc.lines[id].placed).map((id) => sc.lines[id].confidence || 0));
      return { w: sp.x, partial: sp.lines_placed < S.model.lineIds.length, conf, fit: sp.fit, vis: sp.visible_share, sp };
    }
    if (v.kind === "pca") {
      const P = S.pca;
      if (!P) return null;
      const pl = {};
      P.ids.forEach((id) => { if (sc.lines[id] && sc.lines[id].placed) pl[id] = sc.lines[id].position; });
      const sp = PX.Scorer.sphere(P.ids, pl, P.dirs);
      if (!sp.x) return null;
      return { w: G.scale(sp.x, P.scale), partial: sp.lines_placed < P.ids.length, conf: null, fit: sp.fit };
    }
    return null;
  }
  PX.app.placeScore = placeScore;

  function computeShown() {
    const base = S.people.filter((p) => p.cur && p.cur.latestCount > 0);
    S.started = base.length;
    S.filtered = base.filter(passFilters);
    if (S.mode === "solo") S.shown = S.selected.length ? [S.people[S.selected[0]]] : [];
    else if (S.mode === "compare") S.shown = S.selected.map((i) => S.people[i]);
    else S.shown = S.filtered;
    if (S.view.kind === "pca" && !S.pca) S.pca = fitPCA(S.filtered);
    S.place = new Map();
    S.noPlace = 0;
    S.lowConf = 0;
    S.shown.forEach((p) => {
      const pl = placeScore(p.cur, undefined, p);
      if (!pl) { S.noPlace++; return; }
      const q = S.view.kind === "sphere" || S.view.kind === "pca" ? pl.fit : pl.conf;
      if (S.f.confMin > 0 && S.mode === "cloud" && (q === null || q === undefined || q < S.f.confMin)) { S.lowConf++; return; }
      S.place.set(p.i, pl);
    });
    // selected people are always placed (if they can be), whatever the filters
    S.selected.forEach((i) => { if (!S.place.has(i)) { const pl = placeScore(S.people[i].cur, undefined, S.people[i]); if (pl) { pl.extra = true; S.place.set(i, pl); } } });
    // Solo and Compare: everyone else passing the filters stays behind, faint, so anyone can be clicked
    S.context = new Map();
    if (S.mode !== "cloud" && S.contextOn) S.filtered.forEach((p) => {
      if (S.place.has(p.i)) return;
      const pl = placeScore(p.cur, undefined, p);
      if (pl) S.context.set(p.i, pl);
    });
  }

  // start a glide from what is on screen now to the new places
  function relayout(dur) {
    const now = currentDisplay();
    computeShown();
    const basis = isFrameView(S.view) ? S.basisTo : R3.ident();
    S.posFrom = now;
    S.posTo = new Map();
    S.place.forEach((pl, i) => { S.posTo.set(i, R3.apply(basis, pl.w)); });
    startAnim(dur === undefined ? 600 : dur);
    S.trailCacheKey = null;
    if (S.mode === "solo" && S.selected.length && S.posTo.get(S.selected[0])) recentre(S.posTo.get(S.selected[0]));
    else if (S.mode !== "solo" && S.autoCentred) recentre(null);
    S.autoCentred = S.mode === "solo";
  }
  // turn about a new centre: a point, or the origin
  function recentre(p) {
    S.targetFrom = S.scene.cam.target.slice();
    S.targetTo = p ? p.slice() : [0, 0, 0];
    if (!S.anim) startAnim(500);
  }
  PX.app.recentre = recentre;
  function currentDisplay() {
    const m = new Map();
    const t = animT();
    S.posTo.forEach((to, i) => {
      const fr = S.posFrom.get(i);
      m.set(i, fr ? G.lerp3(fr, to, t) : to);
    });
    return m;
  }
  function animT() { if (!S.anim) return 1; return ease(clamp((performance.now() - S.anim.t0) / S.anim.dur, 0, 1)); }
  function startAnim(dur) { S.anim = { t0: performance.now(), dur: Math.max(1, dur) }; requestDraw(); }

  function frameBasisFor(v) {
    if (v.kind === "group") { const t = triad(v.id); return t.lines.map((id) => S.model.dirs[id].slice()); }
    return S.lastFrameBasis;
  }
  function snapView(v, instant) {
    const cur = currentBasis();
    S.view = v;
    clearHover();
    S.basisFrom = cur;
    if (v.kind === "group") { S.basisTo = R3.ortho(frameBasisFor(v)); S.lastFrameBasis = S.basisTo; S.lastGroup = v.id; }
    else if (v.kind === "sphere") S.basisTo = S.lastFrameBasis;
    else S.basisTo = R3.ident();
    if (v.kind !== "sphere") S.dirsOverride = null;
    if (v.kind === "pca") S.pca = null;
    // the snap turns the camera back to the plain 3/4 view of x, y, z
    // (the timeline faces its time axis left to right, turned only a little)
    S.camFrom = S.scene.cam.R; S.camTo = v.kind === "time" ? R3.mul(R3.axisAngle([1, 0, 0], 0.3), R3.axisAngle([0, 1, 0], -0.32)) : PX.Scene.defaultOrbit();
    S.scene.cam.pan = [0, 0];
    S.targetFrom = S.scene.cam.target.slice(); S.targetTo = [0, 0, 0];
    S.scene.cam.dist = v.kind === "sphere" || v.kind === "pca" ? 6.4 : 5.6;
    relayout(instant ? 1 : 650);
    updateViewButtons();
    PX.panels.all();
  }
  function currentBasis() {
    if (!S.anim) return S.basisTo;
    return R3.slerp(S.basisFrom, S.basisTo, animT());
  }
  PX.app.snapView = snapView;

  // ---------------------------------------------------------------- fit to these people (principal directions)
  function jacobi(A) {
    const n = A.length, a = A.map((r) => r.slice()), V = A.map((r, i) => r.map((_, j) => (i === j ? 1 : 0)));
    for (let sweep = 0; sweep < 60; sweep++) {
      let off = 0;
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) off += a[i][j] * a[i][j];
      if (off < 1e-14) break;
      for (let p = 0; p < n; p++) for (let q = p + 1; q < n; q++) {
        if (Math.abs(a[p][q]) < 1e-15) continue;
        const th = (a[q][q] - a[p][p]) / (2 * a[p][q]);
        const t = Math.sign(th || 1) / (Math.abs(th) + Math.sqrt(th * th + 1));
        const c = 1 / Math.sqrt(t * t + 1), s = t * c;
        for (let k = 0; k < n; k++) {
          const akp = a[k][p], akq = a[k][q];
          a[k][p] = c * akp - s * akq; a[k][q] = s * akp + c * akq;
        }
        for (let k = 0; k < n; k++) {
          const apk = a[p][k], aqk = a[q][k];
          a[p][k] = c * apk - s * aqk; a[q][k] = s * apk + c * aqk;
        }
        for (let k = 0; k < n; k++) {
          const vkp = V[k][p], vkq = V[k][q];
          V[k][p] = c * vkp - s * vkq; V[k][q] = s * vkp + c * vkq;
        }
      }
    }
    return { values: a.map((r, i) => r[i]), vectors: V };
  }
  function fitPCA(people) {
    const ids = S.model.lineIds, n = ids.length;
    const sum = new Array(n).fill(0), cnt = new Array(n).fill(0);
    const P = people.map((p) => ids.map((id) => (p.cur.lines[id].placed ? p.cur.lines[id].position : null)));
    P.forEach((r) => r.forEach((v, j) => { if (v !== null) { sum[j] += v; cnt[j]++; } }));
    const m = sum.map((s, j) => (cnt[j] ? s / cnt[j] : 0));
    const C = ids.map(() => new Array(n).fill(0)), N = ids.map(() => new Array(n).fill(0));
    P.forEach((r) => {
      for (let i = 0; i < n; i++) { if (r[i] === null) continue; for (let j = i; j < n; j++) { if (r[j] === null) continue; C[i][j] += (r[i] - m[i]) * (r[j] - m[j]); N[i][j]++; } }
    });
    for (let i = 0; i < n; i++) for (let j = i; j < n; j++) { C[i][j] = N[i][j] > 1 ? C[i][j] / (N[i][j] - 1) : 0; C[j][i] = C[i][j]; }
    // correlations, so every line counts alike
    const sd = C.map((r, i) => Math.sqrt(Math.max(r[i], 1e-12)));
    const R = C.map((r, i) => r.map((v, j) => v / (sd[i] * sd[j])));
    const e = jacobi(R);
    const order = e.values.map((v, i) => i).sort((a, b) => e.values[b] - e.values[a]).slice(0, 3);
    const tot = e.values.reduce((s, v) => s + Math.max(0, v), 0);
    const dirs = {};
    ids.forEach((id, j) => { dirs[id] = order.map((k) => e.vectors[j][k]); });
    // shown at a scale where 90% of these people lie within 1.3 of the centre (points and lines alike)
    const rs = people.map((p) => {
      const pl = {};
      ids.forEach((id) => { if (p.cur.lines[id].placed) pl[id] = p.cur.lines[id].position; });
      const sp = PX.Scorer.sphere(ids, pl, dirs);
      return sp.x ? Math.hypot(sp.x[0], sp.x[1], sp.x[2]) : null;
    }).filter((v) => v !== null).sort((a, b) => a - b);
    const reach = rs.length ? rs[Math.floor(rs.length * 0.9)] || 1 : 1;
    return { ids, dirs, share: order.map((k) => e.values[k] / tot), n: people.length, scale: 1.3 / reach };
  }

  // ---------------------------------------------------------------- group markers
  function groupScore(members) {
    const ps = members.map((i) => S.people[i]).filter((p) => p.cur && p.cur.latestCount > 0);
    const lines = {};
    S.model.lineIds.forEach((id) => {
      const v = ps.filter((p) => p.cur.lines[id].placed);
      const pos = mean(v.map((p) => p.cur.lines[id].position));
      lines[id] = { placed: v.length > 0, position: pos === null ? null : Math.round(pos * 1e4) / 1e4, confidence: mean(v.map((p) => p.cur.lines[id].confidence)) || 0, n: v.length };
    });
    const pl = {};
    S.model.lineIds.forEach((id) => { if (lines[id].placed) pl[id] = lines[id].position; });
    const views = {};
    S.model.views.forEach((vw) => {
      const ls = {};
      vw.lines.forEach((l) => {
        const v = ps.filter((p) => p.cur.views[vw.id].lines[l.id].placed);
        const pos = mean(v.map((p) => p.cur.views[vw.id].lines[l.id].position));
        ls[l.id] = { placed: v.length > 0, position: pos, confidence: 0, n: v.length };
      });
      views[vw.id] = { lines: ls };
    });
    const bs = ps.map((p) => p.birthMs).filter((b) => b !== null);
    return { lines, sphere: S.model.sphere(pl), views, n: ps.length, birthMs: bs.length ? mean(bs) : null };
  }
  function markGroup(name) {
    const members = S.filtered.map((p) => p.i);
    S.markers = S.markers.filter((m) => m.name !== name);
    S.markers.push({ name, members, desc: describeFilters(), sc: groupScore(members) });
    showMarkers();
    requestDraw();
    PX.panels.lines();
  }
  function showMarkers() {
    $("markers").innerHTML = S.markers.map((m) => "<div><b>" + m.name + "</b>: mean of " + m.sc.n + " people (" + esc(m.desc) + "), worked out on screen</div>").join("");
  }
  function describeFilters() {
    const f = S.f, parts = [];
    if (f.birthFrom || f.birthTo) parts.push("born " + (f.birthFrom || "…") + " to " + (f.birthTo || "…"));
    if (f.ageMin !== "" || f.ageMax !== "") parts.push("age " + (f.ageMin || "…") + "–" + (f.ageMax || "…"));
    for (const fid in f.cats) if (f.cats[fid].size) parts.push(S.catFields.find((c) => c.id === fid).label + " not " + [...f.cats[fid]].join("/"));
    if (Object.keys(f.brushes).length) parts.push("brushed " + Object.keys(f.brushes).join(", "));
    return parts.join("; ") || "everyone";
  }
  PX.app.describeFilters = describeFilters;

  // ---------------------------------------------------------------- channels
  function shapeOf(p) {
    if (S.shape === "none") return 0;
    const f = S.catFields.find((c) => c.id === S.shape);
    const v = f.get(p);
    const k = S.shapeOrder.indexOf(v);
    return k >= 0 && k < SHAPES.length ? k : 0;
  }
  function computeShapeOrder() {
    if (S.shape === "none") { S.shapeOrder = []; return; }
    const f = S.catFields.find((c) => c.id === S.shape), cnt = {};
    S.people.forEach((p) => { const v = f.get(p); cnt[v] = (cnt[v] || 0) + 1; });
    S.shapeOrder = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a]);
    S.shapeCounts = cnt;
  }
  function hueOf(p, sc) {
    sc = sc || p.cur;
    const h = S.isolate ? "line:" + S.isolate : S.hue;
    if (h === "birth") {
      if (p.birthMs === null) return [0.4, 0.4, 0.42];
      return ramp(BIRTH_RAMP, (p.birthMs - S.birthLo) / Math.max(1, S.birthHi - S.birthLo));
    }
    const id = h.slice(5);
    const l = sc.lines[id] || viewLineScore(sc, id);
    return lineColour(id, l ? l.position : null);
  }
  function sizeOf(p, pl) {
    let s = 7;
    if (S.size === "answers") s = 3.5 + 8 * Math.log(1 + p.nAns) / Math.log(1 + S.maxAns);
    else if (S.size === "confidence") s = 3.5 + 8 * clamp(pl.conf === null ? pl.fit || 0 : pl.conf, 0, 1);
    else if (S.size === "age") s = p.age === null ? 4 : 3.5 + 8 * clamp((p.age - S.ageLo) / Math.max(1, S.ageHi - S.ageLo), 0, 1);
    if (S.mode === "cloud") s *= clamp(Math.sqrt(900 / Math.max(1, S.place.size)), 0.6, 1);
    if (S.mode === "solo") s *= 2.4;
    else if (S.mode === "compare") s *= 1.9;
    return s;
  }
  function alphaOf(pl) {
    let o = S.opacity;
    if (o === "auto") o = S.view.kind === "sphere" || S.view.kind === "pca" ? "fit" : "confidence";
    if (o === "none") return 0.92;
    const v = o === "fit" ? pl.fit : pl.conf;
    return 0.22 + 0.78 * clamp(v === null || v === undefined ? 0 : v, 0, 1);
  }
  PX.app.hueOf = hueOf;

  // ---------------------------------------------------------------- the frame of lines on screen
  function visibleLines() {
    const v = S.view, B = currentBasis();
    const out = [];
    const L = v.kind === "sphere" ? SPHERE_MAX : 1.0;
    if (v.kind === "group") {
      const ax = triad(v.id).lines;
      S.model.lineIds.forEach((id) => {
        const isAx = ax.indexOf(id) >= 0;
        if (!isAx && !S.allLines) return;
        out.push({ id, dir: R3.apply(B, S.model.dirs[id]), len: 1.0, axis: isAx, def: S.model.line[id] });
      });
    } else if (v.kind === "sphere") {
      // the group last chosen stays bold, with its ticks
      const dirs = curDirs(), ax = S.lastGroup ? triad(S.lastGroup).lines : [];
      S.model.lineIds.forEach((id) => out.push({ id, dir: R3.apply(B, dirs[id]), len: L, axis: ax.indexOf(id) >= 0, def: S.model.line[id], moved: !!(S.dirsOverride && S.dirsOverride[id]) }));
    } else if (v.kind === "free" || v.kind === "pas") {
      viewAxes(v).forEach((id, k) => out.push({ id, dir: [[1, 0, 0], [0, 1, 0], [0, 0, 1]][k], len: 1.0, axis: true, def: lineDef(id) }));
    } else if (v.kind === "time") {
      const td = timeDef(v);
      out.push({ id: "TIME", dir: [1, 0, 0], len: 1.0, axis: true, def: td, tick: td.tick, time: true });
      v.lines.forEach((id, k) => out.push({ id, dir: [[0, 1, 0], [0, 0, 1]][k], len: 1.0, axis: true, def: lineDef(id) }));
    } else if (v.kind === "pca" && S.pca) {
      // directions drawn out to the cloud's reach (90% of the shown points lie within it), each in
      // proportion to its loading
      const reach = 1.3;
      const lmax = Math.max(...S.model.lineIds.map((id) => G.len(S.pca.dirs[id])));
      S.model.lineIds.forEach((id) => {
        const w = S.pca.dirs[id], l = G.len(w);
        if (l < 0.3) return;
        out.push({ id, dir: G.norm(w), len: Math.max(0.3, reach * l / lmax), axis: false, def: S.model.line[id], loading: l });
      });
    }
    if (S.isolate) out.forEach((o) => { o.dim = o.id !== S.isolate; });
    return out;
  }
  PX.app.visibleLines = visibleLines;
  // views that draw more lines than three: their pole names are placed where they fit, not forced
  function manyLines() { return S.view.kind === "sphere" || S.view.kind === "pca" || (S.view.kind === "group" && S.allLines); }

  // ---------------------------------------------------------------- drawing
  let drawQueued = false;
  function requestDraw() { if (!drawQueued) { drawQueued = true; requestAnimationFrame(draw); } }
  PX.app.requestDraw = requestDraw;

  function draw() {
    drawQueued = false;
    if (!S.ready) return;
    const sc = S.scene;
    sc.resize();
    if (S.anim && performance.now() - S.anim.t0 < S.anim.dur) requestDraw();
    else if (S.anim) { S.anim = null; S.posFrom = new Map(); }
    // recentring
    if (S.targetTo) {
      const t = animT();
      sc.cam.target = G.lerp3(S.targetFrom, S.targetTo, t);
      if (!S.anim) { sc.cam.target = S.targetTo; S.targetTo = null; }
    }
    // camera turn animation
    if (S.camTo) {
      const t = animT();
      sc.cam.R = R3.slerp(S.camFrom, S.camTo, t);
      if (!S.anim) { sc.cam.R = S.camTo; S.camTo = null; }
    }
    sc.begin();
    const W = sc.w, H = sc.h;
    const disp = currentDisplay();
    S.disp = disp;
    S.screen = [];
    drawReadout();  // first, so the pole names keep clear of the readout at its present size
    const panels = panelLayout(W, H);
    S.panels = panels;
    S.starInfo = [];
    panels.forEach((pn) => (pn.star ? drawStar(pn) : drawPanel(pn, disp)));
    S.frames++;
  }

  function panelLayout(W, H) {
    if (S.mode === "compare" && S.selected.length === 2) {
      // an overview strip on top (the pair in the scene, the faint cloud behind them: click one to add a third
      // person), and under it the two people as large stars, side by side, each centred on its person, the
      // spikes drawn out to fill the panel at one scale for both
      const oh = Math.round(H * 0.34), reach = starReach(S.selected);
      const out = [{ rect: { x: 0, y: 0, w: W, h: oh }, members: null, labels: "axes", small: true, overview: true,
        title: "Overview: click a faint point to add a third person" }];
      S.selected.forEach((i, k) => out.push({ rect: { x: Math.round(k * W / 2), y: oh, w: Math.round(W / 2), h: H - oh }, star: true, person: i, k, reach,
        title: (k + 1) + ": " + S.people[i].id + " · star (same scale in both)" }));
      return out;
    }
    if (S.split && S.mode === "cloud") {
      const f = S.catFields.find((c) => c.id === S.split);
      const groups = {};
      S.place.forEach((pl, i) => { const v = f.get(S.people[i]); (groups[v] = groups[v] || new Set()).add(i); });
      let keys = Object.keys(groups).sort((a, b) => groups[b].size - groups[a].size);
      if (keys.length > 9) {
        const rest = new Set();
        keys.slice(8).forEach((k) => groups[k].forEach((i) => rest.add(i)));
        keys = keys.slice(0, 8);
        groups["other values"] = rest;
        keys.push("other values");
      }
      const n = Math.max(1, keys.length), cols = Math.ceil(Math.sqrt(n * W / H / 1.2)), rows = Math.ceil(n / cols);
      const cw = W / cols, ch = H / rows;
      return keys.map((k, j) => ({ rect: { x: (j % cols) * cw, y: Math.floor(j / cols) * ch, w: cw, h: ch }, members: groups[k],
        title: f.label + ": " + k + " (" + groups[k].size + ")", labels: "axes", small: true }));
    }
    return [{ rect: { x: 0, y: 0, w: W, h: H }, members: null, labels: "all" }];
  }

  // a panel's camera: the shared turn and zoom, moved back so the scene takes the same share of a
  // narrow or small panel as of the whole stage (and a little more room in small panels for the names)
  function panelCam(pn) {
    const sc = S.scene, r = pn.rect;
    const k = (r.h / Math.min(r.w, r.h)) / (sc.h / Math.min(sc.w, sc.h)) * (pn.small ? 1.3 : 1);
    return Object.assign({}, sc.cam, { dist: sc.cam.dist * Math.max(1, k) });
  }
  function drawPanel(pn, disp) {
    const sc = S.scene;
    pn.cam = panelCam(pn);
    const m = sc.matrices(pn.rect, pn.cam);
    const segs = [], pts = [], haze = [], top = [], labels = [], axisSegs = [], over = [], tickBoxes = [], ctxPts = [];
    const isAll = pn.labels === "all";
    const fontBase = pn.small ? 10 : 12;
    // sphere outline (three great circles) and the lines
    const Rs = S.view.kind === "sphere" ? 1.0 : S.view.kind === "pca" ? 1.0 : 1.0;
    const circ = (a, b, col) => {
      const N = 72;
      for (let k = 0; k < N; k++) {
        const t0 = (k / N) * 2 * Math.PI, t1 = ((k + 1) / N) * 2 * Math.PI;
        const p0 = G.add(G.scale(a, Math.cos(t0) * Rs), G.scale(b, Math.sin(t0) * Rs));
        const p1 = G.add(G.scale(a, Math.cos(t1) * Rs), G.scale(b, Math.sin(t1) * Rs));
        segs.push({ a: p0, b: p1, c: col, w: 1 });
      }
    };
    const faint = [0.5, 0.6, 0.7, 0.16];
    if (S.view.kind === "sphere" || S.view.kind === "pca") {
      circ([1, 0, 0], [0, 1, 0], faint); circ([1, 0, 0], [0, 0, 1], faint); circ([0, 1, 0], [0, 0, 1], faint);
    } else {
      // a 3-axis scatter: the box from -1 to +1 on each axis of the view
      const B = isFrameView(S.view) ? currentBasis() : R3.ident();
      const ax = [R3.apply(R3.transpose(B), [1, 0, 0]), R3.apply(R3.transpose(B), [0, 1, 0]), R3.apply(R3.transpose(B), [0, 0, 1])];
      const disp = (v) => R3.apply(B, G.add(G.add(G.scale(ax[0], v[0]), G.scale(ax[1], v[1])), G.scale(ax[2], v[2])));
      const box = [0.5, 0.6, 0.7, 0.2];
      for (let k = 0; k < 3; k++) for (const s1 of [-1, 1]) for (const s2 of [-1, 1]) {
        const a = [0, 0, 0], b = [0, 0, 0], i1 = (k + 1) % 3, i2 = (k + 2) % 3;
        a[k] = -1; b[k] = 1; a[i1] = b[i1] = s1; a[i2] = b[i2] = s2;
        segs.push({ a: disp(a), b: disp(b), c: box, w: 1 });
      }
    }
    const lines = visibleLines();
    const showLineLabels = isAll || (pn.labels === "axes" && S.view.kind !== "sphere" && S.view.kind !== "pca");
    // the line the camera looks along: double-clicked to look along it, and still pointing at the viewer
    // within about 16 degrees (a turn by hand away from it ends this)
    const along = isAll && S.lookedAlong ? lines.find((L) => !L.dim && L.id === S.lookedAlong && Math.abs(sc.camDir(L.dir, pn.cam)[2]) > 0.96) || null : null;
    S.alongLine = pn === S.panels[0] ? (along ? along.id : null) : S.alongLine;
    if (!(pn.small && (S.view.kind === "sphere" || S.view.kind === "pca"))) {
      lines.forEach((L) => {
        if (pn.labels === "axes" && !L.axis) return;
        const a = G.scale(L.dir, -L.len), b = G.scale(L.dir, L.len);
        const ca = G.hexRgb(L.def.colour_a), cb = G.hexRgb(L.def.colour_b);
        const al = L.dim ? 0.18 : L.axis ? 0.95 : 0.55;
        const w = L.axis ? 2.6 : 1.3;
        segs.push({ a: a, b: [0, 0, 0], c: [...ca, al], w, dash: L.moved ? 6 : 0 });
        segs.push({ a: [0, 0, 0], b: b, c: [...cb, al], w, dash: L.moved ? 6 : 0 });
        if (L.axis) { axisSegs.push({ a: a, b: [0, 0, 0], c: [...ca, 0.7], w: 1.6 }); axisSegs.push({ a: [0, 0, 0], b: b, c: [...cb, 0.7], w: 1.6 }); }
        if (L.axis) {
          // ticks at -1, -0.5, 0.5, 1 (the scale of a position), perpendicular to the line on screen; their
          // numbers sit off the line, on the side of the tick away from the scene's centre
          const cd = sc.camDir(L.dir);
          const side = G.norm(G.cross(L.dir, Math.abs(cd[2]) > 0.9 ? [0, 1, 0] : R3.apply(R3.transpose(sc.cam.R), [0, 0, 1])));
          const p0 = sc.project(m, [0, 0, 0]), p1 = sc.project(m, L.dir);
          let nx = 0, ny = 1;
          if (p0 && p1) {
            const vx = p1[0] - p0[0], vy = p1[1] - p0[1], vl = Math.hypot(vx, vy) || 1;
            nx = -vy / vl; ny = vx / vl;
            if (ny < 0 || (Math.abs(ny) < 0.2 && nx < 0)) { nx = -nx; ny = -ny; }  // below, or to the right of, the line
          }
          [-1, -0.5, 0.5, 1].forEach((t) => {
            const c = G.scale(L.dir, t), s = G.scale(side, 0.035);
            segs.push({ a: G.sub(c, s), b: G.add(c, s), c: [0.85, 0.88, 0.92, 0.8], w: 1.4 });
            const pc = sc.project(m, c);
            if (pc && Math.abs(t) === 1) tickBoxes.push({ x: pc[0] - 7, y: pc[1] - 7, w: 14, h: 14 });
            if (isAll && pc) {
              const text = L.tick ? L.tick(t) : (t > 0 ? "+" : "−") + Math.abs(t);
              labels.push({ x: pc[0] + nx * 9, y: pc[1] + ny * 9, dx: nx, dy: ny, text, color: "#9aa7b4", size: 10, prio: 5, fixed: true, maxR: 8, leader: false, bg: "rgba(14,18,23,0.55)", tick: true });
            }
          });
        }
        if (showLineLabels && !L.dim) {
          const c0 = sc.project(m, [0, 0, 0]);
          const many = manyLines();
          const lit = L.id === S.hoverLine || L.id === S.isolate || L.id === S.lookedAlong;
          const onAxis = along && L.id === along.id;
          [[-1, L.def.pole_a, L.def.colour_a], [1, L.def.pole_b, L.def.colour_b]].forEach(([sg, text, col]) => {
            const e = G.scale(L.dir, sg * L.len);
            // anchored past the end tick, so the name keeps clear of the tick and its number
            let pr = sc.project(m, G.scale(L.dir, sg * (L.len + (L.axis ? 0.1 : 0.04))));
            if (!pr || !c0) return;
            const z = sc.camDir(G.scale(L.dir, sg))[2];  // > 0: toward the viewer
            if (onAxis) {
              // the line looked along points at the viewer: its two names go to the foot of the panel, off the
              // cloud, one above the other, saying which end is near and which far
              const near = z > 0, cx = pn.rect.x + pn.rect.w / 2;
              labels.push({ x: cx, y: pn.rect.y + pn.rect.h - (near ? 58 : 34), dx: 0, dy: -1, text: (near ? "toward you: " : "away from you: ") + text + " (" + L.id + ")",
                color: lightText(col), bold: true, size: fontBase, prio: 260, must: true, fixed: true, maxR: 4, leader: false, line: L.id, end: sg, e, pole: true, halo: true, alongCaption: true });
              return;
            }
            if (along && c0) {
              // looking along a line: the other lines' names are pushed outward along their own lines, so they
              // do not pile up round the centre over the cloud (each keeps a leader to its line's end)
              const vx = pr[0] - c0[0], vy = pr[1] - c0[1], vl = Math.hypot(vx, vy), rmin = 0.36 * Math.min(pn.rect.w, pn.rect.h);
              if (vl > 1e-3 && vl < rmin) pr = [c0[0] + vx / vl * rmin, c0[1] + vy / vl * rmin, pr[2]];
            }
            const front = z > -0.2;
            // with many lines drawn, names on the far side fade with depth, and each name has a short leader to
            // its line's end (the sphere view and the fit view)
            const alpha = lit ? 1 : many && !L.axis ? clamp(0.78 + 0.5 * z, 0.3, 1) : front ? 1 : 0.68;
            const pe = (many && !L.axis) || along ? sc.project(m, e) : null;
            // with all 21 lines, only the bold group's names are forced; the others are placed where they fit
            // and left out where they would print over another (hover near a line to bring its names up)
            labels.push({ x: pr[0], y: pr[1], dx: pr[0] - c0[0], dy: pr[1] - c0[1], text, color: lightText(col), alpha,
              bold: L.axis || lit, size: L.axis ? fontBase + 1 : fontBase, prio: (lit ? 200 : L.axis ? 100 : 50) + z * 10, column: !pn.small,
              must: !many || L.axis || lit, line: L.id, end: sg, e, pole: true, halo: true, leadFrom: pe ? [pe[0], pe[1]] : null });
          });
        }
      });
    }
    // people
    const members = pn.members;
    const brushed = Object.keys(S.f.brushes).length > 0 && !S.f.brushFilter;
    const zoomClose = S.scene.cam.dist < 2.6;
    const order = [];
    S.place.forEach((pl, i) => {
      if (members && !members.has(i)) return;
      const d = disp.get(i);
      if (!d) return;
      const pr = sc.project(m, d);
      if (!pr) return;
      order.push({ i, pl, d, pr });
    });
    order.sort((a, b) => a.pr[2] - b.pr[2]);  // far first
    // the faint cloud behind Solo and Compare: clickable, drawn under everything else
    if (S.context && S.context.size && !pn.big) {
      const Bc = isFrameView(S.view) ? currentBasis() : R3.ident();
      S.context.forEach((pl, i) => {
        if (members && !members.has(i)) return;
        const d = R3.apply(Bc, pl.w), pr = sc.project(m, d);
        if (!pr) return;
        ctxPts.push({ p: d, s: 5, c: [...hueOf(S.people[i]), 0.38], shape: 0 });
        S.screen.push({ i, x: pr[0], y: pr[1], r: 2, context: true });
      });
    }
    // the density haze: S.interacting (a drag or a wheel turn in progress) draws the plain points only
    const hazeWanted = S.haze === "on" || (S.haze === "auto" && order.length > 800 && S.mode === "cloud");
    const busy = S.interacting || !!S.anim;  // a glide between views also draws the plain points only
    const hazeOn = hazeWanted && !busy;
    S.hazeSkipped = hazeWanted && busy;
    const selSet = new Set(S.selected);
    const near = S.nearSet || new Set();
    order.forEach(({ i, pl, d, pr }) => {
      const p = S.people[i];
      const col = hueOf(p);
      let a = alphaOf(pl);
      if (pl.partial) a *= 0.7;
      if (brushed && !passBrushes(p)) a *= 0.12;
      if (S.mode === "cloud" && S.selected.length && !selSet.has(i) && S.dimOthers) a *= 0.35;
      const s = sizeOf(p, pl) * (pn.big ? 1.3 : 1);
      pts.push({ p: d, s, c: [...col, a], shape: shapeOf(p), hollow: pl.partial });
      if (hazeOn) haze.push({ p: d, s: 46, c: [...G.mix(col, [1, 1, 1], 0.2), 0.05], shape: 9 });
      S.screen.push({ i, x: pr[0], y: pr[1], r: s / 2 });
      if (selSet.has(i)) {
        const k = S.selected.indexOf(i);
        top.push({ p: d, s: s + 9, c: [...G.hexRgb(S.mode === "cloud" && k === 0 ? "#ffffff" : SEL_COLOURS[k % 5]), 0.95], shape: 8, block: true });
      } else if (near.has(i)) top.push({ p: d, s: s + 8, c: [1, 0.85, 0.3, 0.9], shape: 8 });
      if (i === S.hover) top.push({ p: d, s: s + 7, c: [1, 1, 1, 0.7], shape: 8 });
    });
    // spikes: hovered, selected, and everyone at close zoom
    const spikeFor = new Set(S.selected.filter((i) => S.place.has(i) && (!members || members.has(i))));
    if (S.hover >= 0 && S.place.has(S.hover)) spikeFor.add(S.hover);
    const allSpikes = S.spikesAll && zoomClose && order.length <= 400;
    if (allSpikes) order.forEach((o) => spikes(o.i, disp.get(o.i), over, 0.35, 1.2));
    // a selected person whose trail is drawn: spikes thinner and fainter, so the trail reads over them
    const trailOn = (i) => S.trails && S.selected.indexOf(i) >= 0 && weekly(S.people[i]).length >= 2;
    spikeFor.forEach((i) => { const t = trailOn(i); spikes(i, disp.get(i), over, t ? 0.38 : 0.95, t ? 1.3 : 2.2); });
    // group markers
    S.markers.forEach((mk, k) => {
      const pl = placeScore(mk.sc, undefined, mk.sc);
      if (!pl) return;
      const d = R3.apply(isFrameView(S.view) ? currentBasis() : R3.ident(), pl.w);
      spikesFromScore(mk.sc, d, over, 0.8, 1.8);
      top.push({ p: d, s: 22, c: [1, 1, 1, 0.95], shape: 4, block: true });
      top.push({ p: d, s: 16, c: [...G.hexRgb(k ? "#5fb4ff" : "#ff7a7a"), 1], shape: 4 });
      const pr = sc.project(m, d);
      if (pr) labels.push({ x: pr[0], y: pr[1], dx: 1, dy: -1, text: "group " + mk.name + " (" + mk.sc.n + ")", color: "#ffffff", size: 11, bold: true, prio: 90, must: true });
    });
    // trails, with the first and last date at the ends of a selected person's trail
    S.trailEnds = [];
    if (S.trails || S.trailsAll) trails(members, over, top);
    (S.trailEnds || []).forEach((e, k) => {
      const pr = sc.project(m, e.d);
      if (pr) labels.push({ x: pr[0], y: pr[1], dx: k % 2 ? 1 : -1, dy: -0.6, text: (k % 2 ? "" : "first ") + new Date(e.ms).toISOString().slice(0, 10), color: "#e6e2ff", size: 10, prio: 60, maxR: 40, trail: true });
    });
    // ghosts
    if (S.ghosts) S.selected.forEach((i) => { if (S.place.has(i) && (!members || members.has(i))) ghosts(i, disp.get(i), m, over, top, labels); });
    // nearest-people labels and compare numbers
    if (S.mode === "compare" && !pn.big) S.selected.forEach((i, k) => {
      const d = disp.get(i); if (!d) return;
      const pr = sc.project(m, d);
      if (pr) labels.push({ x: pr[0], y: pr[1], dx: 1, dy: -1, text: String(k + 1), color: SEL_COLOURS[k % 5], size: 12, bold: true, prio: 95, must: true, bg: "rgba(14,18,23,0.6)" });
    });
    sc.drawPanel(m, segs, null);
    if (ctxPts.length) sc.drawPanel(m, null, ctxPts);
    if (haze.length) sc.drawHaze(m, haze);
    sc.drawPanel(m, null, pts);
    // the bold axes again over a dense cloud, so they stay readable
    if (order.length > 150) sc.drawPanel(m, axisSegs, null);
    if (over.length) sc.drawPanel(m, over, null);
    sc.drawPanel(m, null, top);
    // overlay: titles, labels (clipped to the panel)
    const ctx = sc.ctx;
    ctx.save();
    ctx.beginPath(); ctx.rect(pn.rect.x, pn.rect.y, pn.rect.w, pn.rect.h); ctx.clip();
    const blocked = [];
    if (pn.title) {
      ctx.font = "600 12px system-ui, sans-serif";
      const tw = ctx.measureText(pn.title).width + 10;
      const tb = { x: pn.rect.x + 8, y: pn.rect.y + pn.rect.h - 26, w: tw, h: 18 };
      ctx.fillStyle = "rgba(14,18,23,0.85)"; ctx.fillRect(tb.x, tb.y, tb.w, tb.h);
      ctx.fillStyle = "#dfe6ee"; ctx.textBaseline = "middle"; ctx.fillText(pn.title, tb.x + 5, tb.y + 9.5);
      blocked.push(tb);
      if (pn !== S.panels[0] || S.panels.length > 1) { ctx.strokeStyle = "#2a3542"; ctx.strokeRect(pn.rect.x + 0.5, pn.rect.y + 0.5, pn.rect.w - 1, pn.rect.h - 1); }
    }
    if (S.panels.length === 1 || pn === S.panels[0]) {
      const ro = $("readout").getBoundingClientRect(), st = $("stage").getBoundingClientRect();
      if (ro.width) blocked.push({ x: ro.left - st.left - 4, y: ro.top - st.top - 4, w: ro.width + 8, h: ro.height + 8 });
    }
    // the selected people's rings, their trails' take markers and the group markers: names keep off them
    top.forEach((t) => {
      if (!t.block) return;
      const pr = sc.project(m, t.p);
      if (pr) blocked.push({ x: pr[0] - t.s / 2, y: pr[1] - t.s / 2, w: t.s, h: t.s, mark: true });
    });
    // the end ticks are kept clear for every label but their own numbers
    const placedLabels = sc.placeLabels(labels, pn.rect, blocked.concat(tickBoxes.map((b) => Object.assign({ tickBox: true }, b))));
    sc.drawLabels(placedLabels);
    ctx.restore();
    if (pn === S.panels[0]) {
      const poles = labels.filter((l) => l.pole).length, shownPoles = placedLabels.filter((x) => x.it.pole).length;
      const was = S.hiddenPoles || 0;
      S.hiddenPoles = poles - shownPoles;
      if ((was > 0) !== (S.hiddenPoles > 0)) requestDraw();
    }
    if (pn === S.panels[0]) {
      S.labelBoxes = placedLabels.map((x) => ({ text: x.it.text, x: x.b.x, y: x.b.y, w: x.b.w, h: x.b.h, line: x.it.line, end: x.it.end, alpha: x.it.alpha === undefined ? 1 : x.it.alpha,
        leadFrom: x.it.leadFrom || null, trail: !!x.it.trail, halo: !!x.it.halo, caption: !!x.it.alongCaption }));
      S.markBoxes = blocked.filter((b) => b.mark);
    }
    if (pn === S.panels[0]) S.lineEnds = labels.filter((l) => l.line).map((l) => ({ line: l.line, end: l.end, x: l.x, y: l.y }));
  }

  function spikeDirs() {
    const v = S.view, B = currentBasis();
    if (v.kind === "group" || v.kind === "sphere") {
      const dirs = curDirs();
      return S.model.lineIds.map((id) => [id, R3.apply(B, dirs[id])]);
    }
    if (v.kind === "pca" && S.pca) return S.model.lineIds.filter((id) => G.len(S.pca.dirs[id]) >= 0.3).map((id) => [id, G.scale(S.pca.dirs[id], S.pca.scale)]);
    if (v.kind === "free" || v.kind === "pas") return viewAxes(v).map((id, k) => [id, [[1, 0, 0], [0, 1, 0], [0, 0, 1]][k]]);
    if (v.kind === "time") return v.lines.map((id, k) => [id, [[0, 1, 0], [0, 0, 1]][k]]);
    return [];
  }
  function spikesFromScore(sc, d, segs, alpha, w) {
    spikeDirs().forEach(([id, u]) => {
      if (S.isolate && id !== S.isolate) return;
      const l = sc.lines[id] || viewLineScore(sc, id);
      if (!l || l.position === null || l.position === undefined) return;
      const def = lineDef(id);
      const col = G.hexRgb(l.position < 0 ? def.colour_a : def.colour_b);
      segs.push({ a: d, b: G.add(d, G.scale(u, l.position)), c: [...col, l.placed ? alpha : alpha * 0.75], w, dash: l.placed ? 0 : 4 });
    });
  }
  function spikes(i, d, segs, alpha, w) { if (d) spikesFromScore(S.people[i].cur, d, segs, alpha, w); }

  // ---- Compare with two people: each a large star (its spikes only), centred in its own panel
  // the longest spike of the pair (in scene units): both stars are drawn to this one scale
  function starReach(sel) {
    const dirs = spikeDirs();
    let m = 0;
    sel.forEach((i) => {
      const sc = S.people[i].cur;
      dirs.forEach(([id, u]) => {
        if (S.isolate && id !== S.isolate) return;
        const l = sc.lines[id] || viewLineScore(sc, id);
        if (l && l.position !== null && l.position !== undefined) m = Math.max(m, Math.abs(l.position) * G.len(u));
      });
    });
    return m > 0.05 ? m : 1;
  }
  function drawStar(pn) {
    const sc = S.scene, r = pn.rect, i = pn.person, p = S.people[i], pc = p.cur;
    const tf = Math.tan(sc.cam.fov / 2);
    // the longest spike reaches up to 0.85 of the way from the centre to the nearer panel edge; the extra reach in
    // the distance keeps a spike pointing at the viewer from swelling much
    const dist = pn.reach / (0.85 * tf * Math.min(1, r.w / r.h)) + pn.reach;
    pn.cam = { R: sc.cam.R, dist, pan: [0, 0], fov: sc.cam.fov, target: [0, 0, 0] };
    const m = sc.matrices(r, pn.cam);
    const segs = [], top = [], labels = [], spk = [];
    const ext = pn.reach * 1.12;
    // a faint ring at position 1 in the plane of the screen, when it falls inside the panel
    if (pn.reach * 1.4 >= 1) {
      const RT = R3.transpose(sc.cam.R), ax = R3.apply(RT, [1, 0, 0]), ay = R3.apply(RT, [0, 1, 0]), N = 96;
      for (let k = 0; k < N; k++) {
        const a0 = (k / N) * 2 * Math.PI, a1 = ((k + 1) / N) * 2 * Math.PI;
        segs.push({ a: G.add(G.scale(ax, Math.cos(a0)), G.scale(ay, Math.sin(a0))), b: G.add(G.scale(ax, Math.cos(a1)), G.scale(ay, Math.sin(a1))), c: [0.5, 0.6, 0.7, 0.14], w: 1 });
      }
    }
    spikeDirs().forEach(([id, u]) => {
      const def = lineDef(id), ul = G.len(u) || 1, un = G.scale(u, 1 / ul);
      const dim = !!(S.isolate && id !== S.isolate);
      // each line's direction, faint, through the centre
      segs.push({ a: G.scale(un, -ext), b: [0, 0, 0], c: [...G.hexRgb(def.colour_a), dim ? 0.05 : 0.15], w: 1 });
      segs.push({ a: [0, 0, 0], b: G.scale(un, ext), c: [...G.hexRgb(def.colour_b), dim ? 0.05 : 0.15], w: 1 });
      const l = pc.lines[id] || viewLineScore(pc, id);
      if (dim || !l || l.position === null || l.position === undefined) return;
      spk.push({ id, def, l, tip: G.scale(u, l.position), col: G.hexRgb(l.position < 0 ? def.colour_a : def.colour_b) });
    });
    spk.forEach((s) => segs.push({ a: [0, 0, 0], b: s.tip, c: [0.03, 0.04, 0.06, 0.8], w: 7 }));
    spk.forEach((s) => {
      segs.push({ a: [0, 0, 0], b: s.tip, c: [...s.col, s.l.placed ? 0.97 : 0.72], w: 3.6, dash: s.l.placed ? 0 : 5 });
      top.push({ p: s.tip, s: 8, c: [...s.col, 1], shape: 0, hollow: !s.l.placed });
    });
    top.push({ p: [0, 0, 0], s: 30, c: [...G.hexRgb(SEL_COLOURS[pn.k % 5]), 0.95], shape: 8 });
    top.push({ p: [0, 0, 0], s: 18, c: [...hueOf(p), 1], shape: shapeOf(p) });
    if (i === S.hover) top.push({ p: [0, 0, 0], s: 36, c: [1, 1, 1, 0.7], shape: 8 });
    sc.drawPanel(m, segs, null);
    sc.drawPanel(m, null, top);
    const c0 = sc.project(m, [0, 0, 0]);
    let reachPx = 0;
    // the pole each of the longest spikes leans toward, at its tip, with a leader if moved off it
    spk.slice().sort((a, b) => Math.abs(b.l.position) - Math.abs(a.l.position)).forEach((s, k) => {
      const pr = sc.project(m, s.tip);
      if (!pr || !c0) return;
      reachPx = Math.max(reachPx, Math.hypot(pr[0] - c0[0], pr[1] - c0[1]));
      if (k >= 8) return;
      const pole = s.l.position < 0 ? s.def.pole_a : s.def.pole_b;
      labels.push({ x: pr[0], y: pr[1], dx: pr[0] - c0[0], dy: pr[1] - c0[1], text: pole + " " + fmt(s.l.position), color: lightText(s.l.position < 0 ? s.def.colour_a : s.def.colour_b),
        size: 11, bold: k < 3, prio: 50 + Math.abs(s.l.position) * 40, maxR: 64, leadFrom: [pr[0], pr[1]], star: true });
    });
    if (c0) S.screen.push({ i, x: c0[0], y: c0[1], r: 10, star: pn.k });
    const ctx = sc.ctx;
    ctx.save();
    ctx.beginPath(); ctx.rect(r.x, r.y, r.w, r.h); ctx.clip();
    ctx.strokeStyle = "#2a3542"; ctx.strokeRect(r.x + 0.5, r.y + 0.5, r.w - 1, r.h - 1);
    ctx.font = "600 12px system-ui, sans-serif";
    const tw = ctx.measureText(pn.title).width + 10;
    const tb = { x: r.x + 8, y: r.y + r.h - 26, w: tw, h: 18 };
    ctx.fillStyle = "rgba(14,18,23,0.9)"; ctx.fillRect(tb.x, tb.y, tb.w, tb.h);
    ctx.fillStyle = SEL_COLOURS[pn.k % 5]; ctx.textBaseline = "middle"; ctx.fillText(pn.title, tb.x + 5, tb.y + 9.5);
    const ring = c0 ? [{ x: c0[0] - 16, y: c0[1] - 16, w: 32, h: 32 }] : [];
    const placed = sc.placeLabels(labels, r, [tb].concat(ring));
    sc.drawLabels(placed);
    ctx.restore();
    S.starInfo[pn.k] = { i, cx: c0 ? c0[0] : null, cy: c0 ? c0[1] : null, rect: r, reachPx, spikes: spk.length, labels: placed.map((x) => x.it.text) };
  }

  // ---- trails: weekly points for selected people; the export's takes for everyone shown
  function weekly(p) {
    const key = S.asOfIso;
    if (p.cache.key === key) return p.cache.weeks;
    const ts = [];
    if (p.firstMs !== null && p.firstMs <= S.asOfMs) {
      for (let t = Math.floor(p.firstMs / DAY) * DAY; t < S.asOfMs; t += 7 * DAY) ts.push(D.endOfDayIso(t));
      p.takeMs.forEach((t) => { if (t <= S.asOfMs) ts.push(D.endOfDayIso(t)); });
      ts.push(S.asOfIso);
    }
    const uniq = [...new Set(ts)].sort();
    const weeks = uniq.map((iso) => ({ iso, ms: D.msOf(iso), take: p.takeMs.some((t) => D.endOfDayIso(t) === iso), sc: D.withGathered(p.raw, S.model.score(p.rows, iso, { behind: false, ghosts: false }), iso) }))
      .filter((w) => w.sc.latestCount > 0);
    p.cache = { key, weeks };
    return weeks;
  }
  PX.app.weekly = weekly;
  function trails(members, segs, top) {
    const B = isFrameView(S.view) ? currentBasis() : R3.ident();
    // sel: the selected person's place in the selection (bright, thick, a marker per take), or -1
    const draw1 = (p, pts, sel) => {
      if (pts.length < 2) return;
      const t0 = pts[0].ms, t1 = pts[pts.length - 1].ms;
      let prev = null, first = null, last = null;
      const cols = [];  // the colour of each segment, first to last (read by the headless test)
      const ring = sel >= 0 ? G.hexRgb(S.mode === "cloud" && sel === 0 ? "#ffffff" : SEL_COLOURS[sel % 5]) : null;
      pts.forEach((w) => {
        const pl = placeScore(w.sc, undefined, p, w.ms);
        if (!pl) { prev = null; return; }
        const d = R3.apply(B, pl.w);
        const t = t1 > t0 ? (w.ms - t0) / (t1 - t0) : 1;
        if (sel >= 0) {
          const col = G.mix([0.62, 0.55, 1.0], [1, 1, 1], t);
          if (prev) {
            segs.push({ a: prev, b: d, c: [0.03, 0.04, 0.06, 0.75], w: 7.5 });
            segs.push({ a: prev, b: d, c: [...col, 0.6 + 0.4 * t], w: 3.8 });
          }
          if (w.take) {
            top.push({ p: d, s: 12, c: [0.03, 0.04, 0.06, 0.9], shape: 0 });
            top.push({ p: d, s: 9, c: [...col, 1], shape: 0 });
            top.push({ p: d, s: 15, c: [...ring, 0.95], shape: 8, block: true });
          }
          if (!first) first = { d, ms: w.ms };
          last = { d, ms: w.ms };
        } else {
          const col = G.mix([0.42, 0.36, 0.84], [0.93, 0.96, 1.0], t);
          if (prev) { segs.push({ a: prev, b: d, c: [...col, 0.25 + 0.75 * t], w: 2.6 }); cols.push(col); }
          if (w.take) top.push({ p: d, s: 6, c: [...col, 0.5 + 0.5 * t], shape: 0 });
        }
        prev = d;
      });
      if (sel >= 0 && first && trailLabels) trailLabels.push(first, last);
      if (sel < 0 && cols.length >= 2) S.trailStats.push({ id: p.id, segs: cols.length, first: cols[0], last: cols[cols.length - 1] });
    };
    S.trailStats = [];
    let trailLabels = S.trailEnds = [];
    if (S.trails) S.selected.forEach((i, k) => { if (!members || members.has(i)) draw1(S.people[i], weekly(S.people[i]), k); });
    trailLabels = null;
    if (S.trailsAll && S.place.size <= 400) S.place.forEach((pl, i) => {
      if (members && !members.has(i)) return;
      if (S.selected.indexOf(i) >= 0 && S.trails) return;
      const p = S.people[i];
      const pts = (p.raw.takes || []).filter((t) => D.msOf(t.as_of) <= S.asOfMs && t.kind !== "now").map((t) => ({ ms: D.msOf(t.as_of), take: true, sc: D.withGathered(p.raw, t, t.as_of) }));
      pts.push({ ms: S.asOfMs, take: false, sc: p.cur });
      draw1(p, pts, -1);
    });
  }

  // ---- ghosts: observer twin and ideal ghost on MF, before-16 ghost on SENSES and MANNER
  function ghosts(i, d, m, segs, top, labels) {
    const p = S.people[i], g = p.cur.ghosts || {};
    const v = S.view, axes = viewAxes(v);
    Object.keys(g).forEach((key) => {
      const val = g[key];
      if (val === null || val === undefined) return;
      const line = key.split("_").slice(1).join("_"), kind = key.split("_")[0];
      if (!S.model.line[line]) return;
      const sc = JSON.parse(JSON.stringify({ lines: p.cur.lines, views: p.cur.views }));
      const was = sc.lines[line];
      let w = null;
      if (v.kind === "group" || v.kind === "free" || v.kind === "time") {
        if (axes.indexOf(line) < 0 || was.position === null) return;
        sc.lines[line] = Object.assign({}, was, { position: val, placed: true });
        const pl = placeScore(sc, undefined, p); if (pl) w = pl.w;
      } else if (v.kind === "sphere") {
        sc.lines[line] = Object.assign({}, was, { position: val, placed: true });
        const pl = placeScore(Object.assign(sc, { sphere: null })); if (pl) w = pl.w;
      }
      if (!w) return;
      const gd = R3.apply(isFrameView(v) ? currentBasis() : R3.ident(), w);
      const name = kind === "observer" ? "observer twin" : kind === "ideal" ? "ideal" : "before 16";
      segs.push({ a: d, b: gd, c: [0.85, 0.85, 0.9, 0.7], w: 1.3, dash: 3 });
      top.push({ p: gd, s: 11, c: [0.92, 0.92, 0.96, 0.9], shape: kind === "observer" ? 0 : kind === "ideal" ? 3 : 5, hollow: true });
      const pr = S.scene.project(m, gd);
      if (pr) labels.push({ x: pr[0], y: pr[1], dx: 1, dy: 0.4, text: name + " " + line + " " + fmt(val), color: "#cfd6de", size: 10, prio: 70, maxR: 40 });
    });
  }

  function drawReadout() {
    const v = S.view, el = $("readout");
    const parts = [];
    const vn = viewName(v);
    parts.push("<b>" + esc(vn.title) + "</b>");
    if (vn.sub) parts.push(vn.sub);
    const shownN = S.place.size;
    let line = shownN.toLocaleString() + " shown";
    if (S.mode === "cloud") line += " of " + S.filtered.length.toLocaleString() + " passing the filters (" + S.started.toLocaleString() + " with answers by this date)";
    if (S.noPlace) line += "; " + S.noPlace + " without a position here";
    if (S.lowConf) line += "; " + S.lowConf + " below the minimum " + (v.kind === "sphere" || v.kind === "pca" ? "fit" : "confidence");
    parts.push(line);
    if (v.kind === "sphere" && shownN) {
      const fits = [...S.place.values()].map((p) => p.fit).filter((x) => x !== null);
      parts.push("Mean fit " + mean(fits).toFixed(2) + " (how much of the 21 positions each place reproduces; 0.14 for a profile with no pattern). Low fit: read the spikes.");
    }
    if (S.dirsOverride) parts.push('<span class="warn">Lines moved by hand: view only. Reset view restores the frame.</span>');
    if (S.hiddenPoles > 0 && manyLines()) parts.push(S.hiddenPoles + " of the pole names left out for room: hover near a line to bring up its names, or hide a side panel");
    if (S.selected.length === 1) {
      const p = S.people[S.selected[0]], pl = S.place.get(p.i);
      if (pl) {
        const sp = p.cur.sphere;
        parts.push("Selected " + esc(p.id) + (sp.x ? ": in the sphere view fit " + sp.fit.toFixed(2) + ", visible share " + sp.visible_share.toFixed(2) + ", hidden share " + sp.hidden_share.toFixed(2) : ": fewer than 3 lines placed, no sphere point"));
      }
    }
    // the full text, for the PNG and for the card when it is open
    S.readoutLines = parts.map((s) => { const d = document.createElement("div"); d.innerHTML = s; return d.textContent; });
    // in the sphere view (and the fit view) the card is folded to one line by default, so it covers less of
    // the scene; a click on it opens it, another folds it again. Lines moved by hand stay said when folded.
    const foldable = v.kind === "sphere" || v.kind === "pca";
    const open = !foldable || !!S.readoutOpen[v.kind];
    let html;
    if (open) {
      html = parts.map((s) => "<div>" + s + "</div>").join("") + (foldable ? "<div class='fold'><a href='#' data-fold='1'>▴ fold to one line</a></div>" : "");
    } else {
      let one = "<b>" + esc(vn.title) + "</b> · " + shownN.toLocaleString() + " shown";
      const mf = v.kind === "sphere" ? mean([...S.place.values()].map((p) => p.fit).filter((x) => x !== null)) : null;
      if (mf !== null) one += " · mean fit " + mf.toFixed(2);
      html = "<div class='one'>" + one + " <a href='#' data-fold='0' title='Open the card: what the view shows, counts, the mean fit, pole names left out, the selected person'>▾ more</a></div>" +
        (S.dirsOverride ? '<div><span class="warn">Lines moved by hand: view only.</span></div>' : "");
    }
    el.classList.toggle("folded", !open);
    if (html !== S.readoutHtml) {
      el.innerHTML = html; S.readoutHtml = html;
      const t = el.querySelector("[data-fold]");
      if (t) t.onclick = (e) => { e.preventDefault(); S.readoutOpen[S.view.kind] = t.dataset.fold === "0"; requestDraw(); };
    }
    // Solo and Compare before anyone is picked: say how to pick
    const need = S.mode === "solo" ? 1 : S.mode === "compare" ? 2 : 0;
    const hint = $("hint");
    if (need && S.selected.length < need) {
      const how = S.contextOn ? "click one of the faint points" : "turn on the faint cloud under Channels and click a point";
      hint.textContent = S.mode === "solo"
        ? "Solo: no one picked yet. To pick a person, " + how + ", or a row in the List tab (or switch to Cloud and click one)."
        : "Compare: " + S.selected.length + " picked; pick 2 to 5. Each click on a faint point adds one" + (S.contextOn ? "" : " (turn on the faint cloud under Channels)") + "; shift-click rows in the List tab also adds.";
      hint.hidden = false;
    } else hint.hidden = true;
  }
  function viewName(v) {
    if (v.kind === "group") {
      const t = triad(v.id);
      return { title: "Group " + v.id.replace(/^T/, "") + ": " + t.name, sub: "x " + t.lines[0] + ", y " + t.lines[1] + ", z " + t.lines[2] + " · an exact 3-axis scatter of these three lines" };
    }
    if (v.kind === "pas") {
      const pv = pasView();
      return { title: pv.name, sub: "x " + pv.lines[0].id + ", y " + pv.lines[1].id + ", z " + pv.lines[2].id + ' · <span class="warn">the instrument\'s own axes, outside the 21 lines; the one place a question counts on a second line</span>' };
    }
    if (v.kind === "time") {
      return { title: "Timeline: " + (v.axis === "age" ? "age at the as-of date" : "birth date") + " across",
        sub: "x " + (v.axis === "age" ? "age (youngest left)" : "birth date (earliest born left)") + ", y " + v.lines[0] + ", z " + v.lines[1] +
          " · the sort by " + (v.axis === "age" ? "age" : "birth date") + " laid out in 3-D; y and z are exact positions on those two lines" };
    }
    if (v.kind === "free") return { title: "Free view", sub: "x " + v.lines[0] + ", y " + v.lines[1] + ", z " + v.lines[2] + " · these three lines put at right angles on screen: an exact scatter of the three" };
    if (v.kind === "sphere") return { title: "Sphere view: all 21 lines", sub: "each point is the best fit to every placed line; spikes show every position" };
    if (v.kind === "pca") return { title: "Fit to these people (view only)", sub: S.pca ? '<span class="warn">directions from the shown cloud\'s own correlations; they move whenever people join; never the sky frame.</span> Shares of the spread: ' + S.pca.share.map((s) => (s * 100).toFixed(0) + "%").join(", ") + "; each line drawn in proportion to its loading (lines under 0.3 left out)" : "" };
    return { title: "" };
  }
  PX.app.viewName = viewName;

  // ---------------------------------------------------------------- hover card
  function hoverCard(i, x, y) {
    const el = $("hover");
    if (i < 0) { el.hidden = true; return; }
    const p = S.people[i];
    const ls = S.model.lineIds.map((id) => [id, p.cur.lines[id]]).filter(([, l]) => l.placed).sort((a, b) => Math.abs(b[1].position) - Math.abs(a[1].position)).slice(0, 3);
    const conf = mean(S.model.lineIds.filter((id) => p.cur.lines[id].placed).map((id) => p.cur.lines[id].confidence));
    const pl = S.place.get(i);
    el.innerHTML = "<b>" + esc(p.id) + "</b>" + (p.generated ? ' <span class="muted">(generated)</span>' : "") +
      "<div class='muted'>born " + esc(p.birthDate || "–") + (p.age !== null ? " · age " + Math.floor(p.age) : "") + " · " + p.nAns + " answers</div>" +
      ls.map(([id, l]) => {
        const def = S.model.line[id];
        const pole = l.position < 0 ? def.pole_a : def.pole_b;
        const col = lightText(l.position < 0 ? def.colour_a : def.colour_b);
        return "<div><span style='color:" + col + "'>" + esc(pole) + "</span> " + fmt(l.position) + " <span class='muted'>" + id + "</span></div>";
      }).join("") +
      (S.view.kind === "pas" ? pasView().lines.map((l) => { const r = p.cur.views[pasView().id].lines[l.id]; return "<div>" + esc(l.id) + " " + fmt(r.position) + (r.placed ? "" : " (not yet placed)") + " <span class='muted'>PAS view</span></div>"; }).join("") : "") +
      "<div class='muted'>confidence " + (conf === null ? "–" : conf.toFixed(2)) + (pl && pl.fit !== null && pl.fit !== undefined && S.view.kind === "sphere" ? " · fit " + pl.fit.toFixed(2) : "") + (pl && pl.partial ? " · some lines not yet placed" : "") + "</div>";
    el.hidden = false;
    const st = $("stage").getBoundingClientRect();
    const w = el.offsetWidth, h = el.offsetHeight;
    el.style.left = Math.min(st.width - w - 6, x + 14) + "px";
    el.style.top = Math.min(st.height - h - 6, y + 14) + "px";
  }

  // ---------------------------------------------------------------- selection
  function select(i, add) {
    if (i < 0) return;
    if (add) {
      const k = S.selected.indexOf(i);
      if (k >= 0) S.selected.splice(k, 1); else { S.selected.push(i); if (S.selected.length > 5) S.selected.shift(); }
    } else S.selected = [i];
    S.nearSet = null;
    if (S.mode !== "cloud") clearHover();  // Solo and Compare change the layout under the mouse
    S.focusLine = S.focusLine || null;
    relayout(S.mode === "cloud" ? 1 : 400);
    PX.panels.all();
  }
  PX.app.select = select;
  // the layout can change under the mouse: the old hover card goes (the next mouse move brings a new one)
  function clearHover() { S.hover = -1; $("hover").hidden = true; }
  PX.app.clearHover = clearHover;
  function setMode(m) {
    S.mode = m;
    clearHover();
    document.querySelectorAll("#modeBtns button").forEach((b) => b.classList.toggle("on", b.dataset.mode === m));
    const notes = {
      cloud: "Everyone passing the filters. Click a point to select it; shift-click adds it to the compare set (up to 5).",
      solo: "One person: spikes, trail, ghosts and the Lines tab. Pick someone by clicking a point or a row in List.",
      compare: "2 to 5 people: each click on a point adds one (or shift-click a row in List). With exactly two, they stand side by side as large stars under an overview strip; click a faint point in the overview to add a third.",
    };
    $("modeNote").textContent = notes[m];
    relayout(500);
    PX.panels.all();
  }
  PX.app.setMode = setMode;

  // ---------------------------------------------------------------- controls
  function buildControls() {
    const M = S.model;
    // group buttons: the seven groups, then the instrument's own view
    const gb = $("groupBtns");
    gb.innerHTML = "";
    M.triads.forEach((t) => {
      const b = document.createElement("button");
      b.dataset.view = "group:" + t.id;
      b.innerHTML = esc(t.id.replace("T", "") + " " + t.name) + "<span class='ax'>" + t.lines.join(" · ") + "</span>";
      b.onclick = () => snapView({ kind: "group", id: t.id });
      gb.appendChild(b);
    });
    M.views.forEach((v) => {
      const b = document.createElement("button");
      b.className = "inst";
      b.dataset.view = "pas:" + v.id;
      b.title = v.note;
      b.innerHTML = esc(v.name) + "<span class='ax'>The instrument's own axes; they stand outside the 21 lines</span>";
      b.onclick = () => snapView({ kind: "pas", id: v.id });
      gb.appendChild(b);
    });
    const vb = $("viewBtns");
    vb.innerHTML = "";
    [["sphere", "Sphere view (21 lines)"], ["free", "Free view"], ["time", "Timeline (birth date)"], ["pca", "Fit to these people"]].forEach(([k, label]) => {
      const b = document.createElement("button");
      b.className = "btn small";
      b.dataset.view = k;
      b.textContent = label;
      b.onclick = () => {
        if (k === "free") snapView({ kind: "free", lines: S.freeLines.slice() });
        else if (k === "time") snapView({ kind: "time", axis: S.timeAxis, lines: S.timeLines.slice() });
        else snapView({ kind: k });
      };
      vb.appendChild(b);
    });
    // free view pickers
    S.freeLines = S.freeLines && S.freeLines.every((id) => M.line[id]) ? S.freeLines : [M.lineIds[0], M.line.MF ? "MF" : M.lineIds[1], M.line.MIND ? "MIND" : M.lineIds[2]];
    const fp = $("freePick");
    fp.innerHTML = "";
    ["x", "y", "z"].forEach((ax, k) => {
      const lab = document.createElement("span"); lab.textContent = ax; fp.appendChild(lab);
      const s = document.createElement("select");
      M.lines.forEach((l) => { const o = document.createElement("option"); o.value = l.id; o.textContent = l.id + ": " + l.pole_a + " ↔ " + l.pole_b; s.appendChild(o); });
      s.value = S.freeLines[k];
      s.onchange = () => { S.freeLines[k] = s.value; snapView({ kind: "free", lines: S.freeLines.slice() }); };
      fp.appendChild(s);
    });
    // timeline pickers: the axis across, two lines up and deep
    S.timeLines = S.timeLines && S.timeLines.every((id) => M.line[id]) ? S.timeLines : [M.line.MF ? "MF" : M.lineIds[0], M.line.PEOPLE ? "PEOPLE" : M.lineIds[1]];
    const tp = $("timePick");
    tp.innerHTML = "";
    const tl = document.createElement("span"); tl.textContent = "x"; tp.appendChild(tl);
    const ta = document.createElement("select");
    ta.id = "timeAxis";
    ta.innerHTML = "<option value='birth'>birth date</option><option value='age'>age at the as-of date</option>";
    ta.value = S.timeAxis;
    ta.onchange = () => { S.timeAxis = ta.value; snapView({ kind: "time", axis: S.timeAxis, lines: S.timeLines.slice() }); };
    tp.appendChild(ta);
    ["y", "z"].forEach((ax, k) => {
      const lab = document.createElement("span"); lab.textContent = ax; tp.appendChild(lab);
      const s = document.createElement("select");
      s.id = "timeLine" + ax;
      M.lines.forEach((l) => { const o = document.createElement("option"); o.value = l.id; o.textContent = l.id + ": " + l.pole_a + " ↔ " + l.pole_b; s.appendChild(o); });
      s.value = S.timeLines[k];
      s.onchange = () => { S.timeLines[k] = s.value; snapView({ kind: "time", axis: S.timeAxis, lines: S.timeLines.slice() }); };
      tp.appendChild(s);
    });
    // hue, isolate
    const hs = $("selHue");
    hs.innerHTML = "";
    M.lines.forEach((l) => { const o = document.createElement("option"); o.value = "line:" + l.id; o.textContent = l.id + ": " + l.pole_a + " ↔ " + l.pole_b; hs.appendChild(o); });
    M.views.forEach((v) => v.lines.forEach((l) => { const o = document.createElement("option"); o.value = "line:" + l.id; o.textContent = l.id + " (PAS view): " + l.pole_a + " ↔ " + l.pole_b; hs.appendChild(o); }));
    const ob = document.createElement("option"); ob.value = "birth"; ob.textContent = "birth date (older to younger)"; hs.appendChild(ob);
    hs.value = S.hue;
    const is = $("selIsolate");
    is.innerHTML = "<option value=''>none</option>" + M.lines.map((l) => "<option value='" + l.id + "'>" + l.id + ": " + esc(l.pole_a) + " ↔ " + esc(l.pole_b) + "</option>").join("");
    is.value = S.isolate;
    // shape, split
    const cats = S.catFields;
    $("selShape").innerHTML = ["sex_at_birth", "gender_identity", "orientation"].map((id) => "<option value='" + id + "'>" + cats.find((c) => c.id === id).label + "</option>").join("") +
      cats.filter((c) => ["sex_at_birth", "gender_identity", "orientation"].indexOf(c.id) < 0).map((c) => "<option value='" + c.id + "'>" + esc(c.label) + "</option>").join("") + "<option value='none'>same for everyone</option>";
    $("selShape").value = S.shape;
    $("selSplit").innerHTML = "<option value=''>no split</option>" + cats.map((c) => "<option value='" + c.id + "'>" + esc(c.label) + "</option>").join("");
    $("selSplit").value = S.split;
    computeShapeOrder();
    // ranges for size and hue by birth date
    S.maxAns = Math.max(1, ...S.people.map((p) => (p.raw.answers || []).length));
    const bs = S.people.map((p) => p.birthMs).filter((v) => v !== null);
    S.birthLo = bs.length ? Math.min(...bs) : 0; S.birthHi = bs.length ? Math.max(...bs) : 1;
    const ag = S.people.map((p) => D.age(p.birthMs, S.maxMs)).filter((v) => v !== null);
    S.ageLo = ag.length ? Math.min(...ag) : 0; S.ageHi = ag.length ? Math.max(...ag) : 1;
    buildFilters();
    updateViewButtons();
    chanSummary();
  }
  // the closed Channels block says what hue, size and shape show now
  function chanSummary() {
    const t = (id) => { const e = $(id); const o = e.options[e.selectedIndex]; return o ? o.textContent.split(":")[0].split(" (")[0] : ""; };
    $("chanSum").textContent = "hue " + t("selHue") + " · size " + t("selSize") + " · shape " + t("selShape") + (S.isolate ? " · isolate " + S.isolate : "") + (S.split ? " · split by " + t("selSplit") : "");
  }

  function updateViewButtons() {
    const v = S.view;
    const key = v.kind === "group" ? "group:" + v.id : v.kind === "pas" ? "pas:" + v.id : v.kind;
    document.querySelectorAll("#groupBtns button, #viewBtns button").forEach((b) => b.classList.toggle("on", b.dataset.view === key));
    $("freePick").hidden = v.kind !== "free";
    $("timePick").hidden = v.kind !== "time";
    const notes = {
      group: "One group of three lines at exact right angles: each point sits at the person's three positions.",
      pas: "The instrument's own axes, drawn as the PAS draws them. They stand outside the 21 lines and take no part in the sphere view. Here PASQ answers count a second time: the only place a question counts on two lines. Full note in Legend.",
      free: "Any three lines, put on screen at right angles.",
      time: "Birth date (or age at the as-of date) across, two lines of your choice up and deep: the sort by birth date as a scatter. With age, a trail runs to the right as the person ages.",
      sphere: "All 21 lines at once; each person a point placed by every line they have, with 21 spikes. Double-click a line to look along it; drag a pole name to move a line (view only).",
      pca: "Directions from the shown people's own correlations. A view only: it moves whenever people join and is never the sky frame.",
    };
    $("viewNote").textContent = notes[v.kind] || "";
  }

  function buildFilters() {
    const el = $("filters");
    const f = S.f;
    const cats = S.catFields;
    let h = "";
    h += "<div class='field'>Birth date from / to<div class='rng'><input type='date' id='fBirthFrom'><input type='date' id='fBirthTo'></div></div>";
    h += "<div class='field'>Age at the as-of date, min / max<div class='rng'><input type='number' id='fAgeMin' min='0' max='120'><input type='number' id='fAgeMax' min='0' max='120'></div></div>";
    h += "<div class='field'>Took an exam between<div class='rng'><input type='date' id='fTakeFrom'><input type='date' id='fTakeTo'></div></div>";
    h += "<div class='field'>Own presentation 1–7, min / max<div class='rng'><input type='number' id='fOwnMin' min='1' max='7'><input type='number' id='fOwnMax' min='1' max='7'></div></div>";
    h += "<div class='field'>Partner presentation 1–7, min / max<div class='rng'><input type='number' id='fPartMin' min='1' max='7'><input type='number' id='fPartMax' min='1' max='7'></div></div>";
    h += "<div class='field'>Answers at least<input type='number' id='fAnsMin' min='0'></div>";
    h += "<div class='field'>Minimum confidence (fit in the sphere view) <span id='fConfV'>0.00</span><input type='range' id='fConf' min='0' max='1' step='0.05' value='0'></div>";
    cats.forEach((c) => {
      const cnt = {};
      S.people.forEach((p) => { const v = c.get(p); cnt[v] = (cnt[v] || 0) + 1; });
      const vals = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a]);
      h += "<details data-cat='" + c.id + "'><summary>" + esc(c.label) + " <span class='cnt'></span></summary><div class='chips'>" +
        vals.map((v) => "<label><input type='checkbox' checked data-cat='" + c.id + "' value='" + esc(v) + "'>" + esc(v) + " <span class='muted'>" + cnt[v] + "</span></label>").join("") + "</div></details>";
    });
    h += "<div class='field'>Line ranges (brush a row in the Lines tab)<div id='fBrushes' class='note'></div></div>";
    h += "<label class='chk'><input type='checkbox' id='fBrushFilter'> brushed ranges filter (otherwise they highlight)</label>";
    el.innerHTML = h;
    // applied as typed (after a short pause) and again on change, so a box need not lose focus first
    let typing = null;
    const bind = (id, key) => {
      const e = $(id);
      e.value = f[key];
      const apply = () => { clearTimeout(typing); if (f[key] !== e.value) { f[key] = e.value; filtersChanged(); } };
      e.oninput = () => { clearTimeout(typing); typing = setTimeout(apply, 250); };
      e.onchange = apply;
    };
    bind("fBirthFrom", "birthFrom"); bind("fBirthTo", "birthTo"); bind("fAgeMin", "ageMin"); bind("fAgeMax", "ageMax");
    bind("fTakeFrom", "takeFrom"); bind("fTakeTo", "takeTo"); bind("fOwnMin", "ownMin"); bind("fOwnMax", "ownMax");
    bind("fPartMin", "partMin"); bind("fPartMax", "partMax"); bind("fAnsMin", "answersMin");
    $("fConf").value = f.confMin;
    $("fConf").oninput = () => { f.confMin = +$("fConf").value; $("fConfV").textContent = f.confMin.toFixed(2); filtersChanged(); };
    $("fBrushFilter").checked = f.brushFilter;
    $("fBrushFilter").onchange = () => { f.brushFilter = $("fBrushFilter").checked; filtersChanged(); };
    el.querySelectorAll("input[data-cat]").forEach((cb) => {
      cb.onchange = () => {
        const s = (f.cats[cb.dataset.cat] = f.cats[cb.dataset.cat] || new Set());
        if (cb.checked) s.delete(cb.value); else s.add(cb.value);
        filtersChanged();
      };
    });
    showBrushes();
  }
  function showBrushes() {
    const b = S.f.brushes, el = $("fBrushes");
    if (!el) return;
    const ks = Object.keys(b);
    el.innerHTML = ks.length ? ks.map((id) => id + " " + fmt(b[id][0]) + " to " + fmt(b[id][1]) + " <a href='#' data-unbrush='" + id + "'>×</a>").join("<br>") : "none";
    el.querySelectorAll("a[data-unbrush]").forEach((a) => { a.onclick = (e) => { e.preventDefault(); delete S.f.brushes[a.dataset.unbrush]; filtersChanged(); }; });
    document.querySelectorAll("#filters details[data-cat]").forEach((d) => {
      const s = S.f.cats[d.dataset.cat];
      d.querySelector(".cnt").textContent = s && s.size ? "(" + s.size + " left out)" : "";
    });
  }
  function filtersChanged() {
    showBrushes();
    relayout(250);
    PX.panels.all();
  }
  PX.app.filtersChanged = filtersChanged;

  // ---------------------------------------------------------------- mouse: turn, zoom, pan, pick, drag a line
  function wireStage() {
    const cv = $("gl");
    let drag = null;
    const pos = (e) => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
    cv.addEventListener("contextmenu", (e) => e.preventDefault());
    cv.addEventListener("mousedown", (e) => {
      if (!S.ready) return;
      const [x, y] = pos(e);
      let mode = e.button === 2 || e.button === 1 || e.ctrlKey || e.metaKey ? "pan" : "orbit";
      let lineEnd = null;
      if (mode === "orbit" && S.view.kind === "sphere" && S.lineEnds) {
        // a pole name or a line end under the mouse: drag that line (view only)
        const box = (S.labelBoxes || []).find((b) => b.line && x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h);
        if (box) lineEnd = { line: box.line, end: box.end };
        else {
          const near = S.lineEnds.find((l) => Math.hypot(l.x - x, l.y - y) < 9);
          if (near) lineEnd = { line: near.line, end: near.end };
        }
        if (lineEnd) mode = "line";
      }
      drag = { mode, x, y, x0: x, y0: y, moved: false, shift: e.shiftKey, lineEnd };
    });
    // while the scene is being turned, zoomed or panned the haze is left out (plain points are cheap);
    // it comes back on the frame after the mouse lets go or the wheel stops
    let idle = null;
    const interact = (on) => {
      clearTimeout(idle);
      if (on) { S.interacting = true; return; }
      idle = setTimeout(() => { S.interacting = false; requestDraw(); }, 140);
    };
    window.addEventListener("mousemove", (e) => {
      if (!S.ready) return;
      const [x, y] = pos(e);
      if (drag) {
        const dx = x - drag.x, dy = y - drag.y;
        if (Math.hypot(x - drag.x0, y - drag.y0) > 3) { drag.moved = true; interact(true); }
        if (drag.mode === "orbit" && drag.moved) {
          S.camTo = null;
          S.scene.cam.R = R3.ortho(R3.mul(R3.mul(R3.axisAngle([1, 0, 0], dy * 0.008), R3.axisAngle([0, 1, 0], dx * 0.008)), S.scene.cam.R));
        } else if (drag.mode === "pan") {
          const k = S.scene.cam.dist * 0.0016;
          S.scene.cam.pan = [S.scene.cam.pan[0] + dx * k, S.scene.cam.pan[1] - dy * k];
        } else if (drag.mode === "line" && drag.moved) dragLine(drag.lineEnd, x, y);
        drag.x = x; drag.y = y;
        $("hover").hidden = true;
        requestDraw();
        return;
      }
      if (e.target !== cv) return;
      const i = PX.Scene.pick(S.screen, x, y, 7);
      if (i !== S.hover) { S.hover = i; requestDraw(); PX.panels.hoverChanged(); }
      hoverCard(i, x, y);
      const overEnd = S.view.kind === "sphere" && (S.lineEnds || []).some((l) => Math.hypot(l.x - x, l.y - y) < 9);
      cv.style.cursor = i >= 0 ? "pointer" : overEnd ? "grab" : "default";
      // with all 21 lines drawn, the line under the mouse brings up its two pole names
      if (manyLines()) {
        const L = i < 0 && S.panels ? lineAt(x, y) : null;
        const id = L ? L.id : null;
        if (id !== S.hoverLine) { S.hoverLine = id; requestDraw(); }
      } else if (S.hoverLine) S.hoverLine = null;
    });
    window.addEventListener("mouseup", (e) => {
      if (!drag) return;
      if (!S.ready) { drag = null; return; }
      const d = drag;
      drag = null;
      if (d.moved) interact(false);
      if (!d.moved && d.mode !== "pan") {
        const i = PX.Scene.pick(S.screen, d.x0, d.y0, 7);
        if (i >= 0) select(i, d.shift || S.mode === "compare");
      }
      if (d.mode === "line" && d.moved) { relayout(1); PX.panels.all(); }
    });
    cv.addEventListener("mouseleave", () => { if (S.hover >= 0) { S.hover = -1; requestDraw(); } $("hover").hidden = true; });
    cv.addEventListener("wheel", (e) => {
      e.preventDefault();
      if (!S.ready) return;
      const [x, y] = pos(e);
      zoomAt(x, y, Math.exp(e.deltaY * 0.0012));
      interact(true); interact(false);
      requestDraw();
    }, { passive: false });
    cv.addEventListener("dblclick", (e) => {
      if (!S.ready) return;
      // on a point: turn about it; on a line: look along it; elsewhere: back to the centre
      const [x, y] = pos(e);
      const i = PX.Scene.pick(S.screen, x, y, 7);
      if (i >= 0 && S.disp && S.disp.get(i)) { recentre(S.disp.get(i)); return; }
      const L = lineAt(x, y);
      if (L) lookAlong(L); else recentre(null);
    });
    window.addEventListener("keydown", (e) => {
      if (e.target.tagName === "INPUT" || e.target.tagName === "SELECT") return;
      if (e.key === "Escape" && S.ready) { S.selected = []; S.nearSet = null; relayout(1); PX.panels.all(); }
    });
  }
  // zoom by factor k toward the screen point (x, y): the place under the mouse stays under the mouse (on the
  // plane through the turning centre that faces the viewer), as in a map
  function zoomAt(x, y, k) {
    const sc = S.scene, cam = sc.cam;
    const pn = (S.panels || []).find((q) => x >= q.rect.x && x <= q.rect.x + q.rect.w && y >= q.rect.y && y <= q.rect.y + q.rect.h) || { rect: { x: 0, y: 0, w: sc.w, h: sc.h } };
    if (pn.star) return;  // a star panel keeps its own scale; zoom in the overview
    const pc = pn.cam || cam, r = pn.rect;
    const d0 = cam.dist, d1 = clamp(d0 * k, 1.2, 14);
    const kk = d1 / d0;
    if (kk === 1) return;
    const nx = ((x - r.x) / r.w) * 2 - 1, ny = 1 - ((y - r.y) / r.h) * 2;
    const th = Math.tan(pc.fov / 2), dist = pc.dist;
    const ax = nx * (r.w / r.h) * dist * th - cam.pan[0], ay = ny * dist * th - cam.pan[1];
    // keep (q + pan) / dist fixed for the point q under the mouse: pan' = (q + pan) * kk - q
    cam.pan = [(ax + cam.pan[0]) * kk - ax, (ay + cam.pan[1]) * kk - ay];
    cam.dist = d1;
  }
  PX.app.zoomAt = zoomAt;

  // the visible line nearest to a screen point
  function lineAt(x, y) {
    const m = S.scene.matrices(S.panels[0].rect, S.panels[0].cam);
    let best = null, bd = 9;
    visibleLines().forEach((L) => {
      const a = S.scene.project(m, G.scale(L.dir, -L.len)), b = S.scene.project(m, G.scale(L.dir, L.len));
      if (!a || !b) return;
      const vx = b[0] - a[0], vy = b[1] - a[1], l2 = vx * vx + vy * vy;
      const t = l2 ? clamp(((x - a[0]) * vx + (y - a[1]) * vy) / l2, 0, 1) : 0;
      const d = Math.hypot(a[0] + t * vx - x, a[1] + t * vy - y);
      if (d < bd) { bd = d; best = L; }
    });
    return best;
  }
  // double-click a line: turn the camera so that it points at the viewer
  function lookAlong(L) {
    const camd = R3.apply(S.scene.cam.R, L.dir);
    const turn = R3.between(camd, [0, 0, 1]);
    S.camFrom = S.scene.cam.R;
    S.camTo = R3.ortho(R3.mul(turn, S.scene.cam.R));
    S.lookedAlong = L.id;
    startAnim(600);
  }
  PX.app.lookAlong = (id) => { const L = visibleLines().find((l) => l.id === id); if (L) lookAlong(L); };
  // drag a line end: the line takes the direction under the mouse (sphere view, view only)
  function dragLine(le, x, y) {
    const sc = S.scene, m = sc.matrices(S.panels[0].rect, S.panels[0].cam);
    const r = m.rect;
    const nx = ((x - r.x) / r.w) * 2 - 1, ny = 1 - ((y - r.y) / r.h) * 2;
    const inv = (M) => { const o = new Float32Array(16); const I = invert4(M); for (let k = 0; k < 16; k++) o[k] = I[k]; return o; };
    const iv = inv(m.mvp);
    const p0 = G.M4.xform(iv, [nx, ny, -1, 1]), p1 = G.M4.xform(iv, [nx, ny, 1, 1]);
    const a = [p0[0] / p0[3], p0[1] / p0[3], p0[2] / p0[3]], b = [p1[0] / p1[3], p1[1] / p1[3], p1[2] / p1[3]];
    const dir = G.norm(G.sub(b, a));
    const R = SPHERE_MAX;
    const bq = G.dot(a, dir), cq = G.dot(a, a) - R * R, disc = bq * bq - cq;
    const hitP = disc >= 0 ? G.add(a, G.scale(dir, -bq - Math.sqrt(disc))) : G.add(a, G.scale(dir, -bq));
    let u = G.norm(hitP);
    if (le.end < 0) u = G.scale(u, -1);
    const world = R3.apply(R3.transpose(currentBasis()), u);
    S.dirsOverride = Object.assign({}, S.dirsOverride || {}, { [le.line]: world });
    computeShown();
    S.posTo = new Map();
    S.place.forEach((pl, i) => S.posTo.set(i, R3.apply(currentBasis(), pl.w)));
    S.posFrom = new Map();
  }
  function invert4(m) {
    const inv = new Array(16);
    inv[0] = m[5] * m[10] * m[15] - m[5] * m[11] * m[14] - m[9] * m[6] * m[15] + m[9] * m[7] * m[14] + m[13] * m[6] * m[11] - m[13] * m[7] * m[10];
    inv[4] = -m[4] * m[10] * m[15] + m[4] * m[11] * m[14] + m[8] * m[6] * m[15] - m[8] * m[7] * m[14] - m[12] * m[6] * m[11] + m[12] * m[7] * m[10];
    inv[8] = m[4] * m[9] * m[15] - m[4] * m[11] * m[13] - m[8] * m[5] * m[15] + m[8] * m[7] * m[13] + m[12] * m[5] * m[11] - m[12] * m[7] * m[9];
    inv[12] = -m[4] * m[9] * m[14] + m[4] * m[10] * m[13] + m[8] * m[5] * m[14] - m[8] * m[6] * m[13] - m[12] * m[5] * m[10] + m[12] * m[6] * m[9];
    inv[1] = -m[1] * m[10] * m[15] + m[1] * m[11] * m[14] + m[9] * m[2] * m[15] - m[9] * m[3] * m[14] - m[13] * m[2] * m[11] + m[13] * m[3] * m[10];
    inv[5] = m[0] * m[10] * m[15] - m[0] * m[11] * m[14] - m[8] * m[2] * m[15] + m[8] * m[3] * m[14] + m[12] * m[2] * m[11] - m[12] * m[3] * m[10];
    inv[9] = -m[0] * m[9] * m[15] + m[0] * m[11] * m[13] + m[8] * m[1] * m[15] - m[8] * m[3] * m[13] - m[12] * m[1] * m[11] + m[12] * m[3] * m[9];
    inv[13] = m[0] * m[9] * m[14] - m[0] * m[10] * m[13] - m[8] * m[1] * m[14] + m[8] * m[2] * m[13] + m[12] * m[1] * m[10] - m[12] * m[2] * m[9];
    inv[2] = m[1] * m[6] * m[15] - m[1] * m[7] * m[14] - m[5] * m[2] * m[15] + m[5] * m[3] * m[14] + m[13] * m[2] * m[7] - m[13] * m[3] * m[6];
    inv[6] = -m[0] * m[6] * m[15] + m[0] * m[7] * m[14] + m[4] * m[2] * m[15] - m[4] * m[3] * m[14] - m[12] * m[2] * m[7] + m[12] * m[3] * m[6];
    inv[10] = m[0] * m[5] * m[15] - m[0] * m[7] * m[13] - m[4] * m[1] * m[15] + m[4] * m[3] * m[13] + m[12] * m[1] * m[7] - m[12] * m[3] * m[5];
    inv[14] = -m[0] * m[5] * m[14] + m[0] * m[6] * m[13] + m[4] * m[1] * m[14] - m[4] * m[2] * m[13] - m[12] * m[1] * m[6] + m[12] * m[2] * m[5];
    inv[3] = -m[1] * m[6] * m[11] + m[1] * m[7] * m[10] + m[5] * m[2] * m[11] - m[5] * m[3] * m[10] - m[9] * m[2] * m[7] + m[9] * m[3] * m[6];
    inv[7] = m[0] * m[6] * m[11] - m[0] * m[7] * m[10] - m[4] * m[2] * m[11] + m[4] * m[3] * m[10] + m[8] * m[2] * m[7] - m[8] * m[3] * m[6];
    inv[11] = -m[0] * m[5] * m[11] + m[0] * m[7] * m[9] + m[4] * m[1] * m[11] - m[4] * m[3] * m[9] - m[8] * m[1] * m[7] + m[8] * m[3] * m[5];
    inv[15] = m[0] * m[5] * m[10] - m[0] * m[6] * m[9] - m[4] * m[1] * m[10] + m[4] * m[2] * m[9] + m[8] * m[1] * m[6] - m[8] * m[2] * m[5];
    let det = m[0] * inv[0] + m[1] * inv[4] + m[2] * inv[8] + m[3] * inv[12];
    det = det ? 1 / det : 0;
    return inv.map((v) => v * det);
  }

  // ---------------------------------------------------------------- exports: PNG, CSV, star-map print
  function download(name, blob) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
  function viewPNG() {
    draw();
    const sc = S.scene, c = document.createElement("canvas");
    c.width = sc.c.width; c.height = sc.c.height;
    const x = c.getContext("2d");
    x.drawImage(sc.c, 0, 0);
    x.drawImage(sc.o, 0, 0);
    // the readout, as text in the corner, so the picture says what it shows
    const lines = (S.readoutLines || []).slice();
    lines.push("as of " + S.asOfIso + " · " + S.source + (S.doc.export.generated ? " · generated people, not real" : ""));
    x.font = 12 * sc.dpr + "px system-ui, sans-serif";
    const w = Math.max(...lines.map((l) => x.measureText(l).width)) + 16 * sc.dpr;
    x.fillStyle = "rgba(14,18,23,0.86)";
    x.fillRect(6 * sc.dpr, c.height - (lines.length * 16 + 12) * sc.dpr, Math.min(w, c.width - 12), (lines.length * 16 + 6) * sc.dpr);
    x.fillStyle = "#dfe6ee";
    lines.forEach((l, k) => x.fillText(l, 14 * sc.dpr, c.height - (lines.length * 16 - k * 16 - 2) * sc.dpr - 4 * sc.dpr));
    return c.toDataURL("image/png");
  }
  PX.app.viewPNG = viewPNG;
  function savePNG() {
    const url = viewPNG();
    fetch(url).then((r) => r.blob()).then((b) => download("pole-sphere-" + S.asOfIso.slice(0, 10) + "-" + viewName(S.view).title.replace(/[^A-Za-z0-9]+/g, "-").toLowerCase() + ".png", b));
  }
  function selectionCSV() {
    const ppl = S.selected.length ? S.selected.map((i) => S.people[i]) : [...S.place.keys()].map((i) => S.people[i]);
    const M = S.model;
    const head = ["person_id", "star_id", "generated", "birth_date", "birth_time", "birth_time_uncertainty", "birth_place", "lat", "lon", "sex_at_birth", "gender_identity",
      "orientation", "sex_now", "own_presentation", "partner_presentation"].concat(Object.keys(S.people[0] ? S.people[0].cover : {}).map((k) => "raadsr_cover_" + k))
      .concat(["as_of", "age_at_as_of", "answers"]);
    M.lineIds.forEach((id) => head.push(id + "_position", id + "_placed", id + "_half_width", id + "_confidence", id + "_answered", id + "_shown", id + "_one_sided"));
    head.push("sphere_x", "sphere_y", "sphere_z", "fit", "visible_share", "lines_placed");
    M.views.forEach((v) => v.lines.forEach((l) => head.push(v.id + "_" + l.id + "_position", v.id + "_" + l.id + "_placed")));
    const rows = [head];
    ppl.forEach((p) => {
      const a = p.about, bp = a.birth_place || {};
      const r = [p.id, p.star, p.generated, a.birth_date, a.birth_time, a.birth_time_uncertainty, bp.name, bp.lat, bp.lon, a.sex_at_birth, a.gender_identity,
        p.filters.orientation, p.filters.sex_now, p.ownPresentation, p.filters.partner_presentation].concat(Object.keys(p.cover).map((k) => p.cover[k]))
        .concat([S.asOfIso, p.age, p.nAns]);
      M.lineIds.forEach((id) => { const l = p.cur.lines[id]; r.push(l.position, l.placed, l.half_width, l.confidence, l.answered, l.shown, l.one_sided); });
      const sp = p.cur.sphere;
      r.push(sp.x ? sp.x[0] : null, sp.x ? sp.x[1] : null, sp.x ? sp.x[2] : null, sp.fit, sp.visible_share, sp.lines_placed);
      M.views.forEach((v) => v.lines.forEach((l) => { const x = p.cur.views[v.id].lines[l.id]; r.push(x.position, x.placed); }));
      rows.push(r);
    });
    return { text: D.toCSV(rows), n: ppl.length, which: S.selected.length ? "selected" : "shown" };
  }
  PX.app.selectionCSV = selectionCSV;
  function saveCSV() {
    const c = selectionCSV();
    download("pole-sphere-" + c.which + "-" + c.n + "-" + S.asOfIso.slice(0, 10) + ".csv", new Blob([c.text], { type: "text/csv" }));
  }

  // The weekly print (polar-spec.json "starmap"), with the decisions of polar-axes.md (h) 17, taken by
  // delegation on 2026-12-12 (the owner may change them): orientation on the ecliptic; the print moment
  // Monday 12:13 UTC; the turn into the skybox frame (east -z, up +y, south +x) puts group 1 on the
  // skybox's south, up and west: PEOPLE's second pole to +x, EASE's to +y, OPEN's to +z. R is worked out
  // from the export's frame (its rows are those three directions), not written in, and checked against
  // the three skybox directions in the print itself. Hold radius 0.12 of the full lean. Magnitude: the
  // lean itself (chosen, the spec names no other rule).
  // decided: the same words as modules/polar/starmap.py DECIDED (the turn is put to the owner under P-18t)
  const PRINT = { weekday: 1, hour: 12, minute: 13, hold: 0.12,
    decided: "polar-axes.md (h) 17: orientation on the ecliptic, magnitude = lean, hold radius 0.12 and the moment Monday 12:13 UTC decided by delegation on 2026-12-12 and confirmed under P-18; the turn (group 1 on the skybox's south, up and west) is put to the owner under P-18t and stands as drafted meanwhile",
    turn: [["PEOPLE", "south", [1, 0, 0]], ["EASE", "up", [0, 1, 0]], ["OPEN", "west", [0, 0, 1]]] };
  function printRotation() {
    const M = S.model;
    const ids = PRINT.turn.map((t) => t[0]);
    const lines = ids.every((id) => M.dirs[id]) ? ids : M.triads[0].lines;
    const R = lines.map((id) => M.dirs[id].map((v) => Math.round(v * 1e9) / 1e9));
    const check = lines.map((id, k) => {
      const got = R3.apply(R, M.dirs[id]), want = PRINT.turn[k][2];
      return { line: id, pole: M.line[id].pole_b, to: PRINT.turn[k][1], skybox: want, got: got.map((v) => Math.round(v * 1e6) / 1e6), ok: Math.hypot(got[0] - want[0], got[1] - want[1], got[2] - want[2]) < 1e-6 };
    });
    const det = R[0][0] * (R[1][1] * R[2][2] - R[1][2] * R[2][1]) - R[0][1] * (R[1][0] * R[2][2] - R[1][2] * R[2][0]) + R[0][2] * (R[1][0] * R[2][1] - R[1][1] * R[2][0]);
    return { R, check, det: Math.round(det * 1e6) / 1e6 };
  }
  PX.app.printRotation = printRotation;
  function printMoment(ms) {
    const d = new Date(ms);
    let t = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate(), PRINT.hour, PRINT.minute, 0);
    while (new Date(t).getUTCDay() !== PRINT.weekday || t > ms) t -= DAY;
    return t;
  }
  // the spheres a real person's placed gathered lines were built without (T5), as python3 -m polar starmap names them
  function builtWithout(p, sc, iso) {
    const g = D.withGathered(p.raw, sc, iso);
    return [...new Set(S.model.lineIds.flatMap((id) => (g.lines[id].placed ? g.lines[id].missing_sphere || [] : [])))].sort();
  }
  function starmap(prev) {
    const M = S.model;
    const at = printMoment(S.asOfMs >= S.maxMs ? D.msOf(S.doc.export.as_of) : S.asOfMs + DAY - 1000);
    const iso = D.isoOf(at);
    // as python3 -m polar starmap: last week's print must be of an earlier week
    if (prev && !(String(prev.print_id || "") < D.isoWeek(at))) throw new Error("last week's print must be of an earlier week than " + D.isoWeek(at) + "; the print given is " + prev.print_id);
    const maxR = (M.rule.sphere_view && M.rule.sphere_view.max_radius) || SPHERE_MAX;
    const colourLine = M.line.MF ? "MF" : M.lineIds[0];
    const rot = printRotation();
    const prevStars = {};
    if (prev && prev.stars) prev.stars.forEach((s) => { prevStars[s.star_id] = s; });
    const stars = [];
    S.people.forEach((p) => {
      const sc = M.score(p.rows, iso, { behind: false, ghosts: false, views: false });
      const sp = sc.sphere;
      if (!sp.x || sp.lines_placed < 3) return;
      const r = Math.hypot(sp.x[0], sp.x[1], sp.x[2]);
      const lean = Math.min(1, r / maxR);
      const ps = prevStars[p.star];
      const held = !!(ps && lean < PRINT.hold);
      const dir = held ? ps.dir : (r > 0 ? R3.apply(rot.R, sp.x.map((v) => v / r)) : [0, 0, 0]).map((v) => Math.round(v * 1e5) / 1e5);
      const placedC = M.lineIds.filter((id) => sc.lines[id].placed).map((id) => sc.lines[id].confidence);
      stars.push({ star_id: p.star, dir, lean: Math.round(lean * 1e4) / 1e4, magnitude: Math.round(lean * 1e4) / 1e4,
        colour: G.rgbHex(lineColour(colourLine, sc.lines[colourLine].position)), confidence: Math.round(mean(placedC) * 1e4) / 1e4,
        fit: sp.fit, lines_placed: sp.lines_placed, held, built_without: builtWithout(p, sc, iso), first_print: ps ? ps.first_print || prev.print_id : D.isoWeek(at) });
    });
    const e = S.doc.export;
    return { print_id: D.isoWeek(at), as_of: iso, made_at: D.isoOf(Date.now()), key_version: e.key_version, frame_version: e.frame_version,
      rule_version: e.rule_version, lines_version: e.lines_version, views_version: e.views_version, orientation: "ecliptic", rotation_R: rot.R,
      rotation_rule: "R's rows are the frame's directions of " + rot.check.map((c) => c.line).join(", ") + ", so their second poles go to the skybox's " + rot.check.map((c) => c.to + " (" + c.skybox.join(", ") + ")").join(", ") + "; skybox frame east -z, up +y, south +x",
      rotation_check: { determinant: rot.det, poles: rot.check.map((c) => ({ line: c.line, pole: c.pole, to: c.to, skybox: c.skybox, R_times_u: c.got, ok: c.ok })) },
      orientation_decided: PRINT.decided,
      magnitude_rule: "lean = |x| / " + maxR + "; magnitude = lean",
      hold_radius: PRINT.hold, colour_line: colourLine, generated: !!e.generated, previous_print: prev ? prev.print_id : null, stars };
  }
  PX.app.starmap = starmap;
  function savePrint() {
    const go = (prev) => {
      let sm;
      try { sm = starmap(prev); } catch (e) { showMsg("No print written: " + e.message); status("no print written: " + e.message); return; }
      download("starmap-" + sm.print_id + ".json", new Blob([JSON.stringify(sm, null, 1)], { type: "application/json" }));
      status("wrote starmap-" + sm.print_id + ".json: " + sm.stars.length + " stars at " + sm.as_of + (prev ? ", held directions from " + prev.print_id : ", no previous print given (no star held)"));
    };
    if (confirm("Use last week's print to hold the directions of near-centre stars? OK: pick it. Cancel: write without one.")) {
      const inp = document.createElement("input");
      inp.type = "file"; inp.accept = ".json";
      inp.onchange = () => inp.files[0].text().then((t) => go(JSON.parse(t)));
      inp.click();
    } else go(null);
  }

  // ---------------------------------------------------------------- static wiring
  // a control does nothing until a file is open (a fresh page with no sample, or a refused file)
  const live = (fn) => function () { if (!S.ready) return undefined; return fn.apply(this, arguments); };
  function wireStatic() {
    S.scene = new PX.Scene($("gl"), $("ov"));
    wireStage();
    window.addEventListener("resize", requestDraw);
    $("file").onchange = (e) => { if (e.target.files[0]) loadFile(e.target.files[0]); };
    $("btnSample").onclick = () => loadSample();
    $("btnPng").onclick = live(savePNG);
    $("btnCsv").onclick = live(saveCSV);
    $("btnPrint").onclick = live(savePrint);
    const st = document.body;
    let dragDepth = 0;
    st.addEventListener("dragenter", (e) => { e.preventDefault(); dragDepth++; $("drop").hidden = false; });
    st.addEventListener("dragleave", () => { if (--dragDepth <= 0) { $("drop").hidden = true; dragDepth = 0; } });
    st.addEventListener("dragover", (e) => e.preventDefault());
    st.addEventListener("drop", (e) => { e.preventDefault(); dragDepth = 0; $("drop").hidden = true; const f = e.dataTransfer.files[0]; if (f) loadFile(f); });
    document.querySelectorAll("#modeBtns button").forEach((b) => { b.onclick = live(() => setMode(b.dataset.mode)); });
    // the options keep their value before a file is open; the page reads them when it draws
    $("optAllLines").onchange = (e) => { S.allLines = e.target.checked; requestDraw(); };
    $("btnReset").onclick = live(() => { S.dirsOverride = null; snapView(Object.assign({}, S.view)); });
    $("selHue").onchange = live((e) => { S.hue = e.target.value; requestDraw(); PX.panels.all(); });
    $("selSize").onchange = (e) => { S.size = e.target.value; requestDraw(); if (S.ready) PX.panels.legend(); };
    $("selShape").onchange = live((e) => { S.shape = e.target.value; computeShapeOrder(); requestDraw(); PX.panels.legend(); });
    $("selOpacity").onchange = (e) => { S.opacity = e.target.value; requestDraw(); };
    $("selIsolate").onchange = live((e) => { S.isolate = e.target.value; requestDraw(); PX.panels.all(); });
    $("selSplit").onchange = live((e) => { S.split = e.target.value; requestDraw(); });
    $("selHaze").onchange = (e) => { S.haze = e.target.value; requestDraw(); };
    $("optTrails").onchange = (e) => { S.trails = e.target.checked; requestDraw(); };
    $("optTrailsAll").onchange = (e) => { S.trailsAll = e.target.checked; requestDraw(); };
    $("optSpikesAll").onchange = (e) => { S.spikesAll = e.target.checked; requestDraw(); };
    $("optGhosts").onchange = (e) => { S.ghosts = e.target.checked; requestDraw(); };
    $("optContext").onchange = (e) => { S.contextOn = e.target.checked; if (S.ready) relayout(1); };
    const side = (btn, cls) => {
      $(btn).onclick = () => {
        document.body.classList.toggle(cls);
        $(btn).classList.toggle("off", document.body.classList.contains(cls));
        requestDraw();
        if (S.ready) PX.panels.all();
      };
    };
    side("btnLeft", "noleft");
    side("btnRight", "noright");
    // a narrow window (a phone, a small tablet): the side panels start hidden and open over the scene
    // (explorer.css, max-width 900px), so the scene keeps the window's width
    if (window.innerWidth < NARROW) {
      document.body.classList.add("noleft", "noright");
      $("btnLeft").classList.add("off"); $("btnRight").classList.add("off");
    }
    // the left panel's jump bar; Channels opens when jumped to
    document.querySelectorAll("#jump button").forEach((b) => {
      b.onclick = () => {
        const t = $(b.dataset.jump);
        if (t.tagName === "DETAILS") t.open = true;
        const L = $("left");
        L.scrollTo({ top: t.getBoundingClientRect().top - L.getBoundingClientRect().top + L.scrollTop - $("jump").offsetHeight - 4 });
      };
    });
    $("chanBlock").addEventListener("change", chanSummary);
    // the right panel's left edge: drag to widen or narrow it, double-click for its usual width
    const grip = $("rightGrip");
    let gripping = false;
    grip.addEventListener("mousedown", (e) => { gripping = true; grip.classList.add("on"); e.preventDefault(); });
    window.addEventListener("mousemove", (e) => {
      if (!gripping) return;
      const w = Math.round(clamp(window.innerWidth - e.clientX, 280, Math.max(320, window.innerWidth - 560)));
      $("right").style.width = w + "px"; $("right").style.flexBasis = w + "px";
      requestDraw();
    });
    window.addEventListener("mouseup", () => { if (!gripping) return; gripping = false; grip.classList.remove("on"); if (S.ready) PX.panels.all(); });
    grip.addEventListener("dblclick", () => { $("right").style.width = ""; $("right").style.flexBasis = ""; requestDraw(); if (S.ready) PX.panels.all(); });
    $("btnMarkA").onclick = live(() => markGroup("A"));
    $("btnMarkB").onclick = live(() => markGroup("B"));
    $("btnMarkClear").onclick = live(() => { S.markers = []; showMarkers(); requestDraw(); PX.panels.lines(); });
    $("btnClearFilters").onclick = live(() => { S.f = emptyFilters(); buildFilters(); filtersChanged(); });
    let asofTimer = null;
    $("asof").oninput = live(() => {
      const ms = S.minMs + (+$("asof").value) * DAY;
      $("asofLabel").textContent = D.endOfDayIso(Math.min(ms, S.maxMs)).slice(0, 10);
      clearTimeout(asofTimer);
      asofTimer = setTimeout(() => { if (S.ready) setAsOf(ms >= S.maxMs - DAY / 2 ? S.maxMs : ms); }, 60);
    });
    $("btnNow").onclick = live(() => { $("asof").value = $("asof").max; setAsOf(S.maxMs); });
    let playing = null;
    const stopPlay = () => { clearInterval(playing); playing = null; $("btnPlay").textContent = "Play"; };
    $("btnPlay").onclick = () => {
      if (playing) { stopPlay(); return; }
      if (!S.ready) return;  // nothing to play before a file is open
      if (+$("asof").value >= +$("asof").max) $("asof").value = "0";
      $("btnPlay").textContent = "Pause";
      playing = setInterval(() => {
        if (!S.ready) { stopPlay(); return; }  // a refused file, or a file being replaced
        const v = Math.min(+$("asof").max, +$("asof").value + 7);
        $("asof").value = String(v);
        setAsOf(S.minMs + v * DAY >= S.maxMs - DAY / 2 ? S.maxMs : S.minMs + v * DAY);
        if (v >= +$("asof").max) { clearInterval(playing); playing = null; $("btnPlay").textContent = "Play"; }
      }, 450);
    };
    document.querySelectorAll("#tabs button").forEach((b) => {
      b.onclick = () => {
        document.querySelectorAll("#tabs button").forEach((x) => x.classList.toggle("on", x === b));
        document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("on", t.id === "tab-" + b.dataset.tab));
        S.tab = b.dataset.tab;
        PX.panels.all();
      };
    });
    S.tab = "person";
  }

  PX.app.relayout = relayout;
  PX.app.computeShown = computeShown;
  PX.app.triad = triad;
  PX.app.pasView = pasView;
  PX.app.SEL_COLOURS = SEL_COLOURS;
  PX.app.SHAPES = SHAPES;
  PX.app.BIRTH_RAMP = BIRTH_RAMP;
  PX.app.mean = mean;
  PX.app.status = status;
  PX.app.setFocusLine = (id) => { S.focusLine = id; PX.panels.person(); };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
