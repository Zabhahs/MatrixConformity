# Resolver and renderer

The resolver turns a profile into a `scene.json`. The renderer plays any `scene.json` in the
browser. Code: `modules/visualizer/resolver/` (Python, standard library plus `jsonschema`) and
`modules/visualizer/renderer/` (plain WebGL2, no libraries, no build step). Schema:
`modules/visualizer/schema/scene.schema.json`. Maps: `modules/visualizer/maps/*.json`, read as
the documents in this folder specify.

Every item marked **proposed** is a choice made where the maps and documents leave a gap. Each is
open for the owner to confirm or change.

## 1. Running it

```
cd modules
python -m visualizer.resolver resolve --profile visualizer/samples/sample_full.json -o scene.json --validate
python -m visualizer.resolver resolve --profile P.json --as-of 2026-12-10 --previous old_scene.json
python -m visualizer.resolver resolve --profile P.json --emotion "awe"            # or a JSON spec, below
python -m visualizer.resolver validate scene.json
python -m unittest discover -s visualizer/resolver/tests -t .                  # 21 tests
```

From Python: `from visualizer.resolver import resolve, dumps, validate_scene`, then
`resolve(snapshot, as_of=None, previous_scene=None, emotion=None, validate=False)`.

## 2. Inputs

- **Values.** Values come only through the Yesod gather. The pipeline is
  `as_of_view -> bind -> Da'at -> descend(snapshot, tree, lexicon, as_of, daat=..., bind=...)`.
  The Da'at step runs first: the clarity map's fidelity, components and gates. Its flat
  `clarity.*` values are handed to `descend` as `daat`. No namespace reads a module directly.
- **Provenance.** Each value used carries its route, letters and station into the `explain`
  entry of the parameter it feeds. A provenance entry lists `inputs` (objects `{key, route,
  letters, station}` for gathered keys, `{key}` for earlier scene parameters), `map`, `rule`,
  `status`, `basis` and `value`.
- **Order.** Da'at, clarity, sky, metal, form, motion, familiar, clarity compose, style. Each
  namespace can read the gather and the namespaces before it. Clarity compose can read all of
  them up to the familiar.

## 3. What each step writes

- **clarity.** Fidelity `F = C * (0.3 R + 0.3 K + 0.4 Q)` per instrument, with the total weighted
  by the map. The 16 body zones come from the zone weight matrix: a 0.04 floor, then each zone's
  column renormalised to sum to 1, then the kalapurusha boost. Also written: the emergence scale,
  the six stages (membrane, struggle, melt, shake_off, figure, manifest), the struggle cycle, the
  body plan and the push targets.
- **sky.** The frame (lagna east, culmination, mirror), each graha's longitude, theta and
  position, dig bala, combustion, the dasha halos, the Saturn fields, the band, the lights and the
  stars. The sky shows one birth-chart reading, the one with the higher fidelity (Jyotish on a
  tie; `sky.tradition`); both stay in the gather (implementation_plan.md D7). When the Babylonian
  reading leads, always so with no Jyotish chart, `sky.mode = "babylonian"`: the seven
  bodies with their gods, the frame from `babylonian.extra.frame` (true for `full`, conventional
  for `place` and `date`, `sky.frame.conventional`), the band in the 12 Babylonian signs, the
  Moon's uncertain arc, no nodes, lagna, nakshatras, halos or Saturn layer (skybox.md section
  13). With neither the sky is neutral: `sky.mode = "neutral"` and the band is hidden.
- **metal.** Planetary strength S(p), the weights, tarnish, anisotropy angle, smoke (Rahu) and
  fleck (Ketu). Also the material tables the shader takes: f0, F82 tint, roughness pair, tarnish
  films, and the order.
- **form.** Candidate strengths are combined by noisy-OR, merged and converged. Also written: the
  primary, the attempts, the deformations, the surface, the vessel, the setting, the symmetry,
  the attributes, the companions, shadow and union, the glyphs, the layers, the detail, the
  grain, the depth, the cohesion, the polarity, the figure stage, the library entries used, and
  the track.
- **motion.**
  - The drivers, the rest state, the style scores and presets, the demeanours (top three, or
    "unformed"), the pulse, the ghosts and the summaries.
  - The emotion space is open. `motion.emotion.space` lists every emotion and mixed state the map
    knows. `--emotion` takes a name, a mixed state, a list `[{name, weight, intensity}]`, or raw
    `{"v": .., "a": .., "d": ..}`. Without it, affect is drawn from flags across all axes.
  - `borderline.flags.*` are never read by motion, or by any other scene step.
  - `borderline.flags.self_harm_positive` is raised in analysis only. The scene does not react to
    it, and a test checks that flipping it leaves the scene unchanged.
- **familiar.**
  - From Jyotish: the yoni of the seventh or of the Moon, the vahana, the fantastic form, the
    tier and the sureness.
  - When the Babylonian reading has the higher fidelity (always so without a Jyotish chart), the
    Babylonian tier: the sign figure of the Moon's Babylonian sign, or the Sun's when the Moon's
    is uncertain (familiar.md 5.5). `familiar.tradition` records which reading the familiar read.
  - With neither, the western zodiac is the fallback: the tropical Sun sign from the birth date
    at local mean noon.
  - `familiar.body` gives the renderer the creature's parts (features, size class, silhouette,
    gait, kind) from the map's creature table.
- **style.**
  - The stage rows are cross-faded by the fraction of emergence. On top of them sit the rules, the
    demeanour axes, `emotion_response` and the preset deltas.
  - `style.stage_rows` repeats the stage table, without its `look` text, so that the renderer can
    show other points of the emergence scale.
- **Per-frame rules.** Rules that depend on the frame are not resolved. Each namespace lists them
  in its `*.frame_rules` (`style.frame_rules`, `familiar.frame_rules`), and the renderer evaluates
  them.

The output is deterministic. The same profile, as-of date and options give byte-identical JSON:
keys are sorted, and `resolved_at` is left out.

## 4. Renderer

`modules/visualizer/renderer/`:

| File | What it holds |
| --- | --- |
| `renderer.js` | The frame |
| `geometry.js` | Meshes |
| `tree.js` | The soul's rise, the alchemical circle and the Tree of Life |
| `gl.js` | WebGL2 helpers |
| `embed.js` | `mountSoul(canvas, sceneOrUrl, opts)` |
| `index.html` | The demo |
| `scenes/` | The four samples, resolved (`python -m visualizer.resolver resolve --profile visualizer/samples/<s>.json -o visualizer/renderer/scenes/<s>.scene.json --validate`; for `sample_full`, add `--armillary visualizer/astrofait/sphere.sample.json`, or its scene loses the armillary) |
| `headless_check.cjs` | The headless check |
| `screens/` | Its screenshots |

**Shaders.** It uses the shaders as they are:
- `ps1_vertex` with `hologram_fragment`, with `STYLE_WITH_METAL` and `metal_sheen` pasted in at
  the include marker;
- `atmosphere_post`, all six passes;
- `afterimage_pass`, MRT with `u_postFollows = 1`.

Every sampler is given its own unit, found by reflection. Small helper shaders of its own: the
sky, the shadow-depth pass and a copy pass for summing the bloom levels.

**Frame.** The frame order is the one in `atmosphere_post.glsl`:
1. shadow map;
2. sky and world into the HDR scene buffer;
3. fog;
4. soul, familiar and hidden layers;
5. afterimage;
6. rays, then bloom, then grade;
7. NEAREST blit at an integer scale, letterboxed;
8. native-resolution sheen.

The scene buffers are RGBA16F when `EXT_color_buffer_float` is present, and RGBA8 when it is not.

**The soul.**
- **Body.** An icosphere whose radius is a blend of an animated amorphous blob and the form
  library. There is one radial shape per attempted form:
  - `assembly`: a robed figure from signed distances;
  - `lathe`: the vessel profile;
  - `solid`: a polyhedron;
  - anything else: a lobed blob.
  The symmetry order adds ripples. Before the figure settles, the body cycles through the
  attempts, then holds the primary.
- **Membrane.** An amorphous skin over the body, drawn in the membrane register.
- **Inner figure.** A blocky person inside, throwing a punch toward the strongest push site. The
  push sites come from `clarity.body_plan` and `clarity.struggle`.
- **Ghosts.** Ghost poses are drawn in the figure layer. Hidden traits (motion ghosts below the
  present threshold) go only into the afterimage.
- **Halo.** Halo rings, from `style.halo_*`.
- **Familiar.** Built from `familiar.body.features` and set beside the soul.
- **Sky.** Graha discs and glows from `sky.graha.*.position`, the 27 nakshatra boundaries on the
  ecliptic band, the dasha halos, the eastern glow and the stars. In `sky.mode = "babylonian"`:
  the seven bodies (the same uniform array, padded to 9), the band in 12 segments from
  `sky.band.sign_colour`, each filled with its `sign_opacity` as the fill weight (the Sun's and
  the Moon's signs stand out; Babylonian council, `docs/audit/babylonian-council/resolution.md`
  §2.1), no halos, and for a body with
  `uncertain_arc` (the Moon on a date-only reading) a soft smear along the ecliptic over the arc,
  its disc at reduced opacity.
- **World.** Terrain with hills beyond the clearing, the plinth, mist cards and height fog.

**Emergence scrubber.** The demo shows any point `e` of the emergence scale. The style values are
`scene value + row(e) - row(own)`, where `row` cross-fades `style.stage_rows`, so the subject's
own deltas travel with the scrubber. The struggle envelopes are functions of `e` and time (proposed):

| What | When, in units of e |
| --- | --- |
| Membrane rounds and holds | to about 1.9 |
| Pushes and the inner figure | 0.35 to 2.7 |
| Form takes shape | 0.9 to 2.3 |
| Tear | 1.6 to 3.1 |
| Melt | peaks at about 0.6 near 2.55, about halfway down the body |
| Shake-off | scatter and jitter bursts, 2.85 to 4.05 |
| Waver | from 4.2 |

The demo shows stage names only, the as-of date and the dasha lords. It shows no numbers.

**Embedding.** `window.Soul.embedRenderer(canvas, sceneOrUrl, opts)` in `ui/prototype/js/soul.js`
loads `embed.js` on demand. Its controller offers `setEmergence`, `setScene`, `loadScene`, `play`,
`pause` and `dispose`. `tap(x, y)`, `setMode("tree" | "rest")` and `treeState()` work the soul's
rise (`motion.md` 11.2). `opts.rendererBase` sets the renderer folder; the default is
`../../modules/visualizer/renderer/`.

**Headless check.** From the repository root:

```
NODE_PATH=$(npm root -g) node modules/visualizer/renderer/headless_check.cjs [--gl=swiftshader|angle]
```

It serves the repository, renders both samples at several stages in headless Chromium, fails on
any console error, page error or GL error, and writes the screenshots to `renderer/screens/`.
The `tree-*` shots also check that every sphere is found where it is drawn, and print the time of a
frame at rest and risen.

**Pages.** `.github/workflows/pages.yml` builds a site that keeps the repository paths:
`ui/prototype`, `modules/visualizer/renderer` and `modules/visualizer/shaders`, plus an index
page. It resolves the sample scenes first. It runs on `workflow_dispatch` only, and Pages itself
is not switched on.

## 5. Proposed choices

- **Stars.** `sky.stars.count = round(600 + 5400 * clarity.form_resolution)`, and
  `sky.stars.seed` is the CRC32 of the birth time.
- **Pole signs.** The rf pole is read with R as the positive sign. Polarity is `1 - 2 * norm`.
- **Vigour.** `motion.vigour` comes from digit_symbol.
- **Western fallback.** Uses `subject.birth.lon` (a new key) or `jyotish.extra.lon` for local
  mean noon.
- **metal.drift.** Stays at 0.02 in the scene. The renderer multiplies it by
  `motion.tempo_mult`, because motion resolves after metal.
- **Per-frame rules.** Left to the renderer, through `*.frame_rules`.
- **Tracks.** When two tracks claim the station, the later rule wins. Sade Sati sets
  opus_colours; the stage mean sets individuation.
- **form.depth.** Capped by `clarity.geometry_lod`.
- **soir_want.** `max(0, soir.desire - soir.behavior)`. The high stage is the sum of the third and
  fourth anima_animus stage shares.
- **Fidelity coverage.** An item that was not asked counts as present.
- **Expression grammar.** The expression grammar gets three extensions, which the familiar map uses
  (`resolver/expr.py`).
- **Renderer.**
  - The struggle envelopes above.
  - Shape mapping:
    - assembly gives a robed figure;
    - lathe gives the vessel profile;
    - solid gives a polyhedron;
    - other primitives give a lobed blob.
  - Familiar placement: 42 to 68 degrees to the side of the soul, from `familiar.home_theta`.
  - Camera presets for `style.cam_angles`.
  - The early-stage point cloud (`style.point_count`) is not drawn.
