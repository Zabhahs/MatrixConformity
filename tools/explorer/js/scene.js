/* scene.js -- the 3-D view: WebGL2 point sprites and thick line segments, a 2-D canvas overlay for
   pole names and other text, the camera (turn, zoom, pan) and screen-space picking on the processor.
   The scene draws what it is given; explorer.js decides what is shown. */
(function (root) {
  "use strict";
  const PX = (root.PX = root.PX || {});
  const G = PX.gl, M4 = G.M4, R3 = G.R3;

  const LINE_VS = `#version 300 es
  layout(location=0) in vec3 a_a;
  layout(location=1) in vec3 a_b;
  layout(location=2) in vec2 a_corner;
  layout(location=3) in vec4 a_col;
  layout(location=4) in vec2 a_wd;
  uniform mat4 u_mvp;
  uniform vec2 u_vp;
  out vec4 v_col;
  out float v_dist;
  out float v_dash;
  void main() {
    vec4 pa = u_mvp * vec4(a_a, 1.0), pb = u_mvp * vec4(a_b, 1.0);
    vec2 sa = pa.xy / pa.w * u_vp * 0.5, sb = pb.xy / pb.w * u_vp * 0.5;
    vec2 dd = sb - sa;
    float L = length(dd);
    vec2 d = L > 1e-4 ? dd / L : vec2(1.0, 0.0);
    vec2 n = vec2(-d.y, d.x);
    vec4 p = a_corner.x < 0.5 ? pa : pb;
    vec2 off = n * a_corner.y * a_wd.x * 0.5;
    p.xy += off / (u_vp * 0.5) * p.w;
    gl_Position = p;
    v_col = a_col;
    v_dist = a_corner.x * L;
    v_dash = a_wd.y;
  }`;
  const LINE_FS = `#version 300 es
  precision mediump float;
  in vec4 v_col;
  in float v_dist;
  in float v_dash;
  out vec4 o;
  void main() {
    if (v_dash > 0.0 && mod(v_dist, v_dash * 2.0) > v_dash) discard;
    o = vec4(v_col.rgb * v_col.a, v_col.a);
  }`;
  const PT_VS = `#version 300 es
  layout(location=0) in vec3 a_p;
  layout(location=1) in vec4 a_col;
  layout(location=2) in vec3 a_sz;   // size px, shape, hollow
  uniform mat4 u_mvp;
  uniform float u_dpr;
  out vec4 v_col;
  flat out float v_shape;
  flat out float v_hollow;
  out float v_size;
  void main() {
    gl_Position = u_mvp * vec4(a_p, 1.0);
    gl_PointSize = a_sz.x * u_dpr;
    v_size = a_sz.x * u_dpr;
    v_col = a_col;
    v_shape = a_sz.y;
    v_hollow = a_sz.z;
  }`;
  const PT_FS = `#version 300 es
  precision mediump float;
  in vec4 v_col;
  flat in float v_shape;
  flat in float v_hollow;
  in float v_size;
  out vec4 o;
  void main() {
    vec2 c = gl_PointCoord * 2.0 - 1.0;
    c.y = -c.y;
    float d;
    int s = int(v_shape + 0.5);
    if (s == 9) {            // haze: a soft blob
      float r = length(c);
      if (r > 1.0) discard;
      float a = exp(-r * r * 4.0) * v_col.a;
      o = vec4(v_col.rgb * a, a);
      return;
    }
    if (s == 8) {            // ring (selection, nearest people)
      float r = length(c);
      if (r > 1.0 || r < 0.78) discard;
      o = vec4(v_col.rgb * v_col.a, v_col.a);
      return;
    }
    if (s == 1) d = max(abs(c.x), abs(c.y)) * 1.12;
    else if (s == 2) { vec2 q = vec2(abs(c.x), c.y + 0.2); d = max(q.x * 1.732 + q.y, -q.y * 2.0) * 0.82; }
    else if (s == 3) d = (abs(c.x) + abs(c.y)) * 0.95;
    else if (s == 4) d = min(max(abs(c.x) * 2.6, abs(c.y)), max(abs(c.x), abs(c.y) * 2.6));
    else if (s == 5) { vec2 q = vec2(abs(c.x), -c.y + 0.2); d = max(q.x * 1.732 + q.y, -q.y * 2.0) * 0.82; }
    else d = length(c);
    if (d > 1.0) discard;
    float fw = 2.5 / max(v_size, 1.0);
    if (v_hollow > 0.5 && d < 0.62 - fw) discard;
    vec3 col = v_col.rgb;
    float edge = smoothstep(0.80, 0.92, d);
    col = mix(col, col * 0.35, edge * (v_hollow > 0.5 ? 0.0 : 1.0));
    float a = v_col.a * (1.0 - smoothstep(1.0 - fw, 1.0, d));
    o = vec4(col * a, a);
  }`;

  function Scene(glCanvas, overlay) {
    this.c = glCanvas;
    this.o = overlay;
    const gl = (this.gl = glCanvas.getContext("webgl2", { antialias: true, preserveDrawingBuffer: true, premultipliedAlpha: true, alpha: false }));
    if (!gl) throw new Error("WebGL2 is not available in this browser");
    this.ctx = overlay.getContext("2d");
    this.lineProg = G.program(gl, LINE_VS, LINE_FS, "lines");
    this.ptProg = G.program(gl, PT_VS, PT_FS, "points");
    // line VAO: 14 floats per vertex
    this.lineVao = gl.createVertexArray();
    this.lineBuf = gl.createBuffer();
    gl.bindVertexArray(this.lineVao);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.lineBuf);
    const ls = 14 * 4;
    [[0, 3, 0], [1, 3, 3], [2, 2, 6], [3, 4, 8], [4, 2, 12]].forEach(([loc, n, off]) => {
      gl.enableVertexAttribArray(loc);
      gl.vertexAttribPointer(loc, n, gl.FLOAT, false, ls, off * 4);
    });
    this.ptVao = gl.createVertexArray();
    this.ptBuf = gl.createBuffer();
    gl.bindVertexArray(this.ptVao);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.ptBuf);
    const ps = 10 * 4;
    [[0, 3, 0], [1, 4, 3], [2, 3, 7]].forEach(([loc, n, off]) => {
      gl.enableVertexAttribArray(loc);
      gl.vertexAttribPointer(loc, n, gl.FLOAT, false, ps, off * 4);
    });
    gl.bindVertexArray(null);
    this.cam = { R: Scene.defaultOrbit(), dist: 5.6, pan: [0, 0], fov: 0.52, target: [0, 0, 0] };
    this.bg = [0.055, 0.07, 0.09];
    this.dpr = 1;
    this.w = 1; this.h = 1;
  }

  Scene.defaultOrbit = function () {
    return R3.mul(R3.axisAngle([1, 0, 0], 0.38), R3.axisAngle([0, 1, 0], -0.62));
  };

  Scene.prototype.resize = function () {
    const r = this.c.getBoundingClientRect();
    const dpr = root.devicePixelRatio || 1;
    this.dpr = dpr;
    this.w = Math.max(1, Math.round(r.width));
    this.h = Math.max(1, Math.round(r.height));
    [this.c, this.o].forEach((cv) => {
      const W = Math.round(this.w * dpr), H = Math.round(this.h * dpr);
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    });
  };

  // matrices for a panel (rect in CSS px)
  Scene.prototype.matrices = function (rect, cam) {
    cam = cam || this.cam;
    const t = cam.target || [0, 0, 0];
    const view = M4.mul(M4.mul(M4.translate([cam.pan[0], cam.pan[1], -cam.dist]), M4.fromRot(cam.R)), M4.translate([-t[0], -t[1], -t[2]]));
    const proj = M4.persp(cam.fov, rect.w / rect.h, 0.05, 100);
    return { view, proj, mvp: M4.mul(proj, view), rect };
  };
  // world (display) point -> [x, y] CSS px in the whole canvas, camera-space z, w
  Scene.prototype.project = function (m, p) {
    const c = M4.xform(m.mvp, p);
    const v = M4.xform(m.view, p);
    if (c[3] <= 1e-6) return null;
    return [m.rect.x + (c[0] / c[3] * 0.5 + 0.5) * m.rect.w, m.rect.y + (1 - (c[1] / c[3] * 0.5 + 0.5)) * m.rect.h, v[2], c[3]];
  };
  // camera-space direction of a world direction (for "far side" fading)
  Scene.prototype.camDir = function (d, cam) { return R3.apply((cam || this.cam).R, d); };

  Scene.prototype.begin = function () {
    const gl = this.gl;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, this.c.width, this.c.height);
    gl.disable(gl.SCISSOR_TEST);
    gl.clearColor(this.bg[0], this.bg[1], this.bg[2], 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    const ctx = this.ctx;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.o.width, this.o.height);
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
  };

  // segs: [{a, b, c: [r, g, b, a], w, dash}]; pts: [{p, s, c: [r, g, b, a], shape, hollow}]
  Scene.prototype.drawPanel = function (m, segs, pts, additive) {
    const gl = this.gl, dpr = this.dpr, r = m.rect;
    const vx = Math.round(r.x * dpr), vy = Math.round((this.h - r.y - r.h) * dpr), vw = Math.round(r.w * dpr), vh = Math.round(r.h * dpr);
    gl.viewport(vx, vy, vw, vh);
    gl.enable(gl.SCISSOR_TEST);
    gl.scissor(vx, vy, vw, vh);
    gl.enable(gl.BLEND);
    gl.disable(gl.DEPTH_TEST);
    if (segs && segs.length) {
      const f = new Float32Array(segs.length * 6 * 14);
      let o = 0;
      const corners = [[0, -1], [1, -1], [1, 1], [0, -1], [1, 1], [0, 1]];
      for (let i = 0; i < segs.length; i++) {
        const s = segs[i];
        for (let k = 0; k < 6; k++) {
          f[o++] = s.a[0]; f[o++] = s.a[1]; f[o++] = s.a[2];
          f[o++] = s.b[0]; f[o++] = s.b[1]; f[o++] = s.b[2];
          f[o++] = corners[k][0]; f[o++] = corners[k][1];
          f[o++] = s.c[0]; f[o++] = s.c[1]; f[o++] = s.c[2]; f[o++] = s.c[3];
          f[o++] = (s.w || 1) * dpr; f[o++] = (s.dash || 0) * dpr;
        }
      }
      gl.useProgram(this.lineProg.p);
      gl.uniformMatrix4fv(this.lineProg.u.u_mvp, false, m.mvp);
      gl.uniform2f(this.lineProg.u.u_vp, vw, vh);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.bindVertexArray(this.lineVao);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.lineBuf);
      gl.bufferData(gl.ARRAY_BUFFER, f, gl.DYNAMIC_DRAW);
      gl.drawArrays(gl.TRIANGLES, 0, segs.length * 6);
    }
    if (pts && pts.length) {
      const f = new Float32Array(pts.length * 10);
      let o = 0;
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i];
        f[o++] = p.p[0]; f[o++] = p.p[1]; f[o++] = p.p[2];
        f[o++] = p.c[0]; f[o++] = p.c[1]; f[o++] = p.c[2]; f[o++] = p.c[3];
        f[o++] = p.s; f[o++] = p.shape || 0; f[o++] = p.hollow ? 1 : 0;
      }
      gl.useProgram(this.ptProg.p);
      gl.uniformMatrix4fv(this.ptProg.u.u_mvp, false, m.mvp);
      gl.uniform1f(this.ptProg.u.u_dpr, dpr);
      if (additive) gl.blendFunc(gl.ONE, gl.ONE); else gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.bindVertexArray(this.ptVao);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.ptBuf);
      gl.bufferData(gl.ARRAY_BUFFER, f, gl.DYNAMIC_DRAW);
      gl.drawArrays(gl.POINTS, 0, pts.length);
    }
    gl.bindVertexArray(null);
  };

  // ---- the density haze: thousands of large soft sprites are the costly pass (about 4x the rest at 5,000
  // people with software GL). They are drawn at half resolution into an offscreen texture (a quarter of the
  // pixels), kept while the camera and the points stay as they are, and laid over the panel with one quad.
  const BLIT_VS = `#version 300 es
  layout(location=0) in vec2 a_p;
  uniform vec2 u_uv0;
  uniform vec2 u_uvs;
  out vec2 v_uv;
  void main() { v_uv = u_uv0 + (a_p * 0.5 + 0.5) * u_uvs; gl_Position = vec4(a_p, 0.0, 1.0); }`;
  const BLIT_FS = `#version 300 es
  precision mediump float;
  in vec2 v_uv;
  uniform sampler2D u_t;
  out vec4 o;
  void main() { o = texture(u_t, v_uv); }`;
  Scene.prototype.hazeTarget = function () {
    const gl = this.gl, W = Math.max(1, Math.ceil(this.c.width / 2)), H = Math.max(1, Math.ceil(this.c.height / 2));
    if (this.haze && this.haze.W === W && this.haze.H === H) return this.haze;
    if (!this.blitProg) {
      this.blitProg = G.program(gl, BLIT_VS, BLIT_FS, "haze blit");
      this.blitVao = gl.createVertexArray();
      const b = gl.createBuffer();
      gl.bindVertexArray(this.blitVao);
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 8, 0);
      gl.bindVertexArray(null);
    }
    if (this.haze) { gl.deleteTexture(this.haze.tex); gl.deleteFramebuffer(this.haze.fb); }
    const tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, W, H, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    this.haze = { W, H, tex, fb, keys: {} };
    this.hazeStats = this.hazeStats || { drawn: 0, reused: 0 };
    return this.haze;
  };
  Scene.prototype.drawHaze = function (m, pts) {
    const gl = this.gl, dpr = this.dpr, r = m.rect, T = this.hazeTarget();
    // what the haze shows: the camera, the panel and every blob; unchanged -> the texture is reused
    let h = pts.length * 7.31 + r.x * 3 + r.y * 5 + r.w * 7 + r.h * 11;
    for (let k = 0; k < 16; k++) h += m.mvp[k] * (k + 1.37);
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i], q = (i % 97) + 1.618;
      h += (p.p[0] * 3.1 + p.p[1] * 5.3 + p.p[2] * 7.7 + p.s * 0.11 + p.c[0] * 1.9 + p.c[1] * 2.3 + p.c[2] * 2.9 + p.c[3] * 4.1) * q;
    }
    const rk = [r.x, r.y, r.w, r.h].join(",");
    const vx = Math.round(r.x * dpr), vy = Math.round((this.h - r.y - r.h) * dpr), vw = Math.round(r.w * dpr), vh = Math.round(r.h * dpr);
    if (T.keys[rk] !== h) {
      T.keys[rk] = h;
      this.hazeStats.drawn++;
      const hx = Math.floor(vx / 2), hy = Math.floor(vy / 2), hw = Math.ceil(vw / 2), hh = Math.ceil(vh / 2);
      gl.bindFramebuffer(gl.FRAMEBUFFER, T.fb);
      gl.viewport(hx, hy, hw, hh);
      gl.enable(gl.SCISSOR_TEST);
      gl.scissor(hx, hy, hw, hh);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      const f = new Float32Array(pts.length * 10);
      let o = 0;
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i];
        f[o++] = p.p[0]; f[o++] = p.p[1]; f[o++] = p.p[2];
        f[o++] = p.c[0]; f[o++] = p.c[1]; f[o++] = p.c[2]; f[o++] = p.c[3];
        f[o++] = p.s; f[o++] = p.shape || 0; f[o++] = 0;
      }
      gl.useProgram(this.ptProg.p);
      gl.uniformMatrix4fv(this.ptProg.u.u_mvp, false, m.mvp);
      gl.uniform1f(this.ptProg.u.u_dpr, dpr * 0.5);
      gl.enable(gl.BLEND);
      gl.disable(gl.DEPTH_TEST);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.bindVertexArray(this.ptVao);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.ptBuf);
      gl.bufferData(gl.ARRAY_BUFFER, f, gl.DYNAMIC_DRAW);
      gl.drawArrays(gl.POINTS, 0, pts.length);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.clearColor(this.bg[0], this.bg[1], this.bg[2], 1);
    } else this.hazeStats.reused++;
    // lay the panel's part of the texture over the panel
    gl.viewport(vx, vy, vw, vh);
    gl.enable(gl.SCISSOR_TEST);
    gl.scissor(vx, vy, vw, vh);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE);
    gl.useProgram(this.blitProg.p);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, T.tex);
    gl.uniform1i(this.blitProg.u.u_t, 0);
    gl.uniform2f(this.blitProg.u.u_uv0, vx / this.c.width, vy / this.c.height);
    gl.uniform2f(this.blitProg.u.u_uvs, vw / this.c.width, vh / this.c.height);
    gl.bindVertexArray(this.blitVao);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
    gl.bindVertexArray(null);
  };

  // ---- labels: greedy placement without overlaps; leader lines when moved off their anchor
  // items: [{x, y (anchor, CSS px), dx, dy (outward, screen), text, color, alpha, bold, size, prio, bg, maxR}]
  Scene.prototype.placeLabels = function (items, rect, blocked) {
    const ctx = this.ctx;
    const placed = (blocked || []).slice();
    const out = [];
    const pad = 2;
    let cur = null;  // the item being placed: a tick's number may sit by the end-tick boxes
    const hit = (b) => {
      if (b.x < rect.x + 2 || b.y < rect.y + 2 || b.x + b.w > rect.x + rect.w - 2 || b.y + b.h > rect.y + rect.h - 2) return true;
      for (let i = 0; i < placed.length; i++) {
        const q = placed[i];
        if (q.tickBox && cur && cur.tick) continue;
        if (b.x < q.x + q.w + pad && b.x + b.w + pad > q.x && b.y < q.y + q.h + pad && b.y + b.h + pad > q.y) return true;
      }
      return false;
    };
    items.slice().sort((a, b) => b.prio - a.prio).forEach((it) => {
      cur = it;
      const size = it.size || 12;
      ctx.font = (it.bold ? "600 " : "") + size + "px system-ui, -apple-system, Segoe UI, sans-serif";
      const w = Math.ceil(ctx.measureText(it.text).width) + 8, h = size + 6;
      let dx = it.dx || 0, dy = it.dy || 0;
      const l = Math.hypot(dx, dy);
      if (l < 1e-3) { dx = 1; dy = 0; } else { dx /= l; dy /= l; }
      const box = (r, t) => {
        let x, y;
        if (Math.abs(dx) >= 0.45) {        // beside the anchor, shifted up or down
          x = dx > 0 ? it.x + r * dx : it.x + r * dx - w;
          y = it.y + r * dy - h / 2 + t * (h + 2);
        } else {                            // above or below the anchor, shifted sideways
          x = it.x + r * dx - w / 2 + t * (w * 0.5 + 4);
          y = dy > 0 ? it.y + r * dy : it.y + r * dy - h;
        }
        // slide inward at the panel's edges rather than be cut off
        x = Math.max(rect.x + 3, Math.min(rect.x + rect.w - 3 - w, x));
        y = Math.max(rect.y + 3, Math.min(rect.y + rect.h - 3 - h, y));
        return { x: Math.round(x), y: Math.round(y), w, h };
      };
      let found = null;
      const maxR = it.maxR === undefined ? 90 : it.maxR;
      const rs = [4, 12, 22, 34, 48, 64, 82, 104, 130].filter((r) => r <= maxR + 4);
      const ts = it.fixed ? [0] : [0, 1, -1, 2, -2, 3, -3];
      outer: for (const r of rs) for (const t of ts) {
        const b = box(r, t);
        if (!hit(b)) { found = b; break outer; }
      }
      if (!found && it.column) {
        // a side column with a leader line
        const left = it.x < rect.x + rect.w / 2;
        for (let k = 0; k < 60 && !found; k++) {
          const t = (k % 2 ? 1 : -1) * Math.ceil(k / 2);
          const b = { x: left ? rect.x + 6 : rect.x + rect.w - 6 - w, y: Math.round(it.y - h / 2 + t * (h + 2)), w, h };
          if (!hit(b)) found = b;
        }
      }
      if (!found) { if (it.must) found = box(rs[0] || 4, 0); else return; }
      placed.push(found);
      out.push({ it, b: found, size });
    });
    return out;
  };

  Scene.prototype.drawLabels = function (placedLabels) {
    const ctx = this.ctx;
    placedLabels.forEach(({ it, b, size }) => {
      const cx = Math.max(b.x, Math.min(it.x, b.x + b.w)), cy = Math.max(b.y, Math.min(it.y, b.y + b.h));
      const far = Math.hypot(cx - it.x, cy - it.y);
      ctx.globalAlpha = it.alpha === undefined ? 1 : it.alpha;
      if (it.leadFrom) {
        // a short solid leader from the point the name belongs to (a line's end, a spike's tip)
        const lx = Math.max(b.x, Math.min(it.leadFrom[0], b.x + b.w)), ly = Math.max(b.y, Math.min(it.leadFrom[1], b.y + b.h));
        if (Math.hypot(lx - it.leadFrom[0], ly - it.leadFrom[1]) > 3) {
          ctx.strokeStyle = it.color;
          ctx.globalAlpha *= 0.65;
          ctx.lineWidth = 1;
          ctx.beginPath(); ctx.moveTo(it.leadFrom[0], it.leadFrom[1]); ctx.lineTo(lx, ly); ctx.stroke();
          ctx.fillStyle = it.color;
          ctx.beginPath(); ctx.arc(it.leadFrom[0], it.leadFrom[1], 1.8, 0, Math.PI * 2); ctx.fill();
          ctx.globalAlpha = it.alpha === undefined ? 1 : it.alpha;
        }
      } else if (far > 16 && it.leader !== false) {
        ctx.strokeStyle = it.color;
        ctx.globalAlpha *= 0.4;
        ctx.lineWidth = 0.8;
        ctx.setLineDash([2, 3]);
        ctx.beginPath(); ctx.moveTo(it.x, it.y); ctx.lineTo(cx, cy); ctx.stroke();
        ctx.setLineDash([]);
        ctx.globalAlpha = it.alpha === undefined ? 1 : it.alpha;
      }
      if (it.bg !== false) {
        // a pole name's backing keeps its full strength when the name fades with depth, so the name stays
        // apart from the points and the haze behind it
        if (it.halo) ctx.globalAlpha = 1;
        ctx.fillStyle = it.bg || (it.halo ? "rgba(10,13,17,0.86)" : "rgba(14,18,23,0.78)");
        ctx.fillRect(b.x, b.y, b.w, b.h);
        ctx.globalAlpha = it.alpha === undefined ? 1 : it.alpha;
      }
      ctx.font = (it.bold ? "600 " : "") + size + "px system-ui, -apple-system, Segoe UI, sans-serif";
      ctx.textBaseline = "middle";
      if (it.halo) {
        // a dark halo round the letters
        ctx.save();
        ctx.globalAlpha = 1;
        ctx.strokeStyle = "rgba(6,8,11,0.95)"; ctx.lineWidth = 3; ctx.lineJoin = "round";
        ctx.strokeText(it.text, b.x + 4, b.y + b.h / 2 + 0.5);
        ctx.restore();
        // a far-side name fades with depth, but not below 0.65, so it still reads over its backing
        ctx.globalAlpha = Math.max(0.65, it.alpha === undefined ? 1 : it.alpha);
      }
      ctx.fillStyle = it.color;
      ctx.fillText(it.text, b.x + 4, b.y + b.h / 2 + 0.5);
    });
    ctx.globalAlpha = 1;
  };

  // nearest projected point to (x, y) within reach; screen: [{i, x, y, r}]
  Scene.pick = function (screen, x, y, reach) {
    let best = -1, bd = Infinity;
    for (let k = 0; k < screen.length; k++) {
      const s = screen[k];
      const d = Math.hypot(s.x - x, s.y - y);
      if (d <= Math.max(reach, s.r + 3) && d < bd) { bd = d; best = s.i; }
    }
    return best;
  };

  PX.Scene = Scene;
})(window);
