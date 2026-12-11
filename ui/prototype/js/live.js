/* MatrixConformity prototype, live mode: drives the exam runner API (server/, docs/modules/server.md)
   from the same origin. Plain JS, no build step. The demo (index.html, js/app.js) is untouched.
   Screens get words only: no score reaches this page except inside the JSON export download. */
(function () {
  "use strict";
  var API = (window.MC_API_BASE || "").replace(/\/$/, "");
  var TOKEN_KEY = "mc-live-token", SESSION_KEY = "mc-live-session";
  var token = null, me = null, soulCtl = null, placePick = null, foldPick = null;

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function store(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { /* private mode */ } }
  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  var toastTimer;
  function toast(msg) { var t = $("#toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(toastTimer); toastTimer = setTimeout(function () { t.classList.remove("show"); }, 2800); }
  function download(name, data, type) {
    var url = URL.createObjectURL(new Blob([data], { type: type || "application/octet-stream" }));
    var a = document.createElement("a"); a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  }

  // ---- API ---------------------------------------------------------------------------------------
  function api(method, path, body, raw) {
    var h = { "Content-Type": "application/json" };
    if (token) h.Authorization = "Bearer " + token;
    return fetch(API + path, { method: method, headers: h, body: body == null ? undefined : JSON.stringify(body) })
      .then(function (r) {
        return (raw ? r.text() : r.text().then(function (t) { try { return JSON.parse(t); } catch (e) { return { error: t }; } }))
          .then(function (data) {
            if (r.status === 401 && path.indexOf("/api/auth/") !== 0) { signOut(true); }
            return { status: r.status, data: data, ok: r.ok };
          });
      });
  }
  function errText(res) { return (res.data && res.data.error) || ("request failed (" + res.status + ")"); }

  // ---- routing -----------------------------------------------------------------------------------
  var renders = {};
  function route() {
    var name = (location.hash.replace(/^#\/?/, "").split("/")[0]) || (token ? "home" : "signin");
    if (name === "home") name = me && !me.birth_data ? "birth" : "exams";
    if (!token && name !== "signin") name = "signin";
    $$(".screen").forEach(function (s) { s.classList.toggle("active", s.getAttribute("data-route") === name); });
    $$(".navlink").forEach(function (a) { a.setAttribute("aria-current", a.getAttribute("href") === "#/" + name ? "page" : "false"); });
    if (name !== "soul" && soulCtl) { soulCtl.dispose(); soulCtl = null; }
    if (renders[name]) renders[name]();
  }
  window.addEventListener("hashchange", route);
  function go(name) { if (location.hash === "#/" + name) route(); else location.hash = "#/" + name; }

  // ---- sign-in -----------------------------------------------------------------------------------
  function signedIn(out) {
    token = out.token; store(TOKEN_KEY, token); me = out.account;
    showWho(); go("home");
  }
  function showWho() {
    $("#who").textContent = me ? (me.email || ((me.providers || []).indexOf("guest") >= 0 ? "Guest" : me.subject_id)) : "";
    $("#btnSignOut").classList.toggle("live-hidden", !token);
  }
  function signOut(expired) {
    if (token && !expired) api("POST", "/api/auth/logout");
    token = null; me = null; store(TOKEN_KEY, null); store(SESSION_KEY, null); showWho();
    if (expired) toast("Your sign-in has ended. Please sign in again.");
    go("signin");
  }
  $("#btnSignOut").addEventListener("click", function () { signOut(false); });

  renders.signin = function () {
    $("#signinErr").textContent = "";
    api("GET", "/api/auth/providers").then(function (res) {
      var ps = (res.data && res.data.providers) || [], html = "";
      ps.forEach(function (p) {
        if (p.id === "google" || p.id === "apple") html += '<button class="btn ' + (p.id === "google" ? "aqua" : "pearl") + '" type="button" data-p="' + p.id + '">Continue with ' + esc(p.name) + "</button>";
      });
      $("#providerList").innerHTML = html;
      $("#guestBox").classList.toggle("live-hidden", !ps.some(function (p) { return p.id === "guest"; }));
      $("#ownerForm").classList.toggle("live-hidden", !ps.some(function (p) { return p.id === "owner"; }));
      $("#devForm").classList.toggle("live-hidden", !ps.some(function (p) { return p.id === "dev"; }));
      $$("#providerList [data-p]").forEach(function (b) {
        b.addEventListener("click", function () {
          api("POST", "/api/auth/" + b.getAttribute("data-p") + "/start", {}).then(function (r) {
            if (r.ok) location.href = r.data.authorization_url; else $("#signinErr").textContent = errText(r);
          });
        });
      });
    });
  };
  $("#ownerForm").addEventListener("submit", function () {
    var p = $("#ownerPass").value; $("#ownerPass").value = "";
    api("POST", "/api/auth/owner", { passphrase: p }).then(function (r) {
      if (r.ok) signedIn(r.data); else $("#signinErr").textContent = r.status === 429 ? "Too many attempts. Wait a while, then try again." : errText(r);
    });
  });
  $("#guestGo").addEventListener("click", function () {
    api("POST", "/api/auth/guest", {}).then(function (r) {
      if (r.ok) signedIn(r.data); else $("#signinErr").textContent = errText(r);
    });
  });
  $("#devForm").addEventListener("submit", function () {
    api("POST", "/api/auth/dev", { subject: $("#devSubject").value.trim() || "tester" }).then(function (r) {
      if (r.ok) signedIn(r.data); else $("#signinErr").textContent = errText(r);
    });
  });

  // ---- birth data --------------------------------------------------------------------------------
  var CHART_LEVEL = { date: "date only", date_place: "date and place", full: "date, time and place" };
  function chartLabel(b) {  // the PUT response: charts ["jyotish", "babylonian"] computed, leading first;
    // chart the leading one, or "not run: …" | "failed: …" when none was computed
    var charts = b.charts || (b.chart === "jyotish" || b.chart === "babylonian" ? [b.chart] : []);
    if (!charts.length) return b.chart || b.jyotish;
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
    if (b.chart && charts.indexOf("jyotish") < 0) rows.push(["Jyotish", b.jyotish]);
    if (b.babylonian && b.babylonian !== "computed" && charts.length) rows.push(["Babylonian", b.babylonian]);
    if (b.shifted_time) rows.push(["Read as", b.shifted_time]);
    $("#birthKv").innerHTML = rows.filter(function (r) { return r[1] != null && r[1] !== ""; })
      .map(function (r) { return "<dt>" + esc(r[0]) + "</dt><dd>" + esc(r[1]) + "</dd>"; }).join("");
  }
  renders.birth = function () {
    $("#birthErr").textContent = "";
    if (me && !me.birth_data) return;
    api("GET", "/api/me/birth").then(function (r) {
      if (!r.ok) return;
      var b = r.data; birthKv(b);
      $("#bDate").value = b.date || ""; $("#bTime").value = b.time || ""; $("#bNoTime").checked = !b.time;
      if (b.time_uncertainty_min != null) $("#bUnc").value = String(b.time_uncertainty_min);
      $("#bPlace").value = b.place_name || ""; $("#bNoPlace").checked = b.lat == null && !b.place_name;
      placePick = b.geonameid ? { geonameid: b.geonameid } : (b.lat != null ? { lat: b.lat, lon: b.lon, name: b.place_name } : null);
    });
  };
  var geoTimer;
  $("#bPlace").addEventListener("input", function () {
    placePick = null; foldPick = null; $("#bFold").innerHTML = "";
    clearTimeout(geoTimer);
    var q = this.value.trim();
    if (q.length < 2) { $("#bCands").innerHTML = ""; return; }
    geoTimer = setTimeout(function () {
      api("GET", "/api/geocode?limit=8&q=" + encodeURIComponent(q)).then(function (r) {
        if (!r.ok) { $("#bCands").innerHTML = '<p class="small err">' + esc(errText(r)) + "</p>"; return; }
        var list = r.data.results || [];
        $("#bCands").innerHTML = list.length ? list.map(function (c, i) {
          return '<button class="opt cand" type="button" role="option" aria-checked="false" data-i="' + i + '"><span>' + esc(c.name) + "<small>" + esc(c.tz || "") + "</small></span></button>";
        }).join("") : '<p class="small muted">No place found.</p>';
        $$("#bCands [data-i]").forEach(function (b) {
          b.addEventListener("click", function () {
            var c = list[+b.getAttribute("data-i")];
            placePick = c.geonameid != null ? { geonameid: c.geonameid } : { query: c.name };  // a vendor geocoder's hit: looked up again by its full name
            $("#bPlace").value = c.name; $("#bCands").innerHTML = "";
            $("#bPlaceHint").textContent = "Chosen: " + c.name + (c.tz ? " (" + c.tz + ")" : "");
          });
        });
      });
    }, 250);
  });
  $("#birthForm").addEventListener("submit", function () {
    var noTime = $("#bNoTime").checked, placeText = $("#bPlace").value.trim(), body = {
      date: $("#bDate").value, time: noTime || !$("#bTime").value ? null : $("#bTime").value,
      // the place is optional: without it (or without the time) the server computes the Babylonian reading
      place: $("#bNoPlace").checked ? null : (placePick || (placeText ? { query: placeText } : null))
    };
    if (body.time) body.time_uncertainty_min = +$("#bUnc").value;
    if (foldPick != null) body.fold = foldPick;
    $("#birthErr").textContent = ""; $("#bSave").setAttribute("aria-disabled", "true");
    api("PUT", "/api/me/birth", body).then(function (r) {
      $("#bSave").removeAttribute("aria-disabled");
      if (r.status === 409 && r.data.reason === "ambiguous_local_time") {
        $("#bFold").innerHTML = "<p>The clocks went back that night, so " + esc(body.time) + " happened twice. Which one?</p>" +
          r.data.candidates.map(function (c) { return '<button class="btn pearl small" type="button" data-f="' + c.fold + '">' + (c.fold === 0 ? "The first (UTC" : "The second (UTC") + esc(c.utc_offset) + ")</button>"; }).join(" ");
        $$("#bFold [data-f]").forEach(function (b) { b.addEventListener("click", function () { foldPick = +b.getAttribute("data-f"); $("#bFold").innerHTML = ""; $("#birthForm").requestSubmit(); }); });
        return;
      }
      if (!r.ok) { $("#birthErr").textContent = errText(r); return; }
      foldPick = null; birthKv(r.data); if (me) me.birth_data = true;
      toast("Birth data saved. Chart: " + chartLabel(r.data) + ".");
    });
  });

  // ---- exams -------------------------------------------------------------------------------------
  renders.exams = function () {
    $("#examErr").textContent = "";
    $("#examResume").classList.toggle("live-hidden", !load(SESSION_KEY));
    api("GET", "/api/exams").then(function (r) {
      if (!r.ok) { $("#examErr").textContent = errText(r); return; }
      $("#examList").innerHTML = r.data.exams.map(function (x) {
        return '<label class="exam-pick"><input type="checkbox" value="' + esc(x.id) + '"><span><b>' + esc(x.short_title || x.title) + "</b>" +
          '<br><span class="small dim">' + esc(x.title) + " · " + x.items + " questions" + (x.status === "adopted" ? "" : " · " + esc(x.status)) + "</span></span></label>";
      }).join("");
    });
  };
  $("#examStart").addEventListener("click", function () {
    var ids = $$("#examList input:checked").map(function (i) { return i.value; });
    if (!ids.length) { $("#examErr").textContent = "Choose at least one exam."; return; }
    api("POST", "/api/exam-sessions", { exams: ids }).then(function (r) {
      if (!r.ok) { $("#examErr").textContent = errText(r); return; }
      store(SESSION_KEY, r.data.session_id); go("run");
    });
  });
  $("#examResume").addEventListener("click", function () { go("run"); });

  // ---- the runner --------------------------------------------------------------------------------
  function sid() { return load(SESSION_KEY); }
  renders.run = function () {
    var s = sid();
    if (!s) { $("#runner").innerHTML = '<div class="glass pad"><h1 id="h-run">No exam open</h1><p><a href="#/exams">Choose exams</a> to begin.</p></div>'; return; }
    api("GET", "/api/exam-sessions/" + s).then(function (r) {
      if (!r.ok) { store(SESSION_KEY, null); renders.run(); return; }
      if (r.data.status !== "open") return showFollowUps(r.data);
      api("GET", "/api/exam-sessions/" + s + "/next").then(function (n) { showQuestion(n.data); });
    });
  };

  function optionButtons(q, cur) {
    var opts = q.response.options || [];
    return '<div class="options" role="radiogroup" aria-label="Your answer" style="grid-template-columns:repeat(auto-fit,minmax(' + (opts.length > 6 ? 120 : 200) + 'px,1fr))">' +
      opts.map(function (o, i) {
        return '<button class="opt" type="button" role="radio" aria-checked="' + (cur != null && String(cur) === String(o.value)) + '" data-v="' + esc(JSON.stringify(o.value)) + '">' +
          (opts.length <= 9 ? '<span class="key" aria-hidden="true">' + (i + 1) + "</span>" : "") + "<span>" + esc(o.label != null ? o.label : o.value) + "</span></button>";
      }).join("") + "</div>";
  }
  function inputFor(q) {
    var t = q.response.type, r = q.response;
    if (t === "integer" || t === "number" || t === "unanchored")
      return '<input class="input" id="ans" type="number"' + (r.min != null ? ' min="' + r.min + '"' : "") + (r.max != null ? ' max="' + r.max + '"' : "") + (t === "integer" ? ' step="1"' : ' step="any"') + ">";
    if (t === "date") return '<input class="input" id="ans" type="date">';
    if (t === "time") return '<input class="input" id="ans" type="time">';
    return '<textarea class="input" id="ans" maxlength="4000" rows="3"></textarea>';
  }
  function showQuestion(n) {
    if (n.done) {
      $("#runner").innerHTML = '<div class="glass pad"><h1 id="h-run">All questions answered</h1><p>Finish to score this session into your profile.</p>' +
        '<button class="btn leaf" type="button" id="finish">Finish</button> <span class="small muted" id="finishMsg"></span></div>';
      $("#finish").addEventListener("click", finish);
      return;
    }
    var q = n.question, chosen = q.prefill != null ? q.prefill : null, partB = null;
    $("#runner").innerHTML = '<div class="glass pad" style="padding:clamp(20px,4vw,40px)">' +
      '<div class="row between"><span class="caption">' + esc(q.exam_title) + (q.block_title ? " · " + esc(q.block_title) : "") + "</span>" +
      '<span class="small dim">' + n.remaining + " to go</span></div>" +
      (q.instructions ? '<p class="small dim" style="margin:14px 0 0">' + esc(q.instructions) + "</p>" : "") +
      '<h1 class="stem" id="h-run">' + esc(q.text) + "</h1>" +
      (q.response.options ? optionButtons(q, chosen) : '<div class="field">' + inputFor(q) + "</div>") +
      (q.response.allow_unknown ? '<button class="btn ghost small" type="button" id="unknown">I don\'t know</button>' : "") +
      (q.part_b ? '<div class="field" id="partB" style="margin-top:18px"><span class="label">' + esc(q.part_b.text || q.part_b.label || "Was this also true before you were 16?") + "</span>" +
        '<div class="options" style="grid-template-columns:repeat(auto-fit,minmax(120px,1fr))">' + ((q.part_b.options && q.part_b.options.length ? q.part_b.options : ["Yes", "No"])
          .map(function (o) { return typeof o === "object" ? o : { value: o, label: o }; })
          .map(function (o) { return '<button class="opt" type="button" role="radio" aria-checked="false" data-b="' + esc(JSON.stringify(o.value)) + '"><span>' + esc(o.label || o.value) + "</span></button>"; }).join("")) + "</div></div>" : "") +
      '<div class="row between" style="margin-top:26px"><button class="btn ghost" type="button" id="skip">Skip</button>' +
      '<button class="btn aqua" type="button" id="next">Next</button></div>' +
      '<p class="small err" id="runErr" role="alert"></p></div>';
    $$("#runner [data-v]").forEach(function (b) {
      b.addEventListener("click", function () {
        chosen = JSON.parse(b.getAttribute("data-v"));
        $$("#runner [data-v]").forEach(function (x) { x.setAttribute("aria-checked", x === b); });
        if (!q.part_b) submit();
      });
    });
    $$("#runner [data-b]").forEach(function (b) {
      b.addEventListener("click", function () { partB = JSON.parse(b.getAttribute("data-b")); $$("#runner [data-b]").forEach(function (x) { x.setAttribute("aria-checked", x === b); }); });
    });
    var unk = $("#unknown"); if (unk) unk.addEventListener("click", function () { chosen = "unknown"; submit(); });
    $("#skip").addEventListener("click", function () { send({ exam: q.exam, item: q.item, skip: true }); });
    $("#next").addEventListener("click", submit);
    var inp = $("#ans"); if (inp) { inp.focus(); inp.addEventListener("keydown", function (e) { if (e.key === "Enter" && inp.tagName !== "TEXTAREA") submit(); }); }
    function submit() {
      var v = chosen;
      if (inp && chosen !== "unknown") {
        v = inp.value.trim();
        if (v === "") { $("#runErr").textContent = "Give an answer, or skip."; return; }
        if (inp.type === "number") v = +v;
      }
      if (v == null) { $("#runErr").textContent = "Choose an answer, or skip."; return; }
      var body = { exam: q.exam, item: q.item, answer: v };
      if (q.part_b && partB != null) body[q.part_b.key || "before_16"] = partB;
      send(body);
    }
    function send(body) {
      api("POST", "/api/exam-sessions/" + sid() + "/answers", body).then(function (r) {
        if (!r.ok) { $("#runErr").textContent = errText(r); return; }
        showQuestion(r.data);
      });
    }
  }
  function finish() {
    $("#finish").setAttribute("aria-disabled", "true"); $("#finishMsg").textContent = "Scoring…";
    api("POST", "/api/exam-sessions/" + sid() + "/finish").then(function (r) {
      if (!r.ok) { $("#finishMsg").textContent = errText(r); return; }
      showFollowUps(r.data);
    });
  }
  function showFollowUps(st) {
    var fu = st.follow_ups || [];
    var notScored = Object.keys(st.not_scored || {});
    $("#runner").innerHTML = '<div class="glass pad"><h1 id="h-run">Session finished</h1>' +
      (notScored.length ? '<p class="small muted">Not scored this time: ' + esc(notScored.join(", ")) + ".</p>" : "") +
      (fu.length ? "<p>Some of your answers point different ways. Both answers are kept as given; if you like, say in a few words how they fit together.</p>" +
        fu.map(function (f) {
          return '<div class="diverge" style="margin-top:14px"><b>' + esc(f.text) + "</b>" +
            '<div class="field" style="margin:8px 0 0"><textarea class="input" maxlength="2000" rows="2" data-fu="' + esc(f.id) + '">' + esc(f.explanation || "") + "</textarea></div>" +
            '<button class="btn pearl small" type="button" data-save="' + esc(f.id) + '">' + (f.explanation ? "Saved" : "Save") + "</button></div>";
        }).join("") : "") +
      '<div class="row" style="margin-top:20px"><a class="btn leaf" href="#/insights">See insights</a><a class="btn pearl" href="#/writeup">Read the write-up</a>' +
      '<a class="btn pearl" href="#/soul">See the soul</a><button class="btn ghost" type="button" id="newSession">Take more exams</button></div></div>';
    $$("#runner [data-save]").forEach(function (b) {
      b.addEventListener("click", function () {
        var id = b.getAttribute("data-save"), text = $('#runner [data-fu="' + id + '"]').value.trim();
        if (!text) return;
        api("POST", "/api/exam-sessions/" + sid() + "/explanations", { id: id, text: text }).then(function (r) {
          if (r.ok) { b.textContent = "Saved"; toast("Saved."); } else toast(errText(r));
        });
      });
    });
    $("#newSession").addEventListener("click", function () { store(SESSION_KEY, null); go("exams"); });
  }

  // number keys choose an answer in the runner (not while typing)
  document.addEventListener("keydown", function (e) {
    if (!/^[1-9]$/.test(e.key) || e.ctrlKey || e.metaKey || e.altKey) return;
    if (/INPUT|TEXTAREA|SELECT/.test((document.activeElement || {}).tagName || "")) return;
    var b = $$('section[data-route="run"].active #runner [data-v]')[+e.key - 1];
    if (b) { e.preventDefault(); b.click(); }
  });

  // ---- outputs -----------------------------------------------------------------------------------
  function emptyProfile(el) { el.innerHTML = '<div class="glass pad"><p>Nothing to show yet. Add <a href="#/birth">birth data</a> or take <a href="#/exams">an exam</a> first.</p></div>'; }
  renders.insights = function () {
    var el = $("#insightList"); el.innerHTML = '<p class="small muted">Loading…</p>';
    api("GET", "/api/me/insights").then(function (r) {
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
    var el = $("#writeup"); el.innerHTML = '<p class="small muted">Loading…</p>';
    api("GET", "/api/me/writeup").then(function (r) {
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

  renders.soul = function () {
    $("#soulMsg").textContent = "Resolving your scene…";
    api("GET", "/api/me/scene").then(function (r) {
      if (r.status === 404) { $("#soulMsg").textContent = "Nothing to show yet: add birth data or take an exam first."; return; }
      if (!r.ok) { $("#soulMsg").textContent = errText(r); return; }
      if (soulCtl) { soulCtl.setScene(r.data); $("#soulMsg").textContent = ""; return; }
      window.Soul.embedRenderer($("#liveSoul"), r.data).then(function (ctl) {
        soulCtl = ctl; $("#soulMsg").textContent = "";
        $("#soulStage").textContent = String(ctl.stage() || "").replace("_", " ");
      }).catch(function (e) { $("#soulMsg").textContent = "The renderer could not start here (" + (e && e.message || e) + ")."; });
    });
  };
  $("#soulPause").addEventListener("click", function () {
    if (!soulCtl) return;
    if (soulCtl.playing) { soulCtl.pause(); this.textContent = "Play"; } else { soulCtl.play(); this.textContent = "Pause"; }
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
  if (m) { token = decodeURIComponent(m[1]); store(TOKEN_KEY, token); history.replaceState(null, "", location.pathname + location.search + "#/home"); }
  else token = load(TOKEN_KEY);
  if (token) {
    api("GET", "/api/me").then(function (r) { if (r.ok) { me = r.data; showWho(); } route(); });
  } else route();
})();
