/* MatrixConformity, live mode: the hand of cards (docs/ui/frutiger-aero.md §4.5.2; the routes: docs/design/daily-loop-api.md §4-5).
   It deals the server's hand one card at a time with Cards, sends every answer through the page's outbox, and lays
   the hand out at its end. The discard pile is Back, the deck's edge is Forward, and each card is one history entry
   (#/hand/<number>/<card>, #/hand/<number>/end), so the phone's back gesture goes one card back.

   Hand.open()          go to today's hand from any screen
   Hand.loopEnd(hand)   called once when a hand has closed and its spread is drawn; the journal moment and the
                        Homunculus attach here. hand: the finish route's response.
   live.js calls the rest: init, leave, focus, say, settings, and synced / drained / refused / stopped from the outbox. */
window.Hand = (function () {
  "use strict";
  var FLY = 320;  // ms a released card takes to leave
  var A, H = null, step = 0, ctl = null, timer = 0, asked = 0, shownAt = 0, sync = "saved", closing = false;
  var leaving = false;  // a card is on its way out, or Back is on its way: the table takes nothing until the next card shows
  var sent = [], sentTo = null, chosen = 0;  // the answers unsent when the hand was asked for, and their session; how often the setting was changed
  // H: {subject, hand, aside: {key: 1}}

  function $(s) { return document.querySelector(s); }
  function key(c) { return c.exam + "." + c.item; }
  function isQuestion(c) { return c.kind !== "instruction"; }
  function questions() { return H.hand.cards.filter(isQuestion); }
  function handled(c) { return H.hand.status === "done" || !isQuestion(c) || !!c.saved || !!H.aside[key(c)]; }
  function end() { return H.hand.cards.length; }
  function frontier() { var i = 0; while (i < end() && handled(H.hand.cards[i])) i++; return i; }
  function url(k) { return "#/hand/" + H.hand.number + "/" + (k === end() ? "end" : k + 1); }
  function plural(n, one, many) { return n + " " + (n === 1 ? one : many); }

  // ---- the settings, kept on this device and sent to the account where the server takes them ----
  function showKey() { return "mc-hand-show:" + A.subject(); }
  function owedKey() { return "mc-hand-show-unsent:" + A.subject(); }
  function plain() { return (A.loadJSON(showKey(), null) || H.hand.presentation) === "list"; }
  function keysOn() { return A.loadJSON("mc-hand-keys", true); }
  // the choice goes to the account; until the account has it, it is sent again on the next visit
  function sendShow(said) {
    var v = A.loadJSON(showKey(), ""), key = showKey(), owed = owedKey();
    A.api("PUT", "/api/me/settings", { presentation: v || null }).then(function (r) {
      if (r.ok && A.loadJSON(key, "") === v) A.store(owed, null);
      if (said) said.textContent = r.ok ? "Saved." : "Saved on this device.";
    });
  }
  function settings() {
    var sel = $("#handShow"), said = $("#handSet");
    sel.value = A.loadJSON(showKey(), ""); $("#handKeys").checked = keysOn(); said.textContent = "";
    // shortcut: a choice made on another device is read here only, read it with the hand if people change devices often
    var n = ++chosen;
    if (A.loadJSON(owedKey(), null)) sendShow(said);
    else if (A.loadJSON(cacheKey(), null)) A.api("GET", "/api/me/today").then(function (r) {  // only where a hand has come from the server
      if (n !== chosen || !r.ok || !r.data.settings || !("presentation" in r.data.settings)) return;
      sel.value = r.data.settings.presentation || ""; A.store(showKey(), JSON.stringify(sel.value));
    });
    sel.onchange = function () {
      chosen++; A.store(showKey(), JSON.stringify(sel.value)); A.store(owedKey(), "1"); sendShow(said);
    };
    $("#handKeys").onchange = function () { A.store("mc-hand-keys", JSON.stringify(this.checked)); said.textContent = "Saved on this device."; };
  }

  // ---- the hand of the day ----
  function cacheKey() { return "mc-hand:" + A.subject(); }
  function keep() { A.store(cacheKey(), JSON.stringify({ hand: H.hand, aside: H.aside })); }
  // the server's hand, with what only this device knows laid over it: unsent answers and the cards set aside
  function use(hand) {
    var was = A.loadJSON(cacheKey(), null), same = was && ["session_id", "local_date", "number"].every(function (k) { return was.hand[k] === hand[k]; });
    H = { subject: A.subject(), hand: hand, aside: same ? was.aside : {} };
    var unsent = (same ? sent : []).concat(A.unsent(hand.session_id));
    hand.cards.filter(isQuestion).forEach(function (c) {
      unsent.forEach(function (o) { if (key(o) === key(c)) c.saved = { answer: o.skip ? null : o.answer, before_16: o.before_16, skipped: !!o.skip }; });
      if (c.saved) delete H.aside[key(c)];
    });
    step = 0; keep(); A.flush(hand.session_id);
  }
  function render(parts) {
    var here = parts[0] === "hand", n = here && +parts[1] || null, at = here && /^(end|[1-9]\d*)$/.test(parts[2]) ? parts[2] : null;
    if (H && at && inHistory() && H.hand.number === n && H.subject === A.subject()) return show(at === "end" ? end() : at - 1);
    fetchHand(n, at);
  }
  function fetchHand(n, at, started) {
    var tok = ++asked, was = A.loadJSON(cacheKey(), null);
    // the server may answer before an answer on its way reaches it: what is unsent now is laid over its reply
    sentTo = was && was.hand.session_id; sent = was ? A.unsent(sentTo) : [];
    if (A.loadJSON(owedKey(), null)) sendShow();
    H = null; ctl = null; leaving = false; setPlay(false); heading("Today's cards", false); A.busy($("#hand"), 5);
    A.api("GET", "/api/me/hand" + (n ? "?number=" + n : "")).then(function (r) {
      if (tok !== asked) return;
      A.idle($("#hand"));
      if (r.ok) { use(r.data); return enter(at); }
      if (r.status === 409 && r.data.reason === "no_course" && !started) {
        return A.api("POST", "/api/me/course", {}).then(function (c) { if (tok === asked) { if (c.ok) fetchHand(n, at, true); else trouble(c); } });
      }
      if (r.status === 404 && n) return fetchHand(null, null, started);
      if (r.network && was && (!n || was.hand.number === n)) { use(was.hand); return enter(at); }
      trouble(r);
    });
  }
  function inHistory() { return !!(history.state && history.state.hand); }  // the address is one this hand put there
  // into the hand: at the card the address names, or at the first card still open when the address names none or
  // one past it, with every card before it already in the history
  function enter(at) {
    var want = at === "end" ? end() : at - 1, k = frontier();
    if (at && inHistory()) return show(want);
    if (at) k = Math.min(want, k);
    else if (k && k < end() && !isQuestion(H.hand.cards[k - 1])) k--;
    var i = k === end() ? k : 0;
    history.replaceState({ hand: 1 }, "", url(i));
    while (i < k) history.pushState({ hand: 1 }, "", url(++i));
    show(k);
  }
  var WORDS = {
    cap: "You have drawn every hand of today. The deck opens again tomorrow.",
    nothing_to_deal: "There are no cards left to draw.",
    no_course: "Your course has not begun yet. Open the deck to begin it."
  };
  function words(r) { return WORDS[r.data && r.data.reason] || A.errText(r); }
  function trouble(r) { say("Your cards could not be opened", words(r), "Try again", function () { fetchHand(); }); }
  function heading(text, visible) {
    var h = $("#h-hand"); h.textContent = text; h.className = visible ? "hand-title" : "sr-only";
    document.title = text + " · MatrixConformity";
    if (visible) h.focus({ preventScroll: true });
  }
  function say(title, text, label, act) {
    setPlay(false); heading(title, true);
    $("#hand").innerHTML = '<div class="glass pad hand-say"><p>' + A.esc(text) + "</p>" + (label ? '<button type="button" class="btn aqua" id="handAct">' + label + "</button>" : "") + "</div>";
    if (label) $("#handAct").addEventListener("click", act);
  }
  function setPlay(on) { document.body.classList.toggle("hand-play", on); }

  // ---- the table: the card, the discard pile, the deck ----
  function pileHtml(id, cls, name, label) {
    return '<button type="button" class="hand-pile ' + cls + '" id="' + id + '" aria-label="' + label + '"><span class="pile" aria-hidden="true"></span><span aria-hidden="true">' + name + "</span></button>";
  }
  function table() {
    if ($("#handCard")) return;
    $("#hand").innerHTML = '<a class="hand-leave" href="#/soul" aria-label="Leave the table"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg></a>' +
      '<div class="hand-card" id="handCard"></div><div class="hand-top" aria-hidden="true"></div>' +
      pileHtml("handBack", "back", "Back", "Back to the card before") +
      '<div class="hand-mid"><p class="hand-count" id="handCount"></p><div class="hand-acts"><button type="button" id="handAside" title="It comes back in a later hand">Set aside</button>' +
      '<button type="button" id="handSkip" title="Leave this question without an answer">Skip</button></div><p class="hand-sync" id="handSync" role="status"></p></div>' +
      pileHtml("handOn", "deck", "Forward", "Forward to the next card");
    $("#handBack").addEventListener("click", back);
    $("#handOn").addEventListener("click", forward);
    $("#handAside").addEventListener("click", setAside);
    $("#handSkip").addEventListener("click", skip);
  }
  function layers(n, top) { var s = ""; for (var i = Math.min(n, 4); i > 0; i--) s += '<i style="--i:' + (i - 1) + '"' + (i === 1 && top ? ' class="' + top + '"' : "") + "></i>"; return s; }
  function paintFace(box, c) {  // a card seen small: its land, and its block's emblem over it
    box.innerHTML += "<canvas></canvas><canvas></canvas>";
    var cs = box.querySelectorAll("canvas"); window.Cards.paintLand(cs[0], c, false, true); window.Cards.paintMark(cs[1], c);
  }
  function paintPiles() {
    var cards = H.hand.cards, past = cards.slice(0, step).filter(isQuestion), left = cards.slice(step + 1).filter(isQuestion).length;
    var last = past[past.length - 1], down = last && !last.saved;
    $("#handBack .pile").innerHTML = layers(past.length || (step ? 1 : 0), last && !down ? "face" : "");
    if (last && !down) paintFace($("#handBack .pile .face"), last);
    $("#handOn .pile").innerHTML = layers(left);
    $("#handBack").disabled = !step;
    $("#handOn").disabled = !handled(cards[step]);
  }
  function show(k) {
    clearTimeout(timer); leaving = false;
    var f = frontier();
    k = Math.max(0, k || 0);
    if (k > f) { k = f; history.replaceState({ hand: 1 }, "", url(k)); }  // never past a card still open
    var from = step; step = k;
    if (k === end()) return spread();
    setPlay(true); table();
    var c = H.hand.cards[k], box = $("#handCard"), all = questions(), saved = c.saved, list = plain(), next = H.hand.cards[k + 1];
    var place = "Card " + (all.indexOf(isQuestion(c) ? c : next) + 1) + " of " + all.length;
    heading(place, false);
    $("#handCount").textContent = isQuestion(c) ? place : "Before " + place.toLowerCase();
    $("#handAside").hidden = !isQuestion(c) || !!saved; $("#handSkip").hidden = !isQuestion(c);
    paintPiles(); synced(sync);
    box.innerHTML = '<div class="' + (k < from ? "from-pile" : "from-deck") + '"></div>';
    shownAt = Date.now();
    if (!isQuestion(c)) {
      var q = Object.assign({ response: {} }, next, c);  // the time frame is with the question the card opens
      ctl = window.Cards.mountInstruction(box.firstChild, q, forward);
    } else ctl = window.Cards[list ? "mountPlain" : "mount"](box.firstChild, c, answered, { seed: H.hand.session_id, current: saved && !saved.skipped ? saved : null });
    box.classList.toggle("skipped", !!(saved && saved.skipped));
    window.scrollTo(0, 0); ctl.focus();
  }
  function go(k) { history.pushState({ hand: 1 }, "", url(k)); show(k); }
  function leave(then, ms) { leaving = true; timer = setTimeout(function () { leaving = false; then(); }, ms); }
  // one step back for one tap: the next tap counts once the card before has shown (or did not come)
  function back() { if (step && !leaving) { leave(function () {}, FLY); history.back(); } }
  function forward() { if (!leaving && H && step < end() && handled(H.hand.cards[step])) go(step + 1); }
  function send(c, op, meta) {
    op.exam = c.exam; op.item = c.item;
    op.meta = Object.assign({ hand: H.hand.number, presentation: plain() ? "list" : "cards" }, meta);
    c.saved = { answer: op.skip ? null : op.answer, before_16: op.before_16, skipped: !!op.skip };
    delete H.aside[key(c)];
    keep(); A.send(H.hand.session_id, op);
  }
  function same(s, v) { return s && !s.skipped && s.answer === v.answer && (s.before_16 == null ? null : s.before_16) === (v.before_16 == null ? null : v.before_16); }
  function answered(v) {
    if (leaving) return;
    var c = H.hand.cards[step], again = !!c.saved;
    if (!same(c.saved, v)) {
      var op = { answer: v.answer }; if (v.before_16 != null) op.before_16 = v.before_16;
      send(c, op, { ms_on_card: v.ms, changes: v.changes });
    }
    // a card reopened stays on the table with its new answer; a fresh one makes way for the next, unless its answer was refused meanwhile
    leave(function () { if (!again && handled(c)) return forward(); show(step); $("#handLive").textContent = c.saved ? "Answer kept." : ""; }, A.reducedMotion() ? 60 : FLY);
  }
  function layDown() { $("#handCard").firstChild.className = "laid"; leave(forward, A.reducedMotion() ? 0 : 200); }
  function setAside() {
    var c = H.hand.cards[step];
    if (!isQuestion(c) || c.saved || leaving) return;
    H.aside[key(c)] = 1; keep(); layDown();
  }
  function skip() {
    var c = H.hand.cards[step];
    if (!isQuestion(c) || leaving) return;
    if (!(c.saved && c.saved.skipped)) send(c, { skip: true }, { ms_on_card: Date.now() - shownAt });
    layDown();
  }

  // ---- the end of the hand ----
  function spread() {
    ctl = null; setPlay(false);
    heading("Your hand is laid", true);
    var qs = questions(), n = qs.length;
    $("#hand").innerHTML = '<ol class="hand-spread" aria-label="The cards of this hand">' + qs.map(function (c, i) {
      var what = c.saved ? (c.saved.skipped ? "skipped" : "answered") : "set aside", x = n > 1 ? i / (n - 1) * 2 - 1 : 0;
      return '<li class="' + (what === "answered" ? "" : "down") + '" style="--x:' + x.toFixed(3) + ";--i:" + i + '"><span class="sr-only">Card ' + (i + 1) + ": " + what + "</span></li>";
    }).join("") + '</ol><div class="glass pad hand-end"><p class="hand-tally">' + tally(qs) + '</p><div id="handResult" aria-live="polite"></div></div>';
    document.querySelectorAll(".hand-spread li").forEach(function (li, i) {
      if (!li.classList.contains("down")) paintFace(li, qs[i]);
    });
    window.scrollTo(0, 0);
    if (H.hand.status === "done") result(); else finish();
  }
  function tally(qs) {
    var skipped = qs.filter(function (c) { return c.saved && c.saved.skipped; }).length, aside = qs.filter(function (c) { return !c.saved; }).length, done = qs.length - skipped - aside;
    return [done ? plural(done, "card", "cards") + " answered" : "", skipped ? skipped + " skipped" : "", aside ? aside + " set aside for a later hand" : ""].filter(Boolean).join(", ") + ".";
  }
  function waiting(text, label, act) {
    $("#handResult").innerHTML = "<p>" + A.esc(text) + "</p>" + (label ? '<button type="button" class="btn pearl" id="handAct">' + label + "</button>" : "");
    if (label) $("#handAct").addEventListener("click", act);
  }
  // the hand closes once every answer has reached the server; until then it waits here, and the answers are safe
  function finish() {
    if (!H || step !== end() || H.hand.status === "done" || !$("#handResult")) return;
    if (closing) return waiting("Closing the hand…");
    if (A.unsent(H.hand.session_id).length) {
      return waiting(sync === "auth" ? "Your answers are kept on this device. Sign in again to close the hand." :
        sync === "offline" ? "You are offline. Your answers are kept on this device, and the hand closes when you are back." : "Saving your answers…", sync === "saving" || sync === "saved" ? "" : "Try again", function () { A.flush(H.hand.session_id); });
    }
    var h = H; closing = true; waiting("Closing the hand…");
    A.api("POST", "/api/me/hand/" + h.hand.number + "/finish", {}).then(function (r) {
      closing = false;
      if (H !== h) return finish();  // the hand was left and opened again meanwhile: its end is still waiting
      if (r.ok) {
        h.hand = Object.assign({}, r.data, { status: "done", cards: h.hand.cards }); keep();
        if (step === end()) result();
        return api.loopEnd(r.data);
      }
      if (step !== end()) return;
      if (r.status === 404) return waiting("The day has turned since this hand was dealt. Your answers are saved.", "Open today's hand", function () { fetchHand(); });
      waiting(r.network ? "You are offline. Your answers are saved, and the hand closes when you are back." : words(r), "Try again", finish);
    });
  }
  function names(list) { return list.length < 2 ? list.join("") : list.slice(0, -1).join(", ") + " and " + list[list.length - 1]; }
  // a reading is words: a value of any other kind, or one with a figure in it, is not printed
  function inWords(v) { return typeof v === "string" && !/\d/.test(v) ? v : ""; }
  function result() {
    var r = H.hand.result || {}, e = A.esc, html = "", st = r.stage, fed = r.stations_fed || [], full = r.instruments_completed || [];
    if (st && st.after) html += '<p class="hand-stage">' + (st.changed && st.before ? "Your soul has moved from <b>" + e(st.before) + "</b> to <b>" + e(st.after) + "</b>." : "Your soul: <b>" + e(st.after) + "</b>.") + "</p>";
    if (fed.length) html += "<p>These cards fed " + e(names(fed.map(function (s) { return s.name; }))) + ".</p>";
    html += '<div class="row hand-after"><button type="button" class="btn leaf" id="handSoul">See the soul</button>' +
      (H.hand.can_deal_next ? '<button type="button" class="btn aqua" id="handMore">Another hand</button>' : "") + "</div>" +
      '<p id="handMsg" role="status">' + (!H.hand.can_deal_next && H.hand.number >= H.hand.cap ? WORDS.cap : "") + "</p>";
    (r.groups_closed || []).forEach(function (g) {
      var band = g.reading && inWords(g.reading.band), text = g.reading && inWords(g.reading.text);
      if (g.reading && !band && !text) return;
      html += '<section class="hand-read"><h2>' + e(g.idea) + "</h2>" + (g.reading ? (band ? '<p class="hand-band">' + e(band) + "</p>" : "") + (text ? "<p>" + e(text) + "</p>" : "") : "<p>Too few of these cards were answered to read them together.</p>") + "</section>";
    });
    if (full.length) html += "<p>You have now answered all of " + e(names(full.map(function (x) { return x.title; }))) + ".</p>";
    $("#handResult").innerHTML = html;
    $("#handSoul").addEventListener("click", function () { A.soul(r.previous); });
    if ($("#handMore")) $("#handMore").addEventListener("click", another);
  }
  function another() {
    var b = this, h = H; b.disabled = true;
    A.api("POST", "/api/me/hand", {}).then(function (r) {
      if (H !== h || step !== end()) return;
      if (r.ok) { use(r.data); return go(0); }
      if (r.data && r.data.reason === "hand_open") return fetchHand();  // dealt already, on another device or by a lost reply: that hand
      b.disabled = !!(r.data && r.data.reason);
      $("#handMsg").textContent = words(r);
    });
  }

  // ---- what the outbox tells ----
  function synced(s) {
    sync = s;
    var el = $("#handSync"); if (el) el.textContent = s === "offline" ? "Offline: kept on this device" : s === "auth" ? "Sign in to keep saving" : "";
    if (H && step === end() && s !== "saving") finish();
  }
  function drained(sid) { if (H && H.hand.session_id === sid) finish(); }
  function stopped(sid, text) {  // the session takes no more answers
    if (sid === sentTo) sent = [];
    if (!H || H.hand.session_id !== sid) return;
    clearTimeout(timer); H = null; ctl = null;
    say("This hand has stopped", text, "Try again", function () { fetchHand(); });
  }
  function refused(sid, op, msg) {  // the server did not take this answer: the card is open again
    if (sid === sentTo) sent = sent.filter(function (o) { return key(o) !== key(op); });
    if (!H || H.hand.session_id !== sid) return;
    H.hand.cards.forEach(function (c) { if (isQuestion(c) && key(c) === key(op)) c.saved = null; });
    keep(); A.toast("An answer was not saved: " + (msg || "the server did not take it"));
    if (step === end() && H.hand.status !== "done") show(end());
  }

  function keydown(e) {
    if (!H || !$("#handCard") || !keysOn() || e.ctrlKey || e.metaKey || e.altKey || e.repeat || !$("#authSheet").hidden || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
    var act = { b: back, f: forward, s: setAside }[e.key.toLowerCase()];
    if (act) { e.preventDefault(); return act(); }
    if (/^[0-9]$/.test(e.key) && !leaving && A.finePointer() && ctl && ctl.pickKey && ctl.pickKey(e.key)) e.preventDefault();
  }

  // ---- the hands' place on Today (js/live/today.js): where the person is, and the way there ----
  function today(el) {
    if (!A.has()) return;
    el.innerHTML = '<div class="glass pad today-card"><h2>Your cards</h2><p></p><a class="btn leaf" href="#/hand">Go to your cards</a></div>';
    function tell(text) { el.querySelector("p").textContent = text; }
    // hand 1 is asked for by its number, which deals nothing; with that one done, the current hand is there to be read
    A.api("GET", "/api/me/hand?number=1").then(function (r) { return r.ok && r.data.status === "done" ? A.api("GET", "/api/me/hand") : r; }).then(function (r) {
      var h = r.data;
      if (r.status === 404) return tell("You have not drawn a hand today.");
      if (!r.ok) return tell(h.reason === "no_course" ? "Your course has not begun yet." : "");
      if (h.status === "done") return tell("You have finished " + plural(h.number, "hand", "hands") + " today." + (h.can_deal_next ? " Another can be drawn." : ""));
      var qs = h.cards.filter(isQuestion), unsent = A.unsent(h.session_id);
      tell("Hand " + h.number + " is open: " + qs.filter(function (c) { return c.saved || unsent.some(function (o) { return key(o) === key(c); }); }).length + " of " + qs.length + " cards done.");
    });
  }

  var api = {
    init: function (app) {
      A = app; window.MC.todayHands = today;
      document.addEventListener("keydown", keydown);
      window.addEventListener("online", finish);
      return render;
    },
    open: function () { location.hash = "#/hand"; },
    loopEnd: function () {},
    leave: function () { clearTimeout(timer); asked++; H = null; ctl = null; leaving = false; setPlay(false); A.idle($("#hand")); $("#hand").innerHTML = ""; },
    focus: function () { if (ctl) ctl.focus(); },
    say: say, settings: settings, synced: synced, drained: drained, refused: refused, stopped: stopped
  };
  return api;
})();
