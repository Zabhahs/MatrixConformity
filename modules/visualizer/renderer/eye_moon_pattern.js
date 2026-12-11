// eye_moon_pattern.js -- the Eye-moon's engraving as vector data, painted into its face texture by
// geometry.js paintEyeMoon (style.sky_bodies.eye_moon_surface "eye").
//
// The layout recreates the moon of the owner's reference art one to one: the large vertical almond
// eye with its slit inside a ring, the second ring (a medallion with concentric detail) to its right,
// the broad ribbon bands that loop around the eye ring and sweep up toward the upper right, the
// concentric arcs following the right limb, and the frond and feather filigree with fine crack lines
// in the upper part. Where the art leaves the disc (its top and left beyond the frame, its foot in the
// clouds) the bands and filigree are continued in the same hand, so the whole disc exists.
//
// Coordinates: the unit disc of the face as seen, x to the right, y up, the centre at 0, the limb at
// radius 1. Widths (w, barb) are in the same units. tone is the relief: + lighter (a raised edge
// catching the light), - darker (a cut or a shaded hollow), about -1 .. 1; the painter scales it by
// style.sky_bodies.eye_moon_engraving. Primitives are painted in order: a later band or fill lies over
// what is beneath it; lines, rings and fronds add to it.
//
//   band   {pts, w, face, groove, lip, taper}  a broad ribbon along the smooth curve through pts, w half
//          its width: its face raised to tone face, a darker groove along each edge and a lighter lip
//          just inside it; taper (0 .. 1) narrows its two ends to a point over that share of its length
//   line   {pts, w, tone}                       a stroke along the smooth curve through pts
//   ring   {c, r, w, tone, from, to}             a circle (or the arc from..to, degrees anticlockwise
//          from +x) of radius r about c
//   fill   {pts, tone, edge}                     the closed smooth shape through pts, set to tone, with a
//          soft edge edge wide
//   frond  {pts, barb, n, angle, w, tone, side}  a feather: a spine along pts with n barbs of length
//          barb, angle degrees off the spine toward its end, on side "both" | "left" | "right"
//   grain  {c, r, scale, tone}                   a crusty, coral-like texture inside the circle c, r

export const EYE_MOON_PATTERN = [
  // ---------------------------------------------------------------- the eye and its ring
  // the shaded hollow the eye sits in, and the ring around it (a narrow ribbon)
  { kind: "fill", pts: [[0.01, 0.2], [0.15, 0.14], [0.21, 0.0], [0.14, -0.14], [0.01, -0.2], [-0.13, -0.15], [-0.19, 0.0], [-0.14, 0.14]], tone: -0.08, edge: 0.03 },
  { kind: "ring", c: [0.01, 0.0], r: 0.2, w: 0.016, tone: 0.3 },
  { kind: "ring", c: [0.01, 0.0], r: 0.183, w: 0.005, tone: -0.3 },
  { kind: "ring", c: [0.01, 0.0], r: 0.218, w: 0.005, tone: -0.25 },
  // a second, thin ring outside it on the left and below, fading into the art's haze
  { kind: "ring", c: [0.01, 0.0], r: 0.29, w: 0.006, tone: 0.35, from: 100, to: 285 },
  { kind: "ring", c: [0.01, 0.0], r: 0.276, w: 0.005, tone: -0.2, from: 110, to: 270 },
  // the almond: tall, leaning, its tips at the top left and the bottom right, darker inside
  { kind: "fill", pts: [[-0.064, 0.19], [-0.05, 0.1], [-0.02, 0.0], [0.03, -0.09], [0.085, -0.168], [0.098, -0.08], [0.085, 0.02], [0.04, 0.11]], tone: -0.4, edge: 0.014 },
  // its lit left lid and the shaded right one
  { kind: "line", pts: [[-0.066, 0.19], [-0.052, 0.1], [-0.022, 0.0], [0.028, -0.092], [0.086, -0.17]], w: 0.008, tone: 0.75 },
  { kind: "line", pts: [[-0.06, 0.19], [0.04, 0.11], [0.086, 0.02], [0.1, -0.08], [0.088, -0.168]], w: 0.006, tone: -0.6 },
  // the slit (the pupil): a light stroke with a dark cut beside it
  { kind: "line", pts: [[-0.016, 0.078], [0.012, 0.01], [0.05, -0.066]], w: 0.008, tone: 0.8 },
  { kind: "line", pts: [[-0.004, 0.08], [0.026, 0.01], [0.062, -0.06]], w: 0.006, tone: -0.5 },

  // ---------------------------------------------------------------- the medallion (lower right)
  { kind: "grain", c: [0.57, -0.02], r: 0.165, scale: 22, tone: 0.45 },
  { kind: "ring", c: [0.57, -0.02], r: 0.19, w: 0.012, tone: 0.3 },
  { kind: "ring", c: [0.57, -0.02], r: 0.176, w: 0.005, tone: -0.3 },
  { kind: "ring", c: [0.57, -0.02], r: 0.13, w: 0.005, tone: 0.25 },
  { kind: "ring", c: [0.57, -0.02], r: 0.12, w: 0.005, tone: -0.15 },
  { kind: "ring", c: [0.57, -0.02], r: 0.07, w: 0.005, tone: 0.15, from: 30, to: 250 },
  { kind: "ring", c: [0.57, -0.02], r: 0.235, w: 0.005, tone: 0.3, from: 20, to: 230 },

  // ---------------------------------------------------------------- the limb's concentric arcs
  { kind: "ring", c: [0, 0], r: 0.8, w: 0.006, tone: 0.4, from: -32, to: 38 },
  { kind: "ring", c: [0, 0], r: 0.79, w: 0.005, tone: -0.35, from: -30, to: 36 },
  { kind: "ring", c: [0, 0], r: 0.86, w: 0.007, tone: 0.45, from: -40, to: 32 },
  { kind: "ring", c: [0, 0], r: 0.85, w: 0.005, tone: -0.3, from: -38, to: 30 },
  { kind: "ring", c: [0, 0], r: 0.915, w: 0.007, tone: 0.45, from: -46, to: 40 },
  { kind: "ring", c: [0, 0], r: 0.905, w: 0.005, tone: -0.3, from: -44, to: 38 },
  { kind: "ring", c: [0, 0], r: 0.96, w: 0.008, tone: 0.5, from: -58, to: 52 },

  // ---------------------------------------------------------------- the top ring (cut by the art's frame)
  { kind: "ring", c: [0.3, 0.42], r: 0.14, w: 0.01, tone: 0.3 },
  { kind: "ring", c: [0.3, 0.42], r: 0.128, w: 0.005, tone: -0.25 },
  { kind: "ring", c: [0.3, 0.42], r: 0.08, w: 0.005, tone: 0.25 },

  // ---------------------------------------------------------------- filigree: fronds and cracks
  // upper middle, over the eye: long feathers fanning up and to the left
  { kind: "frond", pts: [[0.16, 0.3], [0.1, 0.4], [0.02, 0.5]], barb: 0.045, n: 9, angle: 35, w: 0.005, tone: 0.3, side: "both" },
  { kind: "frond", pts: [[0.2, 0.31], [0.21, 0.42], [0.2, 0.56]], barb: 0.04, n: 8, angle: 30, w: 0.005, tone: 0.28, side: "left" },
  { kind: "frond", pts: [[0.05, 0.3], [-0.04, 0.37], [-0.16, 0.42]], barb: 0.04, n: 7, angle: 35, w: 0.005, tone: 0.25, side: "right" },
  { kind: "line", pts: [[-0.03, 0.31], [0.0, 0.38], [0.04, 0.45]], w: 0.006, tone: 0.55 },
  { kind: "line", pts: [[0.11, 0.33], [0.12, 0.44], [0.12, 0.56]], w: 0.005, tone: 0.45 },
  { kind: "fill", pts: [[0.06, 0.335], [0.12, 0.33], [0.18, 0.345], [0.14, 0.37], [0.08, 0.36]], tone: -0.15, edge: 0.02 },
  // the crossing straw of fine cracks over the upper left
  { kind: "line", pts: [[-0.3, 0.3], [-0.12, 0.52]], w: 0.005, tone: 0.3 },
  { kind: "line", pts: [[-0.25, 0.45], [-0.05, 0.36]], w: 0.005, tone: 0.25 },
  { kind: "line", pts: [[-0.2, 0.55], [-0.1, 0.3]], w: 0.005, tone: 0.3 },
  { kind: "line", pts: [[-0.05, 0.56], [0.05, 0.36]], w: 0.005, tone: 0.3 },
  { kind: "line", pts: [[-0.38, 0.4], [-0.22, 0.36], [-0.1, 0.4]], w: 0.005, tone: 0.25 },
  { kind: "line", pts: [[0.0, 0.58], [0.15, 0.47]], w: 0.005, tone: 0.3 },
  { kind: "line", pts: [[-0.15, 0.27], [-0.32, 0.18]], w: 0.005, tone: 0.25 },
  { kind: "line", pts: [[0.22, 0.56], [0.14, 0.42], [0.08, 0.34]], w: 0.005, tone: 0.3 },
  { kind: "line", pts: [[-0.12, 0.24], [-0.2, 0.32], [-0.3, 0.38]], w: 0.005, tone: 0.3 },
  { kind: "line", pts: [[-0.08, 0.42], [-0.15, 0.5], [-0.2, 0.58]], w: 0.005, tone: 0.3 },
  // upper right, between the top ring and the limb arcs: tall strokes and cracks
  { kind: "line", pts: [[0.45, 0.56], [0.46, 0.46], [0.47, 0.36]], w: 0.005, tone: 0.45 },
  { kind: "line", pts: [[0.55, 0.6], [0.6, 0.5], [0.62, 0.42]], w: 0.005, tone: 0.35 },
  { kind: "frond", pts: [[0.66, 0.36], [0.62, 0.46], [0.6, 0.58]], barb: 0.035, n: 7, angle: 30, w: 0.005, tone: 0.35, side: "right" },
  { kind: "line", pts: [[0.25, 0.39], [0.2, 0.47], [0.24, 0.58]], w: 0.005, tone: -0.35 },
  { kind: "line", pts: [[0.7, 0.2], [0.74, 0.1], [0.76, -0.04]], w: 0.005, tone: 0.3 },
  { kind: "line", pts: [[0.67, 0.28], [0.76, 0.24], [0.84, 0.16]], w: 0.005, tone: 0.3 },
  // between the rings, below the bands: short hatching
  { kind: "frond", pts: [[0.29, -0.02], [0.33, 0.08], [0.36, 0.14]], barb: 0.03, n: 6, angle: 40, w: 0.005, tone: 0.3, side: "left" },
  { kind: "line", pts: [[0.1, 0.15], [0.16, 0.18], [0.22, 0.2]], w: 0.005, tone: 0.35 },
  { kind: "line", pts: [[0.42, 0.06], [0.44, -0.04], [0.45, -0.13]], w: 0.005, tone: 0.4 },

  // ---------------------------------------------------------------- the bands (over the filigree)
  // A: from the left of the eye ring, arching over it, on to the right and up toward the upper right limb
  { kind: "band", pts: [[-0.32, 0.0], [-0.28, 0.12], [-0.17, 0.22], [-0.02, 0.28], [0.12, 0.29], [0.26, 0.265], [0.38, 0.24], [0.48, 0.27], [0.59, 0.35], [0.7, 0.44], [0.79, 0.52], [0.88, 0.6]], w: 0.034, face: 0.18, groove: -0.6, lip: 0.55, taper: 0.1 },
  // E: up from below the eye ring on its right, crossing into A where it turns up
  { kind: "band", pts: [[0.06, -0.44], [0.13, -0.31], [0.2, -0.15], [0.28, 0.0], [0.35, 0.12], [0.43, 0.22], [0.52, 0.29]], w: 0.03, face: 0.16, groove: -0.55, lip: 0.5, taper: 0.14 },
  // D: a narrower ribbon below A's rise, toward the limb
  { kind: "band", pts: [[0.44, 0.17], [0.54, 0.22], [0.64, 0.28], [0.74, 0.35], [0.84, 0.41], [0.93, 0.46]], w: 0.02, face: 0.12, groove: -0.45, lip: 0.4, taper: 0.15 },

  // ---------------------------------------------------------------- continued beyond the art's frame
  // the top cap: A's rise runs off the limb; more feathers and a crack over the top ring
  { kind: "frond", pts: [[0.05, 0.58], [0.0, 0.7], [-0.05, 0.84]], barb: 0.045, n: 8, angle: 32, w: 0.005, tone: 0.35, side: "both" },
  { kind: "frond", pts: [[0.32, 0.6], [0.3, 0.72], [0.24, 0.86]], barb: 0.04, n: 7, angle: 30, w: 0.005, tone: 0.35, side: "left" },
  { kind: "line", pts: [[0.48, 0.62], [0.52, 0.72], [0.5, 0.8]], w: 0.005, tone: 0.3 },
  { kind: "band", pts: [[-0.55, 0.62], [-0.38, 0.7], [-0.18, 0.76], [0.02, 0.8], [0.2, 0.8], [0.36, 0.74], [0.48, 0.66]], w: 0.026, face: 0.14, groove: -0.5, lip: 0.45, taper: 0.2 },
  // the left: the feathers continue down the melting side, and a small ring in the same hand
  { kind: "frond", pts: [[-0.36, 0.3], [-0.5, 0.38], [-0.64, 0.44]], barb: 0.04, n: 7, angle: 35, w: 0.005, tone: 0.3, side: "both" },
  { kind: "frond", pts: [[-0.45, 0.04], [-0.6, 0.1], [-0.76, 0.12]], barb: 0.04, n: 7, angle: 35, w: 0.005, tone: 0.3, side: "right" },
  { kind: "ring", c: [-0.62, -0.22], r: 0.11, w: 0.009, tone: 0.3 },
  { kind: "ring", c: [-0.62, -0.22], r: 0.06, w: 0.005, tone: -0.35 },
  { kind: "line", pts: [[-0.4, -0.35], [-0.55, -0.45], [-0.7, -0.5]], w: 0.005, tone: 0.3 },
  // the foot: the eye ring's outer ring closes below it; a last arc under the medallion
  { kind: "ring", c: [0.01, 0.0], r: 0.29, w: 0.005, tone: 0.25, from: 285, to: 330 },
  { kind: "ring", c: [0.57, -0.02], r: 0.3, w: 0.007, tone: 0.3, from: 220, to: 320 },
  { kind: "frond", pts: [[0.3, -0.5], [0.45, -0.6], [0.6, -0.66]], barb: 0.035, n: 6, angle: 35, w: 0.005, tone: 0.3, side: "both" },
];
