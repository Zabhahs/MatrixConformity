// renderer.js -- plays a scene.json (modules/visualizer/schema/scene.schema.json) with the
// visualizer's own shaders (modules/visualizer/shaders/*.glsl) in plain WebGL2. No libraries,
// no build step. Frame order follows atmosphere_post.glsl (style.md 7.6):
//
//   shadow map -> sky + world (PASS_WORLD) into the HDR scene buffer with depth -> PASS_FOG
//   -> soul (inner figure, body, ghost poses, halo, membrane), familiar, hidden layers
//   -> afterimage_pass (MRT, u_postFollows = 1) -> PASS_RAYS -> PASS_BRIGHT -> PASS_BLUR x levels
//   -> PASS_GRADE -> blit NEAREST at an integer scale -> native-resolution sheen layer.
//
// The scene gives every value at the subject's own emergence (clarity.emergence). The renderer can
// show any other point of the emergence scale: the stage table (style.stage_rows) is cross-faded at
// the new point and the difference is added to the scene's values, so the subject's own deltas
// travel with it. The struggle cycle (membrane, pushes, melt, shake-off, waver) is a function of the
// emergence point and time; see docs/visualizer/resolver.md, "Renderer".

import { Program, Target, Mesh, M4, FULLSCREEN_VS, withDefines, texture, hexToLinear, norm, cross, dot, sub, add, scale } from "./gl.js";
import {
  icosphere, levelForBudget, formShape, blobRadius, radialMesh, innerFigure, familiarMesh,
  terrainMesh, plinthMesh, mistCards, hashStr, rng, noise3, TriBuilder,
} from "./geometry.js";

export const STAGES = ["membrane", "struggle", "melt", "shake_off", "figure", "manifest"];
const METAL_ORDER = ["lead", "tin", "iron", "gold", "copper", "quicksilver", "silver"];
const GRAHAS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"];

const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (e0, e1, x) => { const t = clamp((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t); };
const bump = (x, a, m, b) => smooth(a, m, x) * (1 - smooth(m, b, x));
const isNum = (v) => typeof v === "number" && isFinite(v);

export function stageName(e) {
  return STAGES[clamp(Math.floor(e), 0, 5)];
}

function get(obj, path, def) {
  let o = obj;
  for (const k of path.split(".")) {
    if (o == null || typeof o !== "object" || !(k in o)) return def;
    o = o[k];
  }
  return o == null ? def : o;
}

const SKY_FS = `#version 300 es
precision highp float;
in vec2 v_uv;
out vec4 o_colour;
uniform mat4 u_invViewProj;
uniform vec3 u_cameraPos;
uniform vec3 u_zenith;
uniform vec3 u_horizon;
uniform float u_belowDim;
uniform float u_tint;
uniform vec3 u_bandN;
uniform vec3 u_bandU;
uniform vec3 u_bandW;
uniform float u_lon0;
uniform float u_bandHalf;
uniform float u_bandOpacity;
uniform float u_bandOn;
uniform sampler2D u_naks;
uniform float u_segs;
uniform float u_segFill;   // 1: each segment's fill weight is its texel alpha (sky.band.sign_opacity, Babylonian)
uniform vec4 u_arc;
uniform vec3 u_arcCol;
uniform vec4 u_gDir[9];
uniform vec4 u_gDisc[9];
uniform vec4 u_gGlow[9];
uniform int u_gCount;
uniform vec4 u_halo[3];
uniform vec3 u_haloCol[3];
uniform vec3 u_glowDir;
uniform vec3 u_glowCol;
uniform float u_glowSpread;
uniform float u_starP;
uniform float u_starSeed;
uniform float u_detail;
uniform float u_veil;
uniform float u_time;

float hash31(vec3 p) {
    p = fract(p * vec3(0.1031, 0.1030, 0.0973) + u_starSeed);
    p += dot(p, p.yxz + 33.33);
    return fract((p.x + p.y) * p.z);
}

void main() {
    vec4 wp = u_invViewProj * vec4(v_uv * 2.0 - 1.0, 1.0, 1.0);
    vec3 d = normalize(wp.xyz / wp.w - u_cameraPos);
    float up = d.y;
    vec3 c = mix(u_horizon, u_zenith, smoothstep(-0.05, 0.6, up));

    // stars: one candidate per cell of a 3D grid on the unit sphere
    vec3 g = d * 90.0;
    vec3 cell = floor(g);
    float h = hash31(cell);
    if (h < u_starP) {
        vec3 sp = cell + 0.2 + 0.6 * vec3(hash31(cell + 1.7), hash31(cell + 3.1), hash31(cell + 5.3));
        float dd = length(g - sp);
        float tw = 0.75 + 0.25 * sin(u_time * (1.0 + 4.0 * h / max(u_starP, 1e-4)) + h * 40.0);
        c += vec3(0.9, 0.92, 1.0) * smoothstep(0.32, 0.0, dd) * (0.4 + 1.6 * h / max(u_starP, 1e-4)) * tw * u_detail;
    }

    // the ecliptic band and its segments: 27 nakshatras (chart) or 12 Babylonian signs (babylonian)
    float eLat = asin(clamp(dot(d, u_bandN), -1.0, 1.0));
    float eLon = mod(u_lon0 + degrees(atan(dot(d, u_bandW), dot(d, u_bandU))), 360.0);
    if (u_bandOn > 0.5) {
        float inBand = smoothstep(u_bandHalf, u_bandHalf * 0.7, abs(eLat));
        float seg = eLon / (360.0 / u_segs);
        vec4 nt = texture(u_naks, vec2((floor(seg) + 0.5) / u_segs, 0.5));
        vec3 nc = nt.rgb;
        float edge = smoothstep(0.47, 0.5, abs(fract(seg) - 0.5));
        c += nc * inBand * mix(u_bandOpacity * 0.25, nt.a, u_segFill);
        c += nc * edge * inBand * u_bandOpacity * 1.5;
    }
    // a body whose sign is uncertain (the Moon on a date-only Babylonian reading): a soft smear
    // along the ecliptic over the arc it can occupy
    if (u_arc.w > 0.0) {
        float dl = mod(eLon - u_arc.x, 360.0);
        float along = smoothstep(0.0, 1.5, dl) * smoothstep(u_arc.y, u_arc.y - 1.5, dl);
        float across = exp(-pow((eLat - u_arc.z) / 0.035, 2.0));
        c += u_arcCol * along * across * u_arc.w;
    }

    // dasha halos
    for (int i = 0; i < 3; i++) {
        if (u_halo[i].w <= 0.0) continue;
        float a = acos(clamp(dot(d, normalize(u_halo[i].xyz)), -1.0, 1.0));
        c += u_haloCol[i] * exp(-pow(a / u_halo[i].w, 2.0)) * 0.6;
    }
    // eastern horizon glow
    float gl = max(dot(d, normalize(u_glowDir)), 0.0);
    c += u_glowCol * pow(gl, 90.0 / max(u_glowSpread, 1.0)) * smoothstep(-0.1, 0.05, up);

    // grahas: disc and glow
    for (int i = 0; i < 9; i++) {
        if (i >= u_gCount) break;
        float a = acos(clamp(dot(d, u_gDir[i].xyz), -1.0, 1.0));
        float disc = smoothstep(u_gDir[i].w, u_gDir[i].w * 0.7, a);
        c += u_gGlow[i].rgb * exp(-pow(a / max(u_gGlow[i].w, 1e-3), 2.0)) * 0.5;
        c = mix(c, u_gDisc[i].rgb, disc * u_gDisc[i].a);
    }

    if (up < 0.0) c *= mix(1.0, u_belowDim, smoothstep(0.0, -0.2, up));
    c *= 1.0 - 0.5 * u_veil;
    o_colour = vec4(c, 1.0);
}
`;

const DEPTH_VS = `#version 300 es
layout(location = 0) in vec3 a_position;
uniform mat4 u_lightViewProj;
uniform mat4 u_model;
void main() { gl_Position = u_lightViewProj * u_model * vec4(a_position, 1.0); }
`;
const DEPTH_FS = `#version 300 es
precision mediump float;
out vec4 o_colour;
void main() { o_colour = vec4(1.0); }
`;
const COPY_FS = `#version 300 es
precision highp float;
in vec2 v_uv;
out vec4 o_colour;
uniform sampler2D u_src;
uniform float u_gain;
void main() { o_colour = texture(u_src, v_uv) * u_gain; }
`;

export async function loadShaders(base) {
  const names = ["ps1_vertex", "hologram_fragment", "metal_sheen", "afterimage_pass", "atmosphere_post"];
  const out = {};
  await Promise.all(names.map(async (n) => {
    const r = await fetch(new URL(n + ".glsl", base));
    if (!r.ok) throw new Error("shader " + n + ": HTTP " + r.status);
    out[n] = await r.text();
  }));
  return out;
}

function rotX(a) {
  const m = M4.ident(), c = Math.cos(a), s = Math.sin(a);
  m[5] = c; m[6] = s; m[9] = -s; m[10] = c;
  return m;
}

export class SoulRenderer {
  constructor(canvas, shaders, opts = {}) {
    this.canvas = canvas;
    this.opts = opts;
    const gl = canvas.getContext("webgl2", { antialias: false, alpha: false, depth: true, preserveDrawingBuffer: !!opts.preserveDrawingBuffer });
    if (!gl) throw new Error("WebGL2 is not available");
    this.gl = gl;
    this.hdr = !!gl.getExtension("EXT_color_buffer_float");
    gl.getExtension("OES_texture_float_linear");
    this.time = 0;
    this.playing = false;
    this.emergence = null;      // null: the scene's own point
    this.frameNo = 0;
    this._buildPrograms(shaders);
    this._defaults();
    this.meshes = {
      body: new Mesh(gl, true), membrane: new Mesh(gl, true), inner: new Mesh(gl, true),
      familiar: new Mesh(gl, true), halo: new Mesh(gl), terrain: new Mesh(gl), plinth: new Mesh(gl), mist: new Mesh(gl),
    };
    this.targets = null;
    this.res = null;
  }

  _buildPrograms(src) {
    const gl = this.gl;
    const holoMetal = withDefines(src.hologram_fragment, ["STYLE_WITH_METAL 1"]).replace("// METAL_SHEEN_INCLUDE", src.metal_sheen);
    const post = (pass) => withDefines(src.atmosphere_post, [pass]);
    this.prog = {
      soul: new Program(gl, src.ps1_vertex, holoMetal, "soul (ps1_vertex + hologram_fragment + metal_sheen)"),
      world: new Program(gl, src.ps1_vertex, post("PASS_WORLD"), "world (PASS_WORLD)"),
      fog: new Program(gl, FULLSCREEN_VS, post("PASS_FOG"), "PASS_FOG"),
      rays: new Program(gl, FULLSCREEN_VS, post("PASS_RAYS"), "PASS_RAYS"),
      bright: new Program(gl, FULLSCREEN_VS, post("PASS_BRIGHT"), "PASS_BRIGHT"),
      blur: new Program(gl, FULLSCREEN_VS, post("PASS_BLUR"), "PASS_BLUR"),
      grade: new Program(gl, FULLSCREEN_VS, post("PASS_GRADE"), "PASS_GRADE"),
      after: new Program(gl, FULLSCREEN_VS, src.afterimage_pass, "afterimage_pass"),
      sky: new Program(gl, FULLSCREEN_VS, SKY_FS, "sky"),
      depth: new Program(gl, DEPTH_VS, DEPTH_FS, "shadow depth"),
      copy: new Program(gl, FULLSCREEN_VS, COPY_FS, "copy"),
    };
    this.emptyVao = gl.createVertexArray();
  }

  _defaults() {
    const gl = this.gl;
    const black = texture(gl, 1, 1, { data: new Uint8Array([0, 0, 0, 0]) });
    const shadow = texture(gl, 1, 1, { depth: true, compare: true, filter: gl.LINEAR });
    gl.bindTexture(gl.TEXTURE_2D, shadow);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, 1, 1, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, new Uint32Array([0xffffffff]));
    this.def = { black, shadow };
  }

  // ------------------------------------------------------------------ scene

  setScene(scene) {
    this.scene = scene;
    const gl = this.gl;
    const st = scene.style || {};
    this.seed = hashStr(String(scene.snapshot_id || "") + JSON.stringify(get(scene, "sky.stars.seed", 0)));

    // form shapes: one radial function per attempted form, and the primary
    const lib = get(scene, "form.library", {});
    const profile = get(scene, "form.vessel.profile", null);
    const attempts = (get(scene, "form.attempts", []) || []).filter((a) => a && a.id);
    const primary = get(scene, "form.primary", attempts[0] && attempts[0].id) || "blob";
    if (!attempts.some((a) => a.id === primary)) attempts.unshift({ id: primary, weight: 0.4 });
    this.forms = attempts.slice(0, 6).map((a) => ({ id: a.id, weight: a.weight || 0.1, fn: formShape(a.id, lib[a.id] || {}, profile) }));
    this.primary = primary;
    this.formCache = new Map();

    // textures
    this._soulTexture(Math.round(get(st, "texture_res", 64)) || 16);
    this._worldTextures();
    // band segments: the 27 nakshatras, or in the Babylonian sky the 12 signs, each filled with its sign
    // opacity as the fill weight (the Sun's and the Moon's signs stand out; Babylonian council,
    // docs/audit/babylonian-council/resolution.md 2.1), carried in the texel's alpha
    const bab = get(scene, "sky.mode", "") === "babylonian";
    const segCols = bab ? get(scene, "sky.band.sign_colour", []) || [] : get(scene, "sky.band.nakshatra_colour", []) || [];
    const segOp = bab ? get(scene, "sky.band.sign_opacity", []) || [] : [];
    this.bandSegs = bab ? 12 : 27;
    const data = new Uint8Array(this.bandSegs * 4);
    for (let i = 0; i < this.bandSegs; i++) {
      const hx = segCols[i] || "#404040";
      const n = parseInt(hx.slice(1), 16);
      const a = bab ? Math.round(255 * clamp(isNum(segOp[i]) ? segOp[i] : 0.08, 0, 1)) : 255;
      data.set([(n >> 16) & 255, (n >> 8) & 255, n & 255, a], i * 4);
    }
    if (this.naksTex) gl.deleteTexture(this.naksTex);
    this.naksTex = texture(gl, this.bandSegs, 1, { data });

    // world
    const pl = get(st, "world_plinth", {});
    this.floorTop = isNum(pl.top_y) ? pl.top_y : -1.25;
    const ground = this.floorTop - (pl.height || 0.35);
    this.ground = ground;
    this.meshes.plinth.upload(plinthMesh(pl.sides || 8, pl.radius || 1.6, pl.height || 0.35, this.floorTop));
    this.meshes.terrain.upload(terrainMesh(get(st, "world_terrain_grid", 40) * 2, clamp(get(st, "world_draw_distance", 70) * 2.2, 60, 180),
      get(st, "world_hill_height", 5), get(st, "world_clearing_radius", 4), ground, this.seed % 97));
    this.meshes.mist.upload(mistCards(get(st, "weather_mist_cards", 6), this.seed, ground));
    this._sky();
    this._metals();
  }

  _soulTexture(size) {
    const gl = this.gl;
    size = clamp(size, 4, 256);
    if (this.soulTexSize === size) return;
    this.soulTexSize = size;
    const pal = (get(this.scene, "style.palette", []) || []).filter((x) => typeof x === "string");
    const cols = (pal.length ? pal : ["#ffffff", "#c0c0c0"]).map((h) => {
      const n = parseInt(h.slice(1), 16);
      return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
    });
    const data = new Uint8Array(size * size * 4);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const v = 0.5 + 0.5 * noise3(x * 6 / size, y * 6 / size, 1.3) + 0.25 * noise3(x * 19 / size, y * 19 / size, 4.1);
      const c = cols[clamp(Math.floor(v * cols.length), 0, cols.length - 1)];
      data.set([c[0], c[1], c[2], 255], (y * size + x) * 4);
    }
    if (this.soulTex) gl.deleteTexture(this.soulTex);
    this.soulTex = texture(gl, size, size, { data, wrap: gl.REPEAT });
  }

  _worldTextures() {
    const gl = this.gl;
    if (this.worldTex) return;
    const n = 32, data = new Uint8Array(n * n * 4), mist = new Uint8Array(n * n * 4);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const v = 0.55 + 0.3 * noise3(x * 0.4, y * 0.4, 2) + 0.15 * noise3(x * 1.3, y * 1.3, 9);
      const q = Math.floor(clamp(v, 0, 1) * 8) / 8;
      data.set([q * 230, q * 230, q * 225, 255], (y * n + x) * 4);
      const dx = (x + 0.5) / n - 0.5, dy = (y + 0.5) / n - 0.5;
      const a = clamp(1 - Math.hypot(dx * 1.6, dy * 2.2) * 2, 0, 1) * (0.6 + 0.4 * noise3(x * 0.3, y * 0.3, 5));
      mist.set([255, 255, 255, Math.floor(a * 255)], (y * n + x) * 4);
    }
    this.worldTex = texture(gl, n, n, { data, wrap: gl.REPEAT });
    this.mistTex = texture(gl, n, n, { data: mist, filter: gl.LINEAR, wrap: gl.REPEAT });
  }

  _sky() {
    const sc = this.scene;
    const sky = sc.sky || {};
    const gU = { u_gDir: [], u_gDisc: [], u_gGlow: [] };
    const known = [];
    let arc = [0, 0, 0, 0], arcCol = [0, 0, 0];
    // the chart's 9 grahas or the Babylonian sky's 7 bodies (the same names, no nodes); padded to 9
    for (const g of GRAHAS) {
      const e = get(sky, "graha." + g, null);
      if (!e || !Array.isArray(e.position)) continue;
      const d = norm(e.position);
      if (isNum(e.lon)) known.push({ d, lon: e.lon, beta: e.beta || 0 });
      const size = ((e.size_deg || 2) * Math.PI) / 180;
      const disc = hexToLinear(e.disc_colour || "#ffffff", 1.4 * (e.brightness ?? 0.5) + 0.2);
      const glow = hexToLinear(e.glow_colour || e.disc_colour || "#ffffff", e.brightness ?? 0.5);
      const ua = e.uncertain && e.uncertain_arc;
      if (ua && isNum(ua.start_lon) && isNum(ua.end_lon)) {
        arc = [ua.start_lon, (((ua.end_lon - ua.start_lon) % 360) + 360) % 360, ((e.beta || 0) * Math.PI) / 180, 0.35];
        arcCol = hexToLinear(e.glow_colour || e.disc_colour || "#ffffff", e.brightness ?? 0.5);
      }
      gU.u_gDir.push(d[0], d[1], d[2], size * 0.5);
      gU.u_gDisc.push(disc[0], disc[1], disc[2], e.node_style === "occulting_ring" ? 0.6 : e.uncertain ? 0.55 : 1);
      gU.u_gGlow.push(glow[0], glow[1], glow[2], ((e.glow_radius_deg || 3) * Math.PI) / 180);
    }
    const count = gU.u_gDir.length / 4;
    while (gU.u_gDir.length < 36) { gU.u_gDir.push(0, 1, 0, 0); gU.u_gDisc.push(0, 0, 0, 0); gU.u_gGlow.push(0, 0, 0, 0.01); }

    // ecliptic basis from the frame pole and a placed graha
    const N = Array.isArray(get(sky, "frame.N", null)) ? norm(sky.frame.N) : [0, 1, 0];
    let U = [1, 0, 0], W = [0, 0, 1], lon0 = 0;
    const ref = known.find((k) => Math.abs(k.beta) < 1);
    if (ref) {
      U = norm(sub(ref.d, scale(N, dot(ref.d, N))));
      W = cross(N, U);
      lon0 = ref.lon;
      const other = known.find((k) => k !== ref && Math.abs(k.beta) < 1);
      if (other) {
        const dl = ((other.lon - ref.lon) * Math.PI) / 180;
        const a = add(scale(U, Math.cos(dl)), scale(W, Math.sin(dl)));
        const b = add(scale(U, Math.cos(dl)), scale(W, -Math.sin(dl)));
        if (dot(b, other.d) > dot(a, other.d)) W = scale(W, -1);
      }
    } else {
      U = norm(cross(N, Math.abs(N[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]));
      W = cross(N, U);
    }
    const halos = [], haloCol = [];
    for (const k of ["md_halo", "ad_halo", "pd_halo"]) {
      const h = get(sky, "dasha." + k, null);
      if (h && h.visible && Array.isArray(h.dir)) {
        const d = norm(h.dir);
        halos.push(d[0], d[1], d[2], ((h.radius_deg || 20) * Math.PI) / 180);
        haloCol.push(...hexToLinear(h.colour, h.intensity ?? 0.3));
      } else { halos.push(0, 1, 0, 0); haloCol.push(0, 0, 0); }
    }
    const bg = sky.background || {};
    const hg = sky.horizon_glow || {};
    const starCount = get(sky, "stars.count", 2000);
    const neutral = sky.mode === "neutral" || get(sky, "band.hidden", false);
    this.skyU = {
      ...gU, u_gCount: count,
      u_zenith: hexToLinear(bg.zenith_colour || "#0d111f", 1.2),
      u_horizon: hexToLinear(bg.horizon_colour || "#191f32", 1.4),
      u_belowDim: sky.below_horizon_dim ?? 0.35,
      u_bandN: N, u_bandU: U, u_bandW: W, u_lon0: lon0,
      u_bandHalf: ((get(sky, "band.halfwidth_deg", 8) || 8) * Math.PI) / 180,
      u_bandOpacity: get(sky, "band.boundary_opacity", 0.15), u_bandOn: neutral ? 0 : 1,
      u_segs: this.bandSegs || 27, u_segFill: get(this.scene, "sky.mode", "") === "babylonian" ? 1 : 0,
      u_arc: arc, u_arcCol: arcCol,
      u_halo: halos, u_haloCol: haloCol,
      u_glowDir: Array.isArray(get(this.scene, "style.fog_glow.dir", null)) ? this.scene.style.fog_glow.dir : [0, 0, -1],
      u_glowCol: hexToLinear(hg.colour || "#8fb9b5", hg.intensity ?? 0.5),
      u_glowSpread: hg.spread_deg || 28,
      u_starP: clamp(starCount / 100000, 0.002, 0.2),
      u_starSeed: ((get(sky, "stars.seed", 7) % 1000) / 1000),
      u_veil: get(sky, "saturn.veil", 0),
    };
  }

  _metals() {
    const m = this.scene.metal || {};
    const order = Array.isArray(m.order) && m.order.length === 7 ? m.order : METAL_ORDER;
    const u = {};
    const tempo = get(this.scene, "motion.tempo_mult", 1);
    order.forEach((name, i) => {
      const p = `u_metals[${i}].`;
      const rough = get(m, "roughness." + name, [0.3, 0.7]);
      const tc = get(m, "tarnish_colour." + name, [[0.3, 0.3, 0.3], [0.1, 0.1, 0.1]]);
      u[p + "f0"] = get(m, "f0." + name, [0.9, 0.9, 0.9]);
      u[p + "f82"] = get(m, "f82." + name, [1, 1, 1]);
      u[p + "rough"] = rough[0];
      u[p + "roughT"] = rough[1];
      u[p + "aniso"] = get(m, "anisotropy." + name, 0);
      u[p + "anisoAngle"] = get(m, "aniso_angle." + name, 0);
      u[p + "tarnishA"] = tc[0];
      u[p + "tarnishB"] = tc[1];
      u[p + "tarnish"] = get(m, "tarnish." + name, 0);
      u[p + "weight"] = get(m, "weight." + name, 1 / 7);
    });
    const g = "u_metalG.";
    Object.assign(u, {
      [g + "intensity"]: m.intensity ?? 1, [g + "rimPower"]: m.rim_power ?? 3, [g + "rimFloor"]: m.rim_floor ?? 0.08,
      [g + "edgeGain"]: m.edge_gain ?? 1.5, [g + "envGain"]: m.env_gain ?? 0.6, [g + "coverage"]: m.coverage ?? 0.85,
      [g + "bandMix"]: m.band_mix ?? 0.35, [g + "bandSoft"]: m.band_soft ?? 0.03, [g + "cellScale"]: m.cell_scale ?? 3,
      [g + "cellBlend"]: m.cell_blend ?? 0.12, [g + "drift"]: (m.drift ?? 0.02) * tempo,
      [g + "clarity"]: m.clarity_input ?? get(this.scene, "clarity.sheen_sharpness", 0.5),
      [g + "smoke"]: m.smoke ?? 0, [g + "fleck"]: m.fleck ?? 0, [g + "fleckScale"]: m.fleck_scale ?? 60,
    });
    this.metalU = u;
  }

  // style.* at emergence point e: the scene's values moved by the stage table's change from the
  // scene's own point to e.
  style(e) {
    const st = this.scene.style || {};
    const rows = Array.isArray(st.stage_rows) ? st.stage_rows : null;
    const e0 = get(this.scene, "clarity.emergence", e);
    if (!rows || rows.length < 2 || Math.abs(e - e0) < 1e-6) return st;
    const at = (x, k) => {
      const i = clamp(Math.floor(x), 0, rows.length - 1), j = Math.min(i + 1, rows.length - 1);
      const f = clamp(x - i, 0, 1), a = rows[i][k], b = rows[j][k];
      if (isNum(a) && isNum(b)) return lerp(a, b, f);
      if (Array.isArray(a) && Array.isArray(b)) return a.map((v, n) => lerp(v, b[n], f));
      return undefined;
    };
    const out = Object.assign({}, st);
    for (const k of Object.keys(rows[0])) {
      if (k === "index") continue;
      const now = at(e, k), own = at(e0, k), v = st[k];
      if (now === undefined || own === undefined) continue;
      if (isNum(v)) out[k] = Math.max(0, v + now - own);
      else if (Array.isArray(v) && Array.isArray(now)) out[k] = v.map((x, n) => Math.max(1, Math.round(x + now[n] - own[n])));
      else out[k] = now;
    }
    return out;
  }

  // ------------------------------------------------------------------ targets

  _ensureTargets(res) {
    const key = res[0] + "x" + res[1];
    if (this.targets && this.res === key) return;
    if (this.targets) this._disposeTargets();
    const gl = this.gl;
    const [w, h] = res;
    const hdr = this.hdr;
    const T = {};
    T.scene = new Target(gl, w, h, { colour: 1, hdr, depth: "texture" });
    T.fog = new Target(gl, w, h, { colour: 1, hdr });
    const layer = () => {
      const t = new Target(gl, w, h, { colour: 1 });
      gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, T.scene.depth, 0);
      return t;
    };
    T.figure = layer();
    T.familiar = layer();
    T.hidden = layer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    // afterimage ping-pong: each side writes history, familiar history and composite
    const mk = () => [texture(gl, w, h, { hdr }), texture(gl, w, h, { hdr }), texture(gl, w, h, { hdr, filter: gl.LINEAR })];
    T.ping = [mk(), mk()];
    T.afterFb = T.ping.map((texs) => {
      const fb = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      texs.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0));
      gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1, gl.COLOR_ATTACHMENT2]);
      const s = gl.checkFramebufferStatus(gl.FRAMEBUFFER);
      if (s !== gl.FRAMEBUFFER_COMPLETE) throw new Error("afterimage framebuffer incomplete: 0x" + s.toString(16));
      return fb;
    });
    for (const fb of T.afterFb) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      gl.clearColor(0, 0, 0, 1);
      gl.clear(gl.COLOR_BUFFER_BIT);
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const hw = Math.max(1, w >> 1), hh = Math.max(1, h >> 1);
    T.rays = new Target(gl, hw, hh, { hdr, filter: gl.LINEAR });
    T.bloom = new Target(gl, hw, hh, { hdr, filter: gl.LINEAR });
    T.levels = [];
    let lw = hw, lh = hh;
    for (let i = 0; i < 4; i++) {
      T.levels.push([new Target(gl, lw, lh, { hdr, filter: gl.LINEAR }), new Target(gl, lw, lh, { hdr, filter: gl.LINEAR })]);
      lw = Math.max(1, lw >> 1); lh = Math.max(1, lh >> 1);
    }
    T.final = new Target(gl, w, h, { colour: 1 });
    this.targets = T;
    this.res = key;
    this.pp = 0;
  }

  _ensureShadow(size) {
    const gl = this.gl;
    size = clamp(Math.round(size) || 256, 64, 2048);
    if (this.shadow && this.shadow.w === size) return;
    if (this.shadow) this.shadow.dispose();
    const t = new Target(gl, size, size, { colour: 0, depth: "texture" });
    gl.bindTexture(gl.TEXTURE_2D, t.depth);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    this.shadow = t;
  }

  _disposeTargets() {
    const gl = this.gl, T = this.targets;
    for (const k of ["scene", "fog", "figure", "familiar", "hidden", "rays", "bloom", "final"]) T[k].dispose();
    T.levels.flat().forEach((t) => t.dispose());
    T.ping.flat().forEach((t) => gl.deleteTexture(t));
    T.afterFb.forEach((f) => gl.deleteFramebuffer(f));
    this.targets = null;
  }

  // ------------------------------------------------------------------ the struggle cycle

  // Everything that moves with the emergence point e and time t.
  struggle(e, t, P) {
    const sc = this.scene;
    const sg = get(sc, "clarity.struggle", {});
    const out = {};
    out.membraneW = 1 - smooth(1.7, 2.7, e);
    out.round = 1 - smooth(0.4, 1.9, e);
    out.shapeT = smooth(0.9, 2.3, e);
    out.bodyW = smooth(0.8, 2.0, e);
    out.innerW = smooth(0.15, 0.7, e) * (1 - smooth(2.0, 2.9, e));
    const pushAmp = smooth(0.35, 1.1, e) * (1 - smooth(2.0, 2.7, e));
    out.tear = smooth(1.55, 2.2, e) * (1 - smooth(2.6, 3.1, e));
    const meltPulse = 0.9 + 0.1 * Math.sin(t * 0.7);
    out.melt = 0.6 * bump(e, 1.95, 2.55, 3.25) * meltPulse;     // melts about halfway down the body
    const shake = bump(e, 2.85, 3.4, 4.05);
    const shakeS = Math.max(0.15, get(sc, "clarity.manner.shake_s", 0.3));
    const burst = Math.pow(Math.max(0, Math.sin((t / (shakeS * 3)) * Math.PI)), 6);
    out.scatter = shake * (0.12 + 0.25 * burst) * (P.shake_scatter > 0 ? 1 + P.shake_scatter : 1);
    out.jitter = shake * (0.01 + 0.05 * burst) * (P.shake_jitter_mult || 1) + (P.shake_jitter || 0) * (1 - shake) * 0.3;
    out.waver = smooth(4.2, 5.0, e) * Math.max(P.waver || 0, 0.02);

    // pushes from inside: up to four sites from the body plan, rise / hold / sink
    const parts = (get(sc, "clarity.body_plan", []) || []).filter((p) => Array.isArray(p.dir));
    const rate = Math.max(0.2, sg.push_rate || 1.0);
    const force = sg.push_force_mean || 0.6;
    const rise = sg.push_rise_s || 0.25, hold = sg.push_hold_s || 0.5, sink = sg.push_sink_s || 0.6;
    const pushes = [];
    let best = null;
    for (let i = 0; i < 4; i++) {
      const period = (1 / rate) * (1.6 + 0.45 * i);
      const ph = t + i * 0.77 * period;
      const cyc = Math.floor(ph / period);
      const local = ph - cyc * period;
      const R = rng(hashStr("push" + i + ":" + cyc) ^ this.seed);
      let dir;
      if (parts.length) {
        let tot = 0;
        for (const p of parts) tot += (p.push_affinity ?? 0.3) + 0.05;
        let r = R() * tot;
        let pick = parts[0];
        for (const p of parts) { r -= (p.push_affinity ?? 0.3) + 0.05; if (r <= 0) { pick = p; break; } }
        dir = norm(add(pick.dir, [R() * 0.6 - 0.3, R() * 0.4 - 0.2, 0.35 + R() * 0.4]));
      } else dir = norm([R() * 2 - 1, R() * 1.2 - 0.4, 0.4 + R()]);
      let env = 0;
      if (local < rise) env = local / rise;
      else if (local < rise + hold) env = 1;
      else if (local < rise + hold + sink) env = 1 - (local - rise - hold) / sink;
      env = env * env * (3 - 2 * env);
      const w = pushAmp * env * (0.18 + 0.22 * force) * (i < 2 ? 1 : 0.6);
      pushes.push(dir[0], dir[1], dir[2], w);
      if (!best || w > best.w) best = { dir, w, env };
    }
    out.pushes = pushes;
    out.punch = best;
    return out;
  }

  _bodyRadii(level, e, t) {
    const { dirs } = icosphere(level);
    const key = level;
    if (!this.formCache.has(key)) {
      this.formCache.set(key, this.forms.map((f) => Float32Array.from(dirs.map((d) => f.fn(d)))));
    }
    const shapes = this.formCache.get(key);
    // attempts: before the figure settles the soul tries its forms in turn; then the primary holds
    const settle = smooth(3.6, 4.6, e);
    const n = this.forms.length;
    const cyc = t * 0.18;
    const i0 = ((Math.floor(cyc) % n) + n) % n, i1 = (i0 + 1) % n;
    const f = smooth(0.6, 1.0, cyc - Math.floor(cyc));
    const shapeT = smooth(0.9, 2.3, e);
    const radii = new Float32Array(dirs.length);
    for (let k = 0; k < dirs.length; k++) {
      const tries = lerp(shapes[i0][k], shapes[i1][k], f);
      const form = lerp(tries, shapes[0][k], settle);
      radii[k] = lerp(blobRadius(dirs[k], t, this.seed), form, shapeT);
    }
    return radii;
  }

  // ------------------------------------------------------------------ frame

  render(t, dt = 1 / 30) {
    const gl = this.gl, sc = this.scene;
    if (!sc) return;
    const e = this.emergence ?? get(sc, "clarity.emergence", 2.5);
    const P = this.style(e);
    const motion = sc.motion || {};
    const tempo = motion.tempo_mult || 1;
    const tt = t * tempo;
    const res = Array.isArray(P.internal_res) ? P.internal_res.map((x) => Math.max(32, Math.round(x))) : [480, 270];
    this._ensureTargets(res);
    this._ensureShadow(P.shadow_res);
    this._soulTexture(Math.round(P.texture_res) || 4);
    const T = this.targets;
    const [W, H] = res;
    const S = this.struggle(e, tt, P);

    // ---- camera
    const angles = Array.isArray(P.cam_angles) && P.cam_angles.length ? P.cam_angles : ["regard"];
    const cut = P.cam_cut_interval_s > 0 ? Math.floor(t / P.cam_cut_interval_s) : 0;
    const angle = angles[cut % angles.length];
    const blackout = P.cam_cut_interval_s > 0 && cut > 0 && (t % P.cam_cut_interval_s) < dt * (P.cut_blackout_frames || 1) ? 1 : 0;
    const A = { regard: [0, 6, 1], icon: [0, -6, 0.92], witness: [32, 12, 1.2], profile: [78, 4, 1], over: [18, 30, 1.1] }[angle] || [0, 6, 1];
    const dist = (P.cam_distance || 4.5) * A[2];
    const az = ((A[0] + Math.sin(t * 0.05) * 20 * Math.min(1, (P.cam_drift_deg_s || 1) / 2)) * Math.PI) / 180;
    const el = (A[1] * Math.PI) / 180;
    const eye = [Math.sin(az) * Math.cos(el) * dist, 0.1 + Math.sin(el) * dist, Math.cos(az) * Math.cos(el) * dist];
    const at = [0, -0.05, 0];
    const view = M4.lookAt(eye, at, [0, 1, 0]);
    const proj = M4.persp(((P.cam_fov_deg || 50) * Math.PI) / 180, W / H, 0.05, 200);
    const vp = M4.mul(proj, view);
    const invVP = M4.invert(vp);

    // ---- lights
    const L = get(sc, "sky.light", {});
    const keyDir = norm(get(L, "key.dir", [0.3, 0.6, 0.7]));
    const keyCol = hexToLinear(get(L, "key.colour", "#ffffff"), get(L, "key.intensity", 0.6) * 1.6);
    const rimCol = hexToLinear(get(L, "rim.colour", "#8fb9b5"), get(L, "rim.intensity", 0.4) * 1.6);
    const accDir = norm(get(L, "accent.dir", [-0.5, 0.3, -0.5]));
    const accCol = hexToLinear(get(L, "accent.colour", "#6b6f80"), get(L, "accent.intensity", 0.3) * 1.6);
    const sunCol = hexToLinear(P.atmo_sun_colour || "#ffc98c", P.atmo_sun_intensity ?? 1.5);
    const halo = hexToLinear(P.halo_colour || "#e0c36c");
    const selfLight = P.selflight ?? 0.4;

    // ---- 1. shadow map from the key light
    const lightView = M4.lookAt(scale(keyDir, 25), [0, 0, 0], Math.abs(keyDir[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0]);
    const lightVP = M4.mul(M4.ortho(-14, 14, -14, 14, 1, 60), lightView);

    // body geometry for this frame
    const level = clamp(levelForBudget(P.poly_budget || 0) + 1, 2, clamp(get(sc, "clarity.geometry_lod", 4), 2, 4));
    const radii = this._bodyRadii(level, e, tt);
    this.bodyG = radialMesh(level, radii, this.bodyG);
    this.meshes.body.upload(this.bodyG);
    const mLevel = clamp(levelForBudget(P.membrane_budget || 160), 1, 3);
    const mDirs = icosphere(mLevel).dirs;
    this.membraneG = radialMesh(mLevel, Float32Array.from(mDirs.map((d) => blobRadius(d, tt * 0.8, this.seed) * 1.04)), this.membraneG);
    this.meshes.membrane.upload(this.membraneG);
    const punch = S.punch || { dir: [0, 0, 1], env: 0 };
    this.meshes.inner.upload(innerFigure(punch.dir, punch.env, tt));

    // breathing and sway
    const breath = 1 + (motion.breath_amp || 0.006) * Math.sin((tt / (motion.breath_period_s || 3.5)) * Math.PI * 2);
    const sway = (motion.heading || 0) * 0.15 + Math.sin(tt * 0.31) * 0.06 * (motion.undulation || 0.3);
    const bodyModel = M4.trs([0, 0, 0], sway, breath);

    this.shadow.bind();
    gl.clearDepth(1);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.disable(gl.BLEND);
    gl.disable(gl.CULL_FACE);
    this.prog.depth.use().set({ u_lightViewProj: lightVP, u_model: M4.ident() });
    this.meshes.plinth.draw();
    this.prog.depth.set({ u_model: bodyModel });
    if (S.bodyW > 0.2) this.meshes.body.draw();

    // ---- 2. sky + world into the HDR scene buffer
    const voidC = hexToLinear(P.void_colour || "#07060c");
    T.scene.bind([voidC[0], voidC[1], voidC[2], 1]);
    gl.disable(gl.DEPTH_TEST);
    gl.depthMask(false);
    gl.bindVertexArray(this.emptyVao);
    this.prog.sky.use().set({ ...this.skyU, u_invViewProj: invVP, u_cameraPos: eye, u_time: t, u_detail: get(sc, "clarity.sky_detail", 0.7) })
      .tex({ u_naks: this.naksTex }, this.def);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(true);
    gl.depthFunc(gl.LESS);
    const ambSky = hexToLinear(P.atmo_ambient_sky || "#7fa3b3", 0.55);
    const ambGround = hexToLinear(P.atmo_ambient_ground || "#1f211a", 0.6);
    const worldBase = {
      u_view: view, u_proj: proj, u_cameraPos: eye, u_internalRes: res, u_snapPx: P.snap_px ?? 1,
      u_objQuant: 0, u_lightSteps: 0, u_fogNear: 1000, u_fogFar: 2000, u_selfLight: 0, u_selfColour: [0, 0, 0],
      u_keyDir: keyDir, u_keyColour: [0, 0, 0], u_rimColour: [0, 0, 0], u_accentDir: accDir, u_accentColour: [0, 0, 0],
      u_ambient: [0, 0, 0], u_time: t, u_push: new Float32Array(16), u_floorY: -100,
      u_affine: P.world_affine ?? 0.7, u_lightViewProj: lightVP, u_shadowSoft: P.shadow_softness ?? 2,
      u_shadowBias: P.shadow_bias ?? 0.003, u_sunDir: keyDir, u_sunColour: scale(sunCol, P.shadow_strength ?? 0.8),
      u_skyZenith: ambSky, u_skyGround: ambGround, u_figurePos: [0, 0, 0],
      u_figureLight: scale(halo, selfLight * 2.0), u_figureLightRadius: P.world_figure_light_radius ?? 2.5,
      u_mistScroll: P.weather_wind || [0.3, 0], u_emissive: 0, u_alphaCut: 0.5, u_mistCard: 0,
    };
    const W0 = this.prog.world.use().set(worldBase);
    W0.set({ u_rimColour: scale(rimCol, 0.5) });
    W0.set({ u_model: M4.ident(), u_albedoTint: [0.36, 0.42, 0.3] }).tex({ u_tex: this.worldTex, u_shadowMap: this.shadow.depth }, this.def);
    this.meshes.terrain.draw();
    W0.set({ u_albedoTint: [0.62, 0.6, 0.58] });
    this.meshes.plinth.draw();
    // mist cards: premultiplied, no depth write
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.depthMask(false);
    W0.set({ u_mistCard: 1, u_alphaCut: 0.0, u_albedoTint: [clamp((P.weather_mist ?? 0.3) * 1.5, 0, 1), 1, 1] })
      .tex({ u_tex: this.mistTex, u_shadowMap: this.shadow.depth }, this.def);
    this.meshes.mist.draw();
    gl.depthMask(true);
    gl.disable(gl.BLEND);

    // ---- 3. PASS_FOG
    T.fog.bind();
    gl.disable(gl.DEPTH_TEST);
    gl.bindVertexArray(this.emptyVao);
    const fogGlow = P.fog_glow || {};
    this.prog.fog.use().set({
      u_invViewProj: invVP, u_cameraPos: eye, u_fogDensity: P.atmo_fog_density ?? 0.05,
      u_fogFalloff: P.atmo_fog_height_falloff ?? 0.3, u_fogBaseY: P.atmo_fog_base_y ?? this.ground,
      u_fogNear: hexToLinear(P.atmo_fog_near_colour || "#5f7f7a"), u_fogMid: hexToLinear(P.atmo_fog_mid_colour || "#698294"),
      u_fogFar: hexToLinear(P.atmo_fog_far_colour || "#c8d6d8"), u_fogMidDist: P.atmo_fog_mid_dist ?? 12,
      u_fogFarDist: P.atmo_fog_far_dist ?? 45, u_skyDist: P.world_draw_distance ?? 70, u_skyVeil: P.sky_veil ?? 0.4,
      u_sunDir: keyDir, u_inscatter: hexToLinear(P.atmo_inscatter_colour || "#cc8a44", 0.8),
      u_inscatterPow: P.atmo_inscatter_power ?? 12, u_glowDir: fogGlow.dir || [0, 0, -1],
      u_glowColour: hexToLinear(fogGlow.colour || "#8fb9b5", fogGlow.intensity ?? 0.5),
      u_figurePos: [0, 0, 0], u_figureGlow: scale(halo, selfLight * (P.atmo_figure_scatter ?? 0.25)),
      u_figureGlowRadius: P.atmo_figure_scatter_radius ?? 1.8,
    }).tex({ u_scene: T.scene.tex[0], u_depth: T.scene.depth }, this.def);
    gl.drawArrays(gl.TRIANGLES, 0, 3);

    // ---- 4. the soul, the familiar and the hidden layer
    const pulseHz = (motion.pulse_bpm || 60) / 60;
    const soulBase = {
      ...this.metalU,
      u_view: view, u_proj: proj, u_cameraPos: eye, u_internalRes: res, u_targetRes: res, u_pxScale: 1,
      u_snapPx: P.snap_px ?? 1, u_objQuant: P.obj_quant ?? 256, u_lightSteps: P.light_steps ?? 8,
      u_fogNear: P.fog_near ?? 3, u_fogFar: P.fog_far ?? 9, u_selfLight: selfLight, u_selfColour: halo,
      u_keyDir: keyDir, u_keyColour: keyCol, u_rimColour: rimCol, u_accentDir: accDir, u_accentColour: accCol,
      u_ambient: add(scale(voidC, (P.void_ambient ?? 0.06) * 4), scale(ambSky, 0.15)),
      u_time: tt, u_tremorAmp: (motion.tremor_amp || 0) * 0.5, u_tremorHz: motion.tremor_hz || 3,
      u_membraneRound: 0, u_membraneInflate: 0, u_push: new Float32Array(16), u_pushWidth: P.push_width ?? 0.5,
      u_melt: S.melt, u_sagDepth: Math.max(P.melt_sag ?? 0.5, 0.5) * 2.0, u_spread: Math.max(P.melt_spread ?? 0.3, 0.3) * 2.5, u_dripDensity: P.drip_density ?? 0.2,
      u_dripLen: P.drip_len ?? 0.5, u_scatter: S.scatter, u_jitterBurst: S.jitter, u_waver: S.waver, u_floorY: this.floorTop,
      u_texMix: P.texture_mix ?? 0.5, u_affine: P.affine ?? 0.8, u_colourBits: P.colour_bits ?? 5,
      u_ditherStrength: P.dither ?? 0.8, u_facet: Math.max(P.facet ?? 0.25, P.facet_floor ?? 0), u_fogColour: voidC,
      u_tint: hexToLinear(P.tint || "#ffffff"), u_rimTint: hexToLinear(P.rim_tint || "#2c4f95"),
      u_opacityFace: P.opacity_face ?? 0.4, u_opacityRim: P.opacity_rim ?? 0.9, u_fresnelPow: P.fresnel_power ?? 2,
      u_additive: P.blend_additive ?? 0.6, u_screenDoor: P.screen_door ?? 0, u_scanDensity: P.scan_density ?? 80,
      u_scanSpeed: P.scan_speed ?? 4, u_scanDepth: P.scan_depth ?? 0.3, u_bandAmp: P.band_amp ?? 0.3,
      u_bandSpeed: P.band_speed ?? 0.08, u_bandWidth: P.band_width ?? 0.06, u_chromaPx: P.chroma_px ?? 1,
      u_chromaAngle: P.chroma_angle ?? 0, u_chromaRed: P.chroma_red ?? 0, u_flickerAmt: P.flicker ?? 0.1,
      u_flickerHz: P.flicker_hz ?? 12, u_dropoutRate: P.dropout_rate ?? 0.1, u_dropoutLen: P.dropout_len_s ?? 0.12,
      u_dropoutRows: P.dropout_rows ?? 4, u_pulsePhase: (tt * pulseHz) % 1, u_pulseKick: P.pulse_kick ?? 0.1,
      u_layerGain: 1, u_scanPhase: P.scan_phase ?? 0, u_membrane: 0,
      u_sssColour: hexToLinear(P.membrane_sss_colour || "#e6a0b4"), u_sss: P.membrane_sss ?? 0.5,
      u_filmFreq: P.membrane_film ?? 3, u_thinning: P.membrane_thinning ?? 0.6, u_dissolve: (P.melt_dissolve ?? 0.5) * 0.6,
      u_tear: 0, u_sheenResMix: P.sheen_res_mix ?? 0.5, u_sheenOnly: 0, u_sheenDither: P.sheen_dither ?? 0.5,
      u_keyRadiance: keyCol, u_envRim: scale(add(rimCol, hexToLinear(get(sc, "sky.background.horizon_colour", "#191f32"), 2)), 0.6),
    };
    this.soulBase = soulBase;
    const soul = this.prog.soul;
    const present = P.present_gain ?? 1;

    // figure layer
    T.figure.bind();
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(false);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    soul.use().set(soulBase).tex({ u_tex: this.soulTex }, this.def);

    // inner figure: the person inside, punching toward the strongest push
    if (S.innerW > 0.01) {
      soul.set({
        u_model: M4.trs([0, 0.02, 0], 0, 0.82), u_layerGain: S.innerW * (P.inner_gain ?? 1) * 0.9, u_melt: 0, u_scatter: 0,
        u_tint: hexToLinear(P.halo_colour || "#e0c36c", 1.3), u_opacityFace: 0.8, u_opacityRim: 1, u_selfLight: selfLight + 1.2,
        u_screenDoor: Math.min(P.screen_door ?? 0, 0.3),
      });
      this.meshes.inner.draw();
      soul.set({ u_melt: S.melt, u_scatter: S.scatter, u_tint: soulBase.u_tint, u_opacityFace: soulBase.u_opacityFace, u_opacityRim: soulBase.u_opacityRim, u_selfLight: selfLight, u_screenDoor: soulBase.u_screenDoor });
    }
    // ghost poses: earlier instants, fainter
    const ghosts = Math.round(P.ghost_count || 0);
    for (let g = ghosts; g >= 1; g--) {
      const tg = tt - g * (P.ghost_interval_s || 0.15) * 3;
      const sw = (motion.heading || 0) * 0.15 + Math.sin(tg * 0.31) * 0.06 * (motion.undulation || 0.3) + g * 0.03;
      soul.set({ u_model: M4.trs([g * 0.02, 0, -g * 0.03], sw, breath), u_time: tg, u_layerGain: S.bodyW * (P.ghost_gain ?? 0.3) * (1 - g / (ghosts + 1)) });
      this.meshes.body.draw();
    }
    // body
    if (S.bodyW > 0.01) {
      gl.enable(gl.CULL_FACE);
      gl.cullFace(gl.BACK);
      soul.set({ u_model: bodyModel, u_time: tt, u_layerGain: S.bodyW * present });
      this.meshes.body.draw();
      gl.disable(gl.CULL_FACE);
    }
    // halo rings
    const haloW = smooth(2.5, 4.0, e) * (P.halo_intensity ?? 0.5);
    if (haloW > 0.01) {
      if (!this.haloKind || this.haloKind !== P.halo_kind) {
        const hb = new TriBuilder();
        hb.ring([0, 0, 0], 1, 0.025, 28);
        if (P.halo_kind === "rings") hb.ring([0, 0, 0], 0.82, 0.015, 24);
        this.meshes.halo.upload(hb.build());
        this.haloKind = P.halo_kind;
      }
      const hr = (P.halo_radius || 1.4) * 0.55;
      const hm = M4.mul(M4.trs([0, 0.62, -0.35], Math.sin(tt * (P.secondary_spin_hz || 0.03) * 6.28) * 0.2, hr), rotX(Math.PI / 2));
      soul.set({
        u_model: hm, u_layerGain: haloW * (P.secondary_opacity ?? 1), u_tint: halo, u_melt: 0, u_scatter: 0,
        u_opacityFace: 0.9, u_additive: 1,
      });
      this.meshes.halo.draw();
      soul.set({ u_tint: soulBase.u_tint, u_melt: S.melt, u_scatter: S.scatter, u_opacityFace: soulBase.u_opacityFace, u_additive: soulBase.u_additive });
    }
    // membrane: the amorphous skin the figure pushes against
    if (S.membraneW > 0.01) {
      soul.set({
        u_model: M4.trs([0, 0, 0], 0, 1.0), u_membrane: 1, u_membraneRound: S.round, u_membraneInflate: (P.membrane_inflate ?? 0.25) * 0.4,
        u_push: S.pushes, u_tear: S.tear, u_layerGain: S.membraneW * 1.3, u_melt: S.melt * 0.5, u_scatter: 0,
        u_opacityFace: Math.max(P.opacity_face ?? 0.3, 0.3), u_opacityRim: 1, u_additive: 1, u_selfLight: selfLight + 0.9,
        u_tint: add(scale(soulBase.u_tint, 0.5), scale(soulBase.u_sssColour, 0.7)), u_screenDoor: Math.min(P.screen_door ?? 0, 0.4),
      });
      this.meshes.membrane.draw();
      soul.set({ u_membrane: 0, u_membraneRound: 0, u_membraneInflate: 0, u_push: new Float32Array(16), u_tear: 0, u_opacityFace: soulBase.u_opacityFace,
        u_opacityRim: soulBase.u_opacityRim, u_additive: soulBase.u_additive, u_selfLight: selfLight, u_tint: soulBase.u_tint, u_screenDoor: soulBase.u_screenDoor });
    }

    // familiar layer
    T.familiar.bind();
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    const fam = sc.familiar || {};
    let famPos = null;
    if (fam.present !== false && fam.body) {
      const homeTheta = isNum(fam.home_theta) ? fam.home_theta : 180;
      const circling = fam.behaviour === "circling" || get(fam, "frame.behaviour", "") === "circling";
      // keep the familiar in the camera's view, beside the soul: side and spread from its home direction
      const side = homeTheta % 360 < 180 ? 1 : -1;
      const spread = 42 + 26 * Math.abs(Math.sin((homeTheta * Math.PI) / 180));
      const ang = (side * spread * Math.PI) / 180 + (circling ? Math.sin(tt * 0.12) * 0.35 : Math.sin(tt * 0.1) * 0.08);
      const R = 1.1 + (fam.distance || 1.5);
      famPos = [Math.sin(ang) * R, this.floorTop, Math.cos(ang) * R * 0.8];
      const face = Math.atan2(-famPos[0], -famPos[2]);
      const s = 0.9 * (fam.scale || 0.8);
      this.meshes.familiar.upload(familiarMesh(fam.body, tt, tt * 2.2));
      const fstage = clamp(P.familiar_stage ?? e, 0, 5);
      soul.use().set(soulBase).set({
        u_model: M4.trs(famPos, face, s), u_tint: hexToLinear(P.familiar_tint || fam.colour || "#f0f0f0"),
        u_scanPhase: P.familiar_scan_phase ?? 0.5, u_scanSpeed: P.familiar_scan_speed ?? -6,
        u_bandSpeed: P.familiar_band_speed ?? -0.13, u_layerGain: (fam.visibility ?? 0.8) * smooth(-0.5, 2, fstage + e * 0.2),
        u_melt: 0, u_scatter: 0, u_jitterBurst: 0, u_waver: 0, u_floorY: -100, u_selfLight: selfLight + 0.5, u_objQuant: Math.min(P.obj_quant ?? 256, 256),
      }).tex({ u_tex: this.soulTex }, this.def);
      this.meshes.familiar.draw();
    }

    // hidden layer: traits below the present threshold, only ever seen in the afterimage
    T.hidden.bind();
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    const hid = (motion.ghosts || []).filter((g) => (g.visibility ?? 0) < (P.hidden_present_threshold ?? 0.6));
    if (hid.length && S.bodyW > 0.05) {
      soul.use().set(soulBase).tex({ u_tex: this.soulTex }, this.def);
      hid.slice(0, 3).forEach((g, i) => {
        const th = (g.theta || 0) * Math.PI * 2 + tt * 0.05 * (i + 1);
        const off = [Math.sin(th) * (g.depth || 0.15), (g.h || 0) * 0.3, Math.cos(th) * (g.depth || 0.15)];
        soul.set({ u_model: M4.trs(off, sway + th * 0.1, breath * 0.97), u_layerGain: P.ghost_gain ?? 0.35 });
        this.meshes.body.draw();
      });
    }
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.disable(gl.DEPTH_TEST);

    // ---- 5. afterimage (MRT): history, familiar history, composite
    const cur = this.pp, prev = 1 - cur;
    gl.bindFramebuffer(gl.FRAMEBUFFER, T.afterFb[cur]);
    gl.viewport(0, 0, W, H);
    gl.bindVertexArray(this.emptyVao);
    const centre = M4.xform(vp, [0, 0.1, 0, 1]);
    this.prog.after.use().set({
      u_res: res, u_time: t, u_dt: clamp(dt, 0.001, 0.2), u_decay: P.trail_decay ?? 0.5, u_floor: P.trail_floor ?? 0.006,
      u_drift: P.trail_drift || [0, 0.3], u_zoom: P.trail_zoom ?? 1.003,
      u_centre: [centre[0] / centre[3] * 0.5 + 0.5, centre[1] / centre[3] * 0.5 + 0.5],
      u_break: P.trail_break ?? 0.2, u_breakBlock: P.trail_break_block ?? 8, u_complement: P.trail_complement ?? 0.2,
      u_gain: P.trail_gain ?? 0.5, u_feed: P.trail_feed ?? 0.7, u_hiddenGain: P.hidden_gain ?? 0.8,
      u_hiddenComplement: P.hidden_complement ?? 1, u_trailChromaPx: P.trail_chroma_px ?? 1,
      u_decayF: P.familiar_trail_decay ?? 0.55, u_driftF: P.familiar_trail_drift || [0, -0.2], u_gainF: P.familiar_trail_gain ?? 0.5,
      u_entangle: P.trail_entangle ?? 0.5, u_braid: P.trail_braid ?? 0.5, u_braidPx: P.trail_braid_px ?? 6,
      u_lift: P.grade_lift || [0, 0, 0], u_gamma: P.grade_gamma || [1, 1, 1], u_gain3: P.grade_gain || [1, 1, 1],
      u_saturation: P.grade_saturation ?? 1, u_colourBits: P.colour_bits ?? 5, u_dither: P.dither ?? 0.8,
      u_blackout: blackout, u_postFollows: 1,
    }).tex({
      u_scene: T.fog.tex[0], u_figure: T.figure.tex[0], u_hidden: T.hidden.tex[0], u_history: T.ping[prev][0],
      u_figureF: T.familiar.tex[0], u_historyF: T.ping[prev][1],
    }, this.def);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    const composite = T.ping[cur][2];
    const trail = T.ping[cur][0];
    this.pp = prev;

    // ---- 6. rays, bloom, grade
    const kc = M4.xform(vp, [keyDir[0], keyDir[1], keyDir[2], 0]);
    const lightUV = kc[3] > 1e-4 ? [kc[0] / kc[3] * 0.5 + 0.5, kc[1] / kc[3] * 0.5 + 0.5] : [0.5, 2.0];
    const fwd = norm(sub(at, eye));
    T.rays.bind();
    this.prog.rays.use().set({
      u_lightUV: lightUV, u_lightFacing: smooth(0, 0.3, dot(fwd, keyDir)), u_rayColour: sunCol,
      u_threshold: P.post_rays_threshold ?? 0.9, u_trailCatch: P.post_rays_trail_catch ?? 0.2,
      u_density: P.post_rays_density ?? 0.85, u_decay: P.post_rays_decay ?? 0.965, u_exposure: P.post_rays_strength ?? 0.5,
      u_mist: P.weather_mist ?? 0.3,
    }).tex({ u_composite: composite, u_depth: T.scene.depth, u_trail: trail }, this.def);
    gl.drawArrays(gl.TRIANGLES, 0, 3);

    const levels = clamp(Math.round(P.post_bloom_levels || 3), 1, 4);
    let src = composite;
    for (let i = 0; i < levels; i++) {
      const [a, b] = T.levels[i];
      a.bind();
      if (i === 0) {
        this.prog.bright.use().set({ u_threshold: P.post_bloom_threshold ?? 1.1, u_knee: P.post_bloom_knee ?? 0.4 }).tex({ u_src: src }, this.def);
      } else {
        this.prog.copy.use().set({ u_gain: 1 }).tex({ u_src: src }, this.def);
      }
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      b.bind();
      this.prog.blur.use().set({ u_dir: [1 / a.w, 0] }).tex({ u_src: a.tex[0] }, this.def);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      a.bind();
      this.prog.blur.set({ u_dir: [0, 1 / b.h] }).tex({ u_src: b.tex[0] }, this.def);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      src = a.tex[0];
    }
    T.bloom.bind([0, 0, 0, 1]);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE);
    this.prog.copy.use();
    for (let i = 0; i < levels; i++) {
      this.prog.copy.set({ u_gain: 1 / levels }).tex({ u_src: T.levels[i][0].tex[0] }, this.def);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    gl.disable(gl.BLEND);

    T.final.bind();
    this.prog.grade.use().set({
      u_bloomStrength: (P.post_bloom_strength ?? 0.35) * (0.5 + (P.bloom ?? 0.3)), u_exposure: P.post_exposure ?? 0,
      u_shadowTint: P.post_grade_shadows || [1, 1, 1], u_highTint: P.post_grade_highlights || [1, 1, 1],
      u_splitBalance: P.post_grade_balance ?? 0.5, u_contrast: P.post_grade_contrast ?? 1.1,
      u_midSat: P.post_grade_mid_saturation ?? 1.1, u_vignette: P.post_vignette ?? 0.3,
      u_lift: P.grade_lift || [0, 0, 0], u_gamma: P.grade_gamma || [1, 1, 1], u_gain3: P.grade_gain || [1, 1, 1],
      u_warmth: P.grade_warmth ?? 0, u_saturation: P.grade_saturation ?? 1, u_colourBits: P.colour_bits ?? 5,
      u_dither: P.post_dither ?? 0.8, u_blackout: blackout,
    }).tex({ u_composite: composite, u_rays: T.rays.tex[0], u_bloom: T.bloom.tex[0] }, this.def);
    gl.drawArrays(gl.TRIANGLES, 0, 3);

    // ---- 7. blit NEAREST at an integer scale, letterboxed, then the native-resolution sheen
    const cw = this.canvas.width, ch = this.canvas.height;
    const fit = Math.min(cw / W, ch / H);
    const k = fit >= 1 ? Math.floor(fit) : fit;
    const dw = Math.round(W * k), dh = Math.round(H * k);
    const dx = Math.floor((cw - dw) / 2), dy = Math.floor((ch - dh) / 2);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, cw, ch);
    gl.clearColor(voidC[0], voidC[1], voidC[2], 1);
    gl.clearDepth(1);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, T.final.fb);
    gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null);
    gl.blitFramebuffer(0, 0, W, H, dx, dy, dx + dw, dy + dh, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);

    if (S.bodyW > 0.05 && (P.sheen_res_mix ?? 0) > 0.01 && !blackout && this.opts.nativeSheen !== false) {
      gl.viewport(dx, dy, dw, dh);
      gl.enable(gl.DEPTH_TEST);
      gl.enable(gl.CULL_FACE);
      gl.cullFace(gl.BACK);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      soul.use().set(soulBase).set({
        u_model: bodyModel, u_sheenOnly: 1, u_targetRes: [dw, dh], u_pxScale: W / dw, u_layerGain: S.bodyW,
      }).tex({ u_tex: this.soulTex }, this.def);
      this.meshes.body.draw();
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      gl.disable(gl.DEPTH_TEST);
    }
    this.frameNo++;
    this.lastStage = stageName(e);
  }
}

// ------------------------------------------------------------------ convenience

export async function createRenderer(canvas, opts = {}) {
  const base = opts.shaderBase ? new URL(opts.shaderBase, document.baseURI) : new URL("../shaders/", import.meta.url);
  const shaders = await loadShaders(base);
  const r = new SoulRenderer(canvas, shaders, opts);
  if (opts.scene) r.setScene(opts.scene);
  return r;
}

export async function fetchScene(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error("scene " + url + ": HTTP " + r.status);
  return r.json();
}

// Animation loop with resize handling. Returns a controller.
export function run(renderer, opts = {}) {
  const canvas = renderer.canvas;
  let raf = 0, last = performance.now(), t = opts.startTime || 0, running = true;
  const fixed = !!opts.fixedSize;
  const resize = () => {
    if (fixed) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = Math.max(1, Math.round(canvas.clientWidth * dpr)), h = Math.max(1, Math.round(canvas.clientHeight * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
  };
  const ro = typeof ResizeObserver !== "undefined" && !fixed ? new ResizeObserver(resize) : null;
  if (ro) ro.observe(canvas);
  resize();
  const frame = (now) => {
    const dt = clamp((now - last) / 1000, 0, 0.1);
    last = now;
    if (renderer.playing) t += dt;
    if (opts.onFrame) opts.onFrame(dt, t);
    renderer.render(t, renderer.playing ? dt : 1 / 30);
    if (running) raf = requestAnimationFrame(frame);
  };
  renderer.playing = opts.paused ? false : true;
  raf = requestAnimationFrame(frame);
  return {
    get time() { return t; },
    set time(v) { t = v; },
    stop() { running = false; cancelAnimationFrame(raf); if (ro) ro.disconnect(); },
  };
}
