/* Placeholder soul viewport for the prototype (Canvas 2D, no libraries).
   It follows docs/visualizer/clarity-and-scene.md closely enough to sit in the layout:
   a translucent membrane blob that is pushed from inside, takes the shape of a figure,
   melts and shakes the melt off, with frequency and depth set by fidelity; a skybox lit from the
   engine's documented example chart (docs/visualizer/skybox.md section 10); a familiar beside it.
   It is not the visualizer: shapes, timings and colours here are stand-ins. */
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

  // ---- the example chart's sky (skybox.md section 10), as screen fractions
  var SKY = {
    zenith: "#0b1020", horizon: "#1a2238",           // day birth: dusk-blue dome
    domeTint: "#2e3a7a",                              // 8% toward the Saturn lustre
    lagna: "#8fb9b5",                                 // Meena, sea-pale: dawn and rim light
    key: "#2e3a7a", keyI: 0.65,                       // Saturn nilanjana, 0.55 + 0.1 (pd merged)
    mars: "#efe8ff",                                  // Mars antardasha halo, lightning
    moonTheta: 40, moonLit: 0.23, ketuTheta: 240
  };

  function create(canvas, opts) {
    opts = opts || {};
    var ctx = canvas.getContext("2d");
    var sky = document.createElement("canvas"), sctx = sky.getContext("2d");
    var W = 0, H = 0, dpr = 1, R = 0, cx = 0, cy = 0, horizon = 0;
    var p = derive(opts.fidelity == null ? 0.757 : opts.fidelity);
    var t = 0, last = 0, raf = 0, paused = false, reduced = !!opts.reduced, running = true;
    var pushes = [], nextPush = 0.5;
    var cyc = { phase: "blob", t: 0, dur: 1.5, melt: 0, mix: 0, depth: 0 };
    var stars = [], rand = rng(20261210);
    var familiar = { x: 0, y: 0, show: opts.familiar !== false };
    var pts = new Float32Array(N * 2);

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
      var sky_detail = 0.8 * 1.0 + 0.2 * p.curve;   // clarity.jyotish taken as high in the sample
      var count = Math.round(300 + 9700 * sky_detail * sky_detail);
      count = Math.min(count, Math.round(W * H / (opts.hero ? 260 : 700)));  // prototype cap
      stars = [];
      for (var i = 0; i < count; i++) stars.push([rand() * W, rand() * horizon, rand() * rand() * 1.4 + 0.3, rand()]);
    }

    function polar(theta, dist) { // theta degrees, 0 = right, 90 = up, around the soul
      var a = theta * Math.PI / 180; return [cx + Math.cos(a) * dist, cy - Math.sin(a) * dist];
    }

    function paintSky() {
      var g = sctx.createLinearGradient(0, 0, 0, H);
      g.addColorStop(0, SKY.zenith); g.addColorStop(0.84, SKY.horizon); g.addColorStop(1, "#0a0e1a");
      sctx.globalAlpha = 1; sctx.fillStyle = g; sctx.fillRect(0, 0, W, H);
      sctx.fillStyle = hexA(SKY.domeTint, 0.08); sctx.fillRect(0, 0, W, H);
      // key light: Saturn's halo from its natal place (upper left), radius 40 degrees
      var k = polar(140, Math.max(W, H) * 0.42), rg = sctx.createRadialGradient(k[0], k[1], 0, k[0], k[1], Math.max(W, H) * 0.45);
      rg.addColorStop(0, hexA("#4b5bb8", 0.45 * SKY.keyI)); rg.addColorStop(1, "rgba(46,58,122,0)");
      sctx.fillStyle = rg; sctx.fillRect(0, 0, W, H);
      // Mars antardasha halo, 22 degrees
      var m = polar(65, Math.max(W, H) * 0.36), mg = sctx.createRadialGradient(m[0], m[1], 0, m[0], m[1], Math.max(W, H) * 0.16);
      mg.addColorStop(0, hexA(SKY.mars, 0.20)); mg.addColorStop(1, hexA(SKY.mars, 0));
      sctx.fillStyle = mg; sctx.fillRect(0, 0, W, H);
      // stars
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i]; sctx.fillStyle = "rgba(223,232,255," + (0.25 + s[3] * 0.6) + ")";
        sctx.fillRect(s[0], s[1], s[2] * dpr * 0.7, s[2] * dpr * 0.7);
      }
      // lagna dawn behind the soul (rim light), on the horizon
      var lg = sctx.createRadialGradient(cx, horizon, 0, cx, horizon, Math.max(W, H) * 0.42);
      lg.addColorStop(0, hexA(SKY.lagna, 0.38)); lg.addColorStop(0.5, hexA(SKY.lagna, 0.10)); lg.addColorStop(1, hexA(SKY.lagna, 0));
      sctx.fillStyle = lg; sctx.fillRect(0, 0, W, H);
      // Sade Sati setting: Saturn's ghost ring on the horizon behind the soul
      sctx.strokeStyle = "rgba(160,175,230,0.16)"; sctx.lineWidth = 1.5 * dpr;
      sctx.beginPath(); sctx.ellipse(cx, horizon, R * 2.2, R * 0.38, 0, 0, TAU); sctx.stroke();
      // horizon haze, thicker at low form resolution
      var hz = sctx.createLinearGradient(0, horizon - H * 0.12, 0, H);
      hz.addColorStop(0, "rgba(26,34,56,0)"); hz.addColorStop(0.45, "rgba(60,80,110," + (0.15 + 0.4 * (1 - p.form_resolution)) + ")"); hz.addColorStop(1, "rgba(8,10,20,0.9)");
      sctx.fillStyle = hz; sctx.fillRect(0, horizon - H * 0.12, W, H);
      // Moon: waxing crescent, 23% lit, theta 40, sharp disc
      var mo = polar(SKY.moonTheta, Math.min(W, H) * 0.48), mr = Math.max(5, R * 0.11);
      sctx.save(); sctx.beginPath(); sctx.arc(mo[0], mo[1], mr, 0, TAU); sctx.fillStyle = "rgba(20,26,44,0.9)"; sctx.fill();
      sctx.clip(); sctx.beginPath(); sctx.arc(mo[0] + mr * 2 * SKY.moonLit * 2.2, mo[1], mr, 0, TAU);
      sctx.globalCompositeOperation = "source-over"; sctx.fillStyle = "#eef1f6"; sctx.shadowColor = "#eef1f6"; sctx.shadowBlur = 10 * dpr;
      sctx.fill(); sctx.restore();
      sctx.save(); sctx.globalCompositeOperation = "destination-over"; sctx.restore();
      // Ketu: dark ring below the horizon on the left
      var ke = polar(SKY.ketuTheta, Math.min(W, H) * 0.5);
      sctx.strokeStyle = "rgba(0,0,0,0.5)"; sctx.lineWidth = 3 * dpr; sctx.beginPath(); sctx.arc(ke[0], Math.min(H - 8 * dpr, ke[1]), R * 0.14, 0, TAU); sctx.stroke();
    }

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

    // The familiar of the example chart (docs/visualizer/familiar.md section 10): a white tigress,
    // lying still in front of the soul and facing it, breathing with it. A stand-in silhouette.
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
      g.addColorStop(0, "rgba(250,252,255," + (0.95 * vis) + ")"); g.addColorStop(1, "rgba(180,200,220," + (0.75 * vis) + ")");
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
      if (!reduced) for (var i = 0; i < 24 && i < stars.length; i++) {
        var s = stars[Math.abs(i * 37 + Math.floor(t * 2)) % stars.length];
        ctx.fillStyle = "rgba(255,255,255," + (0.4 + 0.5 * Math.abs(Math.sin(t * 3 + i))) + ")"; ctx.fillRect(s[0], s[1], 1.6 * dpr, 1.6 * dpr);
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
        var mo = polar(SKY.moonTheta, Math.min(W, H) * 0.48); if (Math.hypot(x - mo[0], y - mo[1]) < R * 0.4) return "base";
        var m = polar(65, Math.max(W, H) * 0.36); if (Math.hypot(x - m[0], y - m[1]) < Math.max(W, H) * 0.14) return "shift";
        if (y > horizon - H * 0.05) return "base";
        return "sky";
      },
      still: function () { return canvas.toDataURL("image/png"); },
      stop: function () { running = false; cancelAnimationFrame(raf); if (ro) ro.disconnect(); }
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

  window.Soul = { create: create, derive: derive, STAGES: STAGES, embedRenderer: embedRenderer };
})();
