/* The journal, as a book: a one-line prompt and a page to write on, the pages written (newest first), search, and
   bringing in notes from files or an iPhone Shortcut (server/examrunner/journal.py).
   One entry point: MCJournal.mount(element). It reads the sign-in from where live.js keeps it, and draws again each
   time the address is #/journal.
   An entry written is kept on this device first (localStorage "mc-journal-outbox:<subject>") and sent in order, with
   retry, as live.js does with answers; its op_id makes a repeated send harmless. */
(function () {
  "use strict";
  var API = (window.MC_API_BASE || "").replace(/\/$/, "");
  var IMPORT = "/api/me/journal/import", MAX_FILE = 23 * 1024 * 1024;  // as base64, under the server's 32 MB
  var root = null, subject = null, entries = [], more = false, query = "", memory = {}, sending = false, timer = 0, searchTimer = 0, seq = 0;

  function $(s) { return root.querySelector(s); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function token() { return load("mc-live-token"); }
  function who() { try { return JSON.parse(load("mc-live-me")).subject_id; } catch (e) { return null; } }
  function uuid() { return window.crypto && crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2); }

  // never rejects: no connection or a timeout is {status: 0}
  function req(method, path, body, timeout) {
    var h = { "Content-Type": "application/json", Authorization: "Bearer " + token() };
    var ctl = window.AbortController ? new AbortController() : null;
    var t = ctl && setTimeout(function () { ctl.abort(); }, timeout || 20000);
    return fetch(API + path, { method: method, headers: h, body: body ? JSON.stringify(body) : undefined, signal: ctl ? ctl.signal : undefined })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (d) { clearTimeout(t); return { status: r.status, ok: r.ok, data: d }; });
      }).catch(function () { clearTimeout(t); return { status: 0, ok: false, data: {} }; });
  }
  function why(res) {
    if (!res.status) return "No connection. Check your network and try again.";
    if (res.status === 401) return "Your sign-in has ended. Reload this page and sign in again.";
    if (res.status >= 500) return "Something went wrong on the server. Try again in a moment.";
    return res.data.error || "request failed (" + res.status + ")";
  }
  function say(sel, text) { var el = $(sel); if (el) el.textContent = text || ""; }
  // signed out: the pages leave the screen. A sign-in that only ran out keeps "mc-live-me", and what is half written.
  function forget() {
    if (!root || subject === null || who()) return;
    ++seq; clearTimeout(searchTimer); subject = null; entries = []; more = false; query = ""; root.innerHTML = "";
  }

  // ---- outbox ------------------------------------------------------------------------------------
  function outbox() {
    if (memory[subject]) return memory[subject];
    try { return JSON.parse(load("mc-journal-outbox:" + subject)) || []; } catch (e) { return []; }
  }
  function keep(list) {
    var key = "mc-journal-outbox:" + subject;
    try {
      if (list.length) localStorage.setItem(key, JSON.stringify(list)); else localStorage.removeItem(key);
      delete memory[subject];
    } catch (e) { memory[subject] = list; say("[data-write-note]", "This device cannot store the entry: keep this page open until it is saved."); }
  }
  function flush() {
    if (sending || !root || !token() || !subject || subject !== who()) return;
    var item = outbox().filter(function (x) { return !x.error; })[0];
    if (!item) return;
    sending = true; clearTimeout(timer);
    var owner = subject;
    req("POST", "/api/me/journal", { op_id: item.op_id, text: item.text, title: item.title, at: item.at }).then(function (res) {
      sending = false;
      if (subject !== owner) return flush();
      if (res.ok) {
        keep(outbox().filter(function (x) { return x.op_id !== item.op_id; }));
        fetchList(); flush();
      } else if (!res.status || res.status === 429 || res.status >= 500) {
        timer = setTimeout(flush, 15000);
      } else if (res.status === 401) {
        say("[data-write-note]", why(res));
      } else {   // refused: kept here, with the reason, and the ones behind it still go
        keep(outbox().map(function (x) { if (x.op_id === item.op_id) x.error = why(res); return x; }));
        draw(); flush();
      }
    });
  }

  // ---- the pages ---------------------------------------------------------------------------------
  function when(e) {
    var m = /^(\d+)-(\d+)-(\d+)T(\d+):(\d+)/.exec(e.local || "");
    if (!m) return "";
    var d = new Date(Date.UTC(+m[1], m[2] - 1, +m[3], +m[4], +m[5])), o = { timeZone: "UTC", weekday: "short", day: "numeric", month: "long", year: "numeric" };
    if (!e.time_inferred) { o.hour = "2-digit"; o.minute = "2-digit"; }
    return d.toLocaleString(undefined, o);
  }
  function page(head, title, text, foot) {
    return '<article class="page"><p class="caption">' + esc(head) + "</p>" + (title ? "<h3>" + esc(title) + "</h3>" : "") +
      '<p class="page-text">' + esc(text) + "</p>" + foot + "</article>";
  }
  function button(attr, id, label) { return '<button class="btn ghost small" type="button" data-' + attr + '="' + esc(id) + '">' + label + "</button> "; }
  function draw() {
    var waiting = query ? [] : outbox().slice().reverse();
    var html = waiting.map(function (x) {
      return page(x.error ? "Not saved: " + x.error : "Waiting to be saved", x.title, x.text,
        x.error ? button("retry", x.op_id, "Try again") + button("drop", x.op_id, "Delete") : "");
    }).join("");
    html += entries.map(function (e) {
      return page(when(e) + (e.kind === "written" ? "" : " · " + (e.kind === "import" ? "brought in" : e.kind)), e.title, e.text,
        button("del", e.id, "Delete"));
    }).join("");
    $("[data-pages]").innerHTML = html || '<p class="muted">' + (query ? "No page holds those words." : "No pages yet.") + "</p>";
    $("[data-more]").classList.toggle("live-hidden", !more);
  }
  function fetchList(older) {
    var n = ++seq, q = query;
    var path = "/api/me/journal?offset=" + (older ? entries.length : 0) + (q ? "&q=" + encodeURIComponent(q) : "");
    return req("GET", path).then(function (res) {
      if (n !== seq) return;
      say("[data-list-note]", res.ok ? "" : why(res));
      if (res.ok) { entries = older ? entries.concat(res.data.entries) : res.data.entries; more = res.data.more; }
      else if (q) { entries = []; more = false; }
      draw();
    });
  }

  // ---- bringing notes in -------------------------------------------------------------------------
  function readFile(file) {
    return new Promise(function (done, fail) {
      var r = new FileReader();
      r.onload = function () { done({ name: file.name, modified: file.lastModified, data: String(r.result).split(",")[1] || "" }); };
      r.onerror = fail;
      r.readAsDataURL(file);
    });
  }
  function importFiles(files) {
    var added = 0, already = 0, problems = [], note = "[data-import-note]", owner = subject;
    var chain = Array.prototype.reduce.call(files, function (p, file) {
      return p.then(function () {
        if (subject !== owner) return;    // signed out or another account: nothing more is sent
        if (file.size > MAX_FILE) { problems.push(file.name + ": larger than 23 MB"); return; }
        say(note, "Bringing in " + file.name + " …");
        return readFile(file).then(function (f) {
          return req("POST", IMPORT, { files: [f] }, 300000).then(function (res) {
            if (!res.ok) { problems.push(file.name + ": " + why(res)); return; }
            added += res.data.added; already += res.data.already;
            res.data.skipped.forEach(function (s) { problems.push(s.file + ": " + s.why); });
          });
        }, function () { problems.push(file.name + ": could not be read"); });
      });
    }, Promise.resolve());
    chain.then(function () {
      if (subject !== owner) return;
      say(note, added + " added, " + already + " already there." + (problems.length ? " Left out: " + problems.join("; ") + "." : ""));
      $("[data-files]").value = "";
      fetchList();
    });
  }
  function tokens() {
    return req("GET", "/api/me/journal/tokens").then(function (res) {
      if (!res.ok) { say("[data-token-note]", why(res)); return; }
      if (!$("[data-tokens]")) return;
      $("[data-tokens]").innerHTML = res.data.tokens.filter(function (t) { return !t.revoked_at; }).map(function (t) {
        return '<p class="row between"><span>Token made ' + esc(t.created_at.slice(0, 10)) + "</span>" + button("revoke", t.id, "Revoke") + "</p>";
      }).join("");
    });
  }

  // ---- drawing the book --------------------------------------------------------------------------
  function frame() {
    root.innerHTML = '<div class="journal stack">' +
      '<form class="glass pad" data-write><div class="page">' +
      '<div class="field"><label for="jnText">What stayed with you today?</label><textarea class="input" id="jnText" rows="5" required></textarea></div>' +
      '<div class="field"><label for="jnTitle">Title, if you like</label><input class="input" id="jnTitle" autocomplete="off"></div>' +
      '<button class="btn leaf" type="submit">Keep this page</button><p class="small muted" data-write-note role="status"></p></div></form>' +
      '<div class="glass pad"><div class="field"><label for="jnFind">Search your pages</label><input class="input" id="jnFind" type="search" autocomplete="off"></div>' +
      '<p class="small muted" data-list-note role="status"></p><div class="pages" data-pages></div>' +
      '<button class="btn pearl small live-hidden" type="button" data-more>Older pages</button></div>' +
      '<div class="glass pad stack"><details><summary>Bring in notes from files</summary>' +
      '<p class="small muted">Markdown, text, web pages, Day One, Google Keep (the Takeout ZIP) and Evernote (.enex).</p>' +
      '<input type="file" data-files multiple aria-label="Files to bring in" accept=".md,.markdown,.txt,.html,.htm,.json,.jsonl,.xml,.enex,.zip">' +
      '<p class="small muted" data-import-note role="status"></p></details>' +
      '<details data-shortcut><summary>Send notes from an iPhone Shortcut</summary>' +
      '<p class="small muted">A token lets a Shortcut add to your journal and nothing else. The Shortcut sends a POST to ' +
      "<code>" + esc((API || location.origin) + IMPORT) + "</code> with the header <code>Authorization: Bearer (the token)</code> and a JSON body with " +
      "<code>text</code> and, if you like, <code>title</code> and <code>date</code>.</p>" +
      '<button class="btn pearl small" type="button" data-new-token>Make a token</button><p data-token-note role="status"></p><div data-tokens></div></details></div></div>';

    $("[data-write]").addEventListener("submit", function (ev) {
      ev.preventDefault();
      var text = $("#jnText").value.trim();
      if (!text || !subject) return;
      say("[data-write-note]", "");
      keep(outbox().concat({ op_id: uuid(), text: text, title: $("#jnTitle").value.trim(), at: new Date().toISOString() }));
      $("#jnText").value = ""; $("#jnTitle").value = "";
      query = ""; $("#jnFind").value = "";
      draw(); flush();
    });
    $("#jnFind").addEventListener("input", function () {
      query = this.value.trim(); clearTimeout(searchTimer); searchTimer = setTimeout(function () { fetchList(); }, 250);
    });
    $("[data-more]").addEventListener("click", function () { fetchList(true); });
    $("[data-files]").addEventListener("change", function () { importFiles(this.files); });
    $("[data-shortcut]").addEventListener("toggle", function () { if (this.open) tokens(); });
    $("[data-new-token]").addEventListener("click", function () {
      req("POST", "/api/me/journal/tokens", {}).then(function (res) {
        if (!$("[data-token-note]")) return;
        $("[data-token-note]").innerHTML = res.ok ? "Copy it now, it is not shown again: <code>" + esc(res.data.token) + "</code>" : esc(why(res));
        tokens();
      });
    });
    root.querySelector(".journal").addEventListener("click", function (ev) {
      var b = ev.target.closest("button"), d = b && b.dataset;
      if (!d) return;
      if (d.retry) { keep(outbox().map(function (x) { if (x.op_id === d.retry) delete x.error; return x; })); draw(); flush(); }
      else if (d.drop && window.confirm("Delete this page?")) { keep(outbox().filter(function (x) { return x.op_id !== d.drop; })); draw(); }
      else if (d.del && window.confirm("Delete this page?")) req("DELETE", "/api/me/journal?id=" + d.del).then(function (res) {
        if (res.ok) fetchList(); else say("[data-list-note]", why(res));
      });
      else if (d.revoke) req("DELETE", "/api/me/journal/tokens?id=" + d.revoke).then(function (res) {
        say("[data-token-note]", res.ok ? "Revoked." : why(res)); tokens();
      });
    });
  }
  function shown() { return /^#\/?journal/.test(location.hash); }
  function refresh() {
    if (!root || !token()) return;
    if (who() !== subject) { subject = who(); entries = []; more = false; query = ""; frame(); draw(); }  // another account: nothing of the last one stays
    fetchList(); flush();
  }
  window.MCJournal = {
    mount: function (element) {
      root = element; subject = null;
      window.addEventListener("hashchange", function () { forget(); if (shown()) refresh(); });
      window.addEventListener("storage", forget);    // signed out in another tab
      window.addEventListener("online", function () { flush(); if (shown()) refresh(); });
      // on the journal now, or with pages from an earlier visit still waiting to go
      if (shown() || (who() && load("mc-journal-outbox:" + who()))) refresh();
    }
  };
  var here = document.querySelector("[data-journal]");
  if (here) window.MCJournal.mount(here);
})();
