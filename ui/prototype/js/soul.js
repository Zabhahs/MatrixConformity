/* The soul viewport.

   Soul.mount(canvas, scene, opts) runs the WebGL soul renderer (modules/visualizer/renderer,
   through Soul.embedRenderer) and, where WebGL2 is missing or the renderer cannot start, the
   Canvas 2D view below on the same scene. Both are driven through one controller.

   The 2D view (Soul.create) follows docs/visualizer/clarity-and-scene.md: a translucent membrane
   blob that is pushed from inside, takes the shape of a figure, melts and shakes the melt off,
   with frequency and depth set by fidelity; the sky in real time at the observer's place (blue by
   day, golden at sunrise and sunset, near-black teal at night, the same palette and weights as the
   renderer, implementation_plan.md "style.time_of_day"); the armillary standing huge on the horizon
   behind the soul, red by day and gold at night; the scene's dasha halos, lagna rim light, Moon and
   Ketu; and the familiar beside the soul. Without a scene it draws the engine's documented example
   chart (docs/visualizer/skybox.md section 10). */
(function () {
  "use strict";

  var TAU = Math.PI * 2;
  function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function smoothstep(e0, e1, x) { var t = clamp((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t); }
  function hexA(hex, a) {
    var n = parseInt(hex.slice(1), 16);
    return "rgba(" + (n >> 16 & 255) + "," + (n >> 8 & 255) + "," + (n & 255) + "," + a + ")";
  }
  // seeded random so the sky is the same every load
  function rng(seed) { return function () { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; }

  // emergence stages (clarity-and-scene.md 3.2)
  var STAGES = [
    { name: "membrane", from: 0.00 }, { name: "struggle", from: 0.10 }, { name: "melt", from: 0.25 },
    { name: "shake_off", from: 0.45 }, { name: "figure", from: 0.65 }, { name: "manifest", from: 0.85 }
  ];
  // share of time held, read off the stage table (neutral demeanour)
  var HELD = [[0, .01], [.1, .02], [.3, .04], [.4, .19], [.5, .58], [.6, .88], [.7, .97], [.85, 1]];
  function heldShare(f) {
    for (var i = 1; i < HELD.length; i++) if (f <= HELD[i][0]) {
      var a = HELD[i - 1], b = HELD[i]; return lerp(a[1], b[1], (f - a[0]) / (b[0] - a[0]));
    }
    return 1;
  }
  function derive(f) {
    var curve = smoothstep(0.05, 0.85, f);
    var stage = 0; for (var i = 0; i < STAGES.length; i++) if (f >= STAGES[i].from) stage = i;
    var lo = STAGES[stage].from, hi = stage < 5 ? STAGES[stage + 1].from : 1;
    return {
      total: f, curve: curve, stage: stage, stageName: STAGES[stage].name,
      emergence: stage + (stage < 5 ? (f - lo) / (hi - lo) : Math.min(1, (f - lo) / 0.15)),
      form_resolution: 0.15 + 0.85 * curve,
      translucency: 1 - 0.85 * curve,
      afterimage: 0.9 - 0.7 * curve,
      vertex_snap: Math.round(64 * Math.pow(2, 4 * curve)),
      sheen: 0.1 + 0.9 * smoothstep(0.1, 0.9, f),
      saturation: 0.2 + 0.8 * curve,
      sound_focus: curve,
      lowpass_hz: 300 * Math.pow(2, 5.4 * curve),
      voice_count: 1 + Math.floor(4 * curve),
      detune_cents: 25 * (1 - curve),
      pulse_jitter_ms: 150 * (1 - curve),
      attempt_limit: clamp(1 + Math.round(6 * f), 1, 7),
      held: heldShare(f)
    };
  }

  // ---- the figure as a radial function, built once from a few capsules (units of R, y down)
  function capsule(px, py, ax, ay, bx, by, r) {
    var vx = bx - ax, vy = by - ay, wx = px - ax, wy = py - ay;
    var t = clamp((wx * vx + wy * vy) / (vx * vx + vy * vy || 1), 0, 1);
    var dx = wx - vx * t, dy = wy - vy * t; return Math.sqrt(dx * dx + dy * dy) - r;
  }
  var PARTS = [
    [0, -1.02, 0, -1.02, 0.27], [0, -0.8, 0, -0.6, 0.11], [-0.4, -0.5, 0.4, -0.5, 0.15],
    [0, -0.45, 0, 0.3, 0.33], [-0.2, 0.36, 0.2, 0.36, 0.24],
    [-0.5, -0.45, -0.66, 0.42, 0.11], [0.5, -0.45, 0.66, 0.42, 0.11],
    [-0.17, 0.45, -0.24, 1.3, 0.13], [0.17, 0.45, 0.24, 1.3, 0.13]
  ];
  function inside(x, y) {
    for (var i = 0; i < PARTS.length; i++) { var p = PARTS[i]; if (capsule(x, y, p[0], p[1], p[2], p[3], p[4]) < 0) return true; }
    return false;
  }
  var N = 140, FIG = new Float32Array(N);
  (function () {
    for (var i = 0; i < N; i++) {
      var a = i / N * TAU, ca = Math.cos(a), sa = Math.sin(a), far = 0.2;
      for (var d = 0.02; d < 1.8; d += 0.01) if (inside(ca * d, sa * d)) far = d;
      FIG[i] = far;
    }
  })();

  // emergence point (0-6, the renderer's scale) <-> fidelity (0-1, derive above), stage by stage
  function emergenceFor(f) { return clamp(derive(clamp(f, 0, 1)).emergence, 0, 5.99); }
  function fidelityFor(e) {
    e = clamp(e, 0, 5.99);
    var i = Math.floor(e), u = e - i, lo = STAGES[i].from;
    return i < 5 ? lerp(lo, STAGES[i + 1].from, u) : Math.min(1, lo + 0.15 * u);
  }

  // ---- the example chart's sky (skybox.md section 10): used when no scene is given
  var SKY = {
    domeTint: "#2e3a7a",                              // 8% toward the Saturn lustre
    lagna: "#8fb9b5",                                 // Meena, sea-pale: dawn and rim light
    key: "#2e3a7a", keyI: 0.65,                       // Saturn nilanjana, 0.55 + 0.1 (pd merged)
    shift: "#efe8ff", shiftOn: true,                  // Mars antardasha halo, lightning
    moonTheta: 40, moonLit: 0.23, moonWaxing: true, ketuTheta: 240, ghost: true,
    observer: null, familiar: true, familiarColour: "#f4f4f0",
    grahas: [257.4, 314.0, 114.7]                     // Sun, Moon, Ketu longitudes: orbs on the armillary
  };
  function get(o, path, d) {
    var parts = path.split("."); for (var i = 0; i < parts.length; i++) { if (o == null) return d; o = o[parts[i]]; }
    return o == null ? d : o;
  }
  // the sky to draw, read from a scene (scene.sky, scene.familiar), else the example chart
  function skyFrom(scene) {
    if (!scene || !scene.sky) return SKY;
    var sk = scene.sky, gr = sk.graha || {}, ad = get(sk, "dasha.ad_halo", null), md = get(sk, "dasha.md_halo", null);
    var lons = []; for (var k in gr) if (gr[k] && typeof gr[k].lon === "number") lons.push(gr[k].lon);
    return {
      domeTint: get(sk, "light.key.colour", SKY.domeTint),
      lagna: get(sk, "horizon_glow.colour", get(sk, "light.rim.colour", SKY.lagna)),
      key: md && md.colour || get(sk, "light.key.colour", SKY.key),
      keyI: (md && md.intensity != null ? md.intensity : 0.45) + 0.2,
      shift: ad && ad.colour || SKY.shift, shiftOn: !!(ad && ad.visible !== false),
      moonTheta: get(sk, "graha.Moon.theta", SKY.moonTheta), moonLit: get(sk, "moon.illumination", SKY.moonLit),
      moonWaxing: get(sk, "moon.waxing", true), ketuTheta: get(sk, "graha.Ketu.theta", null),
      ghost: !!get(sk, "saturn.ghost.visible", false),
      observer: get(sk, "observer", null),
      familiar: get(scene, "familiar.present", true) !== false, familiarColour: get(scene, "familiar.colour", SKY.familiarColour),
      grahas: lons
    };
  }

  // ---- real-time sky (implementation_plan.md, "style.time_of_day" and "style.armillary")
  var TOD = {
    sky_zenith: ["#2f6fb0", "#2a3f6a", "#03060c"], sky_horizon: ["#9cc3dc", "#e0a070", "#0b1a22"],
    fog_near: ["#6f93a6", "#4d6b6b", "#08151a"], fog_mid: ["#86a9bd", "#738f99", "#0f2229"], fog_far: ["#b7d0de", "#e6b37a", "#142c35"],
    star_visibility: [0, 0.25, 1]
  };
  var ARM = { colour_day: "#b3261e", colour_night: "#e8b44a", emissive_day: 1.2, emissive_night: 3.0, breath_hz: 0.08, breath_depth: 0.12 };
  var PHASES = ["day", "golden", "night"];
  // a value of style.time_of_day, read as {phase: {key}}, {key: {phase}} or {key: [d, g, n]}, else the defaults
  function todValue(tod, key, i) {
    var ph = PHASES[i];
    if (tod && tod[ph] && tod[ph][key] != null && typeof tod[ph][key] !== "object") return tod[ph][key];
    if (tod && Array.isArray(tod[key]) && tod[key].length === 3) return tod[key][i];
    if (tod && tod[key] && tod[key][ph] != null) return tod[key][ph];
    return TOD[key][i];
  }
  function rgb(hex) { var n = parseInt(String(hex).slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
  function css(c, a) { return "rgba(" + Math.round(c[0]) + "," + Math.round(c[1]) + "," + Math.round(c[2]) + "," + (a == null ? 1 : a) + ")"; }
  function mixRgb(a, b, t) { return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)]; }
  function blend3(tod, key, w) {
    var c = [0, 0, 0]; for (var i = 0; i < 3; i++) { var v = rgb(todValue(tod, key, i)); c[0] += v[0] * w[i]; c[1] += v[1] * w[i]; c[2] += v[2] * w[i]; }
    return c;
  }
  // the Sun's altitude in degrees (NOAA solar position, simplified) at a place and time
  function sunAltitude(date, lat, lon) {
    var rad = Math.PI / 180, jd = date.getTime() / 864e5 + 2440587.5, T = (jd - 2451545) / 36525;
    var L0 = (280.46646 + T * (36000.76983 + T * 0.0003032)) % 360, M = 357.52911 + T * (35999.05029 - 0.0001537 * T);
    var e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T), Mr = M * rad;
    var C = Math.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T)) + Math.sin(2 * Mr) * (0.019993 - 0.000101 * T) + Math.sin(3 * Mr) * 0.000289;
    var om = (125.04 - 1934.136 * T) * rad, lam = (L0 + C - 0.00569 - 0.00478 * Math.sin(om)) * rad;
    var eps = (23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60 + 0.00256 * Math.cos(om)) * rad;
    var dec = Math.asin(Math.sin(eps) * Math.sin(lam)), y = Math.pow(Math.tan(eps / 2), 2), L = L0 * rad;
    var eot = 4 / rad * (y * Math.sin(2 * L) - 2 * e * Math.sin(Mr) + 4 * e * y * Math.sin(Mr) * Math.cos(2 * L) - 0.5 * y * y * Math.sin(4 * L) - 1.25 * e * e * Math.sin(2 * Mr));
    var mins = date.getUTCHours() * 60 + date.getUTCMinutes() + date.getUTCSeconds() / 60;
    var tst = ((mins + eot + 4 * lon) % 1440 + 1440) % 1440, ha = (tst / 4 - 180) * rad, la = lat * rad;
    var cz = Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos(ha);
    return 90 - Math.acos(clamp(cz, -1, 1)) / rad;
  }
  // day, golden and night weights from the real Sun. With no known place, the device's own UTC
  // offset gives the longitude (15 degrees an hour) at latitude 45, as the renderer does.
  function timeOfDay(observer, date) {
    date = date || new Date();
    var lat = observer && typeof observer.lat === "number" ? observer.lat : 45;
    var lon = observer && typeof observer.lon === "number" ? observer.lon : -date.getTimezoneOffset() / 4;
    var a = sunAltitude(date, lat, lon);
    var night = 1 - smoothstep(-8, -2, a), day = smoothstep(8, 18, a);
    return { sunAltitude: a, day: day, golden: Math.max(0, 1 - night - day), night: night };
  }
  // a word for the HUD: the phase with the largest weight
  function phaseName(t) {
    if (!t) return "";
    return t.night >= t.day && t.night >= t.golden ? "night" : t.day >= t.golden ? "day" : "golden";
  }

  function create(canvas, opts) {
    opts = opts || {};
    var ctx = canvas.getContext("2d");
    var sky = document.createElement("canvas"), sctx = sky.getContext("2d");
    var W = 0, H = 0, dpr = 1, R = 0, cx = 0, cy = 0, horizon = 0;
    var scene = opts.scene || null, SK = skyFrom(scene), observer = opts.observer || SK.observer;
    var clock = typeof opts.clock === "function" ? opts.clock : function () { return new Date(); };
    var f0 = opts.fidelity != null ? opts.fidelity : scene && get(scene, "clarity.emergence", null) != null ? fidelityFor(scene.clarity.emergence) : 0.757;
    var p = derive(f0);
    var t = 0, last = 0, raf = 0, paused = !!opts.paused, reduced = !!opts.reduced, running = true;
    var pushes = [], nextPush = 0.5;
    var cyc = { phase: "blob", t: 0, dur: 1.5, melt: 0, mix: 0, depth: 0 };
    var stars = [], rand = rng(20261210);
    var familiar = { x: 0, y: 0, show: opts.familiar !== false && SK.familiar };
    var pts = new Float32Array(N * 2);
    var tod = timeOfDay(observer, clock()), arm = { x: 0, y: 0, r: 0 };

    function resize() {
      var r = canvas.getBoundingClientRect();
      dpr = Math.min(2, window.devicePixelRatio || 1);
      W = Math.max(50, Math.round(r.width * dpr)); H = Math.max(50, Math.round(r.height * dpr));
      canvas.width = W; canvas.height = H; sky.width = W; sky.height = H;
      R = Math.min(W, H) * (opts.hero ? 0.25 : 0.2);
      cx = W * (opts.hero ? 0.5 : 0.46); cy = H * (opts.hero ? 0.55 : 0.52);
      horizon = H * 0.84;
      buildStars(); paintSky(); frame(0, true);
    }

    function buildStars() {
      var sky_detail = 0.8 * 1.0 + 0.2 * p.curve;   // clarity.jyotish taken as high
      var count = Math.round(300 + 9700 * sky_detail * sky_detail);
      count = Math.min(count, Math.round(W * H / (opts.hero ? 260 : 700)));  // a 2D canvas cannot draw them all
      stars = []; rand = rng(20261210);
      for (var i = 0; i < count; i++) stars.push([rand() * W, rand() * horizon, rand() * rand() * 1.4 + 0.3, rand()]);
    }

    function polar(theta, dist) { // theta degrees, 0 = right, 90 = up, around the soul
      var a = theta * Math.PI / 180; return [cx + Math.cos(a) * dist, cy - Math.sin(a) * dist];
    }

    // the armillary: the chart's sphere as rings, standing on the horizon behind the soul, its
    // lower part sunk into the haze; red against the day sky, gold at night
    function paintArmillary(w) {
      var st = get(scene, "style.armillary", {}) || {};
      var cd = rgb(st.colour_day || ARM.colour_day), cn = rgb(st.colour_night || ARM.colour_night);
      var nightish = w.night + 0.5 * w.golden, col = mixRgb(cd, cn, nightish);
      var glow = lerp(st.emissive_day || ARM.emissive_day, st.emissive_night || ARM.emissive_night, nightish) / ARM.emissive_night;
      var r = Math.min(W * 0.75, H * 0.9), ax = W * 0.5, ay = horizon - r * 0.1;
      arm.x = ax; arm.y = ay; arm.r = r;
      // the glow through the fog
      var g = sctx.createRadialGradient(ax, ay, r * 0.1, ax, ay, r * 1.25);
      g.addColorStop(0, css(col, 0.22 * glow)); g.addColorStop(0.6, css(col, 0.1 * glow)); g.addColorStop(1, css(col, 0));
      sctx.fillStyle = g; sctx.fillRect(0, 0, W, H);
      var rings = [ // [rx, ry, rotation, weight]: meridian, horizon, prime vertical, equator, ecliptic, two house circles
        [1, 1, 0, 1], [1, 0.13, 0, 1], [0.3, 1, 0, 1], [1, 0.36, -0.42, 1], [1, 0.46, 0.3, 1], [0.68, 1, 0, 0.5], [0.88, 1, 0, 0.5]
      ];
      // the sidereal spin turns the prime vertical and house circles slowly with the real clock
      var spin = ((clock().getTime() / 86164091) % 1) * TAU;
      sctx.save(); sctx.lineCap = "round";
      sctx.shadowColor = css(col, 0.8); sctx.shadowBlur = (6 + 12 * nightish) * dpr;
      for (var i = 0; i < rings.length; i++) {
        var q = rings[i], rx = q[0] === 1 ? r : r * (0.04 + q[0] * Math.abs(Math.cos(spin + i * 0.7)));
        sctx.lineWidth = Math.max(1, r * (q[3] === 1 ? 0.007 : 0.0035));
        // far away: the haze takes part of it, less of it at night when it glows through the gloam
        sctx.strokeStyle = css(mixRgb(col, [255, 255, 255], 0.12 * nightish), (q[3] === 1 ? 0.5 : 0.3) * (0.6 + 0.4 * glow));
        sctx.beginPath(); sctx.ellipse(ax, ay, rx, r * q[1], q[2], 0, TAU); sctx.stroke();
      }
      // grahas as small orbs on the ecliptic ring
      sctx.fillStyle = css(mixRgb(col, [255, 255, 255], 0.5), 0.9);
      for (var k = 0; k < SK.grahas.length; k++) {
        var a = SK.grahas[k] * Math.PI / 180 + spin, ex = Math.cos(a) * r, ey = Math.sin(a) * r * 0.46;
        var x = ax + ex * Math.cos(0.3) - ey * Math.sin(0.3), y = ay + ex * Math.sin(0.3) + ey * Math.cos(0.3);
        sctx.beginPath(); sctx.arc(x, y, Math.max(2, r * 0.014), 0, TAU); sctx.fill();
      }
      sctx.restore();
    }

    function paintSky() {
      tod = timeOfDay(observer, clock());
      var w = [tod.day, tod.golden, tod.night], T = get(scene, "style.time_of_day", null);
      var zen = blend3(T, "sky_zenith", w), hor = blend3(T, "sky_horizon", w);
      var fn = blend3(T, "fog_near", w), fm = blend3(T, "fog_mid", w), ff = blend3(T, "fog_far", w);
      var starVis = 0; for (var i = 0; i < 3; i++) starVis += w[i] * todValue(T, "star_visibility", i);
      var g = sctx.createLinearGradient(0, 0, 0, H);
      g.addColorStop(0, css(zen)); g.addColorStop(0.84, css(hor)); g.addColorStop(1, css(fn));
      sctx.globalAlpha = 1; sctx.fillStyle = g; sctx.fillRect(0, 0, W, H);
      sctx.fillStyle = hexA(SK.domeTint, 0.08); sctx.fillRect(0, 0, W, H);
      // stars, as the night allows
      if (starVis > 0.01) for (var s = 0; s < stars.length; s++) {
        var st = stars[s]; sctx.fillStyle = "rgba(223,232,255," + (0.25 + st[3] * 0.6) * starVis + ")";
        sctx.fillRect(st[0], st[1], st[2] * dpr * 0.7, st[2] * dpr * 0.7);
      }
      // key light: the mahadasha lord's halo from its natal place (upper left), radius 40 degrees
      var k = polar(140, Math.max(W, H) * 0.42), rg = sctx.createRadialGradient(k[0], k[1], 0, k[0], k[1], Math.max(W, H) * 0.45);
      rg.addColorStop(0, hexA(SK.key, Math.min(0.6, 0.45 * SK.keyI))); rg.addColorStop(1, hexA(SK.key, 0));
      sctx.fillStyle = rg; sctx.fillRect(0, 0, W, H);
      // antardasha halo, 22 degrees
      if (SK.shiftOn) {
        var m = polar(65, Math.max(W, H) * 0.36), mg = sctx.createRadialGradient(m[0], m[1], 0, m[0], m[1], Math.max(W, H) * 0.16);
        mg.addColorStop(0, hexA(SK.shift, 0.20)); mg.addColorStop(1, hexA(SK.shift, 0));
        sctx.fillStyle = mg; sctx.fillRect(0, 0, W, H);
      }
      paintArmillary({ day: tod.day, golden: tod.golden, night: tod.night });
      // far fog where the sky meets the land: the armillary's lower part sinks into it
      var fb = sctx.createLinearGradient(0, horizon - H * 0.32, 0, horizon);
      fb.addColorStop(0, css(ff, 0)); fb.addColorStop(1, css(ff, 0.7));
      sctx.fillStyle = fb; sctx.fillRect(0, horizon - H * 0.32, W, H * 0.32);
      // lagna dawn behind the soul (rim light), on the horizon
      var lg = sctx.createRadialGradient(cx, horizon, 0, cx, horizon, Math.max(W, H) * 0.42);
      lg.addColorStop(0, hexA(SK.lagna, 0.38)); lg.addColorStop(0.5, hexA(SK.lagna, 0.10)); lg.addColorStop(1, hexA(SK.lagna, 0));
      sctx.fillStyle = lg; sctx.fillRect(0, 0, W, H);
      // Sade Sati setting: Saturn's ghost ring on the horizon behind the soul
      if (SK.ghost) {
        sctx.strokeStyle = "rgba(160,175,230,0.16)"; sctx.lineWidth = 1.5 * dpr;
        sctx.beginPath(); sctx.ellipse(cx, horizon, R * 2.2, R * 0.38, 0, 0, TAU); sctx.stroke();
      }
      // the land in fog: mid and near fog, thicker at low form resolution; the armillary's foot sinks into it
      var hz = sctx.createLinearGradient(0, horizon - H * 0.12, 0, H);
      hz.addColorStop(0, css(fm, 0)); hz.addColorStop(0.35, css(fm, 0.55 + 0.3 * (1 - p.form_resolution))); hz.addColorStop(1, css(fn, 0.95));
      sctx.fillStyle = hz; sctx.fillRect(0, horizon - H * 0.12, W, H);
      // Moon: its phase from the scene, brighter as the night deepens
      var mo = polar(SK.moonTheta, Math.min(W, H) * 0.48), mr = Math.max(5, R * 0.11), moonA = 0.35 + 0.65 * (tod.night + 0.5 * tod.golden);
      var lit = clamp(SK.moonLit, 0, 1), side = SK.moonWaxing ? 1 : -1, dark = css(mixRgb(zen, [20, 26, 44], 0.6 * (tod.night + 0.5 * tod.golden)));
      sctx.save(); sctx.globalAlpha = moonA;
      sctx.beginPath(); sctx.arc(mo[0], mo[1], mr, 0, TAU); sctx.clip();
      sctx.fillStyle = lit < 0.5 ? dark : "#eef1f6"; sctx.fill();
      // the terminator as an offset disc: lit crescent (under half) or dark bite (over half)
      sctx.beginPath(); sctx.arc(mo[0] - side * mr * 2 * (lit < 0.5 ? 1 - lit : lit) * (lit < 0.5 ? -1 : 1), mo[1], mr, 0, TAU);
      sctx.fillStyle = lit < 0.5 ? "#eef1f6" : dark; sctx.fill();
      sctx.restore();
      // Ketu: dark ring below the horizon
      if (SK.ketuTheta != null) {
        var ke = polar(SK.ketuTheta, Math.min(W, H) * 0.5);
        sctx.strokeStyle = "rgba(0,0,0,0.5)"; sctx.lineWidth = 3 * dpr; sctx.beginPath(); sctx.arc(ke[0], Math.min(H - 8 * dpr, ke[1]), R * 0.14, 0, TAU); sctx.stroke();
      }
    }
    // the sky follows the real clock: repaint every 30 seconds
    var skyTimer = setInterval(function () { if (running && W) { paintSky(); if (paused) frame(performance.now(), true); } }, 30000);

    // ---- the struggle cycle (simplified)
    function stepCycle(dt) {
      var c = cyc, f = p.total, h = p.held;
      c.t += dt;
      var holdDur = 1.2 + 9 * p.curve, blobDur = clamp(holdDur * (1 - h) / Math.max(h, 0.03), 0.5, 7);
      if (c.t >= c.dur) {
        c.t = 0;
        if (c.phase === "blob") { c.phase = "forming"; c.dur = 1.0 - 0.4 * p.curve; }
        else if (c.phase === "forming") { c.phase = "hold"; c.dur = f < 0.25 ? 0.5 : holdDur * (0.7 + Math.random() * 0.6); }
        else if (c.phase === "hold") { c.phase = "melt"; c.dur = 1.2; c.depth = f < 0.45 ? 1 : f < 0.65 ? 0.5 : f < 0.85 ? 0.22 : 0.1; }
        else if (c.phase === "melt") {
          var recover = clamp((f - 0.25) * 2.5, 0, 1);
          if (Math.random() < recover) { c.phase = "shake"; c.dur = 0.6; } else { c.phase = "slump"; c.dur = 1.1; }
        }
        else if (c.phase === "shake") { c.phase = "hold"; c.dur = holdDur * (0.5 + Math.random() * 0.5); }
        else { c.phase = "blob"; c.dur = blobDur * (0.6 + Math.random() * 0.8); }
      }
      var u = clamp(c.t / c.dur, 0, 1), e = u * u * (3 - 2 * u);
      var target = Math.min(1, 0.25 + p.form_resolution);       // how far a form resolves out of the blob
      if (c.phase === "blob") { c.mix = 0; c.melt = 0; }
      else if (c.phase === "forming") { c.mix = target * e; c.melt = 0; }
      else if (c.phase === "hold") { c.mix = target; c.melt = 0; }
      else if (c.phase === "melt") { c.mix = target * (1 - 0.35 * c.depth * e); c.melt = c.depth * e; }
      else if (c.phase === "shake") { c.mix = target * (1 - 0.35 * c.depth * (1 - e)); c.melt = c.depth * (1 - e); }
      else { c.mix = target * (1 - 0.35 * c.depth) * (1 - e); c.melt = c.depth * (1 - e * 0.5); }
    }

    function stepPushes(dt) {
      var f = p.total, rate = (31 + 4 * Math.min(f, 0.25) / 0.25) / 60;
      var active = cyc.phase === "blob" || f < 0.45;
      nextPush -= dt;
      if (active && nextPush <= 0 && !reduced) {
        pushes.push({ a: Math.random() * TAU, t: 0, d: 0.9 + Math.random() * 0.5, f: 0.18 + Math.random() * 0.22 + 0.15 * Math.min(1, f / 0.25), w: 0.22 - 0.08 * Math.min(1, f / 0.25) });
        nextPush = (1 / rate) * (0.4 + Math.random() * 1.2);
      }
      for (var i = pushes.length - 1; i >= 0; i--) { pushes[i].t += dt; if (pushes[i].t > pushes[i].d) pushes.splice(i, 1); }
    }

    function shape() {
      var mix = cyc.mix, melt = cyc.melt, snap = Math.max(0.5, 512 / p.vertex_snap) * dpr;
      for (var i = 0; i < N; i++) {
        var a = i / N * TAU;
        var rb = 1 + 0.06 * Math.sin(3 * a + t * 0.7) + 0.04 * Math.sin(5 * a - t * 1.1) + 0.025 * Math.sin(7 * a + t * 1.9);
        for (var j = 0; j < pushes.length; j++) {
          var q = pushes[j], u = q.t / q.d, env = u < 0.3 ? u / 0.3 : 1 - (u - 0.3) / 0.7;
          var da = Math.atan2(Math.sin(a - q.a), Math.cos(a - q.a));
          rb += q.f * env * Math.exp(-(da * da) / (2 * q.w * q.w));
          if (p.total > 0.1) rb += 0.05 * q.f * env * Math.exp(-((da - 0.12) * (da - 0.12)) / 0.002) * 3; // knuckle
        }
        var rf = FIG[i] * 0.95;
        var r = lerp(rb, rf, mix) * R;
        var x = Math.cos(a) * r, y = Math.sin(a) * r;
        if (melt > 0) {
          var below = clamp((y / R + 0.6) / 1.8, 0, 1);
          y += melt * R * (0.25 + 0.55 * below) * (0.75 + 0.25 * Math.sin(a * 9 + t * 2.3));
          x *= 1 + melt * 0.25 * below;
        }
        if (cyc.phase === "shake") x += Math.sin(t * 50) * R * 0.02 * (1 - cyc.t / cyc.dur);
        if (p.total > 0.65 && !reduced) x += Math.sin(t * 0.9 + a) * R * 0.004; // waver
        x = Math.round((cx + x) / snap) * snap; y = Math.round((cy + y) / snap) * snap;
        pts[i * 2] = x; pts[i * 2 + 1] = y;
      }
    }

    function pathPts(c) {
      c.beginPath();
      var n = N, x0 = (pts[(n - 1) * 2] + pts[0]) / 2, y0 = (pts[(n - 1) * 2 + 1] + pts[1]) / 2;
      c.moveTo(x0, y0);
      for (var i = 0; i < n; i++) {
        var j = (i + 1) % n, mx = (pts[i * 2] + pts[j * 2]) / 2, my = (pts[i * 2 + 1] + pts[j * 2 + 1]) / 2;
        c.quadraticCurveTo(pts[i * 2], pts[i * 2 + 1], mx, my);
      }
      c.closePath();
    }

    function drawSoul() {
      var alpha = 0.32 + 0.6 * (1 - p.translucency), sat = p.saturation;
      // body: lead (Saturn) with iron (Mars) toward the lit side, near grey at low saturation
      var g = ctx.createRadialGradient(cx - R * 0.35, cy - R * 0.55, R * 0.1, cx, cy, R * 1.6);
      var lead = [122, 132, 160], iron = [150, 138, 136], grey = [128, 132, 140];
      function mixc(c) { return [lerp(grey[0], c[0], sat) | 0, lerp(grey[1], c[1], sat) | 0, lerp(grey[2], c[2], sat) | 0]; }
      var l = mixc(lead), ir = mixc(iron);
      g.addColorStop(0, "rgba(" + (l[0] + 70) + "," + (l[1] + 70) + "," + (l[2] + 70) + "," + alpha + ")");
      g.addColorStop(0.45, "rgba(" + l[0] + "," + l[1] + "," + l[2] + "," + alpha * 0.85 + ")");
      g.addColorStop(1, "rgba(" + ir[0] * 0.4 + "," + ir[1] * 0.4 + "," + ir[2] * 0.5 + "," + alpha * 0.55 + ")");
      pathPts(ctx); ctx.fillStyle = g; ctx.fill();
      // someone inside: a faint figure pressing out while the membrane holds
      if (cyc.mix < 0.5) {
        ctx.save(); pathPts(ctx); ctx.clip();
        ctx.globalAlpha = 0.16 * (1 - cyc.mix * 2);
        ctx.fillStyle = "#0b1020";
        ctx.beginPath();
        for (var i = 0; i < N; i++) {
          var a = i / N * TAU, r = FIG[i] * R * 0.72; var x = cx + Math.cos(a) * r + Math.sin(t * 0.8) * R * 0.05, y = cy + Math.sin(a) * r;
          i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
        }
        ctx.closePath(); ctx.fill(); ctx.restore();
      }
      // metal sheen on the rim: sharpness from clarity.sheen
      ctx.save();
      pathPts(ctx);
      ctx.lineWidth = (1 + 2.5 * p.sheen) * dpr;
      var sg = ctx.createLinearGradient(cx - R, cy - R, cx + R, cy + R);
      sg.addColorStop(0, "rgba(200,210,240," + (0.35 + 0.5 * p.sheen) + ")");
      sg.addColorStop(0.55, "rgba(143,185,181," + (0.25 + 0.5 * p.sheen) + ")");
      sg.addColorStop(1, "rgba(194,80,60," + (0.15 + 0.35 * p.sheen) + ")");
      ctx.strokeStyle = sg; ctx.shadowColor = "rgba(143,185,181,0.8)"; ctx.shadowBlur = (24 - 18 * p.sheen) * dpr;
      ctx.stroke(); ctx.restore();
      // specular highlight from the key light (upper left)
      ctx.save(); pathPts(ctx); ctx.clip();
      var hg = ctx.createRadialGradient(cx - R * 0.45, cy - R * 0.75, 0, cx - R * 0.45, cy - R * 0.75, R * (0.9 - 0.4 * p.sheen));
      hg.addColorStop(0, "rgba(230,236,255," + (0.18 + 0.3 * p.sheen) + ")"); hg.addColorStop(1, "rgba(230,236,255,0)");
      ctx.fillStyle = hg; ctx.fillRect(cx - R * 2, cy - R * 2, R * 4, R * 4); ctx.restore();
    }

    // The familiar (docs/visualizer/familiar.md; section 10 is the example chart's white tigress),
    // lying still in front of the soul and facing it, breathing with it, in its coat colour.
    function drawFamiliar() {
      if (!familiar.show) return;
      var s = R * (opts.hero ? 0.34 : 0.36);
      var fx = cx + R * (opts.hero ? 1.05 : 1.25), fy = cy + R * 1.18;
      var breath = reduced ? 0 : Math.sin(t * 1.1) * 0.025;
      familiar.x = fx; familiar.y = fy; familiar.r = s * 1.6;
      var vis = 0.3 + 0.7 * p.curve;
      ctx.save();
      ctx.translate(fx, fy); ctx.scale(1, 1 + breath);
      // shadow on the ground
      ctx.fillStyle = "rgba(0,0,0,0.25)"; ctx.beginPath(); ctx.ellipse(s * 0.2, s * 0.42, s * 1.5, s * 0.16, 0, 0, TAU); ctx.fill();
      var g = ctx.createLinearGradient(0, -s * 0.6, 0, s * 0.5);
      var fc = rgb(SK.familiarColour || "#f4f4f0");
      g.addColorStop(0, css(mixRgb(fc, [255, 255, 255], 0.3), 0.95 * vis)); g.addColorStop(1, css(mixRgb(fc, [140, 160, 185], 0.35), 0.75 * vis));
      ctx.fillStyle = g; ctx.shadowColor = "rgba(223,232,255,0.7)"; ctx.shadowBlur = 14 * dpr;
      // tail
      ctx.beginPath(); ctx.moveTo(s * 1.25, s * 0.2);
      ctx.bezierCurveTo(s * 1.9, s * 0.35, s * 1.9, -s * 0.15 + Math.sin(t * 0.7) * s * 0.08, s * 1.6, -s * 0.2);
      ctx.lineWidth = s * 0.13; ctx.lineCap = "round"; ctx.strokeStyle = "rgba(235,240,250," + (0.85 * vis) + ")"; ctx.stroke();
      // body, lying: a long low shape
      ctx.beginPath(); ctx.ellipse(s * 0.35, s * 0.08, s * 1.0, s * 0.36, 0, 0, TAU); ctx.fill();
      // forelegs stretched toward the soul
      ctx.beginPath(); ctx.ellipse(-s * 0.75, s * 0.33, s * 0.42, s * 0.09, 0, 0, TAU); ctx.fill();
      // head, raised and turned toward the soul (left)
      ctx.beginPath(); ctx.ellipse(-s * 0.62, -s * 0.18, s * 0.34, s * 0.3, -0.1, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.ellipse(-s * 0.9, -s * 0.08, s * 0.16, s * 0.13, 0, 0, TAU); ctx.fill();
      // ears
      ctx.beginPath(); ctx.moveTo(-s * 0.78, -s * 0.38); ctx.lineTo(-s * 0.7, -s * 0.58); ctx.lineTo(-s * 0.58, -s * 0.42); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-s * 0.48, -s * 0.42); ctx.lineTo(-s * 0.38, -s * 0.6); ctx.lineTo(-s * 0.3, -s * 0.36); ctx.fill();
      ctx.shadowBlur = 0;
      // stripes, faint at low clarity
      ctx.strokeStyle = "rgba(40,48,72," + (0.45 * p.curve) + ")"; ctx.lineWidth = s * 0.05;
      for (var i = 0; i < 6; i++) { var x = -s * 0.25 + i * s * 0.26; ctx.beginPath(); ctx.moveTo(x, -s * 0.26); ctx.quadraticCurveTo(x + s * 0.08, -s * 0.05, x - s * 0.02, s * 0.12); ctx.stroke(); }
      // eye toward the soul
      ctx.fillStyle = "rgba(143,185,181,0.95)"; ctx.beginPath(); ctx.ellipse(-s * 0.74, -s * 0.22, s * 0.045, s * 0.03, 0, 0, TAU); ctx.fill();
      ctx.restore();
    }

    function frame(now, force) {
      if (!running) return;
      var dt = last && now > last ? Math.min(0.05, (now - last) / 1000) : 0.016; if (!force) last = now;
      if (paused && !force) { raf = 0; return; }
      if (!paused) { t += dt * (reduced ? 0.2 : 1); stepPushes(dt); stepCycle(dt * (reduced ? 0.25 : 1)); }
      // afterimage: draw the sky over the last frame with partial alpha so the soul smears
      ctx.globalAlpha = force ? 1 : clamp(1 - p.afterimage * 0.8, 0.2, 1);
      ctx.drawImage(sky, 0, 0);
      ctx.globalAlpha = 1;
      // twinkle a few stars
      var starVis = tod.night + 0.25 * tod.golden;
      if (!reduced && starVis > 0.05) for (var i = 0; i < 24 && i < stars.length; i++) {
        var s = stars[Math.abs(i * 37 + Math.floor(t * 2)) % stars.length];
        ctx.fillStyle = "rgba(255,255,255," + (0.4 + 0.5 * Math.abs(Math.sin(t * 3 + i))) * starVis + ")"; ctx.fillRect(s[0], s[1], 1.6 * dpr, 1.6 * dpr);
      }
      shape(); drawSoul(); drawFamiliar();
      if (!paused && !force) raf = requestAnimationFrame(frame);
    }

    var ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(resize) : null;
    if (ro) ro.observe(canvas); else window.addEventListener("resize", resize);
    resize();
    raf = requestAnimationFrame(frame);

    return {
      derive: derive,
      params: function () { return p; },
      setFidelity: function (f) { p = derive(clamp(f, 0, 1)); buildStars(); paintSky(); if (paused) frame(performance.now(), true); },
      setScene: function (sc) {
        scene = sc || null; SK = skyFrom(scene); observer = opts.observer || SK.observer;
        familiar.show = opts.familiar !== false && SK.familiar;
        if (opts.fidelity == null && get(scene, "clarity.emergence", null) != null) p = derive(fidelityFor(scene.clarity.emergence));
        buildStars(); paintSky(); if (paused) frame(performance.now(), true);
      },
      setObserver: function (o) { observer = o || SK.observer; paintSky(); if (paused) frame(performance.now(), true); },
      timeOfDay: function () { return tod; },
      setPaused: function (b) { paused = b; last = 0; if (!b && !raf) raf = requestAnimationFrame(frame); },
      setReduced: function (b) { reduced = b; },
      isPaused: function () { return paused; },
      regionAt: function (clientX, clientY) {
        var r = canvas.getBoundingClientRect(), x = (clientX - r.left) * dpr, y = (clientY - r.top) * dpr;
        var dx = x - cx, dy = y - cy, d = Math.sqrt(dx * dx + dy * dy);
        if (familiar.show && Math.hypot(x - familiar.x, y - familiar.y) < familiar.r) return "familiar";
        var i = Math.round(((Math.atan2(dy, dx) + TAU) % TAU) / TAU * N) % N;
        var edge = Math.hypot(pts[i * 2] - cx, pts[i * 2 + 1] - cy);
        if (Math.abs(d - edge) < 10 * dpr) return "metal";
        if (d < edge) return "form";
        var mo = polar(SK.moonTheta, Math.min(W, H) * 0.48); if (Math.hypot(x - mo[0], y - mo[1]) < R * 0.4) return "base";
        var m = polar(65, Math.max(W, H) * 0.36); if (SK.shiftOn && Math.hypot(x - m[0], y - m[1]) < Math.max(W, H) * 0.14) return "shift";
        if (y > horizon - H * 0.05) return "base";
        var da = Math.hypot(x - arm.x, y - arm.y);
        if (Math.abs(da - arm.r) < arm.r * 0.08 || (da < arm.r && Math.abs(y - arm.y) < arm.r * 0.18)) return "armillary";
        return "sky";
      },
      still: function () { return canvas.toDataURL("image/png"); },
      stop: function () { running = false; cancelAnimationFrame(raf); clearInterval(skyTimer); if (ro) ro.disconnect(); else window.removeEventListener("resize", resize); }
    };
  }

  // Hook for the WebGL soul renderer (modules/visualizer/renderer). Loads it on demand and plays a
  // scene.json on the given canvas; resolves to its controller (setEmergence, setScene, play, pause,
  // dispose). opts.rendererBase is the renderer folder relative to this page.
  function embedRenderer(canvas, sceneOrUrl, opts) {
    opts = opts || {};
    var base = opts.rendererBase || "../../modules/visualizer/renderer/";
    var url = new URL(base + "embed.js", document.baseURI).href;
    return import(url).then(function (m) { return m.mountSoul(canvas, sceneOrUrl, opts); });
  }

  // ---- one controller over both views

  var webgl2 = null;
  function hasWebGL2() {
    if (webgl2 !== null) return webgl2;
    try {
      var c = document.createElement("canvas"), gl = window.WebGL2RenderingContext ? c.getContext("webgl2") : null;
      webgl2 = !!gl;
      var lose = gl && gl.getExtension("WEBGL_lose_context"); if (lose) lose.loseContext();
    } catch (e) { webgl2 = false; }
    return webgl2;
  }
  function loadScene(sceneOrUrl) {
    if (typeof sceneOrUrl !== "string") return Promise.resolve(sceneOrUrl || null);
    return fetch(sceneOrUrl).then(function (r) { if (!r.ok) throw new Error("scene: HTTP " + r.status); return r.json(); });
  }

  // The renderer, wrapped. Reduced motion runs its clock at a fifth of real time.
  function glView(canvas, scene, opts) {
    var reduced = !!opts.reduced, ctl = null, observer = opts.observer || null;
    // fit "cover": fill the viewport and crop, rather than letterbox (asked of the renderer)
    var mopts = { paused: !!opts.paused, fit: "cover", onFrame: function (dt, t) { if (reduced && ctl && ctl.playing) ctl.time = t - 0.8 * dt; } };
    if (opts.emergence !== undefined) mopts.emergence = opts.emergence;
    ["observer", "clock", "rendererBase", "shaderBase"].forEach(function (k) { if (opts[k] != null) mopts[k] = opts[k]; });
    return embedRenderer(canvas, scene, mopts).then(function (c) {
      ctl = c;
      return {
        kind: "webgl", canvas: canvas, controller: c,
        setScene: function (sc) { scene = sc; c.setScene(sc); },
        setEmergence: function (e) { c.setEmergence(e == null ? null : clamp(e, 0, 5.99)); },
        emergence: function () { return c.emergence(); },
        stage: function () { return c.stage(); },
        play: function () { c.play(); }, pause: function () { c.pause(); },
        get playing() { return c.playing; },
        setReduced: function (b) { reduced = !!b; },
        regionAt: function (x, y) { return typeof c.regionAt === "function" ? c.regionAt(x, y) : null; },
        timeOfDay: function () {
          if (typeof c.timeOfDay === "function") return c.timeOfDay();
          return timeOfDay(observer || get(scene, "sky.observer", null), opts.clock ? opts.clock() : new Date());
        },
        setObserver: function (o) { observer = o || null; if (typeof c.setObserver === "function") c.setObserver(o); },
        // the drawing buffer is read in the frame after the renderer has drawn into it
        still: function () { return new Promise(function (ok) { requestAnimationFrame(function () { ok(canvas.toDataURL("image/png")); }); }); },
        dispose: function () { c.dispose(); }
      };
    });
  }

  // The 2D view behind the same controller.
  function flatView(canvas, scene, opts) {
    var cur = opts.emergence != null ? opts.emergence : null;
    var v = create(canvas, { scene: scene, observer: opts.observer, clock: opts.clock, hero: opts.hero, reduced: opts.reduced,
      paused: opts.paused, familiar: opts.familiar, fidelity: cur != null ? fidelityFor(cur) : undefined });
    function own() { var e = get(scene, "clarity.emergence", null); return e != null ? fidelityFor(e) : 0.757; }
    return {
      kind: "2d", canvas: canvas, view: v,
      setScene: function (sc) { scene = sc; v.setScene(sc); v.setFidelity(cur != null ? fidelityFor(cur) : own()); },
      setEmergence: function (e) { cur = e == null ? null : clamp(e, 0, 5.99); v.setFidelity(cur != null ? fidelityFor(cur) : own()); },
      emergence: function () { return cur != null ? cur : clamp(v.params().emergence, 0, 5.99); },
      stage: function () { return v.params().stageName; },
      play: function () { v.setPaused(false); }, pause: function () { v.setPaused(true); },
      get playing() { return !v.isPaused(); },
      setReduced: function (b) { v.setReduced(!!b); },
      regionAt: function (x, y) { return v.regionAt(x, y); },
      timeOfDay: function () { return v.timeOfDay(); },
      setObserver: function (o) { v.setObserver(o); },
      still: function () { return Promise.resolve(v.still()); },
      dispose: function () { v.stop(); }
    };
  }

  // Soul.mount(canvas, scene object or URL, opts) -> Promise of a controller:
  //   kind ("webgl" | "2d"), canvas (the canvas drawn on: a fresh copy replaces the given one when the
  //   renderer fails after taking a WebGL context), setScene, setEmergence (0-6 or null for the
  //   scene's own point), emergence, stage, play, pause, playing, setReduced, regionAt(clientX,
  //   clientY), timeOfDay, setObserver, still() -> Promise of a PNG data URL, dispose.
  // opts: emergence, paused, reduced, observer {lat, lon}, clock, hero (2D layout), rendererBase.
  // The renderer runs where WebGL2 is available and the scene and renderer load; the 2D view runs
  // otherwise, on the scene when it loaded and on the example chart when it did not.
  function mount(canvas, sceneOrUrl, opts) {
    opts = opts || {};
    return loadScene(sceneOrUrl).then(null, function () { return null; }).then(function (scene) {
      if (!scene || !hasWebGL2()) return flatView(canvas, scene, opts);
      return glView(canvas, scene, opts).then(null, function () {
        var fresh = canvas.cloneNode(false);
        if (canvas.parentNode) canvas.parentNode.replaceChild(fresh, canvas);
        return flatView(fresh, scene, opts);
      });
    });
  }

  // what each emergence stage looks like (clarity-and-scene.md 3.2), for the stage strip
  var STAGE_TEXT = {
    membrane: "An amorphous membrane blob; someone inside pushes against it. Attempts to take shape are rare and collapse at once.",
    struggle: "The blob fights: pushes come harder, imprints become readable, and the first brief shapes rise and slump back.",
    melt: "A figure takes shape, holds a second or two, then melts and mostly slumps back. Parts from well-measured modules hold longer.",
    shake_off: "The figure holds for several seconds; melts go about halfway and are usually shaken off.",
    figure: "A defined figure. Melts are rare, shallow and shaken off at once; a small waver now and then.",
    manifest: "A defined, stable figure that still occasionally wavers."
  };

  window.Soul = {
    create: create, derive: derive, STAGES: STAGES, STAGE_TEXT: STAGE_TEXT, embedRenderer: embedRenderer, mount: mount,
    hasWebGL2: hasWebGL2, timeOfDay: timeOfDay, phaseName: phaseName, sunAltitude: sunAltitude,
    emergenceFor: emergenceFor, fidelityFor: fidelityFor
  };
})();
