/* The garden on Today: the two meters in words and the maxim of the day (the `garden` key of GET /api/me/today). */
window.MC.todayGarden = function (el, today) {
  "use strict";
  var g = today.garden, esc = window.MC.esc;
  if (!g) return;
  el.innerHTML = '<div class="glass pad today-card"><p>' + esc(g.meters.total.words) + "<br>" + esc(g.meters.streak.words) + "</p>" +
    (g.maxim ? '<p class="today-maxim">' + esc(g.maxim) + "</p>" : "") + "</div>";
};
