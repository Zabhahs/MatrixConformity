/* The Tree of Life on the soul screen (docs/ui/frutiger-aero.md 4.6): what a tapped sphere, path, anima or
   animus opens, and the same readings as buttons under "In words" for a keyboard or a screen reader.
   live.js makes one with TreeSheet.create(env) and tells it of the scene, of taps and of the soul's state.
     env: { api(method, path) -> Promise, esc, soul() -> the soul's controller or null }
   Everything shown comes from GET /api/me/tree and /api/me/tree/{station}, in the server's own words. */
(function () {
  "use strict";
  // what each state looks like on the tree, in a word (scene.tree.spheres[].state)
  var STATE = { dark: "dark: nothing here yet", kindled: "kindled", revealed: "revealed", whole: "whole", deepened: "deepened" };
  var FIGURE = { anima: "Anima", animus: "Animus", both: "Anima and animus" };

  function create(env) {
    var esc = env.esc, stations = [], figure = null, state = "idle", token = 0, from = null;
    var $ = function (id) { return document.getElementById(id); };
    var wrap = $("treeSheet"), body = $("treeSheetBody"), head = $("h-tree"), list = $("treeWords"), back = $("treeBack"), say = $("treeSay");

    function name(id) { var s = stations.filter(function (x) { return x.id === id; })[0]; return s ? s.name : id.charAt(0).toUpperCase() + id.slice(1); }
    function many(items, html) { return (items || []).length ? html(items) : ""; }
    function part(title, html) { return html ? "<section><h3>" + esc(title) + "</h3>" + html + "</section>" : ""; }

    function insight(a) {
      return '<div class="ins-card"><h4>' + esc(a.title) + "</h4><p>" + esc(a.text) + "</p>" +
        (a.timing && (a.timing.text || a.timing.label) ? '<p class="small timing"><b>' + esc(a.timing.label || "") + "</b> " + esc(a.timing.text || "") + "</p>" : "") +
        many(a.actions, function (L) { return '<ul class="actions">' + L.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>"; }) + "</div>";
    }
    function section(s) {
      return "<h4>" + esc(s.title) + "</h4>" + s.blocks.map(function (b) { return b.kind === "li" ? "<ul><li>" + esc(b.text) + "</li></ul>" : "<p>" + esc(b.text) + "</p>"; }).join("");
    }
    function reading(d) {
      var held = (d.modules || []).filter(function (m) { return m.held; });
      return '<p><span class="chip info">' + esc(STATE[d.state] || d.state) + "</span></p>" +
        many(held, function (L) { return '<p class="small muted">Read from ' + esc(L.map(function (m) { return m.title; }).join(", ")) + ".</p>"; }) +
        // the day and the week (R9): drawn when the reading carries them, in its own words
        (d.day_week && d.day_week.text ? part(d.day_week.title || "Today and this week", "<p>" + esc(d.day_week.text) + "</p>") : "") +
        part("What the tests disagree on", many(d.prompts, function (L) {
          return L.map(function (p) { return '<div class="ins-card"><p>' + esc(p.prompt) + "</p>" + (p.explanation ? '<p class="small muted">' + esc(p.explanation) + "</p>" : "") + "</div>"; }).join("");
        })) +
        part("Insights", many(d.insights, function (L) { return L.map(insight).join(""); })) +
        part("Between the readings", many(d.group_insights, function (L) { return L.map(insight).join(""); })) +
        part("Cards", many(d.cards, function (L) { return L.map(insight).join(""); })) +
        part("Write-up", many(d.writeup, function (L) { return L.map(section).join(""); })) +
        part("What would reveal more", many(d.reveal_more, function (L) {
          return '<ul class="list">' + L.map(function (r) { return "<li><b>" + esc(r.title) + '</b><span class="spacer"></span><span class="small dim">' + (r.how === "retake" ? "take it again" : "not taken yet") + "</span></li>"; }).join("") +
            '</ul><a class="btn pearl small" href="#/exams">Go to the exams</a>';
        }));
    }

    function show(title, html) {
      if (wrap.hidden) { from = document.activeElement; wrap.hidden = false; document.body.classList.add("sheet-open"); }
      head.textContent = title; body.innerHTML = html; wrap.firstElementChild.scrollTop = 0;
      head.focus({ preventScroll: true });
    }
    function close() {
      if (wrap.hidden) return;
      token++; wrap.hidden = true; document.body.classList.remove("sheet-open");
      if (from && document.contains(from) && from.focus) from.focus({ preventScroll: true });
    }
    function open(id, title) {
      var t = ++token;
      show(title || name(id), '<p role="status">Opening…</p>');
      return env.api("GET", "/api/me/tree/" + encodeURIComponent(id)).then(function (r) {
        if (t !== token) return;
        if (!r.ok) { body.innerHTML = '<p role="alert">This could not be opened just now. Close it and try again.</p>'; return; }
        head.textContent = title || r.data.name; body.innerHTML = reading(r.data);
      });
    }
    function openPath(ids) {
      show(ids.map(name).join(" and "), "<p>A path joins these two.</p>" +
        '<div class="row">' + ids.map(function (i) { return '<button class="btn pearl" type="button" data-station="' + esc(i) + '">' + esc(name(i)) + "</button>"; }).join("") + "</div>");
    }

    // a tapped region of the soul: true when it opened something here
    function tapped(region) {
      var m = /^sefirah:(.+)$/.exec(region || "");
      if (m) { open(m[1]); return true; }
      m = /^path:([^-]+)-(.+)$/.exec(region || "");
      if (m) { openPath([m[1], m[2]]); return true; }
      if (FIGURE[region]) { open(figure ? figure.opens : "yesod", FIGURE[region]); return true; }
      return false;
    }

    // "In words": the soul's rise, every sphere and the figure as buttons
    function words() {
      var soul = env.soul(), up = state === "rising" || state === "open";
      if (!stations.length) { list.innerHTML = ""; return; }
      var focused = document.activeElement && list.contains(document.activeElement) ? document.activeElement.getAttribute("data-key") : null;
      list.innerHTML = '<h3>The Tree of Life</h3>' +
        (soul && soul.setMode ? '<button class="btn pearl small" type="button" data-key="rise" data-rise="1" aria-pressed="' + up + '">Raise the soul</button>' : "") +
        '<ul class="tree-list">' + stations.map(function (s) {
          return '<li><button type="button" data-key="' + esc(s.id) + '" data-station="' + esc(s.id) + '"><b>' + esc(s.name) + "</b> <span>" + esc(STATE[s.state] || s.state) + "</span></button></li>";
        }).join("") + (figure ? '<li><button type="button" data-key="figure" data-figure="1"><b>' + esc(FIGURE[figure.name] || figure.name) + "</b> <span>" + (figure.familiar ? "the familiar's reading" : "the figure's reading") + "</span></button></li>" : "") + "</ul>";
      var f = focused && list.querySelector('[data-key="' + focused + '"]');
      if (f) f.focus({ preventScroll: true });
    }
    function scene(sc) {
      figure = (sc.tree && sc.tree.figure) || null;
      env.api("GET", "/api/me/tree").then(function (r) { stations = r.ok ? r.data.stations || [] : []; words(); });
    }

    // the soul's state (idle | rising | open | returning)
    function soulState(s) {
      state = s;
      var up = s === "rising" || s === "open";
      if (!up && document.activeElement === back) $("soulPause").focus({ preventScroll: true });
      back.hidden = !up; $("tank").classList.toggle("risen", up);
      say.textContent = s === "open" ? "Tap a sphere to read it. Tap beside the soul to let it rest." : "";
      words();
    }
    function raise(up) { var soul = env.soul(); if (soul && soul.setMode) soul.setMode(up ? "tree" : "rest"); }

    back.addEventListener("click", function () { raise(false); });
    $("treeSheetClose").addEventListener("click", close);
    wrap.addEventListener("click", function (e) {
      var b = e.target.closest("[data-station]");
      if (b) open(b.getAttribute("data-station"));
      else if (e.target === wrap || e.target.closest("a[href]")) close();
    });
    list.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      if (b.hasAttribute("data-rise")) raise(b.getAttribute("aria-pressed") !== "true");
      else if (b.hasAttribute("data-figure")) tapped(figure.name);
      else open(b.getAttribute("data-station"));
    });
    document.addEventListener("keydown", function (e) {
      if (wrap.hidden) { if (e.key === "Escape" && !back.hidden) raise(false); return; }
      if (e.key === "Escape") { close(); return; }
      if (e.key !== "Tab") return;
      var L = wrap.querySelectorAll("button, a[href]"), first = L[0], last = L[L.length - 1], a = document.activeElement;
      if (e.shiftKey && (a === first || a === head)) { e.preventDefault(); last.focus(); } else if (!e.shiftKey && a === last) { e.preventDefault(); first.focus(); }
    });
    return { tapped: tapped, scene: scene, state: soulState, close: close };
  }
  window.TreeSheet = { create: create };
})();
