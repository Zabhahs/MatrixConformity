// gl.js -- small WebGL2 helpers for the soul renderer: programs with automatic uniform and sampler
// binding, render targets, meshes and matrices. No libraries.

export const FULLSCREEN_VS = `#version 300 es
out vec2 v_uv;
void main() {
    vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    v_uv = p;
    gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}
`;

// Insert lines right after the #version line.
export function withDefines(src, defines) {
  const lines = src.split("\n");
  const i = lines.findIndex((l) => l.trim().startsWith("#version"));
  lines.splice(i + 1, 0, ...defines.map((d) => "#define " + d));
  return lines.join("\n");
}

const SAMPLER_TYPES = new Set([0x8b5e, 0x8b62, 0x8b5f, 0x8b60]);

export class Program {
  constructor(gl, vs, fs, label) {
    this.gl = gl;
    this.label = label;
    const p = gl.createProgram();
    const v = compile(gl, gl.VERTEX_SHADER, vs, label + " (vertex)");
    const f = compile(gl, gl.FRAGMENT_SHADER, fs, label + " (fragment)");
    gl.attachShader(p, v);
    gl.attachShader(p, f);
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
      throw new Error("link failed: " + label + "\n" + gl.getProgramInfoLog(p));
    }
    gl.deleteShader(v);
    gl.deleteShader(f);
    this.p = p;
    this.u = new Map();
    this.samplers = [];
    gl.useProgram(p);
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    let unit = 0;
    for (let i = 0; i < n; i++) {
      const info = gl.getActiveUniform(p, i);
      const name = info.name;
      const loc = gl.getUniformLocation(p, name);
      const e = { loc, type: info.type, size: info.size, name };
      this.u.set(name, e);
      if (name.endsWith("[0]")) this.u.set(name.slice(0, -3), e);
      if (SAMPLER_TYPES.has(info.type)) {
        e.unit = unit++;
        gl.uniform1i(loc, e.unit);
        this.samplers.push(e);
      }
    }
  }

  use() {
    this.gl.useProgram(this.p);
    return this;
  }

  // Set many uniforms; names that the program does not use are skipped.
  set(values) {
    const gl = this.gl;
    for (const name in values) {
      const e = this.u.get(name);
      if (!e || SAMPLER_TYPES.has(e.type)) continue;
      let v = values[name];
      if (v === undefined || v === null) continue;
      if (typeof v === "boolean") v = v ? 1 : 0;
      const arr = typeof v === "number" ? null : ArrayBuffer.isView(v) ? v : Float32Array.from(v.flat(2));
      switch (e.type) {
        case 0x1406: e.size > 1 ? gl.uniform1fv(e.loc, arr) : gl.uniform1f(e.loc, arr ? arr[0] : v); break;
        case 0x8b50: gl.uniform2fv(e.loc, arr); break;
        case 0x8b51: gl.uniform3fv(e.loc, arr); break;
        case 0x8b52: gl.uniform4fv(e.loc, arr); break;
        case 0x1404: case 0x8b56: gl.uniform1i(e.loc, arr ? arr[0] : v); break;
        case 0x8b5b: gl.uniformMatrix3fv(e.loc, false, arr); break;
        case 0x8b5c: gl.uniformMatrix4fv(e.loc, false, arr); break;
        default: break;
      }
    }
    return this;
  }

  // Bind textures by sampler name; every sampler the program has gets a texture of its kind.
  tex(textures, defaults) {
    const gl = this.gl;
    for (const s of this.samplers) {
      let t = textures[s.name];
      if (!t) t = s.type === 0x8b62 ? defaults.shadow : defaults.black;
      gl.activeTexture(gl.TEXTURE0 + s.unit);
      gl.bindTexture(gl.TEXTURE_2D, t);
    }
    return this;
  }
}

function compile(gl, type, src, label) {
  const s = gl.createShader(type);
  gl.shaderSource(s, src);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
    const log = gl.getShaderInfoLog(s);
    throw new Error("compile failed: " + label + "\n" + log);
  }
  return s;
}

export function texture(gl, w, h, opts = {}) {
  const t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t);
  const f = opts.filter || gl.NEAREST;
  // opts.mipmap (colour data only): mip levels, each sampled at its nearest texel
  const mip = !!opts.mipmap && !opts.depth && !opts.hdr;
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? (f === gl.LINEAR ? gl.LINEAR_MIPMAP_NEAREST : gl.NEAREST_MIPMAP_NEAREST) : f);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, opts.wrap || gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, opts.wrap || gl.CLAMP_TO_EDGE);
  if (opts.depth) {
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, w, h, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
    if (opts.compare) {
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
    }
  } else if (opts.hdr) {
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);
  } else {
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, opts.data || null);
    if (mip) gl.generateMipmap(gl.TEXTURE_2D);
  }
  return t;
}

export class Target {
  // colour: number of colour attachments; depth: "texture" | "buffer" | null
  constructor(gl, w, h, { colour = 1, hdr = false, depth = null, filter } = {}) {
    this.gl = gl;
    this.w = w;
    this.h = h;
    this.fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb);
    this.tex = [];
    const bufs = [];
    for (let i = 0; i < colour; i++) {
      const t = texture(gl, w, h, { hdr, filter });
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0);
      this.tex.push(t);
      bufs.push(gl.COLOR_ATTACHMENT0 + i);
    }
    if (depth === "texture") {
      this.depth = texture(gl, w, h, { depth: true });
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.depth, 0);
    } else if (depth === "buffer") {
      const rb = gl.createRenderbuffer();
      gl.bindRenderbuffer(gl.RENDERBUFFER, rb);
      gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb);
      this.rb = rb;
    }
    gl.drawBuffers(bufs.length ? bufs : [gl.NONE]);
    const st = gl.checkFramebufferStatus(gl.FRAMEBUFFER);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    if (st !== gl.FRAMEBUFFER_COMPLETE) throw new Error("framebuffer incomplete: 0x" + st.toString(16));
  }

  bind(clear) {
    const gl = this.gl;
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb);
    gl.viewport(0, 0, this.w, this.h);
    if (clear) {
      gl.clearColor(clear[0], clear[1], clear[2], clear[3]);
      gl.clearDepth(1);
      gl.clear(gl.COLOR_BUFFER_BIT | (this.depth || this.rb ? gl.DEPTH_BUFFER_BIT : 0));
    }
    return this;
  }

  dispose() {
    const gl = this.gl;
    this.tex.forEach((t) => gl.deleteTexture(t));
    if (this.depth) gl.deleteTexture(this.depth);
    if (this.rb) gl.deleteRenderbuffer(this.rb);
    gl.deleteFramebuffer(this.fb);
  }
}

// An un-indexed triangle mesh. The default attribute layout is ps1_vertex.glsl's (position, normal,
// uv, tangent, edge, faceCentre at locations 0-5); `layout` gives another as [[name, size], ...],
// attribute i at location i.
export const PS1_LAYOUT = [["position", 3], ["normal", 3], ["uv", 2], ["tangent", 4], ["edge", 1], ["faceCentre", 3]];

export class Mesh {
  constructor(gl, dynamic = false, layout = PS1_LAYOUT) {
    this.gl = gl;
    this.layout = layout;
    this.vao = gl.createVertexArray();
    this.bufs = [];
    this.count = 0;
    this.usage = dynamic ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW;
    gl.bindVertexArray(this.vao);
    layout.forEach(([, n], i) => {
      const b = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.enableVertexAttribArray(i);
      gl.vertexAttribPointer(i, n, gl.FLOAT, false, 0, 0);
      this.bufs.push(b);
    });
    gl.bindVertexArray(null);
  }

  // g: one Float32Array per attribute of the layout, by name
  upload(g) {
    const gl = this.gl;
    this.layout.forEach(([name], i) => {
      gl.bindBuffer(gl.ARRAY_BUFFER, this.bufs[i]);
      gl.bufferData(gl.ARRAY_BUFFER, g[name], this.usage);
    });
    this.count = g[this.layout[0][0]].length / this.layout[0][1];
  }

  draw() {
    if (!this.count) return;
    const gl = this.gl;
    gl.bindVertexArray(this.vao);
    gl.drawArrays(gl.TRIANGLES, 0, this.count);
    gl.bindVertexArray(null);
  }

  dispose() {
    this.bufs.forEach((b) => this.gl.deleteBuffer(b));
    this.gl.deleteVertexArray(this.vao);
  }
}

// ---- small matrix library (column-major Float32Array(16))
export const M4 = {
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
  ortho(l, r, b, t, n, f) {
    const o = M4.ident();
    o[0] = 2 / (r - l); o[5] = 2 / (t - b); o[10] = -2 / (f - n);
    o[12] = -(r + l) / (r - l); o[13] = -(t + b) / (t - b); o[14] = -(f + n) / (f - n);
    return o;
  },
  lookAt(eye, at, up) {
    const z = norm(sub(eye, at)), x = norm(cross(up, z)), y = cross(z, x), o = M4.ident();
    o[0] = x[0]; o[4] = x[1]; o[8] = x[2];
    o[1] = y[0]; o[5] = y[1]; o[9] = y[2];
    o[2] = z[0]; o[6] = z[1]; o[10] = z[2];
    o[12] = -dot(x, eye); o[13] = -dot(y, eye); o[14] = -dot(z, eye);
    return o;
  },
  trs(t, ry, s) {
    const c = Math.cos(ry), sn = Math.sin(ry), o = M4.ident();
    o[0] = c * s; o[2] = -sn * s; o[8] = sn * s; o[10] = c * s; o[5] = s;
    o[12] = t[0]; o[13] = t[1]; o[14] = t[2];
    return o;
  },
  // rotation by angle (radians, right-handed) about a unit axis
  rotAxis(axis, angle) {
    const [x, y, z] = norm(axis), c = Math.cos(angle), s = Math.sin(angle), t = 1 - c, o = M4.ident();
    o[0] = t * x * x + c; o[1] = t * x * y + s * z; o[2] = t * x * z - s * y;
    o[4] = t * x * y - s * z; o[5] = t * y * y + c; o[6] = t * y * z + s * x;
    o[8] = t * x * z + s * y; o[9] = t * y * z - s * x; o[10] = t * z * z + c;
    return o;
  },
  // translation and uniform scale
  ts(t, s) {
    const o = M4.ident();
    o[0] = o[5] = o[10] = s;
    o[12] = t[0]; o[13] = t[1]; o[14] = t[2];
    return o;
  },
  invert(m) {
    const inv = new Float32Array(16);
    inv[0] = m[5] * m[10] * m[15] - m[5] * m[11] * m[14] - m[9] * m[6] * m[15] + m[9] * m[7] * m[14] + m[13] * m[6] * m[11] - m[13] * m[7] * m[10];
    inv[4] = -m[4] * m[10] * m[15] + m[4] * m[11] * m[14] + m[8] * m[6] * m[15] - m[8] * m[7] * m[14] - m[12] * m[6] * m[11] + m[12] * m[7] * m[10];
    inv[8] = m[4] * m[9] * m[15] - m[4] * m[11] * m[13] - m[8] * m[5] * m[15] + m[8] * m[7] * m[13] + m[12] * m[5] * m[11] - m[12] * m[7] * m[9];
    inv[12] = -m[4] * m[9] * m[14] + m[4] * m[10] * m[13] + m[8] * m[5] * m[14] - m[8] * m[6] * m[13] - m[12] * m[5] * m[10] + m[12] * m[6] * m[9];
    inv[1] = -m[1] * m[10] * m[15] + m[1] * m[11] * m[14] + m[9] * m[2] * m[15] - m[9] * m[3] * m[14] - m[13] * m[2] * m[11] + m[13] * m[3] * m[10];
    inv[5] = m[0] * m[10] * m[15] - m[0] * m[11] * m[14] - m[8] * m[2] * m[15] + m[8] * m[3] * m[14] + m[12] * m[2] * m[11] - m[12] * m[3] * m[10];
    inv[9] = -m[0] * m[9] * m[15] + m[0] * m[11] * m[13] + m[8] * m[1] * m[15] - m[8] * m[3] * m[13] - m[12] * m[1] * m[11] + m[12] * m[3] * m[9];
    inv[13] = m[0] * m[9] * m[14] - m[0] * m[10] * m[13] - m[8] * m[1] * m[14] + m[8] * m[2] * m[13] + m[12] * m[1] * m[10] - m[12] * m[2] * m[9];
    inv[2] = m[1] * m[6] * m[15] - m[1] * m[7] * m[14] - m[5] * m[2] * m[15] + m[5] * m[3] * m[14] + m[13] * m[2] * m[7] - m[13] * m[3] * m[6];
    inv[6] = -m[0] * m[6] * m[15] + m[0] * m[7] * m[14] + m[4] * m[2] * m[15] - m[4] * m[3] * m[14] - m[12] * m[2] * m[7] + m[12] * m[3] * m[6];
    inv[10] = m[0] * m[5] * m[15] - m[0] * m[7] * m[13] - m[4] * m[1] * m[15] + m[4] * m[3] * m[13] + m[12] * m[1] * m[7] - m[12] * m[3] * m[5];
    inv[14] = -m[0] * m[5] * m[14] + m[0] * m[6] * m[13] + m[4] * m[1] * m[14] - m[4] * m[2] * m[13] - m[12] * m[1] * m[6] + m[12] * m[2] * m[5];
    inv[3] = -m[1] * m[6] * m[11] + m[1] * m[7] * m[10] + m[5] * m[2] * m[11] - m[5] * m[3] * m[10] - m[9] * m[2] * m[7] + m[9] * m[3] * m[6];
    inv[7] = m[0] * m[6] * m[11] - m[0] * m[7] * m[10] - m[4] * m[2] * m[11] + m[4] * m[3] * m[10] + m[8] * m[2] * m[7] - m[8] * m[3] * m[6];
    inv[11] = -m[0] * m[5] * m[11] + m[0] * m[7] * m[9] + m[4] * m[1] * m[11] - m[4] * m[3] * m[9] - m[8] * m[1] * m[7] + m[8] * m[3] * m[5];
    inv[15] = m[0] * m[5] * m[10] - m[0] * m[6] * m[9] - m[4] * m[1] * m[10] + m[4] * m[2] * m[9] + m[8] * m[1] * m[6] - m[8] * m[2] * m[5];
    let det = m[0] * inv[0] + m[1] * inv[4] + m[2] * inv[8] + m[3] * inv[12];
    det = det ? 1 / det : 0;
    for (let i = 0; i < 16; i++) inv[i] *= det;
    return inv;
  },
  xform(m, v) {
    const x = v[0], y = v[1], z = v[2], w = v.length > 3 ? v[3] : 1;
    return [m[0] * x + m[4] * y + m[8] * z + m[12] * w, m[1] * x + m[5] * y + m[9] * z + m[13] * w,
      m[2] * x + m[6] * y + m[10] * z + m[14] * w, m[3] * x + m[7] * y + m[11] * z + m[15] * w];
  },
};

export function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
export function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
export function scale(a, s) { return [a[0] * s, a[1] * s, a[2] * s]; }
export function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
export function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
export function len(a) { return Math.hypot(a[0], a[1], a[2]); }
export function norm(a) { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }

export function hexToLinear(hex, gain = 1) {
  if (!hex || typeof hex !== "string") return [0, 0, 0];
  const n = parseInt(hex.slice(1), 16);
  const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((x) => Math.pow(x / 255, 2.2) * gain);
  return c;
}
