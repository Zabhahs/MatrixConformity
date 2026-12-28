/* MatrixConformity, live mode: the controls of the plain list, one question and its answer formats
   (js/live.js draws the runner with them; js/live/cards.js mounts them as the plain form of a card).
   Controls.render(root, item, current, on, opt) draws the item into root and returns {kind, read(), focusField(), hasField, pickKey(key)}.
   item: a question as the server's Runner.present returns it. current: {answer, before_16, draft}.
   on.pick(value, via) when an option is chosen; on.change() on any edit; on.enter() for Enter in a single-line field.
   opt.last: the last question; opt.ids: the ids of the page's question, caption and error elements.
   Nothing here knows about saving or navigation. */
window.Controls = (function () {
  "use strict";
  function $(s, r) { return r.querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call(r.querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  var IDS = { q: "h-run", cap: "runCap", err: "runErr" };
  function kindOf(it) {
    var r = it.response || {}, o = r.options || [];
    if (!o.length) return "input";
    // a scale with unlabelled points (1 … 7, ends named) is a row of numbered chips; fully labelled options are a list
    if (r.type === "likert" && o.some(function (x) { return x.label == null || x.label === ""; })) return "scale";
    return "list";
  }
  function same(a, b) { return a != null && b != null && String(a) === String(b); }
  function val(v) { return esc(JSON.stringify(v)); }
  function radio(cls, v, checked, inner, label, key) {  // key: the number shown on the option, which is also its digit key
    return '<button class="' + cls + '" type="button" role="radio" tabindex="-1" aria-checked="' + !!checked + '" data-v="' + val(v) + '"' + (key != null ? ' data-k="' + esc(key) + '"' : "") +
      (label ? ' aria-label="' + esc(label) + '"' : "") + ">" + inner + "</button>";
  }
  var CHECK = '<svg class="tick" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function listHtml(it, cur, ids) {
    var o = it.response.options, own = o.some(function (x) { return /^\d$/.test(x.label); });  // the labels are numbers themselves (SOI-R: 0, 1, 2, …): no second number beside them
    return '<div class="options opt-list' + (o.length > 6 ? " many" : "") + '" role="radiogroup" aria-labelledby="' + ids.q + '" aria-describedby="' + ids.cap + '" data-group="main">' +
      o.map(function (x, i) {
        var lab = x.label != null && x.label !== "" ? x.label : String(x.value);
        return radio("opt", x.value, same(cur, x.value), (o.length <= 9 && !own ? '<span class="key" aria-hidden="true">' + (i + 1) + "</span>" : "") +
          "<span>" + esc(lab) + "</span>" + CHECK, null, own ? lab : o.length <= 9 ? i + 1 : null);
      }).join("") + unknownHtml(it, cur) + "</div>";
  }
  function scaleHtml(it, cur, ids) {
    var o = it.response.options, n = o.length, size = n <= 5 ? "n-s" : n <= 7 ? "n-m" : "n-l";
    var first = o[0].label, last = o[n - 1].label;
    return '<div class="scale-wrap"><div class="scale ' + size + '" style="--n:' + n + '" role="radiogroup" aria-labelledby="' + ids.q + '" aria-describedby="' + ids.cap + '" data-group="main">' +
      o.map(function (x) {
        var lab = x.label != null && x.label !== "" ? x.label : "";
        return radio("opt pt", x.value, same(cur, x.value), '<span class="pt-n" aria-hidden="true">' + esc(x.value) + "</span>" +
          (lab ? '<span class="pt-l" aria-hidden="true">' + esc(lab) + "</span>" : ""), pointName(x, o), x.value);
      }).join("") + "</div>" +
      '<div class="scale-ends" aria-hidden="true"><span>' + esc(first || "") + "</span><span>" + esc(last || "") + "</span></div>" +
      (it.response.allow_unknown ? '<div class="options opt-list" role="radiogroup" aria-label="Or" data-group="main">' + unknownHtml(it, cur) + "</div>" : "") + "</div>";
  }
  // the number shown and named is the stored value: the AACS runs 0 to 10 and its instructions name the numbers
  function pointName(x, options) {
    var lo = options[0].value, hi = options[options.length - 1].value;
    return x.value + (x.label ? ", " + x.label : lo === 1 ? " of " + hi : ", on a scale from " + lo + " to " + hi);
  }
  function unknownOption(r) {  // the "I don't know" a question allows and its own options do not already hold, or null
    return r.allow_unknown && !(r.options || []).some(function (x) { return x.value === "unknown"; }) ? { value: "unknown", label: "I don't know" } : null;
  }
  function unknownHtml(it, cur) {
    var x = unknownOption(it.response);
    return x ? radio("opt opt-unknown", x.value, cur === x.value, "<span>" + esc(x.label) + "</span>" + CHECK) : "";
  }
  function partBText(pb) { return pb.text || pb.label || "Was this also true before you were 16?"; }
  function partBOptions(pb) {
    return (pb.options && pb.options.length ? pb.options : ["yes", "no"]).map(function (x) {
      return typeof x === "object" ? x : { value: x, label: String(x).charAt(0).toUpperCase() + String(x).slice(1) };
    });
  }
  function partBHtml(it, b16) {
    var pb = it.part_b;
    return '<div class="field part-b"><span class="label" id="pbLabel">' + esc(partBText(pb)) + "</span>" +
      '<div class="options opt-list two" role="radiogroup" aria-labelledby="pbLabel" data-group="b">' +
      partBOptions(pb).map(function (x) { return radio("opt", x.value, same(b16, x.value), "<span>" + esc(x.label || x.value) + "</span>" + CHECK); }).join("") + "</div></div>";
  }
  function inputHtml(it, cur, last, ids) {
    var r = it.response, t = r.type, v = cur.draft != null ? cur.draft : (cur.answer != null && cur.answer !== "unknown" ? cur.answer : "");
    var common = ' class="input" id="ans" aria-labelledby="' + ids.q + '" aria-describedby="' + ids.cap + " " + ids.err + '" autocomplete="off" enterkeyhint="' + (last ? "done" : "next") + '"';
    if (t === "integer" || t === "number" || t === "unanchored")
      return '<input' + common + ' type="number" inputmode="' + (t === "integer" ? "numeric" : "decimal") + '"' + (r.min != null ? ' min="' + r.min + '"' : "") +
        (r.max != null ? ' max="' + r.max + '"' : "") + (t === "integer" ? ' step="1"' : ' step="any"') + ' value="' + esc(v) + '">';
    if (t === "date") return '<input' + common + ' type="date" value="' + esc(v) + '">';
    if (t === "time") return '<input' + common + ' type="time" value="' + esc(v) + '">';
    return '<textarea' + common + ' maxlength="4000" rows="3">' + esc(v) + "</textarea>";
  }
  function roving(group) {
    var bs = $$('[role="radio"]', group), on = bs.filter(function (b) { return b.getAttribute("aria-checked") === "true"; })[0] || bs[0];
    bs.forEach(function (b) { b.tabIndex = b === on ? 0 : -1; });
  }
  function render(root, it, cur, on, opt) {
    var kind = kindOf(it), chosen = cur.answer != null ? cur.answer : (it.prefill != null ? it.prefill : null), b16 = cur.before_16, ids = (opt && opt.ids) || IDS;
    root.innerHTML = (kind === "input" ? '<div class="field">' + inputHtml(it, cur, opt && opt.last, ids) + "</div>" + (it.response.allow_unknown ? '<div class="options opt-list" role="radiogroup" aria-label="Or" data-group="main">' + unknownHtml(it, cur.answer) + "</div>" : "")
      : kind === "scale" ? scaleHtml(it, chosen, ids) : listHtml(it, chosen, ids)) + (it.part_b ? partBHtml(it, b16) : "");
    $$('[role="radiogroup"]', root).forEach(roving);
    // in the main group(s), one choice across the scale and "I don't know"
    function mark(groupName, btn) {
      $$('[data-group="' + groupName + '"] [role="radio"]', root).forEach(function (x) { x.setAttribute("aria-checked", String(x === btn)); });
      $$('[data-group="' + groupName + '"]', root).forEach(roving);
    }
    function choose(btn, via) {
      var g = btn.closest("[data-group]").getAttribute("data-group"), v = JSON.parse(btn.getAttribute("data-v"));
      mark(g, btn);
      if (g === "main") {
        chosen = v;
        var inp = $("#ans", root); if (inp && v === "unknown") inp.value = "";
        on.pick(v, via);
      } else { b16 = v; on.pick(null, via); }
      on.change();
    }
    $$('[role="radio"]', root).forEach(function (b) {
      b.addEventListener("click", function () { choose(b, "tap"); });
    });
    // radio group keys: Up / Down move and select; Home / End (the APG pattern, roving tabindex)
    $$('[role="radiogroup"]', root).forEach(function (grp) {
      grp.addEventListener("keydown", function (e) {
        if (["ArrowUp", "ArrowDown", "Home", "End"].indexOf(e.key) < 0) return;
        var g = grp.getAttribute("data-group"), bs = $$('[data-group="' + g + '"] [role="radio"]', root), i = bs.indexOf(document.activeElement);
        if (i < 0) return;
        e.preventDefault(); e.stopPropagation();
        var j = e.key === "Home" ? 0 : e.key === "End" ? bs.length - 1 : (i + (e.key === "ArrowDown" ? 1 : -1) + bs.length) % bs.length;
        bs[j].focus(); choose(bs[j], "arrow");
      });
    });
    var inp = $("#ans", root);
    if (inp) {
      var grow = function () { if (inp.tagName === "TEXTAREA") { inp.style.height = "auto"; inp.style.height = Math.min(inp.scrollHeight + 2, window.innerHeight * 0.4) + "px"; } };
      inp.addEventListener("input", function () {
        if (inp.value !== "" && chosen === "unknown") { chosen = null; mark("main", null); }
        grow(); on.change(inp.value);
      });
      inp.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && inp.tagName !== "TEXTAREA" && !e.isComposing) { e.preventDefault(); on.enter(); }
      });
      setTimeout(grow, 0);
    }
    return {
      kind: kind, hasField: !!inp,
      focusField: function () { if (inp) inp.focus({ preventScroll: true }); },
      // -> {ok, answer, before_16} | {ok: false, empty: true} | {ok: false, msg}
      read: function () {
        var out;
        if (inp && chosen !== "unknown") {
          var t = it.response.type, s = inp.value.trim();
          if (s === "") return { ok: false, empty: true };
          if (t === "integer" || t === "number" || t === "unanchored") {
            var n = Number(s), r = it.response;
            if (s === "" || isNaN(n)) return { ok: false, msg: "Enter a number." };
            if (t === "integer" && Math.round(n) !== n) return { ok: false, msg: "Enter a whole number." };
            if ((r.min != null && n < r.min) || (r.max != null && n > r.max)) return { ok: false, msg: "Enter a number from " + r.min + " to " + r.max + "." };
            out = { ok: true, answer: n };
          } else out = { ok: true, answer: s };
        } else {
          if (chosen == null) return { ok: false, empty: true };
          out = { ok: true, answer: chosen };
        }
        if (it.part_b && b16 != null) out.before_16 = b16;
        return out;
      },
      // a digit key: the option that shows that number
      pickKey: function (key) {
        var b = $$('[data-group="main"] [role="radio"]', root).filter(function (x) { return x.getAttribute("data-k") === key; })[0];
        if (b) { b.focus({ preventScroll: true }); choose(b, "key"); }
        return !!b;
      }
    };
  }
  return { render: render, kindOf: kindOf, partBText: partBText, partBOptions: partBOptions, pointName: pointName, unknownOption: unknownOption, esc: esc };
})();
