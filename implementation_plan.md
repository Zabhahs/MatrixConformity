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
