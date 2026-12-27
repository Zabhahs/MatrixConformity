/* Install and reminders (docs/modules/reminders.md): registers the worker, offers install when the browser
   allows, and asks for the reminder (server/examrunner/push.py).
   One entry point for others: window.MCInstall.askReminder() opens the question in a sheet. The same choices
   are on the Profile screen. */
(function () {
  "use strict";
  var API = (window.MC_API_BASE || "").replace(/\/$/, "");
  var reg = null, prompt = null, card = null, sheet = null, state = null, seen = "";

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
    parent.appendChild(e);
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

  function turnOn(at, say) {
    // the permission is asked first, while the tap still counts
    var asked = canPush() ? Promise.resolve(Notification.requestPermission()) : Promise.resolve("unsupported");
    return asked.then(function (permission) {
      return req("PUT", "/api/me/reminder", { at: at, on: true }).then(function (s) {
        state = s;
        if (permission !== "granted") {
          say("Saved. Add the calendar file to be reminded at this time.");
          return;
        }
        return subscribe().then(function () { say("Reminder on."); }, function () {
          say("Notifications could not be set up here. Add the calendar file to be reminded at this time.");
        });
      });
    }).catch(function () { say("That did not save. Try again in a moment."); });
  }
  function turnOff(say) {
    var gone = reg && reg.pushManager ? reg.pushManager.getSubscription().then(function (s) {
      if (!s) return;
      return req("DELETE", "/api/me/push-subscriptions", { endpoint: s.endpoint }).catch(function () {})
        .then(function () { return s.unsubscribe(); });
    }).catch(function () {}) : Promise.resolve();
    return gone.then(function () { return req("PUT", "/api/me/reminder", { on: false }); })
      .then(function (s) { state = s; say("Reminder off."); }, function () { say("That did not save. Try again in a moment."); });
  }
  function calendar(at, say) {
    req("PUT", "/api/me/reminder", { at: at }).then(function (s) { state = s; return req("GET", "/api/me/reminder.ics"); }).then(function (blob) {
      var a = make("a", "", document.body);
      a.href = URL.createObjectURL(blob); a.download = "reminder.ics"; a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000);
      say("Open the file to add it to your calendar.");
    }).catch(function () { say("The file could not be made. Try again in a moment."); });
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
    var off = state.on ? make("button", "btn ghost", row, "Turn off") : null;
    var note = make("p", "small muted", box);
    note.setAttribute("role", "status");
    function say(text) { draw(box === card.lastChild ? null : box); var n = box.querySelector("[role=status]"); if (n) n.textContent = text; }
    on.addEventListener("click", function () { if (at.value) turnOn(at.value, say); });
    file.addEventListener("click", function () { if (at.value) calendar(at.value, say); });
    if (off) off.addEventListener("click", function () { turnOff(say); });
  }
  function draw(open) {
    if (!state || !card) return;
    card.hidden = false;
    form(card.lastChild, "rmAt");
    if (open) form(open, "rmAskAt");
  }
  function shut() { if (sheet) { sheet.remove(); sheet = null; document.body.classList.remove("sheet-open"); } }

  function askReminder() {
    if (!token()) return Promise.resolve();
    return req("GET", "/api/me/reminder").then(function (s) {
      state = s;
      shut();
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

  // text shared to the app (the worker puts it in the fragment): kept for the journal, which opens
  function takeShared() {
    var m = /^#share=(.*)$/.exec(location.hash);
    if (!m) return;
    var text = "";
    try { text = decodeURIComponent(m[1]); } catch (e) { /* not ours */ }
    try { if (text) localStorage.setItem("mc-shared-text", text); } catch (e) { /* cannot be kept */ }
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
  // where the browser has Background Sync, the worker says when the connection is back
  window.addEventListener("offline", function () {
    if (reg && reg.sync) reg.sync.register("mc-outbox").catch(function () {});
  });
  if (navigator.serviceWorker) {
    navigator.serviceWorker.addEventListener("message", function (e) {
      if (e.data && e.data.type === "mc-flush") window.dispatchEvent(new Event("online"));
    });
    navigator.serviceWorker.register("sw.js").then(function () { return navigator.serviceWorker.ready; })
      .then(function (r) { reg = r; seen = ""; visit(); })
      .catch(visit);    // no worker here: the calendar file still works
    navigator.serviceWorker.startMessages();
  } else visit();

  window.MCInstall = { askReminder: askReminder };
  takeShared();
})();
