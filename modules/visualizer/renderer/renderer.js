// renderer.js -- plays a scene.json (modules/visualizer/schema/scene.schema.json) with the
// visualizer's own shaders (modules/visualizer/shaders/*.glsl) in plain WebGL2. No libraries,
// no build step. Frame order follows atmosphere_post.glsl (style.md 7.6):
//
//   shadow map -> sky, sky bodies (firmament.glsl BODY_*), world (PASS_WORLD), the dome of the
//   firmament (firmament.glsl DOME_*) into the HDR scene buffer with depth -> PASS_FOG
//   -> soul (inner figure, body, ghost poses, halo, membrane), familiar, hidden layers
//   -> afterimage_pass (MRT, u_postFollows = 1) -> PASS_RAYS -> PASS_BRIGHT -> PASS_BLUR x levels
//   -> PASS_GRADE -> blit NEAREST at an integer scale -> native-resolution sheen layer.
//
// The scene gives every value at the subject's own emergence (clarity.emergence). The renderer can
// show any other point of the emergence scale: the stage table (style.stage_rows) is cross-faded at
// the new point and the difference is added to the scene's values, so the subject's own deltas
// travel with it. The struggle cycle (membrane, pushes, melt, shake-off, waver) is a function of the
// emergence point and time; see docs/visualizer/resolver.md, "Renderer".

import { Program, Target, Mesh, M4, FULLSCREEN_VS, withDefines, texture, hexToLinear, norm, cross, dot, sub, add, scale, len } from "./gl.js";
import {
  icosphere, levelForBudget, formShape, blobRadius, radialMesh, innerFigure, familiarMesh,
  terrainField, terrainMesh, plinthMesh, mistCards, hashStr, rng, noise3, TriBuilder,
  STROKE_LAYOUT, StrokeBuilder, domeStrokes, glyphStrokes, bodySphere, BODY_PAINTERS, W_GLYPH, W_ORB, perpTo,
} from "./geometry.js";
import { gardenOf } from "./garden.js";
import { SoulTree, TREE_LINES } from "./tree.js";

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

// ------------------------------------------------------------------ the real hour

// style.time_of_day defaults (phase 2 amendment: cobalt day, a red sun in an amber sky, slate-teal
// night; maps/style.json carries the same; the scene's values win key by key). The night has no Sun
// disc of its own: it keeps the golden hour's, so the disc stays red through the dusk.
export const TIME_OF_DAY = {
  day: {
    sky_zenith: "#1d4fb4", sky_horizon: "#a8c8e4", fog_near: "#6d8fb0", fog_mid: "#8fb0d0", fog_far: "#c4d8ea",
    ambient_sky: "#7fa6d6", ambient_ground: "#2a2c26", key_colour: "#fff4e6", key_intensity: 2.2,
    bloom_strength: 0.35, rays_strength: 0.4, exposure: -0.3, figure_exposure: 0.6, star_visibility: 0,
    sun_disc_colour: "#fff8e8", sun_diameter_deg: 1.5,
  },
  golden: {
    sky_zenith: "#6a2a1e", sky_horizon: "#f0a040", fog_near: "#5a3a2a", fog_mid: "#a8603a", fog_far: "#f2b060",
    ambient_sky: "#c87848", ambient_ground: "#2a1610", key_colour: "#ff6a2a", key_intensity: 2.0,
    bloom_strength: 0.55, rays_strength: 1.0, exposure: -0.2, figure_exposure: 0.75, star_visibility: 0.15,
    sun_disc_colour: "#d8301e", sun_diameter_deg: 8,
  },
  night: {
    sky_zenith: "#050a14", sky_horizon: "#2a4452", fog_near: "#1a2c34", fog_mid: "#2e4a56", fog_far: "#3d5b6e",
    ambient_sky: "#2a4250", ambient_ground: "#0c1012", key_colour: "#a8c0d8", key_intensity: 0.35,
    bloom_strength: 0.65, rays_strength: 0.8, exposure: 0.0, figure_exposure: 1.0, star_visibility: 1,
    sun_disc_colour: "#d8301e", sun_diameter_deg: 8,
  },
};

// style.armillary defaults (contract, phase 2). The renderer additions after the contract keys:
//   orb_size_deg            radius of a graha orb, degrees of sky
//   full_view_elevation_deg the camera's elevation over the globe in the full view
//   min_stroke_px           narrowest stroke drawn, internal pixels (thinner strokes are drawn this
//                           wide and fainter in proportion). This and the other *_px keys are pixels of
//                           a 270-line internal frame, scaled with style.internal_res's height (never
//                           under 1 pixel), so a coarse stage keeps the same proportions
//   max_triangles           the dome's triangle budget (degree ticks are thinned to fit)
//   dome_pitch_deg          in the dome view the camera looks up this far above its aim at the soul,
//                           so the frame holds the vault and the soul stands low in it
//   dome_fov_deg            vertical field of view in the dome view (the full view keeps cam_fov_deg)
//   dome_turn_deg           in the dome view the camera turns up to this far about the soul toward the
//                           visible celestial pole (all of it with the pole abeam, none with it ahead
//                           or behind), so the house circles' convergence comes into the frame
//   halo_px                 the soft halo about every stroke and orb, internal pixels each side; its
//                           strength is halo_day / halo_night (which also set the glow in the fog)
//   horizon_floor           share of the dome left at the horizon, so its foot still rings the land
//   min_glyph_px            a sign glyph is never drawn shorter than this, internal pixels (dome view)
//   min_graha_glyph_px      the same for the graha glyphs
//   min_stroke_px_night     min_stroke_px at night (min_stroke_px is the day's; golden hour between)
//   zenith_veil             at night and golden hour, the share of the dome the air veils away from
//                           the zenith (none overhead, all of it near the horizon): the lower half
//                           dissolves into the gloam, its colour drawn toward the sky's
//   glyph_opacity           the glyphs' and orbs' opacity against the rings at night (1 by day)
//   glyph_sky               the share of the glyphs' and orbs' Astrolog colours drawn toward the sky's
//                           hue at night (none by day)
export const ARMILLARY = {
  view: "dome", dome_radius: 3000, colour_day: "#b3261e", colour_night: "#e8b44a", emissive_day: 1.0, emissive_night: 3.0,
  opacity_day: 0.32, opacity_night: 0.4, sky_scatter_day: 0.65, horizon_fade_deg: 25, glyph_size_deg: 4,
  graha_glyph_size_deg: 2.5, spin: "sidereal", breath_hz: 0.08, breath_depth: 0.12, tube_sides: 4,
  line_width_deg: 0.12, minor_width_deg: 0.05, halo_day: 0.04, halo_night: 0.25, full_view_distance: 2.6,
  full_view_seconds: 2.5,
  orb_size_deg: 0.35, full_view_elevation_deg: 18, min_stroke_px: 1.75, max_triangles: 40000, dome_pitch_deg: 28,
  dome_fov_deg: 74, dome_turn_deg: 38, halo_px: 8, horizon_floor: 0.15, min_glyph_px: 18, min_graha_glyph_px: 14,
  min_stroke_px_night: 1, zenith_veil: 0.55, glyph_opacity: 0.6, glyph_sky: 0.3,
};

// style.sky_bodies defaults (phase 2 amendment). Renderer additions: moon_surface and eye_moon_surface
// name the painter of each body's surface (geometry.js BODY_PAINTERS); a scene, or setBodySurface(),
// can give another design without changing the body's lighting, phase, daylight fade or placement.
// eye_moon_anchor places the Eye-moon: "fixed" (the default) always in view, eye_moon_fixed_az_offset_deg
// (+ right) and eye_moon_fixed_alt_deg (+ up) off the camera's forward axis, low in the sky behind the
// soul; or "moon" beside the real Moon at eye_moon_offset_deg. Either way the real Sun lights it.
// The Eye-moon's own painter ("eye") paints the engraving of eye_moon_pattern.js into a flat map of its
// face as seen (a painter's layout "face"); the others paint sphere maps.
export const SKY_BODIES = {
  moon_diameter_deg: 3.0, eye_moon_diameter_deg: 40, eye_moon_offset_deg: [-14, 6], eye_moon_colour: "#a8c4e6",
  eye_moon_engraving: 0.1, day_fade: 0.6,
  moon_surface: "moon", eye_moon_surface: "eye",
  eye_moon_anchor: "fixed", eye_moon_fixed_az_offset_deg: -26, eye_moon_fixed_alt_deg: -4,
};

const SUN_REFRESH_MS = 30000;
const TERRAIN_OUTER = 800;      // the ridgelines reach this far; the dome lies far beyond
// HDR radiance of the dome per unit of style.armillary.emissive_*: by day it stays under the bloom
// threshold (no bloom, like the daylight Moon); at night the gold rises well above it
const ARM_GLOW_DAY = 1.6, ARM_GLOW_NIGHT = 0.9;
const ARM_OWN_GAIN = 1.1;       // Astrolog's own colours (glyphs, orbs) against the rings
const ARM_HALO_GAIN = 0.12;     // the dome's glow scattered in the fog, per unit of halo_day/halo_night
const ARM_RAYS_CATCH = 0.22;    // share of the dome's glow that streams into the god rays
const ARM_MIN_COV = 0.7;        // a stroke far thinner than a pixel still shows this much
const ARM_DAY_VIS = 2.0;        // the day dome's opacity over opacity_day: pale, but clearly there
const ARM_PX_LINES = 270;       // the internal height the style.armillary *_px keys are given for
const ARM_LINE_HALO = 1.2;      // a stroke's halo peak against its core, per unit of halo_day/halo_night
const GLYPH_RESPIN_DEG = 0.05;  // the glyphs are re-laid when the sky has turned this far
const BODY_DIST = 0.5;          // sky bodies hang at this share of the dome radius (inside it, behind the land)
const MOON_SUN = 2.4;           // sunlight on the Moon (HDR)
const EYE_HAZE_DEG = 3, MOON_HAZE_DEG = 2;   // they dissolve into the haze below these altitudes
// the Eye-moon's veil for each hour: its colour (over eye_moon_colour by day and night, peach at
// golden hour), how much of the sky it hides (by day: 1 - day_fade), and its shading away from /
// toward the real Sun (no dark terminator: by day hardly any)
const EYE_DAY_GAIN = 1.35;
const EYE_GOLDEN = "#f6c79a", EYE_GOLDEN_GAIN = 1.2, EYE_GOLDEN_ALPHA = 0.45;
// at night it is no veil but a glowing cream-white face, the brightest thing in the sky (its radiance
// EYE_NIGHT_GAIN, just into the bloom's knee: a soft glow, not blown out), hiding the stars behind it;
// its darker strokes grey-blue (EYE_NIGHT_INK, EYE_NIGHT_INK_SHARE of them), its far side hardly
// melting (EYE_NIGHT_MELT of the day's), its limb soft (EYE_NIGHT_EDGE of the radius) with a glow
// just outside it (EYE_NIGHT_HALO)
const EYE_NIGHT = "#e8ecd8", EYE_NIGHT_GAIN = 1.4, EYE_NIGHT_ALPHA = 0.95;
const EYE_NIGHT_INK = "#8e9cb4", EYE_NIGHT_INK_SHARE = 0.5;
const EYE_NIGHT_MELT = 0.15, EYE_NIGHT_COVER = 1, EYE_NIGHT_EDGE = 0.012, EYE_NIGHT_HALO = 0.55;
const EYE_SHADE = { day: [0.9, 1.05], golden: [0.8, 1.08], night: [0.88, 1.04] };
const GOLD_GLOW = "#c8d860";   // golden hour: the green-yellow glow near the horizon
const CLOUD_LIT = "#f4f6fa", CLOUD_DARK = "#2c1a1c", CLOUD_RIM = "#ffb648";   // cloud colours (clouds pass)
const CLOUD_NIGHT = "#1c2838", CLOUD_NIGHT_LIT = 0.9;   // night wisps, and their light over the Eye-moon
const NIGHT_MOTES = 60;         // dust motes at night (maps/style.json, time of day)
const MOTE_PX = 2.5;            // a mote's size in internal pixels (2x2 after the PS1 snap)
const BLOOM_WIDEN = 1.5;        // at night: level i weighs 1 + 1.5 i before normalising
const CAM_AIM_Y = 0.4;          // the camera aims a little above the soul's centre
const RAYS_BASE = 0.6;          // maps/style.json post_rays_strength default: the scene's ratio to it carries the dasha boost
const SKY_GAIN_ZENITH = 1.6, SKY_GAIN_HORIZON = 1.4;
const easeInOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

function validObserver(o) {
  return o && isNum(o.lat) && isNum(o.lon) ? { lat: clamp(o.lat, -90, 90), lon: ((o.lon + 540) % 360) - 180 } : null;
}
const RAD = Math.PI / 180;
const isHex = (v) => typeof v === "string" && /^#[0-9a-fA-F]{6}$/.test(v);

// Julian day of a Date.
export function julianDay(date) { return date.getTime() / 86400000 + 2440587.5; }

// Greenwich mean sidereal time, degrees.
export function gmstDeg(date) {
  const d = julianDay(date) - 2451545.0;
  return (((280.46061837 + 360.98564736629 * d) % 360) + 360) % 360;
}

// The Sun's position for a place and moment: NOAA's solar position algorithm (the spreadsheet
// version of Meeus), with its refraction correction. lat, lon in degrees (east +).
// Returns { altitude, azimuth } in degrees, azimuth clockwise from north.
export function solarPosition(date, lat, lon) {
  const jd = julianDay(date);
  const T = (jd - 2451545.0) / 36525;
  const L0 = (((280.46646 + T * (36000.76983 + T * 0.0003032)) % 360) + 360) % 360;
  const M = 357.52911 + T * (35999.05029 - 0.0001537 * T);
  const e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T);
  const Mr = M * RAD;
  const C = Math.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T)) + Math.sin(2 * Mr) * (0.019993 - 0.000101 * T)
    + Math.sin(3 * Mr) * 0.000289;
  const omega = 125.04 - 1934.136 * T;
  const lambda = L0 + C - 0.00569 - 0.00478 * Math.sin(omega * RAD);
  const eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60;
  const eps = eps0 + 0.00256 * Math.cos(omega * RAD);
  const decl = Math.asin(Math.sin(eps * RAD) * Math.sin(lambda * RAD));
  const y = Math.tan((eps / 2) * RAD) ** 2;
  const L0r = L0 * RAD;
  const eqTime = (4 / RAD) * (y * Math.sin(2 * L0r) - 2 * e * Math.sin(Mr) + 4 * e * y * Math.sin(Mr) * Math.cos(2 * L0r)
    - 0.5 * y * y * Math.sin(4 * L0r) - 1.25 * e * e * Math.sin(2 * Mr));                       // minutes
  const utcMin = ((date.getTime() / 60000) % 1440 + 1440) % 1440;
  const tst = (((utcMin + eqTime + 4 * lon) % 1440) + 1440) % 1440;                            // true solar time
  const ha = (tst / 4 - 180) * RAD;                                                           // hour angle
  const latR = lat * RAD;
  const cosZ = clamp(Math.sin(latR) * Math.sin(decl) + Math.cos(latR) * Math.cos(decl) * Math.cos(ha), -1, 1);
  const zen = Math.acos(cosZ);
  let az;
  const den = Math.cos(latR) * Math.sin(zen);
  if (Math.abs(den) > 0.001) {
    const a = clamp((Math.sin(latR) * Math.cos(zen) - Math.sin(decl)) / den, -1, 1);
    az = 180 - Math.acos(a) / RAD;
    if (ha > 0) az = -az;
  } else az = lat > 0 ? 180 : 0;
  az = ((az % 360) + 360) % 360;
  let alt = 90 - zen / RAD;
  // atmospheric refraction (NOAA)
  const te = Math.tan(alt * RAD);
  let refr = 0;
  if (alt > 85) refr = 0;
  else if (alt > 5) refr = 58.1 / te - 0.07 / te ** 3 + 0.000086 / te ** 5;
  else if (alt > -0.575) refr = 1735 + alt * (-518.2 + alt * (103.4 + alt * (-12.79 + alt * 0.711)));
  else refr = -20.774 / te;
  alt += refr / 3600;
  return { altitude: alt, azimuth: az };
}

// Altitude and azimuth to a direction in the visualizer frame (+y up, north -x, east -z, south +x).
export function horizonVector(altDeg, azDeg) {
  const a = altDeg * RAD, z = azDeg * RAD;
  return [-Math.cos(z) * Math.cos(a), Math.sin(a), -Math.sin(z) * Math.cos(a)];
}

// The Moon's place for an observer and moment: the low-precision lunar ephemeris of the
// Astronomical Almanac (the main periodic terms of Meeus' theory, about 0.3 degrees in longitude and
// 0.2 in latitude), topocentric (parallax from the horizontal parallax), with refraction near the
// horizon. lat, lon in degrees (east +). Returns { altitude, azimuth, lambda, beta, distance } (degrees;
// distance in Earth radii).
export function lunarPosition(date, lat, lon) {
  const T = (julianDay(date) - 2451545.0) / 36525;
  const sd = (a) => Math.sin(a * RAD), cd = (a) => Math.cos(a * RAD);
  const lambda = 218.32 + 481267.881 * T + 6.29 * sd(135.0 + 477198.87 * T) - 1.27 * sd(259.3 - 413335.36 * T)
    + 0.66 * sd(235.7 + 890534.22 * T) + 0.21 * sd(269.9 + 954397.74 * T) - 0.19 * sd(357.5 + 35999.05 * T)
    - 0.11 * sd(186.5 + 966404.03 * T);
  const beta = 5.13 * sd(93.3 + 483202.02 * T) + 0.28 * sd(228.2 + 960400.89 * T) - 0.28 * sd(318.3 + 6003.15 * T)
    - 0.17 * sd(217.6 - 407332.21 * T);
  const hp = 0.9508 + 0.0518 * cd(135.0 + 477198.87 * T) + 0.0095 * cd(259.3 - 413335.36 * T)
    + 0.0078 * cd(235.7 + 890534.22 * T) + 0.0028 * cd(269.9 + 954397.74 * T);
  const r = 1 / sd(hp);                                                   // Earth radii
  const eps = 23.439 - 0.0130 * T;
  // geocentric equatorial direction
  const l = cd(beta) * cd(lambda);
  const m = cd(eps) * cd(beta) * sd(lambda) - sd(eps) * sd(beta);
  const n = sd(eps) * cd(beta) * sd(lambda) + cd(eps) * sd(beta);
  // topocentric: subtract the observer's place on the Earth (unit radius) at the local sidereal time
  const lst = gmstDeg(date) + lon;
  const x = r * l - cd(lat) * cd(lst), y = r * m - cd(lat) * sd(lst), z = r * n - sd(lat);
  const rt = Math.hypot(x, y, z);
  const ra = Math.atan2(y, x) / RAD, dec = Math.asin(z / rt) / RAD;
  const ha = (lst - ra) * RAD, decR = dec * RAD, latR = lat * RAD;
  const sinAlt = Math.sin(latR) * Math.sin(decR) + Math.cos(latR) * Math.cos(decR) * Math.cos(ha);
  let alt = Math.asin(clamp(sinAlt, -1, 1)) / RAD;
  const az = ((Math.atan2(-Math.cos(decR) * Math.sin(ha), Math.sin(decR) * Math.cos(latR) - Math.cos(decR) * Math.sin(latR) * Math.cos(ha)) / RAD) + 360) % 360;
  if (alt > -1) alt += 1.02 / Math.tan((alt + 10.3 / (alt + 5.11)) * RAD) / 60;   // refraction (Bennett)
  return { altitude: alt, azimuth: az, lambda: ((lambda % 360) + 360) % 360, beta, distance: rt };
}

// The Sun's apparent ecliptic longitude, degrees (low precision, for the Moon's waxing or waning).
function solarLongitude(date) {
  const d = julianDay(date) - 2451545.0;
  const L = 280.46 + 0.9856474 * d, g = (357.528 + 0.9856003 * d) * RAD;
  return (((L + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) % 360) + 360) % 360;
}

// Weights of the three palettes from the Sun's altitude (degrees).
export function hourWeights(alt) {
  const night = 1 - smooth(-8, -2, alt);
  const day = smooth(8, 18, alt);
  return { day, golden: Math.max(0, 1 - night - day), night };
}

// style.time_of_day merged over the defaults, key by key. Accepts {day, golden, night} of keys
// (the contract) or {key: {day, golden, night}} / {key: [day, golden, night]}.
export function timeOfDayTable(src) {
  const out = { day: { ...TIME_OF_DAY.day }, golden: { ...TIME_OF_DAY.golden }, night: { ...TIME_OF_DAY.night } };
  if (!src || typeof src !== "object") return out;
  const ok = (k, v) => (typeof TIME_OF_DAY.day[k] === "string" ? isHex(v) : isNum(v));
  for (const h of ["day", "golden", "night"]) {
    const row = src[h];
    if (row && typeof row === "object" && !Array.isArray(row)) for (const k in TIME_OF_DAY.day) if (ok(k, row[k])) out[h][k] = row[k];
  }
  for (const k in TIME_OF_DAY.day) {
    const v = src[k];
    if (Array.isArray(v) && v.length === 3) ["day", "golden", "night"].forEach((h, i) => { if (ok(k, v[i])) out[h][k] = v[i]; });
    else if (v && typeof v === "object") for (const h of ["day", "golden", "night"]) if (ok(k, v[h])) out[h][k] = v[h];
  }
  return out;
}

// One blended palette: colours mixed in linear light, numbers weighted.
function blendHour(table, w) {
  const out = {};
  for (const k in TIME_OF_DAY.day) {
    if (typeof TIME_OF_DAY.day[k] === "string") {
      const c = [0, 0, 0];
      for (const h of ["day", "golden", "night"]) {
        const l = hexToLinear(table[h][k]);
        c[0] += l[0] * w[h]; c[1] += l[1] * w[h]; c[2] += l[2] * w[h];
      }
      out[k] = c;
    } else out[k] = table.day[k] * w.day + table.golden[k] * w.golden + table.night[k] * w.night;
  }
  return out;
}

const mix3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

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
uniform vec3 u_sunDir;        // the real Sun (toward it)
uniform vec3 u_sunDisc;       // its disc radiance (0 below the horizon)
uniform vec3 u_sunGlow;       // the bright sky around it
uniform float u_starVis;      // style.time_of_day.<t>.star_visibility
uniform float u_grahaVis;     // the chart's grahas: faint by day, full at night
uniform float u_overcast;     // style.weather_overcast (the saturn veil)
uniform vec3 u_overcastCol;   // the grey the overcast pulls the sky toward
uniform float u_sunRadius;    // style.time_of_day.<t>.sun_diameter_deg / 2, radians
uniform vec3 u_goldGlow;      // golden hour: the green-yellow glow low toward the Sun
uniform float u_cloudPass;    // 0: the sky; 1: the clouds alone, premultiplied (drawn over the sky bodies)
uniform float u_cloudDay;     // weight of the day's soft white banks low on the horizon
uniform float u_cloudGold;    // weight of the golden hour's dark clouds rimmed in gold
uniform vec3 u_cloudLit;      // the white of the day's banks
uniform vec3 u_cloudDark;     // the golden hour's cloud bodies
uniform vec3 u_cloudRim;      // their gold rims
uniform float u_cloudNight;   // weight of the night's thin drifting wisps
uniform vec3 u_cloudNightCol; // their dark blue-grey
uniform vec3 u_cloudNightLit; // their light near the Eye-moon (its cream glow through them)
uniform vec3 u_eyeDir;        // toward the Eye-moon
uniform float u_eyeRadius;    // its angular radius, radians

float hash31(vec3 p) {
    p = fract(p * vec3(0.1031, 0.1030, 0.0973) + u_starSeed);
    p += dot(p, p.yxz + 33.33);
    return fract((p.x + p.y) * p.z);
}

float vnoise(vec3 p) {
    vec3 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float n000 = hash31(i), n100 = hash31(i + vec3(1, 0, 0)), n010 = hash31(i + vec3(0, 1, 0)), n110 = hash31(i + vec3(1, 1, 0));
    float n001 = hash31(i + vec3(0, 0, 1)), n101 = hash31(i + vec3(1, 0, 1)), n011 = hash31(i + vec3(0, 1, 1)), n111 = hash31(i + vec3(1, 1, 1));
    return mix(mix(mix(n000, n100, f.x), mix(n010, n110, f.x), f.y), mix(mix(n001, n101, f.x), mix(n011, n111, f.x), f.y), f.z);
}

float cloudField(vec3 d, float stretch) {
    vec3 p = vec3(d.x * 3.0 + u_time * 0.004, d.y * stretch, d.z * 3.0);
    return 0.55 * vnoise(p) + 0.3 * vnoise(p * 2.3 + 7.1) + 0.15 * vnoise(p * 5.1 + 3.7);
}

// One layer of the golden hour's clouds, premultiplied: long soft streaks with dark bodies that thin
// out at their edges, and a soft gold rim that fades inward from the edge, brightest on the undersides
// (they face the low Sun) and toward the Sun's side of the sky. No hard outline anywhere.
vec4 goldLayer(vec3 d, float lo, float hi, float scale, float stretch, float seed, float thr, float darkness) {
    float up = d.y;
    float band = smoothstep(lo, lo + 0.05, up) * (1.0 - smoothstep(hi * 0.55, hi, up));
    if (band <= 0.0) return vec4(0.0);
    vec3 q = vec3(d.x * scale + seed, d.y, d.z * scale - seed);
    float n = cloudField(q, stretch);
    float nb = cloudField(q - vec3(0.0, 0.014, 0.0), stretch);        // a touch lower in the sky
    float dens = smoothstep(thr, thr + 0.24, n) * band;
    float densB = smoothstep(thr, thr + 0.24, nb) * band;
    float edge = smoothstep(0.0, 0.25, dens) * (1.0 - smoothstep(0.25, 0.8, dens));
    float under = clamp((dens - densB) * 5.0, 0.0, 1.0);
    vec3 sunH = normalize(vec3(u_sunDir.x, 0.0, u_sunDir.z) + 1e-4);
    float toward = max(dot(normalize(vec3(d.x, 0.0, d.z) + 1e-4), sunH), 0.0);
    float rim = edge * (0.3 + 0.7 * under) * (0.2 + 1.0 * toward * toward);
    float a = dens * darkness;
    vec3 c = u_cloudDark * a + u_cloudRim * rim * 0.85;
    return vec4(c, a);
}

// The clouds, premultiplied: soft white banks low on the horizon by day; at golden hour two layers of
// dark streaks rimmed in gold (the far one low and thin, the near one higher and darker); at night thin
// wisps drifting across the Eye-moon, lit by it.
vec4 clouds(vec3 d) {
    float up = d.y;
    vec4 o = vec4(0.0);
    if (u_cloudDay > 0.001) {
        float band = smoothstep(0.01, 0.05, up) * (1.0 - smoothstep(0.1, 0.24, up));
        float n = cloudField(d, 22.0);
        float dens = clamp((n - 0.5) * 3.0 + band * 0.9 - 0.45, 0.0, 1.0) * band;
        dens = floor(dens * 4.0 + 0.5) / 4.0;
        vec3 c = u_cloudLit * mix(0.82, 1.0, smoothstep(0.0, 0.15, up));
        float a = dens * 0.85 * u_cloudDay;
        o += vec4(c * a, a);
    }
    if (u_cloudGold > 0.001) {
        vec4 far = goldLayer(d, 0.015, 0.16, 0.9, 24.0, 5.0, 0.56, 0.7);
        vec4 near = goldLayer(d, 0.05, 0.34, 0.6, 13.0, 2.0, 0.6, 0.9);
        vec4 g = near + far * (1.0 - near.a);
        o = o * (1.0 - g.a * u_cloudGold) + g * u_cloudGold;
    }
    if (u_cloudNight > 0.001) {
        // thin wisps drifting across the sky, higher than the day's banks, so they pass in front of
        // the Eye-moon; lit by it where they cross its face and glow, dark blue-grey elsewhere
        float band = smoothstep(0.04, 0.14, up) * (1.0 - smoothstep(0.55, 0.85, up));
        vec3 q = vec3(d.x * 0.55 + 11.0 + u_time * 0.0035, d.y * 0.4, d.z * 0.55 - 4.0);
        float n = cloudField(q, 9.0);
        float dens = smoothstep(0.5, 0.74, n) * band;
        dens = floor(dens * 5.0 + 0.5) / 5.0;
        float ang = acos(clamp(dot(d, u_eyeDir), -1.0, 1.0));
        float lit = 1.0 - smoothstep(u_eyeRadius * 0.6, u_eyeRadius * 1.5, ang);
        vec3 c = mix(u_cloudNightCol, u_cloudNightLit, lit);
        float a = dens * mix(0.5, 0.7, lit) * u_cloudNight;
        o = o * (1.0 - a) + vec4(c * a, a);
    }
    return o;
}

void main() {
    vec4 wp = u_invViewProj * vec4(v_uv * 2.0 - 1.0, 1.0, 1.0);
    vec3 d = normalize(wp.xyz / wp.w - u_cameraPos);
    float up = d.y;
    if (u_cloudPass > 0.5) {
        vec4 cl = clouds(d);
        cl *= 1.0 - 0.5 * u_veil;
        o_colour = vec4(cl.rgb, cl.a);
        return;
    }
    vec3 c = mix(u_horizon, u_zenith, smoothstep(-0.02, 0.38, up));

    // stars: one candidate per cell of a 3D grid on the unit sphere
    vec3 g = d * 90.0;
    vec3 cell = floor(g);
    float h = hash31(cell);
    if (h < u_starP) {
        vec3 sp = cell + 0.2 + 0.6 * vec3(hash31(cell + 1.7), hash31(cell + 3.1), hash31(cell + 5.3));
        float dd = length(g - sp);
        float tw = 0.75 + 0.25 * sin(u_time * (1.0 + 4.0 * h / max(u_starP, 1e-4)) + h * 40.0);
        c += vec3(0.9, 0.92, 1.0) * smoothstep(0.32, 0.0, dd) * (0.4 + 1.6 * h / max(u_starP, 1e-4)) * tw * u_detail * u_starVis;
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
        c += u_gGlow[i].rgb * exp(-pow(a / max(u_gGlow[i].w, 1e-3), 2.0)) * 0.5 * u_grahaVis;
        c = mix(c, u_gDisc[i].rgb, disc * u_gDisc[i].a * u_grahaVis);
    }

    // the real Sun: a bright sky about it and its disc
    float sa = acos(clamp(dot(d, normalize(u_sunDir)), -1.0, 1.0));
    c += u_sunGlow * (0.7 * exp(-pow(sa / max(0.14, u_sunRadius * 2.5), 2.0)) + 0.3 * exp(-sa / 0.6));
    // golden hour: a green-yellow glow low over the horizon toward the Sun
    vec3 sh = normalize(vec3(u_sunDir.x, 0.0, u_sunDir.z) + 1e-4);
    c += u_goldGlow * exp(-max(up, 0.0) / 0.07) * smoothstep(-0.03, 0.0, up) * pow(max(dot(normalize(vec3(d.x, 0.0, d.z) + 1e-4), sh), 0.0), 3.0);
    c = mix(c, u_sunDisc, smoothstep(u_sunRadius, u_sunRadius * 0.85, sa) * step(0.001, dot(u_sunDisc, vec3(1.0))));
    c = mix(c, u_overcastCol, u_overcast * 0.6 * smoothstep(-0.1, 0.4, up));

    if (up < 0.0) c *= mix(1.0, u_belowDim, smoothstep(0.0, -0.2, up));
    c *= 1.0 - 0.5 * u_veil;
    o_colour = vec4(c, 0.0);      // alpha is the landmark mask: 0 for the sky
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
  const names = ["ps1_vertex", "hologram_fragment", "metal_sheen", "afterimage_pass", "atmosphere_post", "firmament"];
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
    // the real hour: opts.clock() (default: now) and the observer (opts.observer, else
    // scene.sky.observer, else a longitude from the device's UTC offset at latitude 45)
    this.clock = typeof opts.clock === "function" ? opts.clock : () => new Date();
    this.observerOverride = validObserver(opts.observer);
    this.sun = null;
    this.sunAt = -Infinity;
    this.frame = null;          // the last frame's camera and transforms (regionAt)
    // the view: "dome" (inside, the soul under the firmament) or "full" (the whole globe from
    // outside); the change eases over style.armillary.full_view_seconds of wall-clock time
    this.viewMode = null;
    this.viewEase = { from: 0, to: 0, start: 0, dur: 0 };
    this.viewOverride = opts.view === "full" || opts.view === "dome" ? opts.view : null;
    this.surfaceOverride = {};
    this._buildPrograms(shaders);
    this._defaults();
    this.meshes = {
      body: new Mesh(gl, true), membrane: new Mesh(gl, true), inner: new Mesh(gl, true),
      familiar: new Mesh(gl, true), halo: new Mesh(gl), terrain: new Mesh(gl), plinth: new Mesh(gl), mist: new Mesh(gl),
      domeFixed: new Mesh(gl, false, STROKE_LAYOUT), domeCelestial: new Mesh(gl, false, STROKE_LAYOUT),
      domeGlyphs: new Mesh(gl, true, STROKE_LAYOUT), skyBody: new Mesh(gl), motes: new Mesh(gl, true),
    };
    this.meshes.skyBody.upload(bodySphere(3));
    this.tree = new SoulTree(gl, opts);     // the rise, the circle and the spheres (tree.js)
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
      dome: new Program(gl, withDefines(src.firmament, ["DOME_VS"]), withDefines(src.firmament, ["DOME_FS"]), "dome (firmament DOME_*)"),
      skyBody: new Program(gl, withDefines(src.firmament, ["BODY_VS"]), withDefines(src.firmament, ["BODY_FS"]), "sky bodies (firmament BODY_*)"),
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
    this.formsOpen = this.forms.map((f) => formShape(f.id, lib[f.id] || {}, profile, true));   // arms left out: the raised pose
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
    const size = clamp(get(st, "world_draw_distance", 70) * 2.2, 60, 180);
    this.terrainSize = size;
    this.terrainH = terrainField({
      size, hill: get(st, "world_hill_height", 5), clearing: get(st, "world_clearing_radius", 4), floorY: ground, seed: this.seed % 97,
    });
    this.meshes.terrain.upload(terrainMesh(this.terrainH, get(st, "world_terrain_grid", 40) * 2, size, TERRAIN_OUTER));
    this.meshes.mist.upload(mistCards(get(st, "weather_mist_cards", 6), this.seed, ground));
    this.todTable = timeOfDayTable(st.time_of_day);
    this._sky();
    this._metals();
    this._armillary();
    this.tree.setScene(scene);
    this.sun = null;
  }

  // ------------------------------------------------------------------ observer, hour, armillary

  _now() {
    const d = this.clock();
    if (d instanceof Date && isFinite(d.getTime())) return d;
    const n = new Date(d);
    return isFinite(n.getTime()) ? n : new Date();
  }

  // The viewer's place: setObserver / opts.observer, else scene.sky.observer, else a longitude from
  // the device's UTC offset (15 degrees per hour) at latitude 45.
  observer() {
    const o = this.observerOverride || validObserver(get(this.scene, "sky.observer", null));
    if (o) return { lat: o.lat, lon: o.lon, derived: false };
    const off = -this._now().getTimezoneOffset();
    return { lat: 45, lon: clamp(off / 4, -180, 180), derived: true };
  }

  setObserver(o) {
    this.observerOverride = validObserver(o);
    this.sun = null;
  }

  // The real Sun for the observer and the clock, recomputed every 30 s.
  hour(force = false) {
    const now = typeof performance !== "undefined" ? performance.now() : Date.now();
    if (!force && this.sun && now - this.sunAt < SUN_REFRESH_MS) return this.sun;
    const date = this._now();
    const obs = this.observer();
    const sp = solarPosition(date, obs.lat, obs.lon);
    this.sun = { date, observer: obs, altitude: sp.altitude, azimuth: sp.azimuth, dir: horizonVector(sp.altitude, sp.azimuth), w: hourWeights(sp.altitude) };
    this.sunAt = now;
    return this.sun;
  }

  timeOfDay() {
    const h = this.hour();
    return { sunAltitude: h.altitude, day: h.w.day, golden: h.w.golden, night: h.w.night };
  }

  // style.armillary over the defaults, key by key
  _armConfig(src) {
    const cfg = { ...ARMILLARY };
    if (src && typeof src === "object") {
      for (const k in ARMILLARY) {
        const v = src[k];
        if (typeof ARMILLARY[k] === "string" ? typeof v === "string" && v : isNum(v)) cfg[k] = v;
      }
    }
    cfg.view = cfg.view === "full" ? "full" : "dome";
    cfg.dome_radius = Math.max(TERRAIN_OUTER * 1.5, cfg.dome_radius);
    cfg.full_view_distance = Math.max(1.2, cfg.full_view_distance);
    return cfg;
  }

  _bodyConfig(src) {
    const cfg = { ...SKY_BODIES, eye_moon_offset_deg: SKY_BODIES.eye_moon_offset_deg.slice() };
    if (src && typeof src === "object") {
      for (const k in SKY_BODIES) {
        const v = src[k];
        if (k === "eye_moon_offset_deg") { if (Array.isArray(v) && v.length === 2 && v.every(isNum)) cfg[k] = v.slice(); }
        else if (k === "eye_moon_colour") { if (isHex(v)) cfg[k] = v; }
        else if (k === "eye_moon_anchor") { if (v === "moon" || v === "fixed") cfg[k] = v; }
        else if (typeof SKY_BODIES[k] === "string" ? typeof v === "string" && v : isNum(v)) cfg[k] = v;
      }
    }
    return cfg;
  }

  // scene.armillary (the chart sphere) as the dome of the firmament: stroke meshes for the rings and
  // ticks, discs for the graha orbs, and the glyph set; or rings from sky.frame and the band axis.
  _armillary() {
    const sc = this.scene, st = sc.style || {};
    const cfg = this._armConfig(st.armillary);
    this.armCfg = cfg;
    if (!this.viewMode) this._setViewNow(this.viewOverride || cfg.view);
    const sphere = sc.armillary && Array.isArray(sc.armillary.vertices) ? sc.armillary : null;
    const birth = validObserver(get(sc, "sky.observer", null));
    const lat = birth ? birth.lat : this.observer().lat;
    const pole = sphere && Array.isArray(sphere.celestial_pole) && sphere.celestial_pole.length === 3
      ? norm(sphere.celestial_pole) : norm([-Math.cos(lat * RAD), Math.sin(lat * RAD), 0]);
    this.armPole = pole;
    const glyphs = sphere && sphere.glyphs && typeof sphere.glyphs === "object" ? sphere.glyphs : null;
    this.armGlyphSet = glyphs;
    const m = domeStrokes(sphere, {
      major: cfg.line_width_deg, minor: cfg.minor_width_deg, orbDeg: cfg.orb_size_deg, pole, eclipticPole: this.skyU.u_bandN,
      maxTris: cfg.max_triangles, reserveTris: 2400,
    });
    // graha orbs ride the celestial part, in Astrolog's colours (objects[].astrolog_colour)
    const orbB = new StrokeBuilder();
    for (const o of m.orbs) orbB.disc(o.pos, o.r, isHex(o.colour) ? hexToLinear(o.colour) : null, W_ORB);
    const orbG = orbB.build();
    const cel = {};
    for (const k of ["pos", "other", "corner", "colour", "line"]) {
      cel[k] = new Float32Array(m.celestial[k].length + orbG[k].length);
      cel[k].set(m.celestial[k]); cel[k].set(orbG[k], m.celestial[k].length);
    }
    this.meshes.domeFixed.upload(m.fixed);
    this.meshes.domeCelestial.upload(cel);
    this.armPick = m.pick;
    this.armOrbs = m.orbs;
    this.armLineTris = m.tris + orbG.tris;
    // the ecliptic frame for the sign glyphs: the sphere's own (lon0, lon90, pole), else the sky band
    const E = sphere && sphere.ecliptic;
    if (E && [E.lon0, E.lon90, E.pole].every((v) => Array.isArray(v) && v.length === 3)) {
      this.armEcl = { lon0: norm(E.lon0), lon90: norm(E.lon90), pole: norm(E.pole) };
    } else {
      const N = this.skyU.u_bandN, U = this.skyU.u_bandU, Wd = this.skyU.u_bandW, l0 = -this.skyU.u_lon0 * RAD;
      const lon0 = add(scale(U, Math.cos(l0)), scale(Wd, Math.sin(l0)));
      this.armEcl = { lon0, lon90: cross(N, lon0), pole: N };
    }
    // the sign glyphs to draw: one per sign label (kind "sign", index 0-11), else all twelve
    const idx = new Set();
    for (const l of (sphere && Array.isArray(sphere.labels) ? sphere.labels : [])) {
      if (l && l.kind === "sign" && Number.isInteger(l.index) && l.index >= 0 && l.index < 12) idx.add(l.index);
    }
    this.armSigns = idx.size ? [...idx].sort((x, y) => x - y) : [...Array(12).keys()];
    this.armGlyphKey = null;
    this.armGlyphPick = [];
    this.armTris = this.armLineTris;
    // the moment the sphere shows: its birth time when the scene gives one, else the start of the
    // scene's as-of day (UTC); the celestial part turns from there at the sidereal rate
    const t0 = Date.parse((sphere && (sphere.birth_utc || sphere.utc)) || "");
    const asOf = Date.parse(String(sc.as_of || "").slice(0, 10) + "T00:00:00Z");
    this.armEpoch = isFinite(t0) ? { date: new Date(t0), lon: birth ? birth.lon : null }
      : { date: isFinite(asOf) ? new Date(asOf) : new Date(), lon: null };
    this.bodyCfg = this._bodyConfig(st.sky_bodies);
    this._bodySurfaces();
  }

  // The glyphs (scene.armillary.glyphs): the sign glyphs riding the zodiac band at each sign's centre,
  // just off the ecliptic on the side nearer the zenith, and the graha glyphs beside their orbs on the
  // other side, laid in the observer's frame for the sky's present turn, each upright for a viewer at
  // the centre (its up toward the zenith). In the dome view no glyph is shorter than min_glyph_px /
  // min_graha_glyph_px internal pixels (degPerPx: the dome lens's degrees per pixel of a 270-line frame), and no
  // two overlap: a graha glyph that would touch another steps further out from the band. Seen from
  // outside (the full view), the near side's glyphs are mirrored back so they read. Re-laid when the
  // sky has turned GLYPH_RESPIN_DEG, the camera crosses the sphere or the pixel floor changes.
  _layGlyphs(spin, eyeUnit, degPerPx = 0) {
    const G = this.armGlyphSet;
    if (!G) { this.armTris = this.armLineTris; return; }
    const outside = len(eyeUnit) > 1;
    const R = M4.rotAxis(this.armPole, spin);
    const rot = (v) => { const r = M4.xform(R, [v[0], v[1], v[2], 0]); return [r[0], r[1], r[2]]; };
    const cfg = this.armCfg, minor = cfg.minor_width_deg;
    const signDeg = Math.max(cfg.glyph_size_deg, cfg.min_glyph_px * degPerPx);
    const grahaDeg = Math.max(cfg.graha_glyph_size_deg, cfg.min_graha_glyph_px * degPerPx);
    const Z = [0, 1, 0];
    const tangentUp = (c, alt) => {
      let u = sub(Z, scale(c, dot(Z, c)));
      if (len(u) < 0.05) u = sub(alt, scale(c, dot(alt, c)));
      return norm(u);
    };
    const toward = (p, dir, deg) => norm(add(p, scale(dir, Math.tan(deg * RAD))));
    const apart = (a, b) => Math.acos(clamp(dot(a, b), -1, 1)) / RAD;
    const items = [];
    const ecl = this.armEcl, eP = rot(ecl.pole);
    const signs = G.signs && typeof G.signs === "object" ? G.signs : {};
    const sCol = G.sign_colours && typeof G.sign_colours === "object" ? G.sign_colours : {};
    // the side of the band toward the zenith, at a point on the ecliptic
    const zSide = (p) => {
      const side = norm(sub(eP, scale(p, dot(eP, p))));
      return dot(side, tangentUp(p, eP)) >= 0 ? side : scale(side, -1);
    };
    for (const i of this.armSigns) {
      const lines = signs[String(i + 1)];
      if (!Array.isArray(lines)) continue;
      const L = (15 + 30 * i) * RAD;
      const p = norm(rot(add(scale(ecl.lon0, Math.cos(L)), scale(ecl.lon90, Math.sin(L)))));
      const c = toward(p, zSide(p), signDeg * 0.5 + 1.2);
      items.push({ lines, c, size: signDeg, col: isHex(sCol[String(i + 1)]) ? hexToLinear(sCol[String(i + 1)]) : null });
    }
    // the grahas in order along the band; each glyph just off its orb on the side away from the signs,
    // stepping outward (and a little along the band) until it clears every glyph already placed
    const objs = G.objects && typeof G.objects === "object" ? G.objects : {};
    const orbs = (this.armOrbs || []).filter((o) => Array.isArray(objs[o.name])).map((o) => ({ o, p: rot(o.pos) }));
    for (const { o, p } of orbs) {
      const away = scale(zSide(p), -1);
      const along = norm(cross(away, p));
      let c = null;
      for (let k = 0; k < 8 && !c; k++) {
        for (const s of k ? [1, -1] : [0]) {
          const cand = toward(toward(p, away, o.r + grahaDeg * (0.75 + 1.1 * k)), along, s * grahaDeg * 0.6 * k);
          if (items.every((it) => apart(cand, it.c) > 0.66 * (it.size + grahaDeg))) { c = cand; break; }
        }
      }
      items.push({ lines: objs[o.name], c: c || toward(p, away, o.r + grahaDeg * 0.75), size: grahaDeg, col: isHex(o.colour) ? hexToLinear(o.colour) : null });
    }
    const flips = items.map((it) => (outside && dot(it.c, eyeUnit) > dot(it.c, it.c) ? 1 : 0));
    const key = flips.join("") + ":" + signDeg.toFixed(3) + ":" + grahaDeg.toFixed(3);
    if (this.armGlyphKey && this.armGlyphKey.key === key && Math.abs(spin - this.armGlyphKey.spin) < GLYPH_RESPIN_DEG * RAD) return;
    const b = new StrokeBuilder();
    const pick = [];
    items.forEach((it, n) => {
      const up = tangentUp(it.c, eP);
      let right = norm(cross(it.c, up));
      if (flips[n]) right = scale(right, -1);
      glyphStrokes(b, it.lines, it.c, right, up, it.size, minor, it.col, W_GLYPH);
      pick.push({ c: it.c, r: Math.tan(it.size * 0.6 * RAD) });
    });
    this.meshes.domeGlyphs.upload(b.build());
    this.armGlyphPick = pick;
    this.armGlyphKey = { key, spin };
    this.armTris = this.armLineTris + b.tris;
  }

  // the surface maps of the sky bodies, from their painters (style.sky_bodies.*_surface, or
  // setBodySurface): an equirectangular RGBA map each, sampled NEAREST
  _bodySurfaces() {
    const gl = this.gl;
    this.bodyTex = this.bodyTex || {};
    this.bodyLayout = this.bodyLayout || {};
    const B = this.bodyCfg;
    // a sphere map is w x h (equirectangular); a painter with layout "face" paints its own size square
    const make = (name, def, w, h, opts) => {
      const o = this.surfaceOverride[name];
      let data = null, tw = w, th = h, layout = "sphere";
      if (o && o.data instanceof Uint8Array && o.width * o.height * 4 === o.data.length) {
        data = o.data; tw = o.width; th = o.height; layout = o.layout === "face" ? "face" : "sphere";
      } else {
        const painter = typeof o === "function" ? o : BODY_PAINTERS[typeof o === "string" ? o : B[name + "_surface"]] || BODY_PAINTERS[def];
        if (painter.layout === "face") { layout = "face"; tw = th = painter.size || 256; }
        data = painter(tw, th, this.seed, opts);
      }
      if (this.bodyTex[name]) gl.deleteTexture(this.bodyTex[name]);
      // NEAREST within a level, the level picked for the size on screen: crisp texels, no shimmer
      this.bodyTex[name] = texture(gl, tw, th, { data, wrap: layout === "face" ? gl.CLAMP_TO_EDGE : gl.REPEAT, mipmap: true, filter: gl.NEAREST });
      this.bodyLayout[name] = layout;
    };
    make("moon", "moon", 48, 24, {});
    make("eye_moon", "eye", 384, 192, { colour: B.eye_moon_colour, engraving: B.eye_moon_engraving });
  }

  // Swap a sky body's surface: body "moon" | "eye_moon"; surface a painter name (geometry.js
  // BODY_PAINTERS), a painter function (w, h, seed, opts) -> RGBA bytes, or {width, height, data};
  // a sphere map (equirectangular) unless the painter's .layout, or the object's layout, is "face":
  // a square map of the face as seen, x right and y up, the disc touching its edges.
  // null returns to style.sky_bodies' choice.
  setBodySurface(body, surface) {
    if (body !== "moon" && body !== "eye_moon") return;
    if (surface === null || surface === undefined) delete this.surfaceOverride[body];
    else this.surfaceOverride[body] = surface;
    if (this.scene) this._bodySurfaces();
  }

  // The real Moon for the observer and the clock (with the Sun, every 30 s), its phase from the real
  // Sun, and the Eye-moon: beside the Moon at style.sky_bodies.eye_moon_offset_deg (+x right, +y up)
  // when eye_moon_anchor is "moon", or held in view off the camera's forward axis when it is "fixed".
  skyBodies() {
    const h = this.hour();
    const cfg = this.bodyCfg || SKY_BODIES;
    if (!h.moonBody) {
      const obs = h.observer, date = h.date;
      const mp = lunarPosition(date, obs.lat, obs.lon);
      const md = horizonVector(mp.altitude, mp.azimuth);
      const cosE = clamp(dot(md, h.dir), -1, 1);
      const elong = ((mp.lambda - solarLongitude(date)) % 360 + 360) % 360;
      const moonR = cfg.moon_diameter_deg / 2;
      h.moonBody = {
        altitude: mp.altitude, azimuth: mp.azimuth, dir: md, radius_deg: moonR, visible: mp.altitude > -moonR,
        illumination: (1 - cosE) / 2, waxing: elong < 180, elongation: Math.acos(cosE) / RAD, distance_earth_radii: mp.distance,
      };
    }
    const moon = h.moonBody;
    // the frame the offsets are measured in: about the Moon, or about the camera's forward axis
    const fixed = cfg.eye_moon_anchor === "fixed";
    let ref = moon.dir;
    let ox = cfg.eye_moon_offset_deg[0], oy = cfg.eye_moon_offset_deg[1];
    if (fixed) {
      const f = this.camFwd || [0, 0, -1];
      ref = len([f[0], 0, f[2]]) > 1e-3 ? f : [0, f[1], -1];
      ox = cfg.eye_moon_fixed_az_offset_deg; oy = cfg.eye_moon_fixed_alt_deg;
    }
    ref = norm(ref);
    let up = sub([0, 1, 0], scale(ref, ref[1]));
    if (len(up) < 1e-3) up = [1, 0, 0];
    up = norm(up);
    const right = norm(cross(ref, up));
    // "fixed": turned about the zenith, then raised, from the forward axis (az, alt offsets);
    // "moon": the offsets laid flat across the sky about the Moon (+x right, +y up)
    let ed;
    if (fixed) {
      const a = ox * RAD, e = oy * RAD;
      const horiz = add(scale(ref, Math.cos(a)), scale(right, Math.sin(a)));
      const tilt = Math.asin(clamp(ref[1], -1, 1)) + e;
      const hz = norm([horiz[0], 0, horiz[2]]);
      ed = norm(add(scale(hz, Math.cos(tilt)), [0, Math.sin(tilt), 0]));
    } else {
      ed = norm(add(ref, add(scale(right, Math.tan(ox * RAD)), scale(up, Math.tan(oy * RAD)))));
    }
    const ealt = Math.asin(clamp(ed[1], -1, 1)) / RAD;
    const eaz = ((Math.atan2(-ed[2], -ed[0]) / RAD) + 360) % 360;
    const eyeR = cfg.eye_moon_diameter_deg / 2;
    return {
      moon,
      eye_moon: { altitude: ealt, azimuth: eaz, dir: ed, radius_deg: eyeR, visible: ealt > -eyeR, illumination: (1 - dot(ed, h.dir)) / 2, anchor: fixed ? "fixed" : "moon" },
    };
  }

  // ------------------------------------------------------------------ the view

  _setViewNow(v) {
    this.viewMode = v === "full" ? "full" : "dome";
    const k = this.viewMode === "full" ? 1 : 0;
    this.viewEase = { from: k, to: k, start: 0, dur: 0 };
  }

  // linear progress of the view change, 0 dome .. 1 full
  _viewProgress() {
    const e = this.viewEase;
    if (e.dur <= 0) return e.to;
    const now = typeof performance !== "undefined" ? performance.now() : Date.now();
    return lerp(e.from, e.to, clamp((now - e.start) / e.dur, 0, 1));
  }

  // "dome": the soul under the firmament; "full": the camera eases out to full_view_distance x
  // dome_radius and looks at the whole globe from outside; immediate skips the easing.
  setView(v, immediate = false) {
    v = v === "full" ? "full" : "dome";
    const cur = this._viewProgress();
    this.viewMode = v;
    const to = v === "full" ? 1 : 0;
    const secs = this.armCfg ? this.armCfg.full_view_seconds : ARMILLARY.full_view_seconds;
    const dur = immediate ? 0 : Math.max(0, secs) * 1000 * Math.abs(to - cur);
    this.viewEase = { from: cur, to, start: typeof performance !== "undefined" ? performance.now() : Date.now(), dur };
  }

  view() { return this.viewMode || "dome"; }

  // Sidereal turn of the celestial sphere since its epoch, radians about the pole (the sky turns
  // westward: a negative right-handed rotation about the north celestial pole).
  _armSpin(obs) {
    if (this.armCfg.spin !== "sidereal") return 0;
    const now = this._now();
    const lonNow = obs.lon, lon0 = this.armEpoch.lon ?? obs.lon;
    const deg = gmstDeg(now) + lonNow - (gmstDeg(this.armEpoch.date) + lon0);
    return -(((deg % 360) + 360) % 360) * RAD;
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
    // the plinth stone: slate blue-teal in quantised shades, veined with dusky rose-brown accents
    const SLATE = [86, 112, 122], ROSE = [128, 88, 84];
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const v = 0.55 + 0.3 * noise3(x * 0.4, y * 0.4, 2) + 0.15 * noise3(x * 1.3, y * 1.3, 9);
      const q = 0.55 + 0.45 * Math.floor(clamp(v, 0, 1) * 8) / 8;
      const vein = Math.abs(noise3(x * 0.23, y * 0.31, 21) + 0.35 * noise3(x * 0.9, y * 0.9, 4)) < 0.09 ? 1 : 0;
      const c = vein ? ROSE : SLATE;
      data.set([c[0] * q * 1.25, c[1] * q * 1.25, c[2] * q * 1.25].map((u) => Math.min(255, u)).concat(255), (y * n + x) * 4);
      const dx = (x + 0.5) / n - 0.5, dy = (y + 0.5) / n - 0.5;
      const a = clamp(1 - Math.hypot(dx * 1.6, dy * 2.2) * 2, 0, 1) * (0.6 + 0.4 * noise3(x * 0.3, y * 0.3, 5));
      mist.set([255, 255, 255, Math.floor(a * 255)], (y * n + x) * 4);
    }
    this.worldTex = texture(gl, n, n, { data, wrap: gl.REPEAT });
    // the land: earth, moss, grass and dry grass in patches, 16 colours, nearest
    const GROUND = [[58, 46, 33], [74, 58, 40], [52, 70, 36], [66, 88, 42], [86, 104, 50], [104, 98, 58], [44, 56, 32], [92, 80, 54]];
    const ground = new Uint8Array(n * n * 4);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const patch = 0.5 + 0.5 * noise3(x * 0.22, y * 0.22, 11);
      const fine = 0.5 + 0.5 * noise3(x * 0.9, y * 0.9, 17);
      const k = clamp(Math.floor((patch * 0.7 + fine * 0.3) * GROUND.length), 0, GROUND.length - 1);
      const shade = 0.82 + 0.18 * Math.floor(fine * 2) ;
      const c = GROUND[k];
      ground.set([c[0] * shade, c[1] * shade, c[2] * shade, 255], (y * n + x) * 4);
    }
    this.groundTex = texture(gl, n, n, { data: ground, wrap: gl.REPEAT });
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
      if (g === "Moon") continue;       // the real Moon is drawn at its real place (sky bodies)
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
    gl.bindFramebuffer(gl.FRAMEBUFFER, T.final.fb);     // the garden's mark is drawn on the graded picture, behind what the land hides
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, T.scene.depth, 0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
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

  // raised 0..1: the hanging arms drawn in, as armMesh takes them over
  _bodyRadii(level, e, t, raised = 0) {
    const { dirs } = icosphere(level);
    const sample = (key, fns) => {
      if (!this.formCache.has(key)) this.formCache.set(key, fns.map((fn) => Float32Array.from(dirs.map((d) => fn(d)))));
      return this.formCache.get(key);
    };
    let shapes = sample(level, this.forms.map((f) => f.fn));
    if (raised > 0) {
      const open = sample("open" + level, this.formsOpen);
      shapes = shapes.map((s, i) => s.map((r, k) => lerp(r, open[i][k], raised)));
    }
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

  // camera-facing specks, deterministic per scene: drift with style.weather_wind inside a box around
  // the soul, bob gently, about MOTE_PX internal pixels across
  _motes(n, t, eye, view, P, res, fovy) {
    const b = new TriBuilder();
    const R = rng(this.seed ^ 0x6d6f7465);
    const right = [view[0], view[4], view[8]], up = [view[1], view[5], view[9]];
    const wind = Array.isArray(P.weather_wind) ? P.weather_wind : [0.3, 0.05];
    const box = 11, pxPerUnit = res[1] / (2 * Math.tan(fovy / 2));
    const wrap = (x) => ((((x + box) % (2 * box)) + 2 * box) % (2 * box)) - box;
    for (let i = 0; i < n; i++) {
      const x0 = R() * 2 * box - box, z0 = R() * 2 * box - box, h = R() * 3.5, ph = R() * 6.283, sp = 0.6 + R() * 0.8;
      const p = [wrap(x0 + wind[0] * t * sp), this.ground + 0.2 + h + 0.25 * Math.sin(t * 0.7 * sp + ph), wrap(z0 + wind[1] * t * sp + 0.15 * Math.sin(t * 0.3 + ph))];
      const d = Math.hypot(p[0] - eye[0], p[1] - eye[1], p[2] - eye[2]);
      if (d < 0.6) continue;
      const s = (MOTE_PX * 0.5 * d) / pxPerUnit;
      const r = scale(right, s), u = scale(up, s);
      b.quad(sub(sub(p, r), u), sub(add(p, r), u), add(add(p, r), u), add(sub(p, r), u), { edge: 0 });
    }
    return b.build();
  }

  // the right arm at rest that the raised pose starts from: the figure's own, or, for a form without
  // arms, one drawn in at its side
  _arm() {
    const f = this.forms[0].fn;
    if (f.arm) return f.arm;
    const d = norm([1, 0.3, 0]), r = Math.min(f(d), 1) * 0.8;
    return { shoulder: scale(d, r), hand: [d[0] * r, d[1] * r - 0.3, 0.12] };
  }

  // ------------------------------------------------------------------ picking

  // What lies under a point of the page (client coordinates): 'familiar', 'form' (the soul's
  // body), 'metal' (near the soul's silhouette, where the planetary sheen lives), 'armillary' (the
  // dome's rings, ticks, orbs and glyphs, where they show), 'moon' and 'eye_moon' (the sky bodies),
  // 'base' (ground, plinth and hills: anything below the land's horizon), 'sky', or null when the
  // point is off the picture or nothing has been drawn yet. Uses the last frame's geometry.
  // The familiar reads 'anima', 'animus' or 'both' when scene.tree.figure names it. With the soul
  // risen: 'sefirah:<id>' (the nearest sphere within a fingertip) and 'path:<a>-<b>', and the soul
  // itself reads as the figure when its form is that figure.
  regionAt(clientX, clientY) {
    try {
      return this._regionAt(clientX, clientY);
    } catch (e) {
      return null;
    }
  }

  _regionAt(clientX, clientY) {
    const v = this.frame;
    if (!v || !this.scene) return null;
    const canvas = this.canvas;
    const rect = typeof canvas.getBoundingClientRect === "function" ? canvas.getBoundingClientRect() : { left: 0, top: 0, width: canvas.width, height: canvas.height };
    if (!rect.width || !rect.height) return null;
    const cx = (clientX - rect.left) * (canvas.width / rect.width);
    const cy = canvas.height - (clientY - rect.top) * (canvas.height / rect.height);
    const [dx, dy, dw, dh] = v.box;
    if (cx < dx || cy < dy || cx > dx + dw || cy > dy + dh) return null;
    const [W, H] = v.res;
    const px = ((cx - dx) / dw) * W, py = ((cy - dy) / dh) * H;           // internal pixels, origin bottom-left
    const project = (p) => {
      const c = M4.xform(v.vp, [p[0], p[1], p[2], 1]);
      return c[3] > 1e-4 ? [(c[0] / c[3] * 0.5 + 0.5) * W, (c[1] / c[3] * 0.5 + 0.5) * H, c[3]] : null;
    };
    const pxPerUnitAt = (w) => H / (2 * Math.tan(v.fovy / 2) * w);

    const fig = this.tree.figure, cssPx = (W / dw) * (canvas.width / rect.width);
    const sphere = this.tree.sphereAt(project, px, py, cssPx);
    if (sphere) return sphere;
    // the familiar, then the soul: inside its silhouette is the form, the rim band is the metal
    if (this.famModel && this.famG && hitMesh(this.famG.position, this.famModel, project, px, py, 1)) return fig && fig.familiar ? fig.name : "familiar";
    const path = this.tree.pathAt(project, px, py, cssPx, segDist);
    if (path) return path;
    const soulG = v.membraneW > v.bodyW && this.membraneG ? this.membraneG : this.bodyG;
    const soulM = soulG === this.membraneG ? v.membraneModel : v.bodyModel;
    if (soulG && v.risen) {
      if (hitMesh(soulG.position, soulM, project, px, py, 1) || (this.armG && hitMesh(this.armG.position, v.bodyModel, project, px, py, 1))) return fig && fig.form ? fig.name : "form";
    } else if (soulG) {
      if (hitMesh(soulG.position, soulM, project, px, py, 0.82)) return "form";
      if (hitMesh(soulG.position, soulM, project, px, py, 1.12)) return "metal";
    }

    // the view ray, and where it meets the land
    const near = M4.xform(v.invVP, [(px / W) * 2 - 1, (py / H) * 2 - 1, -1, 1]);
    const far = M4.xform(v.invVP, [(px / W) * 2 - 1, (py / H) * 2 - 1, 1, 1]);
    const o = [near[0] / near[3], near[1] / near[3], near[2] / near[3]];
    const dir = norm(sub([far[0] / far[3], far[1] / far[3], far[2] / far[3]], o));
    const landT = this._landHit(o, dir);

    // the sky bodies (directions; they hang inside the dome, beyond the land)
    const body = () => {
      if (!v.bodies) return null;
      for (const k of ["moon", "eye_moon"]) {
        const b = v.bodies[k];
        if (b.visible && Math.acos(clamp(dot(dir, b.dir), -1, 1)) < b.radius_deg * RAD * 1.1) return k;
      }
      return null;
    };
    // the dome: near any of its visible lines, orbs or glyphs. From inside, the land and the sky
    // bodies stand in front of it; from outside, it passes in front of the land where it is nearer.
    const arm = this._armillaryHit(v, project, pxPerUnitAt, px, py);
    if (v.domeInside) {
      if (landT < Infinity) return "base";
      const bk = body();
      if (bk) return bk;
      if (arm !== null) return "armillary";
    } else {
      if (arm !== null && arm < landT) return "armillary";
      if (landT < Infinity) return "base";
      const bk = body();
      if (bk) return bk;
    }
    if (dir[1] < 0 && v.full < 0.5) return "base";
    return "sky";
  }

  // distance along a ray to the land (terrain height field, plinth top), or Infinity
  _landHit(o, dir) {
    if (!this.terrainH) return Infinity;
    const pr = get(this.scene, "style.world_plinth.radius", 1.6) || 1.6;
    if (dir[1] < -1e-4) {
      const tp = (this.floorTop - o[1]) / dir[1];
      if (tp > 0 && Math.hypot(o[0] + dir[0] * tp, o[2] + dir[2] * tp) < pr) return tp;
    }
    // march only where the ray is over the land (inside the cylinder of radius TERRAIN_OUTER)
    const a = dir[0] * dir[0] + dir[2] * dir[2], bq = o[0] * dir[0] + o[2] * dir[2];
    const cq = o[0] * o[0] + o[2] * o[2] - TERRAIN_OUTER * TERRAIN_OUTER;
    let t0 = 0, t1 = Infinity;
    if (a > 1e-12) {
      const disc = bq * bq - a * cq;
      if (disc < 0) return Infinity;
      const sq = Math.sqrt(disc);
      t0 = Math.max(0, (-bq - sq) / a); t1 = (-bq + sq) / a;
      if (t1 <= 0) return Infinity;
    } else if (cq > 0) return Infinity;
    let t = t0 + 0.05, prev = t0;
    while (t < t1) {
      const p = add(o, scale(dir, t));
      if (p[1] < this.terrainH(p[0], p[2])) {
        let lo = prev, hi = t;
        for (let i = 0; i < 8; i++) {
          const m = (lo + hi) / 2, q = add(o, scale(dir, m));
          if (q[1] < this.terrainH(q[0], q[2])) hi = m; else lo = m;
        }
        return (lo + hi) / 2;
      }
      prev = t;
      const h = Math.hypot(p[0], p[2]);
      t += 0.05 + Math.min(t - t0, h) * 0.02 + (h > TERRAIN_OUTER * 0.5 ? 1 : 0);
    }
    return Infinity;
  }

  // distance along the view ray of the dome part under (px, py), or null. Only the parts that show
  // count: above the horizon fade in the dome view.
  _armillaryHit(v, project, pxPerUnitAt, px, py) {
    if (!this.armPick) return null;
    const R = v.armR;
    const minAlt = v.full > 0.5 ? -1 : Math.sin(Math.max(1, v.fade * 0.2) * RAD);
    let best = null;
    const consider = (w) => { if (best === null || w < best) best = w; };
    const test = (list, M) => {
      for (const [A, B, wDeg] of list) {
        const pa = M4.xform(M, [A[0], A[1], A[2], 1]), pb = M4.xform(M, [B[0], B[1], B[2], 1]);
        if ((pa[1] + pb[1]) / (2 * R) < minAlt) continue;
        const a = project(pa), b = project(pb);
        if (!a || !b) continue;
        const tol = Math.max(3, wDeg * RAD * R * pxPerUnitAt((a[2] + b[2]) / 2) + 2);
        const d = segDist(px, py, a, b);
        if (d.dist < tol) consider(lerp(a[2], b[2], d.t));
      }
    };
    test(this.armPick.fixed, v.armFixedM);
    test(this.armPick.celestial, v.armCelM);
    const disc = (p, rUnit) => {
      if (p[1] / R < minAlt) return;
      const c = project(p);
      if (!c) return;
      const r = Math.max(4, rUnit * R * pxPerUnitAt(c[2]));
      if (Math.hypot(px - c[0], py - c[1]) < r) consider(c[2]);
    };
    for (const ob of this.armOrbs || []) disc(M4.xform(v.armCelM, [ob.pos[0], ob.pos[1], ob.pos[2], 1]), Math.max(ob.r * RAD * 1.5, 0.004));
    for (const g of this.armGlyphPick || []) disc(M4.xform(v.armFixedM, [g.c[0], g.c[1], g.c[2], 1]), g.r);
    return best;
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
    let res = Array.isArray(P.internal_res) ? P.internal_res.map((x) => Math.max(32, Math.round(x))) : [480, 270];
    // the soul's rise (tree.js): this frame's pose, all 0 at rest. Risen, a coarse picture is drawn with
    // enough lines to read the circle and the spheres
    const pose = this.tree.begin();
    this.tree.keepPicture(this.targets, (w, h) => new Target(gl, w, h));
    if (pose.p > 0 && res[1] < TREE_LINES) res = [Math.round(res[0] * TREE_LINES / res[1]), TREE_LINES];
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
    const AR = this.armCfg;
    const R = AR.dome_radius;
    // the view: 0 inside the dome .. 1 the whole globe from outside (eased)
    const F = easeInOut(this._viewProgress());
    const blackout = F === 0 && pose.p === 0 && P.cam_cut_interval_s > 0 && cut > 0 && (t % P.cam_cut_interval_s) < dt * (P.cut_blackout_frames || 1) ? 1 : 0;
    const A = { regard: [0, 6, 1], icon: [0, -6, 0.92], witness: [32, 12, 1.2], profile: [78, 4, 1], over: [18, 30, 1.1] }[angle] || [0, 6, 1];
    const dist0 = (P.cam_distance || 4.5) * A[2];
    const drift = Math.sin(t * 0.05) * 20 * Math.min(1, (P.cam_drift_deg_s || 1) / 2);
    const yaw = isNum(P.cam_yaw_deg) ? P.cam_yaw_deg : 0;
    const az0 = (lerp(A[0], 0, F) + drift + yaw) * RAD;
    // the dome view turns toward the visible celestial pole (where the house circles converge), by
    // the sine of the pole's bearing off the camera's forward [-sin az, -cos az]: the whole turn
    // with the pole abeam, none with it ahead or behind; continuous, so the drift never jumps
    const vPole = this.armPole ? (this.armPole[1] < 0 ? scale(this.armPole, -1) : this.armPole) : [0, 1, 0];
    const pH = len([vPole[0], 0, vPole[2]]) > 1e-3 ? norm([vPole[0], 0, vPole[2]]) : [0, 0, 0];
    const abeam = -Math.cos(az0) * pH[0] + Math.sin(az0) * pH[2];
    const az = az0 + abeam * clamp(AR.dome_turn_deg, 0, 90) * RAD * (1 - F);
    this.openAz = -pH[0] * clamp(AR.dome_turn_deg, 0, 90) * RAD;      // az of the opening shot (regard, t = 0): the garden faces it
    const el0 = A[1] * RAD;
    // inside: the soul in the lower middle of the frame, the camera aimed a little above its centre
    const eyeDome = [Math.sin(az) * Math.cos(el0) * dist0, 0.1 + Math.sin(el0) * dist0, Math.cos(az) * Math.cos(el0) * dist0];
    // aimed a little above the soul's centre, then lifted by dome_pitch_deg toward the vault
    const aim0 = [0, CAM_AIM_Y, 0];
    const f0 = norm(sub(aim0, eyeDome)), dAim = len(sub(aim0, eyeDome));
    const pitch = clamp(AR.dome_pitch_deg, -30, 45) * RAD;
    const pr = norm(cross(f0, [0, 1, 0])), pu = cross(pr, f0);
    const atDome = add(eyeDome, scale(add(scale(f0, Math.cos(pitch)), scale(pu, Math.sin(pitch))), dAim));
    // out: the same bearing, raised to full_view_elevation_deg, full_view_distance radii from the
    // centre; the distance eases geometrically so the pull-back feels even
    const rel0 = sub(eyeDome, atDome), d0 = len(rel0);
    const elD = Math.asin(clamp(rel0[1] / d0, -1, 1));
    const camDist = Math.exp(lerp(Math.log(d0), Math.log(AR.full_view_distance * R), F));
    const camEl = lerp(elD, AR.full_view_elevation_deg * RAD, F);
    let at = scale(atDome, 1 - F);
    let eye = F > 0 ? add(at, [Math.sin(az) * Math.cos(camEl) * camDist, Math.sin(camEl) * camDist, Math.cos(az) * Math.cos(camEl) * camDist]) : eyeDome;
    // the dome view opens wide so the vault fills the frame; the full view keeps the stage's lens
    let fovy = lerp(clamp(AR.dome_fov_deg, 20, 100), P.cam_fov_deg || 50, F) * RAD;
    let fogBack = 0;                         // how much farther than its stage's distance the camera stands
    if (pose.cam > 0) {
      const C = this.tree.camera(az, W, H, this.canvas.width, this.canvas.height, this.opts.fit === "cover");
      eye = add(scale(eye, 1 - pose.cam), scale(C.eye, pose.cam));
      at = add(scale(at, 1 - pose.cam), scale(C.at, pose.cam));
      fovy = lerp(fovy, C.fov, pose.cam);
      fogBack = Math.max(0, C.dist - dist0) * pose.cam;
    }
    const view = M4.lookAt(eye, at, [0, 1, 0]);
    this.camFwd = norm(sub(at, eye));
    const near = Math.max(0.05, camDist * 0.0025), far = len(eye) + R * 1.1;
    const proj = M4.persp(fovy, W / H, near, far);
    const vp = M4.mul(proj, view);
    const invVP = M4.invert(vp);

    // ---- the hour: the real Sun's place for the observer and the clock, three palettes blended
    const hour = this.hour();
    const w = hour.w;
    const tod = blendHour(this.todTable, w);
    const overcast = clamp(P.weather_overcast ?? 0, 0, 1);

    // ---- lights. By day and at golden hour the key is the Sun at its real direction (held a hair
    // above the horizon as it sets, so the land is grazed rather than lit from below); at night
    // it is the Moon (the real one; sky.light.accent.dir while it is down) scaled by its illumination. The key fades out across
    // the middle of twilight, where it changes from one to the other.
    const L = get(sc, "sky.light", {});
    const accDir = norm(get(L, "accent.dir", [-0.5, 0.3, -0.5]));
    const sunLit = norm([hour.dir[0], Math.max(hour.dir[1], 0.035), hour.dir[2]]);
    // the night key: the real Moon while it is up (held a hair above the horizon like the Sun),
    // sky.light.accent while it is down, crossing over as it rises or sets
    const moonB = this.skyBodies().moon;
    const moonUp = smooth(-1, 4, moonB.altitude);
    const moonLit = norm([moonB.dir[0], Math.max(moonB.dir[1], 0.035), moonB.dir[2]]);
    const nightMix = add(scale(accDir, 1 - moonUp), scale(moonLit, moonUp));
    const nightDir = len(nightMix) > 1e-3 ? norm(nightMix) : moonLit;
    const keyDir = w.night < 0.5 ? sunLit : nightDir;
    const illum = lerp(clamp(get(sc, "sky.moon.illumination", 1) ?? 1, 0, 1), moonB.illumination, moonUp);
    const flicker = clamp(get(L, "key.flicker", 0) || 0, 0, 1);
    const flick = 1 + flicker * 0.35 * noise3(t * 2.3, 0.5, (this.seed % 17) + 0.5);
    const keyI = tod.key_intensity * lerp(1, 0.15 + 0.85 * illum, w.night) * smooth(0, 0.3, Math.abs(w.night - 0.5))
      * (1 - 0.7 * overcast) * flick;
    const sunCol = scale(tod.key_colour, keyI);                     // radiance on the world
    const keyCol = scale(sunCol, 0.45);                             // and on the soul (Gouraud)
    const rimCol = hexToLinear(get(L, "rim.colour", "#8fb9b5"), get(L, "rim.intensity", 0.4) * 1.6);
    const accCol = hexToLinear(get(L, "accent.colour", "#6b6f80"), get(L, "accent.intensity", 0.3) * 1.6 * (1 - 0.6 * w.night));
    const halo = hexToLinear(P.halo_colour || "#e0c36c");
    const selfLight = P.selflight ?? 0.4;
    const fogMid = (() => {
      const md = get(sc, "sky.dasha.md_halo", null);
      return md && isHex(md.colour) ? mix3(tod.fog_mid, hexToLinear(md.colour), 0.15) : tod.fog_mid;
    })();

    // ---- the dome of the firmament: colour, glow and opacity blended by the same weights; centred
    // on the soul at dome_radius; turning at the sidereal rate about the celestial pole; breathing
    const aDay = w.day + 0.5 * w.golden, aNight = w.night + 0.5 * w.golden;
    const armCol = add(scale(hexToLinear(AR.colour_day), aDay), scale(hexToLinear(AR.colour_night), aNight));
    const armBreath = 1 + AR.breath_depth * Math.sin(t * AR.breath_hz * Math.PI * 2);
    const armEmit = (AR.emissive_day * aDay * ARM_GLOW_DAY + AR.emissive_night * aNight * ARM_GLOW_NIGHT) * armBreath;
    const armHalo = scale(armCol, (AR.halo_day * aDay + AR.halo_night * aNight) * armBreath * ARM_HALO_GAIN);
    const armOpacity = AR.opacity_day * aDay * ARM_DAY_VIS + AR.opacity_night * aNight;
    // (the whole globe from outside is dense enough to glow by its lines alone: the halo eases off)
    const armLineHalo = (AR.halo_day * aDay + AR.halo_night * aNight) * ARM_LINE_HALO * (1 - 0.7 * F);
    const armSpin = this._armSpin(hour.observer);
    const armFixedM = M4.ts([0, 0, 0], R);
    const armCelM = M4.mul(armFixedM, M4.rotAxis(this.armPole, armSpin));
    // the glyphs' pixel floors hold in the dome view's lens (pixels of a 270-line frame)
    this._layGlyphs(armSpin, scale(eye, 1 / R), clamp(AR.dome_fov_deg, 20, 100) / ARM_PX_LINES);
    const armPxK = H / ARM_PX_LINES;

    // ---- 1. shadow map from the key light
    const lightView = M4.lookAt(scale(keyDir, 25), [0, 0, 0], Math.abs(keyDir[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0]);
    const lightVP = M4.mul(M4.ortho(-14, 14, -14, 14, 1, 60), lightView);

    // body geometry for this frame
    const level = clamp(levelForBudget(P.poly_budget || 0) + 1, 2, clamp(get(sc, "clarity.geometry_lod", 4), 2, 4));
    const radii = this._bodyRadii(level, e, tt, smooth(0, 0.25, pose.arms));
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
    // risen, the soul turns to face the viewer
    const facing = pose.p > 0 ? Math.atan2(Math.sin(this.tree.held || 0), Math.cos(this.tree.held || 0)) : 0;
    const sway = lerp((motion.heading || 0) * 0.15 + Math.sin(tt * 0.31) * 0.06 * (motion.undulation || 0.3), facing, pose.arms);
    const lift = pose.lift, soulAt = [0, lift, 0];
    // (a form without arms, a blob or a solid, is as broad as the tree: it gathers in as it rises)
    const gather = this.forms[0].fn.arm && S.membraneW < 0.5 ? 1 : 1 - 0.3 * pose.arms;
    const bodyModel = M4.trs(soulAt, sway, breath * gather);
    const membraneModel = M4.trs(soulAt, lerp(0, facing, pose.arms), gather);
    this.armG = null;
    if (pose.arms > 0) this.armG = this.tree.uploadArms(this._arm());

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
    const garden = F < 0.5 ? gardenOf(this, t, eye) : null;       // scene.garden (garden.js); from the full view it is too small to see
    if (garden) { this.prog.depth.set({ u_model: M4.ident() }); garden.shadow(); }
    if (this.armG) this.tree.arms.draw();

    // ---- the dome of the firmament: its strokes' halos MAX-blended into the HDR scene (they meet
    // without seams and never pile up), then their cores premultiplied over; the cores' coverage goes
    // into the scene alpha through MAX as the landmark mask. From inside the sphere it is drawn just
    // after the sky, so the sky bodies, the clouds and the land all stand in front of it; from
    // outside (the full view), after the land with the depth test (domeInside false).
    const domeInside = len(eye) < R * 0.98;
    const drawDome = () => {
      gl.depthMask(false);
      gl.enable(gl.BLEND);
      gl.blendEquationSeparate(gl.FUNC_ADD, gl.MAX);
      gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ONE, gl.ONE);
      const Dp = this.prog.dome.use().set({
        u_viewProj: vp, u_internalRes: res, u_snapPx: P.snap_px ?? 1, u_radius: R, u_pxPerUnit: 0.5 * H * proj[5],
        u_minPx: Math.max(1, lerp(AR.min_stroke_px_night, AR.min_stroke_px, aDay) * armPxK),
        u_veil: clamp(AR.zenith_veil, 0, 1) * (1 - w.day), u_ownAlpha: lerp(clamp(AR.glyph_opacity, 0, 1), 1, w.day),
        u_ownSky: clamp(AR.glyph_sky, 0, 1) * (1 - w.day), u_minDiscPx: Math.max(1, 1.5 * armPxK),
        u_haloPx: Math.max(0, AR.halo_px * armPxK), u_halo: armLineHalo,
        u_fadeFloor: clamp(AR.horizon_floor, 0, 1), u_ringCol: armCol, u_emit: armEmit, u_ownGain: ARM_OWN_GAIN,
        u_opacity: armOpacity, u_fadeDeg: AR.horizon_fade_deg, u_full: F, u_scatter: clamp(AR.sky_scatter_day, 0, 1) * aDay,
        u_skyZenith: scale(mix3(tod.sky_zenith, this.skyU.u_zenith, bgTint), SKY_GAIN_ZENITH),
        u_skyHorizon: scale(mix3(tod.sky_horizon, this.skyU.u_horizon, bgTint), SKY_GAIN_HORIZON), u_minCov: ARM_MIN_COV,
      });
      // the halos first, MAX-blended (they meet without seams and never pile up), then the cores added
      const domeDraw = () => {
        Dp.set({ u_model: armFixedM });
        this.meshes.domeFixed.draw();
        this.meshes.domeGlyphs.draw();
        Dp.set({ u_model: armCelM });
        this.meshes.domeCelestial.draw();
      };
      if (armLineHalo > 0.004 && AR.halo_px > 0) {
        gl.blendEquationSeparate(gl.MAX, gl.MAX);
        Dp.set({ u_pass: 0 });
        domeDraw();
        gl.blendEquationSeparate(gl.FUNC_ADD, gl.MAX);
      }
      gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE);
      Dp.set({ u_pass: 1 });
      domeDraw();
      gl.blendEquation(gl.FUNC_ADD);
      gl.disable(gl.BLEND);
      gl.depthMask(true);
    };

    // ---- 2. sky + world into the HDR scene buffer
    const voidC = hexToLinear(P.void_colour || "#07060c");
    T.scene.bind([voidC[0], voidC[1], voidC[2], 0]);
    gl.disable(gl.DEPTH_TEST);
    gl.depthMask(false);
    gl.bindVertexArray(this.emptyVao);
    const bgTint = clamp(get(sc, "sky.background.tint_amount", 0) || 0, 0, 1);
    const sunAbove = smooth(-tod.sun_diameter_deg * 0.5, tod.sun_diameter_deg * 0.5, hour.altitude);
    const sunGold = w.golden / Math.max(1e-3, w.golden + w.day);         // the red disc glows, not blazes
    const cloudDay = w.day * (1 - F) * (1 - 0.6 * overcast), cloudGold = w.golden * (1 - F), cloudNight = w.night * (1 - F);
    this.prog.sky.use().set({
      ...this.skyU, u_invViewProj: invVP, u_cameraPos: eye, u_time: t, u_detail: get(sc, "clarity.sky_detail", 0.7),
      u_zenith: scale(mix3(tod.sky_zenith, this.skyU.u_zenith, bgTint), SKY_GAIN_ZENITH),
      u_horizon: scale(mix3(tod.sky_horizon, this.skyU.u_horizon, bgTint), SKY_GAIN_HORIZON),
      u_starVis: tod.star_visibility, u_grahaVis: lerp(0.3, 1, tod.star_visibility),
      u_bandOpacity: this.skyU.u_bandOpacity * lerp(0.35, 1, tod.star_visibility),
      u_sunDir: hour.dir, u_sunDisc: scale(tod.sun_disc_colour, lerp(14, 3.2, sunGold) * sunAbove * (1 - 0.85 * overcast)),
      u_sunRadius: Math.max(0.2, tod.sun_diameter_deg) * 0.5 * RAD, u_cloudPass: 0,
      u_goldGlow: scale(hexToLinear(GOLD_GLOW), 0.9 * w.golden * (1 - overcast)),
      u_cloudDay: cloudDay, u_cloudGold: cloudGold, u_cloudLit: scale(hexToLinear(CLOUD_LIT), 1.25),
      u_cloudNight: cloudNight, u_cloudNightCol: hexToLinear(CLOUD_NIGHT), u_cloudNightLit: scale(hexToLinear(EYE_NIGHT), CLOUD_NIGHT_LIT),
      u_cloudDark: hexToLinear(CLOUD_DARK, 0.9), u_cloudRim: hexToLinear(CLOUD_RIM, 2.2),
      u_sunGlow: scale(tod.key_colour, 0.55 * smooth(-6, 2, hour.altitude) * (1 - w.night) * (1 - 0.6 * overcast)),
      u_overcast: overcast, u_overcastCol: scale(mix3(fogMid, tod.sky_horizon, 0.5), 1.2),
      u_belowDim: lerp(this.skyU.u_belowDim, 1, F),
    }).tex({ u_naks: this.naksTex }, this.def);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    // the sky bodies: the real Moon and the Eye-moon, hung in the sky about the camera behind the
    // land (which is drawn over them), lit by the real Sun
    const bodies = this.skyBodies();
    // the dome from inside: over the sky, behind the bodies, the clouds and the land
    if (domeInside) {
      drawDome();
      gl.disable(gl.DEPTH_TEST);
      gl.depthMask(false);
      gl.bindVertexArray(this.emptyVao);
    }
    const BC = this.bodyCfg;
    const bodyVis = (1 - F) * (1 - 0.85 * overcast);
    if (bodyVis > 0.01) {
      gl.enable(gl.BLEND);
      gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE_MINUS_SRC_ALPHA);
      const Bp = this.prog.skyBody.use().set({
        u_viewProj: vp, u_internalRes: res, u_snapPx: P.snap_px ?? 1, u_sunDir: hour.dir,
        u_day: aDay, u_dayFade: clamp(BC.day_fade, 0, 1), u_eye: eye,
      });
      const north = this.armPole;
      // oriented with longitude 0 toward the viewer and up toward `upRef` (the Moon: the celestial
      // pole; the Eye-moon: the zenith, so its eye stands level)
      const place = (b, rDeg, spinAng, upRef) => {
        const D = R * BODY_DIST, r = D * Math.tan(rDeg * RAD);
        const X = scale(b.dir, -1);
        let Y = sub(upRef, scale(X, dot(upRef, X)));
        Y = len(Y) < 1e-3 ? perpTo(X) : norm(Y);
        let Z = cross(X, Y);
        const c = Math.cos(spinAng), sn = Math.sin(spinAng);
        const X2 = add(scale(X, c), scale(Z, sn)), Z2 = sub(scale(Z, c), scale(X, sn));
        const C = add(eye, scale(b.dir, D));
        const m = new Float32Array([X2[0] * r, X2[1] * r, X2[2] * r, 0, Y[0] * r, Y[1] * r, Y[2] * r, 0, Z2[0] * r, Z2[1] * r, Z2[2] * r, 0, C[0], C[1], C[2], 1]);
        return m;
      };
      const vis = (b) => bodyVis * smooth(-b.radius_deg, b.radius_deg * 0.5, b.altitude);
      const draw = (b, tex, upRef, u) => {
        Bp.set({ u_model: place(b, b.radius_deg, 0, upRef), u_bodyDir: b.dir, u_radiusDeg: b.radius_deg, u_vis: vis(b), ...u })
          .tex({ u_surface: tex }, this.def);
        this.meshes.skyBody.draw();
      };
      // the Eye-moon first: the real Moon is the nearer body and passes in front of it. The Eye-moon
      // is a veil barely apart from the sky: pale powder-blue by day with the blue showing through,
      // a pale peach veil at golden hour, a glowing cream-white face at night
      if (bodies.eye_moon.visible) {
        const e = bodies.eye_moon;
        const base = hexToLinear(BC.eye_moon_colour);
        const cream = scale(hexToLinear(EYE_NIGHT), EYE_NIGHT_GAIN);
        const veilCol = add(add(scale(base, EYE_DAY_GAIN * w.day), scale(hexToLinear(EYE_GOLDEN), EYE_GOLDEN_GAIN * w.golden)),
          scale(cream, w.night));
        // the ink at the cream's brightness, so a stroke darkens only as much as its relief says
        const ink = hexToLinear(EYE_NIGHT_INK), lum = (c) => 0.3 * c[0] + 0.55 * c[1] + 0.15 * c[2];
        const inkCol = scale(ink, lum(cream) / lum(ink));
        const veilAlpha = (1 - clamp(BC.day_fade, 0, 1)) * w.day + EYE_GOLDEN_ALPHA * w.golden + EYE_NIGHT_ALPHA * w.night;
        const shade = [0, 1].map((i) => EYE_SHADE.day[i] * w.day + EYE_SHADE.golden[i] * w.golden + EYE_SHADE.night[i] * w.night);
        // the haze: the sky's horizon colour, paler (cyan-white) by day
        const hazeCol = scale(mix3(tod.sky_horizon, [1, 1, 1], 0.3 * w.day), SKY_GAIN_HORIZON * 1.05);
        const X = scale(e.dir, -1);
        const discUp = norm(sub([0, 1, 0], scale(X, X[1])));
        const discRight = cross(discUp, X);
        Bp.set({
          u_veil: 1, u_veilCol: scale(veilCol, 1 - 0.5 * overcast), u_veilAlpha: veilAlpha, u_shade: shade, u_baseAlbedo: base,
          u_melt: lerp(1, EYE_NIGHT_MELT, w.night), u_cover: lerp(1, EYE_NIGHT_COVER, w.night),
          u_inkCol: scale(inkCol, 1 - 0.5 * overcast), u_ink: EYE_NIGHT_INK_SHARE * w.night, u_edgeSoft: EYE_NIGHT_EDGE * w.night,
          u_halo: EYE_NIGHT_HALO * w.night,
          u_hazeCol: hazeCol, u_faceMode: this.bodyLayout.eye_moon === "face" ? 1 : 0, u_discRight: discRight, u_discUp: discUp,
        });
        draw(e, this.bodyTex.eye_moon, [0, 1, 0], { u_hazeDeg: EYE_HAZE_DEG });
      }
      if (bodies.moon.visible) {
        Bp.set({ u_veil: 0, u_faceMode: 0 });
        draw(bodies.moon, this.bodyTex.moon, north, {
          u_sunCol: [MOON_SUN, MOON_SUN, MOON_SUN], u_ambient: [0.025, 0.028, 0.035], u_tint: [0.92, 0.95, 1.05],
          u_glow: [0, 0, 0], u_hazeDeg: MOON_HAZE_DEG, u_lowerFade: 0, u_warm: [0, 0, 0, 0],
        });
      }
      gl.disable(gl.BLEND);
    }
    // the clouds, over the sky and the bodies (the Eye-moon's foot sinks behind the banks)
    if (cloudDay + cloudGold + cloudNight > 0.001) {
      gl.enable(gl.BLEND);
      gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE_MINUS_SRC_ALPHA);
      gl.bindVertexArray(this.emptyVao);
      const eb = bodies.eye_moon;
      this.prog.sky.use().set({ u_cloudPass: 1, u_eyeDir: eb.dir, u_eyeRadius: eb.visible ? eb.radius_deg * RAD : 0 });
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      this.prog.sky.set({ u_cloudPass: 0 });
      gl.disable(gl.BLEND);
    }
    gl.enable(gl.DEPTH_TEST);
    gl.depthMask(true);
    gl.depthFunc(gl.LESS);
    const ambSky = scale(mix3(tod.ambient_sky, fogMid, overcast), 0.55);
    const ambGround = scale(tod.ambient_ground, 0.6);
    const worldBase = {
      u_view: view, u_proj: proj, u_cameraPos: eye, u_internalRes: res, u_snapPx: P.snap_px ?? 1,
      u_objQuant: 0, u_lightSteps: 0, u_fogNear: 1000, u_fogFar: 2000, u_selfLight: 0, u_selfColour: [0, 0, 0],
      u_keyDir: keyDir, u_keyColour: [0, 0, 0], u_rimColour: [0, 0, 0], u_accentDir: accDir, u_accentColour: [0, 0, 0],
      u_ambient: [0, 0, 0], u_time: t, u_push: new Float32Array(16), u_floorY: -100,
      u_affine: P.world_affine ?? 0.7, u_lightViewProj: lightVP, u_shadowSoft: P.shadow_softness ?? 2,
      u_shadowBias: P.shadow_bias ?? 0.003, u_sunDir: keyDir, u_sunColour: scale(sunCol, P.shadow_strength ?? 0.8),
      u_skyZenith: ambSky, u_skyGround: ambGround, u_figurePos: soulAt,
      u_figureLight: scale(halo, selfLight * 2.0), u_figureLightRadius: P.world_figure_light_radius ?? 2.5,
      u_mistScroll: P.weather_wind || [0.3, 0], u_emissive: 0, u_alphaCut: 0.5, u_mistCard: 0,
      u_ridgeFrom: 1e6, u_ridgeDark: 1, u_mote: 0, u_haze: [0, 0, 0, 0],
    };
    const W0 = this.prog.world.use().set(worldBase);
    W0.set({ u_rimColour: scale(rimCol, 0.5) });
    // from the full view the fog is gone, so the land wears a haze of its own and reads as land
    // under the globe rather than a hole in it
    const landHaze = [...scale(tod.fog_far, 1.3), 0.7 * F];
    W0.set({ u_model: M4.ident(), u_albedoTint: [0.62, 0.6, 0.55], u_ridgeFrom: this.terrainSize * 0.5, u_ridgeDark: 0.35, u_haze: landHaze })
      .tex({ u_tex: this.groundTex, u_shadowMap: this.shadow.depth }, this.def);
    this.meshes.terrain.draw();
    W0.set({ u_albedoTint: [0.72, 0.72, 0.72], u_ridgeFrom: 1e6, u_ridgeDark: 1, u_haze: landHaze }).tex({ u_tex: this.worldTex, u_shadowMap: this.shadow.depth }, this.def);
    this.meshes.plinth.draw();
    if (garden) garden.draw(W0, this.def, this.shadow.depth, aNight, P.snap_px ?? 1);
    this.tree.drawCircle(W0, this.floorTop, this._now(), this.def, t);
    // the dome of the firmament, seen from outside: after the land, depth tested, so the land hides its
    // far side and its near side passes in front of the land
    if (!domeInside) drawDome();
    // mist cards: premultiplied, no depth write; the scene alpha (the landmark mask) is kept
    gl.enable(gl.BLEND);
    gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE);
    gl.depthMask(false);
    W0.use().set({ u_haze: [0, 0, 0, 0], u_mistCard: 1, u_alphaCut: 0.0, u_albedoTint: [clamp((P.weather_mist ?? 0.3) * 1.5, 0, 1), 1, 1] })
      .tex({ u_tex: this.mistTex, u_shadowMap: this.shadow.depth }, this.def);
    this.meshes.mist.draw();
    // dust motes: a few hundred 2-pixel specks drifting on the wind around the soul, catching the
    // key light; style.weather_mote_count by day, thinning toward 60 at night
    const moteN = F > 0.5 ? 0 : Math.round(lerp(P.weather_mote_count ?? 160, NIGHT_MOTES, w.night) * (1 - F));
    if (moteN > 0) {
      this.meshes.motes.upload(this._motes(moteN, t, eye, view, P, res, fovy));
      gl.blendFuncSeparate(gl.ONE, gl.ONE, gl.ZERO, gl.ONE);
      W0.set({ u_mote: 1, u_mistCard: 0, u_alphaCut: 0, u_model: M4.ident(),
        u_albedoTint: add(scale(sunCol, 0.08), add(scale(ambSky, 0.25), scale(armHalo, 0.5))) });
      this.meshes.motes.draw();
      W0.set({ u_mote: 0 });
    }
    gl.depthMask(true);
    gl.disable(gl.BLEND);

    // ---- 3. PASS_FOG
    T.fog.bind();
    gl.disable(gl.DEPTH_TEST);
    gl.bindVertexArray(this.emptyVao);
    const fogGlow = P.fog_glow || {};
    const clearOut = Math.pow(1 - F, 3);      // the fog thins as the camera leaves, so the globe reads
    this.prog.fog.use().set({
      u_invViewProj: invVP, u_cameraPos: eye, u_fogDensity: (P.atmo_fog_density ?? 0.05) * clearOut,
      u_fogFalloff: P.atmo_fog_height_falloff ?? 0.3, u_fogBaseY: P.atmo_fog_base_y ?? this.ground,
      u_fogNear: tod.fog_near, u_fogMid: fogMid, u_fogFar: tod.fog_far, u_fogMidDist: P.atmo_fog_mid_dist ?? 12,
      u_fogFarDist: P.atmo_fog_far_dist ?? 45, u_skyDist: P.world_draw_distance ?? 70, u_skyVeil: (P.sky_veil ?? 0.4) * clearOut,
      u_sunDir: keyDir,
      u_inscatter: scale(mix3(hexToLinear(P.atmo_inscatter_colour || "#cc8a44"), tod.key_colour, 0.5), 0.8 * keyI / 2.2),
      u_inscatterPow: P.atmo_inscatter_power ?? 12, u_glowDir: fogGlow.dir || [0, 0, -1],
      u_glowColour: hexToLinear(fogGlow.colour || "#8fb9b5", fogGlow.intensity ?? 0.5),
      u_figurePos: soulAt, u_figureGlow: scale(halo, selfLight * (P.atmo_figure_scatter ?? 0.25)),
      u_figureGlowRadius: P.atmo_figure_scatter_radius ?? 1.8,
      u_domeGlow: scale(armHalo, clearOut),
    }).tex({ u_scene: T.scene.tex[0], u_depth: T.scene.depth }, this.def);
    gl.drawArrays(gl.TRIANGLES, 0, 3);

    // ---- 4. the soul, the familiar and the hidden layer
    const melt = S.melt * (1 - 0.8 * pose.arms);      // the rise gathers a melting soul together
    const pulseHz = (motion.pulse_bpm || 60) / 60;
    const soulBase = {
      ...this.metalU,
      u_view: view, u_proj: proj, u_cameraPos: eye, u_internalRes: res, u_targetRes: res, u_pxScale: 1,
      u_snapPx: P.snap_px ?? 1, u_objQuant: P.obj_quant ?? 256, u_lightSteps: P.light_steps ?? 8,
      u_fogNear: (P.fog_near ?? 3) + fogBack, u_fogFar: (P.fog_far ?? 9) + fogBack, u_selfLight: selfLight, u_selfColour: halo,
      u_keyDir: keyDir, u_keyColour: keyCol, u_rimColour: rimCol, u_accentDir: accDir, u_accentColour: accCol,
      u_ambient: add(scale(voidC, (P.void_ambient ?? 0.06) * 4), scale(ambSky, 0.15)),
      u_time: tt, u_tremorAmp: (motion.tremor_amp || 0) * 0.5, u_tremorHz: motion.tremor_hz || 3,
      u_membraneRound: 0, u_membraneInflate: 0, u_push: new Float32Array(16), u_pushWidth: P.push_width ?? 0.5,
      u_melt: melt, u_sagDepth: Math.max(P.melt_sag ?? 0.5, 0.5) * 2.0, u_spread: Math.max(P.melt_spread ?? 0.3, 0.3) * 2.5, u_dripDensity: P.drip_density ?? 0.2,
      u_dripLen: P.drip_len ?? 0.5, u_scatter: S.scatter, u_jitterBurst: S.jitter, u_waver: S.waver, u_floorY: this.floorTop - lift,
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
    // risen, the soul stands back a little behind the spheres
    const present = (P.present_gain ?? 1) * (1 - 0.35 * pose.spheres);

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
        u_model: M4.trs([0, 0.02 + lift, 0], lerp(0, facing, pose.arms), 0.82 * gather), u_layerGain: S.innerW * (P.inner_gain ?? 1) * 0.9, u_melt: 0, u_scatter: 0,
        u_tint: hexToLinear(P.halo_colour || "#e0c36c", 1.3), u_opacityFace: 0.8, u_opacityRim: 1, u_selfLight: selfLight + 1.2,
        u_screenDoor: Math.min(P.screen_door ?? 0, 0.3),
      });
      this.meshes.inner.draw();
      soul.set({ u_melt: melt, u_scatter: S.scatter, u_tint: soulBase.u_tint, u_opacityFace: soulBase.u_opacityFace, u_opacityRim: soulBase.u_opacityRim, u_selfLight: selfLight, u_screenDoor: soulBase.u_screenDoor });
    }
    // ghost poses: earlier instants, fainter
    const ghosts = Math.round(P.ghost_count || 0);
    for (let g = ghosts; g >= 1; g--) {
      const tg = tt - g * (P.ghost_interval_s || 0.15) * 3;
      const sw = (motion.heading || 0) * 0.15 + Math.sin(tg * 0.31) * 0.06 * (motion.undulation || 0.3) + g * 0.03;
      soul.set({ u_model: M4.trs([g * 0.02, lift, -g * 0.03], lerp(sw, facing, pose.arms), breath * gather), u_time: tg, u_layerGain: S.bodyW * (P.ghost_gain ?? 0.3) * (1 - g / (ghosts + 1)) });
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
    // the raised arms: the body's own light, or the membrane's while there is no body yet
    if (this.armG) {
      soul.set({ u_model: bodyModel, u_time: tt, u_melt: 0, u_scatter: 0, u_layerGain: Math.max(S.bodyW * present, 0.75 * (1 - S.bodyW)) * smooth(0, 0.12, pose.arms),
        u_selfLight: selfLight + 0.5 * pose.arms, u_opacityFace: Math.max(soulBase.u_opacityFace, 0.6), u_screenDoor: Math.min(soulBase.u_screenDoor, 0.15),
        u_dropoutRate: 0, u_scanDepth: Math.min(soulBase.u_scanDepth, 0.25) });
      this.tree.arms.draw();
      soul.set({ u_melt: melt, u_scatter: S.scatter, u_selfLight: selfLight, u_opacityFace: soulBase.u_opacityFace, u_screenDoor: soulBase.u_screenDoor,
        u_dropoutRate: soulBase.u_dropoutRate, u_scanDepth: soulBase.u_scanDepth });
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
      const hm = M4.mul(M4.trs([-0.35 * Math.sin(facing * pose.arms), 0.62 + lift, -0.35 * Math.cos(facing * pose.arms)], facing * pose.arms + Math.sin(tt * (P.secondary_spin_hz || 0.03) * 6.28) * 0.2, hr), rotX(Math.PI / 2));
      soul.set({
        u_model: hm, u_layerGain: haloW * (P.secondary_opacity ?? 1), u_tint: halo, u_melt: 0, u_scatter: 0,
        u_opacityFace: 0.9, u_additive: 1,
      });
      this.meshes.halo.draw();
      soul.set({ u_tint: soulBase.u_tint, u_melt: melt, u_scatter: S.scatter, u_opacityFace: soulBase.u_opacityFace, u_additive: soulBase.u_additive });
    }
    // membrane: the amorphous skin the figure pushes against
    if (S.membraneW > 0.01) {
      soul.set({
        u_model: membraneModel, u_membrane: 1, u_membraneRound: S.round, u_membraneInflate: (P.membrane_inflate ?? 0.25) * 0.4,
        u_push: S.pushes, u_tear: S.tear, u_layerGain: S.membraneW * 1.3 * (1 - 0.45 * pose.spheres), u_melt: melt * 0.5, u_scatter: 0,
        u_opacityFace: Math.max(P.opacity_face ?? 0.3, 0.3), u_opacityRim: 1, u_additive: 1, u_selfLight: selfLight + 0.9,
        u_tint: add(scale(soulBase.u_tint, 0.5), scale(soulBase.u_sssColour, 0.7)), u_screenDoor: Math.min(P.screen_door ?? 0, 0.4),
      });
      this.meshes.membrane.draw();
      soul.set({ u_membrane: 0, u_membraneRound: 0, u_membraneInflate: 0, u_push: new Float32Array(16), u_tear: 0, u_opacityFace: soulBase.u_opacityFace,
        u_opacityRim: soulBase.u_opacityRim, u_additive: soulBase.u_additive, u_selfLight: selfLight, u_tint: soulBase.u_tint, u_screenDoor: soulBase.u_screenDoor });
    }
    this.tree.drawTree(soul, soulBase, P);

    // familiar layer
    T.familiar.bind();
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    const fam = sc.familiar || {};
    let famPos = null;
    this.famModel = null;
    if (fam.present !== false && fam.body) {
      const homeTheta = isNum(fam.home_theta) ? fam.home_theta : 180;
      const circling = fam.behaviour === "circling" || get(fam, "frame.behaviour", "") === "circling";
      // keep the familiar in the camera's view, beside the soul: side and spread from its home direction
      const side = homeTheta % 360 < 180 ? 1 : -1;
      const spread = 42 + 26 * Math.abs(Math.sin((homeTheta * Math.PI) / 180));
      const ang = (side * spread * Math.PI) / 180 + (circling ? Math.sin(tt * 0.12) * 0.35 : Math.sin(tt * 0.1) * 0.08);
      const R = 1.1 + (fam.distance || 1.5);
      famPos = [Math.sin(ang) * R, this.floorTop, Math.cos(ang) * R * 0.8];
      // risen, it comes in beside the circle, where a narrow screen still shows it
      if (pose.cam > 0) {
        const c = Math.cos(facing), sn = Math.sin(facing), x = side * 1.38, z = -0.1;
        famPos = add(scale(famPos, 1 - pose.cam), scale([x * c + z * sn, this.floorTop, z * c - x * sn], pose.cam));
      }
      const face = Math.atan2(-famPos[0], -famPos[2]);
      const s = 0.9 * (fam.scale || 0.8);
      this.famG = familiarMesh(fam.body, tt, tt * 2.2);
      this.famModel = M4.trs(famPos, face, s);
      this.meshes.familiar.upload(this.famG);
      const fstage = clamp(P.familiar_stage ?? e, 0, 5);
      soul.use().set(soulBase).set({
        u_model: this.famModel, u_tint: hexToLinear(P.familiar_tint || fam.colour || "#f0f0f0"),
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
        const off = [Math.sin(th) * (g.depth || 0.15), (g.h || 0) * 0.3 + lift, Math.cos(th) * (g.depth || 0.15)];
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
    const centre = M4.xform(vp, [0, 0.1 + lift, 0, 1]);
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
      // the stage's daytime gain, lifted by the hour's ratio to the day value (night 1.0 / day 0.6)
      // (the spheres shine at their full strength at any hour)
      u_figureExposure: lerp(isNum(P.figure_exposure)
        ? P.figure_exposure * (tod.figure_exposure / Math.max(this.todTable.day.figure_exposure, 1e-3)) : tod.figure_exposure, 1.15, pose.spheres),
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
      u_lightUV: lightUV, u_lightFacing: smooth(0, 0.3, dot(fwd, keyDir)), u_rayColour: scale(tod.key_colour, 1.6),
      u_threshold: P.post_rays_threshold ?? 0.9, u_trailCatch: P.post_rays_trail_catch ?? 0.2,
      u_density: P.post_rays_density ?? 0.85, u_decay: P.post_rays_decay ?? 0.965,
      u_exposure: tod.rays_strength * ((P.post_rays_strength ?? RAYS_BASE) / RAYS_BASE) * (1 - F),   // no shafts from the full view
      u_mist: P.weather_mist ?? 0.3, u_landmarkCatch: ARM_RAYS_CATCH,
    }).tex({ u_composite: composite, u_depth: T.scene.depth, u_trail: trail, u_landmark: T.fog.tex[0] }, this.def);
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
    // at night the deeper (wider) levels weigh more, so the glow spreads into a broad soft halo
    const wide = w.night * BLOOM_WIDEN;
    let wsum = 0;
    const lw = [];
    for (let i = 0; i < levels; i++) { lw.push(1 + wide * i); wsum += lw[i]; }
    for (let i = 0; i < levels; i++) {
      this.prog.copy.set({ u_gain: lw[i] / wsum }).tex({ u_src: T.levels[i][0].tex[0] }, this.def);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    gl.disable(gl.BLEND);

    T.final.bind();
    this.prog.grade.use().set({
      u_bloomStrength: tod.bloom_strength * (0.5 + (P.bloom ?? 0.3)), u_exposure: tod.exposure * (1 - 0.22 * pose.spheres),
      u_shadowTint: P.post_grade_shadows || [1, 1, 1], u_highTint: P.post_grade_highlights || [1, 1, 1],
      u_splitBalance: P.post_grade_balance ?? 0.5, u_contrast: P.post_grade_contrast ?? 1.1,
      u_midSat: P.post_grade_mid_saturation ?? 1.1, u_vignette: P.post_vignette ?? 0.3,
      u_lift: P.grade_lift || [0, 0, 0], u_gamma: P.grade_gamma || [1, 1, 1], u_gain3: P.grade_gain || [1, 1, 1],
      u_warmth: P.grade_warmth ?? 0, u_saturation: P.grade_saturation ?? 1, u_colourBits: P.colour_bits ?? 5,
      u_dither: P.post_dither ?? 0.8, u_blackout: blackout,
    }).tex({ u_composite: composite, u_rays: T.rays.tex[0], u_bloom: T.bloom.tex[0] }, this.def);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (garden) garden.drawMark(this.prog.world.use(), this.def, this.shadow.depth, aNight, 1 - blackout);

    // ---- 7. blit NEAREST, then the native-resolution sheen. Default: the largest integer scale,
    // letterboxed in the void colour. opts.fit = "cover": scaled (not to an integer) until the
    // frame fills the canvas, centred and cropped; NEAREST keeps the pixels square-edged.
    const cw = this.canvas.width, ch = this.canvas.height;
    let dw, dh;
    if (this.opts.fit === "cover") {
      const k = Math.max(cw / W, ch / H);
      dw = Math.ceil(W * k); dh = Math.ceil(H * k);
    } else {
      const fit = Math.min(cw / W, ch / H);
      const k = fit >= 1 ? Math.floor(fit) : fit;
      dw = Math.round(W * k); dh = Math.round(H * k);
    }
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
        u_sheenResMix: soulBase.u_sheenResMix * (1 - pose.spheres),
      }).tex({ u_tex: this.soulTex }, this.def);
      this.meshes.body.draw();
      gl.disable(gl.BLEND);
      gl.disable(gl.CULL_FACE);
      gl.disable(gl.DEPTH_TEST);
    }
    this.tree.drawPicture(this.prog.copy, [dx, dy, dw, dh], this.def);
    this.frame = {
      risen: pose.p > 0.5, membraneModel, vp, invVP, eye, res: [W, H], box: [dx, dy, dw, dh], fovy, domeInside, bodyModel, membraneW: S.membraneW, bodyW: S.bodyW,
      armFixedM, armCelM, armR: R, full: F, fade: AR.horizon_fade_deg, bodies: bodyVis > 0.01 ? bodies : null,
    };
    this.frameNo++;
    this.lastStage = stageName(e);
  }
}

// ------------------------------------------------------------------ picking helpers


// Is the point inside any projected triangle of a mesh (positions: un-indexed xyz), with the
// projected outline scaled by k about the projection of the model's origin?
function hitMesh(pos, model, project, px, py, k) {
  const c = project(M4.xform(model, [0, 0, 0, 1]));
  if (!c) return false;
  const P = [];
  for (let i = 0; i < pos.length; i += 3) {
    const p = project(M4.xform(model, [pos[i], pos[i + 1], pos[i + 2], 1]));
    P.push(p ? [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k] : null);
  }
  for (let i = 0; i + 2 < P.length; i += 3) {
    const a = P[i], b = P[i + 1], d = P[i + 2];
    if (!a || !b || !d) continue;
    const s1 = (b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0]);
    const s2 = (d[0] - b[0]) * (py - b[1]) - (d[1] - b[1]) * (px - b[0]);
    const s3 = (a[0] - d[0]) * (py - d[1]) - (a[1] - d[1]) * (px - d[0]);
    if ((s1 >= 0 && s2 >= 0 && s3 >= 0) || (s1 <= 0 && s2 <= 0 && s3 <= 0)) return true;
  }
  return false;
}

// distance from a point to a 2D segment, and the parameter of the nearest point
function segDist(px, py, a, b) {
  const ex = b[0] - a[0], ey = b[1] - a[1];
  const l2 = ex * ex + ey * ey;
  const t = l2 > 1e-9 ? clamp(((px - a[0]) * ex + (py - a[1]) * ey) / l2, 0, 1) : 0;
  return { dist: Math.hypot(px - a[0] - ex * t, py - a[1] - ey * t), t };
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
//   opts.maxFps          cap the frame rate (default: the display's; 30 on a coarse pointer, a phone or tablet;
//                        0 lifts the cap)
//   opts.reducedMotion   true / false; default: the page's prefers-reduced-motion. When true the loop
//                        mounts paused (unless opts.paused === false) and draws a still frame, then idles
//   opts.visible         false holds the loop off until loop.setVisible(true)
//   opts.onContextLost() / opts.onContextRestored(renderer)   the canvas lost / regained its WebGL
//                        context. The loop stops drawing on loss; opts.rebuild(oldRenderer) -> Promise of a
//                        new renderer is awaited on restore, and its result is drawn from then on
// The loop does not draw while the canvas is scrolled out of view or the page is hidden.
export function run(renderer, opts = {}) {
  const canvas = renderer.canvas;
  let raf = 0, last = performance.now(), lastDraw = 0, t = opts.startTime || 0, running = true;
  const fixed = !!opts.fixedSize;
  const reducedMotion = opts.reducedMotion !== undefined ? !!opts.reducedMotion
    : typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const still = reducedMotion && opts.paused !== false;       // mounted on a still frame
  const maxFps = opts.maxFps !== undefined ? opts.maxFps
    : typeof matchMedia === "function" && matchMedia("(pointer: coarse)").matches ? 30 : 0;
  const minGap = maxFps > 0 ? 1000 / maxFps - 1 : 0;
  let inView = true, tabShown = typeof document === "undefined" || !document.hidden, hostVisible = opts.visible !== false;
  let lost = renderer.gl.isContextLost(), settle = 0, restoring = false;
  const resize = () => {
    if (fixed) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = Math.max(1, Math.round(canvas.clientWidth * dpr)), h = Math.max(1, Math.round(canvas.clientHeight * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; settle = SETTLE_FRAMES; wake(); }
  };
  const ro = typeof ResizeObserver !== "undefined" && !fixed ? new ResizeObserver(resize) : null;
  if (ro) ro.observe(canvas);
  const active = () => running && inView && tabShown && hostVisible && !lost;
  const frame = (now) => {
    raf = 0;
    if (!active()) return;
    if (minGap && now - lastDraw < minGap) { raf = requestAnimationFrame(frame); return; }
    lastDraw = now;
    const dt = clamp((now - last) / 1000, 0, 0.1);
    last = now;
    if (renderer.playing) t += dt;
    if (opts.onFrame) opts.onFrame(dt, t);
    renderer.render(t, renderer.playing ? dt : 1 / 30);
    if (renderer.tree.moving()) settle = SETTLE_FRAMES;
    if (still && !renderer.playing) { if (--settle <= 0) return; }   // a still: draw until it settles, then idle
    raf = requestAnimationFrame(frame);
  };
  function wake() {
    if (!raf && active()) { last = performance.now(); raf = requestAnimationFrame(frame); }
  }
  const sleep = () => { if (raf) { cancelAnimationFrame(raf); raf = 0; } };
  let wasActive = false;
  const sync = () => {                 // an idle still stays idle; only a return from hidden redraws it
    const a = active();
    if (a && !wasActive) { settle = Math.max(settle, SETTLE_FRAMES); wake(); } else if (!a) sleep();
    wasActive = a;
  };
  const poke = (frames) => { settle = Math.max(settle, frames || SETTLE_FRAMES); wake(); };
  const io = typeof IntersectionObserver !== "undefined"
    ? new IntersectionObserver((es) => { inView = es[es.length - 1].isIntersecting; sync(); }) : null;
  if (io) io.observe(canvas);
  const onVis = () => { tabShown = !document.hidden; sync(); };
  if (typeof document !== "undefined") document.addEventListener("visibilitychange", onVis);
  const onLost = (e) => { e.preventDefault(); lost = true; wasActive = false; sleep(); if (opts.onContextLost) opts.onContextLost(); };
  const onRestored = async () => {
    if (!lost || restoring) return;
    restoring = true;
    try {
      if (opts.rebuild) renderer = await opts.rebuild(renderer);
    } catch (err) { restoring = false; if (opts.onContextRestored) opts.onContextRestored(null, err); return; }
    restoring = false; lost = false; settle = SETTLE_FRAMES; sync();
    if (opts.onContextRestored) opts.onContextRestored(renderer);
  };
  canvas.addEventListener("webglcontextlost", onLost);
  canvas.addEventListener("webglcontextrestored", onRestored);
  resize();
  renderer.playing = still ? false : opts.paused ? false : true;
  settle = SETTLE_FRAMES;
  sync();
  return {
    get time() { return t; },
    set time(v) { t = v; },
    get renderer() { return renderer; },
    get reducedMotion() { return reducedMotion; },
    get active() { return active(); },
    get drawing() { return !!raf; },
    get lost() { return lost; },
    setVisible(b) { hostVisible = !!b; sync(); },
    maybeRestore: onRestored,
    poke,
    stop() {
      running = false; sleep(); if (ro) ro.disconnect(); if (io) io.disconnect();
      if (typeof document !== "undefined") document.removeEventListener("visibilitychange", onVis);
      canvas.removeEventListener("webglcontextlost", onLost);
      canvas.removeEventListener("webglcontextrestored", onRestored);
    },
  };
}

const SETTLE_FRAMES = 45;   // frames a still keeps drawing after a change, so the temporal passes settle
