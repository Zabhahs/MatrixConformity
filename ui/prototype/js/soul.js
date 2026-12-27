/* The soul viewport.

   Soul.mount(canvas, scene, opts) runs the WebGL soul renderer (modules/visualizer/renderer,
   through Soul.embedRenderer) and, where WebGL2 is missing or the renderer cannot start, the
   Canvas 2D view below on the same scene. Both are driven through one controller.

   The 2D view (Soul.create) follows docs/visualizer/clarity-and-scene.md: a translucent membrane
   blob that is pushed from inside, takes the shape of a figure, melts and shakes the melt off,
   with frequency and depth set by fidelity; the sky in real time at the observer's place (cobalt by
   day, amber at sunrise and sunset, slate teal at night, the same palette and weights as the
   renderer, implementation_plan.md "style.time_of_day"); the armillary as the dome of the firmament
   overhead (implementation_plan.md, "Phase 2"): the person's own chart sphere (scene.armillary) seen
   from inside, its rings and ticks converging toward the horizon and fading into it, red by day and
   gold at night, the sign and graha glyphs in Astrolog's colours, turning at the sidereal rate; or,
   with setView("full"), the whole sphere seen from outside; the amended palette (cobalt day, a big
   red sun in an amber sky at golden hour, slate-teal night) with the Sun's disc and low cloud banks;
   the real Moon, small at its place and phase, and the vast pale Eye-moon beside it, engraved with
   sweeping bands and an almond eye, both washed out by day; the scene's dasha halos, lagna rim light
   and Ketu; and the familiar beside the soul. Without a scene it draws the engine's documented
   example chart (docs/visualizer/skybox.md section 10). */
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
  // the amended palette (implementation_plan.md, "Phase 2 amendment"): cobalt day, a red sun in an
  // amber sky at golden hour, slate-teal night
  var TOD = {
    sky_zenith: ["#1d4fb4", "#6a2a1e", "#050a14"], sky_horizon: ["#a8c8e4", "#f0a040", "#2a4452"],
    fog_near: ["#6d8fb0", "#5a3a2a", "#1a2c34"], fog_mid: ["#8fb0d0", "#a8603a", "#2e4a56"], fog_far: ["#c4d8ea", "#f2b060", "#3d5b6e"],
    star_visibility: [0, 0.15, 1], sun_disc_colour: ["#fff8e8", "#d8301e", null], sun_diameter_deg: [1.5, 8, null]
  };
  // style.armillary and style.sky_bodies, phase 2 (the renderer has the same defaults)
  var ARM = {
    colour_day: "#b3261e", colour_night: "#e8b44a", emissive_day: 1.0, emissive_night: 3.0,
    opacity_day: 0.32, opacity_night: 0.6, sky_scatter_day: 0.65, horizon_fade_deg: 25,
    glyph_size_deg: 4, graha_glyph_size_deg: 2.5, halo_day: 0.04, halo_night: 0.6, spin: "sidereal"
  };
  var BODIES = { moon_diameter_deg: 3.0, eye_moon_diameter_deg: 16, eye_moon_offset_deg: [-14, 6], eye_moon_colour: "#a8c4e6", eye_moon_engraving: 0.12, day_fade: 0.6 };
  function styleOf(scene, key, defs) {
    var src = get(scene, "style." + key, null) || {}, out = {};
    for (var k in defs) out[k] = src[k] != null && typeof src[k] === typeof defs[k] ? src[k] : defs[k];
    return out;
  }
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
    var az = Math.atan2(-Math.sin(ha) * Math.cos(dec), Math.cos(la) * Math.sin(dec) - Math.sin(la) * Math.cos(dec) * Math.cos(ha));
    sunAltitude.az = (az / rad + 360) % 360;   // the azimuth of the last call, clockwise from north
    return 90 - Math.acos(clamp(cz, -1, 1)) / rad;
  }
  // Greenwich mean sidereal time, degrees
  function gmstDeg(date) { var d = date.getTime() / 864e5 + 2440587.5 - 2451545; return ((280.46061837 + 360.98564736629 * d) % 360 + 360) % 360; }
  // The Moon at a place and time (a low-precision lunar ephemeris, about a degree): altitude and
  // azimuth (degrees, azimuth clockwise from north), and its phase from its elongation from the Sun.
  function moonSky(date, lat, lon) {
    var rad = Math.PI / 180, d = date.getTime() / 864e5 + 2440587.5 - 2451545;
    var L = 218.316 + 13.176396 * d, M = (134.963 + 13.064993 * d) * rad, F = (93.272 + 13.22935 * d) * rad;
    var lam = (L + 6.289 * Math.sin(M)) * rad, bet = 5.128 * Math.sin(F) * rad, eps = 23.439 * rad;
    var ra = Math.atan2(Math.sin(lam) * Math.cos(eps) - Math.tan(bet) * Math.sin(eps), Math.cos(lam));
    var dec = Math.asin(Math.sin(bet) * Math.cos(eps) + Math.cos(bet) * Math.sin(eps) * Math.sin(lam));
    var ha = (gmstDeg(date) + lon) * rad - ra, la = lat * rad;
    var alt = Math.asin(Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos(ha));
    var az = Math.atan2(-Math.sin(ha) * Math.cos(dec), Math.cos(la) * Math.sin(dec) - Math.sin(la) * Math.cos(dec) * Math.cos(ha));
    var Ms = (357.52911 + 0.98560028 * d) * rad, ls = 280.46646 + 0.98564736 * d + 1.914602 * Math.sin(Ms) + 0.019993 * Math.sin(2 * Ms);
    var el = ((lam / rad - ls) % 360 + 360) % 360;
    return { alt: alt / rad, az: (az / rad + 360) % 360, illumination: (1 - Math.cos(el * rad)) / 2, waxing: el < 180 };
  }
  function placeOf(observer, date) {
    return { lat: observer && typeof observer.lat === "number" ? observer.lat : 45,
      lon: observer && typeof observer.lon === "number" ? observer.lon : -date.getTimezoneOffset() / 4 };
  }

  // day, golden and night weights from the real Sun. With no known place, the device's own UTC
  // offset gives the longitude (15 degrees an hour) at latitude 45, as the renderer does.
  function timeOfDay(observer, date) {
    date = date || new Date();
    var pl = placeOf(observer, date), a = sunAltitude(date, pl.lat, pl.lon);
    var night = 1 - smoothstep(-8, -2, a), day = smoothstep(8, 18, a);
    return { sunAltitude: a, day: day, golden: Math.max(0, 1 - night - day), night: night };
  }
  // a word for the HUD: the phase with the largest weight
  function phaseName(t) {
    if (!t) return "";
    return t.night >= t.day && t.night >= t.golden ? "night" : t.day >= t.golden ? "day" : "golden";
  }

  // ---- the armillary's lines (implementation_plan.md, "Phase 2")
  function vnorm(v) { var l = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }
  function vcross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function vdot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  // v turned by angle a about the unit axis k (Rodrigues)
  function vturn(v, k, a) {
    var c = Math.cos(a), s = Math.sin(a), d = vdot(k, v) * (1 - c), x = vcross(k, v);
    return [v[0] * c + x[0] * s + k[0] * d, v[1] * c + x[1] * s + k[1] * d, v[2] * c + x[2] * s + k[2] * d];
  }
  var W_MAJOR = 0, W_MID = 1, W_MINOR = 2;
  // The sphere to draw: vertices (unit directions in the chart frame: +y up, east -z, south +x,
  // west +z), segments [a, b, width class, celestial], sign places, grahas, glyphs, the celestial
  // pole and the moment it shows. From scene.armillary (dw2json.py) when present; otherwise built
  // from the observer's latitude: horizon, meridian, prime vertical, house circles through the north
  // and south points, equator, and the ecliptic with its degree ticks.
  function sphereFrom(scene, SK) {
    var A = get(scene, "armillary", null), out = { V: [], S: [], signs: [], objects: [], glyphs: null, pole: null, epoch: null, lon0: null };
    var obs = get(scene, "sky.observer", null) || SK.observer, lat = obs && typeof obs.lat === "number" ? obs.lat : 47.6, rad = Math.PI / 180;
    var t0 = Date.parse(String(get(scene, "as_of", "2026-12-10")).slice(0, 10) + "T00:00:00Z");
    out.epoch = new Date(isFinite(t0) ? t0 : Date.UTC(2026, 11, 10));
    if (A && Array.isArray(A.vertices) && Array.isArray(A.groups)) {
      out.V = A.vertices.map(vnorm);
      out.pole = Array.isArray(A.celestial_pole) ? vnorm(A.celestial_pole) : vnorm([-Math.cos(lat * rad), Math.sin(lat * rad), 0]);
      var ep = get(A, "ecliptic.pole", null);
      var tb = Date.parse(A.birth_utc || A.utc || "");
      if (isFinite(tb)) { out.epoch = new Date(tb); out.lon0 = obs && typeof obs.lon === "number" ? obs.lon : null; }
      A.groups.forEach(function (g) {
        var name = g.name, segs = g.segments || [];
        if (name === "spokes" || name === "aspects") return;   // spokes run from the centre: a point from inside
        var cel = name === "zodiac";
        for (var i = 0; i < segs.length; i++) {
          var a = segs[i][0], b = segs[i][1], w = name === "horizon" || name === "prime_vertical" ? W_MAJOR : name === "meridian_houses" ? W_MID : W_MINOR;
          if (cel && ep && out.V[a] && out.V[b]) {
            var m = [(out.V[a][0] + out.V[b][0]) / 2, (out.V[a][1] + out.V[b][1]) / 2, (out.V[a][2] + out.V[b][2]) / 2];
            if (Math.abs(vdot(m, ep)) < 0.01) w = W_MAJOR;          // the ecliptic itself; the rest are its ticks
          }
          if (out.V[a] && out.V[b]) out.S.push([a, b, w, cel]);
        }
      });
      // the sign glyphs ride the ecliptic, at the middle of each sign, just to its north
      var e0 = get(A, "ecliptic.lon0", null), e90 = get(A, "ecliptic.lon90", null);
      if (ep && e0 && e90) for (var si = 0; si < 12; si++) {
        var c = Math.cos((15 + 30 * si) * rad), sn = Math.sin((15 + 30 * si) * rad);
        out.signs.push({ pos: vnorm([e0[0] * c + e90[0] * sn + ep[0] * 0.06, e0[1] * c + e90[1] * sn + ep[1] * 0.06, e0[2] * c + e90[2] * sn + ep[2] * 0.06]), index: si, colour: null });
      }
      else (A.labels || []).forEach(function (l) { if (l.kind === "sign" && Array.isArray(l.pos)) out.signs.push({ pos: vnorm(l.pos), index: l.index, colour: l.colour }); });
      (A.objects || []).forEach(function (o) { if (Array.isArray(o.pos)) out.objects.push({ pos: vnorm(o.pos), name: o.name, colour: o.astrolog_colour || null }); });
      out.glyphs = A.glyphs || null;
      return out;
    }
    // built from the observer's latitude
    var V = out.V, S = out.S, pole = vnorm([-Math.cos(lat * rad), Math.sin(lat * rad), 0]);
    out.pole = pole;
    function circle(n, w, cel) {
      n = vnorm(n);
      var a = vnorm(Math.abs(n[1]) < 0.9 ? vcross(n, [0, 1, 0]) : vcross(n, [1, 0, 0])), b = vcross(n, a), i0 = V.length, steps = 240;
      for (var i = 0; i < steps; i++) { var t = i / steps * TAU; V.push([a[0] * Math.cos(t) + b[0] * Math.sin(t), a[1] * Math.cos(t) + b[1] * Math.sin(t), a[2] * Math.cos(t) + b[2] * Math.sin(t)]); }
      for (var j = 0; j < steps; j++) S.push([i0 + j, i0 + (j + 1) % steps, w, cel]);
    }
    circle([0, 1, 0], W_MAJOR, false); circle([0, 0, 1], W_MAJOR, false); circle([1, 0, 0], W_MAJOR, false);
    [30, 60, 120, 150].forEach(function (th) { circle([0, Math.cos(th * rad), Math.sin(th * rad)], W_MID, false); });
    circle(pole, W_MID, false);
    // the ecliptic, 23.44 degrees from the equator, with a tick every degree and the sign boundaries
    var ecl = vturn(pole, vnorm(vcross(pole, [0, 0, 1])), 23.44 * rad);
    circle(ecl, W_MAJOR, true);
    var l0 = vnorm(vcross(ecl, [0, 1, 0])), l90 = vcross(ecl, l0);
    for (var d = 0; d < 360; d++) {
      var c = Math.cos(d * rad), s2 = Math.sin(d * rad), p = [l0[0] * c + l90[0] * s2, l0[1] * c + l90[1] * s2, l0[2] * c + l90[2] * s2];
      var len = d % 30 === 0 ? 0.07 : d % 10 === 0 ? 0.035 : d % 5 === 0 ? 0.02 : 0.01, i0 = V.length;
      V.push(vnorm([p[0] - ecl[0] * (d % 30 === 0 ? len : 0), p[1] - ecl[1] * (d % 30 === 0 ? len : 0), p[2] - ecl[2] * (d % 30 === 0 ? len : 0)]));
      V.push(vnorm([p[0] + ecl[0] * len, p[1] + ecl[1] * len, p[2] + ecl[2] * len]));
      S.push([i0, i0 + 1, W_MINOR, true]);
      if (d % 30 === 15) out.signs.push({ pos: vnorm([p[0] + ecl[0] * 0.09, p[1] + ecl[1] * 0.09, p[2] + ecl[2] * 0.09]), index: (d - 15) / 30, colour: null });
    }
    var GC = ["#ff0000", "#0000ff", "#007f7f"];
    (SK.grahas || []).forEach(function (lon, i) {
      var c = Math.cos(lon * rad), s3 = Math.sin(lon * rad);
      out.objects.push({ pos: vnorm([l0[0] * c + l90[0] * s3, l0[1] * c + l90[1] * s3, l0[2] * c + l90[2] * s3]), name: null, colour: GC[i % GC.length] });
    });
    return out;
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
    var tod = timeOfDay(observer, clock());
    // the armillary: "dome" (overhead, the default) or "full" (the whole sphere from outside)
    var view = opts.view === "full" || (!opts.view && get(scene, "style.armillary.view", "dome") === "full") ? "full" : "dome";
    var SPH = sphereFrom(scene, SK), bodies = { moon: null, eye_moon: null }, skyTop = [0, 0, 0], skyHor = [0, 0, 0];
    // a quarter-size mask of the armillary's lines and glyphs, for tap-to-explain
    var HIT = 4, hit = document.createElement("canvas"), hctx = hit.getContext("2d", { willReadFrequently: true });

    function resize() {
      var r = canvas.getBoundingClientRect();
      dpr = Math.min(2, window.devicePixelRatio || 1);
      W = Math.max(50, Math.round(r.width * dpr)); H = Math.max(50, Math.round(r.height * dpr));
      canvas.width = W; canvas.height = H; sky.width = W; sky.height = H;
      hit.width = Math.ceil(W / HIT); hit.height = Math.ceil(H / HIT);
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

    // Where a direction of the chart frame falls on the canvas, as [x, y, depth, px per radian].
    // Dome: a stereographic view from the soul toward the east (the ascendant's side), the horizon
    // on the land's horizon and the zenith just above the top edge, so every ring is an arc and the
    // house circles converge on the north and south points of the horizon; depth is the altitude's
    // sine. Full: the whole sphere seen from outside, from the west and a little above; depth is
    // positive on the near side.
    function projector(kind) {
      if (kind === "full") {
        var G = Math.min(W * 0.4, H * 0.42), gx = W * 0.5, gy = H * 0.43, se = Math.sin(0.3), ce = Math.cos(0.3);
        return function (d, o) { o[0] = gx + G * d[0]; o[1] = gy - G * (d[1] * ce - d[2] * se); o[2] = d[1] * se + d[2] * ce; o[3] = G; return true; };
      }
      var k = horizon + H * 0.08, hx = W * 0.5;
      return function (d, o) { var q = 1 - d[2]; if (q < 0.25) return false; o[0] = hx + k * d[0] / q; o[1] = horizon - k * d[1] / q; o[2] = d[1]; o[3] = k / q; return true; };
    }
    function skyAt(y) { return mixRgb(skyTop, skyHor, clamp(y / horizon, 0, 1)); }
    // the sidereal turn of the celestial part since the moment the sphere shows, as the renderer
    function armSpin(st) {
      if (st.spin !== "sidereal") return 0;
      var now = clock(), pl = placeOf(observer, now);
      var deg = gmstDeg(now) + pl.lon - (gmstDeg(SPH.epoch) + (SPH.lon0 != null ? SPH.lon0 : pl.lon));
      return -(((deg % 360) + 360) % 360) * Math.PI / 180;
    }
    function strokeGlyph(c, lines, x, y, h) {
      c.beginPath();
      for (var i = 0; i < lines.length; i++) for (var j = 0; j < lines[i].length; j++) {
        var q = lines[i][j], px = x + q[0] * h, py = y - q[1] * h; j ? c.lineTo(px, py) : c.moveTo(px, py);
      }
      c.stroke();
    }

    // The armillary as the dome of the firmament: the person's chart sphere seen from inside, its
    // rings, house circles and degree ticks converging toward the horizon and fading into it, about
    // half opacity so the sky shows through; red by day and washed into the blue like the daylight
    // Moon, gold at night with a glow; the sign and graha glyphs in Astrolog's colours. The
    // celestial part (zodiac, signs, grahas) turns about the celestial pole at the sidereal rate.
    function paintArmillary(w) {
      var st = styleOf(scene, "armillary", ARM), rad = Math.PI / 180, full = view === "full";
      var nightish = w.night + 0.5 * w.golden;
      var col = mixRgb(mixRgb(rgb(st.colour_day), rgb(st.colour_night), nightish), [255, 255, 255], 0.12 * nightish);
      var glow = lerp(st.emissive_day, st.emissive_night, nightish) / Math.max(st.emissive_night, 1e-3);
      var opacity = lerp(st.opacity_day, st.opacity_night, nightish) * (0.8 + 0.2 * glow);
      var scatter = st.sky_scatter_day * (w.day + 0.5 * w.golden), halo = lerp(st.halo_day, st.halo_night, nightish);
      var proj = projector(full ? "full" : "dome"), spin = armSpin(st), pole = SPH.pole, V = SPH.V, n = V.length, o = [0, 0, 0, 0];
      var fadeS = Math.sin(clamp(st.horizon_fade_deg, 1, 89) * rad);
      function fade(z) { return full ? 0.4 + 0.6 * smoothstep(-0.25, 0.25, z) : smoothstep(0, fadeS, z); }
      // every vertex placed twice: as it stands (horizon, meridian, houses) and turned (zodiac)
      var PF = new Float32Array(n * 3), PC = new Float32Array(n * 3);
      for (var i = 0; i < n; i++) {
        if (proj(V[i], o)) { PF[i * 3] = o[0]; PF[i * 3 + 1] = o[1]; PF[i * 3 + 2] = o[2]; } else PF[i * 3 + 2] = NaN;
        if (proj(vturn(V[i], pole, spin), o)) { PC[i * 3] = o[0]; PC[i * 3 + 1] = o[1]; PC[i * 3 + 2] = o[2]; } else PC[i * 3 + 2] = NaN;
      }
      // the lines in bands of fade, one path per band and width
      var NB = 6, paths = [[], [], []], pad = 8 * dpr, jump = Math.max(W, H) * 0.4;
      for (var wc = 0; wc < 3; wc++) for (var bi = 0; bi < NB; bi++) paths[wc].push(new Path2D());
      for (var si = 0; si < SPH.S.length; si++) {
        var sg = SPH.S[si], P = sg[3] ? PC : PF, a = sg[0] * 3, b = sg[1] * 3;
        var x1 = P[a], y1 = P[a + 1], x2 = P[b], y2 = P[b + 1], z = (P[a + 2] + P[b + 2]) / 2;
        if (z !== z) continue;
        if ((x1 < -pad && x2 < -pad) || (x1 > W + pad && x2 > W + pad) || (y1 < -pad && y2 < -pad) || (y1 > H + pad && y2 > H + pad)) continue;
        if (Math.abs(x1 - x2) + Math.abs(y1 - y2) > jump) continue;
        var f = fade(z); if (f < 0.02) continue;
        var path = paths[sg[2]][Math.min(NB - 1, Math.floor(f * NB))]; path.moveTo(x1, y1); path.lineTo(x2, y2);
      }
      // haze: by day the dome takes the colour of the sky behind it
      var g = sctx.createLinearGradient(0, 0, 0, horizon);
      g.addColorStop(0, css(mixRgb(col, skyTop, scatter))); g.addColorStop(1, css(mixRgb(col, skyHor, scatter)));
      var u = Math.min(W, H) / 520, widths = [Math.max(1, 1.7 * u), Math.max(0.8, 1.15 * u), Math.max(0.6, 0.75 * u)];
      sctx.save(); sctx.lineCap = "round"; sctx.strokeStyle = g;
      sctx.shadowColor = css(col, halo); sctx.shadowBlur = (2 + 14 * nightish) * dpr;
      hctx.setTransform(1, 0, 0, 1, 0, 0); hctx.clearRect(0, 0, hit.width, hit.height);
      hctx.setTransform(1 / HIT, 0, 0, 1 / HIT, 0, 0); hctx.strokeStyle = hctx.fillStyle = "#000"; hctx.lineWidth = 10 * dpr; hctx.lineCap = "round";
      for (wc = 0; wc < 3; wc++) for (bi = 0; bi < NB; bi++) {
        // a canvas line is thinner than the renderer's glowing tube: by day it is given a little more body
        sctx.globalAlpha = Math.min(1, opacity * (1 + 1.2 * scatter) * (bi + 0.5) / NB * (wc === W_MINOR ? 0.85 : 1));
        sctx.lineWidth = widths[wc] * (1 + 0.4 * scatter); sctx.stroke(paths[wc][bi]);
        if (bi >= 1) hctx.stroke(paths[wc][bi]);
      }
      // the night's glow scattering into the fog on the horizon
      if (!full && nightish > 0.01) {
        sctx.shadowBlur = 0; sctx.globalAlpha = 1;
        var gf = sctx.createLinearGradient(0, horizon - H * 0.3, 0, horizon);
        gf.addColorStop(0, css(col, 0)); gf.addColorStop(1, css(col, 0.12 * nightish * glow));
        sctx.fillStyle = gf; sctx.fillRect(0, horizon - H * 0.3, W, H * 0.3);
      }
      // the sign glyphs on the ecliptic and the grahas at their chart places, in Astrolog's colours
      var GL = SPH.glyphs, signLines = GL && GL.signs || null, objLines = GL && GL.objects || null, signCol = GL && GL.sign_colours || {};
      sctx.shadowBlur = (1 + 8 * nightish) * dpr;
      function place(pos) { return proj(vturn(pos, pole, spin), o) ? fade(o[2]) : 0; }
      if (signLines) SPH.signs.forEach(function (sn) {
        var lines = signLines[String(sn.index + 1)], f = lines && place(sn.pos); if (!f || f < 0.02) return;
        var h = st.glyph_size_deg * rad * o[3], c = mixRgb(rgb(signCol[String(sn.index + 1)] || sn.colour || "#ffffff"), skyAt(o[1]), scatter);
        sctx.globalAlpha = Math.min(1, opacity * 1.4) * f; sctx.strokeStyle = css(c); sctx.shadowColor = css(c, halo); sctx.lineWidth = Math.max(1, h * 0.07);
        strokeGlyph(sctx, lines, o[0], o[1], h); hctx.lineWidth = Math.max(6 * dpr, h * 0.3); strokeGlyph(hctx, lines, o[0], o[1], h);
      });
      SPH.objects.forEach(function (ob) {
        var f = place(ob.pos); if (f < 0.02) return;
        var x = o[0], y = o[1], pr = o[3] * rad, c = mixRgb(rgb(ob.colour || "#ffffff"), skyAt(y), scatter), r = Math.max(1.6 * dpr, 0.3 * pr);
        sctx.globalAlpha = Math.min(1, opacity * 1.6) * f; sctx.fillStyle = sctx.strokeStyle = css(c); sctx.shadowColor = css(c, halo);
        sctx.beginPath(); sctx.arc(x, y, r, 0, TAU); sctx.fill();
        hctx.beginPath(); hctx.arc(x, y, Math.max(r, 10 * dpr), 0, TAU); hctx.fill();
        var lines = objLines && ob.name ? objLines[ob.name] : null;
        if (lines) {
          var h = st.graha_glyph_size_deg * pr; sctx.lineWidth = Math.max(1, h * 0.08);
          strokeGlyph(sctx, lines, x + r + h * 0.7, y - h * 0.2, h);
        }
      });
      sctx.restore();
      hctx.setTransform(1, 0, 0, 1, 0, 0);
    }

    // a disc lit from one side: fraction lit (0-1), waxing lit on the right
    function phasePath(c, x, y, r, lit, waxing) {
      var s = waxing ? 1 : -1, rx = r * Math.abs(1 - 2 * lit);
      c.beginPath(); c.save(); c.translate(x, y); c.scale(s, 1);
      c.arc(0, 0, r, -Math.PI / 2, Math.PI / 2, false);
      if (lit < 0.5) c.ellipse(0, 0, rx, r, 0, Math.PI / 2, -Math.PI / 2, true);
      else c.ellipse(0, 0, rx, r, 0, Math.PI / 2, Math.PI * 1.5, false);
      c.restore(); c.closePath();
    }
    // a direction of the chart frame from altitude and azimuth (degrees, azimuth clockwise from north)
    function dirOf(alt, az) {
      var rad = Math.PI / 180, ca = Math.cos(alt * rad);
      return [-ca * Math.cos(az * rad), Math.sin(alt * rad), -ca * Math.sin(az * rad)];
    }
    function sunDir() { var now = clock(), pl = placeOf(observer, now), a = sunAltitude(now, pl.lat, pl.lon); return dirOf(a, sunAltitude.az); }

    // The Sun's disc at its real place: small and white by day, a huge red disc at golden hour
    // (style.time_of_day sun_disc_colour, sun_diameter_deg), sinking into the horizon haze.
    function paintSun(w, T) {
      var d = sunDir(), o = [0, 0, 0, 0], sw = w.day + w.golden;
      if (sw < 0.01 || d[1] < -0.15 || !projector("dome")(d, o)) return;
      var g = w.golden / sw, c = mixRgb(rgb(todValue(T, "sun_disc_colour", 0) || "#fff8e8"), rgb(todValue(T, "sun_disc_colour", 1) || "#d8301e"), g);
      var r = lerp(+todValue(T, "sun_diameter_deg", 0) || 1.5, +todValue(T, "sun_diameter_deg", 1) || 8, g) / 2 * o[3] * Math.PI / 180;
      if (o[0] < -4 * r || o[0] > W + 4 * r || o[1] < -4 * r) return;
      var a = clamp(sw, 0, 1), hg = sctx.createRadialGradient(o[0], o[1], r * 0.8, o[0], o[1], r * 4);
      hg.addColorStop(0, css(mixRgb(c, [255, 200, 120], 0.3 * g), 0.5 * a)); hg.addColorStop(1, css(c, 0));
      sctx.save(); sctx.fillStyle = hg; sctx.fillRect(o[0] - r * 4, o[1] - r * 4, r * 8, r * 8);
      sctx.globalAlpha = a; sctx.fillStyle = css(c); sctx.beginPath(); sctx.arc(o[0], o[1], r, 0, TAU); sctx.fill();
      sctx.restore();
    }

    // Cloud banks low down: soft white by day, dark and rimmed in gold at golden hour, slate at night.
    function puff(x, y, rx, ry, c, a) {
      sctx.save(); sctx.translate(x, y); sctx.scale(1, ry / rx);
      var g = sctx.createRadialGradient(0, 0, 0, 0, 0, rx);
      g.addColorStop(0, css(c, a)); g.addColorStop(0.6, css(c, a * 0.6)); g.addColorStop(1, css(c, 0));
      sctx.fillStyle = g; sctx.fillRect(-rx, -rx, 2 * rx, 2 * rx); sctx.restore();
    }
    function paintClouds(w) {
      var cr = rng(77), banks = 6, gw = w.golden / Math.max(1e-3, w.day + w.golden);
      var col = mixRgb(mixRgb([255, 255, 255], [44, 22, 18], gw), [52, 74, 86], w.night);
      var alpha = 0.38 * w.day + 0.6 * w.golden + 0.22 * w.night;
      sctx.save();
      for (var i = 0; i < banks; i++) {
        var bx = cr() * W, by = horizon - H * (0.03 + 0.1 * cr()), bw = W * (0.12 + 0.14 * cr()), bh = H * (0.018 + 0.02 * cr());
        for (var j = 0; j < 5; j++) {
          var x = bx + (cr() - 0.5) * bw, y = by + (cr() - 0.5) * bh, rx = bw * (0.25 + 0.25 * cr()), ry = bh * (0.9 + 0.6 * cr());
          // the gold rim: the same puff lifted a little, behind the dark cloud
          if (w.golden > 0.02) puff(x, y - ry * 0.35, rx * 1.04, ry, [255, 186, 84], 0.5 * w.golden);
          puff(x, y, rx, ry, col, alpha);
        }
      }
      // golden hour: a green-yellow glow on the horizon
      if (w.golden > 0.02) {
        var gg = sctx.createLinearGradient(0, horizon - H * 0.12, 0, horizon);
        gg.addColorStop(0, "rgba(200,208,96,0)"); gg.addColorStop(1, "rgba(200,208,96," + (0.3 * w.golden) + ")");
        sctx.fillStyle = gg; sctx.fillRect(0, horizon - H * 0.12, W, H * 0.12);
      }
      sctx.restore();
    }

    // The Eye-moon, drawn once at a size: a pale face engraved with sweeping bands like armillary
    // rings, fine filigree and one almond eye, a shade lighter and a shade darker than the face.
    var eyeTex = null;
    function eyeMoonTexture(size, base, contrast) {
      var key = size + base.join() + contrast;
      if (eyeTex && eyeTex.key === key) return eyeTex.c;
      var c = document.createElement("canvas"), e = c.getContext("2d"), r = size / 2;
      c.width = c.height = size;
      e.fillStyle = css(base); e.beginPath(); e.arc(r, r, r, 0, TAU); e.fill();
      e.save(); e.beginPath(); e.arc(r, r, r, 0, TAU); e.clip(); e.lineCap = "round";
      var light = css(mixRgb(base, [255, 255, 255], 0.6), contrast * 4), dark = css(mixRgb(base, [20, 30, 50], 0.6), contrast * 4);
      function band(rx, ry, rot, wdt, ink) { e.strokeStyle = ink; e.lineWidth = wdt; e.beginPath(); e.ellipse(r, r, rx, ry, rot, 0, TAU); e.stroke(); }
      // great sweeping bands, each a dark groove with a light edge
      [[1.05, 0.32, -0.45], [1.1, 0.5, 0.6], [0.95, 0.2, 1.4]].forEach(function (q) {
        band(r * q[0], r * q[1], q[2], r * 0.07, dark); band(r * q[0], r * q[1] - r * 0.05, q[2], r * 0.015, light);
      });
      // fine filigree: thin concentric arcs
      for (var k = 0; k < 7; k++) { e.strokeStyle = k % 2 ? light : dark; e.lineWidth = Math.max(0.6, r * 0.008); e.beginPath(); e.arc(r, r, r * (0.42 + k * 0.08), -2.4 + k * 0.3, -0.6 + k * 0.25); e.stroke(); }
      // the almond eye, a little above the centre
      var ex = r, ey = r * 0.86, ew = r * 0.46, eh = r * 0.2;
      e.lineWidth = r * 0.03; e.strokeStyle = dark;
      e.beginPath(); e.moveTo(ex - ew, ey); e.quadraticCurveTo(ex, ey - 2 * eh, ex + ew, ey); e.quadraticCurveTo(ex, ey + 2 * eh, ex - ew, ey); e.stroke();
      e.strokeStyle = light; e.lineWidth = r * 0.012; e.beginPath(); e.moveTo(ex - ew * 1.1, ey - eh * 0.2); e.quadraticCurveTo(ex, ey - 2.5 * eh, ex + ew * 1.1, ey - eh * 0.2); e.stroke();
      e.fillStyle = dark; e.beginPath(); e.arc(ex, ey, eh * 0.75, 0, TAU); e.fill();
      e.fillStyle = light; e.beginPath(); e.arc(ex, ey, eh * 0.3, 0, TAU); e.fill();
      e.restore();
      eyeTex = { key: key, c: c };
      return c;
    }

    // The real Moon, small at its true place and phase, and the Eye-moon hanging low beside it:
    // vast, pale, lit by the real Sun, washed into the daylight blue and dissolving into the haze at
    // its lower edge; at night a faint silver-blue glow among the stars.
    function paintBodies(w) {
      bodies.moon = bodies.eye_moon = null;
      var sb = styleOf(scene, "sky_bodies", BODIES), now = clock(), pl = placeOf(observer, now), m = moonSky(now, pl.lat, pl.lon), rad = Math.PI / 180;
      var o = [0, 0, 0, 0];
      if (!projector("dome")(dirOf(m.alt, m.az), o)) return;
      var px = o[3] * rad, wash = clamp(sb.day_fade, 0, 1) * (w.day + 0.5 * w.golden);
      // the Eye-moon, offset from the real Moon along the sky
      var off = Array.isArray(sb.eye_moon_offset_deg) ? sb.eye_moon_offset_deg : BODIES.eye_moon_offset_deg;
      var ex = o[0] + off[0] * px, ey = o[1] - off[1] * px, er = sb.eye_moon_diameter_deg / 2 * px;
      if (ex > -er && ex < W + er && ey > -er && ey - er < horizon) {
        bodies.eye_moon = { x: ex, y: ey, r: er };
        var size = Math.max(16, Math.min(1024, Math.round(er * 2))), behind = skyAt(ey);
        var face = mixRgb(rgb(sb.eye_moon_colour), [220, 230, 245], 0.3 * w.night);
        var tex = eyeMoonTexture(size, face, clamp(sb.eye_moon_engraving, 0, 0.5));
        // lit by the real Sun: softly brighter on the Sun's side
        var sd = sunDir(), sp = [0, 0, 0, 0], dx = sd[0], dy = -sd[1];
        if (projector("dome")(sd, sp)) { dx = sp[0] - ex; dy = sp[1] - ey; }
        var dl = Math.hypot(dx, dy) || 1;
        var t = document.createElement("canvas"), tc = t.getContext("2d"); t.width = t.height = size;
        tc.drawImage(tex, 0, 0);
        var sh = tc.createLinearGradient(size / 2 + dx / dl * size / 2, size / 2 + dy / dl * size / 2, size / 2 - dx / dl * size / 2, size / 2 - dy / dl * size / 2);
        sh.addColorStop(0, "rgba(255,255,255,0.12)"); sh.addColorStop(1, "rgba(10,20,40," + (0.3 * (1 - w.night * 0.5)) + ")");
        tc.globalCompositeOperation = "source-atop"; tc.fillStyle = sh; tc.fillRect(0, 0, size, size);
        // washed into the sky behind it
        tc.fillStyle = css(behind, wash); tc.fillRect(0, 0, size, size);
        // dissolving into the haze at its lower edge
        tc.globalCompositeOperation = "destination-in";
        var fadeG = tc.createLinearGradient(0, 0, 0, size); fadeG.addColorStop(0, "rgba(0,0,0,1)"); fadeG.addColorStop(0.55, "rgba(0,0,0,0.9)"); fadeG.addColorStop(1, "rgba(0,0,0,0)");
        tc.fillStyle = fadeG; tc.fillRect(0, 0, size, size);
        sctx.save();
        if (w.night > 0.02) { sctx.shadowColor = "rgba(190,210,245," + (0.5 * w.night) + ")"; sctx.shadowBlur = er * 0.25; }
        sctx.globalAlpha = 0.35 + 0.15 * w.night + 0.1 * (1 - wash);
        sctx.drawImage(t, ex - er, ey - er, er * 2, er * 2);
        sctx.restore();
      }
      // the real Moon, at its true place and phase
      var mr = Math.max(3 * dpr, sb.moon_diameter_deg / 2 * px);
      if (m.alt < -1 || o[0] < -mr || o[0] > W + mr || o[1] < -mr || o[1] > H + mr) return;
      bodies.moon = { x: o[0], y: o[1], r: mr };
      var dark = 0.55 * (w.night + 0.3 * w.golden);
      sctx.save();
      sctx.globalAlpha = dark; sctx.fillStyle = "#141a2c"; sctx.beginPath(); sctx.arc(o[0], o[1], mr, 0, TAU); sctx.fill();
      sctx.globalAlpha = 1 - 0.35 * wash;
      sctx.shadowColor = "rgba(223,232,255," + (0.5 * (1 - wash)) + ")"; sctx.shadowBlur = 10 * dpr * (1 - wash);
      phasePath(sctx, o[0], o[1], mr, clamp(m.illumination, 0, 1), m.waxing);
      sctx.fillStyle = css(mixRgb([238, 241, 246], skyAt(o[1]), wash)); sctx.fill();
      sctx.restore();
    }

    function paintSky() {
      tod = timeOfDay(observer, clock());
      var w = [tod.day, tod.golden, tod.night], T = get(scene, "style.time_of_day", null);
      var zen = blend3(T, "sky_zenith", w), hor = blend3(T, "sky_horizon", w);
      var fn = blend3(T, "fog_near", w), fm = blend3(T, "fog_mid", w), ff = blend3(T, "fog_far", w);
      var starVis = 0; for (var i = 0; i < 3; i++) starVis += w[i] * todValue(T, "star_visibility", i);
      skyTop = zen; skyHor = hor;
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
      var wts = { day: tod.day, golden: tod.golden, night: tod.night };
      paintBodies(wts);
      paintArmillary(wts);
      // far fog where the sky meets the land: the armillary's lower part sinks into it
      var fb = sctx.createLinearGradient(0, horizon - H * 0.32, 0, horizon);
      fb.addColorStop(0, css(ff, 0)); fb.addColorStop(1, css(ff, 0.7));
      sctx.fillStyle = fb; sctx.fillRect(0, horizon - H * 0.32, W, H * 0.32);
      // the Sun over the far haze, its foot in the land's fog below
      paintSun(wts, T);
      paintClouds(wts);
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
        scene = sc || null; SK = skyFrom(scene); observer = opts.observer || SK.observer; SPH = sphereFrom(scene, SK);
        familiar.show = opts.familiar !== false && SK.familiar;
        if (opts.fidelity == null && get(scene, "clarity.emergence", null) != null) p = derive(fidelityFor(scene.clarity.emergence));
        buildStars(); paintSky(); if (paused) frame(performance.now(), true);
      },
      setObserver: function (o) { observer = o || SK.observer; paintSky(); if (paused) frame(performance.now(), true); },
      timeOfDay: function () { return tod; },
      setView: function (v) { view = v === "full" ? "full" : "dome"; if (W) { paintSky(); frame(performance.now(), true); } },
      view: function () { return view; },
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
        for (var k in bodies) { var b = bodies[k]; if (b && Math.hypot(x - b.x, y - b.y) < (k === "moon" ? Math.max(b.r * 1.4, 12 * dpr) : b.r)) return k; }
        var m = polar(65, Math.max(W, H) * 0.36); if (SK.shiftOn && Math.hypot(x - m[0], y - m[1]) < Math.max(W, H) * 0.14) return "shift";
        if (y > horizon - H * 0.05) return "base";
        var hx = Math.floor(x / HIT), hy = Math.floor(y / HIT);
        if (hx >= 0 && hy >= 0 && hx < hit.width && hy < hit.height && hctx.getImageData(hx, hy, 1, 1).data[3] > 0) return "armillary";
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

  // The renderer modules are fetched ahead when the Soul tab is pressed, so the screen opens on a warm cache.
  var preloaded = {};
  function preloadRenderer(base) {
    var url = new URL((base || "../../modules/visualizer/renderer/") + "embed.js", document.baseURI).href;
    if (preloaded[url] || !document.head) return;
    preloaded[url] = true;
    var l = document.createElement("link"); l.rel = "modulepreload"; l.href = url; document.head.appendChild(l);
  }
  ["pointerdown", "focusin"].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      var a = e.target && e.target.closest && e.target.closest('a[href="#/soul"]');
      if (a && hasWebGL2()) preloadRenderer();
    }, true);
  });

  // ---- one controller over both views

  // What lies under a point, asked of a view: a throw is logged once and read as nothing there, so
  // tap-to-explain keeps working while the view is fixed.
  var regionWarned = false;
  function safeRegion(fn, x, y) {
    try { return fn(x, y) || null; } catch (e) {
      if (!regionWarned) { regionWarned = true; if (window.console) console.warn("Soul: regionAt failed; taps read as nothing there.", e); }
      return null;
    }
  }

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

  // A lost WebGL context (a phone returning from the background, a GPU reset): the last still stands
  // over the canvas with a Redraw button until the context is back.
  function lostCover(canvas, getStill, redraw) {
    var box = null;
    function place() {
      box.style.left = canvas.offsetLeft + "px"; box.style.top = canvas.offsetTop + "px";
      box.style.width = canvas.offsetWidth + "px"; box.style.height = canvas.offsetHeight + "px";
    }
    return {
      show: function () {
        if (box || !canvas.parentNode) return;
        box = document.createElement("div");
        box.className = "soul-lost";
        var img = getStill();
        box.style.cssText = "position:absolute;display:flex;align-items:flex-end;justify-content:center;padding:16px;box-sizing:border-box;" +
          "background:#06070b center/cover no-repeat" + (img ? " url(" + img + ")" : "") + ";z-index:2";
        var b = document.createElement("button");
        b.type = "button"; b.textContent = "Redraw";
        b.style.cssText = "min-width:44px;min-height:44px;padding:0 20px;font:inherit;cursor:pointer";
        b.addEventListener("click", function () { redraw(); });
        box.appendChild(b);
        canvas.parentNode.insertBefore(box, canvas.nextSibling);
        place();
        b.focus({ preventScroll: true });
      },
      hide: function () { if (box && box.parentNode) box.parentNode.removeChild(box); box = null; }
    };
  }

  // The renderer, wrapped. Under reduced motion it mounts on a still frame (Play animates it, at a
  // fifth of real time); it draws only while on screen (the renderer watches the canvas and the page).
  function glView(canvas, scene, opts) {
    var reduced = !!opts.reduced, ctl = null, observer = opts.observer || null, view = "dome";
    var snap = null, snapAt = 0, snapTimer = 0, listeners = [];
    // fit "cover": fill the viewport and crop, rather than letterbox (asked of the renderer)
    var mopts = {
      paused: !!opts.paused || (reduced && !opts.play), reducedMotion: reduced, fit: "cover",
      onFrame: function (dt, t) { if (reduced && ctl && ctl.playing) ctl.time = t - 0.8 * dt; },
      onContextLost: function () { clearTimeout(snapTimer); cover.show(); emit("lost"); },
      onContextRestored: function (c, err) { if (err) { emit("failed", err); return; } cover.hide(); emit("restored"); }
    };
    function emit(kind, err) {
      if (kind === "lost" && opts.onContextLost) opts.onContextLost(ctl);
      if (kind === "restored" && opts.onContextRestored) opts.onContextRestored(ctl);
      listeners.forEach(function (f) { try { f(kind, err); } catch (e) { /* a listener must not stop the others */ } });
    }
    var cover = lostCover(canvas, function () { return snap; }, function () { if (ctl) ctl.redraw(); });
    // the last good frame, kept for the cover (read in the frame after a draw, as still() does)
    function keepStill() {
      clearTimeout(snapTimer);
      if (!ctl || ctl.contextLost) return;
      if (ctl.drawing) requestAnimationFrame(function () {
        try { if (ctl && !ctl.contextLost) { snap = canvas.toDataURL("image/jpeg", 0.85); snapAt = Date.now(); } } catch (e) { /* tainted or lost */ }
      });
      snapTimer = setTimeout(keepStill, 20000);
    }
    if (opts.emergence !== undefined) mopts.emergence = opts.emergence;
    ["observer", "clock", "rendererBase", "shaderBase", "view", "maxFps", "visible", "onTree"].forEach(function (k) { if (opts[k] != null) mopts[k] = opts[k]; });
    return embedRenderer(canvas, scene, mopts).then(function (c) {
      ctl = c;
      snapTimer = setTimeout(keepStill, 2500);
      var setV = typeof c.setView === "function" ? c.setView.bind(c) : c.renderer && typeof c.renderer.setView === "function" ? c.renderer.setView.bind(c.renderer) : null;
      if (opts.view) { view = opts.view === "full" ? "full" : "dome"; if (setV) setV(view); }
      return {
        kind: "webgl", canvas: canvas, controller: c,
        setScene: function (sc) { scene = sc; c.setScene(sc); },
        setEmergence: function (e) { c.setEmergence(e == null ? null : clamp(e, 0, 5.99)); },
        emergence: function () { return c.emergence(); },
        stage: function () { return c.stage(); },
        play: function () { c.play(); }, pause: function () { c.pause(); },
        get playing() { return c.playing; },
        setReduced: function (b) { b = !!b; if (b && !reduced) c.pause(); reduced = b; if (c.setReducedMotion) c.setReducedMotion(b); },
        // the host's own visibility (a hidden tab, a collapsed panel): the loop stops while false
        setVisible: function (b) { if (typeof c.setVisible === "function") c.setVisible(b); },
        get contextLost() { return !!c.contextLost; },
        // after a lost context: try to bring the renderer back now (the Redraw button calls this)
        redraw: function () { return c.redraw(); },
        // fn("lost" | "restored" | "failed", error), for an app that falls back or recovers itself
        onContext: function (fn) { listeners.push(fn); },
        regionAt: function (x, y) { return typeof c.regionAt === "function" ? safeRegion(c.regionAt, x, y) : null; },
        tap: function (x, y) { return c.tap(x, y); },
        setMode: function (m, immediate) { c.setMode(m, immediate); },
        treeState: function () { return c.treeState(); },
        timeOfDay: function () {
          if (typeof c.timeOfDay === "function") return c.timeOfDay();
          return timeOfDay(observer || get(scene, "sky.observer", null), opts.clock ? opts.clock() : new Date());
        },
        setObserver: function (o) { observer = o || null; if (typeof c.setObserver === "function") c.setObserver(o); },
        // the armillary's view (implementation_plan.md, "Renderer API"): "dome" overhead, "full" the whole globe
        setView: function (v) {
          view = v === "full" ? "full" : "dome";
          if (setV) setV(view);
        },
        view: function () {
          if (typeof c.view === "function") return c.view();
          return c.renderer && typeof c.renderer.view === "function" ? c.renderer.view() : view;
        },
        // the drawing buffer is read in the frame after the renderer has drawn into it; on a lost context the last kept frame
        still: function () {
          if (c.contextLost && snap) return Promise.resolve(snap);
          return new Promise(function (ok) { requestAnimationFrame(function () { ok(canvas.toDataURL("image/png")); }); });
        },
        dispose: function () { clearTimeout(snapTimer); cover.hide(); c.dispose(); }
      };
    });
  }

  // The 2D view behind the same controller.
  function flatView(canvas, scene, opts) {
    var cur = opts.emergence != null ? opts.emergence : null;
    var v = create(canvas, { scene: scene, observer: opts.observer, clock: opts.clock, hero: opts.hero, reduced: opts.reduced, view: opts.view,
      paused: !!opts.paused || (!!opts.reduced && !opts.play), familiar: opts.familiar, fidelity: cur != null ? fidelityFor(cur) : undefined });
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
      regionAt: function (x, y) { return safeRegion(v.regionAt, x, y); },
      tap: function (x, y) { return { region: safeRegion(v.regionAt, x, y), state: "idle" }; },   // no rise in 2D
      timeOfDay: function () { return v.timeOfDay(); },
      setObserver: function (o) { v.setObserver(o); },
      setView: function (x) { v.setView(x); },
      setVisible: function () { },
      view: function () { return v.view(); },
      still: function () { return Promise.resolve(v.still()); },
      dispose: function () { v.stop(); }
    };
  }

  // Soul.mount(canvas, scene object or URL, opts) -> Promise of a controller:
  //   kind ("webgl" | "2d"), canvas (the canvas drawn on: a fresh copy replaces the given one when the
  //   renderer fails after taking a WebGL context), setScene, setEmergence (0-6 or null for the
  //   scene's own point), emergence, stage, play, pause, playing, setReduced, regionAt(clientX,
  //   clientY) -> 'form' | 'metal' | 'familiar' | 'sky' | 'armillary' | 'moon' | 'eye_moon' | 'base' |
  //   'sefirah:<id>' | 'path:<a>-<b>' | 'anima' | 'animus' | 'both' | 'shift' (2D only) | null,
  //   tap(clientX, clientY) -> { region, state }: the same, and a tap on the soul raises it or lets it
  //   rest, setMode("tree" | "rest") and treeState() (WebGL only), timeOfDay, setObserver, setView("dome" | "full") and view() (the
  //   armillary overhead, or the whole globe), still() -> Promise of a PNG data URL, dispose.
  // opts: emergence, paused, reduced, play (start playing although reduced), observer {lat, lon}, clock,
  // hero (2D layout), view ("dome" or "full"; the welcome porthole passes "dome"), rendererBase, maxFps,
  // onContextLost(ctl), onContextRestored(ctl), onTree(state) (the rise: idle, rising, open, returning).
  // Reduced motion mounts both views paused, on a still frame; play() starts them. The WebGL view stops
  // drawing while off screen or in a hidden tab, and setVisible(false) holds it off for the host. A lost
  // context shows the last frame with a Redraw button; ctl.onContext(fn) hears lost / restored / failed.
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
    create: create, derive: derive, STAGES: STAGES, STAGE_TEXT: STAGE_TEXT, embedRenderer: embedRenderer, preloadRenderer: preloadRenderer, mount: mount,
    hasWebGL2: hasWebGL2, timeOfDay: timeOfDay, phaseName: phaseName, sunAltitude: sunAltitude, moonSky: moonSky,
    emergenceFor: emergenceFor, fidelityFor: fidelityFor
  };
})();
