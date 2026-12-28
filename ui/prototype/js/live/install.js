/* Install and reminders (docs/modules/reminders.md): registers the worker, offers install when the browser
   allows, and asks for the reminder (server/examrunner/push.py).
   One entry point for others: window.MCInstall.askReminder() opens the question in a sheet. The same choices
   are on the Profile screen. */
(function () {
  "use strict";
  var API = (window.MC_API_BASE || "").replace(/\/$/, "");
  var reg = null, prompt = null, card = null, sheet = null, opener = null, state = null, seen = "";

  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function token() { return load("mc-live-token"); }
  function req(method, path, body) {
    return fetch(API + path, { method: method, headers: { "Content-Type": "application/json", Authorization: "Bearer " + token() },
      body: body ? JSON.stringify(body) : undefined })
      .then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return /json/.test(r.headers.get("Content-Type")) ? r.json() : r.blob();
      });
  }
  function make(tag, cls, parent, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    if (tag === "button") e.type = "button";
    if (parent) parent.appendChild(e);
    return e;
  }
  function canPush() { return !!(reg && window.PushManager && window.Notification && state && state.vapid_public_key); }
  function keyBytes(b64) {
    var s = atob(b64.replace(/-/g, "+").replace(/_/g, "/"));
    return Uint8Array.from(s, function (c) { return c.charCodeAt(0); });
  }
  // never waits for ever on a push service that does not answer
  function subscribe() {
    var made = reg.pushManager.getSubscription().then(function (s) {
      return s || reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(state.vapid_public_key) });
    }).then(function (s) { return req("POST", "/api/me/push-subscriptions", s.toJSON()); });
    return Promise.race([made, new Promise(function (_, fail) { setTimeout(fail, 10000); })]);
  }

  // a choice is saved: others on the page hear of it
  function saved(s) { state = s; document.dispatchEvent(new CustomEvent("mc-reminder-saved")); }
  function turnOn(at, say) {
    // the permission is asked first, while the tap still counts
    var asked = canPush() ? Promise.resolve(Notification.requestPermission()) : Promise.resolve("unsupported");
    return asked.then(function (permission) {
      return req("PUT", "/api/me/reminder", { at: at, on: true }).then(function (s) {
        saved(s);
        if (permission !== "granted") {
          say("Saved. Add the calendar file to be reminded at this time.");
          return;
        }
        return subscribe().then(function () { say("Reminder on."); }, function () {
          say("Notifications could not be set up here. Add the calendar file to be reminded at this time.");
        });
      });
    }).catch(function () { say("That did not save. Try again in a moment.", true); });
  }
  function turnOff(say) {
    var gone = reg && reg.pushManager ? reg.pushManager.getSubscription().then(function (s) {
      if (!s) return;
      return req("DELETE", "/api/me/push-subscriptions", { endpoint: s.endpoint }).catch(function () {})
        .then(function () { return s.unsubscribe(); });
    }).catch(function () {}) : Promise.resolve();
    return gone.then(function () { return req("PUT", "/api/me/reminder", { on: false }); })
      .then(function (s) { saved(s); say("Reminder off."); }, function () { say("That did not save. Try again in a moment.", true); });
  }
  function calendar(at, say) {
    req("PUT", "/api/me/reminder", { at: at }).then(function (s) { saved(s); return req("GET", "/api/me/reminder.ics"); }).then(function (blob) {
      var a = make("a", "", document.body);
      a.href = URL.createObjectURL(blob); a.download = "reminder.ics"; a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
      say("Open the file to add it to your calendar.");
    }).catch(function () { say("The file could not be made. Try again in a moment.", true); });
  }

  // the reminder's controls, drawn into the Profile screen and into the sheet
  function form(box, id) {
    box.textContent = "";
    var field = make("div", "field", box);
    var label = make("label", "", field, "Remind me once a day at");
    var at = make("input", "input", field);
    at.type = "time"; at.id = label.htmlFor = id; at.value = state.at;
    var row = make("div", "row", box);
    var on = make("button", "btn leaf", row, state.on ? "Save" : "Remind me");
    var file = make("button", "btn pearl", row, "Calendar file");
    var refuse = !state.on && !state.saved && id === "rmAskAt";    // nothing chosen yet: the sheet lets the person say no
    var off = state.on || refuse ? make("button", "btn ghost", row, refuse ? "No, thanks" : "Turn off") : null;
    var note = make("p", "small muted", box);
    note.setAttribute("role", "status");
    // stay: a failure leaves the form as it is, with what the person chose
    function say(text, stay) {
      var inSheet = sheet && sheet.contains(box);
      if (!stay) draw(box === card.lastChild ? null : box);
      var n = box.querySelector("[role=status]");
      if (n) n.textContent = text;
      if (!stay && inSheet) sheet.querySelector("h2").focus({ preventScroll: true });    // the pressed button is gone
    }
    on.addEventListener("click", function () { if (at.value) turnOn(at.value, say); });
    file.addEventListener("click", function () { if (at.value) calendar(at.value, say); });
    if (off) off.addEventListener("click", function () {
      if (!refuse) return turnOff(say);
      req("PUT", "/api/me/reminder", { on: false }).then(function (s) { saved(s); draw(); shut(); },
        function () { say("That did not save. Try again in a moment.", true); });
    });
  }
  function draw(open) {
    if (!state || !card) return;
    card.hidden = false;
    form(card.lastChild, "rmAt");
    if (open) form(open, "rmAskAt");
  }
  function shut() {
    if (!sheet) return;
    sheet.remove(); sheet = null; document.body.classList.remove("sheet-open");
    // back to what opened it; when that has left the screen (the Homunculus's chip), to his figure
    var to = opener && opener.getClientRects().length ? opener : document.querySelector(".hg-fig");
    if (to) to.focus();
  }

  function askReminder() {
    if (!token()) return Promise.resolve();
    var from = document.activeElement;
    return req("GET", "/api/me/reminder").then(function (s) {
      state = s;
      shut();
      opener = from;
      sheet = make("div", "sheet-wrap", document.body);
      var panel = make("div", "sheet glass", sheet);
      panel.setAttribute("role", "dialog"); panel.setAttribute("aria-modal", "true"); panel.setAttribute("aria-labelledby", "h-remind");
      var head = make("h2", "", panel, "A daily reminder");
      head.id = "h-remind"; head.tabIndex = -1;
      form(make("div", "sheet-body", panel), "rmAskAt");
      make("button", "btn ghost", panel, "Close").addEventListener("click", shut);
      sheet.addEventListener("keydown", function (e) { if (e.key === "Escape") shut(); });
      document.body.classList.add("sheet-open");
      head.focus({ preventScroll: true });
    }).catch(function () {});
  }

  // on each visit (the server thins reminders from the last one), and when the sign-in changes
  function visit() {
    var now = token() + new Date().toDateString();
    var ask = document.getElementById("mcShareAsk");
    if (ask && token()) ask.remove();
    if (!token()) { seen = ""; state = null; shut(); if (card) card.hidden = true; return; }
    if (now === seen) return;
    seen = now;
    req("GET", "/api/me/reminder").then(function (s) {
      state = s;
      draw();
      // on, allowed, and the browser dropped or replaced the subscription: send the one it has now
      if (s.on && canPush() && Notification.permission === "granted") subscribe().catch(function () {});
    }).catch(function () { seen = ""; });
  }

  function askToSignIn() {
    var box = document.getElementById("signinBox");
    if (!box || document.getElementById("mcShareAsk")) return;
    var line = make("p", "small", null, "You need to sign in, then share that text again.");
    line.id = "mcShareAsk"; line.setAttribute("role", "status");
    box.insertBefore(line, box.firstChild);
  }
  // text shared to the app (the worker puts it in the fragment): kept for the signed-in person's journal, which opens
  function takeShared() {
    var m = /^#share=(.*)$/.exec(location.hash);
    if (!m) return;
    var text = "";
    try { text = decodeURIComponent(m[1]); } catch (e) { /* not ours */ }
    var subject = null;
    try { subject = token() && JSON.parse(load("mc-live-me")).subject_id; } catch (e) { /* nobody is signed in */ }
    if (text && subject) {
      try {
        var old = JSON.parse(load("mc-shared-text"));
        if (old && old.subject === subject) text = old.text + "\n" + text;
      } catch (e) { /* nothing kept yet */ }
      try { localStorage.setItem("mc-shared-text", JSON.stringify({ subject: subject, text: text })); } catch (e) { /* cannot be kept */ }
    } else if (text) askToSignIn();
    history.replaceState(null, "", location.pathname + location.search);
    location.hash = "#/journal";
  }

  var profile = document.querySelector('.screen[data-route="profile"]');
  if (profile) {
    var installBox = make("div", "glass pad", profile);
    installBox.style.marginTop = "16px"; installBox.hidden = true;
    var installButton = make("button", "btn aqua", installBox, "Install this app");
    installButton.addEventListener("click", function () {
      if (prompt) prompt.prompt();
      prompt = null; installBox.hidden = true;
    });
    window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); prompt = e; installBox.hidden = false; });
    window.addEventListener("appinstalled", function () { installBox.hidden = true; });
    card = make("div", "glass pad", profile);
    card.style.marginTop = "16px"; card.hidden = true;
    make("h2", "", card, "Reminder");
    make("div", "", card);
  }

  window.addEventListener("hashchange", function () { takeShared(); visit(); });
  document.addEventListener("visibilitychange", function () { if (!document.hidden) visit(); });
  if (navigator.serviceWorker) {
    navigator.serviceWorker.register("sw.js").then(function () { return navigator.serviceWorker.ready; })
      .then(function (r) { reg = r; seen = ""; visit(); })
      .catch(visit);    // no worker here: the calendar file still works
  } else visit();

  window.MCInstall = { askReminder: askReminder };
  takeShared();
})();
