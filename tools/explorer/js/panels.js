/* panels.js -- the right-hand tabs: Person (21 pole bars, the answers behind each, time series, nearest
   people), Lines (the companion strip: one tug-of-war row per line with the histogram of the people
   shown, brushable), List (sort, timeline), Parallel (every shown person's values side by side),
   Legend (channels, each line's nearest lines) and Check (test vectors, takes against the export). */
(function (root) {
  "use strict";
  const PX = (root.PX = root.PX || {});
  const $ = (id) => document.getElementById(id);
  const G = PX.gl;

  function A() { return PX.app; }
  function S() { return PX.app.S; }
  function esc(s) { return A().esc(s); }
  function fmt(v, n) { return A().fmt(v, n); }

  function canvasFit(cv) {
    const r = cv.getBoundingClientRect(), dpr = root.devicePixelRatio || 1;
    const W = Math.max(1, Math.round(r.width * dpr)), H = Math.max(1, Math.round(r.height * dpr));
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    const ctx = cv.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, r.width, r.height);
    return { ctx, w: r.width, h: r.height };
  }
  function css(rgb, a) { return "rgba(" + rgb.map((v) => Math.round(v * 255)).join(",") + "," + (a === undefined ? 1 : a) + ")"; }

  // ---------------------------------------------------------------- the answer as shown to the person
  function answerLabel(item, ans) {
    const opts = item && item.options;
    if (Array.isArray(opts)) {
      const o = opts.find((x) => x.value === ans || String(x.value) === String(ans));
      if (o) {
        if (item.format === "pasq_ab") return "(" + o.value + ") " + (o.label || "");
        return o.label !== null && o.label !== undefined && String(o.label) !== String(o.value) ? o.value + " (" + o.label + ")" : String(o.value);
      }
    }
    return ans === null || ans === undefined ? "–" : String(ans);
  }

  // ---------------------------------------------------------------- Person
  let personCache = { key: null, sc: null };
  function personScore(p) {
    const k = p.i + "|" + S().asOfIso;
    if (personCache.key !== k) personCache = { key: k, sc: PX.data.withGathered(p.raw, S().model.score(p.rows, S().asOfIso, { behind: true }), S().asOfIso) };
    return personCache.sc;
  }
  function person() {
    const s = S(), el = $("tab-person");
    if (!s.ready || s.tab !== "person") return;
    if (!s.selected.length) {
      el.innerHTML = "<p class='note'>Click a point to see every line's position for that person and every answer behind it. Shift-click adds people to the compare set. Esc clears.</p>" +
        "<p class='note'>" + s.place.size + " people shown at " + esc(s.asOfIso.slice(0, 10)) + ".</p>";
      return;
    }
    const p = s.people[s.selected[0]], sc = personScore(p), M = s.model, a = p.about;
    let h = "";
    if (s.selected.length > 1) {
      h += "<div class='row wrap'>" + s.selected.map((i, k) => "<button class='btn small" + (k === 0 ? " on" : "") + "' data-focus='" + i + "' style='border-color:" + A().SEL_COLOURS[k % 5] + "'>" + (k + 1) + ": " + esc(s.people[i].id) + "</button>").join("") + "</div>";
    }
    h += "<h3>" + esc(p.id) + (p.generated ? " <span class='badge warn'>generated</span>" : "") + "</h3>";
    const kv = [["star id", p.star], ["birth date", a.birth_date], ["birth time", a.birth_time ? a.birth_time + (a.birth_time_uncertainty ? " ± " + a.birth_time_uncertainty : "") : "not given"],
      ["birth place", a.birth_place ? a.birth_place.name + " (" + a.birth_place.lat + ", " + a.birth_place.lon + ")" : "not given"],
      ["age at as-of", p.age === null ? "–" : p.age.toFixed(1)], ["sex at birth", a.sex_at_birth], ["gender identity", a.gender_identity],
      ["orientation", p.filters.orientation || "not given"], ["sex now", p.filters.sex_now || "not given"], ["own presentation", p.ownPresentation === null ? "not given" : p.ownPresentation],
      ["partner presentation", p.filters.partner_presentation === null || p.filters.partner_presentation === undefined ? "not given" : p.filters.partner_presentation],
      ["RAADS-R cover", Object.keys(p.cover).filter((k) => p.cover[k] !== null).map((k) => k.replace(/_/g, " ") + ": " + p.cover[k]).join("; ") || "none given"],
      ["PAS poles entered", pasPoleNames(sc.pasqb_poles)],
      ["answers by as-of", p.nAns + " items (" + (p.raw.sessions || []).filter((x) => x.finished_at <= s.asOfIso).length + " finished sessions)"],
      ["sphere point", sc.sphere.x ? "(" + sc.sphere.x.map((v) => v.toFixed(2)).join(", ") + "), fit " + sc.sphere.fit.toFixed(2) + ", visible share " + sc.sphere.visible_share.toFixed(2) + ", hidden share " + sc.sphere.hidden_share.toFixed(2) + ", " + sc.sphere.lines_placed + " lines placed" : "none (" + sc.sphere.lines_placed + " lines placed; 3 needed)"]];
    h += "<dl class='kv'>" + kv.map(([k, v]) => "<dt>" + esc(k) + "</dt><dd>" + esc(v) + "</dd>").join("") + "</dl>";
    h += "<div class='bars'>";
    M.triads.forEach((t) => {
      h += "<div class='grp'>" + esc(t.id.replace("T", "Group ") + ": " + t.name) + "</div>";
      t.lines.forEach((id) => { h += barRow(id, M.line[id], sc.lines[id], "line"); if (s.focusLine === id) h += behind(id, M.line[id], sc.lines[id], p); });
    });
    M.views.forEach((v) => {
      h += "<div class='grp inst'>" + esc(v.name) + "</div>";
      h += "<div class='callout'>The instrument's own axes. They stand outside the 21 lines and take no part in the sphere view. Here PASQ answers count a second time: most of them also count on one of the 21 lines.</div>";
      v.lines.forEach((l) => {
        const def = A().lineDef(l.id), r = sc.views[v.id].lines[l.id];
        h += barRow(l.id, def, r, "view");
        if (s.focusLine === l.id) h += behind(l.id, def, r, p);
      });
    });
    h += "</div>";
    // ghosts
    const g = sc.ghosts || {};
    h += "<h3>Ghosts (display only)</h3><div class='note'>" + Object.keys(g).map((k) => esc(k.replace("_", " ")) + " " + fmt(g[k])).join(" · ") + "</div>";
    // nearest people
    h += nearestHtml(p);
    el.innerHTML = h;
    el.querySelectorAll(".bar").forEach((b) => {
      b.onclick = () => { s.focusLine = s.focusLine === b.dataset.line ? null : b.dataset.line; person(); };
    });
    el.querySelectorAll("[data-focus]").forEach((b) => {
      b.onclick = () => { const i = +b.dataset.focus; s.selected = [i].concat(s.selected.filter((x) => x !== i)); A().relayout(1); all(); };
    });
    el.querySelectorAll("[data-near]").forEach((b) => { b.onclick = () => A().select(+b.dataset.near, false); });
    const lt = el.querySelector("#nearLight");
    if (lt) lt.onchange = () => { s.nearLit = lt.checked; s.nearSet = s.nearLit ? new Set(s.nearList.map((x) => x.i)) : null; A().requestDraw(); };
    el.querySelectorAll("canvas.barc").forEach((cv) => drawBar(cv));
    const ts = el.querySelector("canvas.ts");
    if (ts) drawSeries(ts, p);
  }
  function barRow(id, def, r, kind) {
    const s = S();
    const flags = [];
    if (!r.placed) flags.push("<span class='flag'>not yet placed</span>");
    if (r.one_sided) flags.push("<span class='flag'>one-sided: every answered statement leans one way</span>");
    if (r.missing_sphere && r.missing_sphere.length) flags.push("<span class='flag'>built without " + r.missing_sphere.map(esc).join(", ") + "</span>");
    return "<div class='bar" + (s.focusLine === id ? " on" : "") + "' data-line='" + id + "' title='" + esc(def.meaning || "") + "'>" +
      "<span class='pa'>" + esc(def.pole_a) + "</span>" +
      "<canvas class='barc' data-line='" + id + "' data-p='" + (r.position === null ? "" : r.position) + "' data-h='" + (r.half_width === null ? "" : r.half_width) + "' data-placed='" + (r.placed ? 1 : 0) + "'></canvas>" +
      "<span class='pb'>" + esc(def.pole_b) + "</span>" +
      "<div class='meta'><b>" + id + "</b><span>" + fmt(r.position) + (r.half_width !== null ? " ± " + r.half_width.toFixed(2) : "") + "</span><span>" + r.answered + " of " + r.shown + "</span>" +
      "<span>confidence " + (r.confidence === null ? "–" : r.confidence.toFixed(2)) + "</span></div>" +
      (flags.length ? "<div class='flags'>" + flags.join("") + "</div>" : "") + "</div>";
  }
  function drawBar(cv) {
    const { ctx, w, h } = canvasFit(cv);
    const id = cv.dataset.line, def = A().lineDef(id);
    const X = (v) => 4 + ((v + 1) / 2) * (w - 8);
    ctx.strokeStyle = "#3a4654"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(X(-1), h / 2); ctx.lineTo(X(1), h / 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(X(0), 3); ctx.lineTo(X(0), h - 3); ctx.stroke();
    [-1, -0.5, 0.5, 1].forEach((t) => { ctx.beginPath(); ctx.moveTo(X(t), h / 2 - 2); ctx.lineTo(X(t), h / 2 + 2); ctx.stroke(); });
    if (cv.dataset.p === "") return;
    const p = +cv.dataset.p, hw = cv.dataset.h === "" ? 0 : +cv.dataset.h, placed = cv.dataset.placed === "1";
    const col = A().lineColour(id, p);
    ctx.fillStyle = css(col, 0.28);
    ctx.fillRect(X(Math.max(-1, p - hw)), h / 2 - 5, X(Math.min(1, p + hw)) - X(Math.max(-1, p - hw)), 10);
    ctx.beginPath(); ctx.arc(X(p), h / 2, 5, 0, Math.PI * 2);
    if (placed) { ctx.fillStyle = css(col); ctx.fill(); ctx.strokeStyle = "#0e1217"; ctx.stroke(); }
    else { ctx.strokeStyle = css(col, 0.8); ctx.lineWidth = 1.5; ctx.setLineDash([2, 2]); ctx.stroke(); ctx.setLineDash([]); }
    void def;
  }
  function behind(id, def, r, p) {
    const s = S(), M = s.model;
    const ideal = M.idealLines.has(id);
    let h = "<div class='behindbox'><h3>Every answer behind " + esc(id) + " (" + esc(def.pole_a) + " ↔ " + esc(def.pole_b) + ")</h3>";
    h += "<canvas class='ts' data-line='" + id + "' style='width:100%;height:110px;display:block'></canvas>";
    h += "<div class='note'>Over time, a point per week, each take marked; the band is ± h. " + (ideal ? "Read by endorsement: y is the endorsement e, d the item's place l on the line; the contribution is e × l and the position is the endorsement-weighted mean of l." : "Contribution (pull) = d × y; the position is the mean contribution. A row marked <span class='rev2'>reversed</span> has d = −1: agreeing with it pulls toward " + esc(def.pole_a) + ".") + "</div>";
    const rows = (r.answers_behind || []).slice();
    if (!rows.length) return h + "<p class='note'>No answer on this line yet (" + r.shown + " can be shown to this person).</p></div>";
    // one row of numbers per answer; under it, the full width, the question's wording and the answer given
    h += "<table class='ans'><tr><th>Question</th><th class='n'>Date</th><th class='n'>" + (ideal ? "e" : "y") + "</th><th class='n'>" + (ideal ? "l" : "d") + "</th><th class='n'>" + (ideal ? "contribution e×l" : "contribution") + "</th></tr>";
    rows.forEach((e) => {
      const it = M.items[e.exam + "|" + e.item];
      const rev = !ideal && e.d < 0;
      h += "<tr class='arow" + (rev ? " reversed" : "") + "'><td class='q'>" + esc(e.exam + " " + e.item) + (e.reverse_keyed ? " <span class='rev' title='reverse-keyed in its questionnaire; its d already comes from its wording'>(reverse-keyed)</span>" : "") +
        (rev ? " <span class='rev2' title='d = −1 on this line: agreeing pulls toward " + esc(def.pole_a) + "'>reversed</span>" : "") +
        "</td><td class='n' title='" + esc(e.answered_at || "") + "'>" + esc((e.answered_at || "").slice(0, 10)) + "</td>" +
        "<td class='n'>" + fmt(e.y) + "</td><td class='n'>" + fmt(e.d, ideal ? 2 : 0) + "</td><td class='n'>" + fmt(e.contribution) + "</td></tr>" +
        "<tr class='wrow'><td colspan='5'>" + esc(it ? it.wording : "") + " <span class='ansv'>→ " + esc(answerLabel(it, e.answer)) + "</span></td></tr>";
    });
    const nrev = ideal ? 0 : rows.filter((e) => e.d < 0).length;
    h += "</table><div class='note'>" + rows.length + " answered of " + r.shown + " shown" + (ideal ? "" : "; " + nrev + " reversed (d = −1)") + "; sorted by contribution.</div></div>";
    return h;
  }
  function drawSeries(cv, p) {
    const s = S(), id = cv.dataset.line, def = A().lineDef(id);
    const { ctx, w, h } = canvasFit(cv);
    const weeks = A().weekly(p);
    const get = (sc) => sc.lines[id] || A().viewLineScore(sc, id);
    const pad = { l: 8, r: 8, t: 14, b: 14 };
    if (!weeks.length) return;
    const t0 = weeks[0].ms, t1 = Math.max(t0 + 1, weeks[weeks.length - 1].ms);
    const X = (t) => pad.l + ((t - t0) / (t1 - t0)) * (w - pad.l - pad.r), Y = (v) => pad.t + ((1 - v) / 2) * (h - pad.t - pad.b);
    ctx.strokeStyle = "#2f3a46"; ctx.lineWidth = 1;
    [-1, 0, 1].forEach((v) => { ctx.beginPath(); ctx.moveTo(pad.l, Y(v)); ctx.lineTo(w - pad.r, Y(v)); ctx.stroke(); });
    ctx.font = "10px system-ui, sans-serif"; ctx.textBaseline = "top";
    ctx.fillStyle = A().lightText(def.colour_b); ctx.fillText("+1 " + def.pole_b, pad.l, 1);
    ctx.textBaseline = "bottom"; ctx.fillStyle = A().lightText(def.colour_a); ctx.fillText("−1 " + def.pole_a, pad.l, h - 1);
    // band and line
    ctx.fillStyle = "rgba(160,160,160,0.16)";
    weeks.forEach((wk, k) => {
      const l = get(wk.sc);
      if (!l || l.position === null || l.half_width === null) return;
      const x0 = k ? (X(weeks[k - 1].ms) + X(wk.ms)) / 2 : X(wk.ms), x1 = k < weeks.length - 1 ? (X(wk.ms) + X(weeks[k + 1].ms)) / 2 : X(wk.ms) + 1;
      ctx.fillRect(x0, Y(Math.min(1, l.position + l.half_width)), Math.max(1, x1 - x0), Y(Math.max(-1, l.position - l.half_width)) - Y(Math.min(1, l.position + l.half_width)));
    });
    ctx.strokeStyle = "#dfe6ee"; ctx.lineWidth = 1.5; ctx.beginPath();
    let on = false;
    weeks.forEach((wk) => {
      const l = get(wk.sc);
      if (!l || l.position === null) { on = false; return; }
      if (on) ctx.lineTo(X(wk.ms), Y(l.position)); else ctx.moveTo(X(wk.ms), Y(l.position));
      on = true;
    });
    ctx.stroke();
    weeks.forEach((wk) => {
      const l = get(wk.sc);
      if (!wk.take || !l || l.position === null) return;
      ctx.beginPath(); ctx.arc(X(wk.ms), Y(l.position), 3.5, 0, Math.PI * 2);
      ctx.fillStyle = l.placed ? css(A().lineColour(id, l.position)) : "#0e1217"; ctx.fill();
      ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 1; ctx.stroke();
    });
    ctx.fillStyle = "#8b99a8"; ctx.textBaseline = "bottom"; ctx.textAlign = "right";
    ctx.fillText(new Date(t0).toISOString().slice(0, 10) + " → " + s.asOfIso.slice(0, 10), w - pad.r, h - 1);
    ctx.textAlign = "left";
  }

  // nearest people over all 21 lines, worked out on screen
  function nearest(p) {
    const s = S(), ids = s.model.lineIds;
    const mine = ids.map((id) => (p.cur.lines[id].placed ? p.cur.lines[id].position : null));
    const out = [];
    s.filtered.forEach((q) => {
      if (q.i === p.i) return;
      let n = 0, ss = 0;
      ids.forEach((id, k) => {
        const l = q.cur.lines[id];
        if (mine[k] === null || !l.placed) return;
        n++; ss += (l.position - mine[k]) * (l.position - mine[k]);
      });
      if (n >= 10) out.push({ i: q.i, d: Math.sqrt(ss / n), n });
    });
    out.sort((a, b) => a.d - b.d);
    return out.slice(0, 8);
  }
  function nearestHtml(p) {
    const s = S();
    const list = (s.nearList = nearest(p));
    if (s.nearLit === undefined) s.nearLit = true;
    s.nearSet = s.nearLit ? new Set(list.map((x) => x.i)) : null;
    let h = "<h3>Nearest people over all 21 lines</h3>";
    if (!list.length) return h + "<p class='note'>Nobody shown shares at least 10 placed lines with this person.</p>";
    h += "<label class='chk'><input type='checkbox' id='nearLight'" + (s.nearLit ? " checked" : "") + "> light them in 3-D (yellow rings)</label>";
    h += "<table class='ans'><tr><th>Person</th><th class='n'>distance</th><th class='n'>lines</th><th class='n'>3-D distance here</th></tr>";
    const me = s.disp && s.disp.get(p.i);
    const d3 = (i) => { const q = s.disp && s.disp.get(i); return me && q ? G.len(G.sub(me, q)) : null; };
    list.forEach((x) => {
      const dd = d3(x.i);
      h += "<tr><td><a href='#' data-near='" + x.i + "'>" + esc(s.people[x.i].id) + "</a></td><td class='n'>" + x.d.toFixed(3) + "</td><td class='n'>" + x.n + "</td><td class='n'>" + (dd === null ? "not shown" : dd.toFixed(2)) + "</td></tr>";
    });
    h += "</table>";
    // how far apart they are in this view, against everyone shown
    if (me) {
      const nd = list.map((x) => d3(x.i)).filter((v) => v !== null);
      const all = [];
      s.place.forEach((pl, i) => { if (i !== p.i) { const v = d3(i); if (v !== null) all.push(v); } });
      if (nd.length && all.length) {
        const a = A().mean(nd), b = A().mean(all);
        h += "<p class='note'>In this view their points lie on average " + a.toFixed(2) + " from this person's point, against " + b.toFixed(2) + " for everyone shown" +
          (a > 0.7 * b ? ": they are scattered here, so this view misleads about who is alike." : ".") + " Distance = root mean square difference over the lines both have placed.</p>";
      }
    }
    return h;
  }

  // ---------------------------------------------------------------- Lines: the companion strip with histograms
  function linesTab() {
    const s = S(), el = $("tab-lines");
    if (!s.ready || s.tab !== "lines") return;
    const M = s.model;
    let h = "<p class='note'>One row per line, −1 to +1, pole words at the ends. Bars: how the people shown spread. Dots and bands: the selected people" +
      (s.markers.length ? "; triangles: group markers" : "") + ". Drag across a row to brush a range (highlights those people in 3-D; filters if set so under Filters); double-click a row to clear it. Hovering a point marks it here.</p>";
    M.triads.forEach((t) => {
      h += "<div class='grp'>" + esc(t.id.replace("T", "Group ") + ": " + t.name) + "</div>";
      t.lines.forEach((id) => { h += lrow(id, M.line[id]); });
    });
    M.views.forEach((v) => {
      h += "<div class='grp inst'>" + esc(v.name) + " (outside the 21 lines)</div>";
      v.lines.forEach((l) => { h += lrow(l.id, A().lineDef(l.id)); });
    });
    el.innerHTML = h;
    el.querySelectorAll("canvas.lc").forEach((cv) => { drawLrow(cv); wireBrush(cv); });
  }
  function lrow(id, def) {
    const s = S();
    let n = 0;
    s.place.forEach((pl, i) => { const l = lineOf(s.people[i].cur, id); if (l && l.placed) n++; });
    return "<div class='lrow'><div class='lt'><span class='pa'>" + esc(def.pole_a) + "</span><span class='id'>" + id + " · " + n + " placed</span><span class='pb'>" + esc(def.pole_b) + "</span></div><canvas class='lc' data-line='" + id + "'></canvas></div>";
  }
  function lineOf(sc, id) { return sc.lines[id] || A().viewLineScore(sc, id); }
  function drawLrow(cv) {
    const s = S(), id = cv.dataset.line;
    const { ctx, w, h } = canvasFit(cv);
    const X = (v) => 4 + ((v + 1) / 2) * (w - 8);
    const bins = new Array(24).fill(0);
    let n = 0;
    s.place.forEach((pl, i) => {
      const l = lineOf(s.people[i].cur, id);
      if (!l || !l.placed) return;
      bins[Math.min(23, Math.floor(((l.position + 1) / 2) * 24))]++;
      n++;
    });
    const mx = Math.max(1, ...bins);
    const b = s.f.brushes[id];
    if (b) { ctx.fillStyle = "rgba(95,180,255,0.16)"; ctx.fillRect(X(b[0]), 0, X(b[1]) - X(b[0]), h); }
    bins.forEach((c, k) => {
      if (!c) return;
      const v0 = -1 + (k / 24) * 2, v1 = -1 + ((k + 1) / 24) * 2, mid = (v0 + v1) / 2;
      ctx.fillStyle = css(A().lineColour(id, mid), b && (mid < b[0] || mid > b[1]) ? 0.25 : 0.7);
      const bh = (c / mx) * (h - 18);
      ctx.fillRect(X(v0) + 0.5, h - 4 - bh, X(v1) - X(v0) - 1, bh);
    });
    ctx.strokeStyle = "#3a4654"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(X(-1), h - 4); ctx.lineTo(X(1), h - 4); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(X(0), 0); ctx.lineTo(X(0), h); ctx.stroke();
    // markers
    s.markers.forEach((mk, k) => {
      const l = lineOf(mk.sc, id);
      if (!l || l.position === null) return;
      ctx.fillStyle = k ? "#5fb4ff" : "#ff7a7a";
      ctx.beginPath(); ctx.moveTo(X(l.position), h - 6); ctx.lineTo(X(l.position) - 5, h); ctx.lineTo(X(l.position) + 5, h); ctx.fill();
    });
    // selected people: dot and band
    s.selected.forEach((i, k) => {
      const l = lineOf(s.people[i].cur, id);
      if (!l || l.position === null) return;
      const y = 5 + (k % 3) * 4;
      const col = A().SEL_COLOURS[k % 5];
      if (l.half_width !== null) {
        ctx.strokeStyle = col; ctx.globalAlpha = 0.6; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(X(Math.max(-1, l.position - l.half_width)), y); ctx.lineTo(X(Math.min(1, l.position + l.half_width)), y); ctx.stroke();
        ctx.globalAlpha = 1;
      }
      ctx.beginPath(); ctx.arc(X(l.position), y, 4, 0, Math.PI * 2);
      if (l.placed) { ctx.fillStyle = col; ctx.fill(); } else { ctx.strokeStyle = col; ctx.lineWidth = 1.5; ctx.stroke(); }
    });
    // hovered person
    if (s.hover >= 0) {
      const l = lineOf(s.people[s.hover].cur, id);
      if (l && l.position !== null) { ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(X(l.position), 0); ctx.lineTo(X(l.position), h); ctx.stroke(); }
    }
  }
  function wireBrush(cv) {
    const s = S(), id = cv.dataset.line;
    const val = (e) => { const r = cv.getBoundingClientRect(); return Math.max(-1, Math.min(1, ((e.clientX - r.left - 4) / (r.width - 8)) * 2 - 1)); };
    cv.onmousedown = (e) => {
      const v0 = val(e);
      const move = (ev) => { const v1 = val(ev); s.f.brushes[id] = [Math.min(v0, v1), Math.max(v0, v1)]; drawLrow(cv); };
      const up = (ev) => {
        window.removeEventListener("mousemove", move); window.removeEventListener("mouseup", up);
        const v1 = val(ev);
        if (Math.abs(v1 - v0) < 0.04) delete s.f.brushes[id]; else s.f.brushes[id] = [Math.round(Math.min(v0, v1) * 100) / 100, Math.round(Math.max(v0, v1) * 100) / 100];
        A().filtersChanged();
      };
      window.addEventListener("mousemove", move); window.addEventListener("mouseup", up);
    };
    cv.ondblclick = () => { delete s.f.brushes[id]; A().filtersChanged(); };
  }
  function hoverChanged() {
    const s = S();
    if (s.tab === "lines") document.querySelectorAll("#tab-lines canvas.lc").forEach(drawLrow);
    if (s.tab === "parallel") parallel();
  }

  // ---------------------------------------------------------------- List: sort by any field, timeline
  function sortFields() {
    const s = S(), M = s.model;
    const f = [
      { id: "birth", label: "birth date", num: (p) => p.birthMs, show: (p) => p.birthDate || "–", date: true },
      { id: "age", label: "age at the as-of date", num: (p) => p.age, show: (p) => (p.age === null ? "–" : p.age.toFixed(1)) },
      { id: "answers", label: "answers", num: (p) => p.nAns, show: (p) => p.nAns },
      { id: "conf", label: "confidence (mean over placed lines)", num: (p) => A().mean(M.lineIds.filter((id) => p.cur.lines[id].placed).map((id) => p.cur.lines[id].confidence)), show: null },
      { id: "fit", label: "fit (sphere view)", num: (p) => p.cur.sphere.fit, show: null },
      { id: "placed", label: "lines placed", num: (p) => p.cur.sphere.lines_placed, show: null },
      { id: "first", label: "first exam", num: (p) => p.firstMs, show: (p) => (p.firstMs ? new Date(p.firstMs).toISOString().slice(0, 10) : "–"), date: true },
      { id: "lasttake", label: "latest take date", num: (p) => Math.max(...p.takeMs.filter((t) => t <= s.asOfMs), -Infinity), show: null, date: true },
      { id: "own", label: "own presentation", num: (p) => (typeof p.ownPresentation === "number" ? p.ownPresentation : null), show: null },
      { id: "partner", label: "partner presentation", num: (p) => (typeof p.filters.partner_presentation === "number" ? p.filters.partner_presentation : null), show: null },
    ];
    s.catFields.forEach((c) => f.push({ id: "cat:" + c.id, label: c.label, cat: c.get }));
    M.lines.forEach((l) => f.push({ id: "line:" + l.id, label: "line " + l.id + " (" + l.pole_a + " ↔ " + l.pole_b + ")", num: (p) => (p.cur.lines[l.id].position === null ? null : p.cur.lines[l.id].position), line: l.id }));
    M.views.forEach((v) => v.lines.forEach((l) => f.push({ id: "line:" + l.id, label: l.id + " (PAS view)", num: (p) => p.cur.views[v.id].lines[l.id].position, line: l.id })));
    return f;
  }
  function listTab() {
    const s = S(), el = $("tab-list");
    if (!s.ready || s.tab !== "list") return;
    const fields = (s.sortFieldsList = sortFields());
    s.sortBy = s.sortBy || "birth";
    s.sortDir = s.sortDir || 1;
    const F = fields.find((x) => x.id === s.sortBy) || fields[0];
    const ppl = s.filtered.slice();
    const key = (p) => (F.cat ? F.cat(p) : F.num(p));
    ppl.sort((a, b) => {
      const x = key(a), y = key(b);
      const xn = x === null || x === undefined || x === -Infinity, yn = y === null || y === undefined || y === -Infinity;
      if (xn !== yn) return xn ? 1 : -1;
      if (xn) return a.i - b.i;
      return (x < y ? -1 : x > y ? 1 : a.i - b.i) * s.sortDir;
    });
    s.listOrder = ppl;
    let h = "<div class='listhead'><select id='sortBy'>" + fields.map((x) => "<option value='" + x.id + "'" + (x.id === F.id ? " selected" : "") + ">sort by " + esc(x.label) + "</option>").join("") + "</select>" +
      "<button class='btn small' id='sortDir'>" + (s.sortDir > 0 ? "ascending" : "descending") + "</button>" +
      (F.id === "birth" || F.id === "age" ? "<button class='btn small' id='sortIn3d' title='The timeline view: " + esc(F.label) + " across, two lines up and deep'>show in 3-D</button>" : "") +
      "<span class='muted'>" + ppl.length + " people passing the filters</span></div>";
    h += "<canvas id='timeline'></canvas><div class='note' id='tlNote'></div>";
    // the last column shows the sort key, unless the key is already a column (birth date, age, sex at birth):
    // then it shows the answers, and the arrow marks the sorted column
    const own = { birth: 2, age: 3, "cat:sex_at_birth": 4 }[F.id];
    const arrow = s.sortDir > 0 ? " ▲" : " ▼";
    const hd = ["#", "person", "birth date", "age", "sex", own ? "answers" : F.label.split(" (")[0].slice(0, 12)];
    const hcls = ["n", "", "", "n", "sx", "n"];
    h += "<div class='vlist' id='vlist'><div class='vrow hd'>" + hd.map((t, k) => "<span class='" + hcls[k] + ((own ? own === k : k === 5) ? " sorted" : "") + "'>" + esc(t) + ((own ? own === k : k === 5) ? arrow : "") + "</span>").join("") +
      "</div><div id='vspace' style='position:relative'></div></div>";
    el.innerHTML = h;
    $("sortBy").onchange = (e) => { s.sortBy = e.target.value; listTab(); };
    $("sortDir").onclick = () => { s.sortDir = -s.sortDir; listTab(); };
    if ($("sortIn3d")) $("sortIn3d").onclick = () => { s.timeAxis = F.id; if ($("timeAxis")) $("timeAxis").value = F.id; A().snapView({ kind: "time", axis: F.id, lines: s.timeLines.slice() }); };
    const vl = $("vlist"), sp = $("vspace"), RH = 22;
    sp.style.height = ppl.length * RH + "px";
    const val = (p) => {
      const v = key(p);
      if (F.cat) return v;
      if (F.show) return F.show(p);
      if (v === null || v === undefined || v === -Infinity) return "–";
      if (F.date) return new Date(v).toISOString().slice(0, 10);
      return F.line ? fmt(v) : Math.abs(v) < 10 && v % 1 ? v.toFixed(2) : String(v);
    };
    const render = () => {
      const top = vl.scrollTop, a = Math.max(0, Math.floor(top / RH) - 5), b = Math.min(ppl.length, a + Math.ceil(vl.clientHeight / RH) + 10);
      let r = "";
      for (let k = a; k < b; k++) {
        const p = ppl[k];
        r += "<div class='vrow" + (s.selected.indexOf(p.i) >= 0 ? " sel" : "") + "' data-i='" + p.i + "' style='top:" + k * RH + "px'><span class='n'>" + (k + 1) + "</span><span>" + esc(p.id) + "</span><span>" + esc(p.birthDate || "–") +
          "</span><span class='n'>" + (p.age === null ? "–" : Math.floor(p.age)) + "</span><span class='sx'>" + esc(p.about.sex_at_birth || "") + "</span><span class='n'>" + esc(own ? p.nAns : val(p)) + "</span></div>";
      }
      sp.innerHTML = r;
      sp.querySelectorAll(".vrow").forEach((row) => { row.onclick = (e) => A().select(+row.dataset.i, e.shiftKey || s.mode === "compare"); });
    };
    vl.onscroll = render;
    render();
    timeline(F, ppl, key);
  }
  // "sort by birth date lays people along a timeline": every person a dot along the sort key
  function timeline(F, ppl, key) {
    const s = S(), cv = $("timeline");
    const { ctx, w, h } = canvasFit(cv);
    const pts = [];
    if (F.cat) {
      const groups = {};
      ppl.forEach((p) => { const v = key(p); (groups[v] = groups[v] || []).push(p); });
      const ks = Object.keys(groups);
      const mx = Math.max(...ks.map((k) => groups[k].length));
      ks.forEach((k, j) => {
        const x0 = 6 + (j / ks.length) * (w - 12), bw = (w - 12) / ks.length;
        ctx.fillStyle = "#2a3a4a"; ctx.fillRect(x0 + 2, h - 14 - (groups[k].length / mx) * (h - 30), bw - 4, (groups[k].length / mx) * (h - 30));
        ctx.fillStyle = "#8b99a8"; ctx.font = "9px system-ui"; ctx.textBaseline = "bottom";
        ctx.fillText(String(k).slice(0, Math.max(3, Math.floor(bw / 6))), x0 + 2, h - 2);
      });
      $("tlNote").textContent = "Counts per value of " + F.label + ".";
      s.timelinePts = [];
      return;
    }
    const vals = ppl.map(key).filter((v) => v !== null && v !== undefined && v !== -Infinity && isFinite(v));
    if (!vals.length) return;
    const lo = Math.min(...vals), hi = Math.max(...vals);
    const X = (v) => 8 + ((v - lo) / Math.max(1e-9, hi - lo)) * (w - 16);
    ctx.strokeStyle = "#3a4654"; ctx.beginPath(); ctx.moveTo(8, h - 16); ctx.lineTo(w - 8, h - 16); ctx.stroke();
    ppl.forEach((p, k) => {
      const v = key(p);
      if (v === null || v === undefined || v === -Infinity || !isFinite(v)) return;
      const jit = ((p.i * 2654435761) % 1000) / 1000;
      const x = X(v), y = 6 + jit * (h - 28);
      ctx.fillStyle = css(A().hueOf(p), 0.85);
      ctx.beginPath(); ctx.arc(x, y, 2.6, 0, Math.PI * 2); ctx.fill();
      if (s.selected.indexOf(p.i) >= 0) { ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(x, y, 5, 0, Math.PI * 2); ctx.stroke(); }
      pts.push({ i: p.i, x, y });
      void k;
    });
    ctx.fillStyle = "#8b99a8"; ctx.font = "10px system-ui"; ctx.textBaseline = "bottom";
    const lab = (v) => (F.date ? new Date(v).toISOString().slice(0, F.id === "birth" ? 4 : 10) : F.line ? fmt(v) : (Math.round(v * 100) / 100).toString());
    ctx.textAlign = "left"; ctx.fillText(lab(lo), 8, h - 2);
    ctx.textAlign = "right"; ctx.fillText(lab(hi), w - 8, h - 2);
    ctx.textAlign = "center"; ctx.fillText(F.label, w / 2, h - 2); ctx.textAlign = "left";
    s.timelinePts = pts;
    $("tlNote").textContent = "Each dot a person along " + F.label + ", coloured by the hue channel. Click a dot to select.";
    cv.onclick = (e) => {
      const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      let best = -1, bd = 8;
      pts.forEach((q) => { const d = Math.hypot(q.x - x, q.y - y); if (d < bd) { bd = d; best = q.i; } });
      if (best >= 0) A().select(best, e.shiftKey || s.mode === "compare");
    };
  }

  // ---------------------------------------------------------------- Parallel coordinates
  function parallel() {
    const s = S(), el = $("tab-parallel");
    if (!s.ready || s.tab !== "parallel") return;
    const M = s.model;
    const ids = [];
    M.triads.forEach((t) => t.lines.forEach((id) => ids.push(id)));
    if (!el.querySelector("#parallel")) el.innerHTML = "<p class='note'>Every shown person's 21 values side by side: one row per line, its two pole words at its ends (−1 left, +1 right), one line per person through the rows, coloured by the hue channel; selected people on top in their colours. Unplaced lines break the line. Hover a row for its full pole words.</p><canvas id='parallel'></canvas><div class='note' id='parNote'></div>";
    const cv = el.querySelector("#parallel");
    const { ctx, w, h } = canvasFit(cv);
    // each row: its two pole words above the row's ends (−1 left, +1 right), the line's id small at the left
    const L = 46, R = 6, T = 24, B = 6;
    const Y = (k) => T + (k / (ids.length - 1)) * (h - T - B), X = (v) => L + ((v + 1) / 2) * (w - L - R);
    s.parallelRows = [];
    ids.forEach((id, k) => {
      const def = M.line[id];
      ctx.strokeStyle = "#2f3a46"; ctx.beginPath(); ctx.moveTo(X(-1), Y(k)); ctx.lineTo(X(1), Y(k)); ctx.stroke();
      ctx.font = "9px system-ui"; ctx.textBaseline = "middle"; ctx.fillStyle = "#6f7d8c"; ctx.fillText(id, 3, Y(k));
      s.parallelRows.push({ id, y: Y(k), pole_a: def.pole_a, pole_b: def.pole_b });
    });
    ctx.strokeStyle = "#3a4654"; ctx.beginPath(); ctx.moveTo(X(0), T - 10); ctx.lineTo(X(0), h - B); ctx.stroke();
    ctx.font = "9px system-ui"; ctx.fillStyle = "#8b99a8"; ctx.textBaseline = "top";
    ctx.fillText("−1", X(-1), 0); ctx.textAlign = "center"; ctx.fillText("0", X(0), 0); ctx.textAlign = "right"; ctx.fillText("+1", X(1), 0); ctx.textAlign = "left"; ctx.textBaseline = "middle";
    cv.onmousemove = (e) => {
      const r = cv.getBoundingClientRect(), y = e.clientY - r.top;
      const row = s.parallelRows.reduce((b, q) => (Math.abs(q.y - y) < Math.abs(b.y - y) ? q : b), s.parallelRows[0]);
      cv.title = row.id + ": " + row.pole_a + " (−1) ↔ " + row.pole_b + " (+1)";
    };
    let ppl = [...s.place.keys()].map((i) => s.people[i]);
    const n = ppl.length;
    const step = Math.max(1, Math.ceil(n / 2500));
    if (step > 1) ppl = ppl.filter((p, k) => k % step === 0);
    const alpha = Math.max(0.04, Math.min(0.5, 30 / Math.max(1, ppl.length)));
    const path = (p, col, a, lw) => {
      ctx.strokeStyle = col; ctx.globalAlpha = a; ctx.lineWidth = lw; ctx.beginPath();
      let on = false;
      ids.forEach((id, k) => {
        const l = p.cur.lines[id];
        if (!l.placed) { on = false; return; }
        if (on) ctx.lineTo(X(l.position), Y(k)); else ctx.moveTo(X(l.position), Y(k));
        on = true;
      });
      ctx.stroke(); ctx.globalAlpha = 1;
    };
    const sel = new Set(s.selected);
    ppl.forEach((p) => { if (!sel.has(p.i)) path(p, css(A().hueOf(p)), alpha, 1); });
    if (s.hover >= 0 && s.place.has(s.hover)) path(s.people[s.hover], "#ffffff", 0.8, 1.5);
    s.selected.forEach((i, k) => path(s.people[i], A().SEL_COLOURS[k % 5], 1, 2.2));
    s.markers.forEach((mk, k) => path({ cur: mk.sc }, k ? "#5fb4ff" : "#ff7a7a", 1, 2.5));
    // the pole words last, over the people's lines, each on a dark backing
    ctx.font = "10px system-ui"; ctx.textBaseline = "bottom";
    const half = (X(1) - X(-1)) / 2 - 6;
    const clip = (t) => { let x = t; while (x.length > 3 && ctx.measureText(x).width > half) x = x.slice(0, -2); return x === t ? t : x + "…"; };
    s.parallelRows.forEach((row) => {
      const def = M.line[row.id];
      [[clip(def.pole_a), X(-1), "left", def.colour_a], [clip(def.pole_b), X(1), "right", def.colour_b]].forEach(([t, x, al, col]) => {
        const tw = ctx.measureText(t).width;
        ctx.fillStyle = "rgba(21,27,34,0.78)";
        ctx.fillRect(al === "left" ? x - 1 : x - tw - 1, row.y - 12, tw + 2, 11);
        ctx.fillStyle = A().lightText(col); ctx.textAlign = al; ctx.fillText(t, x, row.y - 1);
      });
    });
    ctx.textAlign = "left";
    el.querySelector("#parNote").textContent = n + " people" + (step > 1 ? ", every " + step + "th drawn" : "") + ".";
  }

  // ---------------------------------------------------------------- Legend
  function shapeSvg(k) {
    const d = ["<circle cx='7' cy='7' r='5.5'/>", "<rect x='2' y='2' width='10' height='10'/>", "<polygon points='7,1.5 12.5,12 1.5,12'/>", "<polygon points='7,1 13,7 7,13 1,7'/>",
      "<polygon points='5,1 9,1 9,5 13,5 13,9 9,9 9,13 5,13 5,9 1,9 1,5 5,5'/>", "<polygon points='1.5,2 12.5,2 7,12.5'/>"][k] || "";
    return "<svg class='shape' viewBox='0 0 14 14' fill='#cfd6de'>" + d + "</svg>";
  }
  function legend() {
    const s = S(), el = $("tab-legend");
    if (!s.ready || s.tab !== "legend") return;
    const M = s.model;
    let h = "<h3>Channels</h3>";
    const hue = s.isolate ? "line:" + s.isolate : s.hue;
    if (hue === "birth") {
      h += "<div>Hue: birth date</div><div class='legendgrad' style='background:linear-gradient(90deg," + A().BIRTH_RAMP.join(",") + ")'></div><div class='row' style='justify-content:space-between'><span class='muted'>" +
        new Date(s.birthLo).getUTCFullYear() + "</span><span class='muted'>" + new Date(s.birthHi).getUTCFullYear() + "</span></div>";
    } else {
      const id = hue.slice(5), def = A().lineDef(id);
      h += "<div>Hue: " + esc(id) + (s.isolate ? " (isolated)" : "") + ", a two-colour gradient through grey at 0</div><div class='legendgrad' style='background:linear-gradient(90deg," + def.colour_a + "," + def.colour_centre + "," + def.colour_b + ")'></div>" +
        "<div class='row' style='justify-content:space-between'><span style='color:" + A().lightText(def.colour_a) + "'>−1 " + esc(def.pole_a) + "</span><span style='color:" + A().lightText(def.colour_b) + "'>" + esc(def.pole_b) + " +1</span></div>";
    }
    if (s.shape !== "none") {
      const f = s.catFields.find((c) => c.id === s.shape);
      h += "<div style='margin-top:6px'>Shape: " + esc(f.label) + "</div><div class='chips'>" + s.shapeOrder.map((v, k) => "<label>" + shapeSvg(k < 6 ? k : 0) + esc(v) + " <span class='muted'>" + s.shapeCounts[v] + "</span></label>").join("") + "</div>" +
        (s.shapeOrder.length > 6 ? "<div class='note'>Values past the sixth share the circle.</div>" : "");
    }
    h += "<div class='note'>Size: " + esc({ answers: "how many answers stand behind the point (log)", confidence: "confidence", age: "age at the as-of date", none: "the same for everyone" }[s.size]) +
      ". Opacity: confidence of the shown lines (group, free and PAS views) or fit (sphere view). Hollow: at least one shown line not yet placed (the partial position). Rings: white selected, yellow nearest people. Spikes: one per line toward the pole leaned to, length = the lean, dashed when not yet placed.</div>";
    h += "<h3>The 21 lines and their nearest lines</h3><div class='note'>Angles between the lines' directions in the frame (" + esc(s.doc.export.frame_version) + "), worked out from the directions in the export. Nearness of two lines carries no finding: lines drawing on the same questionnaire were placed as far apart as the frame allows.</div>";
    h += "<table class='leg'><tr><th>Line</th><th>Poles</th><th>Nearest lines</th></tr>";
    M.lines.forEach((l) => {
      const u = M.dirs[l.id];
      const nb = M.lineIds.filter((o) => o !== l.id).map((o) => {
        const c = G.dot(u, M.dirs[o]);
        return { o, ang: (Math.acos(Math.min(1, Math.abs(c))) * 180) / Math.PI, rel: c >= 0 ? "same sign" : "opposite sign" };
      }).sort((a, b) => a.ang - b.ang).slice(0, 3);
      h += "<tr><td><b>" + l.id + "</b><div class='muted'>" + esc(l.group || "") + " · " + esc(madeAt(l)) + "</div></td><td><span style='color:" + A().lightText(l.colour_a) + "'>" + esc(l.pole_a) + "</span> ↔ <span style='color:" + A().lightText(l.colour_b) + "'>" + esc(l.pole_b) + "</span><div class='muted'>" + esc(l.meaning || "") + "</div></td><td>" +
        nb.map((x) => x.o + " " + x.ang.toFixed(1) + "° <span class='muted'>" + x.rel + "</span>").join("<br>") + "</td></tr>";
    });
    h += "</table>";
    M.views.forEach((v) => {
      h += "<h3>" + esc(v.name) + "</h3><div class='callout'>" + esc(v.note) + "</div><table class='leg'>" + v.lines.map((l) => "<tr><td><b>" + esc(l.id) + "</b></td><td>" + esc(l.pole_a) + " ↔ " + esc(l.pole_b) + "<div class='muted'>" + esc(l.meaning || "") + "</div></td></tr>").join("") + "</table>";
    });
    el.innerHTML = h;
  }

  // the PAS poles a person entered for PASQB (primd1..3), by the names the PAS view gives them
  // ("Externalizer, Flexible, Unacceptable"); a dimension with no pole entered reads "–"
  function pasPoleNames(poles) {
    const v = (S().model.views || [])[0];
    return ["ei", "rf", "au"].map((k, n) => {
      const c = poles[k], l = v && v.lines[n];
      if (!c) return "–";
      if (l && l.pole_a.charAt(0) === c) return l.pole_a;
      if (l && l.pole_b.charAt(0) === c) return l.pole_b;
      return c;
    }).join(", ");
  }
  // where a line's position is made on the tree (lines.json made_at, namespace, channel; resolutions T1 and X4)
  function madeAt(l) {
    if (!l.made_at) return "";
    if (l.made_at === "Yesod gather") return "pooled at the Yesod gather, not stored";
    return l.made_at + (l.namespace ? " in " + l.namespace + (l.channel ? ", on " + l.channel : "") : "") + ", not stored";
  }

  // ---------------------------------------------------------------- Check
  function check() {
    const s = S(), el = $("tab-check");
    if (s.tab !== "check" && !s.refused) return;
    const tv = s.checks.vectors, tk = s.checks.takes, e = s.doc && s.doc.export;
    let h = s.refused && s.refusedLabel ? "<div class='bad'>Refused: " + esc(s.refusedLabel) + ". Nothing is drawn.</div>" : "";
    h += "<h3>The rule's test vectors</h3>";
    h += tv ? (tv.errors.length ? "<div class='bad'>" + tv.errors.length + " failed; the page refuses to draw:</div><pre class='mono'>" + esc(tv.errors.join("\n")) + "</pre>" : "<div class='ok'>All " + tv.count + " come out with the page's scorer.</div>") : "–";
    h += "<h3>The page's scorer against the export, at every take date</h3>";
    if (s.refused) h += "<div class='note'>Not checked: the file was refused before its people were read into the page.</div>";
    else h += "<div class='" + (tk.differ ? "bad" : "ok") + "'>" + tk.checked + " of " + tk.total + " takes checked" + (tk.done ? "" : " (still checking)") + "; " + tk.differ + " differ.</div>";
    if (tk.examples.length) h += "<pre class='mono'>" + esc(tk.examples.join("\n")) + "</pre>";
    h += "<div class='note'>Compared per line: placed, position, answered, shown, coverage, confidence, one-sided; the sphere point; the PAS view's positions. Tolerance 0.0002 (the export rounds to 4 places).</div>";
    if (e) {
      h += "<h3>The export</h3><dl class='kv'>" + Object.keys(e).filter((k) => typeof e[k] !== "object").map((k) => "<dt>" + esc(k) + "</dt><dd>" + esc(e[k]) + "</dd>").join("") + "</dl>";
      if (e.generator) h += "<div class='callout'>" + esc(e.generator.note || "") + " (seed " + esc(e.generator.seed) + ", " + esc(e.generator.n) + " people)</div>";
      if (s.loadMs !== undefined) h += "<div class='note'>Loaded in " + s.loadMs + " ms; positions for everyone at the as-of date in " + s.scoreMs + " ms.</div>";
      if (s.droppedBehind) h += "<div class='note'>The file was read person by person; its " + s.droppedBehind.toLocaleString() + " answers_behind lists were not kept: the Person tab works them out from the answers with the page's scorer.</div>";
    }
    el.innerHTML = h;
  }

  function all() {
    const s = S();
    if (!s.ready) return;
    ({ person, lines: linesTab, list: listTab, parallel, legend, check }[s.tab] || person)();
  }

  PX.panels = { all, person, lines: linesTab, list: listTab, parallel, legend, check, hoverChanged, answerLabel, pasPoleNames, madeAt };
})(window);
