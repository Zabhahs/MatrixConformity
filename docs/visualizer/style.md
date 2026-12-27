# Visualizer: the render style (`style.*`)

How the soul looks: the render style the finished scene is drawn in. Every scene parameter here
is named `style.*`. The machine-readable version is
[`modules/visualizer/maps/style.json`](../../modules/visualizer/maps/style.json); the shaders are
in [`modules/visualizer/shaders/`](../../modules/visualizer/shaders/):
`ps1_vertex.glsl`, `hologram_fragment.glsl`, `afterimage_pass.glsl` and `atmosphere_post.glsl`.

The owner's brief: "It should be like a strange, angelic hologram or afterimage, something like a
ps1 game's strange fever dream... ethereal, expressive, and evocative avatars that emerge from a
less defined state to a more defined one." Later additions: emergence is a struggle (a membrane
blob with a figure inside pushing against it, then a figure that takes shape, melts, and shakes
the melt off); emotion is an open space with named presets; the anima/animus walks beside the soul
as a familiar creature; and the overall vibe of the render "should resemble valheim". That
last instruction is read as a set of techniques: crude geometry and pixelated textures under a
modern lighting stack (volumetric fog, god rays, bloom, soft shadows, time-of-day sky and
weather, a painterly grade).

So the style has two registers:

- **The world**: grounded and beautiful. Low-poly terrain, a stone plinth and pixel textures in
  layered mist, lit by a modern lighting stack driven by the Jyotish sky.
- **The soul**: the strange thing in that world. A translucent PS1-era hologram that jitters and
  flickers, wears scanlines, and leaves afterimages that the fog and god rays catch.

Each value below is a concrete number for the owner to tune. Each mapping row is marked
`sourced` when the link between its input and the look it drives is stated in a repository
document (OBJECTIVE, a module document, the lexicon, or another visualizer layer's document) and
`proposed` when it is this design's own.

Style runs last in the resolver order (clarity-and-scene.md 6.1: clarity → sky → metal → form →
motion → style), so it may read every other namespace and none reads it.

---

## 1. The PS1 layer: what each technique is for

The soul is a dream rendered by a machine that cannot quite hold it. Each limitation of that
hardware stands for a way the soul is not yet fully present. Each one weakens as clarity rises,
but the defined soul still keeps a trace of it.

| Technique | Parameter | What it is for here |
|---|---|---|
| Low polygon budget | `style.poly_budget` (per stage: 0 / 80 / 240 / 600 / 1200 / 2000 triangles); membrane `style.membrane_budget` 80-320 | The form layer gives signed-distance fields (forms.md); style polygonises them (surface nets, then edge-collapse decimation to the budget). Few triangles = a soul only sketched. Stage 0 has no triangles at all: `style.point_count` 1200 points. |
| Vertex snapping to a coarse screen grid | `style.snap_px = max(1, internal_res.w / clarity.vertex_snap)` (4 px at haze, 1 px from figure up) | No sub-pixel precision: vertices jump whole cells, edges crawl, the figure trembles even when still. That uncertainty of position is the soul's uncertainty. |
| Fixed-point object space | `style.obj_quant` 64 → 1024 steps per radius | Positions lose precision before projection; close to the camera the surface swims. |
| Affine texture mapping | `style.affine` 1.0 → 0.4 (world surfaces `style.world_affine` 0.7) | Textures and Gouraud colour interpolate in screen space, so surfaces warp and swim as the soul turns, as if the matter does not yet hold its shape. Implemented in GLSL ES 3.00 (which has no `noperspective`) by sending value·w and w and dividing per fragment. |
| Low internal resolution, nearest upscale | `style.internal_res` (16:9) 256×144, 320×180, 384×216, 480×270, 560×315, 640×360 | Everything renders into a small buffer, then `blitFramebuffer` with NEAREST at the largest integer scale, letterboxed in `style.void_colour`. The picture sharpens as the profile fills. |
| 15-bit colour, ordered dither | `style.colour_bits` 3 / 4 / 5 / 5 / 5 / 5; `style.dither` 1.0 → 0.6 | The PS1 GPU's 4×4 dither table (−4 0 −3 1 / 2 −2 3 −1 / −3 1 −4 0 / 3 −1 2 −2, in 8-bit units) is added before truncation. At haze the soul has 512 colours (9-bit); from apparition on, 32 768. Dithering happens twice: on each body fragment (per-primitive, as the hardware did) and on the final frame. |
| Draw distance and fog | `style.fog_near`/`fog_far` for the avatar's per-vertex depth cue; the world uses height fog (section 7) | The avatar fades into the atmosphere by per-vertex fog (Gouraud, faceted). The world's draw distance is `style.world_draw_distance` 70; the fog has closed well before it. |
| Per-vertex Gouraud lighting | `style.light_steps` 4 → 32 → 0 (continuous at manifest) | Key, rim and accent lights from `sky.light.*`, ambient, and the soul's own light are summed per vertex and quantised before interpolation. Big flat gradients across big triangles are the look. |
| Textures and palette | `style.texture_res` 0/16/32/64/64/128 texels; `style.clut_size` 4/8/16/16/256/256; `style.palette` | NEAREST, no mipmaps, palette-indexed (CLUT). The palette is the active symbols' colours (OBJECTIVE 2.8), weighted by `clarity.symbol[id].value`, plus ramps to the void and to white. |

**The metal sheen is the one thing allowed to be sharp.** The metal layer's sheen
(metals.md 5, `metal_sheen.glsl`) is evaluated per fragment, never per vertex. Up to the hologram
stage it is drawn inside the low-resolution buffer like everything else. From there
`style.sheen_res_mix = smoothstep(0.6, 0.95, clarity.sheen_sharpness)` moves it into a separate
native-resolution layer, drawn over the upscaled frame with the same shader (`u_sheenOnly = 1`).
That layer is sharp in shape but still quantised to 15-bit colour (`style.sheen_dither` 0.5).

The reason: the planetary metal is the incorruptible part of the soul (gold does not tarnish), and
it comes from the most exact input the profile has, the birth chart. Arriving at definition is
then a visible event: the edge of light becomes too precise for the world around it. Gouraud
lighting and the per-fragment sheen coexist by addition. The body takes the Gouraud colour and the
metal's `bodyAtten`, and the sheen adds on top (metals.md 5.4).

## 2. The angelic hologram

| Element | Parameters | Treatment |
|---|---|---|
| Additive translucency | `style.blend_additive` 1.0 → 0.35 | Premultiplied output with `blendFunc(ONE, ONE_MINUS_SRC_ALPHA)`. Alpha carries only the non-additive share, so one blend state spans pure additive (B + F) to ordinary translucency. The shadow of a hidden trait uses `REVERSE_SUBTRACT` (B − F), the console's subtractive mode. |
| Fresnel-weighted opacity | `style.opacity_face = 0.04 + 0.86·(1 − clarity.translucency)/0.85`, `style.opacity_rim` 0.5 → 1.0, `style.fresnel_power` 1.2 → 3.5 | Faces turned to the viewer are nearly empty; silhouettes are solid light. The Fresnel term is computed per vertex, so it facets with the mesh. |
| Screen-door transparency | `style.screen_door` 0.8 → 0 | At low stages, opacity becomes an on/off 4×4 stipple (mesh transparency): the ghost is literally full of holes. |
| Scanlines | `style.scan_density` 30 → 120 lines per frame height, `style.scan_speed` 10 → 3 lines/s, `style.scan_depth` 0.6 → 0.1 | Rolling cosine bands in internal-pixel space. |
| Interference band | `style.band_amp` 0.6 → 0.1, `style.band_speed` 0.08 frame/s, `style.band_width` 0.06 | One slow bright band travelling up the figure (a hum bar). |
| Chromatic separation | `style.chroma_px` 2 → 0.3, `style.chroma_angle`, `style.chroma_red` | Each colour channel evaluates the opacity field at its own screen offset. The Fresnel term at the offset is extrapolated from its screen derivatives, so the R and B edges split at the silhouette. The trail gets its own split (`style.trail_chroma_px`). |
| Flicker and dropout | `style.flicker` 0.6 → 0.03 at `style.flicker_hz` (= `motion.flicker_hz`); `style.dropout_rate` 0.6 → 0.02 per s, `dropout_len_s` 0.12, `dropout_rows` 4 | Whole-figure brightness drops per tick; row blocks go dark for 0.12 s like tape dropout. `style.audio_dropout_link` 0.5 gates the sound with them. |
| Halo / nimbus | `style.halo_intensity` 0.4 → 0.75, `style.halo_radius` 1.8 → 1.4 radii, `style.halo_colour` | A camera-facing disc behind the soul, (1 − r)² falloff, dithered, with three thin rings. Colour: the gold-to-white ramp of the heaviest `metal.weight.<m>`, mixed 50% with the tint. |
| Secondary geometry | `style.halo_kind`, `style.secondary_opacity` 0 → 1, `style.secondary_spin_hz` 0.03, `style.secondary_register` | Drawn from `form.attributes` (halo, wings, veil, crown, wreath), `form.glyphs` placed orbit or crown, and `form.vessel`. If the form gives none of halo, wings or veil, the shape comes from the lexicon (`tables.secondary`): rings from `dante_three_circles` and `dante_nine_heavens`; petal tiers from `dante_celestial_rose`; nested shells from `descartes_kepler_mysterium` and `vas_hermeticum`; a glyph disc from `fmab_transmutation_circle` and `self_mandala`; a tube torus from `ouroboros`; feathered vanes (thin blade fans, never bird anatomy) from `phoenix`, `puer` and `cw_bird`. Secondary geometry is drawn thinner, fully additive, edge-only and scanning 1.6× faster. |
| Light from the figure | `style.selflight` 0.25 → 0.55 | A term in its own Gouraud lighting; a point light on the plinth and ground (`style.world_figure_light_radius` 2.5); light scattered in the fog around it (`style.atmo_figure_scatter` 0.25, radius 1.8). At night the soul's exposure goes to 1.0 (`style.time_of_day.night.figure_exposure`) and it is the brightest thing in the world. |
| Tint | `style.tint`, `style.rim_tint` | Base #cfe6ff (cold angelic white-blue) mixed toward the top palette colour by `clarity.saturation`. The rim takes 0.6 of `sky.light.rim.*` (the lagna dawn behind the soul) and 0.4 of the tint's complement. |

## 3. The afterimage

Two mechanisms run together:

1. **Frame feedback** (`afterimage_pass.glsl`). A history buffer at internal resolution is
   decayed, slid, scaled and fragmented each frame, then the present figure is fed in with `max`.
   The composite shows the history from before this frame, so the present is never doubled.
2. **Stored poses**. `style.ghost_count` previous poses, `style.ghost_interval_s` apart, are drawn
   as discrete hologram ghosts at falling opacity (`style.ghost_gain` 0.35 for the oldest).

| Parameter | Value | Reads |
|---|---|---|
| `style.trail_decay` (retention per 1/30 s, frame-rate independent) | starts at `clarity.afterimage_persistence` (0.9 → 0.2), then + 0.25·agitation + 0.06·min(`motion.velocity`, 3) + 0.15·(1 − `motion.definition`), + emotion terms; capped at 0.35 when `motion.settle` ≥ 0.5 | agitation = clamp(0.45·`motion.instability` + 0.25·`motion.anger` + 0.2·`motion.pain_inst` + 0.1·`motion.flare_env`) · (1 − 0.8·`motion.settle`) |
| `style.ghost_count` | stage 0/4/3/2/1/0, + round(5·agitation), 0 when settled | |
| `style.trail_break` | max(emotion terms, 0.6·`motion.fracture` + 0.4·`motion.seam_strain`); up to 35% of 8 px blocks erased per frame, others shifted | agitated motion leaves broken trails |
| `style.trail_drift`, `style.trail_zoom` | half the soul's screen velocity in the opposite direction, plus 0.3 px/frame upward (afterimages rise); zoom 1.003 per frame | |
| `style.trail_complement` | 0 → 0.4 (afterimage stage) → 0.1; + 0.3·negative valence | rotates the trail's hue toward its complement: a retinal negative afterimage |
| `style.trail_floor` | 1.5/255 per frame | so 8-bit trails clear completely instead of burning in |

Contentment leaves almost none: with `motion.settle` ≥ 0.5 the retention is ≤ 0.35 (gone in
about two frames) and no ghost poses are drawn. A soul in agitation keeps a smear of 0.3-0.6 s and
five or more ghosts, fragmented into blocks.

**Hidden traits live in the afterimage first.** Each `motion.ghosts` entry is drawn into a
separate hidden buffer that feeds only the history, with gain `visibility × style.hidden_gain`
(0.8) and in its complementary hue (`style.hidden_complement` 1). It enters the present frame only
with opacity `smoothstep(t, t + 0.3, visibility)`, where t = `style.hidden_present_threshold`
(0.6). A half-emerged trait is therefore seen only in the trail, a negative of itself lingering
where the soul has just been. The shadow source is also drawn in the present with subtractive
blending (B − F) at 0.3. The unexpressed share of an emotion (`motion.emo.leak`, masked or
suppressed display) is handled the same way: the trail parameters respond to the emotion at
1 + 2·leak strength while the present shows only what is expressed (`tables.demeanours.leak`).
What the person does not show is seen in their afterimage.

## 4. Emergence: the six clarity stages

Stages are the clarity layer's (clarity-and-scene.md 3.2): `clarity.emergence_stage` 0-5, with
`clarity.emergence` cross-fading each `tables.stages` row into the next.

| Stage | Look |
|---|---|
| 0 **haze** | 256×144, 9-bit colour, full dither. No polygons: 1200 dithered points in the shape of the primary form, inside a membrane blob (80 tris) above the plinth, in thick mist. The figure inside shows only as pressure on the membrane. Scanlines 0.6, flicker 0.6, 80% screen-door, no secondary geometry, a soft nimbus. Camera far (6 radii), drifting, no cuts. Sound 8 kHz, 6-bit, zero-order hold, reverb 0.7. |
| 1 **afterimage** | 320×180, 12-bit. An 80-triangle ghost barely drawn in the present (`present_gain` 0.15) but fed fully into a long trail (gain 1.2, complement 0.4, 4 ghost poses). The soul is seen as the trace it leaves. Membrane still whole; snap ~5 px. |
| 2 **apparition** | 384×216, 15-bit. A 240-triangle flickering low-poly ghost, full affine swim, faceted, scanlines 0.45, dropout 0.3/s, 32-texel textures in 16 colours. Forms take shape and melt; first secondary geometry at 0.3. |
| 3 **hologram** | 480×270. A translucent faceted figure (600 tris), rim-lit against the sky; nimbus and secondary geometry readable; melts are shaken off; affine 0.85; cuts every ~24 s. |
| 4 **figure** | 560×315, 1200 tris. A defined figure with half its sheen in the native-resolution layer; it casts a faint stippled shadow on the plinth; trails short; it turns to address the viewer (gaze 0.7). |
| 5 **manifest** | 640×360, 2000 tris. Sheen fully sharp, dither 0.6, scanlines 0.1, flicker 0.03, affine 0.4, continuous Gouraud. Occasional waver only. Sound 22 kHz, 16-bit, Gaussian interpolation. |

**Strong at low clarity and receding:** snap, fixed-point swim, affine warp, low colour depth,
dither strength, screen-door, scanline depth, flicker, dropout, chroma split, trail gain and
complement, mist (via `clarity.sky_detail`), reverb.
**Appearing only at high clarity:** the native-resolution sheen (figure and manifest), the
soul's shadow, the plinth reflection, viewer address, full secondary geometry, continuous
lighting, 128-texel textures and 256-colour palettes.

### 4.1 The struggle: membrane, push-through, melt, shake-off, waver

The clarity layer runs the cycle (`clarity.struggle.*` and `clarity.manner.*`, states blob,
forming, hold, melt, shake, slump, waver); style gives each state its look. The vertex stage
(`ps1_vertex.glsl` step 0) carries every deformation.

| State | Look | Parameters |
|---|---|---|
| **Blob** | An amorphous membrane: the primary form's mesh pulled toward a sphere (`style.membrane_round = 0.85·clarity.struggle.membrane`) and inflated 0.25 radii. It is translucent, with subsurface glow strongest face-on and where stretched (`style.membrane_sss` 0.5, colour = tint warmed 40% toward #ff9a9a). Thin-film interference fringes run across the stretched surface (`style.membrane_film = 2 + 8·push_stretch`); the hologram scanlines and band cross it. The figure inside is drawn at `style.inner_gain = 0.35 + 0.65·(1 − membrane)`. | `membrane_*`, `inner_gain` |
| **Push-through** | Up to four push sites. Each is a Gaussian bulge of angular radius `style.push_width = 0.55 − 0.25·clarity.struggle.imprint_sharpness` and height `w = env·force·clarity.struggle.push_stretch`. The envelope rises over `push_rise_s`, holds, then sinks as a damped spring at `rebound_damping`. Where stretched, the membrane thins (`style.membrane_thinning` 0.6) so the fist, palm or face pressing it shows through, and the film fringes tighten. Above `clarity.struggle.tear_threshold`, `style.tear_open` opens the most stretched patch with a ragged dithered edge. The part is seen defined through the tear (present gain 1, dither 0.5, scan depth 0.15) until it heals. `motion.demeanour.force` narrows the bulge (×(1.2 − 0.4·force)). | `pushes`, `push_width`, `tear_open` |
| **Forming** | The figure stipples in from below as the membrane lets go: melt runs backwards (`style.melt = 0.6·(1 − progress)`, sag 0.2), membrane rounding falls to 0. | |
| **Melt** | `style.melt = progress·clarity.struggle.melt_depth`. Vertices sag, more toward the base (`style.melt_sag = 0.6·melt_depth`); the base spreads (`style.melt_spread` 0.3). 20% of downward-facing vertices become drip strands up to 0.5 radii long that pool on the plinth top rather than pass through it. The melted surface is removed by the ordered stipple (`style.melt_dissolve` 0.55). The held shape lingers: the pose at melt onset is drawn unmelted into the hidden buffer at `style.melt_linger` 0.8, fading over `melt_s`, with trail retention +0.06, so the defined figure stays as an afterimage while its body runs down. | `melt*`, `drip_*` |
| **Shake-off** | A snap: for two frames the fixed-point grid halves and the snap cell triples. Every face flies out along its centroid direction (`style.shake_scatter = clarity.manner.shake_amplitude·(1 − progress)²`) and regathers with an ease-out over `clarity.manner.shake_s`. A 24 Hz per-vertex jitter burst (`style.shake_jitter`) and a +1.5 px chroma split decay with it, and the melt is wiped off as (1 − progress)³. `motion.demeanour.recovery` scales the jitter (×(1.5 − recovery)). | `shake_*` |
| **Slump** | The melt completes and the membrane closes back over it. | |
| **Waver** | At high clarity the held figure sways laterally: `style.waver = 2·clarity.struggle.waver_amplitude·sin(π·progress)`, a wave travelling up the body, with a +0.5 px chroma pulse. | `waver` |

## 5. The fever-dream register

**Camera.** `style.cam_mode` drift, orbiting at `style.cam_drift_deg_s` 1.2°/s with a 0.07 Hz
vertical bob of 4°. `style.cam_fov_deg` 50, distance 6 → 4 radii by stage. Hard cuts arrive at
exponential intervals of mean `style.cam_cut_interval_s` (none at haze, 40 s at afterimage, 20 s
at figure and manifest). A cut lands on one of five fixed angles (`tables.camera_angles`) with
`style.cut_blackout_frames` 1 frame of black, no tween:

- **regard**: eye level, face to face.
- **icon**: from below, 18° up, the nimbus framing the head.
- **witness**: high three-quarter at 1.4× distance, the plinth and mist visible.
- **profile**: side on, so chroma and trails read as horizontal streaks.
- **over**: from behind and above the soul, looking east into the lagna glow and the key light,
  where the god rays are strongest.

**Address to the viewer.** The soul's front turns toward the camera by `style.gaze_track`
(0 at haze → 0.85 at manifest, × (0.5 + 0.5·`motion.gaze`)), with lag `style.gaze_lag_s` 2.5 s.
At a cut, with probability `style.gaze_precut` 0.35 it is already facing the new camera. It knew
where you would be.

**Grade.** Lift #050410 toward the void, per-channel gamma (1, 1, 1.05), gain (1, 0.98, 1.04),
`style.grade_warmth` ± from emotion, `style.grade_saturation = clarity.saturation ×` emotion terms
× (1 − 0.4·`sky.saturn.veil`). The painterly grade and tone curve of the world register sit before
these (section 7.5).

**Sound in the same era's idiom.** The sound engine's output (owned elsewhere) is resampled to
`style.audio_sample_rate` (8 000 → 22 050 Hz) and requantised to `style.audio_bits` (6 → 16, no
dither: the hiss is wanted), with zero-order hold at low stages (aliased and metallic) and 4-point
Gaussian interpolation from hologram up (soft and muffled). The low-pass is
min(`clarity.lowpass_hz`, 0.45·sample rate). The reverb is a 4-comb, 2-allpass network with a
feedback echo: mix 0.7 → 0.35, RT60 8 → 3 s, echo 280 ms at feedback 0.45, predelay 60 ms. Wow is
0.8% → 0.1% at 0.6 Hz. The bus gates with visual dropouts at `style.audio_dropout_link` 0.5.

## 6. Demeanour and emotion at the style level

Motion gives a continuous emotion space and named vocabularies: `motion.emotion.valence`
(−1..1), `.arousal` (0..1), `.dominance` (−1..1), `motion.emotion.blend` (names from motion.json's
89-emotion table), `motion.demeanour` (top three of 22 demeanour regions) and the four demeanour
axes. Style responds in three layers, in this order:

**1. Coordinates** (`tables.demeanours.emotion_response`, a delta per coordinate; arousal is
centred at 0.3):

| Coordinate | Style response |
|---|---|
| Arousal ↑ | trail retention +0.2, ghost poses +5, trail break +0.5 above mid, snap ×(1 + 0.8·excess), scan speed ×(0.6 + 1.2·a), band +0.2, jitter burst |
| Valence ↓ | dropout +0.3, saturation ×(1 + 0.25·v), trail complement +0.3, trail break +0.3; with arousal: flicker +0.25, wow +0.4% |
| Valence ↑ | warmth +0.12·v, self-light +20%; with low arousal, bloom +0.25 |
| Dominance ↑ | nimbus ×(1 + 0.5·d) and radius +0.2·d, self-light ×(1 + 0.3·d), camera 0.5·d closer, gaze toward the viewer +0.3·d; with arousal: chroma split +1 px; with negative valence: red channel split +0.8 |
| Dominance ↓ | more reverb (+0.15), and with arousal (fear) colder (−0.15 warmth) and more frequent cuts (×(1 − 0.6·…)) |

**2. Emotion presets** (`tables.demeanours.emotion_presets`), one per motion preset name, weighted
by `motion.emotion.blend`. Examples: **pain (anguish)** trail complement +0.3, chroma +0.8 px,
dropout +0.2, melt dissolve +0.15. **ecstasy** self-light ×1.6, nimbus ×1.5 and +0.3 radius,
expanding trail zoom 1.012, rays ×1.4, camera to icon. **terror** warmth −0.2, saturation ×0.6,
flicker +0.3, snap ×1.5, trail break +0.5, cuts ×0.3 to witness or profile, nimbus ×0.4, fog ×1.3.
**contentment** retention ≤ 0.35, no ghosts, flicker ×0.3, no cuts. **tension** scan ×1.5 and
deeper, camera fixed. **anger** red split +1, warmth +0.15, embers +60. Also emptiness, longing
(the trail drifts toward the familiar), shame (turns away; camera behind), reverence, sexual
desire, numbness, calm. Names outside the table use the coordinate response alone.

**3. Demeanour presets** (`tables.demeanours.demeanour_presets`), for all 22 regions, weighted over
the top three. **sultry**: bloom +0.3, warmth +0.18, scan ×0.4, band ×0.5, halo toward #ff9a6a,
longer trails without complement, slow drift, gaze held with a long lag, low-passed reverb.
**overtly sexually aggressive**: harsher dither, red separation +1 along the lunge, forward-lunge
trails (drift 2 px along the lunge, ghosts at half interval, break +0.3), warm bloom, membrane
glow, camera to icon. **dissociated**: saturation ×0.4, dropout +0.5 at double length, present
×0.7, trails rising, gaze 0, camera far to witness, wet reverb, sound gated with every dropout.
Others: withdrawn, radiant, predatory, devotional, brittle, playful, imperious, clinging,
tempestuous, austere, haunted (hidden traits cross into the present 0.15 earlier), mercurial,
daredevil, melancholic, tender, feral, oracular, masked (flat present, rich afterimage) and
wounded-seductive.

## 7. The world register: atmosphere, light and setting

Crude geometry and textures, beautiful light. The world is grounded and steady; the soul is the
only strange thing in it.

### 7.1 Lighting and atmosphere stack

The hour is the real one (7.2): the renderer blends three palettes, `style.time_of_day.day`,
`.golden` and `.night`, from the real Sun's altitude. Values below are given as day / golden /
night where the palette sets them; the dasha layers (7.2) apply on top of the blend. The palette is
the owner's phase 2 amendment (2026-12-10), taken as colour and aesthetic direction from film frames
the owner described in words and drawn originally: a **cobalt day** (saturated ultramarine at the
zenith fading to a pale cyan-white haze at the horizon, soft white cloud banks low down), a **red sun
in an amber sky** at golden hour (the Sun a huge red disc, the sky orange and amber, dark clouds
rimmed in gold, a green-yellow glow near the horizon, the land in dark silhouette) and a **slate-teal
night** (the gloam slate blue-teal rather than black, the stone slate with dusky rose-brown accents,
the dome glowing gold over it).

| Layer | Parameters | Implementation |
|---|---|---|
| Sky dome | `sky_zenith` #1d4fb4 / #6a2a1e / #050a14, `sky_horizon` #a8c8e4 / #f0a040 / #2a4452; stars `star_visibility` 0 / 0.15 / 1 | The skybox's dome (skybox.md) under the blended colours: a cobalt day sky with a pale cyan-white horizon haze, an orange and amber sky at golden hour, a slate-teal night with the stars out |
| Sun disc | `sun_disc_colour` #fff8e8 / #d8301e, `sun_diameter_deg` 1.5 / 8 (day / golden; none at night, the Sun is below the horizon) | The Sun's disc at its real place: small and white by day, a huge red disc at golden hour |
| Key light | by day the Sun at its real direction, `key_colour` #fff4e6 / #ff6a2a, `key_intensity` 2.2 / 2.0; at night the Moon from `sky.light.accent.dir`, `key_colour` #a8c0d8, `key_intensity` 0.35 × `sky.moon.illumination`; × (1 − 0.7·overcast) (`style.atmo_sun_intensity`) | Per-fragment Lambert on the world (`PASS_WORLD`), per-vertex on the avatar; the shadow map and the god rays follow it |
| Sky-dome ambient | `ambient_sky` #7fa6d6 / #c87848 / #2a4250, `ambient_ground` #2a2c26 / #2a1610 / #0c1012 | Hemisphere ambient by normal.y |
| Soft shadows | `style.shadow_res` 128 → 1024 by stage, `style.shadow_softness` 2.5 texels PCF 5×5, `style.shadow_bias` 0.003, `style.shadow_strength` 1 − 0.7·overcast | A crude orthographic shadow map (12-unit half extent) made soft by wide PCF. The soul casts a partial shadow: in the shadow pass it is stippled to `style.avatar_shadow` 0.25 coverage, and PCF turns the stipple into a faint grey. |
| Height fog | `style.atmo_fog_density` 0.03 per unit at `style.atmo_fog_base_y` −1.6, `style.atmo_fog_height_falloff` 0.35 | Analytic optical depth of exponential height fog along each view ray (`PASS_FOG`) |
| Layered depth haze | `fog_near` #6d8fb0 / #5a3a2a / #1a2c34; `fog_mid` #8fb0d0 / #a8603a / #2e4a56 at 12 units; `fog_far` #c4d8ea / #f2b060 / #3d5b6e at 45 units | Colour by distance; the mid colour leans 15% toward the mahadasha halo colour (`style.atmo_fog_mid_colour` is that lean on the golden colour, mix(#a8603a, lord colour, 0.15)) |
| Sun in-scatter | `style.atmo_inscatter_colour` = 0.55·key, `style.atmo_inscatter_power` 8 (4 in mist, 16 clear) | Fog brightens looking toward the light |
| Eastern glow | `sky.horizon_glow.colour × intensity`, toward the east point | Sits in the fog directly behind the soul, which therefore reads as a rim-lit silhouette against a bright horizon |
| The armillary: the dome of the firmament | `style.armillary`: `view` dome (or full), `dome_radius` 3000; `colour_day` #b3261e (red), `colour_night` #e8b44a (gold), `emissive_day` 1.0, `emissive_night` 3.0; `opacity_day` 0.32, `opacity_night` 0.4, `sky_scatter_day` 0.65; `horizon_fade_deg` 25; `glyph_size_deg` 4, `graha_glyph_size_deg` 2.5; `spin` sidereal; `breath_hz` 0.08, `breath_depth` 0.12; `tube_sides` 4, `line_width_deg` 0.12, `minor_width_deg` 0.05; `halo_day` 0.04, `halo_night` 0.25; `full_view_distance` 2.6, `full_view_seconds` 2.5 | The subject's own chart sphere (`scene.armillary`, 7.2) seen from inside, centred on the soul at 3000 units against ridges at 800: its upper hemisphere is the sky, and the ridgelines overlap its foot. Rings, degree ticks and house circles are red by day and gold by night; the 12 sign glyphs ride the ecliptic 4° tall in Astrolog's sign colours, and the graha glyphs and orbs stand at their chart places in Astrolog's object colours, all Astrolog's own turtle strokes (`scene.armillary.glyphs`) as thin lit tubes. By day it is pale and washed into the blue like the daylight Moon; at night it is a faint gold tracery over the stars, its lower half veiled by the air toward the horizon, its glow soft in the fog. It fades toward the horizon, turns about the celestial pole at the real sidereal rate and breathes gently. `view` full eases the camera out to show the whole globe. |
| The Moon and the Eye-moon | `style.sky_bodies`: `moon_diameter_deg` 3.0, `eye_moon_diameter_deg` 40, `eye_moon_anchor` fixed at `eye_moon_fixed_az_offset_deg` −26 / `eye_moon_fixed_alt_deg` −4 off the camera's forward axis (`moon`: `eye_moon_offset_deg` [−14, 6] from the real Moon), `eye_moon_colour` #a8c4e6, `eye_moon_engraving` 0.1, `day_fade` 0.6, `moon_surface` moon, `eye_moon_surface` eye | The real Moon stays small at its true place for the viewer and the clock, its phase from the real Sun. The Eye-moon replaces the Earth and hangs low in the sky behind the soul, always in view, about 40° across. Its face recreates the owner's own reference image of the moon one to one, drawn in this project's style from vector data (`renderer/eye_moon_pattern.js`; the image itself stays out of the repository): the tall almond eye in its ring, the medallion beside it, the ribbon bands looping between them and sweeping to the limb, the concentric limb arcs and the filigree, painted at 512 texels in 15-bit colour with ordered dither, the engraving a shade lighter and darker than the face. By day it is washed into the blue like the daytime Moon and dissolves into the haze at its lower edge; at night it glows faintly silver-blue against the stars. Lit by the real Sun. |
| God rays | `rays_strength` 0.4 / 1.0 / 0.8 × (1 − 0.7·overcast) × (1 + 0.5·clear), `style.post_rays_threshold` 0.9, `style.post_rays_density` 0.85, `style.post_rays_decay` 0.965, 32 samples, half resolution | Screen-space radial march toward the key light's screen position, fading as the light moves behind the camera |
| Bloom | `bloom_strength` 0.35 / 0.55 / 0.65 (+0.2·mist), `style.post_bloom_threshold` 1.1, `style.post_bloom_knee` 0.4, `style.post_bloom_levels` 2 → 4 | HDR, half resolution, separable 9-tap Gaussian with LINEAR filtering: the bloom is the one smooth thing over a pixelated frame |
| Tone curve and exposure | `exposure` −0.3 / −0.2 / 0.0 stops; soul `figure_exposure` 0.6 / 0.75 / 1.0; fitted filmic curve | `PASS_GRADE` |
| Painterly grade (the LUT, as a function) | shadows × (0.88, 1.0, 1.04) toward teal, highlights × (1.08, 1.0, 0.86) toward amber, crossing at luminance 0.45; S-curve contrast 1.12 about mid grey; midtone saturation 1.15 (calm extremes, rich middles); vignette 0.3; then `style.grade_*`; final 15-bit dither 0.8 | Procedural in `PASS_GRADE`. A 32³ LUT strip can be baked from the same function for engines that want a texture. |

The flat defaults are the golden-hour palette (the red-sun amber one since the phase 2
amendment): `atmo_fog_near_colour` #5a3a2a, `atmo_fog_mid_colour` #a8603a (before the mahadasha
lean), `atmo_fog_far_colour` #f2b060, `atmo_ambient_sky` #c87848, `atmo_ambient_ground` #2a1610,
`atmo_sun_colour` #ff6a2a, `atmo_sun_intensity` 2.0, `post_exposure` −0.2, `post_bloom_strength`
0.55, `post_rays_strength` 1.0. The dasha factors apply on top of them as above (sun ×(1 − 0.7·overcast),
rays ×(1 + 0.5·clear), the mid fog's lean); the renderer reads the hour's values from
`style.time_of_day` and carries the same defaults.

### 7.2 Time of day from the real Sun; weather from the sky

**Time of day matches real life** (owner, 2026-12-10). The renderer computes the real Sun's
altitude `a` (degrees) for the viewer's place and the current clock (NOAA solar position,
recomputed every 30 s) and blends the palettes continuously:

```
night  = 1 − smoothstep(−8, −2, a)
day    = smoothstep(8, 18, a)
golden = max(0, 1 − night − day)
```

The place is `scene.sky.observer` = `{lat, lon, tz}`, the birth place from `subject.birth.*`
(maps/skybox.json rule 55); the app may pass a better one (`opts.observer`, the device's location,
only when permission is already granted; the app never prompts for it). By day the key light is the
Sun at its real direction; at night it is the Moon (`sky.light.accent.dir`), scaled by
`sky.moon.illumination`. The resolver no longer chooses an hour: there is no `style.atmo_time`.

**The armillary: the dome of the firmament** (owner, 2026-12-10, phase 2). `scene.armillary` is the
subject's own chart sphere: Astrolog's chart sphere (`-XX -X3`, sidereal Lahiri, whole signs, the
grahas, mean nodes, Ascendant and MC), computed on the server from their birth data and cached per
birth (astrofait-render.md section 5), with Astrolog's own sign and object glyphs as polylines
(`scene.armillary.glyphs`, astrofait-render.md section 6). The soul scene shows it the way
Astrolog draws the chart sphere seen from inside (`renders/sphere.png`): its zodiac with the sign
glyphs and degree ticks, the graha glyphs, the horizon, meridian and house circles, as a glowing,
half-faded hemisphere vaulting over the whole sky. It gives the skybox titanic scale, the way the
world tree does in Valheim: the sphere is centred on the soul and far larger than the land
(`dome_radius` 3000 against ridges at 800), so thousands of evenly spaced degree ticks and house
lines converge toward the horizon, where the ridgelines overlap its foot. Haze grades it: clear
and glowing near the zenith, fading into the gloam toward the horizon (`horizon_fade_deg`).

- **Colour (c).** Rings, ticks and house circles are red by day and gold by night; the zodiac's
  sign glyphs take Astrolog's sign colours (`glyphs.sign_colours`, the element colours), the graha
  glyphs and orbs Astrolog's object colours (`objects[].astrolog_colour`).
- **It belongs to both skies.** By day it looks the way the Moon looks in daylight: pale, washed
  into the blue by the air (`opacity_day`, `sky_scatter_day`), low contrast, impossibly distant
  and giant. At night it glows over the stars (`opacity_night`, `halo_night`).
- **The full view.** `view` is the soul scene's default; the renderer's `setView("full")` eases the
  camera out to `full_view_distance` radii over `full_view_seconds` to show the whole globe, as in
  `armillary.png`, and back.
- **The Eye-moon** (`style.sky_bodies`, phase 2 amendment; it replaces the Earth, the Mystic Moon).
  A vast pale moon, `eye_moon_diameter_deg` 40 across, hanging low in the sky behind the soul and
  always in view (`eye_moon_anchor` fixed). Its face, recreated from the owner's own reference image
  in this project's style, (`eye_moon_colour`, powder blue-white) is
  engraved as if cut into stone: great sweeping bands like armillary rings crossing it, fine
  filigree, and one large almond-shaped eye, a shade lighter and a shade darker than the face
  (`eye_moon_engraving`), readable only up close. By day it is washed into the daylight blue like
  the daytime Moon, very low contrast, dissolving into the haze at its lower edge; at night it glows
  faintly silver-blue against the stars. It is lit by the real Sun. The real Moon stays small at
  its true place for the observer and clock (a low-precision lunar ephemeris in the renderer),
  enlarged to `moon_diameter_deg`.

When `scene.armillary` is null (no birth time, no Astrolog) the renderer builds horizon, meridian,
equator and ecliptic rings from `sky.frame` and `sky.band`, so the dome is never missing.

**Weather and the dasha layers** keep their meaning and apply on top of the blended palette:

| Sky input | World response | Status |
|---|---|---|
| `sky.graha.<mahadasha lord>.brightness` (strong or exalted lord) | clear = smoothstep(1.0, 1.5, brightness): overcast −0.5·clear, rays ×(1 + 0.5·clear). A clear sky with long shafts, at whatever hour it is. | proposed (brightness rule sourced in skybox.md 5) |
| `sky.saturn.veil` (Sade Sati, Dhaiya; peak strongest) | overcast 0.9·veil, mist 0.15 + 0.8·veil, fog climbs (falloff ×(1 − 0.6·veil)), sun ×(1 − 0.7·overcast), shadows soft and grey, in-scatter wide, mist cards up to 24, saturation ×(1 − 0.4·veil). A Sade Sati peak is an overcast, misted, grey-green world with the soul as the only bright thing. | proposed |
| `sky.light.key.flicker` (Mars period) | figure flicker +0.5·flicker, wind gusts ×(1 + 2·flicker), embers 75·flicker | proposed |
| `sky.dasha.md_halo`, `ad_blend`, `pd_blend` | the mid fog colour leans 15% to the lord's colour and crossfades with the sky on the same frame; the halos stay on the dome | proposed |
| `sky.horizon_glow` | the lagna's glow in the fog behind the soul | proposed |
| `clarity.sky_detail` | fog density ×(1 + 1.5·(1 − sky_detail)): a thin chart leaves the world in mist | proposed |

### 7.3 Ground and setting

- **Terrain**: an 80 × 80 unit grid of `style.world_terrain_grid` 24 → 56 cells per side,
  flat-shaded, vertex-snapped like the avatar. A flat clearing of radius
  `style.world_clearing_radius` 4, rising to hills of `style.world_hill_height` 6 at the horizon
  ring (low-frequency sines seeded from the profile id, so each soul has its own land).
- **Plinth**: `style.world_plinth`, an octagonal stone drum (radius 1.6, height 0.35, top at
  −1.25 radii), 32×32 worn-stone texture in 8 greys. `form.glyphs` placed `plinth` are cut into its
  top. The soul's reflection shows in the wet stone (`style.floor_reflect` 0 → 0.2). If
  `form.attributes` carries a plinth, the form layer's replaces it.
- **Particles**: grass tufts (`style.world_grass_count` 600; two crossed quads, 16×16 alpha-cut)
  swaying with `style.weather_wind`; dust motes (`style.weather_mote_count` 160, 2×2 px additive)
  that catch the god rays; embers rising from the plinth with `motion.heat`; mist cards
  (`style.weather_mist_cards` 4 + 20·mist) drifting low.
- **Texel density**: world surfaces `style.world_texel_density` 16 texels per unit (plinth 32),
  NEAREST, 16 colours per texture. At 480×270 with the camera at 4.5 radii, the soul's distance
  gives about 64 px per unit, so a world texel is 3-4 screen pixels: the pixel texture reads
  clearly, while the avatar's own textures (16-128 texels over its whole surface) stay coarser and
  swim.

### 7.4 How the avatar sits in that world

- The world is lit, shadowed and fogged per fragment; the soul is Gouraud-lit, translucent,
  scanlined and snapped. The contrast between the two registers is the point.
- The soul's buffers are scaled against the HDR world by the hour's `figure_exposure` (0.6 by
  day, 0.75 at golden hour, 1.0 at night; `style.figure_exposure` is the stage's daytime value,
  0.45-0.65), so the hologram stays translucent against a bright sky instead of blowing out.
- **Fog and god rays catch the afterimage.** The soul's trail history is a second source in
  `PASS_RAYS` (`style.post_rays_trail_catch = 0.6·trail_gain`): wherever the soul has just been,
  light streams away from the key light through the fog. The trail also passes through bloom,
  and the soul's own light scatters in the fog around it (`style.atmo_figure_scatter`).
- The membrane blob sits on the plinth, lit through by the key light (its subsurface tint takes
  the sun colour); drips pool on the stone.
- The soul casts only a stippled, partial shadow (`style.avatar_shadow`).

### 7.5 Frame order

1. Shadow map from the key light (the real Sun by day, the Moon at night): plinth, near terrain,
   the soul stippled.
2. Sky (sky layer, under the blended `style.time_of_day` palette), the Sun's disc, the Moon and the
   Eye-moon, the armillary dome and the world (`PASS_WORLD`: terrain, plinth, grass, mist cards, motes,
   embers) into an HDR RGBA16F scene buffer with depth; the plinth reflection.
3. `PASS_FOG` over the scene.
4. The soul (membrane, inner figure, ghost poses, secondary geometry, nimbus) into the figure
   buffer. Hidden traits and the melt-linger pose go into the hidden buffer, and the familiar into
   its own buffer.
5. `afterimage_pass` with `u_postFollows = 1`: two histories and the HDR composite.
6. `PASS_RAYS` (half resolution), `PASS_BRIGHT`, `PASS_BLUR` H and V per level.
7. `PASS_GRADE`: rays, bloom and composite, tone curve, painterly grade, 15-bit dither.
8. The native-resolution sheen layer over the upscaled frame; blit NEAREST, letterbox.

## 8. The familiar

The anima/animus companion (`familiar.*`, owned by its own layer) is drawn with the same shaders
in a distinct register (`tables.familiar`):

- **Tint**: `style.familiar_tint`, the creature symbol's colour when the familiar layer gives one,
  else the soul's tint rotated 150° in hue (#ffbf73 against the default #cfe6ff).
- **Scanlines interleave**: the familiar uses the same density with `style.familiar_scan_phase`
  0.5, so its lines fall exactly between the soul's and the two never share a scanline. Its lines
  roll the other way (`style.familiar_scan_speed` = −`scan_speed`), its band runs down at 1.6×
  speed, its chroma splits vertically, and it flickers at 0.75× the soul's rate. It is always
  fully additive.
- **Its own emergence**: `style.familiar_stage` is the clarity stage computed from
  0.5·(local(anima_animus) + local(jyotish)), with the clarity layer's `local()` helper. A
  well-measured animus can be clearer than a thinly measured soul, and the reverse. The familiar
  has no membrane struggle.
- **Its own trail**: steadier and never broken (`style.familiar_trail_decay = trail_decay −
  0.08`, `trail_break` 0). It sinks 0.2 px per frame while the soul's afterimage rises.
- **How the two afterimages interact** (`afterimage_pass.glsl`): each history takes in the
  other's at `style.trail_entangle = 0.2 + 0.5·(1 − anima_animus.polarity.gap)`. Where the familiar
  has passed, the soul's afterimage lingers, and the reverse; a small projection gap mixes them
  more. Where both trails overlap, they braid into diagonal interference fringes
  (`style.trail_braid = 0.2 + 0.6·form.union`, spacing `style.trail_braid_px` 6) in the mean of
  their two colours. The present figures never blend; only their afterimages touch.

## 8a. The alchemical circle (`style.circle`)

`style.circle` gives the renderer the circle's colours and glyphs.

- `palette`: four colours, for nigredo, albedo, citrinitas and rubedo.
- `glyphs`: the seven metals, each `{id, glyph, colour}`. `id` is the entry in `modules/symbols/`.
  `glyph` is the planet glyph the form map gives that entry.

The entries are listed in `tables.circle` of `maps/style.json`.

The circle lies on the plinth and lights when the soul rises (`motion.md` 11.2). It belongs to the
world: it is drawn on the stone, under the fog, like the ground around it.

- **Nigredo** is the dark disc under everything.
- **Albedo** is the two pale rings.
- **Citrinitas** is the gold seven-pointed star.
- **Rubedo** is the small red ring at the soul's feet.
- The seven glyphs stand between the rings, each in its metal's colour. A dark metal is lifted
  until it can be read on the stone.
- The glyphs follow the planetary days: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn. Today
  stands in front, larger.
- Each glyph has a small lozenge beside it for its day. A filled lozenge is a day you came in the
  last seven days. An outline is a day you did not. Today has a second outline round it. The days
  come from the dates of the garden's plants. Without a garden they are all outlines.

## 8b. The Tree of Life

The spheres stand in front of the risen soul. They belong to the hologram: they are part of the
soul's own light. The soul dims a little behind them. They show what `scene.tree` says and nothing
else (`clarity-and-scene.md` 5.1). The paths all look alike and have no direction.

| State | Look |
|---|---|
| dark | a faint empty ring |
| kindled | a small red ember inside a ring |
| revealed | a plain pale sphere |
| whole | a gold sphere with one ring round it |
| deepened | the largest and brightest: a white-gold sphere, two rings and short rays |

The shapes differ as well as the colours, so the five can be told apart without colour.

At low clarity the picture is very coarse. While the soul is up it is drawn with at least 288 lines,
so the glyphs and the rings can be read. At rest nothing changes.

## 9. Shaders

GLSL ES 3.00 (WebGL2).

| File | Stage | Contents |
|---|---|---|
| `ps1_vertex.glsl` | vertex | Struggle deformations (membrane, four pushes, melt sag, spread, drips pooling on the plinth, shake scatter from face centroids, jitter burst, waver); fixed-point object space; tremor; screen-grid snapping; quantised Gouraud from `sky.light.*` and self-light; per-vertex Fresnel and fog; affine varyings as value·w plus w. Attributes 0-5: position, normal, uv, tangent, edge, face centroid (un-indexed mesh). |
| `hologram_fragment.glsl` | fragment | Affine/perspective UV mix, NEAREST palette texture, tint, rim, self-light, optional metal sheen (`STYLE_WITH_METAL` plus the text of `metal_sheen.glsl` at the marked line), membrane thin-film and subsurface, tear, stipple melt dissolve, Fresnel opacity, scanlines, band, dropout, per-channel chromatic separation, flicker, beat kick, fog, screen-door, premultiplied output, PS1 dither to `colour_bits`. `u_sheenOnly = 1` draws the native-resolution sheen layer. |
| `afterimage_pass.glsl` | fragment (full-screen triangle, vertex shader quoted in the header) | Soul and familiar histories (decay, drift, zoom, block fragmentation, complement, chroma), hidden-only feed, entangle and braid, composite; with `u_postFollows = 0` it grades and dithers itself (no world), with 1 it hands linear HDR to the post chain. MRT: next soul history, next familiar history, composite. |
| `atmosphere_post.glsl` | six passes selected by a define after `#version` | `PASS_WORLD` (pairs with `ps1_vertex.glsl`: PCF soft shadows, sky ambient, soul light, mist cards), `PASS_FOG`, `PASS_RAYS`, `PASS_BRIGHT`, `PASS_BLUR`, `PASS_GRADE`. |

**Compile check.** All four files were compiled and linked in headless Chromium through
Playwright (WebGL 2.0, OpenGL ES 3.0, software renderer):

- `ps1_vertex` with `hologram_fragment`, both with and without the metal sheen pasted in
  (`metal_sheen.glsl` as it stood on 2026-12-10).
- The full-screen vertex shader with `afterimage_pass`.
- `ps1_vertex` with each of the six `atmosphere_post` passes.

All compiled and linked with no errors. Two render runs followed, both with GL error 0 at every
step:

1. A 12×8 sphere at 320×240 in four modes: plain, membrane with pushes and a tear, melt, and
   shake. It ran with the familiar in its own register and the afterimage pass writing three MRT
   targets. Every pixel of the composite lay on a 5-bit level.
2. The full world pipeline at 480×270: a 256² shadow map, a pixel-textured terrain and stone
   plinth in RGBA16F with depth, fog, the hologram soul with a seeded trail, the afterimage
   hand-off, half-resolution rays and bloom, and the grade. The final frame was entirely on 15-bit
   levels.

## 10. Reference board, in words

The look borrows techniques and artefacts. It reproduces no game's characters, creatures,
scenes, locations, interface or assets; every form comes from this project's lexicon and every
place from its sky.

- **Mid-1990s console rasteriser:** integer screen coordinates without sub-pixel precision
  (vertex crawl); affine texture mapping without perspective correction (swim and warp at
  oblique angles); a 15-bit framebuffer with a 4×4 ordered dither applied per primitive; 4-bit and
  8-bit colour-lookup textures sampled nearest; per-vertex Gouraud shading; depth-cue fog and
  short draw distance; fixed semi-transparency modes (average, additive, subtractive,
  quarter-additive); fixed-point geometry transform.
- **Mid-1990s console sound:** ADPCM samples at 8-22 kHz, Gaussian sample interpolation, reverb
  presets of comb and allpass networks with long feedback echoes.
- **Contemporary rival hardware:** mesh (screen-door) transparency in place of blending.
- **Broadcast and tape:** scanlines, a rolling hum bar, chroma misregistration, horizontal tape
  dropout lines, wow and flutter.
- **Demo-scene:** frame-feedback trails with zoom and drift; radial-blur light shafts; raster
  bands travelling across scanlines.
- **FMV-era staging:** hard cuts between pre-set fixed camera angles, a frame of black between
  shots, low-resolution grain.
- **Retinal physiology:** the negative (complementary-hue) afterimage.
- **Soap film:** thin-film interference fringes on a stretched membrane.
- **Modern low-poly survival-game lighting (the owner's reference, as techniques):** low-poly
  terrain and nearest-filtered pixel textures under HDR lighting; exponential height fog in
  layered blue-greens and ambers; screen-space god rays; strong soft bloom; soft filtered
  shadows; hemisphere sky ambient; a real-time day, golden-hour and night sky under a giant
  structure vaulting over it (the armillary, the dome of the firmament); mist, motes, embers and
  wind; a painterly teal-and-amber split-tone grade with rich midtones.

## 11. Mapping table

Input → `style.*` parameter → rule → status → basis. "Stage row" means the `tables.stages` value for
`clarity.emergence_stage`, cross-faded by `clarity.emergence`.

| Input | `style.*` parameter | Rule | Status | Basis |
|---|---|---|---|---|
| `clarity.emergence`, `clarity.emergence_stage` | every per-stage parameter (resolution, budgets, colour bits, dither, affine, textures, light steps, scan, band, chroma, flicker, dropout, halo, secondary, present gain, trail feed and gain, ghost count, camera distance and cut interval, gaze, audio rate, bits and reverb, shadow res, terrain grid, bloom levels) | stage row, cross-faded | sourced | OBJECTIVE 4: clarity / resolution follows the fidelity metric; clarity-and-scene.md 3.2 |
| `clarity.vertex_snap` | `snap_px` | max(1, internal_res.w / vertex_snap) | sourced | clarity-and-scene.md 3.1 |
| `clarity.translucency` | `opacity_face` | 0.04 + 0.86·(1 − t)/0.85 | sourced | clarity-and-scene.md 3.1 |
| `clarity.afterimage_persistence` | `trail_decay` (base) | as given | sourced | clarity-and-scene.md 3.1 |
| `clarity.saturation` | `grade_saturation` (base), `tint` mix | as given | sourced | clarity-and-scene.md 3.1 |
| `clarity.sheen_sharpness` | `sheen_res_mix` | smoothstep(0.6, 0.95, s) | proposed | sharpness is clarity's; the resolution split is this design's |
| `clarity.lowpass_hz` | `audio_lowpass_hz` | min(lowpass, 0.45·sample rate) | sourced | clarity-and-scene.md 3.3 |
| `clarity.sky_detail` | `atmo_fog_density` | ×(1 + 1.5·(1 − sky_detail)) | proposed | clarity-and-scene.md 3.3 |
| `clarity.anima_animus`, `clarity.jyotish` | `familiar_stage` | stage of 0.5·(local(aa) + local(jy)) | proposed | familiar chosen from the Jyotish reading |
| `clarity.struggle.membrane` | `membrane_round`, `membrane_gain`, `inner_gain` | 0.85·m; m; 0.35 + 0.65·(1 − m) | proposed | owner: membrane blob with a figure inside |
| `clarity.struggle.push_stretch`, `push_rise_s`, `push_hold_s`, `push_sink_s`, `rebound_damping`, pushes | `pushes`, `membrane_film` | w = env·force·stretch; film 2 + 8·stretch | proposed | clarity owns timing and force |
| `clarity.struggle.imprint_sharpness` | `push_width` | 0.55 − 0.25·sharpness | proposed | a sharper imprint is a narrower bulge |
| `clarity.struggle.tear_threshold`, `tear_heal_s` | `tear_open` | opens in 0.1 s, heals over heal_s | proposed | clarity's tear |
| `clarity.struggle.melt_depth`, `melt_s`, state | `melt`, `melt_sag`, `melt_linger` | progress·depth; 0.6·depth; linger 0.8 over melt_s | proposed | owner: melt, drip, sag, the held shape lingering |
| `clarity.manner.shake_amplitude`, `shake_s` | `shake_scatter`, `shake_jitter`, `snap_px`, `chroma_px`, `obj_quant` | amplitude·(1 − p)²; 0.3·amplitude·(1 − p); ×(1 + 2(1 − p)); +1.5(1 − p); /2 for 2 frames | proposed | owner: snap, jitter burst, fragments regathering |
| `clarity.struggle.waver_amplitude` | `waver` | 2·amplitude·sin(πp) | proposed | owner: occasional wavering |
| `clarity.symbol` | `palette` weights | value per symbol | sourced | clarity-and-scene.md 3.5 |
| `symbol.active` values.colour | `palette`, `tint`, CLUT | top 12 colours plus ramps | sourced | OBJECTIVE 2.8 and 4; symbols.md 5 |
| `symbol.active` values.texture | dither, affine, chroma, facet, self-light, opacity, floor reflect (`tables.texture_words`) | keyword deltas × symbol value | proposed | SCHEMA.md values.texture |
| `symbol.active` ids | `halo_kind` | `tables.secondary` when the form gives no halo, wings or veil | proposed | lexicon emblems |
| `form.facet` | `facet` | max(form.facet, stage floor) | proposed | forms.json |
| `form.attributes`, `form.glyphs`, `form.vessel` | secondary geometry, `world_plinth` glyph cut | drawn in `secondary_register` | proposed | forms.json tables.attributes |
| `form.union` | `trail_braid` | 0.2 + 0.6·union | proposed | the union of paired bodies |
| `metal.weight.<m>` | `halo_colour` | ramp of the heaviest metal, mixed with tint | proposed | metals.md 2 |
| (metal sheen) | `sheen_res_mix`, `sheen_dither` | sheen per fragment; native layer from figure stage | proposed | metals.md 5 |
| (the real Sun for `sky.observer` and the clock, in the renderer) | `time_of_day` blend weights; key light direction, colour and intensity; shadow direction, god-ray source | night = 1 − smoothstep(−8, −2, a), day = smoothstep(8, 18, a), golden = the rest | sourced | owner, 2026-12-10: the time of day matches real life |
| `subject.birth.lat`, `.lon`, `.tz` (else `jyotish.extra.lat`, `.lon`, `.birth_local`) | `sky.observer`, the place of that Sun | as given | proposed | owner, 2026-12-10; skybox.json rule 55 |
| `scene.armillary` (the subject's chart sphere with Astrolog's glyphs, server) | the dome of the firmament, `armillary` | rings, ticks and house circles red by day, gold by night; sign glyphs in Astrolog's sign colours, graha glyphs and orbs in Astrolog's object colours; daylight-Moon fade by day; sidereal turn about the celestial pole | sourced | owner, 2026-12-10: the armillary built from AstroFAIT's chart sphere; phase 2: the dome of the firmament, colour (c), it belongs to both skies |
| (the real Moon for `sky.observer` and the clock, in the renderer) | `sky_bodies`: the Moon and the Eye-moon | the real Moon small at its true place and phase; the Eye-moon beside it, engraved, lit by the real Sun; both washed `day_fade` into the day sky | sourced | owner, 2026-12-10: the Eye-moon replaces the Earth (phase 2 amendment) |
| `sky.light.key.colour`, `.intensity` | `atmo_sun_colour`, `atmo_sun_intensity` (golden-hour base with the overcast factor) | as given | proposed | skybox.md 7 (key light at the mahadasha lord's place) |
| `sky.graha.<lord>.brightness` | `weather_overcast`, `post_rays_strength` | clear = smoothstep(1.0, 1.5, b) | proposed | skybox.md 5 |
| `sky.saturn.veil` | `weather_overcast`, `weather_mist`, fog falloff, `shadow_*`, `atmo_inscatter_power`, `grade_saturation`, `grade_lift` | see 7.2 | proposed | skybox.md 8 |
| `sky.light.key.flicker` | `flicker`, `weather_wind`, `weather_ember_count` | +0.5·f; gusts ×(1 + 2f); embers | proposed | skybox.md 7 (Mars) |
| `sky.light.rim.*` | `rim_tint`, world rim light | 0.6·rim + 0.4·complement(tint) | proposed | skybox.md 7 (lagna dawn behind the soul) |
| `sky.light.accent.*`, `sky.moon.illumination` | the night key light (renderer) | the Moon at `sky.light.accent.dir`, × illumination | sourced | owner, 2026-12-10; skybox.md 7 |
| `sky.horizon_glow.*` | fog glow behind the soul | glow colour in `PASS_FOG` | proposed | skybox.md 1 |
| `sky.dasha.md_halo`, `ad_blend`, `pd_blend` | `atmo_fog_mid_colour` | 15% toward the lord colour, crossfaded | proposed | skybox.md 7 |
| `motion.instability`, `anger`, `pain_inst`, `flare_env`, `settle` | `trail_decay`, `ghost_count` (agitation) | +0.25·agitation, +5·agitation; settle ≥ 0.5 caps at 0.35 and 0 ghosts | proposed | owner brief on trails |
| `motion.velocity`, `motion.definition` | `trail_decay`, `present_gain`, `opacity_face` | +0.06·v, +0.15·(1 − def); ×(0.4 + 0.6·def); ×(0.5 + 0.5·def) | proposed | motion.md 1 hand-off |
| `motion.fracture`, `seam_strain`, `jitter` | `trail_break`, `ghost_interval_s` | 0.6·f + 0.4·s; ×(1 + 2·jitter) | proposed | motion.md 1 |
| `motion.emo.smooth`, `motion.flicker_hz` | `snap_px`, `flicker_hz` | ×(1 + 0.5·(1 − smooth)); as given | proposed | motion.md 1 |
| `motion.affect_intensity`, `seam_glow`, `heat` | `band_amp`, `pulse_kick`, `selflight`, `weather_ember_count` | +0.3·ai, +0.2·ai, +0.4·glow, ×(1 + 0.3·heat) | proposed | motion.md 1; motion.json read_by_other_layers |
| `motion.pulse_phase` | `pulse_kick` | exp(−8·phase) kick | proposed | motion.json read_by_other_layers |
| `motion.tremor_amp`, `tremor_hz` | vertex tremor | along the normal | proposed | motion.md 1 |
| `motion.detach` | detached layer | lagging copy, 0.15 s, scan phase +0.25 | proposed | motion.md 1 |
| `motion.ghosts` | hidden buffer, present threshold, subtractive shadow | visibility·hidden_gain; smoothstep(0.6, 0.9, v) | proposed | motion.md 8 |
| `motion.emo.leak`, `motion.emo.display` | trail parameters, present chroma and flicker | ×(1 + 2·leak) on the trail; masked ×0.5, suppressed ×0.3 | proposed | motion.md 5.5 |
| `motion.emotion.valence`, `.arousal`, `.dominance` | `tables.demeanours.emotion_response` (22 parameters) | linear deltas | proposed | coordinator: continuous emotion space |
| `motion.emotion.blend` | `tables.demeanours.emotion_presets` | weighted deltas for the 13 motion presets | proposed | motion.json tables.presets |
| `motion.demeanour` | `tables.demeanours.demeanour_presets` | weighted deltas, top three of 22 | proposed | motion.json tables.demeanour_regions |
| `motion.demeanour.force`, `.recovery` | `push_width`, `shake_jitter` | ×(1.2 − 0.4·force); ×(1.5 − recovery) | proposed | clarity.json tables.struggle.demeanour_inputs |
| `motion.gaze` | `gaze_track` | ×(0.5 + 0.5·gaze) | proposed | motion.json |
| `anima_animus.polarity.gap` | `trail_entangle` | 0.2 + 0.5·(1 − gap) | proposed | anima-animus.md: the gap reads as projection |
| `familiar.*` | `familiar_*`, `trail_entangle`, `trail_braid` | its own register, trail and stage | proposed | coordinator: companion in a distinct register |
