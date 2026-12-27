// homunculus.js -- the guide in his flask: a small low-poly figure for a corner of the page. Not the
// soul's `homunculus` form. It uses the renderer's mesh and GL helpers with its own small shader, in the
// PS1 manner of docs/visualizer/style.md: snapped vertices, affine texture, per-vertex light, a low
// internal resolution scaled up with hard pixels, 15-bit dither.
//
//   const fig = mountHomunculus(canvas, { state: "at_rest", reduced: false });   // null without WebGL2
//   fig.setState(s);     // asleep | reading | pressed_to_glass | turning_page | at_rest | watching | roused
//   fig.setReduced(b);   // still pictures, one per state
//   fig.dispose();

import { Program, Mesh, M4, texture, add, sub, scale, norm, cross } from "./gl.js";
import { TriBuilder, icosphere, noise3 } from "./geometry.js";

const RES = 80;          // internal pixels, both ways
const FPS = 12;
const LAYOUT = [["position", 3], ["normal", 3], ["uv", 2]];

const VS = `#version 300 es
layout(location=0) in vec3 a_position;
layout(location=1) in vec3 a_normal;
layout(location=2) in vec2 a_uv;
uniform mat4 u_viewProj;
out vec2 v_uvW; out vec2 v_uvP; out float v_w; out float v_light; out float v_rim;
void main() {
    vec4 clip = u_viewProj * vec4(a_position, 1.0);
    vec2 px = floor((clip.xy / clip.w * 0.5 + 0.5) * ${RES}.0 + 0.5);    // snap to the internal grid
    clip.xy = (px / ${RES}.0 * 2.0 - 1.0) * clip.w;
    gl_Position = clip;
    v_light = max(dot(a_normal, normalize(vec3(-0.5, 0.7, 0.6))), 0.0);
    v_rim = 1.0 - abs(a_normal.z);
    v_uvW = a_uv * clip.w; v_uvP = a_uv; v_w = clip.w;
}`;

const FS = `#version 300 es
precision mediump float;
in vec2 v_uvW; in vec2 v_uvP; in float v_w; in float v_light; in float v_rim;
uniform sampler2D u_tex;
uniform vec3 u_colour; uniform vec3 u_rimColour;
uniform float u_alpha; uniform float u_rimAlpha; uniform float u_flat; uniform float u_grain;
out vec4 o;
const float BAYER[16] = float[16](-4.,0.,-3.,1., 2.,-2.,3.,-1., -3.,1.,-4.,0., 3.,-1.,2.,-2.);
void main() {
    vec2 uv = mix(v_uvP, v_uvW / v_w, 0.8);                             // affine
    float grain = mix(1.0, 0.55 + 0.9 * texture(u_tex, uv).r, u_grain);
    float rim = v_rim * v_rim;
    vec3 c = u_colour * grain * mix(0.55 + 0.75 * v_light, 1.0, u_flat) + u_rimColour * rim;
    int d = (int(gl_FragCoord.y) % 4) * 4 + int(gl_FragCoord.x) % 4;
    c = floor(clamp(c + BAYER[d] / 255.0, 0.0, 1.0) * 31.0 + 0.5) / 31.0;
    float a = clamp(u_alpha + u_rimAlpha * rim, 0.0, 1.0);
    o = vec4(c * a, a);
}`;

const INK = { colour: [0.085, 0.07, 0.11], rimColour: [0.22, 0.17, 0.32], grain: 1 };
const PALM = { colour: [0.47, 0.37, 0.52], grain: 0.4, flat: 1 };
const EMBER = { colour: [1.0, 0.74, 0.28], flat: 1 };
const PUPIL = { colour: [0.1, 0.03, 0.02], flat: 1 };
const IRON = { colour: [0.09, 0.09, 0.11], rimColour: [0.2, 0.23, 0.3], grain: 0.6 };
const CORK = { colour: [0.6, 0.43, 0.26], grain: 1 };
const PAPER = { colour: [0.9, 0.84, 0.66], grain: 0.4 };
const LAMPLIT = { colour: [0.86, 0.68, 0.43], alpha: 0.6, rimColour: [-0.25, -0.1, 0.1], rimAlpha: 0.3 };
const GLASS = { colour: [0.55, 0.78, 0.86], alpha: 0.04, rimAlpha: 0.85, rimColour: [-0.12, -0.1, -0.06] };
const SHINE = { colour: [1, 1, 1], alpha: 0.75, flat: 1 };

// how he sits in the glass: radius, squash, centre, eyes (0 none, else how far open), mouth, hands
const POSES = {
  asleep:           { r: 0.50, sq: 0.55, x: 0, y: -0.68, z: 0,    eyes: 0,    mouth: 0, hands: 0 },
  at_rest:          { r: 0.44, sq: 0.90, x: 0, y: -0.50, z: 0,    eyes: 0,    mouth: 0, hands: 0 },
  watching:         { r: 0.46, sq: 0.95, x: 0, y: -0.46, z: 0,    eyes: 0.8,  mouth: 0, hands: 0 },
  reading:          { r: 0.45, sq: 0.95, x: 0, y: -0.36, z: -0.15, eyes: 0.45, mouth: 0, hands: 0 },
  turning_page:     { r: 0.45, sq: 0.95, x: 0, y: -0.36, z: -0.15, eyes: 0.45, mouth: 0, hands: 0 },
  pressed_to_glass: { r: 0.62, sq: 1.00, x: 0, y: -0.20, z: 0.2,  eyes: 1,    mouth: 0, hands: 1 },
  roused:           { r: 0.76, sq: 1.00, x: 0, y: 0.00,  z: 0,    eyes: 1,    mouth: 1, hands: 1 },
};

// a smooth-normalled ball: dirs displaced by `radius(d)`, squashed in y
function ball(b, centre, radius, sq = 1, level = 2) {
  const { dirs, tris } = icosphere(level);
  const P = (i) => { const d = dirs[i], r = radius(d); return [centre[0] + d[0] * r, centre[1] + d[1] * r * sq, centre[2] + d[2] * r]; };
  const uv = (d) => [d[0] * 0.9 + d[2] * 0.6, d[1] * 0.9 + d[2] * 0.4];
  for (const t of tris) b.tri(...t.map(P), { normals: t.map((i) => dirs[i]), uv: t.map((i) => uv(dirs[i])) });
  return b;
}

// a flat polygon facing the viewer, from points [x, y] about c
function poly(b, c, pts) {
  const P = (p) => [c[0] + p[0], c[1] + p[1], c[2]];
  for (let i = 1; i + 1 < pts.length; i++) b.tri(P(pts[0]), P(pts[i]), P(pts[i + 1]), { normals: [[0, 0, 1], [0, 0, 1], [0, 0, 1]] });
}

// a tube of n flat sides about y, radius r0 at y0 to r1 at y1
function tube(b, y0, r0, y1, r1, n = 8) {
  const P = (i, y, r) => { const a = (i / n) * Math.PI * 2; return [Math.cos(a) * r, y, Math.sin(a) * r]; };
  for (let i = 0; i < n; i++) {
    const am = ((i + 0.5) / n) * Math.PI * 2, nn = [Math.cos(am), 0, Math.sin(am)];
    const q = [P(i, y0, r0), P(i, y1, r1), P(i + 1, y1, r1), P(i + 1, y0, r0)];
    b.tri(q[0], q[1], q[2], { normals: [nn, nn, nn] });
    b.tri(q[0], q[2], q[3], { normals: [nn, nn, nn] });
  }
}

function stillParts() {
  const stand = new TriBuilder();
  stand.ring([0, -0.8, 0], 0.66, 0.06, 12);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 - Math.PI / 2, c = Math.cos(a), s = Math.sin(a);
    stand.limb([c * 0.68, -0.8, s * 0.68], [c * 0.92, -1.42, s * 0.92], 0.065);
    stand.limb([c * 0.92, -1.42, s * 0.92], [c * 1.08, -1.45, s * 1.08], 0.055);
  }
  const glass = ball(new TriBuilder(), [0, 0, 0], () => 1);
  tube(glass, 0.92, 0.36, 1.36, 0.3);
  const lip = new TriBuilder();
  tube(lip, 1.34, 0.38, 1.44, 0.38);
  const cork = new TriBuilder();
  tube(cork, 1.42, 0.26, 1.68, 0.33);
  ball(cork, [0, 1.68, 0], () => 0.33, 0.25, 1);
  const shine = new TriBuilder();   // two strokes of light on the near side of the glass
  const at = (x, y) => [x, y, Math.sqrt(Math.max(0, 1 - x * x - y * y)) + 0.01];
  const stroke = (pts, w) => {
    for (let i = 0; i + 1 < pts.length; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1];
      shine.tri(at(ax, ay), at(bx, by), at(bx + w, by - w)); shine.tri(at(ax, ay), at(bx + w, by - w), at(ax + w, ay - w));
    }
  };
  stroke([[-0.76, 0.14], [-0.68, 0.4], [-0.52, 0.6], [-0.34, 0.72]], 0.07);
  stroke([[-0.82, -0.14], [-0.81, -0.03]], 0.07);
  return { stand, glass, lip, cork, shine };
}

// everything that moves, for the eased pose p at time t
function liveParts(state, p, t) {
  const soot = new TriBuilder(), palms = new TriBuilder(), eyes = new TriBuilder(), pupils = new TriBuilder(), paper = new TriBuilder();
  const breath = 1 + 0.04 * Math.sin(t * (state === "asleep" ? 1.3 : 2.4));
  const r = p.r * breath, c = [p.x, p.y, p.z];
  const boil = state === "asleep" ? 0.15 : 0.4;
  ball(soot, c, (d) => r * (1 + 0.14 * noise3(d[0] * 2.3 + t * boil, d[1] * 2.3 - t * boil * 1.6, d[2] * 2.3)
    + 0.08 * noise3(d[0] * 5, d[1] * 5 - t * boil * 3, d[2] * 5 + 7)), p.sq);
  // smoke that comes loose and settles back: he has no fixed body
  for (let i = 0; i < (state === "asleep" ? 2 : 6); i++) {
    const k = (i * 0.618 + t * 0.07) % 1, a = i * 2.4 + t * 0.3;
    const at = [p.x + Math.cos(a) * r * 0.8, p.y + r * p.sq * (0.6 + 0.7 * k), p.z + Math.sin(a) * r * 0.5];
    if (Math.hypot(...at) < 0.86) ball(soot, at, () => 0.085 * (1 - k) + 0.025, 1, 0);
  }

  if (p.eyes > 0.05) {
    const s = r / 0.8, open = Math.max(0.2, p.eyes) * (t % 4.7 > 4.55 ? 0.15 : 1);
    const low = state === "reading" || state === "turning_page" ? -0.12 : 0;
    const f = [c[0], c[1] + 0.12 * s + low * r, c[2] + r * 1.14];
    const P = (pts) => pts.map(([x, y]) => [x * s, y * s * open]);
    // one eye wide and slanted, the other narrowed under a lowered lid
    poly(eyes, [f[0] - 0.27 * s, f[1], f[2]], P([[-0.2, 0.07], [-0.02, 0.19], [0.17, -0.01], [0.02, -0.14], [-0.14, -0.09]]));
    poly(eyes, [f[0] + 0.28 * s, f[1] + 0.05 * s, f[2]], P([[-0.16, -0.02], [0.18, 0.1], [0.13, -0.07], [-0.03, -0.11]]));
    poly(pupils, [f[0] - 0.24 * s, f[1] - 0.005 * s, f[2] + 0.01], P([[0, 0.11], [0.04, 0], [0, -0.09], [-0.04, 0]]));
    poly(pupils, [f[0] + 0.28 * s, f[1] + 0.035 * s, f[2] + 0.01], P([[0, 0.065], [0.033, 0], [0, -0.06], [-0.033, 0]]));
    if (p.mouth > 0.5) {
      // a crooked seam, hooked up at one end
      const top = [[-0.34, -0.25], [-0.17, -0.31], [-0.04, -0.27], [0.11, -0.31], [0.27, -0.23], [0.4, -0.09]];
      const low2 = [[-0.34, -0.27], [-0.18, -0.44], [-0.03, -0.36], [0.1, -0.45], [0.26, -0.34], [0.4, -0.11]];
      for (let i = 0; i + 1 < top.length; i++) poly(eyes, f, [top[i], low2[i], low2[i + 1], top[i + 1]].map(([x, y]) => [x * s, y * s]));
    }
  }

  if (p.hands > 0.5) {
    for (const side of [-1, 1]) {
      const wob = 0.03 * Math.sin(t * 1.7 + side);
      const at = norm([side * 0.72, -0.34 + wob, 0.6]), palm = scale(at, 0.95);
      const n = norm([side * 0.3, 0, 1]), u = norm(cross([0, 1, 0], n)), v = cross(n, u);   // flat to the viewer
      const from = add(c, scale(sub(palm, c), 0.45));
      soot.limb(from, scale(at, 0.9), 0.085);
      const P = (a, d) => add(palm, add(scale(u, Math.cos(a) * d), scale(v, Math.sin(a) * d)));
      const nn = [n, n, n];
      for (let i = 0; i < 7; i++) palms.tri(palm, P(i * 0.898, 0.18), P((i + 1) * 0.898, 0.18), { normals: nn });
      for (const a of [0.55, 1.35, 2.15, 2.95]) {   // stubby fingers, spread on the glass
        const q = P(side > 0 ? a : Math.PI - a, 0.25);
        for (let i = 0; i < 5; i++) {
          const R = (k) => add(q, add(scale(u, Math.cos(k * 1.2566) * 0.07), scale(v, Math.sin(k * 1.2566) * 0.07)));
          palms.tri(q, R(i), R(i + 1), { normals: nn });
        }
      }
    }
  }

  if (state === "reading" || state === "turning_page") {
    const y = -0.68, z = 0.55, n = [[0, 0, 1], [0, 0, 1], [0, 0, 1]];
    const leaf = (x, lift, z2) => {
      const q = [[0, y - 0.13, z], [x, y - 0.06 + lift, z2], [x, y + 0.22 + lift, z2 - 0.08], [0, y + 0.14, z - 0.08]];
      paper.tri(q[0], q[1], q[2], { normals: n }); paper.tri(q[0], q[2], q[3], { normals: n });
    };
    leaf(-0.36, 0, z); leaf(0.36, 0, z);
    if (state === "turning_page") {
      const a = ((t * 0.45 + 0.3) % 1) * Math.PI;
      leaf(Math.cos(a) * 0.34, Math.sin(a) * 0.24, z + 0.06);
    }
  }
  return { soot, palms, eyes, pupils, paper };
}

export function mountHomunculus(canvas, opts = {}) {
  canvas.width = canvas.height = RES;
  canvas.style.imageRendering = "pixelated";
  const gl = canvas.getContext("webgl2", { antialias: false, premultipliedAlpha: true });
  if (!gl) return null;
  let state = POSES[opts.state] ? opts.state : "at_rest", reduced = !!opts.reduced;
  let pose = { ...POSES[state] }, res = null, timer = 0, lost = false;

  const build = () => {
    const program = new Program(gl, VS, FS, "homunculus");
    let seed = 7;
    const data = new Uint8Array(32 * 32 * 4).map((_, i) => (i % 4 === 3 ? 255 : (i % 4 ? 0 : (seed = (seed * 137 + 71) % 251))));
    const tex = texture(gl, 32, 32, { data, wrap: gl.REPEAT });
    const mesh = (builder, dynamic) => { const m = new Mesh(gl, dynamic, LAYOUT); if (builder) m.upload(builder.build()); return m; };
    const still = {};
    for (const [k, b] of Object.entries(stillParts())) still[k] = mesh(b);
    const live = {};
    for (const k of ["soot", "palms", "eyes", "pupils", "paper"]) live[k] = mesh(null, true);
    const viewProj = M4.mul(M4.persp(0.5, 1, 1, 30), M4.lookAt([0, 1.15, 7.1], [0, 0.02, 0], [0, 1, 0]));
    return { program, tex, still, live, viewProj };
  };

  const draw = () => {
    if (lost) return;
    const t = reduced ? 1.0 : performance.now() / 1000;
    const want = POSES[state];
    for (const k in want) pose[k] = reduced ? want[k] : pose[k] + (want[k] - pose[k]) * 0.35;
    const { program, tex, still, live, viewProj } = res;
    for (const [k, b] of Object.entries(liveParts(state, pose, t))) {
      live[k].count = 0;
      if (b.p.length) live[k].upload(b.build());
    }
    gl.viewport(0, 0, RES, RES);
    gl.clearColor(0, 0, 0, 0);
    gl.depthMask(true);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    program.use().tex({ u_tex: tex }, {});
    program.set({ u_viewProj: viewProj });
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    const put = (mesh, m, depth = true, write = true) => {
      program.set({ u_colour: m.colour, u_rimColour: m.rimColour || [0, 0, 0], u_alpha: m.alpha ?? 1,
        u_rimAlpha: m.rimAlpha || 0, u_flat: m.flat || 0, u_grain: m.grain || 0 });
      if (depth) gl.enable(gl.DEPTH_TEST); else gl.disable(gl.DEPTH_TEST);
      gl.depthMask(write);
      mesh.draw();
    };
    gl.enable(gl.CULL_FACE);
    gl.cullFace(gl.FRONT);
    put(still.glass, LAMPLIT, false, false);   // the far side of the flask, lamp-lit, so soot reads on any page
    gl.disable(gl.CULL_FACE);
    put(still.stand, IRON);
    put(live.soot, INK);
    put(live.eyes, EMBER, false);
    put(live.pupils, PUPIL, false);
    put(live.paper, PAPER);
    put(live.palms, PALM, false);
    gl.enable(gl.CULL_FACE);
    gl.cullFace(gl.BACK);
    put(still.glass, GLASS, false, false);
    gl.disable(gl.CULL_FACE);
    put(still.lip, { ...GLASS, alpha: 0.8 });
    put(still.cork, CORK);
    put(still.shine, SHINE, false, false);
  };

  const run = () => {
    clearInterval(timer);
    timer = 0;
    draw();
    if (!reduced) timer = setInterval(() => { if (!document.hidden) draw(); }, 1000 / FPS);
  };
  const onLost = (e) => { e.preventDefault(); lost = true; clearInterval(timer); };
  const onRestored = () => { lost = false; res = build(); run(); };
  canvas.addEventListener("webglcontextlost", onLost);
  canvas.addEventListener("webglcontextrestored", onRestored);
  res = build();
  run();

  return {
    state: () => state,
    setState(s) { if (POSES[s] && s !== state) { state = s; if (reduced) draw(); } },
    setReduced(b) { if (!!b !== reduced) { reduced = !!b; if (!lost) run(); } },
    dispose() {
      clearInterval(timer);
      canvas.removeEventListener("webglcontextlost", onLost);
      canvas.removeEventListener("webglcontextrestored", onRestored);
    },
  };
}
