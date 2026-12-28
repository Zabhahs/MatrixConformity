// garden.js -- the garden of the mind (scene.garden, docs/modules/garden.md) in the soul's landscape:
// one low-poly model per plant and creature kind of maps/garden.json, their idle motion, and the
// quiet mark on the newest plant. The grounded world's register: ps1_vertex.glsl + PASS_WORLD.
//
// Everything is batched: one mesh of plants, one of creatures, one of the parts that give light.
// Each model part is a range of vertices, taken from their rest positions to their places at time t on
// the CPU: pose(t) gives the move(p) for that moment. A stopped clock (reduced motion's still frame) stops all of it.

import { Mesh, M4, texture, cross, sub, add, scale, norm } from "./gl.js";
import { TriBuilder, icosphere, hashStr, rng, noise3 } from "./geometry.js";

const { sin, cos, PI, max, min, hypot } = Math;
const TAU = PI * 2;

// ---------------------------------------------------------------- colours: one cell of 8x8 texels each

const COLOURS = {
  sage: [176, 198, 142], moss: [112, 160, 66], stem: [92, 112, 62], bell: [226, 204, 232],
  jade: [96, 206, 160], bead: [255, 238, 170], fern: [40, 104, 62], fernTip: [104, 168, 74],
  straw: [170, 158, 104], puff: [226, 226, 218], bush: [38, 78, 46], coral: [244, 84, 66],
  reed: [116, 136, 70], amber: [255, 168, 56], cup: [106, 88, 214], cupIn: [176, 160, 250],
  dust: [196, 176, 142], ember: [255, 186, 96], stone: [128, 130, 126], hide: [98, 80, 62],
  quill: [186, 160, 132], quillDark: [112, 88, 74], indigo: [54, 58, 146], beak: [214, 176, 98],
  russet: [190, 112, 70], cream: [232, 212, 178], ribbon: [70, 192, 200], ribbonEdge: [240, 150, 170],
};
const CELLS = Object.keys(COLOURS), COLS = 8, ROWS = Math.ceil(CELLS.length / COLS), TEXELS = 8;

function palette(gl) {
  const w = COLS * TEXELS, h = ROWS * TEXELS, data = new Uint8Array(w * h * 4);
  CELLS.forEach((name, i) => {
    for (let y = 0; y < TEXELS; y++) for (let x = 0; x < TEXELS; x++) {
      const px = (i % COLS) * TEXELS + x, py = Math.floor(i / COLS) * TEXELS + y;
      const q = 0.88 + 0.12 * Math.round(1 + noise3(px * 0.7, py * 0.7, 5));     // three quantised shades
      data.set([...COLOURS[name].map((c) => min(255, c * q)), 255], (py * w + px) * 4);
    }
  });
  return texture(gl, w, h, { data });
}

// ---------------------------------------------------------------- models

// A model: parts of {b: triangles, glow, joint(p, t)}; the origin on the ground, +y up, a creature facing +x.
class Model {
  constructor() { this.parts = []; this.part(); }
  part(joint, glow = false) { this.parts.push({ b: new TriBuilder(), joint, glow }); return this; }
  // draw(b) adds triangles to the part begun last; they take the colour's texels
  paint(colour, draw) {
    const b = this.parts[this.parts.length - 1].b, from = b.uv.length, i = CELLS.indexOf(colour);
    draw(b);
    for (let k = from; k < b.uv.length; k += 2) {
      b.uv[k] = (i % COLS + 0.08 + 0.84 * b.uv[k]) / COLS;
      b.uv[k + 1] = (Math.floor(i / COLS) + 0.08 + 0.84 * b.uv[k + 1]) / ROWS;
    }
    return this;
  }
}

// a thin face, lit from above on both sides
function leaf(b, ...pts) {
  let n = norm(cross(sub(pts[1], pts[0]), sub(pts[2], pts[0])));
  if (n[1] < 0) n = scale(n, -1);
  n = norm(add(n, [0, 0.8, 0]));
  for (let i = 2; i < pts.length; i++) b.tri(pts[0], pts[i - 1], pts[i], { normals: [n, n, n], edge: 1 });
}
// a strip of leaf faces along a path, half as wide as width(i) each side of it
function blade(b, path, side, width) {
  const at = (i, s) => add(path[i], scale(side, s * width(i)));
  for (let i = 1; i < path.length; i++) leaf(b, at(i - 1, -1), at(i - 1, 1), at(i, 1), at(i, -1));
}
// a faceted ball, squashed by r = [x, y, z], uneven by `rough`
function ball(b, c, r, level = 0, rough = 0) {
  const { dirs, tris } = icosphere(level);
  const P = dirs.map((d) => { const k = 1 + rough * noise3(d[0] * 2 + 9, d[1] * 2, d[2] * 2 + c[0]); return add(c, [d[0] * r[0] * k, d[1] * r[1] * k, d[2] * r[2] * k]); });
  for (const [i, j, k] of tris) b.tri(P[i], P[j], P[k], { edge: 1 });
}
const polar = (a, r, y) => [cos(a) * r, y, sin(a) * r];
const turnZ = (p, a, x, y) => { const c = cos(a), s = sin(a), dx = p[0] - x, dy = p[1] - y; p[0] = x + dx * c - dy * s; p[1] = y + dx * s + dy * c; };
const turnX = (p, a, y, z) => { const c = cos(a), s = sin(a), dy = p[1] - y, dz = p[2] - z; p[1] = y + dy * c - dz * s; p[2] = z + dy * s + dz * c; };
// 0 at rest; rises to 1 and falls back over `len` seconds, once every `period`
const pulse = (t, period, len) => { const u = (t % period) / len; return u < 1 ? sin(u * PI) ** 2 : 0; };

const PLANTS = {
  // five flat blades leaning together, curled at the tips
  thoughtgrass: (m) => m.paint("sage", (b) => {
    for (let i = 0; i < 5; i++) {
      const s = i - 2, h = [0.7, 0.95, 1.05, 0.86, 0.62][i];
      const path = [[0, 0], [0.04, 0.4], [0.17, 0.76], [0.38, 0.95], [0.54, 0.85], [0.5, 0.7]].map(([x, y]) => [x * h - 0.05 * Math.abs(s), y * h, s * (0.05 + 0.2 * y)]);
      blade(b, path, norm([-0.35 * s, 0, 1]), (k) => [0.035, 0.05, 0.05, 0.045, 0.035, 0.01][k]);
    }
  }),
  // a low cushion, three closed bells on wire stems
  bellmoss: (m) => {
    m.paint("moss", (b) => ball(b, [0, 0.04, 0], [0.42, 0.24, 0.42], 1, 0.35));
    [[0.4, 0.86], [2.6, 0.7], [4.6, 1.02]].forEach(([a, h]) => {
      const top = polar(a, 0.3, h), tip = polar(a, 0.42, h - 0.06);
      m.paint("stem", (b) => { b.limb(polar(a, 0.1, 0.1), top, 0.02); b.limb(top, tip, 0.018); });
      m.paint("bell", (b) => { b.cone(add(tip, [0, -0.24, 0]), add(tip, [0, 0.05, 0]), 0.17, 5); b.cone(add(tip, [0, -0.24, 0]), add(tip, [0, -0.38, 0]), 0.17, 5); });
    });
  },
  // a rosette of round scoops round one bead of light
  spoonleaf: (m) => {
    m.paint("jade", (b) => {
      for (let i = 0; i < 7; i++) {
        const a = i * TAU / 7, out = polar(a, 1, 0), side = polar(a + PI / 2, 1, 0);
        const c = add(scale(out, 0.4), [0, 0.3, 0]);
        const rim = [];
        for (let k = 0; k < 6; k++) rim.push(add(add(c, scale(out, 0.19 * cos(k * TAU / 6))), add(scale(side, 0.17 * sin(k * TAU / 6)), [0, 0.08 + 0.2 * cos(k * TAU / 6), 0])));
        for (let k = 0; k < 6; k++) leaf(b, c, rim[k], rim[(k + 1) % 6]);
        blade(b, [[0, 0.02, 0], rim[3]], side, () => 0.035);
      }
    });
    m.part(null, true).paint("bead", (b) => ball(b, [0, 0.36, 0], [0.14, 0.16, 0.14]));
  },
  // one upright stem, flat paired rungs shortening to the top, each pair turned from the last
  ladderfern: (m) => {
    m.paint("fern", (b) => b.cone([0, 0, 0], [0, 1.3, 0], 0.045, 4));
    for (let i = 0; i < 6; i++) {
      const y = 0.24 + i * 0.175, r = 0.46 - i * 0.062, at = (d, h) => (i % 2 ? [d, h, 0] : [0, h, d]);
      m.paint(i > 3 ? "fernTip" : "fern", (b) => { for (const s of [1, -1]) blade(b, [at(0, y), at(s * r * 0.8, y + 0.08), at(s * r, y + 0.05)], i % 2 ? [0, 0.6, 0.8] : [0.8, 0.6, 0], (k) => [0.05, 0.075, 0.03][k]); });
    }
  },
  // a bent stalk, a faceted seed ball
  puffseed: (m) => m
    .paint("straw", (b) => { b.limb([0, 0, 0], [0.05, 0.5, 0], 0.018); b.limb([0.05, 0.5, 0], [0.24, 0.88, 0], 0.016); })
    .paint("puff", (b) => {
      const { dirs, tris } = icosphere(1), P = dirs.map((d, i) => add([0.28, 1.02, 0], scale(d, i < 12 ? 0.23 : 0.17)));   // twelve seed points
      for (const [i, j, k] of tris) b.tri(P[i], P[j], P[k], { edge: 1 });
    }),
  // the rosebush
  emberrose: (m) => {
    m.paint("bush", (b) => { ball(b, [0, 0.42, 0], [0.52, 0.46, 0.52], 1, 0.4); b.limb([0, 0, 0], [0, 0.3, 0], 0.06); });
    m.paint("coral", (b) => {
      [[0.2, 0.55], [1.5, 0.35], [2.7, 0.7], [3.9, 0.42], [5.1, 0.62], [0.9, 0.86]].forEach(([a, y]) => {
        const r = 0.5 * Math.sqrt(1 - ((y - 0.42) / 0.5) ** 2), c = polar(a, r, y);
        ball(b, c, [0.12, 0.1, 0.12]);
      });
    });
  },
  // three tall reeds, each ending in a hanging pod of light
  lanternreed: (m) => {
    const tips = [[0.3, 1.5], [2.3, 1.22], [4.5, 1.72]].map(([a, h]) => {
      const foot = polar(a, 0.1, 0), top = polar(a, 0.2, h), tip = polar(a, 0.42, h - 0.08);
      m.paint("reed", (b) => { b.limb(foot, top, 0.022); b.limb(top, tip, 0.016); blade(b, [foot, polar(a + 0.5, 0.2, h * 0.35), polar(a + 0.7, 0.42, h * 0.5)], polar(a + PI / 2, 1, 0), (k) => 0.05 - k * 0.02); });
      return tip;
    });
    m.part(null, true).paint("amber", (b) => tips.forEach((p) => ball(b, add(p, [0, -0.17, 0]), [0.085, 0.17, 0.085])));
  },
  // one wide seven-petalled cup on a short thick stem
  tidecup: (m) => {
    m.paint("stem", (b) => b.limb([0, 0, 0], [0, 0.4, 0], 0.07));
    for (let i = 0; i < 7; i++) {
      const a = i * TAU / 7, h = PI / 7;
      m.paint("cup", (b) => leaf(b, polar(a, 0.08, 0.36), polar(a - h * 0.95, 0.42, 0.62), polar(a - h * 0.6, 0.58, 0.8), polar(a, 0.68, 0.94), polar(a + h * 0.6, 0.58, 0.8), polar(a + h * 0.95, 0.42, 0.62)));
    }
    m.paint("cupIn", (b) => b.cone([0, 0.4, 0], [0, 0.72, 0], 0.13, 7));
  },
};

// Each creature: build(m) with its joints, and walk(p, t), its own small loop (after the joints).
const CREATURES = {
  // circles slowly, its two wings beating
  wickmoth: {
    build(m) {
      m.paint("hide", (b) => ball(b, [0.02, 0, 0], [0.17, 0.05, 0.05]));
      for (const s of [1, -1]) m.part((p, t) => turnX(p, -s * (0.35 + 0.65 * sin(t * 5)), 0, 0)).paint("dust", (b) => leaf(b, [0.16, 0, s * 0.03], [0.06, 0, s * 0.42], [-0.24, 0, s * 0.2]));
      m.part(null, true).paint("ember", (b) => ball(b, [-0.06, -0.05, 0], [0.1, 0.07, 0.07]));
    },
    walk(p, t) { const a = t * 0.4, x = p[0], z = p[2]; p[0] = cos(a) * (0.9 + z) - sin(a) * x; p[2] = sin(a) * (0.9 + z) + cos(a) * x; p[1] += 1.35 + 0.12 * sin(t * 0.9); },
  },
  // plods round a small ring under its mossy stone (the nearest plant's foot is 0.8 away)
  pebbleback: {
    build(m) {
      m.paint("stone", (b) => ball(b, [0, 0.27, 0], [0.4, 0.27, 0.32], 1, 0.4));
      m.paint("moss", (b) => ball(b, [-0.06, 0.42, 0.02], [0.27, 0.15, 0.22], 0, 0.3));
      m.paint("hide", (b) => ball(b, [0.44, 0.2, 0], [0.12, 0.09, 0.1]));
      for (let i = 0; i < 6; i++) {
        const s = i % 2 ? 1 : -1, x = -0.22 + 0.22 * (i >> 1);
        m.part((p, t) => turnZ(p, 0.3 * sin(t * 1.6 + i * PI), x, 0.2)).paint("hide", (b) => b.limb([x, 0.2, s * 0.24], [x, 0, s * 0.36], 0.045));
      }
    },
    walk(p, t) { const a = t * 0.1, x = p[0], z = p[2]; p[0] = cos(a) * (0.35 + z) - sin(a) * x; p[2] = sin(a) * (0.35 + z) + cos(a) * x; },
  },
  // asleep, breathing
  quillnap: {
    build(m) {
      m.paint("quillDark", (b) => ball(b, [0, 0.27, 0], [0.36, 0.28, 0.32], 1));
      m.paint("quill", (b) => {
        icosphere(1).dirs.forEach((d) => {
          if (d[1] < -0.1) return;
          const o = add([0, 0.27, 0], [d[0] * 0.33, d[1] * 0.26, d[2] * 0.3]), side = norm(cross(d, [0.3, 1, 0.1]));
          leaf(b, add(o, scale(side, 0.08)), add(o, scale(side, -0.08)), add(o, add(scale(d, 0.17), [-0.12, 0.02, 0])));
        });
      });
      m.paint("cream", (b) => { for (let i = 0; i < 7; i++) b.limb(polar(i * 0.42 - 1.2, 0.4, 0.07), polar(i * 0.42 - 0.78, 0.4, 0.07), 0.075 - i * 0.007); });
    },
    walk(p, t) { const k = 1 + 0.045 * sin(t * 1.1); p[0] *= k; p[1] *= 2 * k - 1; p[2] *= k; },
  },
  // stands on two thin legs; now and then dips its long beak
  inkwader: {
    build(m) {
      m.paint("beak", (b) => { for (const s of [1, -1]) b.limb([0, 0, s * 0.06], [0.02, 0.56, s * 0.05], 0.014); });
      m.paint("indigo", (b) => { ball(b, [0, 0.66, 0], [0.27, 0.15, 0.13]); b.cone([-0.18, 0.68, 0], [-0.46, 0.6, 0], 0.08, 4); });
      m.part((p, t) => turnZ(p, -1.75 * pulse(t + 6, 11, 5), 0.18, 0.72))
        .paint("indigo", (b) => { b.limb([0.18, 0.7, 0], [0.3, 1.08, 0], 0.035); ball(b, [0.33, 1.12, 0], [0.09, 0.07, 0.065]); })
        .paint("beak", (b) => b.cone([0.38, 1.12, 0], [0.74, 1.04, 0], 0.028, 4));
    },
  },
  // sits upright on a long hooked tail; its wide flat ears stand out sideways, fold down like paper, and lift again
  foldear: {
    build(m) {
      m.paint("russet", (b) => {
        b.cone([-0.04, 0, 0], [0.04, 0.72, 0], 0.22, 6);
        ball(b, [0.06, 0.7, 0], [0.13, 0.11, 0.12]);
        b.cone([0.14, 0.69, 0], [0.36, 0.63, 0], 0.07, 4);
        [[-0.1, 0.06], [-0.42, 0.06], [-0.66, 0.2], [-0.68, 0.46], [-0.5, 0.56]].forEach(([x, y], i, P) => { if (i) b.limb([...P[i - 1], 0], [x, y, 0], 0.06 - i * 0.008); });
      });
      for (const s of [1, -1]) {
        const inner = (p, t) => turnX(p, s * (1.25 * pulse(t, 14, 8) - 0.12), 0.74, s * 0.08);
        m.part(inner).paint("russet", (b) => leaf(b, [0.15, 0.74, s * 0.08], [-0.03, 0.74, s * 0.08], [-0.1, 0.8, s * 0.38], [0.16, 0.8, s * 0.38]));
        // the outer half creases a little further than the inner
        m.part((p, t) => { turnX(p, s * 0.7 * pulse(t, 14, 8), 0.8, s * 0.38); inner(p, t); })
          .paint("cream", (b) => leaf(b, [0.16, 0.8, s * 0.38], [-0.1, 0.8, s * 0.38], [-0.02, 0.78, s * 0.74]));
      }
    },
  },
  // swims a slow figure of eight above the plants
  ribbonfin: {
    build(m) {
      const xs = [-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.55], w = [0.03, 0.12, 0.16, 0.17, 0.15, 0.1, 0.03];
      for (let i = 1; i < xs.length; i++) {
        const P = (k, a, y) => [xs[k], y, a * w[k]];
        m.paint("ribbon", (b) => leaf(b, P(i - 1, -1, 0), P(i - 1, 1, 0), P(i, 1, 0), P(i, -1, 0)));
        m.paint("ribbonEdge", (b) => leaf(b, P(i - 1, 0, 0), P(i, 0, 0), [xs[i], 0.9 * w[i], 0], [xs[i - 1], 0.9 * w[i - 1], 0]));
      }
    },
    walk(p, t) {
      const u = t * 0.22 + p[0] * 0.55, dx = 1.5 * cos(u), dz = 1.5 * cos(2 * u), l = hypot(dx, dz) || 1, side = p[2];
      p[1] += 2.1 + 0.09 * sin(p[0] * 7 - t * 2.2) + 0.15 * sin(u);
      p[0] = 1.5 * sin(u) - side * dz / l; p[2] = 0.75 * sin(2 * u) + side * dx / l;
    },
  },
};

// ---------------------------------------------------------------- the garden

const PLANT_SIZE = 0.8;                   // a bed round the soul's feet, not a hedge
const NIGHT_LIFT = 0.3;                   // the kinds' own colours, just out of the dark
const MARK = [1.0, 0.72, 0.28];           // the newest plant's glow and motes
const MARK_DAY = 0.09, MARK_NIGHT = 0.07;   // each of its layers' light on the graded picture
const MARK_MOTES = 8;

export class Garden {
  // garden: scene.garden; height(x, z): the land; az: where the opening shot stands (radians about +y).
  // The garden's positions are as that shot sees them; here they turn with it.
  constructor(gl, garden, height, az) {
    this.gl = gl;
    this.source = garden;
    this.az = az;
    this.height = height;
    const turned = (o) => ({ ...o, position: [cos(az) * o.position[0] + sin(az) * o.position[1], cos(az) * o.position[1] - sin(az) * o.position[0]] });
    garden = { ...garden, plants: garden.plants.map(turned), creatures: garden.creatures.map(turned) };
    this.tex = palette(gl);
    this.mesh = { plants: new Mesh(gl, true), creatures: new Mesh(gl, true), glow: new Mesh(gl, true), mark: new Mesh(gl, true) };
    this.ranges = [];
    const all = { plants: new TriBuilder(), creatures: new TriBuilder(), glow: new TriBuilder() };
    // a kind the map has gained and this file has not is left out
    for (const p of garden.plants) if (PLANTS[p.kind]) this._plant(all, p, height);
    for (const c of garden.creatures) if (CREATURES[c.kind]) this._creature(all, c, height);
    this.g = {};
    for (const k in all) {
      this.g[k] = all[k].build();
      this.g[k].rest = this.g[k].position.slice();
      this.mesh[k].upload(this.g[k]);
    }
    const n = garden.newest && garden.plants.find((p) => p.id === garden.newest.id);
    this.newest = n ? { at: [n.position[0], height(...n.position), n.position[1]], size: n.size * PLANT_SIZE } : null;
    this.time = null;
  }

  _add(all, model, solid, pose) {
    for (const { b, joint, glow } of model.parts) {
      if (!b.p.length) continue;
      const mesh = glow ? "glow" : solid, to = all[mesh], from = to.p.length;
      for (const k of ["p", "n", "uv", "t", "e", "c"]) for (const v of b[k]) to[k].push(v);
      this.ranges.push({ mesh, from, to: to.p.length, joint, pose });
    }
  }

  _plant(all, { id, day, kind, position: [x, z], size }, height) {
    size *= PLANT_SIZE;
    const model = new Model(), R = rng(hashStr(id + "|" + day)), y0 = height(x, z) - 0.02;
    const yaw = R() * TAU, c = cos(yaw), s = sin(yaw), ph = R() * TAU, hz = 0.75 + R() * 0.3;
    PLANTS[kind](model);
    for (const { b } of model.parts) for (let i = 0; i < b.n.length; i += 3) {
      const nx = b.n[i], nz = b.n[i + 2];
      b.n[i] = c * nx - s * nz; b.n[i + 2] = s * nx + c * nz;
    }
    // the sway: a slow bend that grows with the square of the height, so the foot stands still
    this._add(all, model, "plants", (t) => {
      const k = 0.05 * (sin(t * hz + ph) + 0.4 * sin(t * hz * 2.3 + ph));
      return (p) => {
        const px = p[0], bend = k * p[1] * p[1];
        p[0] = x + (c * px - s * p[2] + bend) * size;
        p[2] = z + (s * px + c * p[2] + bend * 0.4) * size;
        p[1] = y0 + p[1] * size;
      };
    });
  }

  _creature(all, { kind, position: [x, z], day }, height) {
    const model = new Model(), { build, walk } = CREATURES[kind], yaw = rng(hashStr(kind + day))() * TAU;
    const c = cos(yaw), s = sin(yaw), y0 = height(x, z);
    build(model);
    this._add(all, model, "creatures", (t) => (p) => {
      if (walk) walk(p, t);
      const px = p[0];
      p[0] = x + c * px - s * p[2]; p[2] = z + s * px + c * p[2]; p[1] += y0;
    });
  }

  // every part to its place at time t; eye: the camera
  update(t, eye) {
    if (t === this.time) return;
    this.time = t;
    const p = [0, 0, 0];
    for (const { mesh, from, to, joint, pose } of this.ranges) {
      const { rest, position } = this.g[mesh], move = pose(t);
      for (let i = from; i < to; i += 3) {
        p[0] = rest[i]; p[1] = rest[i + 1]; p[2] = rest[i + 2];
        if (joint) joint(p, t);
        move(p);
        position[i] = p[0]; position[i + 1] = p[1]; position[i + 2] = p[2];
      }
    }
    // the creatures turn: their faces' normals again, toward the eye (their wings and ears have two sides)
    const { position: P, normal: N } = this.g.creatures;
    for (let i = 0; i < P.length; i += 9) {
      const a = [P[i], P[i + 1], P[i + 2]];
      let n = norm(cross(sub([P[i + 3], P[i + 4], P[i + 5]], a), sub([P[i + 6], P[i + 7], P[i + 8]], a)));
      if (n[0] * (eye[0] - a[0]) + n[1] * (eye[1] - a[1]) + n[2] * (eye[2] - a[2]) < 0) n = scale(n, -1);
      n = add(n, [0, 0.5, 0]);                  // thin wings and fins let the sky's light through
      for (let k = 0; k < 9; k++) N[i + k] = n[k % 3];
    }
    for (const k in this.g) this._write(this.mesh[k], 0, this.g[k].position);
    this._write(this.mesh.creatures, 1, N);
    if (this.newest) this.mesh.mark.upload(this._mark(t, eye));
  }

  _write(mesh, attribute, data) {
    const gl = this.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER, mesh.bufs[attribute]);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, data);
  }

  // the mark: a soft glow behind the plant (stacked discs that face the eye) and a few brighter motes
  // (stacked too) that rise round it
  _mark(t, eye) {
    const b = new TriBuilder(), { at, size } = this.newest, mid = add(at, [0, 0.6 * size, 0]);
    const fwd = norm(sub(eye, mid)), right = norm(cross([0, 1, 0], fwd)), up = cross(fwd, right);
    const off = (c, x, y) => add(c, add(scale(right, x), scale(up, y)));
    const back = add(mid, scale(fwd, -0.6 * size));
    for (const r of [1.2, 1, 0.8, 0.6, 0.4]) for (let i = 0; i < 12; i++) {
      const [a0, a1] = [i, i + 1].map((k) => k * TAU / 12);
      b.tri(back, off(back, cos(a0) * r * size, sin(a0) * r * size), off(back, cos(a1) * r * size, sin(a1) * r * size), { edge: 0 });
    }
    for (let i = 0; i < MARK_MOTES; i++) {
      const u = (i / MARK_MOTES + t * 0.07) % 1, a = i * 2.4 + t * 0.15;
      const c = add(at, polar(a, (0.6 - 0.2 * u) * size, 0.1 + u * 2 * size)), s = 0.03 + 0.04 * sin(u * PI);
      for (let k = 0; k < 7; k++) b.quad(off(c, -s, 0), off(c, 0, -s), off(c, s, 0), off(c, 0, s), { edge: 0 });
    }
    return b.build();
  }

  // into the shadow map: the depth program is in use, u_model the identity
  shadow() { this.mesh.plants.draw(); this.mesh.creatures.draw(); }

  // W: the PASS_WORLD program with the world's uniforms set; shadowMap; night: 0 day .. 1 night; snap: the
  // world's vertex snap, finer here: at a low clarity's snap a plant is smaller than a cell or two and falls apart
  draw(W, def, shadowMap, night, snap) {
    W.set({ u_snapPx: 1, u_model: M4.ident(), u_albedoTint: [0.8, 0.8, 0.8], u_ridgeFrom: 1e6, u_ridgeDark: 1 }).tex({ u_tex: this.tex, u_shadowMap: shadowMap }, def);
    W.set({ u_emissive: NIGHT_LIFT * night });
    this.mesh.plants.draw();
    this.mesh.creatures.draw();
    W.set({ u_emissive: 0.5 + 1.6 * night });
    this.mesh.glow.draw();
    W.set({ u_emissive: 0, u_snapPx: snap });
  }

  // drawn on the graded picture, against the world's depth: the grade of a low-clarity picture takes the
  // colour out of all it is given, and the mark must stay gold. light: 1, or 0 in a blackout
  drawMark(W, def, shadowMap, night, light) {
    if (!this.newest) return;
    const gl = this.gl;
    gl.enable(gl.DEPTH_TEST);
    gl.enable(gl.BLEND);
    gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE);
    gl.depthMask(false);
    W.set({ u_mote: 1, u_snapPx: 1, u_model: M4.ident(), u_albedoTint: scale(MARK, (MARK_DAY + (MARK_NIGHT - MARK_DAY) * night) * light) }).tex({ u_tex: this.tex, u_shadowMap: shadowMap }, def);
    this.mesh.mark.draw();
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.disable(gl.DEPTH_TEST);
  }

  dispose() {
    for (const m of Object.values(this.mesh)) { m.bufs.forEach((b) => this.gl.deleteBuffer(b)); this.gl.deleteVertexArray(m.vao); }
    this.gl.deleteTexture(this.tex);
  }
}

// The scene's garden for this frame, moved to time t, or null when the scene has none. It is built when
// the scene changes and kept on the renderer.
export function gardenOf(renderer, t, eye) {
  const source = renderer.scene.garden || null;
  if (renderer.garden && (renderer.garden.source !== source || renderer.garden.az !== renderer.openAz || renderer.garden.height !== renderer.terrainH)) { renderer.garden.dispose(); renderer.garden = null; }
  if (!source) return null;
  if (!renderer.garden) renderer.garden = new Garden(renderer.gl, source, renderer.terrainH, renderer.openAz);
  renderer.garden.update(t, eye);
  return renderer.garden;
}
