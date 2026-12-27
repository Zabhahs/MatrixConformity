/* Prompts to explain conflicting answers (docs/design/daily-loop-api.md 7): the server's text, a short box each,
   any of them may be left empty. One entry point: MCReflect.show(prompts, sessionId, element), and .load(element)
   for the open ones from GET /api/me/prompts. Answers wait in the journal's outbox (journal.js, loaded first). */
(function () {
  "use strict";
  var J = window.MCJournal;

  function show(prompts, sessionId, el) {
    var path = "/api/exam-sessions/" + encodeURIComponent(sessionId) + "/explanations";
    var waiting = J.waiting().filter(function (x) { return x.path === path; }).map(function (x) { return x.body.id; });
    var open = (prompts || []).filter(function (p) { return !p.explanation && waiting.indexOf(p.id) < 0; });
    var typed = {};    // a redraw keeps what is half written
    Array.prototype.forEach.call(el.querySelectorAll("textarea"), function (t) { typed[t.getAttribute("data-prompt")] = t.value; });
    el.innerHTML = "";
    if (!open.length) return;
    var form = document.createElement("form");
    form.className = "glass pad";
    open.forEach(function (p, i) {
      var box = document.createElement("div"), label = document.createElement("label"), text = document.createElement("textarea");
      box.className = "field";
      text.id = "rfp-" + i; text.className = "input"; text.rows = 2; text.maxLength = 2000; text.style.width = "100%";
      text.setAttribute("data-prompt", p.id); text.value = typed[p.id] || "";
      label.htmlFor = text.id; label.textContent = p.text;
      box.appendChild(label); box.appendChild(text); form.appendChild(box);
    });
    form.insertAdjacentHTML("beforeend", '<button class="btn leaf" type="submit">Keep</button>');
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      open.forEach(function (p, i) {
        var text = form.querySelector("#rfp-" + i).value.trim();
        if (text) J.send({ path: path, body: { id: p.id, text: text }, title: p.text, text: text });
      });
      show(open, sessionId, el);    // the answered ones wait in the outbox now and leave this list
    });
    el.appendChild(form);
  }

  // nothing at all while the server has no such route (404); no connection: what is on the page stays
  function load(el) {
    J.req("GET", "/api/me/prompts").then(function (res) {
      if (res.ok) show(res.data.prompts, res.data.session_id, el);
      else if (res.status === 404) el.innerHTML = "";
    });
  }

  window.MCReflect = { show: show, load: load };
  var here = document.querySelector("[data-prompts]");    // the journal was drawn before this file loaded
  if (here && /^#\/?journal/.test(location.hash)) load(here);
})();
