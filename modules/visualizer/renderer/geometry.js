// geometry.js -- low-poly meshes for the soul renderer. Everything is built on the CPU as
// un-indexed triangles with the attribute layout of ps1_vertex.glsl (position, normal, uv,
// tangent, edge, faceCentre). Shapes are deterministic: the same scene gives the same meshes.

import { cross, sub, norm, dot, add, scale, len } from "./gl.js";

// ---------------------------------------------------------------- hashing and noise

export function hashStr(s) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
  return h >>> 0;
}

export function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
}

// smooth value noise on the sphere direction, 3D, cheap
function h3(x, y, z) {
  let n = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(z | 0, 1274126177);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
}
export function noise3(x, y, z) {
  const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z);
  const xf = x - xi, yf = y - yi, zf = z - zi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf), w = zf * zf * (3 - 2 * zf);
  let r = 0;
  for (let c = 0; c < 8; c++) {
    const dx = c & 1, dy = (c >> 1) & 1, dz = (c >> 2) & 1;
    r += h3(xi + dx, yi + dy, zi + dz) * (dx ? u : 1 - u) * (dy ? v : 1 - v) * (dz ? w : 1 - w);
  }
  return r * 2 - 1;
}

// ---------------------------------------------------------------- icosphere directions

const icoCache = new Map();

// Returns {dirs: [[x,y,z]...], tris: [[a,b,c]...]} for a subdivided icosahedron.
export function icosphere(level) {
  if (icoCache.has(level)) return icoCache.get(level);
  const t = (1 + Math.sqrt(5)) / 2;
  let v = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
    [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(norm);
  let f = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6],
    [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  for (let l = 0; l < level; l++) {
    const mid = new Map(), nf = [];
    const m = (a, b) => {
      const k = a < b ? a + "_" + b : b + "_" + a;
      if (!mid.has(k)) { v.push(norm(add(v[a], v[b]))); mid.set(k, v.length - 1); }
      return mid.get(k);
    };
    for (const [a, b, c] of f) {
      const ab = m(a, b), bc = m(b, c), ca = m(c, a);
      nf.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]);
    }
    f = nf;
  }
  const r = { dirs: v, tris: f };
  icoCache.set(level, r);
  return r;
}

// Icosphere level for a triangle budget (20 * 4^level triangles).
export function levelForBudget(tris) {
  let l = 0;
  while (l < 5 && 20 * Math.pow(4, l + 1) <= Math.max(tris, 20)) l++;
  return l;
}

// ---------------------------------------------------------------- signed distance shapes

const sdSphere = (p, c, r) => len(sub(p, c)) - r;
function sdCapsule(p, a, b, r) {
  const pa = sub(p, a), ba = sub(b, a);
  const h = Math.max(0, Math.min(1, dot(pa, ba) / dot(ba, ba)));
  return len(sub(pa, scale(ba, h))) - r;
}
function sdEllipsoid(p, c, r) {
  const q = [(p[0] - c[0]) / r[0], (p[1] - c[1]) / r[1], (p[2] - c[2]) / r[2]];
  const k0 = len(q), k1 = len([q[0] / r[0], q[1] / r[1], q[2] / r[2]]);
  return k1 > 0 ? k0 * (k0 - 1) / k1 : -Math.min(r[0], r[1], r[2]);
}
function sdCone(p, yTop, rTop, yBot, rBot) {
  // a frustum about y: radius goes from rTop at yTop to rBot at yBot
  const t = Math.max(0, Math.min(1, (yTop - p[1]) / (yTop - yBot)));
  const r = rTop + (rBot - rTop) * t;
  const d = Math.hypot(p[0], p[2]) - r;
  const dy = Math.max(p[1] - yTop, yBot - p[1]);
  return Math.max(d * 0.85, dy);
}
function smin(a, b, k) {
  const h = Math.max(k - Math.abs(a - b), 0) / k;
  return Math.min(a, b) - h * h * k * 0.25;
}

// Polyhedra as gauge functions: r(d) = 1 / max_i(d . n_i)
const PHI = (1 + Math.sqrt(5)) / 2;
const POLY = {
  cube: [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]],
  octahedron: [[1, 1, 1], [1, 1, -1], [1, -1, 1], [1, -1, -1], [-1, 1, 1], [-1, 1, -1], [-1, -1, 1], [-1, -1, -1]].map(norm),
  tetrahedron: [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]].map(norm),
  icosahedron: (() => {
    const out = [];
    for (const s of [[1, 1, 1], [1, 1, -1], [1, -1, 1], [1, -1, -1], [-1, 1, 1], [-1, 1, -1], [-1, -1, 1], [-1, -1, -1]]) out.push(norm(s));
    for (const a of [1, -1]) for (const b of [1, -1]) {
      out.push(norm([0, a / PHI, b * PHI]), norm([a / PHI, b * PHI, 0]), norm([b * PHI, 0, a / PHI]));
    }
    return out;
  })(),
  dodecahedron: (() => {
    const out = [];
    for (const a of [1, -1]) for (const b of [1, -1]) out.push(norm([0, a, b * PHI]), norm([a, b * PHI, 0]), norm([b * PHI, 0, a]));
    return out;
  })(),
};

function symmetryOrder(sym) {
  if (!sym || typeof sym !== "string") return 0;
  const m = sym.match(/(?:C|D|order )\s*(\d+)/);
  if (m) return Math.min(24, parseInt(m[1], 10));
  if (/infinity|SO\(3\)/.test(sym)) return 0;
  return 0;
}

// A star-shaped radial function for a form-library entry: dir -> radius (soul radius ~1).
export function formShape(id, entry = {}, vesselProfile) {
  const seed = hashStr(id || "form");
  const R = rng(seed);
  const prim = entry.primitive || "blob";
  const order = symmetryOrder(entry.symmetry);
  const attrs = entry.attributes || [];
  const lobes = [];
  const nl = 2 + Math.floor(R() * 4);
  for (let i = 0; i < nl; i++) {
    lobes.push({ d: norm([R() * 2 - 1, R() * 2 - 1, R() * 2 - 1]), a: 0.08 + R() * 0.16, w: 0.5 + R() * 0.6 });
  }

  let sdf = null;
  if (prim === "assembly") {
    const robe = 0.42 + R() * 0.22, shoulder = 0.28 + R() * 0.1, armOut = 0.38 + R() * 0.12;
    const crowned = attrs.some((a) => /crown|halo/.test(a));
    sdf = (p) => {
      let d = sdSphere(p, [0, 0.74, 0], 0.19);
      d = smin(d, sdEllipsoid(p, [0, 0.22, 0], [shoulder + 0.04, 0.36, 0.2]), 0.14);
      d = smin(d, sdCone(p, 0.1, 0.26, -1.0, robe), 0.16);
      d = smin(d, sdCapsule(p, [shoulder, 0.42, 0], [armOut, -0.18, 0.12], 0.075), 0.08);
      d = smin(d, sdCapsule(p, [-shoulder, 0.42, 0], [-armOut, -0.18, 0.12], 0.075), 0.08);
      if (crowned) d = smin(d, sdCone(p, 1.0, 0.16, 0.86, 0.2), 0.05);
      return d;
    };
  } else if (prim === "lathe") {
    const prof = vesselProfile && vesselProfile.length > 2 ? vesselProfile : [[0, -1], [0.6, -0.7], [0.75, 0], [0.35, 0.6], [0.2, 0.9], [0, 1]];
    sdf = (p) => {
      const y = p[1];
      let r = 0;
      for (let i = 1; i < prof.length; i++) {
        const [r0, y0] = prof[i - 1], [r1, y1] = prof[i];
        if ((y >= y0 && y <= y1) || (y >= y1 && y <= y0)) {
          const t = y1 === y0 ? 0 : (y - y0) / (y1 - y0);
          r = Math.max(r, r0 + (r1 - r0) * t);
        }
      }
      const ys = prof.map((q) => q[1]);
      const out = Math.max(Math.min(...ys) - y, y - Math.max(...ys), 0);
      return Math.max(Math.hypot(p[0], p[2]) - r, -0.001) + out;
    };
  }

  const poly = prim === "solid" ? POLY[entry.solid] || POLY.cube : null;

  return function radius(d) {
    let r;
    if (sdf) {
      // march in from outside along the ray, then bisect: the outermost crossing
      let t = 1.6, prev = sdf(scale(d, t));
      if (prev < 0) return t;
      let hit = 0;
      for (let i = 0; i < 40; i++) {
        const tn = t - 0.04;
        const v = sdf(scale(d, tn));
        if (v < 0) { hit = tn; break; }
        t = tn; prev = v;
        if (t < 0.05) break;
      }
      if (!hit) r = 0.2;
      else {
        let a = hit, b = hit + 0.04;
        for (let i = 0; i < 6; i++) { const m = (a + b) / 2; if (sdf(scale(d, m)) < 0) a = m; else b = m; }
        r = (a + b) / 2;
      }
    } else if (poly) {
      let m = 0;
      for (const n of poly) m = Math.max(m, dot(d, n));
      r = 0.8 / Math.max(m, 0.3);
    } else if (prim === "glyph") {
      r = 0.85 + 0.12 * Math.pow(Math.abs(d[2]), 4);
    } else if (prim === "field") {
      r = 0.75 + 0.2 * noise3(d[0] * 3 + 7, d[1] * 3, d[2] * 3);
    } else {
      r = 0.85;
      for (const l of lobes) r += l.a * Math.pow(Math.max(dot(d, l.d), 0), 3 / l.w);
    }
    if (order > 1) {
      const ang = Math.atan2(d[2], d[0]);
      r *= 1 + 0.06 * Math.cos(order * ang) * (1 - Math.abs(d[1]));
    }
    return r;
  };
}

// The amorphous blob: an animated, lumpy sphere.
export function blobRadius(d, t, seed) {
  const s = (seed % 1000) * 0.013;
  return 1.0 + 0.16 * noise3(d[0] * 1.6 + t * 0.21 + s, d[1] * 1.6 - t * 0.17, d[2] * 1.6 + t * 0.13)
    + 0.06 * noise3(d[0] * 4 + t * 0.5, d[1] * 4 + s, d[2] * 4 - t * 0.4);
}

// ---------------------------------------------------------------- mesh assembly

export class TriBuilder {
  constructor() { this.p = []; this.n = []; this.uv = []; this.t = []; this.e = []; this.c = []; }

  // flat or smooth triangle; na/nb/nc optional per-vertex normals
  tri(a, b, c, opts = {}) {
    const fn = norm(cross(sub(b, a), sub(c, a)));
    const ns = opts.normals || [fn, fn, fn];
    const centre = [(a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3];
    const uvs = opts.uv || [[0, 0], [1, 0], [0, 1]];
    let tg = norm(sub(b, a));
    const edge = opts.edge !== undefined ? opts.edge : ns.map((n) => Math.min(1, Math.max(0, 1 - dot(n, fn)) * 4));
    [a, b, c].forEach((v, i) => {
      this.p.push(v[0], v[1], v[2]);
      this.n.push(ns[i][0], ns[i][1], ns[i][2]);
      this.uv.push(uvs[i][0], uvs[i][1]);
      this.t.push(tg[0], tg[1], tg[2], 1);
      this.e.push(Array.isArray(edge) ? edge[i] : edge);
      this.c.push(centre[0], centre[1], centre[2]);
    });
  }

  quad(a, b, c, d, opts = {}) {
    this.tri(a, b, c, { ...opts, uv: [[0, 0], [1, 0], [1, 1]] });
    this.tri(a, c, d, { ...opts, uv: [[0, 0], [1, 1], [0, 1]] });
  }

  // box from a centre, half extents and a 3x3 basis (columns x, y, z)
  box(c, h, basis) {
    const B = basis || [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
    const P = (sx, sy, sz) => [
      c[0] + B[0][0] * h[0] * sx + B[1][0] * h[1] * sy + B[2][0] * h[2] * sz,
      c[1] + B[0][1] * h[0] * sx + B[1][1] * h[1] * sy + B[2][1] * h[2] * sz,
      c[2] + B[0][2] * h[0] * sx + B[1][2] * h[1] * sy + B[2][2] * h[2] * sz];
    const faces = [
      [[1, -1, -1], [1, 1, -1], [1, 1, 1], [1, -1, 1]], [[-1, -1, 1], [-1, 1, 1], [-1, 1, -1], [-1, -1, -1]],
      [[-1, 1, -1], [-1, 1, 1], [1, 1, 1], [1, 1, -1]], [[-1, -1, 1], [-1, -1, -1], [1, -1, -1], [1, -1, 1]],
      [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], [[1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1]]];
    for (const f of faces) this.quad(...f.map((s) => P(...s)), { edge: 1 });
  }

  // a box spanning from a to b with square cross-section r
  limb(a, b, r) {
    const y = norm(sub(b, a));
    const ref = Math.abs(y[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0];
    const x = norm(cross(ref, y)), z = cross(x, y);
    const c = scale(add(a, b), 0.5);
    this.box(c, [r, len(sub(b, a)) / 2, r], [x, y, z]);
  }

  // cone (n sides) from base centre a to tip b
  cone(a, b, r, n = 5) {
    const y = norm(sub(b, a));
    const ref = Math.abs(y[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0];
    const x = norm(cross(ref, y)), z = cross(x, y);
    const ring = [];
    for (let i = 0; i < n; i++) {
      const t = (i / n) * Math.PI * 2;
      ring.push(add(a, add(scale(x, Math.cos(t) * r), scale(z, Math.sin(t) * r))));
    }
    for (let i = 0; i < n; i++) {
      this.tri(ring[i], b, ring[(i + 1) % n], { edge: 1 });
      this.tri(ring[(i + 1) % n], a, ring[i], { edge: 1 });
    }
  }

  // ring (torus with square section) about y at height y
  ring(c, R, r, n = 18) {
    for (let i = 0; i < n; i++) {
      const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2;
      const p = (a, dr, dy) => [c[0] + Math.cos(a) * (R + dr), c[1] + dy, c[2] + Math.sin(a) * (R + dr)];
      this.quad(p(a0, -r, r), p(a1, -r, r), p(a1, r, r), p(a0, r, r), { edge: 1 });
      this.quad(p(a0, r, -r), p(a1, r, -r), p(a1, -r, -r), p(a0, -r, -r), { edge: 1 });
      this.quad(p(a0, r, r), p(a1, r, r), p(a1, r, -r), p(a0, r, -r), { edge: 1 });
    }
  }

  build() {
    return {
      position: new Float32Array(this.p), normal: new Float32Array(this.n), uv: new Float32Array(this.uv),
      tangent: new Float32Array(this.t), edge: new Float32Array(this.e), faceCentre: new Float32Array(this.c),
    };
  }
}

// Body mesh: icosphere directions displaced by radii[i]; smooth normals from the displaced mesh.
export function radialMesh(level, radii, out) {
  const { dirs, tris } = icosphere(level);
  const P = dirs.map((d, i) => scale(d, radii[i]));
  const N = dirs.map(() => [0, 0, 0]);
  for (const [a, b, c] of tris) {
    const fn = cross(sub(P[b], P[a]), sub(P[c], P[a]));
    for (const k of [a, b, c]) { N[k][0] += fn[0]; N[k][1] += fn[1]; N[k][2] += fn[2]; }
  }
  for (let i = 0; i < N.length; i++) N[i] = norm(N[i]);
  const nv = tris.length * 3;
  const g = out && out.position.length === nv * 3 ? out : {
    position: new Float32Array(nv * 3), normal: new Float32Array(nv * 3), uv: new Float32Array(nv * 2),
    tangent: new Float32Array(nv * 4), edge: new Float32Array(nv), faceCentre: new Float32Array(nv * 3),
  };
  let v = 0;
  for (const [a, b, c] of tris) {
    const pa = P[a], pb = P[b], pc = P[c];
    const fn = norm(cross(sub(pb, pa), sub(pc, pa)));
    const cx = (pa[0] + pb[0] + pc[0]) / 3, cy = (pa[1] + pb[1] + pc[1]) / 3, cz = (pa[2] + pb[2] + pc[2]) / 3;
    for (const k of [a, b, c]) {
      const p = P[k], n = N[k], d = dirs[k];
      g.position.set(p, v * 3);
      g.normal.set(n, v * 3);
      g.uv[v * 2] = 0.5 + Math.atan2(d[2], d[0]) / (2 * Math.PI);
      g.uv[v * 2 + 1] = 0.5 + Math.asin(Math.max(-1, Math.min(1, d[1]))) / Math.PI;
      const tg = norm(cross([0, 1, 0], n[1] > 0.99 || n[1] < -0.99 ? [1, 0, 0] : n));
      g.tangent[v * 4] = tg[0]; g.tangent[v * 4 + 1] = tg[1]; g.tangent[v * 4 + 2] = tg[2]; g.tangent[v * 4 + 3] = 1;
      g.edge[v] = Math.min(1, Math.max(0, 1 - dot(n, fn)) * 5);
      g.faceCentre[v * 3] = cx; g.faceCentre[v * 3 + 1] = cy; g.faceCentre[v * 3 + 2] = cz;
      v++;
    }
  }
  return g;
}

// ---------------------------------------------------------------- the inner figure (the one punching out)

// A blocky humanoid in object space (height ~1.3, centred), one arm thrown toward `punch` (unit dir)
// with extension e in 0..1, the other drawn back. Rebuilt each frame (a few dozen triangles).
export function innerFigure(punch, e, t) {
  const b = new TriBuilder();
  const sway = Math.sin(t * 1.3) * 0.04;
  const hip = [sway, -0.2, 0], neck = [sway * 1.5, 0.38, 0];
  b.limb(hip, neck, 0.13);                                     // torso
  b.box([neck[0], 0.52, 0], [0.1, 0.11, 0.1]);                 // head
  const sh = (s) => [neck[0] + 0.17 * s, 0.32, 0];
  const p = norm(punch || [0, 0, 1]);
  const reach = 0.25 + 0.55 * e;
  const fist = add(sh(1), scale(p, reach));
  const elbow = add(sh(1), scale(add(scale(p, reach * 0.5), [0, -0.12 * (1 - e), 0]), 1));
  b.limb(sh(1), elbow, 0.045); b.limb(elbow, fist, 0.045);
  b.box(fist, [0.06, 0.06, 0.06]);
  const back = add(sh(-1), [-0.05, -0.2, -0.15 * e]);
  b.limb(sh(-1), back, 0.045); b.limb(back, add(back, [0.05, 0.08, 0.15]), 0.04);
  const kneeL = [-0.1, -0.55, 0.08 * Math.sin(t * 2)], kneeR = [0.1, -0.55, -0.08 * Math.sin(t * 2)];
  b.limb([-0.08, -0.22, 0], kneeL, 0.055); b.limb(kneeL, [-0.12, -0.9, 0], 0.05);
  b.limb([0.08, -0.22, 0], kneeR, 0.055); b.limb(kneeR, [0.12, -0.9, 0], 0.05);
  return b.build();
}

// ---------------------------------------------------------------- the familiar

// Built from familiar.body.features (counts of parts) in the creature's own space:
// nose toward +z, standing on y = 0, length ~1.
export function familiarMesh(body, t, gaitPhase) {
  const f = (body && body.features) || { torso: 1, head: 1, leg: 4, tail: 1 };
  const b = new TriBuilder();
  const has = (k) => f[k] || 0;
  const legs = has("leg") + has("leg_thin") + has("talon");
  const winged = has("wing") > 0;
  const serpent = has("coil") > 0 && legs === 0;
  const biped = legs === 2;
  const size = { small: 0.7, medium: 0.85, large: 1.0, huge: 1.15 }[body && body.size_class] || 0.9;
  const S = (v) => scale(v, size);
  const g = Math.sin(gaitPhase);

  if (serpent) {
    let prev = S([0, 0.08, -0.6]);
    for (let i = 1; i <= 8; i++) {
      const u = i / 8;
      const p = S([Math.sin(u * 6 + t) * 0.18, 0.08 + 0.12 * u, -0.6 + u * 1.0]);
      b.limb(prev, p, 0.07 * size * (1 - 0.4 * u));
      prev = p;
    }
    b.box(add(prev, S([0, 0.03, 0.08])), S([0.08, 0.06, 0.11]));
    return b.build();
  }

  const torsoY = biped ? 0.55 : 0.42;
  const torsoLen = biped ? 0.25 : 0.42;
  if (biped) b.box(S([0, torsoY, 0]), S([0.14, 0.24, 0.12]));
  else b.box(S([0, torsoY, 0]), S([0.16, 0.13, torsoLen]));
  const headC = biped ? S([0, torsoY + 0.36, 0.04]) : S([0, torsoY + 0.16, torsoLen + 0.14]);
  const round = has("head_round") > 0;
  b.box(headC, S(round ? [0.13, 0.12, 0.13] : [0.1, 0.1, 0.14]));
  if (has("neck") && !biped) b.limb(S([0, torsoY + 0.05, torsoLen]), headC, 0.06 * size);
  if (has("snout")) b.box(add(headC, S([0, -0.03, 0.15])), S([0.06, 0.05, 0.07]));
  if (has("beak")) b.cone(add(headC, S([0, 0, 0.11])), add(headC, S([0, -0.03, 0.28])), 0.05 * size, 4);
  if (has("trunk")) b.limb(add(headC, S([0, -0.02, 0.12])), add(headC, S([0, -0.3, 0.24])), 0.035 * size);
  const ears = has("ear");
  for (let i = 0; i < ears; i++) {
    const s = i % 2 ? -1 : 1;
    b.cone(add(headC, S([0.08 * s, 0.1, -0.02])), add(headC, S([0.11 * s, 0.22, -0.04])), 0.04 * size, 3);
  }
  const horns = has("horn");
  for (let i = 0; i < horns; i++) {
    const s = i % 2 ? -1 : 1;
    b.cone(add(headC, S([0.06 * s, 0.11, 0])), add(headC, S([0.14 * s, 0.32, -0.1])), 0.035 * size, 4);
  }
  for (let i = 0; i < Math.min(has("eye"), 4); i++) {
    const s = i % 2 ? -1 : 1;
    b.box(add(headC, S([0.06 * s, 0.03, 0.13])), S([0.018, 0.018, 0.012]));
  }
  if (has("mane") || has("ruff")) b.ring(add(headC, S([0, -0.03, -0.08])), 0.14 * size, 0.045 * size, 8);
  if (has("crest")) b.cone(add(headC, S([0, 0.1, 0])), add(headC, S([0, 0.25, -0.12])), 0.04 * size, 3);
  if (has("halo")) b.ring(add(headC, S([0, 0.24, 0])), 0.12 * size, 0.012 * size, 12);

  const legN = Math.min(legs, 8);
  for (let i = 0; i < legN; i++) {
    const s = i % 2 ? -1 : 1;
    const row = Math.floor(i / 2);
    const rows = Math.max(1, Math.ceil(legN / 2));
    const z = biped ? 0 : torsoLen * (1 - (2 * row) / Math.max(rows - 1, 1)) * 0.8;
    const ph = g * (i % 2 ? 1 : -1) * (row % 2 ? -1 : 1);
    const top = S([0.11 * s, biped ? torsoY - 0.2 : torsoY - 0.06, z]);
    const foot = S([0.12 * s, 0.0, z + 0.08 * ph]);
    b.limb(top, foot, (has("leg_thin") ? 0.025 : 0.045) * size);
  }
  if (has("arm")) {
    for (const s of [1, -1]) b.limb(S([0.17 * s, torsoY + 0.15, 0]), S([0.24 * s, torsoY - 0.12, 0.08]), 0.035 * size);
  }
  if (winged) {
    const flap = Math.sin(t * 3) * 0.25;
    for (const s of [1, -1]) {
      const root0 = S([0.12 * s, torsoY + 0.1, biped ? 0.0 : 0.1]);
      const root1 = S([0.12 * s, torsoY + 0.1, biped ? -0.1 : -0.2]);
      const tip = S([0.75 * s, torsoY + 0.3 + flap, -0.15]);
      b.tri(root0, tip, root1, { edge: 1 });
      b.tri(root1, tip, root0, { edge: 1 });
    }
  }
  const tails = has("tail") + has("tail_thin") + has("tail_fan");
  if (tails) {
    const base = S([0, torsoY + 0.04, biped ? -0.12 : -torsoLen]);
    if (has("tail_fan")) {
      for (let i = -2; i <= 2; i++) {
        const tip = add(base, S([i * 0.12, 0.25 + 0.04 * Math.abs(i), -0.3]));
        b.tri(base, tip, add(tip, S([0.06, 0, 0])), { edge: 1 });
        b.tri(add(tip, S([0.06, 0, 0])), tip, base, { edge: 1 });
      }
    } else {
      let prev = base;
      for (let i = 1; i <= 3; i++) {
        const p = add(base, S([Math.sin(t * 2 + i) * 0.05 * i, 0.06 * i - 0.04 * i * i * 0.3, -0.16 * i]));
        b.limb(prev, p, (has("tail_thin") ? 0.018 : 0.03) * size);
        prev = p;
      }
    }
  }
  return b.build();
}

// ---------------------------------------------------------------- world

// The land as a height field: the flat clearing around the plinth, hills rising to the edge of
// the near grid, and beyond it ridgelines whose height grows with distance (a few degrees of
// elevation seen from the soul), so the far land closes the horizon in dark layered silhouettes
// against the sky and the armillary's glow. Shared by the mesh and by picking (regionAt).
export function terrainField({ size, hill, clearing, floorY, seed, ridgeFrom }) {
  const half = size * 0.5;
  const r0 = ridgeFrom ?? half;
  const ridged = (x, y, z) => 1 - Math.abs(noise3(x, y, z));
  return function height(x, z) {
    const r = Math.hypot(x, z);
    const k = Math.max(0, Math.min(1, (r - clearing) / (half - clearing)));
    let h = floorY + hill * k * k * (0.55 + 0.45 * noise3(x * 0.08 + seed, 0, z * 0.08)) + 0.08 * noise3(x * 0.6, 3, z * 0.6);
    if (r > r0) {
      const t = Math.min(1, (r - r0) / 70);
      const rise = t * t * (3 - 2 * t);
      const u = x / r, v = z / r;
      // ridged noise around the horizon (peaks where the noise crosses zero), a few ranges deep
      const n1 = ridged(u * 3.1 + seed * 0.13, r * 0.006, v * 3.1);
      const n2 = ridged(u * 8.3 - seed * 0.07, r * 0.017 + 4, v * 8.3);
      const elevDeg = 0.3 + 4.6 * Math.pow(n1, 3) + 1.4 * Math.pow(n2, 4);
      h += rise * (r - r0 * 0.6) * Math.tan((elevDeg * Math.PI) / 180);
    }
    return h;
  };
}

// Near grid (n x n cells over size x size) plus a polar ring of ridges out to `outer`.
export function terrainMesh(height, grid, size, outer) {
  const b = new TriBuilder();
  const n = Math.max(8, Math.min(112, grid | 0));
  const half = size * 0.5;
  const P = (i, j) => {
    const x = (i / n - 0.5) * size, z = (j / n - 0.5) * size;
    return [x, height(x, z), z];
  };
  const uvN = (p) => [p[0] * 0.5, p[2] * 0.5];
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const a = P(i, j), bb = P(i + 1, j), c = P(i + 1, j + 1), d = P(i, j + 1);
    // corner cells wholly outside the inscribed circle belong to the polar ring
    if (Math.min(Math.hypot(a[0], a[2]), Math.hypot(bb[0], bb[2]), Math.hypot(c[0], c[2]), Math.hypot(d[0], d[2])) > half) continue;
    b.tri(a, d, c, { uv: [uvN(a), uvN(d), uvN(c)], edge: 0 });
    b.tri(a, c, bb, { uv: [uvN(a), uvN(c), uvN(bb)], edge: 0 });
  }
  if (outer > half) {
    // rings spaced geometrically, so the step grows with distance like the screen footprint;
    // a hair lower than the grid where they overlap, so the near grid always wins the depth test
    const rings = [];
    const steps = 16;
    for (let k = 0; k <= steps; k++) rings.push(half * 0.97 * Math.pow(outer / (half * 0.97), k / steps));
    const seg = 96;
    const Q = (k, s) => {
      const a = (s / seg) * Math.PI * 2, r = rings[k];
      const x = Math.cos(a) * r, z = Math.sin(a) * r;
      return [x, height(x, z) - (k === 0 ? 0.06 : 0.02), z];
    };
    const uvF = (p) => [p[0] * 0.06, p[2] * 0.06];
    for (let k = 0; k < steps; k++) for (let s = 0; s < seg; s++) {
      const a = Q(k, s), bb = Q(k, s + 1), c = Q(k + 1, s + 1), d = Q(k + 1, s);
      b.tri(a, d, c, { uv: [uvF(a), uvF(d), uvF(c)], edge: 0 });
      b.tri(a, c, bb, { uv: [uvF(a), uvF(c), uvF(bb)], edge: 0 });
    }
  }
  return b.build();
}

export function plinthMesh(sides, radius, height, topY) {
  const b = new TriBuilder();
  const n = Math.max(3, sides | 0);
  const P = (i, y, r) => {
    const a = (i / n) * Math.PI * 2 + Math.PI / n;
    return [Math.cos(a) * r, y, Math.sin(a) * r];
  };
  const y0 = topY - height;
  for (let i = 0; i < n; i++) {
    const a = P(i, topY, radius), c = P(i + 1, topY, radius);
    b.tri([0, topY, 0], c, a, { uv: [[0.5, 0.5], [0.5 + c[0] * 0.3, 0.5 + c[2] * 0.3], [0.5 + a[0] * 0.3, 0.5 + a[2] * 0.3]], edge: 0 });
    const a0 = P(i, y0 - 0.4, radius * 1.08), c0 = P(i + 1, y0 - 0.4, radius * 1.08);
    b.quad(a0, c0, c, a, { edge: 1 });
  }
  return b.build();
}

export function mistCards(count, seed, floorY) {
  const b = new TriBuilder();
  const R = rng(seed);
  for (let i = 0; i < count; i++) {
    const a = R() * Math.PI * 2, r = 3 + R() * 9, w = 2.5 + R() * 3, h = 0.6 + R() * 0.8;
    const c = [Math.cos(a) * r, floorY + h * 0.4, Math.sin(a) * r];
    const tx = [-Math.sin(a) * w, 0, Math.cos(a) * w];
    const p0 = add(c, scale(tx, -0.5)), p1 = add(c, scale(tx, 0.5));
    b.quad(p0, p1, add(p1, [0, h, 0]), add(p0, [0, h, 0]), { edge: 0 });
  }
  return b.build();
}

// ---------------------------------------------------------------- the armillary

// The subject's chart sphere (dw2json.py: unit sphere, +y up, east -z, south +x) as low-poly lit
// tubes. Every line segment of the wireframe is sorted into a great circle (segments of one
// circle share the normal of its plane) or a tick (a segment with a free end) or a spoke (from the
// centre). Circles become tubes resampled to a few degrees per side; ticks of a degree are dropped
// and the longer ticks kept as thin three-sided prisms, so the mesh stays near 20k triangles.
//
// Two meshes come back: `fixed` (the observer's frame: horizon, prime vertical, meridian and house
// circles, spokes, the central globe) and `celestial` (ecliptic, sign circles, equator, graha
// orbs), which the renderer turns about the celestial pole at the sidereal rate. The vertex `edge`
// attribute carries the glow weight of each part (major rings 1, minor lines 0.6, orbs 1.7).
// `pick` holds the same lines as polylines (unit coordinates) for regionAt.
//
// cfg: { major, minor, sides, orb } in units of the sphere radius (style.armillary.tube_major,
// tube_minor, tube_sides, graha_orb); pole: the north celestial pole; eclipticPole: the band axis,
// used only when the sphere has no ecliptic of its own or no sphere is given (fallback rings).
const W_MAJOR = 1, W_MINOR = 0.6, W_TICK = 0.5, W_ORB = 1.7, W_GLOBE = 0.45;

function perpTo(n) {
  return norm(cross(n, Math.abs(n[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]));
}

// one tube along a polyline; `planeN` (great circles) fixes the frame to (radial, plane normal)
function tubeAlong(b, pts, closed, planeN, r, sides, w) {
  const m = pts.length;
  if (m < 2) return 0;
  const rings = [];
  let prevA = null;
  for (let i = 0; i < m; i++) {
    const p = pts[i];
    const nxt = pts[closed ? (i + 1) % m : Math.min(i + 1, m - 1)];
    const prv = pts[closed ? (i - 1 + m) % m : Math.max(i - 1, 0)];
    const t = norm(sub(nxt, prv));
    let a, bb;
    if (planeN) {
      a = norm(sub(p, scale(t, dot(p, t))));
      bb = norm(cross(t, a));
    } else {
      // parallel transport from the previous frame keeps straight runs from twisting
      a = prevA ? norm(sub(prevA, scale(t, dot(prevA, t)))) : perpTo(t);
      bb = norm(cross(t, a));
    }
    prevA = a;
    const ring = [];
    for (let k = 0; k < sides; k++) {
      const th = (k / sides) * Math.PI * 2;
      ring.push(add(p, add(scale(a, Math.cos(th) * r), scale(bb, Math.sin(th) * r))));
    }
    rings.push({ ring, p });
  }
  let tris = 0;
  const n = closed ? m : m - 1;
  for (let i = 0; i < n; i++) {
    const A = rings[i], B = rings[(i + 1) % m];
    const mid = scale(add(A.p, B.p), 0.5);
    for (let k = 0; k < sides; k++) {
      const k1 = (k + 1) % sides;
      const q = [A.ring[k], B.ring[k], B.ring[k1], A.ring[k1]];
      const fn = cross(sub(q[1], q[0]), sub(q[2], q[0]));
      const out = sub(scale(add(q[0], q[2]), 0.5), mid);
      if (dot(fn, out) < 0) q.reverse();
      b.tri(q[0], q[1], q[2], { edge: w });
      b.tri(q[0], q[2], q[3], { edge: w });
      tris += 2;
    }
  }
  return tris;
}

function orbAt(b, c, r, level, w) {
  const { dirs, tris } = icosphere(level);
  for (const [i, j, k] of tris) b.tri(add(c, scale(dirs[i], r)), add(c, scale(dirs[j], r)), add(c, scale(dirs[k], r)), { edge: w });
  return tris.length;
}

function circlePts(n, stepDeg) {
  const u = perpTo(n), v = cross(n, u);
  const m = Math.max(12, Math.round(360 / stepDeg));
  const pts = [];
  for (let i = 0; i < m; i++) {
    const a = (i / m) * Math.PI * 2;
    pts.push(add(scale(u, Math.cos(a)), scale(v, Math.sin(a))));
  }
  return pts;
}

// Sort one group's segments into great-circle clusters, ticks and spokes.
function sortSegments(V, segs) {
  const deg = new Map();
  for (const [a, b] of segs) { deg.set(a, (deg.get(a) || 0) + 1); deg.set(b, (deg.get(b) || 0) + 1); }
  const clusters = [], ticks = [], spokes = [];
  for (const s of segs) {
    const A = V[s[0]], B = V[s[1]];
    if (!A || !B) continue;
    const la = len(A), lb = len(B);
    if (la < 0.1 || lb < 0.1) { spokes.push([A, B]); continue; }
    if (deg.get(s[0]) === 1 || deg.get(s[1]) === 1) { ticks.push([A, B]); continue; }
    const c = cross(A, B);
    const lc = len(c);
    if (lc < 1e-6) continue;
    let n = scale(c, 1 / lc);
    if (n[1] < -1e-6 || (Math.abs(n[1]) <= 1e-6 && (n[0] < 0 || (n[0] === 0 && n[2] < 0)))) n = scale(n, -1);
    let cl = clusters.find((q) => Math.abs(dot(q.n, n)) > 0.9994);
    if (!cl) { cl = { n, segs: [], sum: [0, 0, 0] }; clusters.push(cl); }
    cl.segs.push(s);
    const sg = dot(cl.n, n) < 0 ? -1 : 1;
    cl.sum = add(cl.sum, scale(n, sg));
  }
  for (const cl of clusters) cl.n = norm(cl.sum);
  return { clusters, ticks, spokes };
}

// Chain a cluster's segments into ordered polylines (open arcs or closed loops).
function chains(V, segs) {
  const adj = new Map();
  const link = (a, b) => { if (!adj.has(a)) adj.set(a, []); adj.get(a).push(b); };
  for (const [a, b] of segs) { link(a, b); link(b, a); }
  const used = new Set();
  const key = (a, b) => (a < b ? a + "_" + b : b + "_" + a);
  const out = [];
  const walk = (start) => {
    const path = [start];
    let cur = start, prev = -1;
    for (;;) {
      const next = (adj.get(cur) || []).find((x) => x !== prev && !used.has(key(cur, x)));
      if (next === undefined) break;
      used.add(key(cur, next));
      path.push(next);
      prev = cur; cur = next;
      if (cur === start) break;
    }
    return path;
  };
  // open arcs first (from their free ends), then the loops that remain
  for (const [v, ns] of adj) if (ns.length === 1 && !used.has(key(v, ns[0]))) out.push(walk(v));
  for (const [a, b] of segs) if (!used.has(key(a, b))) out.push(walk(a));
  return out.filter((p) => p.length > 1).map((p) => {
    let closed = p.length > 3 && p[0] === p[p.length - 1];
    const pts = (closed ? p.slice(0, -1) : p).map((i) => V[i]);
    // a full circle whose two ends missed each other by a rounding step is still a loop
    if (!closed && pts.length > 12 && len(sub(pts[0], pts[pts.length - 1])) < 0.03) closed = true;
    return { pts, closed };
  });
}

// Keep about one point per `stepDeg` of arc (endpoints kept).
function resample(pts, closed, stepDeg) {
  if (pts.length < 3) return pts;
  let arc = 0;
  for (let i = 1; i < pts.length; i++) arc += Math.acos(Math.max(-1, Math.min(1, dot(norm(pts[i - 1]), norm(pts[i])))));
  const per = (arc / (pts.length - 1)) * 180 / Math.PI;
  const k = Math.max(1, Math.round(stepDeg / Math.max(per, 1e-3)));
  if (k === 1) return pts;
  const out = [];
  for (let i = 0; i < pts.length; i += k) out.push(pts[i]);
  if (!closed && out[out.length - 1] !== pts[pts.length - 1]) out.push(pts[pts.length - 1]);
  return out;
}

export function armillaryMesh(sphere, cfg = {}) {
  const major = cfg.major ?? 0.012, minor = cfg.minor ?? 0.005;
  const sides = Math.max(3, Math.min(12, Math.round(cfg.sides ?? 5)));
  const orb = cfg.orb ?? 0.03;
  const MAJOR_STEP = 3, MINOR_STEP = 5;
  const fixed = new TriBuilder(), cel = new TriBuilder();
  const pick = { fixed: [], celestial: [] };
  const orbs = [];
  let tris = 0;
  const pole = norm(cfg.pole || [-0.7071, 0.7071, 0]);
  const ring = (b, list, pts, closed, n, r, w, step) => {
    const q = resample(pts, closed, step);
    tris += tubeAlong(b, q, closed, n, r, sides, w);
    list.push({ pts: q, closed, r });
  };

  const V = sphere && Array.isArray(sphere.vertices) ? sphere.vertices : null;
  const groups = V && Array.isArray(sphere.groups) ? sphere.groups : [];
  const ecl = sphere && sphere.ecliptic && Array.isArray(sphere.ecliptic.pole) ? norm(sphere.ecliptic.pole) : null;
  let haveEcliptic = false;
  const byName = new Map(groups.map((g) => [g.name, g]));

  if (V && groups.length) {
    for (const name of ["horizon", "prime_vertical", "meridian_houses", "zodiac", "spokes"]) {
      const g = byName.get(name);
      if (!g || !Array.isArray(g.segments)) continue;
      const celestial = name === "zodiac";
      const b = celestial ? cel : fixed, list = celestial ? pick.celestial : pick.fixed;
      const { clusters, ticks, spokes } = sortSegments(V, g.segments);
      // the main circle of the group: the horizon, the prime vertical, the meridian (the house
      // circle through the zenith: its plane is vertical), the ecliptic (normal on the ecliptic pole)
      let main = null;
      if (name === "zodiac") main = ecl ? clusters.find((c) => Math.abs(dot(c.n, ecl)) > 0.999) : null;
      else if (name === "meridian_houses") {
        // vertical plane that also holds the celestial pole; the largest such circle
        main = clusters.filter((c) => Math.abs(c.n[1]) < 0.05 && c.segs.length >= 90)
          .sort((x, y) => Math.abs(dot(x.n, pole)) - Math.abs(dot(y.n, pole)) || y.segs.length - x.segs.length)[0];
      }
      if (!main && name !== "zodiac" && name !== "meridian_houses") main = clusters.slice().sort((x, y) => y.segs.length - x.segs.length)[0];
      if (!main && name === "zodiac" && !ecl) main = clusters.slice().sort((x, y) => y.segs.length - x.segs.length)[0];
      if (name === "zodiac" && main) haveEcliptic = true;
      for (const c of clusters) {
        const isMain = c === main;
        if (!isMain && c.segs.length < 4) {
          // a stray run of one or two segments is a long tick drawn in pieces, not a circle
          for (const s of c.segs) ticks.push([V[s[0]], V[s[1]], true]);
          continue;
        }
        for (const { pts, closed } of chains(V, c.segs)) {
          ring(b, list, pts, closed, c.n, isMain ? major : minor, isMain ? W_MAJOR : W_MINOR, isMain ? MAJOR_STEP : MINOR_STEP);
        }
      }
      for (const [A, B, piece] of ticks) {
        if (!piece && len(sub(A, B)) < 0.02) continue;  // the one-degree ticks are below a pixel
        tris += tubeAlong(b, [A, B], false, null, minor * 0.8, 3, W_TICK);
      }
      for (const [A, B] of spokes) {
        tris += tubeAlong(fixed, [A, B], false, null, minor, sides, W_MINOR);
        pick.fixed.push({ pts: [A, B], closed: false, r: minor });
      }
    }
    for (const o of Array.isArray(sphere.objects) ? sphere.objects : []) {
      if (!o || !Array.isArray(o.pos)) continue;
      const point = /^(asc|ascendant|mc|midheaven|lagna)$/i.test(o.name || "");
      const r = orb * (point ? 0.6 : 1);
      tris += orbAt(cel, o.pos, r, 1, W_ORB);
      orbs.push({ name: o.name, pos: o.pos, r });
    }
  } else {
    // no chart sphere: horizon and meridian from the observer's frame
    const north = norm([pole[0], 0, pole[2]].some((x) => Math.abs(x) > 1e-4) ? [pole[0], 0, pole[2]] : [-1, 0, 0]);
    ring(fixed, pick.fixed, circlePts([0, 1, 0], MAJOR_STEP), true, [0, 1, 0], major, W_MAJOR, MAJOR_STEP);
    const mer = norm(cross([0, 1, 0], north));
    ring(fixed, pick.fixed, circlePts(mer, MAJOR_STEP), true, mer, major, W_MAJOR, MAJOR_STEP);
    for (const d of [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]]) {
      tris += tubeAlong(fixed, [[0, 0, 0], d], false, null, minor, sides, W_MINOR);
    }
  }
  if (!haveEcliptic) {
    const n = ecl || (cfg.eclipticPole ? norm(cfg.eclipticPole) : null);
    if (n) ring(cel, pick.celestial, circlePts(n, MAJOR_STEP), true, n, major, W_MAJOR, MAJOR_STEP);
  }
  // the celestial equator, about the pole
  ring(cel, pick.celestial, circlePts(pole, MAJOR_STEP), true, pole, major, W_MAJOR, MAJOR_STEP);
  // the small central globe
  tris += orbAt(fixed, [0, 0, 0], 0.06, 1, W_GLOBE);
  orbs.push({ name: "globe", pos: [0, 0, 0], r: 0.06, fixed: true });
  return { fixed: fixed.build(), celestial: cel.build(), pick, orbs, tris };
}
