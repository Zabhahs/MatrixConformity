/* The Homunculus's corner: his figure, today's lines one at a time, the invitation, "what is this?", and the sheet
   of the conversation with him. Words only: /api/me/homunculus/... (server/examrunner/homunculus.py). One entry point:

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
    unnamed: ["The blank label", null], reminder: ["Remind me", null] };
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

  // ---- the conversation: a sheet over the page ---------------------------------------------------------------
  var LINKS = { insight: ["#/insights", "All insights"], journal: ["#/journal", "The journal"] };
  var KINDS = { insight: "Insight", sky: "The sky", word: "Your chart", journal: "Journal", memory: "Folio",
    summary: "What we spoke of", commitment: "What you said you would do", folio: "A note" };

  // never rejects: no connection is {status: 0}
  function req(API, method, path, body) {
    return fetch(API + path, { method: method, headers: { "Content-Type": "application/json", Authorization: "Bearer " + token() },
      body: body ? JSON.stringify(body) : undefined })
      .then(function (r) {
        if (r.ok && body && body.stream) return { status: r.status, ok: true, stream: r.body };
        return r.json().catch(function () { return {}; }).then(function (d) { return { status: r.status, ok: r.ok, data: d }; });
      }).catch(function () { return { status: 0, ok: false, data: {} }; });
  }
  function why(res) {
    if (!res.status) return "No connection. Check your network and try again.";
    if (res.status === 401) return "Your sign-in has ended. Reload this page and sign in again.";
    if (res.status >= 500) return "Something went wrong on the server. Try again in a moment.";
    return res.data.error || "request failed (" + res.status + ")";
  }
  // each JSON line of a chunked answer in turn; resolves with the last one's "done"
  function readLines(stream, piece) {
    var reader = stream.getReader(), dec = new TextDecoder(), rest = "", done = null;
    function step() {
      return reader.read().then(function (r) {
        rest += r.done ? dec.decode() : dec.decode(r.value, { stream: true });
        var lines = rest.split("\n");
        rest = lines.pop();
        return lines.reduce(function (p, l) {
          return p.then(function () { l = JSON.parse(l); if (l.done) done = l.done; else return piece(l.text); });
        }, Promise.resolve()).then(function () { return r.done ? done : step(); });
      });
    }
    return step();
  }

  function sheet(API, root, reduced, changed) {
    var current = null, corked = false, busy = false, ended = false, opId = null, turn = 0;
    var dlg = make("dialog", "hg-sheet", root); dlg.setAttribute("aria-labelledby", "hgName");
    var head = make("div", "hg-head", dlg);
    var gauge = make("div", "hg-flask", head); gauge.setAttribute("role", "img");
    var liquid = make("span", "", gauge);
    var title = make("h2", "", head, "The Homunculus"); title.id = "hgName"; title.tabIndex = -1;
    var shut = make("button", "hg-btn hg-close", head, "Close");
    var tools = make("div", "hg-row", dlg);
    var shelfBtn = make("button", "hg-btn", tools, "His folios"); shelfBtn.setAttribute("aria-expanded", "false"); shelfBtn.setAttribute("aria-controls", "hgShelf");
    var fresh = make("button", "hg-btn", tools, "New conversation");
    var shelf = make("section", "hg-shelf", dlg); shelf.id = "hgShelf"; shelf.hidden = true; shelf.setAttribute("aria-label", "His folios");
    var log = make("div", "hg-log", dlg); log.setAttribute("role", "log"); log.setAttribute("aria-label", "The conversation"); log.tabIndex = 0;
    var card = make("section", "hg-referral", dlg); card.hidden = true; card.tabIndex = -1; card.setAttribute("aria-label", "Support services");
    var note = make("p", "hg-note", dlg); note.setAttribute("role", "status");
    var form = make("form", "hg-form", dlg);
    var label = make("label", "", form); label.htmlFor = "hgText";
    var box = make("textarea", "input", form); box.id = "hgText"; box.rows = 2;
    var send = make("button", "btn leaf small", form); send.type = "submit";

    function setDraught(d) {
      var part = d.size ? d.left / d.size : 0;
      corked = !d.left;
      liquid.style.height = Math.round(part * 100) + "%";
      gauge.classList.toggle("hg-corked", corked);
      gauge.setAttribute("aria-label", "The flask is " + (corked ? "empty and corked" : part === 1 ? "full" : part > .5 ? "more than half full" :
        part > .2 ? "less than half full" : "nearly empty"));
      label.textContent = corked ? "The flask is corked for today. One line for your journal:" : "Say something to him";
      send.textContent = corked ? "Keep this line" : "Send";
      form.classList.toggle("hg-journal", corked);
      box.rows = corked ? 1 : 2;
    }
    function setEnded(on) { ended = on; form.hidden = on; }
    function setBusy(on) { busy = on; send.disabled = fresh.disabled = on; }

    // the chips of a reply; one opens what it cites, in place
    function chips(item, sources) {
      var row = make("div", "hg-chips", item), open = null, openBtn = null, seen = {};
      sources.forEach(function (s) {
        if (seen[s.id]) return;     // cited twice, shown once
        seen[s.id] = true;
        var name = s.title && !KINDS[s.title] ? KINDS[s.kind] + ": " + s.title : KINDS[s.title] || KINDS[s.kind] || s.kind;
        if (!s.text) { make("span", "hg-chip", row, name + " (gone)"); return; }
        var b = make("button", "hg-chip", row, name);
        b.setAttribute("aria-expanded", "false");
        b.addEventListener("click", function () {
          var same = openBtn === b;
          if (open) { open.remove(); openBtn.setAttribute("aria-expanded", "false"); open = openBtn = null; }
          if (same) return;
          open = make("div", "hg-cited", item); openBtn = b;
          b.setAttribute("aria-expanded", "true");
          if (s.date) make("p", "hg-date", open, s.date);
          make("p", "", open, s.text);
          if (LINKS[s.kind]) make("a", "", open, LINKS[s.kind][1]).href = LINKS[s.kind][0];
          open.scrollIntoView({ block: "nearest" });
        });
      });
    }
    function bubble(role, text, sources) {
      var item = make("div", "hg-msg hg-" + role, log);
      make("span", "hg-by", item, role === "person" ? "You" : title.textContent);
      make("p", "", item, text);
      if (sources && sources.length) chips(item, sources);
      log.scrollTop = log.scrollHeight;
      return item;
    }
    function clear() { current = null; log.textContent = ""; card.hidden = true; card.textContent = ""; note.textContent = ""; setEnded(false); }

    // the support services the server gave with a scripted turn
    function referral(resources) {
      card.textContent = "";
      resources.forEach(function (r) {
        var one = make("div", "hg-service", card);
        make("h3", "", one, r.name);
        if (r.phone) make("a", "", make("p", "", one), r.phone).href = "tel:" + r.phone.replace(/[^\d+]/g, "");
        if (r.text) make("p", "", one, r.text);
        if (r.url) make("a", "", make("p", "", one), r.url).href = r.url;
        if (r.hours) make("p", "", one, r.hours);
      });
      card.hidden = false;
      card.focus();
    }

    function drawShelf(items) {
      shelf.textContent = "";
      if (!items.length) make("p", "", shelf, "The shelf is empty.");
      items.forEach(function (m) {
        var d = make("details", "", shelf);
        make("summary", "", d, KINDS[m.kind] + ", " + m.date);
        make("p", "", d, m.text + (m.due ? " (" + m.due + ")" : ""));
        make("button", "hg-btn", d, "Remove").addEventListener("click", function () {
          req(API, "DELETE", "/api/me/homunculus/memory?id=" + m.id).then(function (res) {
            note.textContent = res.ok || res.status === 404 ? "Removed." : why(res);
            if (!res.ok && res.status !== 404) return;
            d.remove();
            if (!shelf.querySelector("details")) drawShelf([]);
            (shelf.querySelector("summary") || shelfBtn).focus();
          });
        });
      });
    }
    // his name, the draught and the shelf as the server has them; with talk, the open conversation too, or the one a
    // scripted answer ended, with its card. Resolves true when it was drawn.
    function refresh(talk) {
      var mine = ++turn;
      return req(API, "GET", "/api/me/homunculus/conversations").then(function (res) {
        if (mine !== turn) return;
        if (!res.ok) { note.textContent = why(res); return false; }
        title.textContent = res.data.name || "The Homunculus";
        setDraught(res.data.draught);
        drawShelf(res.data.memory);
        if (!talk) return true;
        clear();
        var last = res.data.conversations[0];
        if (!last || (last.ended_at && !last.resources)) return true;
        current = last.id;
        last.messages.forEach(function (m) { bubble(m.role, m.text, m.sources); });
        if (last.resources) { setEnded(true); referral(last.resources); }
        return true;
      });
    }

    function keepLine(text) {
      opId = opId || (window.crypto && crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2));
      setBusy(true);
      req(API, "POST", "/api/me/journal", { text: text, op_id: opId, at: new Date().toISOString() }).then(function (res) {
        setBusy(false);
        if (!res.ok) { note.textContent = why(res); return; }
        opId = null; box.value = "";
        refresh().then(function () { note.textContent = "Kept in your journal."; });
        changed();
      });
    }
    function say(text) {
      var mine = bubble("person", text), his = null, words = null, at = ++turn, fresh0 = current === null;
      function failed(message) { mine.remove(); if (his) his.remove(); if (!box.value) box.value = text; note.textContent = message; }
      setBusy(true); box.value = ""; note.textContent = "He is thinking.";
      req(API, "POST", "/api/me/homunculus/messages", { text: text, conversation_id: current, stream: true }).then(function (res) {
        if (at !== turn) return null;
        if (!res.ok) {
          failed(res.status === 429 ? "" : why(res));
          if (res.status === 409 || res.status === 404) current = null;     // it is over: the next one starts anew
          if (res.data.draught) setDraught(res.data.draught);
          return null;
        }
        return readLines(res.stream, function (piece) {
          if (at !== turn) return;
          if (!his) { his = bubble("homunculus", ""); his.setAttribute("aria-hidden", "true"); words = his.querySelector("p"); note.textContent = ""; }
          words.textContent += piece;
          log.scrollTop = log.scrollHeight;
          return reduced() ? null : new Promise(function (go) { setTimeout(go, 45); });
        });
      }).then(function (out) {
        if (!out || at !== turn) return;
        note.textContent = "";
        setDraught(out.draught);
        if (out.status === "scripted") { current = out.conversation_id; setEnded(true); referral(out.resources); return; }
        if (out.status !== "ok") { failed("He gave no answer to that. It cost nothing from the flask."); return; }
        current = out.conversation_id;
        his.remove();     // drawn word by word for the eye; the whole reply is what a screen reader hears
        if (corked) note.textContent = "That was the last of the flask for today.";
        bubble("homunculus", out.text, out.sources);
        if (fresh0) { refresh(); at = turn; }     // the conversation before this one may have left something on the shelf
      }).catch(function () {
        if (at !== turn) return null;
        // the answer broke after it began, so the server may hold the turn: show what it has, lest it be sent twice
        var drawn = refresh(true);
        at = turn;
        return drawn.then(function (ok) {
          if (at !== turn) return;
          if (!ok) { failed(why({ status: 0 })); return; }
          var sent = log.querySelectorAll(".hg-person p");
          if (!sent.length || sent[sent.length - 1].textContent !== text) failed(why({ status: 0 }));
        });
      })
        .then(function () { setBusy(false); if (at === turn && dlg.open && !ended) box.focus(); });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var text = box.value.trim();
      if (text && !busy) (corked ? keepLine : say)(text);
    });
    box.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); form.requestSubmit(); }
    });
    box.addEventListener("input", function () { opId = null; });
    shelfBtn.addEventListener("click", function () {
      shelf.hidden = !shelf.hidden;
      shelfBtn.setAttribute("aria-expanded", String(!shelf.hidden));
    });
    fresh.addEventListener("click", function () { ++turn; clear(); box.focus(); });
    shut.addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target.closest("a[href^='#']")) dlg.close(); });
    setDraught({ size: 1, left: 1 });
    return {
      open: function () {
        dlg.showModal(); title.focus();
        if (busy) return;     // a message is on its way: the sheet is as it was left
        setBusy(true); refresh(true).then(function () { setBusy(false); });
      },
      close: function () { if (dlg.open) dlg.close(); },
      forget: function () { ++turn; setBusy(false); if (dlg.open) dlg.close(); clear(); drawShelf([]); box.value = ""; title.textContent = "The Homunculus"; opId = null; }
    };
  }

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
    var talkBtn = make("button", "hg-btn", row, "Talk to him");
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

    var talk = sheet(API, root, reduced, function () { load(); });

    // the blank label: the person names him
    function nameForm() {
      chip.textContent = "";
      var f = make("form", "hg-form", chip), l = make("label", "", f, "His name"), i = make("input", "input", f);
      l.htmlFor = i.id = "hgNewName"; i.maxLength = 40; i.required = true; i.autocomplete = "off";
      make("button", "hg-btn", f, "Write it on the label").type = "submit";
      f.addEventListener("submit", function (e) {
        e.preventDefault();
        req(API, "PUT", "/api/me/homunculus/name", { name: i.value }).then(function (res) {
          if (!res.ok) { line.textContent = why(res); return; }
          show({ text: "The label now reads: " + res.data.name + "." });
          next.hidden = true; close.focus();
          load();
        });
      });
      i.focus();
    }
    // one line of the queue; the invitation carries its reason as a chip
    function show(item) {
      chip.textContent = "";
      things.hidden = true;
      line.textContent = item ? item.text : "";
      var r = item && REASONS[item.reason];
      if (r) {
        var to = r[1] && document.querySelector('.screen[data-route="' + r[1] + '"]') ? r[1] : null;
        var naming = item.reason === "unnamed";
        var ask = item.reason === "reminder" && window.MCInstall;
        var c = make(to || naming || ask ? "button" : "span", "hg-chip", chip, r[0]);
        if (naming) c.addEventListener("click", nameForm);
        else if (ask) c.addEventListener("click", function () { shut(); window.MCInstall.askReminder(); });
        else if (to) c.addEventListener("click", function () { shut(); location.hash = "#/" + to; });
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
      if (t !== forToken) { forToken = t; data = null; queue = []; waiting = false; open = false; forget(); talk.forget(); }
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

    // the insights of now have been seen: told once the lines that speak of what is new are here
    function seen() { return token() ? req(API, "POST", "/api/me/homunculus/insights-seen") : Promise.resolve(); }
    function seenHere() {
      if (location.hash === "#/insights") return seen().then(load);
      if (location.hash === "#/soul") return seen();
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
    talkBtn.addEventListener("click", function () { shut(); talk.open(); });
    close.addEventListener("click", function () { shut(); face.focus(); });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !open) return;
      var inside = root.contains(document.activeElement);
      shut();
      if (inside) face.focus();
    });
    document.addEventListener("click", onPageClick, true);
    document.addEventListener("mc-reminder-saved", function () { load(); });     // so he does not ask for one again
    window.addEventListener("hashchange", function () {
      ended = false;
      if (open && !asking) shut();
      talk.close();
      if (token() !== forToken) { load().then(seenHere); return; }
      newDay();
      if (location.hash === "#/soul" && steps.indexOf("hand") >= 0 && steps.indexOf("reveal") < 0) { steps.push("reveal"); load().then(seenHere); }
      else seenHere();
      paint();
    });
    document.addEventListener("visibilitychange", function () { if (!document.hidden && !quiet()) load(); });
    if (reducedMq && reducedMq.addEventListener) reducedMq.addEventListener("change", function () { if (fig) fig.setReduced(reduced()); });
    new MutationObserver(function () { if (fig) fig.setReduced(reduced()); })
      .observe(document.documentElement, { attributes: true, attributeFilter: ["data-motion"] });

    load().then(seenHere);
    mounted = {
      inHand: function (on) { hand = !!on; ended = false; if (hand) { open = false; asking = false; talk.close(); } paint(); },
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
