/* #/today, the landing screen (docs/design/daily-loop-api.md §2.1): one call to /api/me/today. A missing key is
   a part not built yet and draws nothing. #todayHands is the hands' place: set MC.todayHands = function (el, today).
   #todayGarden is the garden's, filled the same way (js/live/garden-today.js). */
(function () {
  "use strict";
  var MC = window.MC, soul = null, tok = 0;
  var SKY = [["babylonian", "Today in the Babylonian sky"], ["jyotish", "Your Jyotish today"]];

  function drop() { tok++; if (soul) { soul.dispose(); soul = null; } }
  window.addEventListener("mc:route", function (e) { if (e.detail !== "today") drop(); });

  function soulHtml(s) {
    return '<div class="today-soul">' + (s.stage ?
      '<div class="viewport glass"><div class="tank"><canvas role="img" aria-label="Soul image"></canvas></div></div>' +
      "<p><b>Stage: " + MC.esc(s.stage) + "</b>" + (s.moved_since_yesterday ? "<br>It took shape since yesterday" : "") + "</p>" +
      '<p class="small muted" data-soulmsg role="status"></p><a class="btn pearl small" href="#/soul">See the soul</a>' :
      '<p class="glass pad">Nothing to show yet: add <a href="#/birth">birth data</a> or take <a href="#/exams">an exam</a> first.</p>') + "</div>";
  }
  // reduced: the renderer draws one still frame and idles; the living view stays on the Soul tab
  function drawSoul(body) {
    var canvas = body.querySelector(".today-soul canvas"), msg = body.querySelector("[data-soulmsg]"), mine = tok;
    if (!canvas) return;
    MC.api("GET", "/api/me/scene").then(function (r) {
      if (mine !== tok) return;
      if (!r.ok) { msg.textContent = MC.errText(r); return; }
      return window.Soul.mount(canvas, r.data, { reduced: true }).then(function (ctl) {
        if (mine !== tok) ctl.dispose(); else soul = ctl;
      });
    }).catch(function (e) { msg.textContent = "The soul could not be drawn here (" + (e && e.message || e) + ")."; });
  }
  function skyHtml(sky) {
    return SKY.map(function (k) {
      var c = sky[k[0]];
      if (!c) return "";
      var head = "<h2>" + k[1] + "</h2>";
      if (c.ready) return '<a class="glass pad today-card" href="#/sky/' + k[0] + '">' + head + "<p>" + MC.esc(c.summary) + "</p></a>";
      if (c.reason === "birth_time_and_place_needed")
        return '<a class="glass pad today-card" href="#/birth">' + head + "<p>Add your birth time and place</p></a>";
      return '<a class="glass pad today-card" href="#/sky/' + k[0] + '">' + head + "<p>Not available right now.</p></a>";
    }).join("");
  }
  function draw(body, t) {
    drop();
    body.innerHTML = '<div class="today">' + (t.soul ? soulHtml(t.soul) : "") + '<div id="todayHands"></div><div id="todayGarden"></div>' +
      (t.sky ? skyHtml(t.sky) : "") +
      (t.nudge ? '<a class="glass pad today-card today-nudge" href="' + MC.esc(t.nudge.href) + '">' + MC.esc(t.nudge.text) + "</a>" : "") + "</div>";
    if (MC.todayHands) MC.todayHands(body.querySelector("#todayHands"), t);
    if (MC.todayGarden) MC.todayGarden(body.querySelector("#todayGarden"), t);
    drawSoul(body);
  }

  MC.screen("today", "Today", function (body) {
    drop();
    var zone = Intl.DateTimeFormat().resolvedOptions().timeZone, path = "/api/me/today";
    function show(t) { draw(body, t); }
    MC.load(body, zone ? path + "?tz=" + encodeURIComponent(zone) : path, show, function (r) {
      // a zone the server does not know (400): the day is read in the stored zone instead
      if (r.status === 400 && zone) MC.load(body, path, show);
    });
  });
})();
