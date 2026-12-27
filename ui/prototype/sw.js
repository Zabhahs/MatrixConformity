/* The installed app's worker (docs/modules/reminders.md). Its scope is this folder.
   The page and its files: from the network, the cache when there is none. The API: never cached, except the day's
   screens (DAY below), kept per day and per sign-in. Outboxes stay with the page; the worker only wakes it.
   VERSION: change it and the old cache is dropped when the new worker takes over. */
"use strict";
var VERSION = "1";
var SHELL_CACHE = "mc-shell-" + VERSION;
var DAY = /\/api\/me\/(homunculus\/today|today|sky\/(babylonian|jyotish))$/;
var VIZ = "../../modules/visualizer/";
// live.html's own stylesheets and scripts are read from it at install; this is what it does not name
var SHELL = ["manifest.webmanifest", "fonts/mukta-300.woff2", "fonts/mukta-400.woff2", "fonts/mukta-600.woff2",
  "fonts/mukta-700.woff2", "icons/icon-192.png", "icons/icon-512.png", "icons/icon.svg"]
  .concat(["embed.js", "renderer.js", "gl.js", "geometry.js", "eye_moon_pattern.js", "homunculus.js"]
    .map(function (f) { return VIZ + "renderer/" + f; }))
  .concat(["afterimage_pass", "atmosphere_post", "firmament", "hologram_fragment", "metal_sheen", "ps1_vertex"]
    .map(function (f) { return VIZ + "shaders/" + f + ".glsl"; }));
function get(url) { return new Request(url, { cache: "reload" }); }

self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(SHELL_CACHE).then(function (c) {
    return fetch(get("live.html")).then(function (page) {
      if (!page.ok) throw new Error("live.html: " + page.status);
      return page.clone().text().then(function (html) {
        var named = [], re = /<(?:script|link)[^>]+(?:src|href)="((?:js|css)\/[^"]+)"/g, m;
        while ((m = re.exec(html))) named.push(m[1]);
        return Promise.all([c.put("live.html", page), c.addAll(SHELL.concat(named).map(get))]);
      });
    });
  }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf("mc-shell-") === 0 && k !== SHELL_CACHE; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

// network first; what came back is kept under `key`, and answers when the network does not
function fresh(request, cacheName, key) {
  return fetch(request).then(function (r) {
    if (!r.ok) return r;
    var copy = r.clone();
    return caches.open(cacheName).then(function (c) { return c.put(key, copy); }).catch(function () {}).then(function () { return r; });
  }, function (err) {
    return caches.open(cacheName).then(function (c) { return c.match(key); }).then(function (hit) {
      if (hit) return hit;
      throw err;
    });
  });
}
function dropDays(keep) {
  return caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf("mc-day-") === 0 && k !== keep; })
      .map(function (k) { return caches.delete(k); }));
  });
}
// a day's answer is kept under a digest of the sign-in, so another account on this device never gets it
function dayAnswer(request) {
  var d = new Date(), name = "mc-day-" + d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate();
  return crypto.subtle.digest("SHA-256", new TextEncoder().encode(request.headers.get("Authorization") || "")).then(function (h) {
    var who = Array.prototype.map.call(new Uint8Array(h), function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
    var url = new URL(request.url);
    url.searchParams.set("_who", who);
    return dropDays(name).then(function () { return fresh(request, name, url.href); });
  });
}
// signing out: this device stops getting the account's reminders and forgets the day's answers
function signOut(request) {
  var auth = request.headers.get("Authorization");
  var url = request.url.replace(/auth\/logout$/, "me/push-subscriptions");
  return Promise.resolve(self.registration.pushManager && self.registration.pushManager.getSubscription()).then(function (s) {
    if (!s) return;
    return fetch(url, { method: "DELETE", headers: { "Content-Type": "application/json", Authorization: auth },
      body: JSON.stringify({ endpoint: s.endpoint }) }).catch(function () {}).then(function () { return s.unsubscribe(); });
  }).catch(function () {}).then(function () { return dropDays(); }).then(function () { return fetch(request); });
}
// text shared to the installed app: handed to the page in the address fragment, which no server sees
function shared(request) {
  return request.formData().then(function (f) {
    var text = [f.get("title"), f.get("text"), f.get("url")].filter(Boolean).join("\n");
    return Response.redirect("live.html#share=" + encodeURIComponent(text), 303);
  });
}

self.addEventListener("fetch", function (e) {
  var request = e.request, url = new URL(request.url), scope = new URL(self.registration.scope);
  if (request.method === "POST" && url.origin === scope.origin && url.pathname === scope.pathname + "share") {
    e.respondWith(shared(request));
  } else if (request.method === "POST" && /\/api\/auth\/logout$/.test(url.pathname)) {
    e.respondWith(signOut(request));
  } else if (request.method !== "GET") {
    return;
  } else if (/\/api\//.test(url.pathname)) {
    if (DAY.test(url.pathname)) e.respondWith(dayAnswer(request));
  } else if (url.origin === scope.origin && (url.pathname.indexOf(scope.pathname) === 0 ||
      url.pathname.indexOf(new URL(VIZ, scope).pathname) === 0)) {
    e.respondWith(fresh(request, SHELL_CACHE, url.origin + url.pathname));
  }
});

// Background Sync, where the browser has it: the connection is back, so the open pages send their outboxes
self.addEventListener("sync", function (e) {
  e.waitUntil(self.clients.matchAll({ type: "window" }).then(function (all) {
    all.forEach(function (c) { c.postMessage({ type: "mc-flush" }); });
  }));
});

self.addEventListener("push", function (e) {
  var m = {};
  try { m = e.data.json(); } catch (err) { /* a push with no readable body */ }
  e.waitUntil(self.registration.showNotification(m.title || "MatrixConformity",
    { body: m.body || "", icon: "icons/icon-192.png", tag: "mc-reminder" }));
});
self.addEventListener("notificationclick", function (e) {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: "window" }).then(function (all) {
    return all.length ? all[0].focus() : self.clients.openWindow("live.html");
  }));
});
