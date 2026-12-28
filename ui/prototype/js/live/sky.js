/* #/sky/babylonian and #/sky/jyotish (docs/design/daily-loop-api.md §2.3): one component draws both cards. */
(function () {
  "use strict";
  var MC = window.MC;
  var TITLES = { babylonian: "Today in the Babylonian sky", jyotish: "Your Jyotish today" };
  var BACK = '<p><a class="btn pearl small" href="#/today">Back to Today</a></p>';

  function card(c) {
    var e = MC.esc;
    return BACK + '<div class="sky-head"><p><b>' + e(c.summary) + "</b></p>" +
      '<p class="small muted">' + e(c.local_date) + (c.computed_for && c.computed_for.name ? " · " + e(c.computed_for.name) : "") + "</p></div>" +
      (c.kind === "jyotish" ? '<p>Your period dates move with your birth time.</p><p><a class="btn pearl" href="#/birth/verified">Time from a record</a></p>' : "") +
      '<div class="stack">' + (c.sections || []).map(function (s) {
        return '<section class="glass pad"><h2>' + e(s.title) + '</h2><dl class="sky-facts">' + s.facts.map(function (f) {
          return "<dt>" + e(f.label) + "</dt><dd>" + e(f.value) + (f.note ? '<span class="small dim">' + e(f.note) + "</span>" : "") + "</dd>";
        }).join("") + "</dl></section>";
      }).join("") + "</div>" +
      ((c.insights || []).length ? '<h2 class="sky-insights">Insights</h2><div class="grid c2">' + c.insights.map(MC.insightCard).join("") + "</div>" : "");
  }
  function refusal(r) {
    var reason = r.data && r.data.reason;
    if (reason === "birth_time_and_place_needed")
      return BACK + '<div class="glass pad"><p>This card needs your birth time and place.</p><a class="btn leaf" href="#/birth">Add your birth time and place</a></div>';
    if (reason === "engine_unavailable")
      return BACK + '<div class="glass pad"><p role="alert">The sky cannot be worked out on this server right now.</p><button class="btn pearl" type="button" data-retry>Retry</button></div>';
  }

  MC.screen("sky", "Sky", function (body, parts, h1) {
    var kind = parts[1];
    if (!TITLES.hasOwnProperty(kind)) return MC.go("today");
    function name(title) { h1.textContent = title; document.title = title + " · MatrixConformity"; }
    name(TITLES[kind]);
    MC.load(body, "/api/me/sky/" + kind, function (c) { name(c.title); body.innerHTML = card(c); }, refusal);
  });
})();
