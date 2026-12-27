// geometry.js -- low-poly meshes for the soul renderer. Everything is built on the CPU as
// un-indexed triangles with the attribute layout of ps1_vertex.glsl (position, normal, uv,
// tangent, edge, faceCentre). Shapes are deterministic: the same scene gives the same meshes.

import { cross, sub, norm, dot, add, scale, len } from "./gl.js";
import { EYE_MOON_FILLS, EYE_MOON_STROKES, EYE_MOON_HAND } from "./eye_moon_pattern.js";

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
// armless leaves out a figure's hanging arms (the raised pose draws them with armMesh); the function's
// `arm` is the right arm at rest, { shoulder, hand }, or null for a form that has none.
export function formShape(id, entry = {}, vesselProfile, armless = false) {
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

  let sdf = null, arm = null;
  if (prim === "assembly") {
    const robe = 0.42 + R() * 0.22, shoulder = 0.28 + R() * 0.1, armOut = 0.38 + R() * 0.12;
    const crowned = attrs.some((a) => /crown|halo/.test(a));
    arm = { shoulder: [shoulder, 0.42, 0], hand: [armOut, -0.18, 0.12] };
    sdf = (p) => {
      let d = sdSphere(p, [0, 0.74, 0], 0.19);
      d = smin(d, sdEllipsoid(p, [0, 0.22, 0], [shoulder + 0.04, 0.36, 0.2]), 0.14);
      d = smin(d, sdCone(p, 0.1, 0.26, -1.0, robe), 0.16);
      if (!armless) {
        d = smin(d, sdCapsule(p, arm.shoulder, arm.hand, 0.075), 0.08);
        d = smin(d, sdCapsule(p, [-shoulder, 0.42, 0], [-armOut, -0.18, 0.12], 0.075), 0.08);
      }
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

  const radius = (d) => {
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
  radius.arm = arm;
  return radius;
}

// ---------------------------------------------------------------- the raised pose (tree.js)

// Both arms as low-poly sleeved limbs, k = 0 hanging at rest .. 1 stretched out level with the
// shoulders and a little above, palms open. `arm` is the right arm at rest (formShape().arm); the left
// mirrors it. The endpoints swing on an arc about the shoulder, so the hand never cuts through the body.
export function armMesh(arm, k) {
  const b = new TriBuilder();
  const s = arm.shoulder, d0 = sub(arm.hand, s);
  const a0 = Math.atan2(d0[1], d0[0]), a = a0 + (0.24 - a0) * k;
  const L = Math.hypot(d0[0], d0[1]) * (1 - k) + 1.08 * k, z = d0[2] * (1 - k) + 0.1 * k;
  const at = (f, lift) => [s[0] + Math.cos(a) * L * f, s[1] + Math.sin(a) * L * f + lift, s[2] + z * f];
  // shoulder, elbow (hanging a little below the line), wrist, fingertips
  const pts = [[s[0] - 0.12, s[1] + 0.02, s[2]], at(0.12, 0), at(0.5, -0.1 * k), at(0.84, -0.01 * k), at(1.02, 0.07 * k)];
  const radii = [0.1, 0.11, 0.095, 0.065, 0.03];
  const sleeve = 0.05 + 0.16 * k;                          // the sleeve falls from the wrist as the arm rises
  for (const m of [1, -1]) {
    const M = (p) => [p[0] * m, p[1], p[2]];
    tube(b, pts.map(M), radii, 6);
    const e = at(0.36, -0.08 * k), w = at(0.8, -0.02 * k), h = [w[0] - 0.12 * k, w[1] - sleeve * 1.5, w[2]];
    const e2 = [e[0], e[1] - 0.06, e[2]];
    for (const dz of [0.05, -0.05]) {
      const E = M([e[0], e[1], e[2] + dz]), W = M([w[0], w[1], w[2] + dz]), H = M([h[0], h[1], h[2]]), E2 = M(e2);
      b.quad(E, W, H, E2, { edge: 0.6 });
    }
  }
  return b.build();
}

// a tapered tube of n sides through the points, smooth across its sides
function tube(b, pts, radii, n) {
  const rings = pts.map((p, i) => {
    const y = norm(sub(pts[Math.min(i + 1, pts.length - 1)], pts[Math.max(i - 1, 0)]));
    const x = norm(cross(Math.abs(y[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], y)), z = cross(x, y);
    return Array.from({ length: n }, (_, j) => {
      const t = (j / n) * Math.PI * 2, nn = add(scale(x, Math.cos(t)), scale(z, Math.sin(t)));
      return { p: add(p, scale(nn, radii[i])), n: nn };
    });
  });
  for (let i = 0; i + 1 < rings.length; i++) for (let j = 0; j < n; j++) {
    const A = rings[i][j], B = rings[i][(j + 1) % n], C = rings[i + 1][(j + 1) % n], D = rings[i + 1][j];
    b.tri(A.p, C.p, B.p, { normals: [A.n, C.n, B.n] });
    b.tri(A.p, D.p, C.p, { normals: [A.n, D.n, C.n] });
  }
}

// A flat ring in the plane z = 0 facing +z, inner radius r0, outer r1; `gap` (0-1) leaves it dashed.
export function annulus(r0, r1, n = 20, gap = 0) {
  const b = new TriBuilder(), z = [0, 0, 1];
  for (let i = 0; i < n; i++) {
    const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1 - gap) / n) * Math.PI * 2;
    const p = (a, r) => [Math.cos(a) * r, Math.sin(a) * r, 0];
    b.quad(p(a0, r0), p(a0, r1), p(a1, r1), p(a1, r0), { edge: 0, normals: [z, z, z] });
  }
  return b.build();
}

// Short rays round a disc in the plane z = 0.
export function rays(r0, r1, n = 8) {
  const b = new TriBuilder(), z = [0, 0, 1];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2, w = 0.11, r = i % 2 ? r0 + (r1 - r0) * 0.6 : r1;
    b.tri([Math.cos(a - w) * r0, Math.sin(a - w) * r0, 0], [Math.cos(a) * r, Math.sin(a) * r, 0], [Math.cos(a + w) * r0, Math.sin(a + w) * r0, 0], { edge: 0, normals: [z, z, z] });
  }
  return b.build();
}

// Strips in the plane z = 0: segs = [[a, b, width], ...], a and b [x, y].
export function strips(segs, b = new TriBuilder()) {
  const z = [0, 0, 1];
  for (const [p, q, w] of segs) {
    const l = Math.hypot(q[0] - p[0], q[1] - p[1]);
    if (l < 1e-6) continue;
    const ux = ((q[0] - p[0]) / l) * w * 0.5, uy = ((q[1] - p[1]) / l) * w * 0.5;
    // half a width past each end, so the corners of a polyline meet
    b.quad([p[0] - ux - uy, p[1] - uy + ux, 0], [p[0] - ux + uy, p[1] - uy - ux, 0], [q[0] + ux + uy, q[1] + uy - ux, 0], [q[0] + ux - uy, q[1] + uy + ux, 0],
      { edge: 0, normals: [z, z, z] });
  }
  return b;
}

// The alchemical circle, as flat groups in the plane z = 0 (the caller lays them on the ground), unit
// radius. `marks`, front first: seven { glyph: polylines or null, today, lit }. `frontUp` stretches the
// glyphs in depth against the camera's low angle and keeps them upright to the viewer.
//   -> { nigredo, albedo, citrinitas, rubedo, glyphs: [7], days: [7] }
export function circleMeshes(marks, frontUp = 2) {
  const at = (i, r) => { const a = -Math.PI / 2 - (i / 7) * Math.PI * 2; return [Math.cos(a) * r, Math.sin(a) * r]; };
  const loop = (pts, w) => pts.map((p, i) => [p, pts[(i + 1) % pts.length], w]);
  const ringSegs = (r, w, n = 48) => loop(Array.from({ length: n }, (_, i) => [Math.cos((i / n) * 2 * Math.PI) * r, Math.sin((i / n) * 2 * Math.PI) * r]), w);
  const star = Array.from({ length: 7 }, (_, i) => at((i * 3) % 7, 0.49));
  const out = {
    nigredo: annulus(0, 1.0, 48),
    albedo: strips([...ringSegs(0.985, 0.03), ...ringSegs(0.52, 0.024)]).build(),
    citrinitas: strips(loop(star, 0.024)).build(),
    // the red work: the innermost ring, about the soul
    rubedo: strips(ringSegs(0.25, 0.026, 24)).build(),
    glyphs: [], days: [],
  };
  marks.forEach((m, i) => {
    const c = at(i, m.today ? 0.685 : 0.75), h = m.today ? 0.22 : 0.2;
    const P = (q) => [c[0] + q[0] * h, c[1] + q[1] * h * frontUp * 0.6];
    const segs = [];
    for (const line of m.glyph || []) {
      if (line.length === 1 || line.every((v) => v[0] === line[0][0] && v[1] === line[0][1])) {
        const p = P(line[0]); segs.push([[p[0] - 0.012, p[1]], [p[0] + 0.012, p[1]], 0.035]);
      } else for (let j = 0; j + 1 < line.length; j++) segs.push([P(line[j]), P(line[j + 1]), m.today ? 0.03 : 0.024]);
    }
    out.glyphs.push(strips(segs).build());
    // the day's mark on the rim: a lozenge, filled when the day is lit, an outline when not
    const d = at(i, m.today ? 0.92 : 0.985), s = m.today ? 0.062 : 0.045;
    const loz = (r) => [[0, r * 1.4], [r, 0], [0, -r * 1.4], [-r, 0]].map((v) => [d[0] + v[0], d[1] + v[1]]), L = loz(s);
    const b = strips(loop(L, 0.018));
    if (m.lit) { b.tri([...L[0], 0], [...L[1], 0], [...L[2], 0]); b.tri([...L[0], 0], [...L[2], 0], [...L[3], 0]); }
    if (m.today) strips(loop(loz(s * 1.7), 0.014), b);
    out.days.push(b.build());
  });
  return out;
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

// The subject's chart sphere (dw2json.py: unit sphere, +y up, east -z, south +x) as the dome of the
// firmament: every line of the wireframe becomes a stroke, a quad that the dome shader
// (shaders/firmament.glsl, DOME_VS) widens on screen to a width given in degrees of sky, so a line
// keeps its width however far the sphere is scaled (dome_radius 3000) and however far the camera
// stands. Each segment of each group is sorted into a great circle (segments of one circle share
// the normal of its plane), a tick (a segment with a free end) or a spoke (from the centre). The
// group's main circle (the horizon, the prime vertical, the meridian, the ecliptic) and the
// celestial equator are drawn at style.armillary.line_width_deg, every other circle, house line and
// degree tick at minor_width_deg. All the degree ticks are kept, as in Astrolog's render: thousands
// of regular marks that converge toward the horizon.
//
// Two stroke sets come back: `fixed` (the observer's frame: horizon, prime vertical, meridian and
// house circles) and `celestial` (ecliptic and its ticks, the equator, graha orbs), which the
// renderer turns about the celestial pole at the sidereal rate. `pick` holds the same lines as
// segments (unit coordinates) for regionAt. Spokes (lines from the centre) are left out: seen from
// the centre a radial line is a point.
//
// cfg: { major, minor } stroke widths in degrees; orbDeg: graha orb radius in degrees; pole: the
// north celestial pole; eclipticPole: the band axis, used only when the sphere has no ecliptic of its
// own or no sphere is given (fallback rings); maxTris: triangle budget (ticks are thinned to fit).

// Stroke vertex layout (DOME_VS): this end, the other end, corner (side across the stroke, 0 start /
// 1 end; or the disc corner), colour (rgb, a = 1 own colour, 0 the ring colour), line (width or disc
// radius in degrees, glow weight, kind 0 stroke / 1 disc, 0).
export const STROKE_LAYOUT = [["pos", 3], ["other", 3], ["corner", 2], ["colour", 4], ["line", 4]];
export const W_MAJOR = 1, W_MINOR = 0.8, W_TICK = 0.5, W_GLYPH = 1.1, W_ORB = 0.7;
// the degree ticks are drawn at this share of their length in the sphere (Astrolog's full-length
// ticks read as barbed wire across the sky), shortened toward the circle they mark
export const TICK_SCALE = 0.5;

export class StrokeBuilder {
  constructor() { this.pos = []; this.other = []; this.corner = []; this.colour = []; this.line = []; this.tris = 0; }

  _v(p, o, cx, cy, col, w, weight, kind, tick = 0) {
    this.pos.push(p[0], p[1], p[2]);
    this.other.push(o[0], o[1], o[2]);
    this.corner.push(cx, cy);
    if (col) this.colour.push(col[0], col[1], col[2], 1); else this.colour.push(0, 0, 0, 0);
    this.line.push(w, weight, kind, tick);
  }

  // one straight stroke from a to b; col: linear rgb, or null for the ring colour; tick: 1 for a
  // degree tick (line.w: the dome shader fades the ticks faster than the rings and gives them no halo)
  seg(a, b, widthDeg, col, weight, tick = 0) {
    const v = (p, o, side, end) => this._v(p, o, side, end, col, widthDeg, weight, 0, tick);
    v(a, b, -1, 0); v(a, b, 1, 0); v(b, a, 1, 1);
    v(a, b, -1, 0); v(b, a, 1, 1); v(b, a, -1, 1);
    this.tris += 2;
  }

  polyline(pts, closed, widthDeg, col, weight) {
    const n = closed ? pts.length : pts.length - 1;
    for (let i = 0; i < n; i++) this.seg(pts[i], pts[(i + 1) % pts.length], widthDeg, col, weight);
  }

  // a round disc of radius radiusDeg about c, facing the camera
  disc(c, radiusDeg, col, weight) {
    const v = (x, y) => this._v(c, c, x, y, col, radiusDeg, weight, 1);
    v(-1, -1); v(1, -1); v(1, 1);
    v(-1, -1); v(1, 1); v(-1, 1);
    this.tris += 2;
  }

  build() {
    return {
      pos: new Float32Array(this.pos), other: new Float32Array(this.other), corner: new Float32Array(this.corner),
      colour: new Float32Array(this.colour), line: new Float32Array(this.line), tris: this.tris,
    };
  }
}

export function perpTo(n) {
  return norm(cross(n, Math.abs(n[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]));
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

// Degree ticks across a great circle of normal n: one per degree, longer every 5 and 10 degrees
// (lengths in unit-sphere units, as Astrolog draws them).
function circleTicks(n, from) {
  const u = from ? norm(sub(from, scale(n, dot(from, n)))) : perpTo(n), v = cross(n, u);
  const out = [];
  for (let d = 0; d < 360; d++) {
    const a = (d * Math.PI) / 180;
    const p = add(scale(u, Math.cos(a)), scale(v, Math.sin(a)));
    const h = d % 10 === 0 ? 0.035 : d % 5 === 0 ? 0.022 : 0.012;
    out.push([norm(add(p, scale(n, h))), norm(add(p, scale(n, -h)))]);
  }
  return out;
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
    // a tick: [A, B, anchor], anchor the share along A->B of the end on its circle (0.5: crossing it)
    const fa = deg.get(s[0]) === 1, fb = deg.get(s[1]) === 1;
    if (fa || fb) { ticks.push([A, B, fa && fb ? 0.5 : fa ? 1 : 0]); continue; }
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

export function domeStrokes(sphere, cfg = {}) {
  const major = cfg.major ?? 0.12, minor = cfg.minor ?? 0.05;
  const orbDeg = cfg.orbDeg ?? 0.7;
  const maxTris = cfg.maxTris ?? 40000;
  const pole = norm(cfg.pole || [-0.7071, 0.7071, 0]);
  const lines = { fixed: [], celestial: [] };     // [a, b, width, weight]
  const add2 = (where, a, b, w, weight) => lines[where].push([a, b, w, weight]);
  const ticks = { fixed: [], celestial: [] };
  const orbs = [];

  const V = sphere && Array.isArray(sphere.vertices) ? sphere.vertices : null;
  const groups = V && Array.isArray(sphere.groups) ? sphere.groups : [];
  const ecl = sphere && sphere.ecliptic && Array.isArray(sphere.ecliptic.pole) ? norm(sphere.ecliptic.pole) : null;
  let haveEcliptic = false;
  const byName = new Map(groups.map((g) => [g.name, g]));

  if (V && groups.length) {
    for (const name of ["horizon", "prime_vertical", "meridian_houses", "zodiac"]) {
      const g = byName.get(name);
      if (!g || !Array.isArray(g.segments)) continue;
      const where = name === "zodiac" ? "celestial" : "fixed";
      const sorted = sortSegments(V, g.segments);
      const { clusters } = sorted;
      // the main circle of the group: the horizon, the prime vertical, the meridian (the house
      // circle through the zenith that also holds the celestial pole), the ecliptic
      let main = null;
      if (name === "zodiac") main = ecl ? clusters.find((c) => Math.abs(dot(c.n, ecl)) > 0.999) : null;
      else if (name === "meridian_houses") {
        main = clusters.filter((c) => Math.abs(c.n[1]) < 0.05 && c.segs.length >= 90)
          .sort((x, y) => Math.abs(dot(x.n, pole)) - Math.abs(dot(y.n, pole)) || y.segs.length - x.segs.length)[0];
      }
      if (!main && name !== "zodiac" && name !== "meridian_houses") main = clusters.slice().sort((x, y) => y.segs.length - x.segs.length)[0];
      if (!main && name === "zodiac" && !ecl) main = clusters.slice().sort((x, y) => y.segs.length - x.segs.length)[0];
      if (name === "zodiac" && main) haveEcliptic = true;
      for (const c of clusters) {
        const isMain = c === main;
        // a stray run of one or two segments is a long tick drawn in pieces, not a circle
        const asTick = !isMain && c.segs.length < 4;
        for (const [ia, ib] of c.segs) {
          if (asTick) ticks[where].push([V[ia], V[ib], 0.5]);
          else add2(where, V[ia], V[ib], isMain ? major : minor, isMain ? W_MAJOR : W_MINOR);
        }
      }
      for (const t of sorted.ticks) ticks[where].push(t);
    }
    for (const o of Array.isArray(sphere.objects) ? sphere.objects : []) {
      if (!o || !Array.isArray(o.pos) || o.pos.length !== 3) continue;
      const point = /^(asc|ascendant|mc|midheaven|lagna|dsc|ic)$/i.test(o.name || "");
      orbs.push({ name: o.name, pos: norm(o.pos), r: orbDeg * (point ? 0.6 : 1), colour: o.astrolog_colour || null });
    }
  } else {
    // no chart sphere: horizon, meridian and prime vertical from the observer's frame, with ticks
    const north = norm([pole[0], 0, pole[2]].some((x) => Math.abs(x) > 1e-4) ? [pole[0], 0, pole[2]] : [-1, 0, 0]);
    const mer = norm(cross([0, 1, 0], north)), pv = north;
    for (const n of [[0, 1, 0], mer, pv]) {
      const pts = circlePts(n, 1);
      for (let i = 0; i < pts.length; i++) add2("fixed", pts[i], pts[(i + 1) % pts.length], major, W_MAJOR);
    }
    for (const t of circleTicks([0, 1, 0], north)) ticks.fixed.push([t[0], t[1], 0.5]);
  }
  if (!haveEcliptic) {
    const n = ecl || (cfg.eclipticPole ? norm(cfg.eclipticPole) : null);
    if (n) {
      const pts = circlePts(n, 1);
      for (let i = 0; i < pts.length; i++) add2("celestial", pts[i], pts[(i + 1) % pts.length], major, W_MAJOR);
      for (const t of circleTicks(n)) ticks.celestial.push([t[0], t[1], 0.5]);
    }
  }
  // the celestial equator, about the pole
  {
    const pts = circlePts(pole, 1);
    for (let i = 0; i < pts.length; i++) add2("celestial", pts[i], pts[(i + 1) % pts.length], major, W_MAJOR);
  }

  // the triangle budget: lines and orbs first, then as many ticks as fit (thinned evenly)
  const fixedB = new StrokeBuilder(), celB = new StrokeBuilder();
  const pick = { fixed: [], celestial: [] };
  const base = 2 * (lines.fixed.length + lines.celestial.length + orbs.length);
  const nTicks = ticks.fixed.length + ticks.celestial.length;
  const room = Math.max(0, maxTris - base - (cfg.reserveTris ?? 0));
  const keepEvery = nTicks * 2 > room ? Math.ceil((nTicks * 2) / Math.max(room, 1)) : 1;
  for (const where of ["fixed", "celestial"]) {
    const b = where === "fixed" ? fixedB : celB;
    for (const [a, c, w, weight] of lines[where]) { b.seg(a, c, w, null, weight); pick[where].push([a, c, w]); }
    ticks[where].forEach(([a, c, k], i) => {
      if (i % keepEvery) return;
      // shortened toward the circle: the anchor point stays, both ends close in on it
      const m = add(scale(a, 1 - k), scale(c, k));
      const a2 = norm(add(m, scale(sub(a, m), TICK_SCALE))), c2 = norm(add(m, scale(sub(c, m), TICK_SCALE)));
      b.seg(a2, c2, minor, null, W_TICK, 1);
      pick[where].push([a2, c2, minor]);
    });
  }
  return { fixed: fixedB.build(), celestial: celB.build(), pick, orbs, tris: fixedB.tris + celB.tris };
}

// Glyph strokes (contract: polylines normalised to height 1, centred on (0,0), +x right, +y up)
// drawn on the unit sphere about the direction c, sizeDeg tall, in the tangent frame (right, up).
export function glyphStrokes(b, polylines, c, right, up, sizeDeg, widthDeg, col, weight) {
  const k = Math.tan((sizeDeg * Math.PI) / 180);
  const at = (q) => norm(add(c, add(scale(right, q[0] * k), scale(up, q[1] * k))));
  for (const line of polylines) {
    if (!Array.isArray(line) || !line.length) continue;
    const q = line.filter((v) => Array.isArray(v) && v.length >= 2 && isFinite(v[0]) && isFinite(v[1]));
    if (!q.length) continue;
    // a dot (one point, or a polyline of equal points: the Sun's centre) is a small round disc
    if (q.every((v) => v[0] === q[0][0] && v[1] === q[0][1])) b.disc(at(q[0]), Math.max(widthDeg * 1.6, sizeDeg * 0.05), col, weight);
    else b.polyline(q.map(at), false, widthDeg, col, weight);
  }
}

// ---------------------------------------------------------------- sky bodies

// A low-poly sphere with flat facets (unit radius), for the Moon and the Earth.
export function bodySphere(level = 2) {
  const { dirs, tris } = icosphere(level);
  const b = new TriBuilder();
  for (const [i, j, k] of tris) {
    const n = norm(add(add(dirs[i], dirs[j]), dirs[k]));            // flat facet, outward whatever the winding
    b.tri(dirs[i], dirs[j], dirs[k], { edge: 0, normals: [n, n, n] });
  }
  return b.build();
}

// Surface painters: (w, h, seed, opts) -> RGBA bytes of an equirectangular map, row 0 at latitude -90,
// column 0 at longitude -180, sampled NEAREST by the body shader (shaders/firmament.glsl). The body's
// face toward the viewer is longitude 0 (object +x), its up is +y, and the viewer's right is object -z.
// The renderer looks them up by name (style.sky_bodies.moon_surface / eye_moon_surface, or
// setBodySurface), so a body's surface can be swapped for another design without touching its
// lighting, phase, daylight fade or placement. opts: { colour: "#rrggbb", engraving: 0-1 }.
const fbm = (x, y, z, oct = 4) => {
  let a = 0, amp = 0.5, f = 1;
  for (let i = 0; i < oct; i++) { a += amp * noise3(x * f, y * f, z * f); f *= 2.03; amp *= 0.5; }
  return a;
};
function paintMap(w, h, fn) {
  const data = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const lat = ((y + 0.5) / h - 0.5) * Math.PI, lon = ((x + 0.5) / w) * 2 * Math.PI - Math.PI;
    const d = [Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon)];
    const c = fn(d, lat, lon);
    data.set([c[0], c[1], c[2], 255], (y * w + x) * 4);
  }
  return data;
}

// The Moon: grey highlands, dark maria, a few bright craters.
export function paintMoon(w, h, seed = 1) {
  const s = (seed % 97) * 1.37;
  const R = rng(seed ^ 0x6d6f6f6e);
  const craters = [];
  for (let i = 0; i < 14; i++) {
    const z = R() * 2 - 1, a = R() * Math.PI * 2, r = Math.sqrt(1 - z * z);
    craters.push({ c: [r * Math.cos(a), z, r * Math.sin(a)], r: 0.06 + R() * 0.12 });
  }
  return paintMap(w, h, (d) => {
    const mare = fbm(d[0] * 1.7 + s, d[1] * 1.7, d[2] * 1.7 - s, 3);
    const fine = noise3(d[0] * 9 + s, d[1] * 9, d[2] * 9);
    let v = mare > 0.12 ? 0.42 + 0.06 * fine : 0.68 + 0.1 * fine;
    for (const k of craters) {
      const a = Math.acos(Math.max(-1, Math.min(1, dot(d, k.c))));
      if (a < k.r) v = a > k.r * 0.7 ? 0.86 : v * 0.85;
    }
    const g = Math.round(Math.max(0, Math.min(1, v)) * 255);
    return [g, g, Math.min(255, g + 6)];
  });
}

// The Mystic Moon's Earth: blue oceans, green and brown continents from seeded noise, white cloud
// bands and polar caps. An original procedural design.
export function paintEarth(w, h, seed = 1) {
  const s = (seed % 89) * 1.91;
  return paintMap(w, h, (d, lat) => {
    const alat = Math.abs(lat) * 180 / Math.PI;
    const landN = fbm(d[0] * 1.6 + s, d[1] * 1.6 - s, d[2] * 1.6, 4);
    const cloudN = noise3(d[0] * 2.5 - s, d[1] * 11, d[2] * 2.5 + s) + 0.5 * noise3(d[0] * 6, d[1] * 6 + s, d[2] * 6);
    const band = Math.max(Math.exp(-((alat - 0) ** 2) / 40), Math.exp(-((alat - 55) ** 2) / 60));
    if (alat > 72 + 6 * noise3(d[0] * 4 + s, d[1] * 4, d[2] * 4)) return [236, 242, 248];     // polar caps
    if (cloudN + 0.55 * band > 0.62) return [240, 244, 246];                                     // cloud bands
    if (landN > 0.06) {
      const dry = Math.exp(-((alat - 24) ** 2) / 90) + 0.4 * noise3(d[0] * 5 - s, d[1] * 5, d[2] * 5);
      if (landN > 0.3) return [112, 98, 74];                                                    // highlands
      return dry > 0.55 ? [168, 132, 78] : alat > 55 ? [70, 104, 66] : [58, 128, 56];          // desert, taiga, green
    }
    return landN > -0.02 ? [42, 96, 168] : [22, 56, 128];                                       // shelf, deep ocean
  });
}

// The Eye-moon's face: the engraving of eye_moon_pattern.js (vector data in the unit disc) painted
// flat into a square texture of the disc as seen (layout "face": x right, y up, the limb touching the
// texture's edges), in the pale stone colour (opts.colour) carved in low relief (opts.engraving: the
// relief's share of the brightness, EYE_RELIEF times over), then brought down to the PS1's 15-bit colour with its 4x4 ordered
// dither. Bands are raised ribbons lit from the upper right: the lip on an edge facing the light, the
// groove on one facing away. Outside the disc the texels keep the stone colour (the shader cuts the
// disc), so the coarser levels' edges stay clean. opts.pattern replaces the pattern.
const EYE_FACE_PX = 512;     // texels across the face: more than the disc spans on screen, even in a close view
const EYE_RELIEF = 2.5;                // the relief's reach per unit of opts.engraving: 0.1 spans about +-25%
const EYE_LIGHT = norm([0.55, 0.83, 0]);
const BAYER4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const smooth01 = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const softFall = (x, wdt) => 1 - smooth01(0, wdt, Math.abs(x));

// the smooth curve through pts (Catmull-Rom), as a polyline about step long per piece
function curveThrough(pts, closed, step) {
  const P = pts.map((p) => [p[0], p[1]]), n = P.length;
  if (n < 2) return P;
  const at = (i) => closed ? P[(i + n) % n] : P[Math.max(0, Math.min(n - 1, i))];
  const out = [];
  const spans = closed ? n : n - 1;
  for (let i = 0; i < spans; i++) {
    const p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2);
    const k = Math.max(2, Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step));
    for (let s = 0; s < k; s++) {
      const t = s / k, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map((c) => 0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
        + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3)));
    }
  }
  out.push(closed ? out[0].slice() : P[n - 1].slice());
  return out;
}

function arcPoints(c, r, from = 0, to = 360, step = 0.01) {
  const a0 = from * Math.PI / 180, a1 = to * Math.PI / 180;
  const k = Math.max(8, Math.ceil(Math.abs(a1 - a0) * r / step));
  const out = [];
  for (let i = 0; i <= k; i++) { const a = a0 + (a1 - a0) * i / k; out.push([c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)]); }
  return out;
}

// A rasteriser for the face: N x N texels over [-1, 1]^2. trace() finds, for every texel within reach
// of a set of polylines, the distance to the nearest, the unit vector from it and its place along
// the polyline (0 .. 1), then calls fn(index, distance, nx, ny, t) once per texel.
function faceRaster(N) {
  const u = 2 / N;
  const D = new Float32Array(N * N), NX = new Float32Array(N * N), NY = new Float32Array(N * N), T = new Float32Array(N * N);
  const X = (i) => (i + 0.5) * u - 1, Y = (j) => 1 - (j + 0.5) * u;
  const box = (x0, y0, x1, y1, reach) => [
    Math.max(0, Math.floor((x0 - reach + 1) / u)), Math.min(N - 1, Math.ceil((x1 + reach + 1) / u)),
    Math.max(0, Math.floor((1 - y1 - reach) / u)), Math.min(N - 1, Math.ceil((1 - y0 + reach) / u)),
  ];
  // texels touched by the current trace: stamped, so nothing needs clearing between traces
  const S = new Int32Array(N * N), touched = new Int32Array(N * N);
  let stamp = 0;
  function trace(lines, reach, fn) {
    stamp++;
    let n = 0;
    for (const L of lines) {
      let total = 0;
      for (let s = 1; s < L.length; s++) total += Math.hypot(L[s][0] - L[s - 1][0], L[s][1] - L[s - 1][1]);
      let run = 0;
      for (let s = 1; s < L.length; s++) {
        const a = L[s - 1], b = L[s], dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy, sl = Math.sqrt(l2);
        const [i0, i1, j0, j1] = box(Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1]), reach);
        for (let j = j0; j <= j1; j++) {
          const y = Y(j);
          for (let i = i0; i <= i1; i++) {
            const x = X(i);
            let t = l2 > 0 ? ((x - a[0]) * dx + (y - a[1]) * dy) / l2 : 0;
            t = t < 0 ? 0 : t > 1 ? 1 : t;
            const ex = x - (a[0] + dx * t), ey = y - (a[1] + dy * t), d = Math.hypot(ex, ey);
            if (d > reach) continue;
            const q = j * N + i;
            if (S[q] !== stamp) { S[q] = stamp; D[q] = Infinity; touched[n++] = q; }
            if (d < D[q]) { D[q] = d; NX[q] = d > 1e-6 ? ex / d : 0; NY[q] = d > 1e-6 ? ey / d : 0; T[q] = total > 0 ? (run + t * sl) / total : 0; }
          }
        }
        run += sl;
      }
    }
    for (let k = 0; k < n; k++) { const q = touched[k]; fn(q, D[q], NX[q], NY[q], T[q]); }
  }
  return { u, X, Y, trace, box };
}

// eye_moon_pattern.js as primitives: its traced tone shapes first, the hand-drawn continuation, then
// its traced strokes over them
function eyeMoonPattern() {
  const pairs = (a) => { const o = []; for (let i = 0; i + 1 < a.length; i += 2) o.push([a[i], a[i + 1]]); return o; };
  return [
    ...EYE_MOON_FILLS.map(([tone, a]) => ({ kind: "fill", tone, pts: pairs(a), edge: 0.004 })),
    ...EYE_MOON_HAND,
    ...EYE_MOON_STROKES.map(([w, tone, a]) => ({ kind: "line", w, tone, pts: pairs(a) })),
  ];
}

export function paintEyeMoon(w, h, seed = 1, opts = {}) {
  const hex = typeof opts.colour === "string" && /^#[0-9a-fA-F]{6}$/.test(opts.colour) ? opts.colour : "#a8c4e6";
  const n = parseInt(hex.slice(1), 16), base = [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  const k = Math.max(0, Math.min(1, opts.engraving ?? 0.1));
  const pattern = Array.isArray(opts.pattern) ? opts.pattern : eyeMoonPattern();
  const N = Math.max(16, Math.min(w, h) | 0);
  const R = faceRaster(N), u = R.u, step = Math.max(u, 0.004);
  const s = (seed % 83) * 1.13;
  const E = new Float32Array(N * N), FD = new Float32Array(N * N);
  // the stone's slow mottle and fine grain
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x = R.X(i), y = R.Y(j);
    E[j * N + i] = 0.06 * noise3(x * 5 + s, y * 5, s) + 0.035 * noise3(x * 31, y * 31 + s, 2 * s);
  }
  const wid = (v) => Math.max(+v || 0, 0.6 * u);
  for (const p of pattern) {
    if (!p || typeof p !== "object") continue;
    const tone = +p.tone || 0;
    if (p.kind === "line" || p.kind === "ring" || p.kind === "frond") {
      const lw = wid(p.w);
      let lines;
      if (p.kind === "ring") lines = [arcPoints(p.c, p.r, p.from ?? 0, p.to ?? 360, step)];
      else {
        const spine = curveThrough(p.pts, false, step);
        lines = [spine];
        if (p.kind === "frond") {
          const nb = Math.max(1, p.n | 0), ang = (p.angle ?? 35) * Math.PI / 180, sides = p.side === "left" ? [1] : p.side === "right" ? [-1] : [1, -1];
          for (let b = 0; b < nb; b++) {
            const f = 0.08 + 0.87 * (b + 0.5) / nb, at = Math.min(spine.length - 2, Math.floor(f * (spine.length - 1)));
            const a = spine[at], c = spine[at + 1], tx = c[0] - a[0], ty = c[1] - a[1], tl = Math.hypot(tx, ty) || 1;
            const len2 = (p.barb || 0.04) * (1 - 0.45 * f);
            for (const sd of sides) {
              const ca = Math.cos(ang), sa = Math.sin(ang) * sd;
              const dx = (tx * ca - ty * sa) / tl, dy = (tx * sa + ty * ca) / tl;
              // a barb curving gently back toward the spine's direction
              lines.push(curveThrough([a, [a[0] + dx * len2 * 0.55, a[1] + dy * len2 * 0.55],
                [a[0] + (dx * 0.8 + tx / tl * 0.35) * len2, a[1] + (dy * 0.8 + ty / tl * 0.35) * len2]], false, step));
            }
          }
        }
      }
      R.trace(lines, lw * 1.8 + u, (q, d) => { E[q] += tone * softFall(d, lw * 1.8); });
    } else if (p.kind === "band") {
      const hw = wid(p.w), gw = Math.max(0.28 * hw, 1.2 * u), tp = Math.max(0, Math.min(0.5, p.taper || 0));
      const face = p.face ?? 0.15, groove = p.groove ?? -0.55, lip = p.lip ?? 0.5;
      R.trace([curveThrough(p.pts, false, step)], hw + gw * 1.5 + u, (q, d, nx, ny, t) => {
        const tw = tp > 0 ? hw * Math.sqrt(smooth01(0, tp, t) * smooth01(0, tp, 1 - t)) : hw;
        if (tw <= 0) return;
        const g = Math.min(gw, tw * 0.5 + 0.5 * u);
        const cov = 1 - smooth01(tw - 0.6 * u, tw + 0.6 * u, d);
        const lit = nx * EYE_LIGHT[0] + ny * EYE_LIGHT[1];                     // this edge toward the light
        E[q] = E[q] * (1 - cov) + (face + 0.25 * E[q]) * cov;
        E[q] += groove * softFall(d - tw, g) * (0.65 - 0.35 * lit);
        E[q] += lip * softFall(d - (tw - 1.4 * g), g) * (0.65 + 0.35 * lit);
      });
    } else if (p.kind === "fill") {
      const P = curveThrough(p.pts, true, step), edge = Math.max(+p.edge || 0, u);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const [x, y] of P) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
      const [i0, i1, j0, j1] = R.box(x0, y0, x1, y1, edge);
      // the distance to the outline near it (for the soft edge), then each row's inside spans
      for (let j = j0; j <= j1; j++) FD.fill(Infinity, j * N + i0, j * N + i1 + 1);
      R.trace([P], edge + u, (q, d) => { FD[q] = d; });
      const xs = [];
      for (let j = j0; j <= j1; j++) {
        const y = R.Y(j);
        xs.length = 0;
        for (let a = 0, b = P.length - 1; a < P.length; b = a++) {
          const A = P[a], B = P[b];
          if ((A[1] > y) !== (B[1] > y)) xs.push(A[0] + (y - A[1]) * (B[0] - A[0]) / (B[1] - A[1]));
        }
        xs.sort((m, n) => m - n);
        let k = 0;
        for (let i = i0; i <= i1; i++) {
          const x = R.X(i);
          while (k < xs.length && xs[k] < x) k++;
          const q = j * N + i, inside = (k & 1) === 1, d = FD[q];
          const cov = inside ? 0.5 + 0.5 * smooth01(0, edge, d) : 0.5 - 0.5 * smooth01(0, edge, d);
          if (cov > 0) E[q] = E[q] * (1 - cov) + (tone + 0.4 * E[q]) * cov;
        }
      }
    } else if (p.kind === "grain") {
      const c = p.c, r = +p.r || 0.1, sc = +p.scale || 24;
      const [i0, i1, j0, j1] = R.box(c[0] - r, c[1] - r, c[0] + r, c[1] + r, u);
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const x = R.X(i), y = R.Y(j), rr = Math.hypot(x - c[0], y - c[1]) / r;
        if (rr >= 1) continue;
        const v = noise3(x * sc + s, y * sc, 3.7 * s) + 0.5 * noise3(x * sc * 2.3, y * sc * 2.3 + s, s);
        const ridge = 1 - smooth01(0, 0.22, Math.abs(v));
        E[j * N + i] += tone * (ridge - 0.4) * (1 - smooth01(0.75, 1, rr));
      }
    }
  }
  // stone colour carrying the relief, then the PS1's 15-bit colour through its ordered dither
  const data = new Uint8Array(N * N * 4);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const q = j * N + i, x = R.X(i), y = R.Y(j);
    const inDisc = x * x + y * y < 1.0;
    const g = 1 + EYE_RELIEF * k * (inDisc ? Math.max(-1, Math.min(1, E[q])) : 0);
    const b = (BAYER4[(j & 3) * 4 + (i & 3)] + 0.5) / 16;
    for (let c = 0; c < 3; c++) {
      const v5 = Math.max(0, Math.min(31, Math.floor(Math.min(255, base[c] * g) * 31 / 255 + b)));
      data[q * 4 + c] = Math.round(v5 * 255 / 31);
    }
    data[q * 4 + 3] = 255;
  }
  return data;
}
paintEyeMoon.layout = "face";
paintEyeMoon.size = EYE_FACE_PX;

// The sky bodies' painters, (w, h, seed, opts) -> RGBA bytes: sphere maps (equirectangular, w x h), or
// with .layout "face" a square map of the face as seen, .size texels across.
export const BODY_PAINTERS = { moon: paintMoon, eye: paintEyeMoon, earth: paintEarth };
