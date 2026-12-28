// tree.js -- the soul's rise: the state machine, the pose, the alchemical circle on the plinth and the
// Tree of Life's spheres (scene.tree), with their picking. renderer.js owns one SoulTree and calls
// begin() at the top of a frame, drawCircle() in the world pass and drawTree() in the soul's layer.
//
//   idle -> rising -> open -> returning -> idle      (docs/visualizer/motion.md 11.2)
//
// The change runs on wall-clock time, so a paused or still soul can rise too. Under reduced motion the
// pose changes at once and the last picture fades out over the new one.

import { Mesh, M4, hexToLinear, scale, add } from "./gl.js";
import { armMesh, annulus, rays, strips, circleMeshes, radialMesh, icosphere } from "./geometry.js";

const RISE_S = 2.6, RETURN_S = 1.5, FADE_S = 0.6;
const LIFT = 0.42;                       // how far the soul rises, soul radii
const TREE_H = 2.4, TREE_BASE = -0.72, TREE_FRONT = 0.55;   // the tree's height, foot and distance before the soul
const CIRCLE_R = 1.42;
const HIT_PX = 22;                       // a sphere's smallest hit radius, CSS pixels (a 44 px target)
const PATH_PX = 5;
const CAM_EL = 19, CAM_FOV = 52, CAM_FILL = 0.93;       // the open view, and how much of the picture it fills
// what the open view must hold, facing the viewer: over Keter, the hands, the circle's front and sides
const HOLD = [[0, 1.98, TREE_FRONT], [1.32, 1.05, 0.1], [-1.32, 1.05, 0.1], [0, -1.27, 1.5], [1.46, -1.25, 0.2], [-1.46, -1.25, 0.2]];
export const TREE_LINES = 288;           // the open view's smallest internal height, so the glyphs can be read
// the planetary days, Sunday first (Date.getDay()): the armillary's glyph name of each
const DAY_PLANET = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"];
// the seven planets' glyphs as strokes (height 1, centred), the shapes the armillary carries, for a scene
// without a chart sphere
const GLYPHS = {
  Sun: [[[0,0],[0,0]],[[0,0.5],[-0.125,0.5],[-0.188,0.438],[-0.25,0.438],[-0.438,0.25],[-0.438,0.188],[-0.5,0.125],[-0.5,-0.125],[-0.438,-0.188],[-0.438,-0.25],[-0.25,-0.438],[-0.188,-0.438],[-0.125,-0.5],[0.125,-0.5],[0.188,-0.438],[0.25,-0.438],[0.438,-0.25],[0.438,-0.188],[0.5,-0.125],[0.5,0.125],[0.438,0.188],[0.438,0.25],[0.25,0.438],[0.188,0.438],[0.125,0.5],[0,0.5]]],
  Moon: [[[-0.375,-0.375],[-0.188,-0.188],[-0.188,-0.125],[-0.125,-0.062],[-0.125,0.062],[-0.188,0.125],[-0.188,0.188],[-0.375,0.375],[-0.25,0.5],[0,0.5],[0.062,0.438],[0.125,0.438],[0.312,0.25],[0.312,0.188],[0.375,0.125],[0.375,-0.125],[0.312,-0.188],[0.312,-0.25],[0.125,-0.438],[0.062,-0.438],[0,-0.5],[-0.25,-0.5],[-0.375,-0.375]]],
  Mars: [[[0.062,0.062],[0,0.062],[-0.062,0.125],[-0.312,0.125],[-0.5,-0.062],[-0.5,-0.312],[-0.312,-0.5],[-0.062,-0.5],[0.125,-0.312],[0.125,-0.062],[0.062,0],[0.062,0.062],[0.5,0.5],[0.5,0.188]],[[0.5,0.5],[0.188,0.5]]],
  Mercury: [[[0,-0.5],[0,-0.375],[-0.25,-0.375]],[[0,-0.375],[0.25,-0.375]],[[0,-0.375],[0,-0.125],[0.125,-0.125],[0.25,0],[0.25,0.25],[0.125,0.375],[0.25,0.5]],[[0.125,0.375],[-0.125,0.375],[-0.25,0.5]],[[-0.125,0.375],[-0.25,0.25],[-0.25,0],[-0.125,-0.125],[0,-0.125]]],
  Jupiter: [[[-0.312,0.375],[-0.25,0.375],[-0.125,0.25],[-0.125,0.125],[-0.188,0.062],[-0.188,0],[-0.25,-0.062],[-0.25,-0.125],[-0.312,-0.188],[-0.312,-0.25],[-0.375,-0.312],[-0.375,-0.375],[0.25,-0.375],[0.25,-0.5]],[[0.25,-0.375],[0.5,-0.375]],[[0.25,-0.375],[0.25,0.375],[0.375,0.5]]],
  Venus: [[[0,0],[-0.125,0],[-0.25,0.125],[-0.25,0.375],[-0.125,0.5],[0.125,0.5],[0.25,0.375],[0.25,0.125],[0.125,0],[0,0],[0,-0.25],[-0.25,-0.25]],[[0,-0.25],[0.25,-0.25]],[[0,-0.25],[0,-0.5]]],
  Saturn: [[[-0.375,0.375],[-0.125,0.375],[-0.125,0.5]],[[-0.125,0.375],[0.125,0.375]],[[-0.125,0.375],[-0.125,-0.125],[-0.125,-0.375]],[[-0.125,-0.125],[0.125,0.125],[0.25,0.125],[0.375,0],[0.375,-0.125],[0.25,-0.25],[0.25,-0.375],[0.375,-0.5]]],
};
// the glyph's name in style.circle.glyphs
const CIRCLE_GLYPH = { Sun: "sol", Moon: "luna", Mars: "mars", Mercury: "mercury", Jupiter: "jupiter", Venus: "venus", Saturn: "saturn" };
// the five looks: the disc's radius, its strength, how many rings stand round it, rays, and which of
// the circle's four colours it wears (nigredo, albedo, citrinitas, rubedo)
const LOOK = {
  dark: { r: 0, gain: 0, rings: 0, outline: 0.24, colour: 1 },
  kindled: { r: 0.06, gain: 1.1, rings: 0, outline: 0.95, colour: 3 },
  revealed: { r: 0.098, gain: 0.85, rings: 0, outline: 0, colour: 1 },
  whole: { r: 0.105, gain: 0.95, rings: 1, outline: 0, colour: 2 },
  deepened: { r: 0.118, gain: 1.1, rings: 2, rays: 1, outline: 0, colour: 2 },
};

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const clockMs = () => (typeof performance !== "undefined" ? performance.now() : Date.now());
const pad = (n) => String(n).padStart(2, "0");
const dayKey = (d) => d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());

export class SoulTree {
  constructor(gl, opts = {}) {
    this.gl = gl;
    this.reducedMotion = opts.reducedMotion !== undefined ? !!opts.reducedMotion
      : typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
    this.onState = null;                 // (state) => {}: told of every change
    this.anim = { from: 0, to: 0, start: 0, dur: 0 };
    this.state = "idle";
    this.held = null;                    // the camera's bearing, kept while the soul is up
    this.fadeAt = -Infinity;
    this.wantHold = false;
    this.nodes = [];
    this.arms = new Mesh(gl, true);
    this.ball = new Mesh(gl);
    this.ball.upload(radialMesh(2, new Float32Array(icosphere(2).dirs.length).fill(1)));
    this.mark = {};
    for (const [k, g] of Object.entries({ outline: annulus(0.82, 1, 20), ring1: annulus(1.3, 1.5, 24), ring2: annulus(1.72, 1.9, 24), rays: rays(2.0, 2.55, 8) })) {
      (this.mark[k] = new Mesh(gl)).upload(g);
    }
    this.paths = new Mesh(gl);
    this.circle = [];
  }

  // ---- the scene

  setScene(scene) {
    this.scene = scene;
    const tr = scene.tree || {};
    this.figure = tr.figure || null;
    const pos = (p) => [p[0] * TREE_H, TREE_BASE + p[1] * TREE_H, TREE_FRONT + (p[2] || 0) * TREE_H];
    this.nodes = (tr.spheres || []).map((s) => ({ id: s.id, state: LOOK[s.state] ? s.state : "dark", at: pos(s.position) }));
    const by = Object.fromEntries(this.nodes.map((n) => [n.id, n]));
    this.links = (tr.paths || []).filter((p) => by[p.joins[0]] && by[p.joins[1]]).map((p) => ({ id: p.joins.join("-"), a: by[p.joins[0]], b: by[p.joins[1]] }));
    const segs = [];
    for (const l of this.links) {
      const d = [l.b.at[0] - l.a.at[0], l.b.at[1] - l.a.at[1]], n = Math.hypot(d[0], d[1]) || 1, u = [d[0] / n, d[1] / n];
      const cut = (x) => Math.max(LOOK[x.state].r * (x.state === "whole" ? 1.5 : x.state === "deepened" ? 1.9 : 1.1), 0.09);
      segs.push([[l.a.at[0] + u[0] * cut(l.a), l.a.at[1] + u[1] * cut(l.a)], [l.b.at[0] - u[0] * cut(l.b), l.b.at[1] - u[1] * cut(l.b)], 0.024]);
    }
    this.paths.upload(strips(segs).build());
    const pal = ((scene.style || {}).circle || {}).palette || [];
    this.palette = [0, 1, 2, 3].map((i) => pal[i] || ["#0b0b0b", "#f4f4f0", "#e4b92b", "#9b111e"][i]);
    this.dayLaid = null;
  }

  // The circle for today: the seven planetary days with today in front, a day lit when a plant of the
  // garden (scene.garden.plants[].date) came in the last seven days, today among them.
  _layCircle(now) {
    const key = dayKey(now);
    if (this.dayLaid === key) return;
    this.dayLaid = key;
    const seen = new Set((((this.scene.garden || {}).plants) || []).map((p) => p.date));
    const glyphs = (((this.scene.armillary || {}).glyphs) || {}).objects || {};
    const metal = {};
    for (const g of ((this.scene.style || {}).circle || {}).glyphs || []) metal[g.glyph] = g.colour;
    const marks = [];
    for (let i = 0; i < 7; i++) {
      const day = (now.getDay() + i) % 7;
      const date = new Date(now.getFullYear(), now.getMonth(), now.getDate() - ((7 - i) % 7));
      marks.push({ planet: DAY_PLANET[day], today: i === 0, lit: seen.has(dayKey(date)), glyph: glyphs[DAY_PLANET[day]] || GLYPHS[DAY_PLANET[day]] });
    }
    this.marks = marks;
    for (const c of this.circle) c.mesh.dispose();
    const G = circleMeshes(marks), gl = this.gl, [nig, alb, cit, rub] = this.palette;
    const put = (g, colour, gain, cover, at, turn = 0) => { const mesh = new Mesh(gl); mesh.upload(g); this.circle.push({ mesh, colour, gain, cover, at, turn }); };
    this.circle = [];
    put(G.nigredo, nig, 1, 0.62, 0);
    put(G.albedo, alb, 1.1, 0.8, 0.12);
    put(G.citrinitas, cit, 1.3, 0.85, 0.28, -1.2);
    put(G.rubedo, rub, 2.6, 0.9, 0.4, 0.8);
    marks.forEach((m, i) => {
      const at = 0.35 + i * 0.05;
      put(G.glyphs[i], bright(metal[CIRCLE_GLYPH[m.planet]] || alb), m.today ? 1.6 : 1.15, 0.92, at);
      put(G.days[i], m.lit || m.today ? cit : alb, m.lit ? 1.7 : m.today ? 1.3 : 0.6, m.lit || m.today ? 0.95 : 0.6, at);
    });
  }

  // ---- the state machine

  _p() {
    const a = this.anim;
    return a.dur <= 0 ? a.to : lerp(a.from, a.to, clamp((clockMs() - a.start) / a.dur, 0, 1));
  }

  // "tree": rise and open; anything else: return to rest. immediate skips the movement.
  setMode(mode, immediate = false) {
    const to = mode === "tree" && this.nodes.length ? 1 : 0;
    if (this.anim.to === to && !(immediate && this._p() !== to)) return;
    const from = this._p(), jump = immediate || this.reducedMotion;
    if (this.reducedMotion && !immediate) { this.wantHold = true; }
    this.anim = { from, to, start: clockMs(), dur: jump ? 0 : (to ? RISE_S : RETURN_S) * 1000 * Math.abs(to - from) };
    this._settle();
  }

  get mode() { return this.anim.to ? "tree" : "rest"; }

  _settle() {
    const p = this._p(), s = p === this.anim.to ? (p ? "open" : "idle") : this.anim.to ? "rising" : "returning";
    if (s === "idle") this.held = null;
    if (s !== this.state) { this.state = s; if (this.onState) this.onState(s); }
  }

  moving() { return this.state === "rising" || this.state === "returning" || this.wantHold || clockMs() - this.fadeAt < FADE_S * 1000 + 100; }

  // One frame's pose. All parts 0 at rest .. 1 open, overlapping: the soul lifts, its arms go out, the
  // circle lights round it, then the spheres come forward.
  begin() {
    this._settle();
    const p = this._p();
    return (this.pose = { p, lift: LIFT * ease(0, 0.55, p), arms: ease(0.12, 0.68, p), circle: clamp((p - 0.3) / 0.6, 0, 1), spheres: clamp((p - 0.45) / 0.55, 0, 1), cam: ease(0, 0.75, p) });
  }

  // ---- the camera: the bearing it had when the soul was tapped, raised enough to see the circle, far
  // enough to hold the figure, the circle and the tree in what the canvas shows
  camera(az, W, H, cw, ch, cover) {
    if (this.held === null) this.held = az;
    const f = CAM_FOV * Math.PI / 180, el = CAM_EL * Math.PI / 180, th = Math.tan(f / 2);
    const seenH = cover ? Math.min(1, (W / H) / (cw / ch)) : 1, seenW = cover ? Math.min(1, (cw / ch) / (W / H)) : 1;
    const tv = th * seenH * CAM_FILL, tw = th * (W / H) * seenW * CAM_FILL;
    // the aim and the distance settle in a few steps
    let d = 5, y = 0.1;
    for (let i = 0; i < 12; i++) {
      const q = HOLD.map((p) => {
        const dy = p[1] - y, w = d - (p[2] * Math.cos(el) + dy * Math.sin(el));
        return [Math.abs(p[0]) / w / tw, (dy * Math.cos(el) - p[2] * Math.sin(el)) / w / tv];
      });
      const top = Math.max(...q.map((v) => v[1])), low = Math.min(...q.map((v) => v[1]));
      y += (top + low) * 0.5 * tv * d * 0.8;
      d *= lerp(1, Math.max((top - low) / 2, ...q.map((v) => v[0])), 0.8);
    }
    const at = [0, y, 0];
    return { at, fov: f, dist: d, eye: add(at, [Math.sin(this.held) * Math.cos(el) * d, Math.sin(el) * d, Math.cos(this.held) * Math.cos(el) * d]) };
  }

  // ---- drawing

  // the arms at this frame's pose, uploaded; returns their geometry for picking
  uploadArms(arm) { const g = armMesh(arm, this.pose.arms); this.arms.upload(g); return g; }

  // in the world pass, on the plinth's top. `world` is the PASS_WORLD program with its uniforms set
  drawCircle(world, floorTop, now, defaults, t) {
    const k = this.pose.circle, gl = this.gl;
    if (k <= 0) return;
    this._layCircle(now);
    gl.enable(gl.BLEND);
    gl.depthMask(false);
    gl.enable(gl.POLYGON_OFFSET_FILL);
    gl.polygonOffset(-8, -8);              // the plinth's corners snap to the coarse grid; the lines do not
    world.use().set({ u_snapPx: 1, u_mote: 1, u_mistCard: 0, u_alphaCut: 0 }).tex({}, defaults);
    const breath = 1 + 0.08 * Math.sin(t * 1.3);
    this.circle.forEach((c, i) => {
      const g = ease(c.at, c.at + 0.35, k);
      if (g <= 0) return;
      // each part turns and widens into its place
      const s = CIRCLE_R * lerp(0.72, 1, ease(c.at, c.at + 0.5, k));
      const flat = M4.mul(M4.trs([0, floorTop + 0.012 + i * 0.0006, 0], this.held || 0, s), M4.mul(M4.rotAxis([0, 1, 0], c.turn * (1 - ease(c.at, c.at + 0.6, k))), M4.rotAxis([1, 0, 0], -Math.PI / 2)));
      gl.blendColor(0, 0, 0, c.cover * g);
      gl.blendFuncSeparate(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA, gl.ZERO, gl.ONE);
      world.set({ u_model: flat, u_albedoTint: hexToLinear(c.colour, c.gain * (i ? breath : 1)) });
      c.mesh.draw();
    });
    world.set({ u_mote: 0 });
    gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
  }

  // in the soul's layer, over the figure. `soul` is the hologram program with `base` set
  drawTree(soul, base, P) {
    const k = this.pose.spheres, gl = this.gl;
    if (k <= 0) return;
    const model = this.model = M4.trs([0, 0, 0], this.held || 0, 1);
    soul.set({
      u_melt: 0, u_scatter: 0, u_jitterBurst: 0, u_waver: 0, u_tremorAmp: 0, u_snapPx: 1, u_objQuant: 0, u_floorY: -100, u_texMix: 0,
      u_screenDoor: Math.min(P.screen_door ?? 0, 0.12), u_dropoutRate: 0, u_scanDepth: Math.min(P.scan_depth ?? 0.3, 0.22), u_chromaPx: 0, u_flickerAmt: Math.min(P.flicker ?? 0.1, 0.05),
      u_additive: 0.25, u_fogNear: 100, u_fogFar: 200, "u_metalG.intensity": 0.15, u_rimTint: [0, 0, 0], u_keyColour: scale(base.u_keyColour, 0.3), u_rimColour: [0, 0, 0], u_accentColour: [0, 0, 0],
      u_selfColour: [1, 1, 1], u_fresnelPow: 1.5,
    });
    const flat = (mesh, m, colour, op) => {
      if (op <= 0.004) return;
      soul.set({ u_model: m, u_tint: colour, u_layerGain: op, u_selfLight: 1, u_opacityFace: 1, u_opacityRim: 1 });
      mesh.draw();
    };
    const tint = this.palette.map((c) => hexToLinear(bright(c)));
    // the paths all look alike, and the spheres all light together, each swelling into its place
    flat(this.paths, M4.mul(model, M4.ts([0, 0, TREE_FRONT - 0.02], 1)), tint[1], 0.32 * ease(0.3, 1, k));
    const g = ease(0, 0.8, k);
    this.nodes.forEach((n) => {
      const L = LOOK[n.state];
      const at = (s) => M4.mul(model, M4.ts(n.at, s * lerp(0.4, 1, g)));
      const c = L.colour === 3 ? add(scale(tint[3], 1.5), [0.35, 0.1, 0]) : tint[L.colour], white = n.state === "deepened" ? scale(add(c, [1.6, 1.6, 1.4]), 0.45) : c;
      if (L.outline) flat(this.mark.outline, at(0.1), c, L.outline * g);
      if (L.r) {
        gl.enable(gl.CULL_FACE);
        soul.set({ u_model: at(L.r), u_tint: white, u_layerGain: L.gain * g, u_selfLight: 0.85, u_opacityFace: 1, u_opacityRim: 0.7 });
        this.ball.draw();
        gl.disable(gl.CULL_FACE);
      }
      if (L.rings > 0) flat(this.mark.ring1, at(L.r), c, 0.9 * g);
      if (L.rings > 1) flat(this.mark.ring2, at(L.r), c, 0.75 * g);
      if (L.rays) flat(this.mark.rays, at(L.r), white, 0.9 * g);
    });
  }

  // ---- the cross-fade of reduced motion: the last picture, kept and faded out over the new pose

  keepPicture(T, makeTarget) {
    if (!this.wantHold) return;
    this.wantHold = false;
    if (!T) return;
    const gl = this.gl;
    if (this.hold) this.hold.dispose();
    this.hold = makeTarget(T.final.w, T.final.h);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, T.final.fb);
    gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.hold.fb);
    gl.blitFramebuffer(0, 0, T.final.w, T.final.h, 0, 0, T.final.w, T.final.h, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    this.fadeAt = clockMs();
  }

  drawPicture(copy, box, defaults) {
    if (!this.hold) return;
    const gl = this.gl, a = 1 - (clockMs() - this.fadeAt) / (FADE_S * 1000);
    if (a <= 0) { this.hold.dispose(); this.hold = null; return; }
    gl.viewport(...box);
    gl.enable(gl.BLEND);
    gl.blendColor(0, 0, 0, a);
    gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA);
    copy.use().set({ u_gain: 1 }).tex({ u_src: this.hold.tex[0] }, defaults);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.disable(gl.BLEND);
  }

  // ---- picking: the nearest sphere within a fingertip, "sefirah:<id>", or null. project maps a world
  // point to internal pixels; cssPx is how many internal pixels one CSS pixel covers
  sphereAt(project, px, py, cssPx) {
    if (!this.model || !this.pose || this.pose.spheres < 0.5) return null;
    let best = null, bd = Infinity;
    for (const n of this.nodes) {
      const q = project(M4.xform(this.model, n.at));
      const edge = project(M4.xform(this.model, [n.at[0], n.at[1] + 0.16, n.at[2]]));
      if (!q) continue;
      const d = Math.hypot(px - q[0], py - q[1]);
      if (d < bd && d <= Math.max(HIT_PX * cssPx, edge ? Math.hypot(edge[0] - q[0], edge[1] - q[1]) : 0)) { bd = d; best = n; }
    }
    return best ? "sefirah:" + best.id : null;
  }

  pathAt(project, px, py, cssPx, segDist) {
    if (!this.model || !this.pose || this.pose.spheres < 0.5) return null;
    let best = null, bd = PATH_PX * cssPx;
    for (const l of this.links) {
      const a = project(M4.xform(this.model, l.a.at)), b = project(M4.xform(this.model, l.b.at));
      if (!a || !b) continue;
      const d = segDist(px, py, a, b).dist;
      if (d < bd) { bd = d; best = l; }
    }
    return best ? "path:" + best.id : null;
  }
}

// a colour lifted to where it can be read as light on dark stone
function bright(hex) {
  const n = parseInt(String(hex).slice(1), 16), c = [(n >> 16) & 255, (n >> 8) & 255, n & 255], m = Math.max(...c, 1);
  const k = Math.max(1, 200 / m);
  return "#" + c.map((x) => Math.min(255, Math.round(x * k)).toString(16).padStart(2, "0")).join("");
}
