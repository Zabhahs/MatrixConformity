/* What a screen in js/live/ needs from the live page. Load order in live.html: soul.js, this file, the screen
   files, live.js. A screen file only registers itself here; live.js routes to it and fills in api, esc, errText,
   busy, idle, toast, go, me(), insightCard and reducedMotion, so use them inside the render, not at load time.

     MC.screen("hand", "Your hand", function (body, parts, h1) {
       MC.load(body, "/api/me/hands", function (data) { body.innerHTML = ...; });
     });

   The route is #/<name>[/...], parts is the hash split at "/". live.js focuses the h1 and names the document
   after it when the route changes. */
(function () {
  "use strict";
  var MC = window.MC = {
    screens: {},
    screen: function (name, title, render) {
      var s = document.createElement("section");
      s.className = "screen"; s.setAttribute("data-route", name); s.setAttribute("aria-labelledby", "h-" + name);
      s.innerHTML = '<div class="screen-head"><div><h1 id="h-' + name + '"></h1></div></div><div></div>';
      var h1 = s.querySelector("h1"), body = s.lastChild;
      h1.textContent = title;
      document.getElementById("main").appendChild(s);
      MC.screens[name] = function (parts) { render(body, parts, h1); };
    },
    // one GET into el: skeleton, then draw(data); on failure the message and Retry. fail(res) may give other HTML.
    load: function (el, path, draw, fail) {
      var tok = el.mcTok = (el.mcTok || 0) + 1;
      MC.busy(el, 6);
      MC.api("GET", path).then(function (r) {
        if (el.mcTok !== tok) return;  // a later load owns the element
        MC.idle(el);
        if (r.ok) return draw(r.data);
        var html = fail && fail(r);
        if (el.mcTok !== tok) return;  // fail() started another load
        el.innerHTML = html || '<div class="glass pad"><p role="alert">' + MC.esc(MC.errText(r)) +
          '</p><button class="btn pearl" type="button" data-retry>Retry</button></div>';
        var b = el.querySelector("[data-retry]");
        if (b) b.addEventListener("click", function () { MC.load(el, path, draw, fail); });
      });
    }
  };
})();
