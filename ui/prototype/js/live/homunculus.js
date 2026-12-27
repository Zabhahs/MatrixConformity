/* The Homunculus's corner: his figure, today's lines one at a time, the invitation, "what is this?".
   Words only: GET /api/me/homunculus/today (server/examrunner/homunculus.py). One entry point:

     var h = window.MCHomunculus.mount(el);      // el: an empty element anywhere in the page
     h.inHand(true);                             // a hand is being answered: he says nothing
     window.MCHomunculus.handEnded([4.2, 9, 3]); // seconds per card, in the order shown: his one reaction
     h.done("reveal");                           // a step done: "horoscope", "hand" or "reveal" */
(function () {
  "use strict";
  var TOKEN_KEY = "mc-live-token";   // live.js keeps the sign-in here
  var STATE_WORDS = { asleep: "asleep", reading: "reading", pressed_to_glass: "pressed to the glass",
    turning_page: "turning a page", at_rest: "at rest", watching: "watching", roused: "speaking" };
  var REASONS = { new_insight: ["Something new", "insights"], lingered: ["A card held you", "journal"],
    unnamed: ["The blank label", null] };
  // "what is this?": what on the page counts as each thing
  var THINGS = [
    ["journal", "The journal", '[data-thing="journal"],a[href="#/journal"],.screen[data-route="journal"]'],
    ["hand", "The hand", '[data-thing="hand"],a[href="#/hand"],a[href="#/exams"],.screen[data-route="hand"],.screen[data-route="exams"],#runner'],
    ["soul", "The soul", '[data-thing="soul"],a[href="#/soul"],.screen[data-route="soul"]'],
    ["tree", "The tree", '[data-thing="tree"],a[href="#/tree"],.screen[data-route="tree"]'],
    ["garden", "The garden", '[data-thing="garden"],a[href="#/garden"],.screen[data-route="garden"]'],
    ["flask", "The flask", '[data-thing="flask"]']];
  var mounted = null;

  function make(tag, cls, parent, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    if (tag === "button") e.type = "button";
    if (parent) parent.appendChild(e);
    return e;
  }
  function token() { try { return localStorage.getItem(TOKEN_KEY); } catch (e) { return null; } }

  function mount(el) {
    var API = (window.MC_API_BASE || "").replace(/\/$/, "");
    var data = null, queue = [], at = 0, open = false, asking = false, hand = false, ended = false, fig = null;
    // waiting: he has lines not yet heard. lastHand: the last hand's seconds, kept for the day.
    var steps = [], greeted = {}, forToken = null, request = 0, waiting = false, lastHand = null, day = null, reacting = false;

    var root = make("div", "hg", el); root.hidden = true;
    var face = make("button", "hg-fig", root); face.setAttribute("data-thing", "flask");   // first: Tab goes on into the panel
    face.setAttribute("aria-controls", "hgPanel");
    var canvas = make("canvas", "", face); canvas.setAttribute("aria-hidden", "true");
    var panel = make("section", "hg-panel", root); panel.id = "hgPanel"; panel.hidden = true;
    panel.setAttribute("aria-label", "The Homunculus says");
    var line = make("p", "hg-line", panel); line.setAttribute("role", "status");
    var chip = make("div", "hg-chips", panel);
    var things = make("div", "hg-things", panel); things.hidden = true;
    var row = make("div", "hg-row", panel);
    var next = make("button", "hg-btn", row, "Next");
    var what = make("button", "hg-btn", row, "What is this?");
    var close = make("button", "hg-btn hg-close", row, "Close");

    var reducedMq = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
    function reduced() { return !!(reducedMq && reducedMq.matches) || document.documentElement.getAttribute("data-motion") === "reduced"; }
    function quiet() { return hand || (!ended && /^#\/?run\b/.test(location.hash)) || !!(data && data.state === "in_hand"); }

    function figureState() { return quiet() ? "watching" : open || waiting ? "roused" : data ? data.idle.state : "at_rest"; }
    function key() { return queue.map(function (l) { return l.id; }).join(); }
    function paint() {
      var s = figureState();
      root.classList.toggle("hg-quiet", quiet());
      root.setAttribute("data-state", s);
      if (fig) fig.setState(s);
      panel.hidden = !open;
      face.setAttribute("aria-expanded", String(open));
      face.setAttribute("aria-label", "The Homunculus, " + (waiting && !open && !quiet() ? "with something to say" : STATE_WORDS[s]) +
        (quiet() ? ". He is quiet until the hand is done." : open ? ". Close" : ". Hear him"));
    }

    // one line of the queue; the invitation carries its reason as a chip
    function show(item) {
      chip.textContent = "";
      things.hidden = true;
      line.textContent = item ? item.text : "";
      var r = item && REASONS[item.reason];
      if (r) {
        var to = r[1] && document.querySelector('.screen[data-route="' + r[1] + '"]') ? r[1] : null;
        var c = make(to ? "button" : "span", "hg-chip", chip, r[0]);
        if (to) c.addEventListener("click", function () { shut(); location.hash = "#/" + to; });
      }
      next.hidden = at >= queue.length - 1;
    }
    function speak() {
      if (quiet() || !data) return;
      open = true; asking = false; at = 0;
      greeted[key()] = true; waiting = false;
      what.hidden = !Object.keys(data.interface).length;
      paint();
      var item = queue[0] || data.idle.line;
      setTimeout(function () { if (open && !asking) show(item); }, 30);   // the status region is in the tree first
    }
    function shut() { open = false; asking = false; paint(); }

    function ask() {
      asking = true;
      show(null);
      next.hidden = true; what.hidden = true;
      line.textContent = "Tap the thing you mean, or choose it here.";
      things.textContent = "";
      THINGS.forEach(function (t) {
        if (data.interface[t[0]] && document.querySelector(t[2])) make("button", "hg-chip", things, t[1]).addEventListener("click", function () { tell(t[0]); });
      });
      things.hidden = false;
      things.firstChild && things.firstChild.focus();
    }
    function tell(id) {
      asking = false; at = 0;
      show(data.interface[id]);
      next.hidden = true;
      what.hidden = false;
      close.focus();
    }
    function onPageClick(ev) {
      if (!asking || panel.contains(ev.target)) return;
      for (var i = 0; i < THINGS.length; i++) {
        if (ev.target.closest(THINGS[i][2]) && data.interface[THINGS[i][0]]) {
          ev.preventDefault(); ev.stopPropagation();
          tell(THINGS[i][0]);
          return;
        }
      }
    }

    function forget() { steps = []; greeted = {}; lastHand = null; reacting = false; }
    function newDay() {   // yesterday's steps are not today's
      var d = new Date().toDateString();
      if (d !== day) { day = d; forget(); }
    }
    function load() {
      var t = token(), mine = ++request;
      newDay();
      if (t !== forToken) { forToken = t; data = null; queue = []; waiting = false; open = false; forget(); }
      if (!t) { root.hidden = true; return Promise.resolve(); }
      var q = [];
      if (steps.length) q.push("done=" + steps.join(","));
      if (lastHand) q.push("seconds=" + lastHand.join(","));
      return fetch(API + "/api/me/homunculus/today" + (q.length ? "?" + q.join("&") : ""), { headers: { Authorization: "Bearer " + t } })
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (out) {
          if (mine !== request) return;
          data = out;
          root.hidden = false;
          startFigure();
          // his reaction is said once, at the hand's end; at any other time he waits to be tapped
          var after = reacting;
          reacting = false;
          queue = out.lines.filter(function (l) { return (l.slot === "hand_reaction") === after; });
          if (!after && out.invitation) queue.push(out.invitation);
          waiting = !!queue.length && !greeted[key()];
          if (after && queue.length) speak();
          paint();
        })
        .catch(function () { if (mine === request && !data) root.hidden = true; });   // not built or unreachable: no corner
    }

    var figureStarted = false;
    function startFigure() {
      if (figureStarted) return;
      figureStarted = true;
      var url = new URL("../../modules/visualizer/renderer/homunculus.js", document.baseURI).href;
      import(url).then(function (m) {
        fig = m.mountHomunculus(canvas, { state: figureState(), reduced: reduced() });
        if (!fig) throw new Error("no WebGL2");
      }).catch(function () { face.classList.add("hg-nofig"); canvas.remove(); make("span", "", face, "Homunculus"); });
    }

    face.addEventListener("click", function () {
      if (asking) tell("flask");
      else if (open) shut();
      else speak();
    });
    next.addEventListener("click", function () { at++; show(queue[at]); if (next.hidden) close.focus(); });
    what.addEventListener("click", ask);
    close.addEventListener("click", function () { shut(); face.focus(); });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !open) return;
      var inside = root.contains(document.activeElement);
      shut();
      if (inside) face.focus();
    });
    document.addEventListener("click", onPageClick, true);
    window.addEventListener("hashchange", function () {
      ended = false;
      if (open && !asking) shut();
      if (token() !== forToken) { load(); return; }
      newDay();
      if (location.hash === "#/soul" && steps.indexOf("hand") >= 0 && steps.indexOf("reveal") < 0) { steps.push("reveal"); load(); }
      paint();
    });
    document.addEventListener("visibilitychange", function () { if (!document.hidden && !quiet()) load(); });
    if (reducedMq && reducedMq.addEventListener) reducedMq.addEventListener("change", function () { if (fig) fig.setReduced(reduced()); });
    new MutationObserver(function () { if (fig) fig.setReduced(reduced()); })
      .observe(document.documentElement, { attributes: true, attributeFilter: ["data-motion"] });

    load();
    mounted = {
      inHand: function (on) { hand = !!on; ended = false; if (hand) { open = false; asking = false; } paint(); },
      done: function (step) { newDay(); if (steps.indexOf(step) < 0) steps.push(step); return load(); },
      handEnded: function (seconds) {
        newDay();
        hand = false; ended = true; reacting = true;
        lastHand = (seconds || []).slice(0, 7);
        if (steps.indexOf("hand") < 0) steps.push("hand");
        return load();
      }
    };
    return mounted;
  }

  window.MCHomunculus = { mount: mount, handEnded: function (seconds) { return mounted && mounted.handEnded(seconds); } };
})();
