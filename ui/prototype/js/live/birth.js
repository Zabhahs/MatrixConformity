/* #/birth ("About you" and the birth data) and #/birth/verified (a time from a record, what it changed, and the
   versions: docs/design/daily-loop-api.md section 3). The #/birth markup is in live.html; this file adds the
   source choice and the way to #/birth/verified to it. live.js routes #/birth/verified to "birth-verified". */
(function () {
  "use strict";
  var MC = window.MC;
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  var RECORDS = [["birth_certificate", "Birth certificate"], ["hospital_record", "Hospital record"], ["other_record", "Another record"]];
  var SOURCES = [["memory", "Memory"], ["family", "Family"]].concat(RECORDS, [["unknown", "Not sure"]]);
  function sourceWords(v) { var s = SOURCES.filter(function (x) { return x[0] === v; })[0]; return s ? s[1] : null; }
  function options(list) {
    return '<option value="">Choose</option>' + list.map(function (x) { return '<option value="' + x[0] + '">' + x[1] + "</option>"; }).join("");
  }
  $("#bUncField").insertAdjacentHTML("afterend", '<div class="field" id="bSrcField"><label for="bSrc">How do you know the time?</label>' +
    '<select class="input" id="bSrc">' + options(SOURCES) + "</select></div>");
  $("#birthKv").insertAdjacentHTML("afterend", '<p class="live-hidden" id="bVerified"><a class="btn pearl" href="#/birth/verified">Time from a record</a></p>');
  // which of the hour the clocks showed twice (409 ambiguous_local_time)
  function askFold(box, time, candidates, pick) {
    box.innerHTML = "<p>The clocks went back that night, so " + MC.esc(time) + " happened twice. Which one?</p>" +
      candidates.map(function (c) { return '<button class="btn pearl small" type="button" data-f="' + c.fold + '">' + (c.fold === 0 ? "The first (UTC" : "The second (UTC") + MC.esc(c.utc_offset) + ")</button>"; }).join(" ");
    $$("[data-f]", box).forEach(function (b) { b.addEventListener("click", function () { box.innerHTML = ""; pick(+b.getAttribute("data-f")); }); });
  }

  var CHART_LEVEL = { date: "date only", date_place: "date and place", full: "date, time and place" };
  // Engine and environment reasons ("not run: …", "failed: …") are kept in the console; the screen gets plain words.
  function plainStatus(s) {
    if (s == null || s === "" || s === "computed" || !/^(not run|failed)/.test(String(s))) return s;
    if (window.console) console.info("chart status:", s);
    var m = /^not run: (birth time and place unknown|birth time unknown|birth place unknown)/.exec(s);
    if (m) return { "birth time and place unknown": "waiting for a birth time and place", "birth time unknown": "waiting for a birth time",
      "birth place unknown": "waiting for a birth place" }[m[1]];
    return "could not be computed today; try again later";
  }
  function chartLabel(b) {  // the PUT response: charts ["jyotish", "babylonian"] computed, leading first;
    // chart the leading one, or "not run: …" | "failed: …" when none was computed
    var charts = b.charts || (b.chart === "jyotish" || b.chart === "babylonian" ? [b.chart] : []);
    if (!charts.length) return plainStatus(b.chart || b.jyotish);
    var names = charts.map(function (c) {
      return c === "jyotish" ? "Jyotish" : "Babylonian (" + (CHART_LEVEL[b.chart_level] || b.chart_level) + ")";
    });
    if (names.length === 2 && charts[0] === "jyotish") names[1] = "Babylonian";
    return names.join(" and ");
  }
  function kvHtml(rows) {
    return rows.filter(function (r) { return r[1] != null && r[1] !== ""; })
      .map(function (r) { return "<dt>" + MC.esc(r[0]) + "</dt><dd>" + MC.esc(r[1]) + "</dd>"; }).join("");
  }
  function birthKv(b) {
    var charts = b.charts || [];
    var rows = [["Date", b.date], ["Time", b.time || "unknown"], ["Place", b.place_name || (b.date ? "unknown" : null)], ["Time zone", b.tz],
      ["UTC", b.utc], ["Clock check", b.time_check], [charts.length > 1 ? "Charts" : "Chart", chartLabel(b)]];
    if (b.chart && charts.indexOf("jyotish") < 0) rows.push(["Jyotish chart", plainStatus(b.jyotish)]);
    if (b.babylonian && b.babylonian !== "computed" && charts.length) rows.push(["Babylonian reading", plainStatus(b.babylonian)]);
    if (b.shifted_time) rows.push(["Read as", b.shifted_time]);
    $("#birthKv").innerHTML = kvHtml(rows);
    $("#bVerified").classList.toggle("live-hidden", !(b.lat != null || b.place_name));
  }
  MC.screens.birth = function () {
    var me = MC.me();
    $("#birthErr").textContent = ""; $("#birthOk").textContent = "";
    $("#aboutErr").textContent = ""; $("#aboutOk").textContent = "";
    if (me) { $("#aSex").value = me.sex_at_birth || ""; $("#aGender").value = me.gender_identity || ""; }
    if (me && !me.birth_data) { $("#bSrc").value = ""; $("#bVerified").classList.add("live-hidden"); return; }
    MC.api("GET", "/api/me/birth").then(function (r) {
      if (!r.ok) return;
      var b = r.data; birthKv(b);
      $("#bDate").value = b.date || ""; $("#bTime").value = b.time || ""; $("#bNoTime").checked = !b.time; syncNoTime();
      $("#bSrc").value = b.time_source || "";  // sent back on Save: left out, the server stores none
      if (b.time_uncertainty_min != null) $("#bUnc").value = String(b.time_uncertainty_min);
      $("#bPlace").value = b.place_name || ""; $("#bNoPlace").checked = b.lat == null && !b.place_name; $("#bPlace").disabled = $("#bNoPlace").checked;
      placePick = b.geonameid ? { geonameid: b.geonameid } : (b.lat != null ? { lat: b.lat, lon: b.lon, name: b.place_name } : null);
    });
  };
  // "About you": sex at birth and identity, asked once (PUT /api/me/demographics)
  $("#aboutForm").addEventListener("submit", function () {
    var body = { sex_at_birth: $("#aSex").value, gender_identity: $("#aGender").value };
    $("#aboutErr").textContent = ""; $("#aboutOk").textContent = "";
    if (!body.sex_at_birth || !body.gender_identity) { $("#aboutErr").textContent = "Choose an answer for both questions."; return; }
    MC.api("PUT", "/api/me/demographics", body).then(function (r) {
      if (!r.ok) { $("#aboutErr").textContent = MC.errText(r); return; }
      MC.setMe(r.data);
      $("#aboutOk").textContent = "Saved.";
    });
  });
  // "I don't know the time": the time field and the uncertainty are switched off and the uncertainty is folded away
  function syncNoTime() {
    var off = $("#bNoTime").checked;
    $("#bTime").disabled = off; $("#bUncField").hidden = off; $("#bSrcField").classList.toggle("live-hidden", off);
    if (off) $("#bTime").value = "";
  }
  $("#bNoTime").addEventListener("change", function () {
    if (this.checked) $("#bSrc").value = "";  // the source goes with the time
    syncNoTime();
  });
  $("#bNoPlace").addEventListener("change", function () {
    var off = this.checked; $("#bPlace").disabled = off;
    if (off) { $("#bPlace").value = ""; placePick = null; closeCands(); }
  });

  // The place picker is a combobox (the APG list-autocomplete pattern): the field owns the listbox under it,
  // Up / Down move through the options, Enter chooses, Escape closes, and the count is announced.
  var geoTimer, cands = [], candAt = -1, placePick = null, foldPick = null;
  function closeCands() {
    cands = []; candAt = -1;
    var f = $("#bPlace"), box = $("#bCands");
    box.hidden = true; box.innerHTML = ""; f.setAttribute("aria-expanded", "false"); f.removeAttribute("aria-activedescendant");
  }
  function candMsg(text, isErr) { var m = $("#bCandMsg"); m.hidden = !text; m.textContent = text || ""; m.className = "small " + (isErr ? "err" : "muted"); }
  function activeCand(i) {
    candAt = i;
    $$("#bCands [role=option]").forEach(function (o, k) { o.setAttribute("aria-selected", String(k === i)); });
    if (i >= 0) {
      $("#bPlace").setAttribute("aria-activedescendant", "bOpt" + i);
      var o = $("#bOpt" + i); if (o && o.scrollIntoView) o.scrollIntoView({ block: "nearest" });
    } else $("#bPlace").removeAttribute("aria-activedescendant");
  }
  function pickCand(c) {
    placePick = c.geonameid != null ? { geonameid: c.geonameid } : { query: c.name };  // a vendor geocoder's hit: looked up again by its full name
    $("#bPlace").value = c.name; closeCands(); candMsg("");
    $("#bPlaceHint").textContent = "Chosen: " + c.name + (c.tz ? " (" + c.tz + ")" : "");
    $("#bCount").textContent = "Chosen: " + c.name;
  }
  $("#bPlace").addEventListener("input", function () {
    placePick = null; foldPick = null; $("#bFold").innerHTML = ""; MC.flagField(this, false, "birthErr");
    clearTimeout(geoTimer);
    var q = this.value.trim();
    closeCands(); candMsg("");
    if (q.length < 2) { $("#bCount").textContent = ""; return; }
    geoTimer = setTimeout(function () {
      MC.api("GET", "/api/geocode?limit=8&q=" + encodeURIComponent(q)).then(function (r) {
        if ($("#bPlace").value.trim() !== q) return;  // the field moved on
        if (!r.ok) { candMsg(MC.errText(r), true); $("#bCount").textContent = ""; return; }
        cands = r.data.results || [];
        if (!cands.length) { candMsg("No place found."); $("#bCount").textContent = "No place found"; return; }
        $("#bCands").innerHTML = cands.map(function (c, i) {
          return '<div class="opt cand" role="option" id="bOpt' + i + '" aria-selected="false" data-i="' + i + '"><span>' + MC.esc(c.name) + "<small>" + MC.esc(c.tz || "") + "</small></span></div>";
        }).join("");
        $("#bCands").hidden = false; $("#bPlace").setAttribute("aria-expanded", "true");
        $("#bCount").textContent = cands.length + (cands.length === 1 ? " place found" : " places found") + ". Use the up and down arrow keys, then Enter.";
        $$("#bCands [data-i]").forEach(function (o) {
          o.addEventListener("mousedown", function (e) { e.preventDefault(); });  // keep focus in the field
          o.addEventListener("click", function () { pickCand(cands[+o.getAttribute("data-i")]); $("#bPlace").focus(); });
        });
      });
    }, 250);
  });
  $("#bPlace").addEventListener("keydown", function (e) {
    var open = !$("#bCands").hidden && cands.length;
    if (e.key === "ArrowDown" && open) { e.preventDefault(); activeCand((candAt + 1) % cands.length); }
    else if (e.key === "ArrowUp" && open) { e.preventDefault(); activeCand((candAt - 1 + cands.length) % cands.length); }
    else if (e.key === "Home" && open && candAt >= 0) { e.preventDefault(); activeCand(0); }
    else if (e.key === "End" && open && candAt >= 0) { e.preventDefault(); activeCand(cands.length - 1); }
    else if (e.key === "Enter" && open && candAt >= 0) { e.preventDefault(); pickCand(cands[candAt]); }
    else if (e.key === "Escape" && open) { e.preventDefault(); closeCands(); }
  });
  $("#bPlace").addEventListener("blur", function () { setTimeout(function () { if (document.activeElement !== $("#bPlace")) closeCands(); }, 120); });
  ["bDate", "bTime"].forEach(function (id) { $("#" + id).addEventListener("input", function () { MC.flagField(this, false, "birthErr"); }); });
  $("#birthForm").addEventListener("submit", function () {
    var noTime = $("#bNoTime").checked, placeText = $("#bPlace").value.trim(), body = {
      date: $("#bDate").value, time: noTime || !$("#bTime").value ? null : $("#bTime").value,
      // the place is optional: without it (or without the time) the server computes the Babylonian reading
      place: $("#bNoPlace").checked ? null : (placePick || (placeText ? { query: placeText } : null))
    };
    if (body.time) body.time_uncertainty_min = +$("#bUnc").value;
    if ($("#bSrc").value) body.time_source = $("#bSrc").value;
    if (foldPick != null) body.fold = foldPick;
    $("#birthErr").textContent = ""; $("#birthOk").textContent = ""; ["bDate", "bTime", "bPlace"].forEach(function (id) { MC.flagField($("#" + id), false, "birthErr"); });
    $("#bSave").setAttribute("aria-disabled", "true");
    MC.api("PUT", "/api/me/birth", body).then(function (r) {
      $("#bSave").removeAttribute("aria-disabled");
      if (r.status === 409 && r.data.reason === "ambiguous_local_time") {
        askFold($("#bFold"), body.time, r.data.candidates, function (fold) { foldPick = fold; $("#birthForm").requestSubmit(); });
        return;
      }
      if (!r.ok) {
        var msg = MC.errText(r); $("#birthErr").textContent = msg;
        // the error is tied to the field it concerns
        var f = /date/i.test(msg) ? "bDate" : /time/i.test(msg) ? "bTime" : /place|geocod|location/i.test(msg) ? "bPlace" : null;
        if (f) { MC.flagField($("#" + f), true, "birthErr"); $("#" + f).focus(); }
        return;
      }
      foldPick = null; birthKv(r.data); var me = MC.me(); if (me) { me.birth_data = true; MC.setMe(me); }
      $("#birthOk").textContent = "Saved. Chart: " + chartLabel(r.data) + ".";  // in place, where it stays
    });
  });

  // ---- a time from a record (#/birth/verified) ---------------------------------------------------
  function when(stamp) {
    var d = new Date(stamp);
    return stamp && !isNaN(d) ? d.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" }) : "";
  }
  function recordKv(b) {
    return kvHtml([["Date", b.date], ["Place", b.place_name || "unknown"], ["Time", b.time || "unknown"], ["Source", sourceWords(b.time_source)]]);
  }
  function shift(days) {
    if (!days) return "";
    var n = Math.abs(days);
    return '<span class="small dim">' + n + (n === 1 ? " day " : " days ") + (days < 0 ? "earlier" : "later") + "</span>";
  }
  function changesHtml(title, status, list) {
    var h = "<h3>" + title + "</h3>";
    if (status !== "computed") return h + "<p>" + MC.esc(plainStatus(status)) + "</p>";
    if (!list.length) return h + "<p>Nothing in this reading changed</p>";
    return h + '<table class="data changes"><thead><tr><th scope="col">What</th><th scope="col">Before</th><th scope="col">After</th></tr></thead><tbody>' +
      list.map(function (c) {
        return '<tr><th scope="row">' + MC.esc(c.label) + "</th><td>" + MC.esc(c.before) + "</td><td>" + MC.esc(c.after) + shift(c.shift_days) + "</td></tr>";
      }).join("") + "</tbody></table>";
  }
  function versionsHtml(versions) {
    return '<h2>Versions</h2><ul class="list">' + versions.map(function (v) {
      return "<li><div><b>Version " + v.version + "</b> · " + MC.esc(v.time || "time unknown") + " · " +
        MC.esc(sourceWords(v.time_source) || "source not recorded") + '<div class="small dim">' + MC.esc(when(v.created_at)) + "</div></div></li>";
    }).join("") + "</ul>";
  }

  function draw(body, b) {
    body.innerHTML = '<div class="verified stack"><div class="glass pad"><h2>Your record now</h2><dl class="kv" data-record>' + recordKv(b) + "</dl></div>" +
      '<form class="glass pad" novalidate>' +
      '<div class="field"><label for="vTime">Time as written on the record</label><input class="input" id="vTime" type="time"></div>' +
      '<div class="field"><label for="vSource">Where is it written?</label><select class="input" id="vSource">' + options(RECORDS) + "</select></div>" +
      '<div class="field"><label for="vNote">Note, for example the issuing office (optional)</label><input class="input" id="vNote" autocomplete="off"></div>' +
      '<div class="stack" data-fold></div><button class="btn leaf" type="submit">Work it out again</button>' +
      '<p class="small err" id="vErr" role="alert"></p></form><div data-out></div></div>';
    var form = $("form", body), time = $("#vTime", form), source = $("#vSource", form), save = $("[type=submit]", form),
      foldBox = $("[data-fold]", form), err = $("#vErr", form), out = $("[data-out]", body);
    function clear() { err.textContent = ""; MC.flagField(time, false, "vErr"); MC.flagField(source, false, "vErr"); }
    function fail(msg, field) { err.textContent = msg; if (field) { MC.flagField(field, true, "vErr"); field.focus(); } }
    time.addEventListener("input", function () { foldBox.innerHTML = ""; clear(); });
    source.addEventListener("change", clear);
    function send(fold) {
      if (save.getAttribute("aria-disabled")) return;
      clear(); foldBox.innerHTML = "";
      if (!time.value) return fail("Enter the time written on the record.", time);
      if (!source.value) return fail("Choose where the time is written.", source);
      var req = { time: time.value, time_source: source.value }, note = $("#vNote", form).value.trim();
      if (note) req.note = note;
      if (fold != null) req.fold = fold;
      save.setAttribute("aria-disabled", "true"); out.innerHTML = "";
      MC.api("POST", "/api/me/birth/time", req).then(function (r) {
        save.removeAttribute("aria-disabled");
        if (!form.isConnected) return;  // the screen was drawn again
        if (r.status === 409 && r.data.reason === "ambiguous_local_time") return askFold(foldBox, req.time, r.data.candidates, send);
        if (!r.ok) { var msg = MC.errText(r); return fail(msg, /source/i.test(msg) ? source : /time/i.test(msg) ? time : null); }
        showChanges(r.data);
      });
    }
    form.addEventListener("submit", function (e) { e.preventDefault(); send(null); });
    function showChanges(d) {
      $("[data-record]", body).innerHTML = recordKv(d.birth);
      out.innerHTML = '<div class="glass pad"><h2 tabindex="-1">What changed</h2>' + changesHtml("Jyotish", d.jyotish, d.changes.jyotish) +
        changesHtml("Babylonian", d.babylonian, d.changes.babylonian) + '</div><div class="glass pad" data-history></div>';
      MC.load($("[data-history]", out), "/api/me/birth/history", function (h) { $("[data-history]", out).innerHTML = versionsHtml(h.versions); });
      $("h2", out).focus();
    }
  }
  MC.screen("birth-verified", "A time from a record", function (body) {
    MC.load(body, "/api/me/birth", function (b) { draw(body, b); }, function (r) {
      if (r.status === 404) return '<div class="glass pad"><p>There is no birth data yet.</p><a class="btn leaf" href="#/birth">Add your birth date and place</a></div>';
    });
  });
})();
