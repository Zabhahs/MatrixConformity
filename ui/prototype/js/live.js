/* MatrixConformity prototype, live mode: drives the exam runner API (server/, docs/modules/server.md)
   from the same origin. Plain JS, no build step. index.html and js/app.js show the same screens on the sample profile.
   Screens get words only: no score reaches this page except inside the JSON export download.

   The test runner (docs/research/daily-practice/exam-flow.md §3) is in three parts that know nothing of one another's insides:
     Controls  draws one question and its answer formats, and reads the answer back (replaceable presentation);
     Outbox    keeps every answer on this device first and sends it, in order, with retry (localStorage);
     the runner  Back / Next, the path through the session, the cursor, resume, the save state and Finish. */
(function () {
  "use strict";
  var API = (window.MC_API_BASE || "").replace(/\/$/, "");
  var TOKEN_KEY = "mc-live-token", ME_KEY = "mc-live-me", RETURN_KEY = "mc-live-return", DEV_KEY = "mc-live-dev", TITLES_KEY = "mc-live-titles";
  var token = null, me = null, soulCtl = null, placePick = null, foldPick = null;

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function store(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { /* private mode or full */ } }
  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function loadJSON(k, dflt) { try { var v = JSON.parse(load(k)); return v == null ? dflt : v; } catch (e) { return dflt; } }
  function keysWith(prefix) {
    var out = [];
    try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k && k.indexOf(prefix) === 0) out.push(k); } } catch (e) { /* none */ }
    return out;
  }
  function mq(q) { return !!(window.matchMedia && window.matchMedia(q).matches); }
  function uuid() {
    if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
    var b = new Uint8Array(16); (window.crypto || {}).getRandomValues ? crypto.getRandomValues(b) : b.forEach(function (_, i) { b[i] = Math.random() * 256; });
    return Array.prototype.map.call(b, function (x) { return ("0" + x.toString(16)).slice(-2); }).join("");
  }
  var toastTimer;
  function toast(msg) { var t = $("#toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(toastTimer); toastTimer = setTimeout(function () { t.classList.remove("show"); }, 2800); }
  function download(name, data, type) {
    var url = URL.createObjectURL(new Blob([data], { type: type || "application/octet-stream" }));
    var a = document.createElement("a"); a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  }
  var reducedMq = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
  function reducedMotion() { return !!(reducedMq && reducedMq.matches) || document.documentElement.getAttribute("data-motion") === "reduced"; }
  function finePointer() { return mq("(pointer: fine)") && !mq("(hover: none)"); }

  // ---- API ---------------------------------------------------------------------------------------
  // req never rejects: a network failure or a timeout is {status: 0, network: true}.
  function req(method, path, body, opts) {
    opts = opts || {};
    var h = { "Content-Type": "application/json" };
    if (token) h.Authorization = "Bearer " + token;
    var ctl = window.AbortController && opts.timeout ? new AbortController() : null, timer = 0;
    var init = { method: method, headers: h, body: body == null ? undefined : JSON.stringify(body) };
    if (ctl) { init.signal = ctl.signal; timer = setTimeout(function () { ctl.abort(); }, opts.timeout); }
    if (opts.keepalive) init.keepalive = true;
    return fetch(API + path, init).then(function (r) {
      return (opts.raw ? r.text() : r.text().then(function (t) { try { return t ? JSON.parse(t) : {}; } catch (e) { return { error: t }; } }))
        .then(function (data) { clearTimeout(timer); return { status: r.status, data: data, ok: r.ok, headers: r.headers }; });
    }).catch(function () {
      clearTimeout(timer);
      return { status: 0, network: true, ok: false, data: { error: "No connection. Check your network and try again." } };
    });
  }
  function api(method, path, body, raw) {
    return req(method, path, body, { raw: raw, timeout: 20000 }).then(function (res) {
      if (res.status === 401 && path.indexOf("/api/auth/") !== 0) unauthorized();
      return res;
    });
  }
  function errText(res) {
    if (res.network) return res.data.error;
    if (res.status >= 500) return "Something went wrong on the server. Try again in a moment.";
    return (res.data && res.data.error) || ("request failed (" + res.status + ")");
  }

  // ---- routing -----------------------------------------------------------------------------------
  var renders = {}, lastRoute = null;
  function routeParts() { return location.hash.replace(/^#\/?/, "").split("/"); }
  function route() {
    var parts = routeParts(), name = parts[0] || (token ? "home" : "signin");
    if (name === "home") name = me && (!me.birth_data || !me.demographics) ? "birth" : "exams";
    if (!token && name !== "signin") { if (name !== "signin" && location.hash.length > 2) store(RETURN_KEY, location.hash); name = "signin"; }
    var changed = name !== lastRoute; lastRoute = name;
    document.body.setAttribute("data-route", name);
    $$(".screen").forEach(function (s) { s.classList.toggle("active", s.getAttribute("data-route") === name); });
    var navName = name === "run" ? "exams" : name;
    $$(".navlink, .tab").forEach(function (a) {
      if (a.getAttribute("href") === "#/" + navName) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
    });
    if (name !== "soul") disposeSoul();
    if (name !== "run") leaveRun();
    if (changed) {  // a new screen: to the top, its heading focused and named in the title (the runner moves focus to its own heading when it has drawn)
      window.scrollTo(0, 0);
      var h = $('.screen[data-route="' + name + '"] h1');
      if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); document.title = h.textContent + " · MatrixConformity"; }
    }
    if (renders[name]) renders[name](parts);
  }
  window.addEventListener("hashchange", route);
  function go(name) { if (location.hash === "#/" + name) route(); else location.hash = "#/" + name; }

  // ---- sign-in -----------------------------------------------------------------------------------
  function subject() { return me && me.subject_id; }
  function setMe(m) { me = m; store(ME_KEY, m ? JSON.stringify(m) : null); showWho(); }
  function signedIn(out, stay) {
    token = out.token; store(TOKEN_KEY, token);
    setMe(out.account);
    sync.paused = false; syncState();
    if (stay) return;
    var back = load(RETURN_KEY); store(RETURN_KEY, null);
    if (back && back !== location.hash) location.hash = back; else go("home");
    flushAll();
  }
  function showWho() {
    // a name or an email, "Guest", or nothing: the subject id is an internal key, not a name
    $("#who").textContent = me ? (me.email || ((me.providers || []).indexOf("guest") >= 0 ? "Guest" : "")) : "";
    $("#btnSignOut").classList.toggle("live-hidden", !token);
  }
  // A 401: the sign-in has ended. The session ids, cursors and the outbox stay on this device, under the subject.
  function unauthorized() {
    if (!token) return;
    token = null; store(TOKEN_KEY, null); showWho();
    sync.paused = true; syncState();
    if (R && lastRoute === "run") { openAuthSheet(); return; }
    toast("Your sign-in has ended. Please sign in again.");
    if (location.hash.length > 2) store(RETURN_KEY, location.hash);
    go("signin");
  }
  function signOut() {
    var n = pendingCount(subject());
    if (n && !window.confirm(n + (n === 1 ? " answer is" : " answers are") + " not saved yet. Sign out anyway?")) return;
    if (token) api("POST", "/api/auth/logout");
    token = null; store(TOKEN_KEY, null); store(RETURN_KEY, null); setMe(null); R = null;
    go("signin");
  }
  $("#btnSignOut").addEventListener("click", signOut);

  // The sign-in controls, drawn into the sign-in screen and into the sheet a 401 opens during a test.
  function fillSignin(box, pre, done) {
    var err = $("[data-err]", box);
    err.textContent = "";
    $("[data-providers]", box).innerHTML = "";
    return req("GET", "/api/auth/providers").then(function (res) {
      if (!res.ok) { err.textContent = errText(res); return; }
      var ps = (res.data && res.data.providers) || [], has = function (id) { return ps.some(function (p) { return p.id === id; }); }, html = "";
      ps.forEach(function (p) {
        if (p.id === "google" || p.id === "apple") html += '<button class="btn ' + (p.id === "google" ? "aqua" : "pearl") + '" type="button" data-p="' + p.id + '">Continue with ' + esc(p.name) + "</button>";
      });
      $("[data-providers]", box).innerHTML = html;
      $("[data-guest]", box).classList.toggle("live-hidden", !has("guest"));
      $("[data-owner]", box).classList.toggle("live-hidden", !has("owner"));
      $("[data-dev]", box).classList.toggle("live-hidden", !has("dev"));
      var dev = $("#" + pre + "devSubject"); if (dev && load(DEV_KEY)) dev.value = load(DEV_KEY);
      $$("[data-p]", box).forEach(function (b) {
        b.addEventListener("click", function () {
          if (location.hash.length > 2 && !/^#\/signin/.test(location.hash)) store(RETURN_KEY, location.hash);
          req("POST", "/api/auth/" + b.getAttribute("data-p") + "/start", {}).then(function (r) {
            if (r.ok) location.href = r.data.authorization_url; else err.textContent = errText(r);
          });
        });
      });
    });
  }
  function wireSignin(box, pre, done) {
    var err = $("[data-err]", box);
    $("[data-owner]", box).addEventListener("submit", function (e) {
      e.preventDefault();
      var f = $("#" + pre + "ownerPass"), p = f.value; f.value = "";
      req("POST", "/api/auth/owner", { passphrase: p }).then(function (r) {
        if (r.ok) done(r.data); else err.textContent = r.status === 429 ? "Too many attempts. Wait a while, then try again." : errText(r);
      });
    });
    $("[data-guest] button", box).addEventListener("click", function () {
      req("POST", "/api/auth/guest", {}).then(function (r) { if (r.ok) done(r.data); else err.textContent = errText(r); });
    });
    $("[data-dev]", box).addEventListener("submit", function (e) {
      e.preventDefault();
      var name = $("#" + pre + "devSubject").value.trim() || "tester"; store(DEV_KEY, name);
      req("POST", "/api/auth/dev", { subject: name }).then(function (r) { if (r.ok) done(r.data); else err.textContent = errText(r); });
    });
  }
  wireSignin($("#signinBox"), "", function (out) { signedIn(out); });
  renders.signin = function () { fillSignin($("#signinBox"), ""); };

  // the sheet over a question when the sign-in ends during a test
  wireSignin($("#authSheet"), "s-", function (out) {
    var same = R && out.account && out.account.subject_id === R.subject;
    closeAuthSheet();
    signedIn(out, same);
    if (same) { flushAll(); refreshScript(); } else { R = null; }
  });
  function openAuthSheet() {
    var sh = $("#authSheet");
    if (!sh.hidden) return;
    sh.hidden = false; document.body.classList.add("sheet-open");
    fillSignin(sh, "s-");
    $("#h-sheet").focus({ preventScroll: true });
  }
  function closeAuthSheet() { $("#authSheet").hidden = true; document.body.classList.remove("sheet-open"); }
  $("#sheetLater").addEventListener("click", function () { closeAuthSheet(); focusQuestion(); });

  // ---- birth data --------------------------------------------------------------------------------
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
  function birthKv(b) {
    var charts = b.charts || [];
    var rows = [["Date", b.date], ["Time", b.time || "unknown"], ["Place", b.place_name || (b.date ? "unknown" : null)], ["Time zone", b.tz],
      ["UTC", b.utc], ["Clock check", b.time_check], [charts.length > 1 ? "Charts" : "Chart", chartLabel(b)]];
    if (b.chart && charts.indexOf("jyotish") < 0) rows.push(["Jyotish chart", plainStatus(b.jyotish)]);
    if (b.babylonian && b.babylonian !== "computed" && charts.length) rows.push(["Babylonian reading", plainStatus(b.babylonian)]);
    if (b.shifted_time) rows.push(["Read as", b.shifted_time]);
    $("#birthKv").innerHTML = rows.filter(function (r) { return r[1] != null && r[1] !== ""; })
      .map(function (r) { return "<dt>" + esc(r[0]) + "</dt><dd>" + esc(r[1]) + "</dd>"; }).join("");
  }
  renders.birth = function () {
    $("#birthErr").textContent = ""; $("#birthOk").textContent = "";
    $("#aboutErr").textContent = ""; $("#aboutOk").textContent = "";
    if (me) { $("#aSex").value = me.sex_at_birth || ""; $("#aGender").value = me.gender_identity || ""; }
    if (me && !me.birth_data) return;
    api("GET", "/api/me/birth").then(function (r) {
      if (!r.ok) return;
      var b = r.data; birthKv(b);
      $("#bDate").value = b.date || ""; $("#bTime").value = b.time || ""; $("#bNoTime").checked = !b.time; syncNoTime();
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
    api("PUT", "/api/me/demographics", body).then(function (r) {
      if (!r.ok) { $("#aboutErr").textContent = errText(r); return; }
      setMe(r.data);
      $("#aboutOk").textContent = "Saved.";
    });
  });
  // "I don't know the time": the time field and the uncertainty are switched off and the uncertainty is folded away
  function syncNoTime() {
    var off = $("#bNoTime").checked;
    $("#bTime").disabled = off; $("#bUncField").hidden = off;
    if (off) $("#bTime").value = "";
  }
  $("#bNoTime").addEventListener("change", syncNoTime);
  $("#bNoPlace").addEventListener("change", function () {
    var off = this.checked; $("#bPlace").disabled = off;
    if (off) { $("#bPlace").value = ""; placePick = null; closeCands(); }
  });

  // The place picker is a combobox (the APG list-autocomplete pattern): the field owns the listbox under it,
  // Up / Down move through the options, Enter chooses, Escape closes, and the count is announced.
  var geoTimer, cands = [], candAt = -1;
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
    placePick = null; foldPick = null; $("#bFold").innerHTML = ""; flagField(this, false, "birthErr");
    clearTimeout(geoTimer);
    var q = this.value.trim();
    closeCands(); candMsg("");
    if (q.length < 2) { $("#bCount").textContent = ""; return; }
    geoTimer = setTimeout(function () {
      api("GET", "/api/geocode?limit=8&q=" + encodeURIComponent(q)).then(function (r) {
        if ($("#bPlace").value.trim() !== q) return;  // the field moved on
        if (!r.ok) { candMsg(errText(r), true); $("#bCount").textContent = ""; return; }
        cands = r.data.results || [];
        if (!cands.length) { candMsg("No place found."); $("#bCount").textContent = "No place found"; return; }
        $("#bCands").innerHTML = cands.map(function (c, i) {
          return '<div class="opt cand" role="option" id="bOpt' + i + '" aria-selected="false" data-i="' + i + '"><span>' + esc(c.name) + "<small>" + esc(c.tz || "") + "</small></span></div>";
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
  ["bDate", "bTime"].forEach(function (id) { $("#" + id).addEventListener("input", function () { flagField(this, false, "birthErr"); }); });
  $("#birthForm").addEventListener("submit", function () {
    var noTime = $("#bNoTime").checked, placeText = $("#bPlace").value.trim(), body = {
      date: $("#bDate").value, time: noTime || !$("#bTime").value ? null : $("#bTime").value,
      // the place is optional: without it (or without the time) the server computes the Babylonian reading
      place: $("#bNoPlace").checked ? null : (placePick || (placeText ? { query: placeText } : null))
    };
    if (body.time) body.time_uncertainty_min = +$("#bUnc").value;
    if (foldPick != null) body.fold = foldPick;
    $("#birthErr").textContent = ""; $("#birthOk").textContent = ""; ["bDate", "bTime", "bPlace"].forEach(function (id) { flagField($("#" + id), false, "birthErr"); });
    $("#bSave").setAttribute("aria-disabled", "true");
    api("PUT", "/api/me/birth", body).then(function (r) {
      $("#bSave").removeAttribute("aria-disabled");
      if (r.status === 409 && r.data.reason === "ambiguous_local_time") {
        $("#bFold").innerHTML = "<p>The clocks went back that night, so " + esc(body.time) + " happened twice. Which one?</p>" +
          r.data.candidates.map(function (c) { return '<button class="btn pearl small" type="button" data-f="' + c.fold + '">' + (c.fold === 0 ? "The first (UTC" : "The second (UTC") + esc(c.utc_offset) + ")</button>"; }).join(" ");
        $$("#bFold [data-f]").forEach(function (b) { b.addEventListener("click", function () { foldPick = +b.getAttribute("data-f"); $("#bFold").innerHTML = ""; $("#birthForm").requestSubmit(); }); });
        return;
      }
      if (!r.ok) {
        var msg = errText(r); $("#birthErr").textContent = msg;
        // the error is tied to the field it concerns
        var f = /date/i.test(msg) ? "bDate" : /time/i.test(msg) ? "bTime" : /place|geocod|location/i.test(msg) ? "bPlace" : null;
        if (f) { flagField($("#" + f), true, "birthErr"); $("#" + f).focus(); }
        return;
      }
      foldPick = null; birthKv(r.data); if (me) { me.birth_data = true; setMe(me); }
      $("#birthOk").textContent = "Saved. Chart: " + chartLabel(r.data) + ".";  // in place, where it stays
    });
  });

  // ---- exams -------------------------------------------------------------------------------------
  function sessionKey(subj) { return "mc-live-session:" + subj; }
  function titles() { return loadJSON(TITLES_KEY, {}); }
  function rememberTitles(list) {
    var t = {}; list.forEach(function (x) { t[x.id] = x.short_title || x.title; }); store(TITLES_KEY, JSON.stringify(t));
  }
  function openSessions() {
    return api("GET", "/api/exam-sessions?status=open").then(function (r) { return r.ok && r.data && r.data.sessions ? r.data.sessions : null; });
  }
  function continueLinks(list) {
    var t = titles();
    return list.map(function (s) {
      var names = (s.short_titles && s.short_titles.length ? s.short_titles : (s.exams || []).map(function (e) { return t[e] || e; })).join(" + ");
      var p = s.progress || {};
      return '<a class="btn leaf continue" href="#/run/' + esc(s.session_id) + '">Continue: ' + esc(names) +
        (p.total ? ' <span class="cont-count">· ' + (p.answered || 0) + " of " + p.total + "</span>" : "") + "</a>";
    }).join("");
  }
  renders.exams = function () {
    $("#examErr").textContent = "";
    var box = $("#examOpen"); box.innerHTML = "";
    openSessions().then(function (list) {
      if (list == null) {  // the list is not available: offer the session this device knows
        var s = subject() && load(sessionKey(subject()));
        box.innerHTML = s ? '<a class="btn leaf continue" href="#/run/' + esc(s) + '">Continue the open session</a>' : "";
      } else box.innerHTML = continueLinks(list);
      box.classList.toggle("live-hidden", !box.innerHTML);
    });
    busy($("#examList"), 5);
    api("GET", "/api/exams").then(function (r) {
      idle($("#examList")); if (!r.ok) { $("#examList").innerHTML = ""; $("#examErr").textContent = errText(r); return; }
      rememberTitles(r.data.exams);
      $("#examList").innerHTML = r.data.exams.map(function (x) {
        return '<label class="exam-pick"><input type="checkbox" value="' + esc(x.id) + '"><span><b>' + esc(x.short_title || x.title) + "</b>" +
          '<br><span class="small dim">' + esc(x.title) + " · " + x.items + " questions</span></span></label>";
      }).join("");
    });
  };
  $("#examStart").addEventListener("click", function () {
    var ids = $$("#examList input:checked").map(function (i) { return i.value; });
    if (!ids.length) { $("#examErr").textContent = "Choose at least one exam."; return; }
    api("POST", "/api/exam-sessions", { exams: ids }).then(function (r) {
      if (!r.ok) { $("#examErr").textContent = errText(r); return; }
      if (subject()) store(sessionKey(subject()), r.data.session_id);
      go("run/" + r.data.session_id);
    });
  });

  // ==== Controls: one question and its answer formats ==============================================
  // render(root, item, current, on) draws the item into root and returns {kind, read(), focusField(), hasField}.
  // current: {answer, before_16, draft}. on.pick(value, via) when an option is chosen; on.change() on any edit;
  // on.enter() for Enter in a single-line field. Nothing here knows about saving or navigation.
  var Controls = (function () {
    function kindOf(it) {
      var r = it.response || {}, o = r.options || [];
      if (!o.length) return "input";
      // a scale with unlabelled points (1 … 7, ends named) is a row of numbered chips; fully labelled options are a list
      if (r.type === "likert" && o.some(function (x) { return x.label == null || x.label === ""; })) return "scale";
      return "list";
    }
    function same(a, b) { return a != null && b != null && String(a) === String(b); }
    function val(v) { return esc(JSON.stringify(v)); }
    function radio(cls, v, checked, inner, label) {
      return '<button class="' + cls + '" type="button" role="radio" tabindex="-1" aria-checked="' + !!checked + '" data-v="' + val(v) + '"' +
        (label ? ' aria-label="' + esc(label) + '"' : "") + ">" + inner + "</button>";
    }
    var CHECK = '<svg class="tick" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    function listHtml(it, cur) {
      var o = it.response.options;
      return '<div class="options opt-list" role="radiogroup" aria-labelledby="h-run" aria-describedby="runCap" data-group="main">' +
        o.map(function (x, i) {
          var lab = x.label != null && x.label !== "" ? x.label : String(x.value);
          return radio("opt", x.value, same(cur, x.value), (o.length <= 9 ? '<span class="key" aria-hidden="true">' + (i + 1) + "</span>" : "") +
            "<span>" + esc(lab) + "</span>" + CHECK);
        }).join("") + unknownHtml(it, cur) + "</div>";
    }
    function scaleHtml(it, cur) {
      var o = it.response.options, n = o.length, size = n <= 5 ? "n-s" : n <= 7 ? "n-m" : "n-l";
      var first = o[0].label, last = o[n - 1].label;
      return '<div class="scale-wrap"><div class="scale ' + size + '" style="--n:' + n + '" role="radiogroup" aria-labelledby="h-run" aria-describedby="runCap" data-group="main">' +
        o.map(function (x, i) {
          var lab = x.label != null && x.label !== "" ? x.label : "";
          var name = lab ? (i + 1) + ", " + lab : (i + 1) + " of " + n;
          return radio("opt pt", x.value, same(cur, x.value), '<span class="pt-n" aria-hidden="true">' + (i + 1) + "</span>" +
            (lab ? '<span class="pt-l" aria-hidden="true">' + esc(lab) + "</span>" : ""), name);
        }).join("") + "</div>" +
        '<div class="scale-ends" aria-hidden="true"><span>' + esc(first || "") + "</span><span>" + esc(last || "") + "</span></div>" +
        (it.response.allow_unknown ? '<div class="options opt-list" role="radiogroup" aria-label="Or" data-group="main">' + unknownHtml(it, cur) + "</div>" : "") + "</div>";
    }
    function unknownHtml(it, cur) {
      if (!it.response.allow_unknown || (it.response.options || []).some(function (x) { return x.value === "unknown"; })) return "";
      return radio("opt opt-unknown", "unknown", cur === "unknown", "<span>I don't know</span>" + CHECK);
    }
    function partBHtml(it, b16) {
      var pb = it.part_b, opts = (pb.options && pb.options.length ? pb.options : ["yes", "no"]).map(function (x) {
        return typeof x === "object" ? x : { value: x, label: String(x).charAt(0).toUpperCase() + String(x).slice(1) };
      });
      return '<div class="field part-b"><span class="label" id="pbLabel">' + esc(pb.text || pb.label || "Was this also true before you were 16?") + "</span>" +
        '<div class="options opt-list two" role="radiogroup" aria-labelledby="pbLabel" data-group="b">' +
        opts.map(function (x) { return radio("opt", x.value, same(b16, x.value), "<span>" + esc(x.label || x.value) + "</span>" + CHECK); }).join("") + "</div></div>";
    }
    function inputHtml(it, cur, last) {
      var r = it.response, t = r.type, v = cur.draft != null ? cur.draft : (cur.answer != null && cur.answer !== "unknown" ? cur.answer : "");
      var common = ' class="input" id="ans" aria-labelledby="h-run" aria-describedby="runCap runErr" autocomplete="off" enterkeyhint="' + (last ? "done" : "next") + '"';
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
      var kind = kindOf(it), chosen = cur.answer != null ? cur.answer : (it.prefill != null ? it.prefill : null), b16 = cur.before_16;
      root.innerHTML = (kind === "input" ? '<div class="field">' + inputHtml(it, cur, opt && opt.last) + "</div>" + (it.response.allow_unknown ? '<div class="options opt-list" role="radiogroup" aria-label="Or" data-group="main">' + unknownHtml(it, cur.answer) + "</div>" : "")
        : kind === "scale" ? scaleHtml(it, chosen) : listHtml(it, chosen)) + (it.part_b ? partBHtml(it, b16) : "");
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
        // the shortcut keys 1-9 pick the n-th option of the main group
        pickNth: function (n) { var b = $$('[data-group="main"] [role="radio"]', root)[n]; if (b) { b.focus({ preventScroll: true }); choose(b, "key"); return true; } return false; }
      };
    }
    return { render: render, kindOf: kindOf };
  })();

  // ==== Outbox: every answer goes to this device first, then to the server in order ==================
  // localStorage "mc-outbox:<subject>:<session>" = [{op_id, exam, item, answer | skip, before_16?, client_at}]
  var BACKOFF = [1, 2, 4, 8, 16, 30];
  var sync = { inflight: {}, stopped: {}, timer: 0, attempt: 0, paused: false, lastNet: false, since: 0, shown: "saved", recheck: 0 };
  function obKey(subj, sid) { return "mc-outbox:" + subj + ":" + sid; }
  function obLoad(subj, sid) { var q = loadJSON(obKey(subj, sid), []); return Array.isArray(q) ? q : []; }
  function obSave(subj, sid, q) { store(obKey(subj, sid), q.length ? JSON.stringify(q) : null); }
  function obSids(subj) { var p = "mc-outbox:" + subj + ":"; return keysWith(p).map(function (k) { return k.slice(p.length); }); }
  function pendingCount(subj, sid) {
    if (!subj) return 0;
    return (sid ? [sid] : obSids(subj)).reduce(function (n, s) { return n + obLoad(subj, s).length; }, 0);
  }
  function enqueue(subj, sid, op) {
    op.op_id = uuid(); op.client_at = new Date().toISOString();
    // a newer answer to the same item replaces an unsent one and goes to the end of the queue
    var q = obLoad(subj, sid).filter(function (o) { return !(o.exam === op.exam && o.item === op.item); });
    q.push(op); obSave(subj, sid, q);
    syncState(); flushOne(subj, sid);
    return op;
  }
  function opBody(op) {
    var b = { op_id: op.op_id, client_at: op.client_at };
    if (op.skip) b.skip = true; else b.answer = op.answer;
    if (op.before_16 != null) b.before_16 = op.before_16;
    return b;
  }
  function sessPath(sid) { return "/api/exam-sessions/" + encodeURIComponent(sid); }
  function itemPath(sid, op) { return sessPath(sid) + "/answers/" + encodeURIComponent(op.exam) + "/" + encodeURIComponent(op.item); }
  function batchOps(q) {  // ops for one request, kept under the 64 KB keepalive body limit
    var out = [], size = 20;
    for (var i = 0; i < q.length && out.length < 100; i++) {
      var o = { exam: q[i].exam, item: q[i].item }, b = opBody(q[i]); for (var k in b) o[k] = b[k];
      size += JSON.stringify(o).length + 1; if (size > 60000 && out.length) break;
      out.push(o);
    }
    return out;
  }
  function flushAll() {
    var subj = subject();
    if (!subj || !token || sync.paused) return;
    obSids(subj).forEach(function (s) { flushOne(subj, s); });
    syncState();
  }
  function ack(subj, sid, ids) {
    var q = obLoad(subj, sid).filter(function (o) { return ids.indexOf(o.op_id) < 0; });
    obSave(subj, sid, q);
  }
  function backoff(res) {
    clearTimeout(sync.timer);
    var d = BACKOFF[Math.min(sync.attempt, BACKOFF.length - 1)] * (0.8 + Math.random() * 0.4);
    var ra = res && res.headers && +res.headers.get("Retry-After");
    if (ra > 0) d = Math.max(d, ra);
    sync.attempt++;
    sync.timer = setTimeout(flushAll, d * 1000);
  }
  function flushOne(subj, sid) {
    if (!subj || subj !== subject() || !token || sync.paused || sync.inflight[sid] || sync.stopped[sid]) return;
    var q = obLoad(subj, sid);
    if (!q.length) { syncState(); return; }
    sync.inflight[sid] = true; syncState();
    var single = q.length === 1, ops = single ? [q[0]] : batchOps(q);
    var p = single ? req("PUT", itemPath(sid, q[0]), opBody(q[0]), { timeout: 10000 })
      : req("POST", sessPath(sid) + "/answers:batch", { ops: ops }, { timeout: 10000 });
    p.then(function (res) {
      sync.inflight[sid] = false;
      if (subj !== subject()) return;  // another account signed in meanwhile: this queue waits for its own subject
      if (res.network || res.status >= 500 || res.status === 429) {
        sync.lastNet = !!res.network; backoff(res); syncState(); return;
      }
      sync.lastNet = false;
      if (res.status === 401) { unauthorized(); return; }
      if (res.status === 409) { return closed(subj, sid); }
      if (res.status === 404 && !single) { return gone(subj, sid); }
      if (single && res.status === 404) {
        // the session or the item: ask about the session
        return req("GET", sessPath(sid), null, { timeout: 10000 }).then(function (st) {
          if (st.status === 404) return gone(subj, sid);
          ack(subj, sid, [q[0].op_id]); notSaved(sid, q[0], (res.data && res.data.error) || "this question is not in the session");
          after();
        });
      }
      if (single) {
        if (res.ok) { ack(subj, sid, [q[0].op_id]); saved(sid, res.data); }
        else { ack(subj, sid, [q[0].op_id]); notSaved(sid, q[0], (res.data && res.data.error) || "not accepted"); }
        return after();
      }
      if (!res.ok) { ack(subj, sid, ops.map(function (o) { return o.op_id; })); ops.forEach(function (o) { notSaved(sid, o, res.data && res.data.error); }); return after(); }
      var done = [], retry = false, stop = false;
      (res.data.results || []).forEach(function (r) {
        var o = ops.filter(function (x) { return x.op_id === r.op_id; })[0];
        if (!o) return;
        if (r.ok) { done.push(r.op_id); saved(sid, { saved: r.saved, superseded: r.superseded }); }
        else if (r.status === 409) stop = true;
        else if (r.status === 400 || r.status === 404) { done.push(r.op_id); notSaved(sid, o, r.error); }
        else retry = true;
      });
      ack(subj, sid, done);
      if (res.data.session) summary(sid, res.data.session);
      if (stop) return closed(subj, sid);
      if (retry) { backoff(res); syncState(); return; }
      after();
    });
    function after() { sync.attempt = 0; clearTimeout(sync.timer); syncState(); if (obLoad(subj, sid).length) flushOne(subj, sid); else onDrained(sid); }
  }
  function gone(subj, sid) { sync.stopped[sid] = "gone"; syncState(); if (R && R.sid === sid) showGone(); }
  function closed(subj, sid) {  // 409: the session is not open any more; its queue can never be sent
    obSave(subj, sid, []); sync.stopped[sid] = "closed"; syncState();
    if (R && R.sid === sid) api("GET", sessPath(sid)).then(function (r) { if (r.ok) showFollowUps(r.data); });
  }
  // the outbox flushed with keepalive as the page goes away (sendBeacon cannot carry the Authorization header);
  // an answer that did land and is sent again on the next load is a no-op, thanks to its op_id
  function flushKeepalive() {
    var subj = subject();
    if (!subj || !token) return;
    obSids(subj).forEach(function (sid) {
      var q = obLoad(subj, sid);
      if (!q.length || sync.stopped[sid]) return;
      if (q.length === 1) req("PUT", itemPath(sid, q[0]), opBody(q[0]), { keepalive: true });
      else req("POST", sessPath(sid) + "/answers:batch", { ops: batchOps(q) }, { keepalive: true });
    });
  }

  // the save state in the run bar: Saved · Saving… (only after 600 ms) · Offline · will sync · Sign in to keep saving
  var SAVE_ICON = {
    saved: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    saving: '<svg class="spin" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3a7 7 0 1 1-7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    offline: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 15h8.5a3.5 3.5 0 0 0 .4-7A5 5 0 0 0 5.6 7.6 3.7 3.7 0 0 0 6 15z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M3 3l14 14" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    auth: '<svg viewBox="0 0 20 20" aria-hidden="true"><rect x="4.5" y="9" width="11" height="8" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M7 9V6.5a3 3 0 0 1 6 0V9" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
  };
  var SAVE_TEXT = { saved: "Saved", saving: "Saving…", offline: "Offline · will sync", auth: "Sign in to keep saving" };
  function syncState() {
    var subj = R ? R.subject : subject(), n = R ? pendingCount(subj, R.sid) : pendingCount(subj);
    var s = sync.paused ? "auth" : !n ? "saved" : (navigator.onLine === false || sync.lastNet) ? "offline" : "saving";
    clearTimeout(sync.recheck);
    if (s === "saving") {
      if (!sync.since) sync.since = Date.now();
      var wait = 600 - (Date.now() - sync.since);
      if (wait > 0) { sync.recheck = setTimeout(syncState, wait + 10); s = sync.shown === "offline" || sync.shown === "auth" ? sync.shown : "saved"; }
    } else if (s === "saved") sync.since = 0;
    var el = $("#saveState");
    if (el && (el.getAttribute("data-state") !== s)) {
      el.setAttribute("data-state", s);
      el.innerHTML = SAVE_ICON[s] + "<span>" + SAVE_TEXT[s] + "</span>";
      // announced only into offline or sign-in, and back to saved from them
      var live = $("#saveLive");
      if (live && (s === "offline" || s === "auth" || (s === "saved" && (sync.shown === "offline" || sync.shown === "auth")))) live.textContent = SAVE_TEXT[s];
    }
    sync.shown = s;
    if (R && R.view === "review") updateFinish();
  }
  window.addEventListener("online", function () { sync.attempt = 0; sync.lastNet = false; clearTimeout(sync.timer); flushAll(); syncState(); });
  window.addEventListener("offline", syncState);
  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "hidden") document.documentElement.setAttribute("data-page", "hidden"); else document.documentElement.removeAttribute("data-page");
    if (document.visibilityState === "hidden") { flushKeepalive(); cursorNow(true); saveCache(); }
    else { flushAll(); refreshScript(); }
  });
  window.addEventListener("pagehide", function () { flushKeepalive(); cursorNow(true); saveCache(); });
  window.addEventListener("pageshow", function (e) { if (e.persisted) { flushAll(); refreshScript(); } });

  // ==== the runner: path, cursor, Back / Next, resume, Finish =========================================
  // R: {subject, sid, status, updated_at, items, byKey, st: {key: state}, errors: {key: msg}, cursor, view, summary}
  var R = null, ctl = null, shownDone = false, advanceT = 0, cursorT = 0, draftT = 0, cacheT = 0;
  function K(it) { return it.exam + "." + it.item; }
  function scriptKey() { return "mc-script:" + R.subject + ":" + R.sid; }
  function cursorKey() { return "mc-cursor:" + R.subject + ":" + R.sid; }
  function draftKey(key) { return "mc-draft:" + R.subject + ":" + R.sid + ":" + key; }
  function isDone(key) { var s = R.st[key]; return !!(s && (s.answered || s.skipped)); }
  function shown(it) {  // show_if, by the same rule as runner.py
    var c = it.show_if; if (!c) return true;
    var s = R.st[it.exam + "." + c.item], v = s && s.answered && !s.skipped ? s.answer : null;
    if ("equals" in c && v !== c.equals) return false;
    if ("in" in c && (c["in"] || []).indexOf(v) < 0) return false;
    return true;
  }
  function path() { return R.items.filter(shown); }
  function pathSig(p) { return p.map(K).join("|"); }
  function frontier(p) { p = p || path(); for (var i = 0; i < p.length; i++) if (!isDone(K(p[i]))) return p[i]; return null; }
  function indexOf(p, key) { for (var i = 0; i < p.length; i++) if (K(p[i]) === key) return i; return -1; }
  function applyOp(op) {
    var key = op.exam + "." + op.item, old = R.st[key] || {};
    R.st[key] = { answered: !op.skip, skipped: !!op.skip, answer: op.skip ? null : op.answer, before_16: op.before_16 != null ? op.before_16 : null, revision: old.revision || 0 };
    delete R.errors[key];
  }
  // a saved row from the server: a superseded write brings the newer value made elsewhere
  function saved(sid, data) {
    if (!data) return;
    if (data.session) summary(sid, data.session);
    if (!R || R.sid !== sid || !data.saved) return;
    var sv = data.saved, key = sv.exam + "." + sv.item;
    var pending = obLoad(R.subject, sid).some(function (o) { return o.exam === sv.exam && o.item === sv.item; });
    if (pending) return;
    var before = JSON.stringify(R.st[key] || null);
    R.st[key] = { answered: !sv.skipped, skipped: !!sv.skipped, answer: sv.skipped ? null : sv.answer, before_16: sv.before_16 != null ? sv.before_16 : null, revision: sv.revision };
    scheduleCache();
    if (data.superseded && before !== JSON.stringify(R.st[key]) && R.view === "item" && R.cursor === key) showItem(key, { keepFocus: true });
  }
  function notSaved(sid, op, msg) {
    if (!R || R.sid !== sid) return;
    var key = op.exam + "." + op.item;
    R.errors[key] = "Not saved: " + (msg || "the server did not accept this answer");
    delete R.st[key];
    scheduleCache();
    if (R.view === "item" && R.cursor === key) showItem(key, { keepFocus: true });
  }
  function summary(sid, s) {
    if (!R || R.sid !== sid || !s) return;
    R.summary = s; if (s.updated_at) R.updated_at = s.updated_at;
    if (s.status && s.status !== "open") closed(R.subject, sid);
  }
  function onDrained(sid) { if (R && R.sid === sid && R.view === "review") updateFinish(); }

  // the device copy of the session (the script with the states as this device knows them), so a reload offline resumes
  function scheduleCache() { clearTimeout(cacheT); cacheT = setTimeout(saveCache, 300); }
  function saveCache() {
    if (!R || !R.items) return;
    clearTimeout(cacheT);
    var items = R.items.map(function (it) { var o = {}; for (var k in it) o[k] = it[k]; o.state = R.st[K(it)] || null; return o; });
    store(scriptKey(), JSON.stringify({ session_id: R.sid, status: R.status, updated_at: R.updated_at, items: items }));
  }
  function setCursor(key) {
    R.cursor = key;
    store(cursorKey(), JSON.stringify({ key: key, at: new Date().toISOString() }));
    clearTimeout(cursorT); cursorT = setTimeout(function () { cursorNow(false); }, 1500);
  }
  function cursorNow(keepalive) {
    clearTimeout(cursorT);
    if (!R || !R.cursor || !token || R.cursorSent === R.cursor) return;
    var it = R.byKey[R.cursor]; if (!it) return;
    var c = loadJSON(cursorKey(), {}), sentFor = R.cursor;
    req("PUT", sessPath(R.sid) + "/cursor", { exam: it.exam, item: it.item, client_at: c.at || new Date().toISOString() }, { keepalive: !!keepalive, timeout: 10000 })
      .then(function (r) { if (r.ok && R && R.cursor === sentFor) R.cursorSent = sentFor; });
  }

  function runEl() { return $("#runner"); }
  // a field the error beside it concerns: aria-invalid, and the error among its descriptions
  function flagField(el, bad, errId) {
    if (!el) return;
    if (bad) el.setAttribute("aria-invalid", "true"); else el.removeAttribute("aria-invalid");
    if (errId) {
      var d = (el.getAttribute("aria-describedby") || "").split(/\s+/).filter(function (x) { return x && x !== errId; });
      if (bad) d.push(errId);
      if (d.length) el.setAttribute("aria-describedby", d.join(" ")); else el.removeAttribute("aria-describedby");
    }
  }
  // a skeleton while a region loads, marked busy for assistive technology
  function busy(el, rows) {
    el.setAttribute("aria-busy", "true");
    el.innerHTML = '<div class="glass pad skel" aria-hidden="true">' + new Array((rows || 4) + 1).join("<i></i>") + "</div>";
  }
  function idle(el) { el.removeAttribute("aria-busy"); }
  function card(html) {
    runEl().innerHTML = '<div class="glass pad run-msg">' + html + "</div>";
    var h = $("#h-run"); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); document.title = h.textContent + " · MatrixConformity"; }
  }
  function leaveRun() { clearTimeout(advanceT); if (R) { cursorNow(false); saveCache(); } document.body.classList.remove("kb-open"); }

  renders.run = function (parts) {
    var subj = subject(), sid = parts && parts[1];
    clearTimeout(advanceT);
    if (!subj) { card('<h1 id="h-run">Sign in to continue</h1>'); return; }
    if (sid) { store(sessionKey(subj), sid); return startRun(subj, sid); }
    var known = load(sessionKey(subj));
    if (known) { history.replaceState(null, "", "#/run/" + known); return startRun(subj, known); }
    card('<h1 id="h-run">Looking for your open session…</h1>');
    openSessions().then(function (list) {
      if (lastRoute !== "run" || routeParts()[1]) return;
      if (list && list.length === 1) { history.replaceState(null, "", "#/run/" + list[0].session_id); store(sessionKey(subj), list[0].session_id); return startRun(subj, list[0].session_id); }
      if (list && list.length) { card('<h1 id="h-run">Continue a session</h1><div class="stack">' + continueLinks(list) + "</div>"); return; }
      card('<h1 id="h-run">No exam open</h1><p><a href="#/exams">Choose exams</a> to begin.</p>');
    });
  };

  function startRun(subj, sid) {
    if (R && R.sid === sid && R.subject === subj && R.items) { resumeAt(); refreshScript(); return; }
    R = { subject: subj, sid: sid, items: null, byKey: {}, st: {}, errors: {}, cursor: null, view: "loading", summary: null };
    delete sync.stopped[sid];
    var cached = loadJSON(scriptKey(), null);
    if (cached && cached.items && cached.status === "open") { useScript(cached); resumeAt(); }
    else card('<h1 id="h-run">Opening your session…</h1>');
    if (!titlesKnown()) api("GET", "/api/exams").then(function (r) { if (r.ok) { rememberTitles(r.data.exams); if (R && R.view === "item") updateHead(); } });
    fetchScript(sid, !!R.items);
  }
  function titlesKnown() { var t = titles(); for (var k in t) return true; return false; }
  function fetchScript(sid, quiet) {
    return api("GET", sessPath(sid) + "/script").then(function (r) {
      if (!R || R.sid !== sid) return;
      if (r.status === 401) return;  // the sign-in sheet is open; the device copy (if any) keeps the test going
      if (r.status === 404) { gone(R.subject, sid); return; }
      if (!r.ok) {
        if (!quiet) card('<h1 id="h-run">Your session could not be opened</h1><p>' + esc(errText(r)) + '</p><p>Your answers are kept. <button class="btn pearl" type="button" id="runRetry">Try again</button></p>');
        var b = $("#runRetry"); if (b) b.addEventListener("click", function () { fetchScript(sid, false); });
        return;
      }
      if (r.data.status && r.data.status !== "open") {
        R.status = r.data.status; store(scriptKey(), null);
        return api("GET", sessPath(sid)).then(function (st) { if (st.ok) showFollowUps(st.data); });
      }
      var hadItems = !!R.items, before = R.cursor;
      useScript(r.data);
      saveCache();
      if (!hadItems || R.view === "loading") resumeAt(r.data.cursor);
      else if (R.view === "item" && R.cursor === before && !(ctl && ctl.hasField && document.activeElement && document.activeElement.id === "ans")) showItem(R.cursor, { keepFocus: true });
      else if (R.view === "review") showReview();
      flushAll();
    });
  }
  // the server copy, with this device's unsent answers laid over it (they are newer)
  function useScript(data) {
    R.items = data.items || []; R.byKey = {}; R.st = {}; R.status = data.status || "open"; R.updated_at = data.updated_at;
    R.items.forEach(function (it) {
      var k = K(it), s = it.state;
      R.byKey[k] = it;
      if (s && (s.answered || s.skipped)) R.st[k] = { answered: !!s.answered && !s.skipped, skipped: !!s.skipped, answer: s.answer, before_16: s.before_16, revision: s.revision };
    });
    obLoad(R.subject, R.sid).forEach(applyOp);
  }
  // resume: the device cursor if it is newer than the server's, then the server's, then the frontier
  function resumeAt(serverCursor) {
    var p = path(), dev = loadJSON(cursorKey(), null), key = null;
    var sc = serverCursor && serverCursor.exam ? serverCursor.exam + "." + serverCursor.item : null;
    var scAt = serverCursor && (serverCursor.client_at || serverCursor.at);
    if (dev && dev.key && indexOf(p, dev.key) >= 0 && (!sc || !scAt || !dev.at || dev.at >= scAt)) key = dev.key;
    else if (sc && indexOf(p, sc) >= 0) key = sc;
    else if (R.cursor && indexOf(p, R.cursor) >= 0) key = R.cursor;
    var f = frontier(p);
    if (key && f && indexOf(p, key) > indexOf(p, K(f))) key = K(f);  // never past the frontier
    if (!key) key = f ? K(f) : null;
    if (!key) return p.length ? showReview() : card('<h1 id="h-run">Nothing to ask</h1><p>This session has no questions for you.</p>');
    showItem(key);
  }
  function refreshScript() {
    if (!R || !R.items || lastRoute !== "run" || !token || pendingCount(R.subject, R.sid)) return;
    fetchScript(R.sid, true);
  }

  // ---- the run screen ----
  var ARROW_L = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12.5 4.5L7 10l5.5 5.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var ARROW_R = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M7.5 4.5L13 10l-5.5 5.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function frame() {
    if ($("#runCard")) return;
    runEl().innerHTML =
      '<div class="glass run-card" id="runCard">' +
        '<div class="run-head"><div class="run-meta"><span class="caption" id="runCap"></span>' +
          '<a class="btn ghost small run-exit" href="#/exams">Exit test</a></div>' +
          '<span class="tube thin run-tube" aria-hidden="true"><i id="runTube"></i></span>' +
          '<p class="run-block" id="runBlock"></p></div>' +
        '<div class="run-q" id="runQ"></div>' +
      "</div>" +
      '<div class="run-bar glass" id="runBar">' +
        '<button class="btn pearl run-back" type="button" id="runBack">' + ARROW_L + "<span>Back</span></button>" +
        '<span class="save-state" id="saveState"></span>' +
        '<button class="btn aqua run-next" type="button" id="runNext"><span>Next</span>' + ARROW_R + "</button>" +
      "</div>" +
      '<p class="sr-only" role="status" aria-live="polite" id="saveLive"></p>';
    $("#runBack").addEventListener("click", back);
    $("#runNext").addEventListener("click", function () { R.view === "review" ? finish() : next(); });
    sync.shown = "saved"; syncState();
  }
  function shortTitle(it) { return titles()[it.exam] || it.short_title || it.exam_short_title || it.exam_title; }
  function updateHead() {
    var p = path(), it = R.byKey[R.cursor], i = indexOf(p, R.cursor), done = p.filter(function (x) { return isDone(K(x)); }).length;
    if (R.view === "review") $("#runCap").textContent = "All " + p.length + " questions";
    else if (it) $("#runCap").textContent = shortTitle(it) + " · Question " + (i + 1) + " of " + p.length;
    $("#runTube").style.setProperty("--v", (p.length ? Math.round(done / p.length * 100) : 0) + "%");
    var bt = R.view === "review" ? "" : (it && it.block_title) || "";
    $("#runBlock").textContent = it && bt.toLowerCase() === String(shortTitle(it)).toLowerCase() ? "" : bt;
    $("#runBlock").hidden = !$("#runBlock").textContent;
  }
  function focusQuestion() {
    var h = $("#h-run"); if (!h || !$("#authSheet").hidden) return;
    // text fields take focus only where there is a fine pointer, so the phone keyboard does not cover the question
    if (ctl && ctl.hasField && finePointer() && R.view === "item") ctl.focusField(); else h.focus({ preventScroll: true });
  }
  function showItem(key, opt) {
    opt = opt || {};
    clearTimeout(advanceT);
    var it = R.byKey[key]; if (!it) return resumeAt();
    var changed = R.view !== "item" || R.cursor !== key;
    R.view = "item"; setCursor(key); frame();
    var p = path(), i = indexOf(p, key), st = R.st[key] || {};
    shownDone = isDone(key); R.pathSig = pathSig(p);
    $("#runQ").innerHTML =
      '<div class="run-ask">' + (it.instructions ? '<p class="run-instr" id="runInstr">' + esc(it.instructions) + "</p>" : "") +
        '<h1 class="stem" id="h-run" tabindex="-1">' + esc(it.text) + "</h1></div>" +
      '<div class="run-ans"><div id="runCtl"></div>' +
        '<p class="small err run-err" id="runErr" role="alert">' + esc(R.errors[key] || "") + "</p>" +
        '<button class="btn ghost run-skip" type="button" id="runSkip">Skip this question</button>' +
        '<div class="kb-next"><button class="btn aqua" type="button" id="kbNext"><span>' + (i === p.length - 1 ? "Review and finish" : "Next") + "</span>" + ARROW_R + "</button></div>" +
      "</div>";
    if (it.instructions) $("#runCap").setAttribute("aria-describedby", "runInstr");
    var draft = load(draftKey(key));
    ctl = Controls.render($("#runCtl"), it, { answer: st.answered ? st.answer : null, before_16: st.before_16, draft: draft }, {
      pick: onPick, change: onChange, enter: next
    }, { last: i === p.length - 1 });
    $("#runSkip").addEventListener("click", skip);
    $("#kbNext").addEventListener("click", next);
    $("#runBack").disabled = i <= 0;
    $("#runNext").querySelector("span").textContent = i === p.length - 1 ? "Review and finish" : "Next";
    $("#runNext").classList.remove("leaf"); $("#runNext").classList.add("aqua");
    updateHead(); updateNext();
    if (changed || !opt.keepFocus) {
      var top = $("#runCard").getBoundingClientRect().top + window.pageYOffset - 12;
      if (window.pageYOffset > top) window.scrollTo(0, Math.max(0, top));
      focusQuestion();
    }
    document.title = shortTitle(it) + " · Question " + (i + 1) + " · MatrixConformity";
  }
  var lastPick = { key: null, v: null, t: 0 };
  function onPick(v, via) {
    var key = R.cursor, now = Date.now();
    if (v != null && lastPick.key === key && String(lastPick.v) === String(v) && now - lastPick.t < 400) return;  // a double tap
    if (v != null) lastPick = { key: key, v: v, t: now };
    $("#runErr").textContent = "";
    var r = ctl.read();
    if (r.ok && ctl.kind !== "input") save(key, r);
    // auto-advance: a first answer to a choice or scale item, after a visible moment; never on revisits,
    // never with a second part, never for typed answers or arrow-key moves, never under reduced motion
    var it = R.byKey[key];
    if (v != null && !shownDone && ctl.kind !== "input" && !it.part_b && via !== "arrow" && !reducedMotion()) {
      clearTimeout(advanceT);
      advanceT = setTimeout(function () { if (R && R.view === "item" && R.cursor === key) move(key); }, 250);
    }
    updateNext();
  }
  function onChange(text) {
    if (text != null && R) {  // a typed answer is a draft on this device until Next
      var key = R.cursor; clearTimeout(draftT);
      draftT = setTimeout(function () { if (R) store(draftKey(key), text); }, 500);
    }
    if ($("#runErr") && R && !R.errors[R.cursor]) $("#runErr").textContent = "";
    flagField($("#ans"), false);
    updateNext();
  }
  function sameAsStored(key, r) {
    var s = R.st[key]; if (!s || !s.answered) return false;
    return String(s.answer) === String(r.answer) && String(s.before_16 == null ? "" : s.before_16) === String(r.before_16 == null ? "" : r.before_16);
  }
  function save(key, r) {
    if (sameAsStored(key, r)) return;
    var it = R.byKey[key], op = { exam: it.exam, item: it.item, answer: r.answer };
    if (r.before_16 != null) op.before_16 = r.before_16;
    applyOp(op); enqueue(R.subject, R.sid, op); scheduleCache();
    store(draftKey(key), null);
  }
  function updateNext() {
    if (!ctl || R.view !== "item") return;
    var r = ctl.read(), can = isDone(R.cursor) || r.ok || !!r.msg;
    $("#runNext").setAttribute("aria-disabled", String(!can));
    $("#kbNext").setAttribute("aria-disabled", String(!can));
  }
  function next() {
    if (!R || R.view !== "item") return;
    clearTimeout(advanceT);
    var key = R.cursor, r = ctl.read();
    if (r.msg) { $("#runErr").textContent = r.msg; flagField($("#ans"), true); return; }
    if (r.ok) save(key, r);
    else if (!isDone(key)) { $("#runErr").textContent = ctl.kind === "input" ? "Give an answer, or skip." : "Choose an answer, or skip."; return; }
    move(key);
  }
  function skip() {
    clearTimeout(advanceT);
    var key = R.cursor, it = R.byKey[key], s = R.st[key];
    if (!(s && s.skipped)) { var op = { exam: it.exam, item: it.item, skip: true }; applyOp(op); enqueue(R.subject, R.sid, op); scheduleCache(); }
    store(draftKey(key), null);
    move(key);
  }
  // to the next item on the path, never past the frontier; an answer the server refused takes the cursor back to it
  function move(fromKey) {
    var p = path(), i = indexOf(p, fromKey), f = frontier(p), fi = f ? indexOf(p, K(f)) : p.length;
    for (var j = 0; j <= Math.min(i + 1, p.length - 1); j++) if (R.errors[K(p[j])] && K(p[j]) !== fromKey) return showItem(K(p[j]));
    if (i < 0) return resumeAt();
    // a changed answer that revealed new questions leads straight into them (exam-flow.md §3.2)
    if (f && fi > i && R.pathSig && R.pathSig !== pathSig(p)) return showItem(K(f));
    if (i >= p.length - 1) return f ? showItem(K(f)) : showReview();
    showItem(K(p[Math.min(i + 1, fi)]));
  }
  function back() {
    if (!R) return;
    clearTimeout(advanceT);
    var p = path();
    if (R.view === "review") return p.length && showItem(K(p[p.length - 1]));
    var i = indexOf(p, R.cursor);
    if (i > 0) showItem(K(p[i - 1]));
  }

  // ---- review and finish ----
  function showReview() {
    clearTimeout(advanceT);
    frame(); R.view = "review"; ctl = null;
    var p = path(), f = frontier(p);
    $("#runQ").innerHTML = '<div class="run-ask"><h1 class="stem" id="h-run" tabindex="-1">' + (f ? "Some questions still need an answer" : "All questions answered") + "</h1>" +
      '<p id="finishText">' + (f ? "Answer or skip them, then finish." : "Finish to score this session into your profile.") + "</p>" +
      (f ? '<button class="btn pearl" type="button" id="toFrontier">Go to the first one</button>' : "") +
      '<p class="small run-err err" id="finishMsg" role="alert"></p></div>';
    if (f) $("#toFrontier").addEventListener("click", function () { showItem(K(f)); });
    $("#runBack").disabled = !p.length;
    var nb = $("#runNext"); nb.querySelector("span").textContent = "Finish"; nb.classList.remove("aqua"); nb.classList.add("leaf");
    updateHead(); updateFinish();
    window.scrollTo(0, 0); $("#h-run").focus({ preventScroll: true });
    document.title = "Finish · MatrixConformity";
    if (!f) flushAll();
  }
  // Finish waits for an empty outbox, and for no question left on the path
  function updateFinish() {
    var nb = $("#runNext"); if (!nb || !R || R.view !== "review") return;
    var n = pendingCount(R.subject, R.sid), f = frontier(), srv = R.summary && R.summary.progress ? R.summary.progress.remaining : 0;
    nb.setAttribute("aria-disabled", String(!!(n || f || srv > 0)));
    var t = $("#finishText");
    if (t && !f) t.textContent = n ? (sync.shown === "offline" ? "Your last answers are kept on this device and will be sent when you are back online. Finish then." :
      sync.shown === "auth" ? "Sign in again to send your last answers, then finish." : "Saving your last answers…") : "Finish to score this session into your profile.";
  }
  function finish() {
    if (!R || R.view !== "review" || $("#runNext").getAttribute("aria-disabled") === "true") { flushAll(); return; }
    $("#runNext").setAttribute("aria-disabled", "true"); $("#finishMsg").textContent = "Scoring…";
    var sid = R.sid;
    api("POST", sessPath(sid) + "/finish").then(function (r) {
      if (!R || R.sid !== sid) return;
      if (r.ok) { store(sessionKey(R.subject), null); store(scriptKey(), null); store(cursorKey(), null); showFollowUps(r.data); return; }
      if (r.status === 409 && r.data && r.data.remaining != null) {
        $("#finishMsg").textContent = r.data.remaining + (r.data.remaining === 1 ? " question still needs" : " questions still need") + " an answer.";
        R.summary = { progress: { remaining: r.data.remaining } };
        return fetchScript(sid, true).then(function () { if (R && R.view === "review") showReview(); });
      }
      if (r.status === 409) return api("GET", sessPath(sid)).then(function (st) { if (st.ok) showFollowUps(st.data); });
      $("#finishMsg").textContent = errText(r); updateFinish();
    });
  }
  function showGone() {
    R.view = "gone";
    card('<h1 id="h-run">This session is no longer available.</h1><p><a href="#/exams">Go to Exams</a></p>');
  }
  function showFollowUps(st) {
    var sid = st.session_id || (R && R.sid);
    if (R && R.sid === sid) { R.view = "finished"; R.status = st.status; }
    if (subject() && load(sessionKey(subject())) === sid) store(sessionKey(subject()), null);
    var fu = st.follow_ups || [];
    var notScored = Object.keys(st.not_scored || {}), t = titles();
    runEl().innerHTML = '<div class="glass pad run-msg"><h1 id="h-run" tabindex="-1">Session finished</h1>' +
      (notScored.length ? '<p class="small muted">Not scored this time: ' + esc(notScored.map(function (e) { return t[e] || e; }).join(", ")) + ".</p>" : "") +
      (fu.length ? "<p>Some of your answers point different ways. Both answers are kept as given; if you like, say in a few words how they fit together.</p>" +
        fu.map(function (f) {
          return '<div class="diverge" style="margin-top:14px"><b>' + esc(f.text) + "</b>" +
            '<div class="field" style="margin:8px 0 0"><textarea class="input" maxlength="2000" rows="2" aria-label="How they fit together" data-fu="' + esc(f.id) + '">' + esc(f.explanation || "") + "</textarea></div>" +
            '<button class="btn pearl small" type="button" data-save="' + esc(f.id) + '">' + (f.explanation ? "Saved" : "Save") + "</button></div>";
        }).join("") : "") +
      '<div class="row" style="margin-top:20px"><a class="btn leaf" href="#/insights">See insights</a><a class="btn pearl" href="#/writeup">Read the write-up</a>' +
      '<a class="btn pearl" href="#/soul">See the soul</a><button class="btn ghost" type="button" id="newSession">Take more exams</button></div></div>';
    $("#h-run").focus({ preventScroll: true }); window.scrollTo(0, 0); document.title = "Session finished · MatrixConformity";
    $$("#runner [data-save]").forEach(function (b) {
      b.addEventListener("click", function () {
        var id = b.getAttribute("data-save"), text = $('#runner [data-fu="' + id + '"]').value.trim();
        if (!text) return;
        api("POST", sessPath(sid) + "/explanations", { id: id, text: text }).then(function (r) {
          if (r.ok) { b.textContent = "Saved"; toast("Saved."); } else toast(errText(r));
        });
      });
    });
    $("#newSession").addEventListener("click", function () { if (subject()) store(sessionKey(subject()), null); R = null; go("exams"); });
  }

  // another tab of this browser changed this session's outbox or cursor: lay its answers over ours
  window.addEventListener("storage", function (e) {
    if (!R || !R.items || !e.key) return;
    if (e.key === obKey(R.subject, R.sid)) {
      obLoad(R.subject, R.sid).forEach(applyOp); syncState(); flushOne(R.subject, R.sid);
      if (R.view === "item" && !(ctl && ctl.hasField)) showItem(R.cursor, { keepFocus: true });
    }
  });

  // ---- keys in the runner: 1-9 choose (fine pointers only), Up / Down within the options, Left / Right and Enter move ----
  document.addEventListener("keydown", function (e) {
    if (lastRoute !== "run" || !R || (R.view !== "item" && R.view !== "review") || !$("#authSheet").hidden) return;
    var a = document.activeElement || {}, tag = a.tagName || "", inField = /INPUT|TEXTAREA|SELECT/.test(tag);
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); R.view === "review" ? finish() : next(); return; }
    if (inField) { if (e.key === "Escape") { a.blur(); $("#h-run").focus({ preventScroll: true }); } return; }
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === "ArrowLeft") { e.preventDefault(); back(); return; }
    if (e.key === "ArrowRight") { e.preventDefault(); if (R.view === "item") next(); return; }
    if (e.key === "Enter" && !/BUTTON|A/.test(tag)) { e.preventDefault(); R.view === "review" ? finish() : next(); return; }
    // the digit keys act only while focus is in the question (its heading or its options), never elsewhere on the page (2.1.4)
    if (/^[1-9]$/.test(e.key) && finePointer() && R.view === "item" && ctl && a.closest && a.closest("#runCard") && ctl.pickNth(+e.key - 1)) e.preventDefault();
  });

  // the phone keyboard: where the browser does not resize the page for it (iOS), the sticky bar would sit under it;
  // with a text field focused and the visual viewport under 75 % of the full height, an in-flow Next shows instead
  var fullH = window.innerHeight;
  function kbCheck() {
    var a = document.activeElement, field = a && /INPUT|TEXTAREA/.test(a.tagName) && a.closest && a.closest("#runner");
    var h = window.visualViewport ? window.visualViewport.height : window.innerHeight;
    if (!field) fullH = Math.max(window.innerHeight, h);
    var open = !!field && lastRoute === "run" && h < fullH * 0.75, was = document.body.classList.contains("kb-open");
    document.body.classList.toggle("kb-open", open);
    if (open && !was) { var kb = $("#kbNext"); if (kb) setTimeout(function () { kb.scrollIntoView({ block: "nearest" }); }, 0); }
  }
  if (window.visualViewport) window.visualViewport.addEventListener("resize", kbCheck);
  window.addEventListener("resize", kbCheck);
  window.addEventListener("orientationchange", function () { fullH = 0; setTimeout(kbCheck, 300); });
  document.addEventListener("focusin", kbCheck);
  document.addEventListener("focusout", function () { setTimeout(kbCheck, 50); });

  // ---- outputs -----------------------------------------------------------------------------------
  function emptyProfile(el) { el.innerHTML = '<div class="glass pad"><p>Nothing to show yet. Add <a href="#/birth">birth data</a> or take <a href="#/exams">an exam</a> first.</p></div>'; }
  renders.insights = function () {
    var el = $("#insightList"); busy(el, 6);
    api("GET", "/api/me/insights").then(function (r) {
      idle(el);
      if (r.status === 404) return emptyProfile(el);
      if (!r.ok) { el.textContent = errText(r); return; }
      var d = r.data, html = "";
      Object.keys(d.groups).forEach(function (g) {
        var L = d.groups[g]; if (!L.length) return;
        html += '<h2 style="margin:18px 0 10px">' + esc((d.group_titles || {})[g] || g) + '</h2><div class="grid c2">' + L.map(function (a) {
          return '<div class="glass pad ins-card"><h3>' + esc(a.title) + "</h3><p>" + esc(a.text) + "</p>" +
            (a.timing && (a.timing.text || a.timing.label) ? '<p class="small timing"><b>' + esc(a.timing.label || "") + "</b> " + esc(a.timing.text || "") + "</p>" : "") +
            ((a.actions || []).length ? '<ul class="actions">' + a.actions.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>" : "") +
            ((a.symbols || []).length ? '<div class="row" style="gap:6px">' + a.symbols.map(function (y) { return '<span class="chip info" title="' + esc(y.means || "") + '">' + esc(y.name || y.id) + "</span>"; }).join("") + "</div>" : "") +
            "</div>";
        }).join("") + "</div>";
      });
      if ((d.unlock || []).length) html += '<div class="glass pad" style="margin-top:16px"><h3>What more exams would add</h3><ul class="list">' +
        d.unlock.map(function (u) { return "<li><b>" + esc(u.exam) + '</b><span class="spacer"></span><span class="small dim">' + u.count + " more insight" + (u.count === 1 ? "" : "s") + "</span></li>"; }).join("") + "</ul></div>";
      el.innerHTML = html || '<div class="glass pad"><p>No insights yet: more exams will open some.</p></div>';
    });
  };
  renders.writeup = function () {
    var el = $("#writeup"); busy(el, 8);
    api("GET", "/api/me/writeup").then(function (r) {
      idle(el);
      if (r.status === 404) { el.innerHTML = "<p>Nothing to write up yet.</p>"; return; }
      if (!r.ok) { el.textContent = errText(r); return; }
      el.innerHTML = r.data.sections.map(function (s) {
        return '<section class="wu-section"><h2>' + esc(s.title) + "</h2>" + s.blocks.map(function (b) {
          return b.kind === "li" ? "<ul><li>" + esc(b.text) + "</li></ul>" : "<p>" + esc(b.text) + "</p>";
        }).join("") + "</section>";
      }).join("");
    });
  };
  function fetchDownload(path, name, type) {
    api("GET", path, null, true).then(function (r) { if (r.ok) download(name, r.data, type); else toast("Download failed."); });
  }
  $("#wuMd").addEventListener("click", function () { fetchDownload("/api/me/writeup?format=md", "writeup.md", "text/markdown"); });
  $("#wuHtml").addEventListener("click", function () { fetchDownload("/api/me/writeup?format=html", "writeup.html", "text/html"); });
  $("#btnExport").addEventListener("click", function () { fetchDownload("/api/me/export", "matrixconformity-export.json", "application/json"); });

  // ---- the soul -----------------------------------------------------------------------------------
  // The WebGL renderer on the subject's own scene (/api/me/scene) through Soul.mount; the 2D view
  // where WebGL2 is missing. The sky is real time at the birth place (scene.sky.observer), or where
  // the device is when this site already holds the location permission: it is never asked for.
  var soulScene = null, soulTok = 0, soulPaused = false, soulSkyTimer = 0, observerSource = "birth", channel = "form", armView = "dome";
  if (reducedMq && reducedMq.addEventListener) reducedMq.addEventListener("change", function () { if (soulCtl) soulCtl.setReduced(reducedMotion()); });

  function deviceObserver() {
    if (!navigator.permissions || !navigator.permissions.query || !navigator.geolocation) return Promise.resolve(null);
    return navigator.permissions.query({ name: "geolocation" }).then(function (st) {
      if (st.state !== "granted") return null;
      return new Promise(function (ok) {
        navigator.geolocation.getCurrentPosition(function (pos) { ok({ lat: pos.coords.latitude, lon: pos.coords.longitude }); },
          function () { ok(null); }, { maximumAge: 600000, timeout: 10000 });
      });
    }).catch(function () { return null; });
  }
  function within(p, ms) { return Promise.race([p, new Promise(function (ok) { setTimeout(function () { ok(undefined); }, ms); })]); }

  function g(o, path) { return path.split(".").reduce(function (x, k) { return x == null ? x : x[k]; }, o); }
  function words(s) { return String(s == null ? "" : s).replace(/_/g, " "); }
  function sw(c) { return c ? '<span class="swatch" style="background:' + esc(c) + '"></span> ' : ""; }
  function hop(a, b) { return '<div class="hop"><span><b>' + a + "</b>" + (b ? '<br><span class="dim">' + b + "</span>" : "") + "</span></div>"; }
  function level(v) { return v == null ? "" : v < .3 ? "faint" : v < .5 ? "forming" : v < .7 ? "clearing" : v < .85 ? "clear" : "sharp"; }
  function hexOf(rgb) { return rgb && rgb.length >= 3 ? "#" + rgb.slice(0, 3).map(function (v) { return ("0" + Math.round(Math.max(0, Math.min(1, v)) * 255).toString(16)).slice(-2); }).join("") : null; }
  var SIGNS = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya", "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena"];
  var METAL_LORD = { lead: "Saturn", tin: "Jupiter", iron: "Mars", gold: "the Sun", copper: "Venus", quicksilver: "Mercury", silver: "the Moon" };
  var MODULES = { jyotish: "Jyotish", pas: "PAS", qcae: "QCAE", raadsr: "RAADS-R", soir: "SOI-R", anima_animus: "Anima / Animus", journal: "Journal", borderline: "Borderline" };
  var PHASE = { day: "Day sky", golden: "Golden hour", night: "Night sky" };
  function moonWords(m) {
    if (!m || m.illumination == null) return "";
    var i = m.illumination, wx = m.waxing ? "waxing" : "waning";
    return i < 0.03 ? "new moon" : i > 0.97 ? "full moon" : i < 0.47 ? wx + " crescent" : i <= 0.53 ? (m.waxing ? "first" : "last") + " quarter" : wx + " gibbous";
  }
  function skyPhase() { return soulCtl ? window.Soul.phaseName(soulCtl.timeOfDay()) : ""; }

  // the channels this scene can explain, in words (no scores reach the screen)
  var CHANNELS = [["form", "Texture and form"], ["base", "Base colour"], ["shift", "Colour shift"], ["metal", "Metal sheen"],
    ["sky", "Sky"], ["armillary", "Armillary"], ["clarity", "Clarity"], ["familiar", "Familiar"]];
  function explainHtml(ch, sc) {
    var sky = sc.sky || {}, d = sky.dasha || {}, fam = sc.familiar || {}, cl = sc.clarity || {}, fo = sc.form || {}, mo = sc.motion || {};
    var md = d.md_halo || {}, ad = d.ad_halo || {}, pd = d.pd_halo || {}, asc = g(sky, "frame.asc_lon");
    var lagna = typeof asc === "number" ? SIGNS[Math.floor(((asc % 360) + 360) % 360 / 30)] : null, ph = skyPhase();
    switch (ch) {
      case "form": return "<h3>Texture and form</h3><div class=\"trace\">" +
        (fo.primary ? hop("Figure: " + esc(words(fo.primary)), "the form the soul takes as it emerges") : "") +
        (g(fo, "surface.treatment") ? hop("Surface" + (g(fo, "surface.id") ? ": " + esc(words(fo.surface.id)) : ""), esc(fo.surface.treatment)) : "") +
        (mo.style || mo.figure_gait ? hop("Movement" + (mo.style ? ": " + esc(words(mo.style)) : ""), esc(words(mo.figure_gait || ""))) : "") +
        (cl.form_resolution != null ? hop("Form resolution: " + level(cl.form_resolution), "how far a form condenses out of the blob at this clarity") : "") + "</div>";
      case "base": return "<h3>Base colour</h3><div class=\"trace\">" +
        hop(sw(g(sky, "light.key.colour")) + "Key light" + (md.lord ? ": " + esc(md.lord) + " mahadasha" : ""), "the running mahadasha lord's lustre, from its natal place") +
        hop(sw(g(sky, "light.rim.colour")) + "Rim light" + (lagna ? ": lagna " + lagna : ""), "the lagna's colour: the dawn behind the soul") +
        (g(sky, "light.accent.colour") ? hop(sw(sky.light.accent.colour) + "Accent: the Moon", "the light of the birth star's lord") : "") + "</div>";
      case "shift": return "<h3>Colour shift</h3><div class=\"trace\">" +
        (ad.lord ? hop(sw(ad.colour) + "Antardasha " + esc(ad.lord), "the middle halo") : "") +
        (pd.lord ? hop(sw(pd.colour) + "Pratyantardasha " + esc(pd.lord), pd.lord === md.lord ? "shares its lord with the mahadasha, so it merges into the key light" : "the small halo") : "") +
        (d.ad_next_lord ? hop("Next antardasha: " + esc(d.ad_next_lord), "its halo crossfades in as the period ends") : "") +
        (d.pd_next_lord ? hop("Next pratyantardasha: " + esc(d.pd_next_lord), "its halo crossfades in as the period ends") : "") + "</div>";
      case "metal":
        var wts = sc.metal && sc.metal.weight || {}, top = Object.keys(wts).sort(function (a, b) { return wts[b] - wts[a]; }).slice(0, 2);
        return "<h3>Metal sheen</h3><div class=\"trace\">" + top.map(function (m) {
          return hop(sw(hexOf(g(sc, "metal.f0." + m))) + esc(m.charAt(0).toUpperCase() + m.slice(1)) + (METAL_LORD[m] ? ", from " + METAL_LORD[m] : ""), "a running lord's metal");
        }).join("") + (cl.sheen_sharpness != null ? hop("Sheen: " + level(cl.sheen_sharpness), "the metal sharpens with clarity") : "") + "</div>";
      case "sky": return "<h3>Sky</h3><div class=\"trace\">" +
        hop("Time of day" + (ph ? ": " + PHASE[ph].toLowerCase() : ""), "the real Sun over " + (observerSource === "device" ? "where you are" : "your birth place") + ", now: cobalt by day, a big red sun in an amber sky at sunrise and sunset, slate teal at night") +
        hop("The armillary", "your own birth sky as the dome of the firmament overhead: see Armillary") +
        hop("The Moon", "at its real place and phase, now") + hop("The Eye-moon", "a vast pale moon engraved with sweeping bands and an eye, washed into the day sky") +
        (lagna ? hop("Lagna " + lagna, "its dawn on the horizon behind the soul") : "") +
        (sky.moon ? hop("At your birth: " + moonWords(sky.moon), "the Moon's phase when you were born") : "") +
        (sky.day_birth != null ? hop(sky.day_birth ? "A day birth" : "A night birth", "") : "") +
        (g(sky, "saturn.ghost.visible") ? hop("Saturn's ghost ring", "on the horizon behind the soul: Sade Sati") : "") + "</div>";
      case "armillary":
        var arm = sc.armillary, colour = ph === "day" ? "#b3261e" : "#e8b44a";
        var parts = arm && arm.groups ? (Array.isArray(arm.groups) ? arm.groups.map(function (x) { return words(x.name); }) : Object.keys(arm.groups).map(words)) : ["horizon", "meridian", "equator", "ecliptic"];
        return "<h3>Armillary</h3><div class=\"trace\">" +
          hop(sw(colour) + "Your own birth sky", "from Astrolog, drawn as the dome of the firmament overhead, fading into the haze toward the horizon; the Armillary button shows the whole sphere") +
          hop("Rings red by day, gold by night", "the zodiac and planet glyphs are in Astrolog's colours") +
          hop("Built from your birth data", (arm ? "the chart sphere computed for you: " : "the sky frame of your chart: ") + esc(parts.join(", ")) + (arm && arm.objects && arm.objects.length ? ", and the planets at their places" : "")) +
          hop("It turns with the real sky", "once a sidereal day, about the celestial pole") +
          hop("The Eye-moon", "hanging low beside the dome: a vast pale moon engraved with sweeping bands and an eye, washed into the day sky") + "</div>";
      case "clarity": return "<h3>Clarity: " + esc(words(cl.emergence_name || (soulCtl && soulCtl.stage()) || "")) + "</h3>" +
        '<p class="small muted">Every module adds to how far the soul has emerged; the better measured a module, the more it adds.</p><div class="trace">' +
        Object.keys(MODULES).map(function (m) { return hop(MODULES[m], cl.gate && cl.gate[m] === false ? "not measured yet" : level(cl[m])); }).join("") + "</div>";
      case "familiar": return "<h3>Familiar" + (fam.species ? ": " + esc(words(fam.species)) : "") + "</h3><div class=\"trace\">" +
        (fam.present === false ? hop("Not present yet", "") : "") +
        (fam.figure && fam.figure !== "none" ? hop("Figure: " + esc(words(fam.figure)), fam.sex && fam.sex !== "none" ? esc(fam.sex) : "") : "") +
        (fam.coat ? hop(sw(fam.colour) + "Coat: " + esc(words(fam.coat)), "") : "") +
        (fam.behaviour ? hop("Behaviour: " + esc(words(fam.behaviour)), fam.gaze ? "gaze on the " + esc(words(fam.gaze)) : "") : "") +
        (fam.face && fam.face !== "unknown" ? hop("Face: " + esc(words(fam.face)), "") : "") + "</div>";
    }
    return "";
  }
  function explain(ch) {
    channel = ch;
    $$("#channelList button").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-ch") === ch); });
    $("#explainBody").innerHTML = soulScene ? explainHtml(ch, soulScene) : "";
  }

  function showStage() {
    if (!soulCtl) return;
    var e = soulCtl.emergence(), st = Math.max(0, Math.min(5, Math.floor(e))), name = window.Soul.STAGES[st].name;
    $("#soulStage").textContent = words(name); $("#soulStage").hidden = false;
    $("#fidStage").textContent = words(name);
    $("#stages").innerHTML = window.Soul.STAGES.map(function (s, i) {
      var x = i === st ? Math.max(6, Math.min(94, (e - i) * 100)) : 50;
      return '<li class="' + (i < st ? "on" : i === st ? "on here" : "") + '" style="--x:' + x + '%"' + (i === st ? ' aria-current="step"' : "") + ">" + words(s.name) + "</li>";
    }).join("");
    $("#stageText").textContent = window.Soul.STAGE_TEXT[name] || "";
    showWords();
  }
  function showSky() {
    var ph = skyPhase();
    $("#hudSky").textContent = PHASE[ph] || ""; $("#hudSky").hidden = !ph;
    $("#hudSky").title = "The sky follows the real time of day over " + (observerSource === "device" ? "where you are" : "your birth place");
    if (channel === "sky" || channel === "armillary") explain(channel);
    showWords();
  }
  // "In words": the facts the HUD chips show (two of them are hidden on a phone), as a description list
  function showWords() {
    if (!soulScene) return;
    var sc = soulScene, d = g(sc, "sky.dasha") || {}, fam = sc.familiar || {}, ph = skyPhase();
    var lords = [g(d, "md_halo.lord"), g(d, "ad_halo.lord"), g(d, "pd_halo.lord")].filter(Boolean);
    var rows = [["As of", sc.as_of], ["Stage", soulCtl ? words(window.Soul.STAGES[Math.max(0, Math.min(5, Math.floor(soulCtl.emergence())))].name) : ""],
      ["Sky", ph ? PHASE[ph] + " over " + (observerSource === "device" ? "where you are" : "your birth place") : ""],
      ["Running periods", lords.length ? lords.join(", then ") : ""], ["Familiar", fam.species && fam.present !== false ? words(fam.species) : ""],
      ["At your birth", sc.sky && sc.sky.moon ? moonWords(sc.sky.moon) : ""]];
    $("#wordsKv").innerHTML = rows.filter(function (r) { return r[1]; }).map(function (r) { return "<dt>" + esc(r[0]) + "</dt><dd>" + esc(r[1]) + "</dd>"; }).join("");
    $("#inWords").classList.remove("live-hidden");
  }
  function showHud(sc) {
    var d = g(sc, "sky.dasha") || {}, lords = [g(d, "md_halo.lord"), g(d, "ad_halo.lord"), g(d, "pd_halo.lord")].filter(Boolean);
    $("#hudDate").textContent = sc.as_of || ""; $("#hudDate").hidden = !sc.as_of;
    $("#hudDasha").textContent = lords.join("–"); $("#hudDasha").hidden = !lords.length;
    var fam = sc.familiar || {};
    $("#hudFamiliar").textContent = fam.species && fam.present !== false ? "Familiar: " + words(fam.species) : ""; $("#hudFamiliar").hidden = !(fam.species && fam.present !== false);
  }
  // the Tree of Life: the soul's rise, its spheres and their sheet (js/live/tree-sheet.js)
  var tree = window.TreeSheet.create({ api: api, esc: esc, soul: function () { return soulCtl; } });
  function onTree(s) {
    if (s === "rising" || s === "open") { closeExplainSheet(); if (armView === "full") { armView = "dome"; if (soulCtl) soulCtl.setView(armView); showArmView(); } }
    tree.state(s);
  }
  function showScene(sc) {
    soulScene = sc; tree.scene(sc); showHud(sc); showStage(); showSky();
    $("#emergence").classList.remove("live-hidden"); $("#explain").classList.remove("live-hidden");
    $("#channelList").innerHTML = CHANNELS.map(function (c) { return '<button type="button" data-ch="' + c[0] + '" aria-pressed="false">' + c[1] + "</button>"; }).join("");
    $$("#channelList button").forEach(function (b) { b.addEventListener("click", function () { explain(b.getAttribute("data-ch")); }); });
    explain(channel);
  }
  function disposeSoul() {
    closeExplainSheet(); tree.close(); tree.state("idle");
    soulTok++; clearInterval(soulSkyTimer);
    if (soulCtl) { soulCtl.dispose(); soulCtl = null; }
    showArmView();
  }
  // the Armillary toggle: the dome overhead (default) or the whole sphere
  function showArmView() {
    var b = $("#soulArmillary"), full = armView === "full", next = full ? "Back to the dome overhead" : "See the whole sphere";
    b.disabled = !soulCtl;
    b.setAttribute("aria-pressed", String(full)); b.title = next;  // the name stays "Armillary: whole sphere"; pressed says which
  }
  $("#soulArmillary").addEventListener("click", function () {
    if (!soulCtl) return;
    armView = armView === "full" ? "dome" : "full"; soulCtl.setView(armView); showArmView();
  });

  renders.soul = function () {
    var tok = ++soulTok;
    $("#soulMsg").textContent = soulCtl ? "" : "Resolving your scene…";
    var obsP = deviceObserver();
    api("GET", "/api/me/scene").then(function (r) {
      if (tok !== soulTok) return;
      if (r.status === 404) { $("#soulMsg").textContent = "Nothing to show yet: add birth data or take an exam first."; return; }
      if (!r.ok) { $("#soulMsg").textContent = errText(r); return; }
      if (soulCtl) { soulCtl.setScene(r.data); $("#soulMsg").textContent = ""; showScene(r.data); return; }
      // a device place that arrives quickly is used from the first frame; a later one is applied when it comes
      within(obsP, 1500).then(function (obs) {
        if (tok !== soulTok) return;
        var opts = { reduced: reducedMotion(), paused: soulPaused, view: armView, onTree: onTree };
        if (obs) { opts.observer = obs; observerSource = "device"; }
        return window.Soul.mount($("#liveSoul"), r.data, opts).then(function (ctl) {
          if (tok !== soulTok) { ctl.dispose(); return; }
          soulCtl = ctl; $("#soulMsg").textContent = "";
          showScene(r.data); showArmView();
          soulSkyTimer = setInterval(showSky, 30000);
          if (obs === undefined) obsP.then(function (late) {
            if (late && soulCtl === ctl) { observerSource = "device"; ctl.setObserver(late); showSky(); }
          });
        });
      }).catch(function (e) { $("#soulMsg").textContent = "The soul could not be drawn here (" + (e && e.message || e) + ")."; });
    });
  };
  // tap to explain: listened on the tank, so it holds if the 2D view replaces the canvas
  $("#tank").addEventListener("click", function (e) {
    if (!soulCtl || !soulScene || e.target.closest("button")) return;
    var tap = soulCtl.tap(e.clientX, e.clientY), reg = tap.region, r = $("#tank").getBoundingClientRect(), pr = $("#probe");
    pr.style.left = (e.clientX - r.left) + "px"; pr.style.top = (e.clientY - r.top) + "px"; pr.style.display = "block";
    setTimeout(function () { pr.style.display = "none"; }, 1200);
    if (tree.tapped(reg) || tap.state !== "idle") return;   // it opened a reading, or the soul rose or returned
    if (reg === "moon" || reg === "eye_moon") reg = "sky";
    if (!CHANNELS.some(function (c) { return c[0] === reg; })) return;
    explain(reg);
    if (mq("(max-width: 599px)")) openExplainSheet();  // a phone: a sheet over the lower third of the tank, the page stays where it is
    else if (window.innerWidth < 1180) $("#explain").scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "start" });
  });
  function openExplainSheet() { var x = $("#explain"); x.classList.add("as-sheet"); }
  function closeExplainSheet() { $("#explain").classList.remove("as-sheet"); }
  $("#explainClose").addEventListener("click", function () { closeExplainSheet(); $("#soulPause").focus({ preventScroll: true }); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && $("#explain").classList.contains("as-sheet")) closeExplainSheet(); });
  window.addEventListener("resize", function () { if (!mq("(max-width: 599px)")) closeExplainSheet(); });
  $("#soulPause").addEventListener("click", function () {
    soulPaused = !soulPaused;
    if (soulCtl) { if (soulPaused) soulCtl.pause(); else soulCtl.play(); }
    this.setAttribute("aria-pressed", String(soulPaused));  // the name stays "Pause animation"; pressed says it is paused
  });
  function soulFile(ext) { return "soul-" + ((soulScene && soulScene.as_of) || new Date().toISOString().slice(0, 10)) + ext; }
  $("#btnStill").addEventListener("click", function () {
    if (!soulCtl) return;
    soulCtl.still().then(function (url) {
      var a = document.createElement("a"); a.href = url; a.download = soulFile(".png"); document.body.appendChild(a); a.click(); a.remove();
      toast("Still image saved.");
    });
  });
  $("#btnLoop").addEventListener("click", function () {
    var c = soulCtl && soulCtl.canvas;
    if (!c || !c.captureStream || typeof MediaRecorder === "undefined") { toast("Loop export needs a browser with canvas recording."); return; }
    var rec = new MediaRecorder(c.captureStream(30), { mimeType: MediaRecorder.isTypeSupported("video/webm") ? "video/webm" : "" }), chunks = [];
    rec.ondataavailable = function (e) { chunks.push(e.data); };
    rec.onstop = function () { download(soulFile("-loop.webm"), new Blob(chunks, { type: "video/webm" }), "video/webm"); toast("Loop saved."); };
    rec.start(); toast("Recording a 4-second loop…"); setTimeout(function () { rec.stop(); }, 4000);
  });

  renders.profile = function () {
    api("GET", "/api/me/profile").then(function (r) {
      var mods = (r.data && r.data.modules) || {}, names = Object.keys(mods).sort();
      $("#profileList").innerHTML = names.length ? names.map(function (m) {
        var o = mods[m];
        return "<li><b>" + esc(m) + '</b><span class="spacer"></span><span class="small dim">' + esc((o.observed_at || "").slice(0, 10)) +
          (o.takes > 1 ? " · " + o.takes + " takes" : "") + "</span></li>";
      }).join("") : "<li>Nothing stored yet.</li>";
    });
  };

  // ---- start -------------------------------------------------------------------------------------
  var m = /[#&]token=([^&]+)/.exec(location.hash);
  me = loadJSON(ME_KEY, null);  // the last account known here: keys the outbox and the open session when offline
  if (m) {
    token = decodeURIComponent(m[1]); store(TOKEN_KEY, token);
    var back = load(RETURN_KEY); store(RETURN_KEY, null);
    history.replaceState(null, "", location.pathname + location.search + (back || "#/home"));
  } else token = load(TOKEN_KEY);
  showWho();
  if (token) {
    req("GET", "/api/me", null, { timeout: 10000 }).then(function (r) {
      if (r.ok) setMe(r.data);
      else if (r.status === 401) { token = null; store(TOKEN_KEY, null); showWho(); if (location.hash.length > 2) store(RETURN_KEY, location.hash); }
      route(); flushAll();
    });
  } else route();
})();
