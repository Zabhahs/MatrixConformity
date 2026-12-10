# Plan: real-time sky with the armillary as a grand distant landmark

Approved by the owner on 2026-12-10:

1. **Time of day matches real life.** The renderer computes the real Sun's altitude for the
   viewer's place and the current clock, and blends day, golden hour and night continuously.
   The armillary is **red against the blue day sky** and **gold in the night sky**. It is a
   distant 3D object, enormous, towering over the horizon behind the soul and glowing through
   the fog, the way the world tree stands over the land in Valheim.
2. **The armillary is built from AstroFAIT's chart sphere** (Astrolog `-XX -X3` wireframe,
   converted by `dw2json.py`), generated per subject from their own birth data on the server.
3. **The app's Soul view runs the WebGL renderer** on real data; the 2D canvas is only a fallback
   when WebGL2 is missing. Production quality, nothing demo-only.

## Why it did not look right (findings)

1. The app's Soul view and welcome hero used the 2D placeholder in `ui/prototype/js/soul.js`;
   only `live.html` mounted the WebGL renderer.
2. The resolver set the hour from the dasha key light's elevation (`resolver/style.py:246-290`),
   so the sample chart rendered as daytime with a near-white horizon.
3. The sky shader had no landmark; the armillary lived only in `astrofait/armillary.html`.
4. Fog, terrain and post were tuned for a daylight sun.

## Contract (all three work streams build to this)

### `scene.armillary` (server and resolver produce, renderer consumes)

The `dw2json.py` sphere object for the subject's own chart, the same shape as
`modules/visualizer/astrofait/sphere.sample.json`: `frame` (+y up, east −z, south +x, west +z;
unit sphere; horizon y = 0), `vertices`, `groups` (horizon, prime_vertical, meridian_houses,
zodiac, spokes, aspects), `objects` (grahas with `pos`), `ecliptic` (`pole`, `lon0`, `lon90`),
`celestial_pole`, `labels`. Coordinates rounded to 4 decimals. `null` only when the chart cannot
be computed; the renderer then builds horizon, meridian, equator and ecliptic rings from
`sky.frame` and `sky.band` so the landmark is never missing.

### `scene.sky.observer` (resolver produces)

`{ "lat": deg, "lon": deg (east +), "tz": "IANA" }` from `subject.birth.*`. The UI may pass a
better place in `opts.observer` (device location, only when permission is already granted; the
app never prompts for it).

### Renderer options (`mountSoul(canvas, scene, opts)`)

- `opts.observer` `{lat, lon}` overrides `scene.sky.observer`.
- `opts.clock` a function returning a `Date` (default `() => new Date()`); used by tests and
  screenshots to pin an hour. Sun position (NOAA algorithm) is recomputed every 30 s; palettes
  blend continuously.
- Controller adds `setObserver({lat, lon})`, `timeOfDay()` → `{sunAltitude, day, golden, night}`,
  and `regionAt(clientX, clientY)` → one of `form`, `metal`, `familiar`, `sky`, `armillary`,
  `base`, or `null`, so the app's "tap any part" keeps working.

### `style.time_of_day` (maps/style.json → resolver → scene; renderer has the same defaults)

| key | day | golden | night |
|---|---|---|---|
| sky_zenith | #2f6fb0 | #2a3f6a | #03060c |
| sky_horizon | #9cc3dc | #e0a070 | #0b1a22 |
| fog_near | #6f93a6 | #4d6b6b | #08151a |
| fog_mid | #86a9bd | #738f99 | #0f2229 |
| fog_far | #b7d0de | #e6b37a | #142c35 |
| ambient_sky | #8fb4d0 | #59808c | #1a2a36 |
| ambient_ground | #2a2c22 | #1f211a | #07090a |
| key_colour | #fff4e0 | #ffb070 | #8fa8c8 |
| key_intensity | 2.2 | 2.0 | 0.35 |
| bloom_strength | 0.35 | 0.45 | 0.65 |
| rays_strength | 0.5 | 0.9 | 0.8 |
| exposure | -0.35 | -0.25 | 0.0 |
| figure_exposure | 0.6 | 0.75 | 1.0 |
| star_visibility | 0 | 0.25 | 1 |

Weights from the real Sun's altitude `a` (degrees): `night = 1 − smoothstep(−8, −2, a)`;
`day = smoothstep(8, 18, a)`; `golden = 1 − night − day` (clamped ≥ 0). By day the key light is
the Sun at its real direction; at night it is the Moon (`sky.light.accent.dir`), scaled by
`sky.moon.illumination`. The dasha layers keep their meaning: halos, `sky.saturn.veil` (overcast,
mist), `sky.light.key.flicker` and the mid-fog lean toward the mahadasha colour still apply on
top of the blended palette. `style.atmo_time` is no longer chosen by the resolver.

### `style.armillary`

| key | value | meaning |
|---|---|---|
| colour_day | #b3261e | red against the blue sky |
| colour_night | #e8b44a | gold in the night sky |
| emissive_day | 1.2 | HDR multiplier |
| emissive_night | 3.0 | blooms hard at night |
| distance | 320 | units from the soul, behind it (world −z) |
| radius | 140 | so it rises far above the hills |
| centre_elevation_deg | 8 | centre just above the horizon; the lower part sinks into fog and hills |
| spin | "sidereal" | rotates about `celestial_pole` at the real sidereal rate from the real clock |
| breath_hz | 0.08 | gentle glow breathing |
| breath_depth | 0.12 | |
| tube_sides | 5 | low-poly tubes |
| tube_major | 0.012 | tube radius as a fraction of `radius` (horizon, meridian, prime vertical, zodiac, equator) |
| tube_minor | 0.005 | houses, spokes, degree ticks |
| graha_orb | 0.03 | low-poly orbs at `objects[].pos` |
| fog_cap_day | 0.7 | fog may hide at most this share of it by day |
| fog_cap_night | 0.55 | and at night: it always shows through the gloam |

## Work streams

| Stream | Owns (only these files) |
|---|---|
| A. Renderer | `modules/visualizer/renderer/{renderer.js,geometry.js,gl.js,embed.js,index.html,headless_check.cjs,screens/}`, `modules/visualizer/shaders/*` |
| B. Resolver, server, AstroFAIT | `modules/visualizer/resolver/*`, `modules/visualizer/maps/*`, `modules/visualizer/schema/*`, `modules/visualizer/renderer/scenes/*`, `modules/visualizer/astrofait/*`, `server/*`, `.devcontainer/*`, CI workflows, `docs/visualizer/*`, `docs/ARCHITECTURE.md`, `docs/modules/*` |
| C. App | `ui/prototype/*`, `docs/ui/*` |

Integration, screenshots of day, golden and night, commit and push: lead session.

---

# Phase 2: the armillary as the dome of the firmament (owner, 2026-12-10)

The owner wants the soul scene to look like Astrolog's chart sphere seen from inside (`renders/sphere.png`): its
zodiac with sign glyphs and degree ticks, planet glyphs, horizon, meridian and house circles, as a glowing,
half-faded hemisphere vaulting over the whole sky. It should give the skybox titanic scale, the way the tree
does in Valheim. A toggle zooms out to a full view of the whole sphere.

## How it reads as titanic

- **Inside, overhead.** The sphere is centred on the soul and is far larger than the land: radius 3000 against
  ridges at 800. Its upper hemisphere is the sky; the ridgelines overlap its foot.
- **Perspective does the work.** Thousands of evenly spaced degree ticks and house lines converge toward the
  horizon, so the eye reads a structure that spans the world.
- **Haze grades it.** Clear and glowing near the zenith, fading into the gloam toward the horizon; overall about
  half opacity, so stars and sky show through. Glow scatters into the fog at night.
- **Glyphs at monumental size.** The 12 sign glyphs ride the ecliptic, about 4° tall. Planet glyphs sit at their
  chart places. All are Astrolog's own turtle strokes, extruded as thin lit tubes.

## Changes

| Stream | Change |
|---|---|
| Glyphs (new) | `modules/visualizer/astrofait/glyphs.py` parses `szDrawSign*` / `szDrawObject*` from `modules/astrofait/xdata.cpp` with `DrawTurtle`'s rules into `glyphs.json` (polylines per sign and graha). `sphere.py` attaches the glyph ids to the sphere's labels and objects. |
| Resolver/map/schema | `style.armillary` gains `view` ("dome" default, "full"), `dome_radius` 3000, `opacity_day`, `opacity_night`, `horizon_fade_deg`, `glyph_size_deg` 4, `tick_*`. The off-axis keys (`distance`, `centre_elevation_deg`, `azimuth_offset_deg`) go. |
| Renderer | The armillary is centred on the soul at `dome_radius`, oriented by the chart frame, turning at the sidereal rate. Horizon-graded fade, additive glow, glyph meshes. `setView("dome" \| "full")` eases the camera out beyond the sphere to show the whole globe, as in `armillary.png`, and back. `regionAt` → `armillary` on lines and glyphs. |
| App | An "Armillary" toggle in the Soul view's HUD (index and live) calling `setView`. |
| Docs/tests | style.md, skybox.md, astrofait-render.md; glyph parser tests against Astrolog's strings; headless shots for dome day, dome night and full view. |

## Decisions (owner, 2026-12-10)

- **Colour (c):** rings, ticks and house circles red by day, gold by night; zodiac sign glyphs and graha glyphs and
  orbs in Astrolog's colours (`objects[].astrolog_colour`, sign colours from the render's palette).
- **It belongs to both skies.** By day it looks the way the Moon looks in daylight: pale, washed into the blue by
  the air, low contrast, impossibly distant and giant. At night it glows over the stars.
- **The Mystic Moon.** The Earth hangs in the sky beside the Moon, as Gaea's sky shows it: an original low-poly,
  pixel-textured Earth, lit by the real Sun, with its phase and its daylight fade matching the Moon's.
- **Later, not now:** a 3D scaffold for the world-tree look.

## Contract, phase 2

### `scene.armillary.glyphs` (stream B attaches it; stream A draws it)

```
"glyphs": {
  "units": "turtle strokes normalised: glyph height 1, centred on (0,0), +x right, +y up",
  "signs":   { "1": [[[x,y],[x,y],...], ...], ..., "12": [...] },   // Aries..Pisces, Astrolog's
                                                                    // szDrawSign2 where present, else szDrawSign
  "objects": { "<objects[].name>": [[[x,y],...], ...], ... },      // szDrawObject*, keyed by sphere object name
  "sign_colours": { "1": "#rrggbb", ... }                            // Astrolog's sign colours (element)
}
```

Sign labels in `labels` (kind "sign", index 0-11) map to `signs[index + 1]`.

### `style.armillary` (replaces the phase 1 keys)

| key | value | meaning |
|---|---|---|
| view | "dome" | default view in the soul scene; "full" zooms out to the whole globe |
| dome_radius | 3000 | centred on the soul; far beyond the ridges (800) |
| colour_day | #b3261e | rings and ticks by day |
| colour_night | #e8b44a | rings and ticks at night |
| emissive_day | 1.0 | |
| emissive_night | 3.0 | |
| opacity_day | 0.32 | daylight-Moon fade |
| opacity_night | 0.6 | half-faded firmament |
| sky_scatter_day | 0.65 | by day the dome's colour is mixed this far toward the sky behind it |
| horizon_fade_deg | 25 | fades from full at this altitude to 0 at the horizon |
| glyph_size_deg | 4 | sign glyph height, in degrees of sky |
| graha_glyph_size_deg | 2.5 | |
| spin | "sidereal" | |
| breath_hz | 0.08 | |
| breath_depth | 0.12 | |
| tube_sides | 4 | |
| line_width_deg | 0.12 | major rings |
| minor_width_deg | 0.05 | houses, ticks, glyph strokes |
| halo_day | 0.04 | |
| halo_night | 0.6 | |
| full_view_distance | 2.6 | camera distance in radii for the full view |
| full_view_seconds | 2.5 | eased transition |

### `style.sky_bodies`

| key | value | meaning |
|---|---|---|
| moon_diameter_deg | 3.0 | the real Moon at its real place, enlarged |
| earth_diameter_deg | 6.0 | the Mystic Moon |
| earth_offset_deg | [-9, 4] | from the Moon, along the sky (left, up) |
| day_fade | 0.55 | both bodies washed into the daylight sky |

The real Moon's place comes from the observer and clock (a low-precision lunar ephemeris in the renderer);
its phase from the real Sun. The Earth is lit by the same Sun.

### Renderer API

`setView("dome" | "full")`, `view()`; `regionAt` returns `armillary` on rings and glyphs, `sky` elsewhere
above the land, `moon` / `earth` on those discs (the app maps both to the Sky channel).

## Work streams, phase 2

| Stream | Owns |
|---|---|
| A. Renderer | `modules/visualizer/renderer/{renderer.js,geometry.js,gl.js,embed.js,index.html,headless_check.cjs,screens/}`, `modules/visualizer/shaders/*` |
| B. Glyphs, data, docs | `modules/visualizer/astrofait/*`, `modules/visualizer/{resolver,maps,schema}/*`, `modules/visualizer/renderer/scenes/*`, `server/*`, `docs/visualizer/*`, `docs/ARCHITECTURE.md` |
| C. App | `ui/prototype/*`, `docs/ui/*` |

## Phase 2 amendment: the Eye-moon and the palette (owner, 2026-12-10)

The owner supplied four film frames as colour and aesthetic direction (kept out of the repository; described
here in words). Everything is drawn originally; no frame is traced or copied.

- **The Eye-moon replaces the Earth (the Mystic Moon).** A vast pale moon, about 16° across, hanging low in the
  sky. It is washed into the daylight blue like the daytime Moon: powder blue-white, very low contrast, and it
  dissolves into the haze at its lower edge. Its face is engraved, as if cut into stone: great sweeping bands
  like armillary rings crossing it, fine filigree, and one large almond-shaped eye. The engraving is a shade
  lighter and a shade darker than the face, readable only up close. At night it glows faintly silver-blue
  against the stars. Lit by the real Sun; the real Moon stays small at its true place.
- **Day palette: cobalt.** Saturated ultramarine at the zenith fading to a pale cyan-white haze at the
  horizon, with soft white cloud banks low down.
- **Golden hour: a red sun in an amber sky.** The Sun becomes a huge red disc. The sky is orange and amber, with
  dark clouds rimmed in gold, a green-yellow glow near the horizon and the land in dark silhouette.
- **Night: slate teal.** The gloam is slate blue-teal rather than black, the stone is slate with dusky
  rose-brown accents, and the dome glows gold over it.

| key | day | golden | night |
|---|---|---|---|
| sky_zenith | #1d4fb4 | #6a2a1e | #050a14 |
| sky_horizon | #a8c8e4 | #f0a040 | #2a4452 |
| fog_near | #6d8fb0 | #5a3a2a | #1a2c34 |
| fog_mid | #8fb0d0 | #a8603a | #2e4a56 |
| fog_far | #c4d8ea | #f2b060 | #3d5b6e |
| ambient_sky | #7fa6d6 | #c87848 | #2a4250 |
| ambient_ground | #2a2c26 | #2a1610 | #0c1012 |
| key_colour | #fff4e6 | #ff6a2a | #a8c0d8 |
| key_intensity | 2.2 | 2.0 | 0.35 |
| bloom_strength | 0.35 | 0.55 | 0.65 |
| rays_strength | 0.4 | 1.0 | 0.8 |
| exposure | -0.3 | -0.2 | 0.0 |
| figure_exposure | 0.6 | 0.75 | 1.0 |
| star_visibility | 0 | 0.15 | 1 |
| sun_disc_colour | #fff8e8 | #d8301e | (below the horizon) |
| sun_diameter_deg | 1.5 | 8 | |

`style.sky_bodies` becomes: `moon_diameter_deg` 3.0, `eye_moon_diameter_deg` 16, `eye_moon_offset_deg`
[-14, 6] (from the real Moon, +x right, +y up), `eye_moon_colour` #a8c4e6, `eye_moon_engraving` 0.12 (contrast
of the engraving), `day_fade` 0.6. The `earth_*` keys go. `regionAt` returns `eye_moon` in place of `earth`.
