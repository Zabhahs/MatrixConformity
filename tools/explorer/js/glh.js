/* glh.js -- WebGL2 and vector helpers for the explorer, as classic-script globals (window.PX.gl).
   Copied and trimmed from modules/visualizer/renderer/gl.js (shader compile and link, column-major
   4x4 matrices, vector maths, hex colours); the explorer does not load or depend on the renderer's files.
   Added here: 3x3 rotations and quaternions for gliding between views. */
(function (root) {
  "use strict";
  const PX = (root.PX = root.PX || {});

  function compile(gl, type, src, label) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error("compile failed: " + label + "\n" + gl.getShaderInfoLog(s));
    return s;
  }

  // A linked program with its uniform locations by name.
  function program(gl, vs, fs, label) {
    const p = gl.createProgram();
    const v = compile(gl, gl.VERTEX_SHADER, vs, label + " (vertex)");
    const f = compile(gl, gl.FRAGMENT_SHADER, fs, label + " (fragment)");
    gl.attachShader(p, v);
    gl.attachShader(p, f);
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("link failed: " + label + "\n" + gl.getProgramInfoLog(p));
    gl.deleteShader(v);
    gl.deleteShader(f);
    const u = {};
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) {
      const info = gl.getActiveUniform(p, i);
      u[info.name.replace(/\[0\]$/, "")] = gl.getUniformLocation(p, info.name);
    }
    return { p, u };
  }

  // ---- column-major Float32Array(16), as in the renderer's M4
  const M4 = {
    ident() { const m = new Float32Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; },
    mul(a, b) {
      const o = new Float32Array(16);
      for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
        let s = 0;
        for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k];
        o[c * 4 + r] = s;
      }
      return o;
    },
    persp(fovy, aspect, n, f) {
      const t = 1 / Math.tan(fovy / 2), o = new Float32Array(16);
      o[0] = t / aspect; o[5] = t; o[10] = (f + n) / (n - f); o[11] = -1; o[14] = (2 * f * n) / (n - f);
      return o;
    },
    translate(t) { const o = M4.ident(); o[12] = t[0]; o[13] = t[1]; o[14] = t[2]; return o; },
    // a 3x3 row-major rotation [[...],[...],[...]] as a 4x4
    fromRot(R) {
      const o = M4.ident();
      for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[c * 4 + r] = R[r][c];
      return o;
    },
    xform(m, v) {
      const x = v[0], y = v[1], z = v[2], w = v.length > 3 ? v[3] : 1;
      return [m[0] * x + m[4] * y + m[8] * z + m[12] * w, m[1] * x + m[5] * y + m[9] * z + m[13] * w,
        m[2] * x + m[6] * y + m[10] * z + m[14] * w, m[3] * x + m[7] * y + m[11] * z + m[15] * w];
    },
  };

  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function scale(a, s) { return [a[0] * s, a[1] * s, a[2] * s]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function len(a) { return Math.hypot(a[0], a[1], a[2]); }
  function norm(a) { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function lerp3(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }

  // ---- 3x3 rotations (row-major arrays of rows) and unit quaternions [x, y, z, w]
  const R3 = {
    ident() { return [[1, 0, 0], [0, 1, 0], [0, 0, 1]]; },
    mul(a, b) {
      const o = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
      for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[r][c] = a[r][0] * b[0][c] + a[r][1] * b[1][c] + a[r][2] * b[2][c];
      return o;
    },
    apply(R, v) { return [dot(R[0], v), dot(R[1], v), dot(R[2], v)]; },
    transpose(R) { return [[R[0][0], R[1][0], R[2][0]], [R[0][1], R[1][1], R[2][1]], [R[0][2], R[1][2], R[2][2]]]; },
    axisAngle(axis, ang) {
      const [x, y, z] = norm(axis), c = Math.cos(ang), s = Math.sin(ang), t = 1 - c;
      return [[t * x * x + c, t * x * y - s * z, t * x * z + s * y],
        [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
        [t * x * z - s * y, t * y * z + s * x, t * z * z + c]];
    },
    // the shortest rotation taking unit vector a to unit vector b
    between(a, b) {
      a = norm(a); b = norm(b);
      const c = dot(a, b);
      if (c > 0.999999) return R3.ident();
      if (c < -0.999999) {
        const p = Math.abs(a[0]) < 0.9 ? [1, 0, 0] : [0, 1, 0];
        return R3.axisAngle(norm(cross(a, p)), Math.PI);
      }
      return R3.axisAngle(norm(cross(a, b)), Math.acos(c));
    },
    // re-orthonormalise (Gram-Schmidt on rows)
    ortho(R) {
      const x = norm(R[0]), y0 = R[1], y = norm(sub(y0, scale(x, dot(x, y0)))), z = cross(x, y);
      return [x, y, z];
    },
    toQuat(m) {
      const tr = m[0][0] + m[1][1] + m[2][2];
      let x, y, z, w;
      if (tr > 0) {
        const s = Math.sqrt(tr + 1) * 2;
        w = 0.25 * s; x = (m[2][1] - m[1][2]) / s; y = (m[0][2] - m[2][0]) / s; z = (m[1][0] - m[0][1]) / s;
      } else if (m[0][0] > m[1][1] && m[0][0] > m[2][2]) {
        const s = Math.sqrt(1 + m[0][0] - m[1][1] - m[2][2]) * 2;
        w = (m[2][1] - m[1][2]) / s; x = 0.25 * s; y = (m[0][1] + m[1][0]) / s; z = (m[0][2] + m[2][0]) / s;
      } else if (m[1][1] > m[2][2]) {
        const s = Math.sqrt(1 + m[1][1] - m[0][0] - m[2][2]) * 2;
        w = (m[0][2] - m[2][0]) / s; x = (m[0][1] + m[1][0]) / s; y = 0.25 * s; z = (m[1][2] + m[2][1]) / s;
      } else {
        const s = Math.sqrt(1 + m[2][2] - m[0][0] - m[1][1]) * 2;
        w = (m[1][0] - m[0][1]) / s; x = (m[0][2] + m[2][0]) / s; y = (m[1][2] + m[2][1]) / s; z = 0.25 * s;
      }
      const l = Math.hypot(x, y, z, w);
      return [x / l, y / l, z / l, w / l];
    },
    fromQuat(q) {
      const [x, y, z, w] = q;
      return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]];
    },
    slerp(A, B, t) {
      const a = R3.toQuat(A);
      let b = R3.toQuat(B);
      let c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3];
      if (c < 0) { b = b.map((v) => -v); c = -c; }
      let k0, k1;
      if (c > 0.9995) { k0 = 1 - t; k1 = t; } else {
        const th = Math.acos(c), s = Math.sin(th);
        k0 = Math.sin((1 - t) * th) / s; k1 = Math.sin(t * th) / s;
      }
      const q = [0, 1, 2, 3].map((i) => a[i] * k0 + b[i] * k1);
      const l = Math.hypot(q[0], q[1], q[2], q[3]);
      return R3.fromQuat(q.map((v) => v / l));
    },
  };

  function hexRgb(hex) {
    const n = parseInt(String(hex || "#888888").slice(1), 16);
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }
  function rgbHex(c) {
    return "#" + c.map((v) => Math.max(0, Math.min(255, Math.round(v * 255))).toString(16).padStart(2, "0")).join("");
  }
  function mix(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }

  PX.gl = { program, M4, R3, sub, add, scale, dot, cross, len, norm, lerp3, hexRgb, rgbHex, mix };
})(window);
