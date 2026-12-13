/* scorer.js -- the in-page scorer: a person's answers in, positions out, by the rule and key carried in
   the export (export.rule, export.key, export.frame, export.views). A line-for-line port of
   modules/polar/score.py (the spec's explorer step 2): the page uses it for any as-of date (the slider,
   trails) and checks at load that it gives the export's own numbers at every take date.

   What the page repeats from score.py is code, not data: the three two-ended scale formats, the two
   RAADS-R options that say "true before 16", the Part B yes / no values, z = 1.96. Everything else
   (formats, pulls, lines, directions, the PAS view key, test vectors) is read from the export. */
(function (root) {
  "use strict";
  const PX = (root.PX = root.PX || {});

  const BIPOLAR_FORMATS = ["aacs11", "polarity7", "presentation7"];   // score.py BIPOLAR_FORMATS
  const TRUE_BEFORE_16 = ["now_and_young", "only_young"];            // score.py TRUE_BEFORE_16
  const PART_B_YES = ["yes", "Yes", true], PART_B_NO = ["no", "No", false];
  const FORMAT_ALIASES = { soir_count5: "soir 5-point form" };
  const UNKNOWN = "unknown";
  const Z = 1.96;

  function num(s) {
    s = String(s).trim();
    if (s.indexOf("/") >= 0) { const p = s.split("/"); return parseFloat(p[0]) / parseFloat(p[1]); }
    return parseFloat(s);
  }
  // round to 4 places as Python's round(v, 4) does: by the exact binary value, ties to even. A tie is
  // possible only when v is a multiple of 1/32 (20000 = 32 x 625), so the page's numbers equal the
  // export's to the last digit (11/32 = 0.34375 rounds to 0.3438, not 0.3437).
  function r4(v) {
    if (v === null || v === undefined) return null;
    const y = v * 1e4, f = Math.floor(y);
    if (y - f === 0.5 && (2 * f + 1) % 625 === 0) return (f % 2 === 0 ? f : f + 1) / 1e4;
    return Number(v.toFixed(4)) + 0;
  }

  // ---- one answer format of rule.formats
  function makeFormat(name, entry) {
    const codes = entry.codes, y = entry.y;
    const m = /^\s*(-?\d+)\.\.(-?\d+)/.exec(codes);
    const f = { name, endorsement: y.indexOf("endorsement") >= 0 };
    if (m) {
      f.kind = "numeric"; f.lo = parseInt(m[1], 10); f.hi = parseInt(m[2], 10);
    } else {
      f.kind = "named";
      const names = codes.split(",")[0].split(/\s*\/\s*/).map((s) => s.trim());
      const pairs = [...y.matchAll(/(\w+)\s*=\s*([+-]?\d+(?:\/\d+)?)/g)];
      const vals = {};
      if (pairs.length) pairs.forEach((p) => { vals[p[1]] = num(p[2]); });
      else {
        const ys = y.trim().split(/\s+\/\s+/);
        if (ys.length !== names.length) throw new Error("rule format " + name + ": " + names.length + " codes, " + ys.length + " values");
        names.forEach((n, i) => { vals[n] = num(ys[i]); });
      }
      const a = Object.keys(vals).sort().join("|"), b = names.slice().sort().join("|");
      if (a !== b) throw new Error("rule format " + name + ": codes " + b + ", values for " + a);
      f.values = vals;
    }
    return f;
  }
  // -> [y or e, null] or [null, reason]
  function readFormat(f, value) {
    if (value === null || value === undefined) return [null, "missing"];
    if (value === UNKNOWN) return [null, "unknown"];
    if (f.kind === "named") {
      if (typeof value === "string" && Object.prototype.hasOwnProperty.call(f.values, value)) return [f.values[value], null];
      return [null, "not one of the codes"];
    }
    if (typeof value === "boolean" || (typeof value === "string" && value.trim() === "")) return [null, "not a number"];
    const x = Number(value);
    if (!isFinite(x)) return [null, "not a number"];
    if (x !== Math.trunc(x) || x < f.lo || x > f.hi) return [null, "not a code " + f.lo + ".." + f.hi];
    if (f.endorsement) return [(x - f.lo) / (f.hi - f.lo), null];
    const mid = (f.lo + f.hi) / 2, half = (f.hi - f.lo) / 2;
    return [(x - mid) / half, null];
  }

  // ---- the model: everything the rule needs, from one export document
  function Model(doc) {
    const self = this;
    this.doc = doc;
    this.rule = doc.rule;
    this.lines = doc.key.lines;
    this.lineIds = this.lines.map((l) => l.id);
    this.line = {};
    this.lines.forEach((l) => { self.line[l.id] = l; });
    this.dirs = {};
    this.lineIds.forEach((id) => { self.dirs[id] = (doc.frame.directions && doc.frame.directions[id]) || self.line[id].direction; });
    this.triads = doc.frame.triads;
    this.defaultTriad = doc.frame.default_triad || (this.triads[0] && this.triads[0].id);
    this.items = {};
    this.onLine = {};
    this.lineIds.forEach((id) => { self.onLine[id] = []; });
    doc.key.items.forEach((it) => {
      const k = it.exam + "|" + it.item;
      self.items[k] = it;
      if (it.line) self.onLine[it.line].push(k);
    });
    this.idealLines = new Set(this.rule.ideal_point.applies_to);
    this.formats = {};
    Object.keys(this.rule.formats).forEach((name) => {
      const f = makeFormat(name, self.rule.formats[name]);
      name.split(",").map((s) => s.trim()).forEach((n) => { self.formats[n] = f; });
    });
    Object.keys(FORMAT_ALIASES).forEach((a) => { if (self.formats[FORMAT_ALIASES[a]]) self.formats[a] = self.formats[FORMAT_ALIASES[a]]; });
    this.views = doc.views || [];
    // the PAS view (and any other view outside the frame): its lines and items per line
    this.viewItems = {};
    this.views.forEach((v) => {
      const per = {};
      v.lines.forEach((l) => { per[l.id] = { keys: [], pulls: {} }; });
      v.key.forEach((k) => { const kk = k.exam + "|" + k.item; per[k.line].keys.push(kk); per[k.line].pulls[kk] = k.pull; });
      self.viewItems[v.id] = per;
    });
    // display-only ghosts, found by the key's own left-out reasons and the rule's words
    const keys = Object.keys(this.items);
    this.ghostItems = {
      observer: keys.filter((k) => self.items[k].left_out && self.items[k].left_out.indexOf("observer twin") >= 0),
      ideal: keys.filter((k) => self.items[k].left_out && self.items[k].left_out.indexOf("ideal ghost") >= 0),
    };
    this.ghostLines = {};
    const dO = this.rule.display_only || {};
    Object.keys(dO).forEach((name) => {
      const ws = (dO[name].match(/\b[A-Z]{2,}\b/g) || []).filter((w) => self.line[w]);
      self.ghostLines[name] = ws.filter((w, i) => ws.indexOf(w) === i);
    });
  }
  Model.prototype.pull = function (k) { const it = this.items[k]; return it.line && this.idealLines.has(it.line) ? it.location : it.d; };
  // form: the form an answer was given on (its _meta.form, e.g. the SOI-R "5-point"; resolution X2): the item's
  // format on that form comes from the export's key (formats_by_form), as score.py takes it from the definitions
  Model.prototype.fmt = function (k, form) {
    const it = this.items[k];
    let name = it.format;
    if (form && it.formats_by_form && it.formats_by_form[form]) name = it.formats_by_form[form];
    else if (form && FORMAT_ALIASES[form]) name = form;
    const f = this.formats[name];
    if (!f) throw new Error("no rule format for " + k + " (" + name + ")");
    return f;
  };
  Model.prototype.isForced = function (k) { const f = this.fmt(k); return f.kind === "named" && Object.keys(f.values).sort().join() === "a,b"; };
  Model.prototype.isBipolar = function (k) { return BIPOLAR_FORMATS.indexOf(this.items[k].format) >= 0; };

  // ---- answers used
  // rows: [{k, t, fin?, answer, before_16, skipped, via, form?}], k = "exam|item", t = answered_at text,
  // fin = the finished_at of the row's session (a row counts only once its session is finished by asOf),
  // form = the form it was given on (score.py row_form). As score.py: with an asOf, a row with no time is left
  // out; of two rows with the same time, the later in the list counts.
  function latestAnswers(rows, asOf) {
    const out = new Map();
    for (let i = 0; i < rows.length; i++) {
      const a = rows[i];
      if (a.skipped || a.via) continue;
      if (asOf != null) {
        if (!a.t || a.t > asOf) continue;
        if (a.fin && a.fin > asOf) continue;
      }
      const prev = out.get(a.k);
      if (!prev || (prev.t || "") <= (a.t || "")) out.set(a.k, a);
    }
    return out;
  }

  Model.prototype.shown = function (k, latest) {
    const cond = this.items[k].show_if;
    if (!cond) return true;
    const a = latest.get(k.split("|")[0] + "|" + cond.item);
    const v = a ? a.answer : null;
    if (v === null || v === undefined) return false;
    if (cond.equals !== undefined && v !== cond.equals) return false;
    if (cond["in"] !== undefined && cond["in"].indexOf(v) < 0) return false;
    return true;
  };

  Model.prototype.poles = function (latest) {
    const g = (it) => { const a = latest.get("pasqb|" + it); return a ? a.answer : null; };
    return { ei: g("primd1"), rf: g("primd2"), au: g("primd3") };
  };

  // one line (or view line): keys on it, pulls {k: d or l}, kind "signed" | "location"
  Model.prototype.scoreItems = function (keys, pulls, kind, latest, behind) {
    let nShown = 0;
    const entries = [];
    for (let i = 0; i < keys.length; i++) {
      const k = keys[i];
      if (!this.shown(k, latest)) continue;
      nShown++;
      const a = latest.get(k);
      if (!a) continue;
      const r = readFormat(this.fmt(k, a.form), a.answer);
      if (r[1]) continue;
      const d = pulls[k];
      entries.push({ k, y: r[0], d, c: r[0] * d, a });
    }
    const n = entries.length;
    let p = null, sd = null, h = null, sumE = null, nEff = null;
    if (kind === "location") {
      let s = 0, sl = 0, s2 = 0;
      entries.forEach((e) => { s += e.y; sl += e.y * e.d; s2 += e.y * e.y; });
      sumE = s;
      if (s > 0) {
        p = sl / s;
        let v = 0;
        entries.forEach((e) => { v += e.y * (e.d - p) * (e.d - p); });
        sd = Math.sqrt(v / s);
        nEff = (s * s) / s2;
        h = (Z * sd) / Math.sqrt(nEff);
      }
    } else if (n) {
      let s = 0;
      entries.forEach((e) => { s += e.c; });
      p = s / n;
      let v = 0;
      entries.forEach((e) => { v += (e.c - p) * (e.c - p); });
      sd = Math.sqrt(v / n);
      h = (Z * sd) / Math.sqrt(n);
    }
    const need = Math.max(Math.ceil(nShown / 2), 3);
    const placed = n >= need && p !== null && (kind !== "location" || sumE > 0);
    const cov = nShown ? n / nShown : 0;
    const conf = h !== null ? cov * Math.max(0, 1 - h) : 0;
    let oneSided = false;
    if (kind !== "location" && n) {
      const self = this;
      const twoWay = entries.some((e) => self.isForced(e.k) || self.isBipolar(e.k));
      oneSided = !twoWay && entries.every((e) => e.d === entries[0].d);
    }
    const out = { placed, position: r4(p), answered: n, shown: nShown, coverage: r4(cov), sd: r4(sd), half_width: r4(h),
      confidence: r4(conf), one_sided: oneSided };
    if (kind === "location") { out.sum_e = r4(sumE); out.n_eff = r4(nEff); }
    if (behind) {
      const self = this;
      out.answers_behind = entries.map((e) => {
        const ex = e.k.split("|");
        return { exam: ex[0], item: ex[1], answer: e.a.answer, answered_at: e.a.t || null, y: r4(e.y), d: e.d,
          contribution: r4(e.c), reverse_keyed: !!self.items[e.k].reverse_keyed };
      }).sort((x, y) => x.contribution - y.contribution);
    }
    return out;
  };

  Model.prototype.scoreLine = function (id, latest, behind) {
    const keys = this.onLine[id], pulls = {};
    const self = this;
    keys.forEach((k) => { pulls[k] = self.pull(k); });
    const r = this.scoreItems(keys, pulls, this.idealLines.has(id) ? "location" : "signed", latest, behind);
    r.made_at = this.line[id].made_at;
    return r;
  };

  // ---- the sphere view: least squares over the placed lines; dirs may be overridden (view only)
  function det3(m) {
    return m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) +
      m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
  }
  function solve3(m, b) {
    const d = det3(m), out = [];
    for (let c = 0; c < 3; c++) {
      const mc = [0, 1, 2].map((r) => [0, 1, 2].map((j) => (j === c ? b[r] : m[r][j])));
      out.push(det3(mc) / d);
    }
    return out;
  }
  // positions: {line: p} over the placed lines; dirs: {line: [x, y, z]}; ids: the order of lines
  function sphere(ids, positions, dirs) {
    const use = ids.filter((i) => positions[i] !== null && positions[i] !== undefined);
    const out = { x: null, fit: null, visible_share: null, hidden_share: null, lines_placed: use.length };
    if (use.length < 3) return out;
    const M = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    let ss = 0, tot = 0;
    use.forEach((i) => {
      const u = dirs[i], p = positions[i];
      for (let r = 0; r < 3; r++) { b[r] += p * u[r]; for (let c = 0; c < 3; c++) M[r][c] += u[r] * u[c]; }
      ss += p * p; tot += Math.abs(p);
    });
    if (Math.abs(det3(M)) < 1e-9 * Math.pow(Math.max(1, use.length), 3)) return out;
    const x = solve3(M, b);
    let res = 0;
    use.forEach((i) => { const u = dirs[i]; const e = positions[i] - (u[0] * x[0] + u[1] * x[1] + u[2] * x[2]); res += e * e; });
    const fit = ss > 0 ? 1 - res / ss : null;
    const vis = tot > 0 ? Math.hypot(b[0], b[1], b[2]) / tot : null;
    out.x = x.map(r4);
    out.fit = r4(fit);
    out.visible_share = r4(vis);
    out.hidden_share = fit === null ? null : r4(1 - fit);
    return out;
  }
  Model.prototype.sphere = function (positions, dirs) { return sphere(this.lineIds, positions, dirs || this.dirs); };

  // ---- ghosts (display only)
  Model.prototype.commonPull = function (id) {
    const self = this, ps = new Set(this.onLine[id].map((k) => self.pull(k)));
    if (ps.size !== 1) throw new Error(id + ": its items do not all point one way");
    return [...ps][0];
  };
  Model.prototype.meanOf = function (keys, d, latest) {
    const cs = [];
    const self = this;
    keys.forEach((k) => {
      const a = latest.get(k);
      if (!a) return;
      const r = readFormat(self.fmt(k), a.answer);
      if (!r[1]) cs.push(d * r[0]);
    });
    return cs.length ? r4(cs.reduce((s, v) => s + v, 0) / cs.length) : null;
  };
  Model.prototype.before16 = function (id, latest) {
    const cs = [];
    const self = this;
    this.onLine[id].forEach((k) => {
      if (self.items[k].format !== "raadsr4") return;
      const a = latest.get(k);
      if (!a) return;
      const b16 = a.before_16, v = a.answer;
      let y;
      if (PART_B_YES.indexOf(b16) >= 0) y = 1;
      else if (PART_B_NO.indexOf(b16) >= 0) y = -1;
      else if (TRUE_BEFORE_16.indexOf(v) >= 0) y = 1;
      else if (Object.prototype.hasOwnProperty.call(self.fmt(k).values, v)) y = -1;
      else return;
      cs.push(self.pull(k) * y);
    });
    return cs.length ? r4(cs.reduce((s, v) => s + v, 0) / cs.length) : null;
  };
  Model.prototype.ghosts = function (latest) {
    const out = {}, self = this, gl = this.ghostLines;
    (gl.observer_twin || []).forEach((id) => { out["observer_" + id] = self.meanOf(self.ghostItems.observer, self.commonPull(id), latest); });
    (gl.ideal_ghost || []).forEach((id) => { out["ideal_" + id] = self.meanOf(self.ghostItems.ideal, self.commonPull(id), latest); });
    (gl.before16_ghost || []).forEach((id) => { out["before16_" + id] = self.before16(id, latest); });
    return out;
  };

  // ---- views outside the frame (the PAS's own axes)
  Model.prototype.scoreViews = function (latest, behind) {
    const out = {}, self = this;
    this.views.forEach((v) => {
      const lines = {};
      v.lines.forEach((l) => {
        const vi = self.viewItems[v.id][l.id];
        lines[l.id] = self.scoreItems(vi.keys, vi.pulls, "signed", latest, behind);
      });
      const pt = v.lines.map((l) => lines[l.id].position);
      out[v.id] = { outside_frame: !!v.outside_frame, lines, x: pt.every((p) => p !== null) ? pt : null };
    });
    return out;
  };

  // ---- a person as of a time
  Model.prototype.score = function (rows, asOf, opts) {
    opts = opts || {};
    const latest = latestAnswers(rows, asOf);
    const lines = {}, placed = {};
    const self = this;
    this.lineIds.forEach((id) => {
      const r = self.scoreLine(id, latest, !!opts.behind);
      lines[id] = r;
      if (r.placed) placed[id] = r.position;
    });
    const out = { as_of: asOf, lines, sphere: this.sphere(placed), pasqb_poles: this.poles(latest), latestCount: latest.size };
    if (opts.ghosts !== false) out.ghosts = this.ghosts(latest);
    if (opts.views !== false) out.views = this.scoreViews(latest, !!opts.behind);
    return out;
  };

  // ---- the rule's test vectors (refuse to draw when one fails)
  function close(a, b, tol, what, errs) {
    const places = (v) => { const s = String(v); const i = s.indexOf("."); return 0.5 * Math.pow(10, -(i >= 0 ? s.length - i - 1 : 0)); };
    if (Array.isArray(b)) {
      if (!a || a.length !== b.length) { errs.push(what + ": got " + JSON.stringify(a) + ", want " + JSON.stringify(b)); return; }
      for (let i = 0; i < b.length; i++) if (Math.abs(a[i] - b[i]) > Math.max(tol, places(b[i])) + 1e-9) { errs.push(what + ": got " + JSON.stringify(a) + ", want " + JSON.stringify(b)); return; }
      return;
    }
    if (a === null || a === undefined || Math.abs(a - b) > Math.max(tol, places(b)) + 1e-9) errs.push(what + ": got " + a + ", want " + b);
  }
  function drawVectorAnswers(text) {
    const out = [];
    const m = /anima (.*?); all (\d+) animus stage items answered (\d)/.exec(text);
    m[1].split(";").forEach((part) => {
      const sp = part.trim().split(":");
      const stage = sp[0].replace("anima", "").trim();
      sp[1].split(",").forEach((v, n) => out.push({ k: "anima_animus|aa_anima_" + stage + "_" + (n + 1), answer: parseInt(v, 10), t: "" }));
    });
    for (let s = 1; s <= 4; s++) for (let n = 1; n <= 3; n++) out.push({ k: "anima_animus|aa_animus_s" + s + "_" + n, answer: parseInt(m[3], 10), t: "" });
    return out;
  }
  Model.prototype.runTestVectors = function () {
    const errs = [], self = this;
    const tvs = this.rule.test_vectors || [];
    tvs.forEach((tv) => {
      try {
        if (tv.sphere_positions) {
          const pos = tv.sphere_positions;
          const s = self.sphere(pos);
          close(s.x, tv.x, 1e-3, "sphere x", errs);
          close(s.fit, tv.fit, 1e-3, "sphere fit", errs);
          close(s.visible_share, tv.visible_share, 1e-3, "visible share", errs);
          const g7 = self.triads.find((g) => g.id === "T7");
          const p7 = {};
          Object.keys(pos).forEach((k) => { if (g7.lines.indexOf(k) < 0) p7[k] = pos[k]; });
          const s7 = self.sphere(p7);
          close(s7.x, tv.x_with_T7_unplaced, 1e-3, "sphere x without T7", errs);
          close(s7.fit, tv.fit_with_T7_unplaced, 1e-3, "fit without T7", errs);
        } else if (tv.line === "DRAW") {
          const r = self.scoreLine("DRAW", latestAnswers(drawVectorAnswers(tv.answers)), true);
          close(r.sum_e, tv.sum_e, 1e-3, "DRAW sum e", errs);
          close(r.answers_behind.reduce((s, e) => s + e.contribution, 0), tv.sum_e_times_l, 1e-3, "DRAW sum e*l", errs);
          ["position", "sd", "n_eff", "half_width"].forEach((f) => close(r[f], tv[f], 2e-3, "DRAW " + f, errs));
        } else {
          const ans = Object.keys(tv.answers).map((k) => {
            const i = k.indexOf(".");
            return { k: k.slice(0, i) + "|" + k.slice(i + 1), answer: tv.answers[k], t: "2026-01-01T00:00:00Z" };
          });
          const m = /([EIRFAU]) /.exec(tv.person_poles || "");
          if (m) {
            const dim = { E: "primd1", I: "primd1", R: "primd2", F: "primd2", A: "primd3", U: "primd3" }[m[1]];
            ans.push({ k: "pasqb|" + dim, answer: m[1], t: "2026-01-01T00:00:00Z" });
          }
          const r = self.scoreLine(tv.line, latestAnswers(ans), true);
          const got = {};
          r.answers_behind.forEach((e) => { got[e.exam + "." + e.item] = e.contribution; });
          Object.keys(tv.contributions).forEach((k) => close(got[k], tv.contributions[k], 1e-3, tv.line + " contribution " + k, errs));
          ["position", "sd", "half_width", "coverage", "confidence"].forEach((f) => close(r[f], tv[f], 1e-3, tv.line + " " + f, errs));
        }
      } catch (e) {
        errs.push("test vector failed to run: " + e.message);
      }
    });
    return { count: tvs.length, errors: errs };
  };

  PX.Scorer = { Model, latestAnswers, readFormat, makeFormat, sphere, r4 };
  if (typeof module !== "undefined" && module.exports) module.exports = PX.Scorer;
})(typeof window !== "undefined" ? window : globalThis);
