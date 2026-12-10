# Plan: Valheim-style night with the armillary in the gloam

## Why the soul does not look right (findings)

1. **The app's Soul screen never runs the 3D renderer.** `ui/prototype/js/app.js:713` (Soul view)
   and `:186` (welcome hero) call `Soul.create`, the Canvas-2D placeholder in
   `ui/prototype/js/soul.js` (its header says "It is not the visualizer"). It draws a smooth
   gradient silhouette on a flat gradient sky: no polygons, no Gouraud lighting, no fog, no
   ground, no bloom. Only `live.html` mounts the WebGL renderer (`live.js:359`).
2. **The WebGL renderer is lit as daytime.** `resolver/style.py:246-290` reads the hour from the
   key light's elevation. The sample chart puts it at 30°, so `style.atmo_time = "day"`: sun
   `#ffc98c` ×1.92, far fog `#c8d6d8` (near white), sky ambient `#7fa3b3`. That is the pale band
   on the horizon in `renderer/screens/sample_full-own.png`. Night only happens below −2°.
3. **There is no landmark in the sky.** The sky shader (`renderer.js:45-136`) has a gradient,
   stars, the ecliptic band, dasha halos and graha discs. The armillary exists only as a separate
   AstroFAIT page (`modules/visualizer/astrofait/armillary.html`) and is never put in the world.
4. **The world has none of the night cues.** Fog layers are day teal/amber, the terrain is
   nearly flat under the fog, the key light is a sun, and bloom (0.35) and rays aim at a sun, not
   at a glowing object on the horizon.

How Valheim's night reads, as techniques: near-black blue-teal dome with dense stars; thick
blue-green height fog that swallows the land within ~40 m; dark low-poly ridges as silhouettes; a
huge emissive object far off, drawn *inside* the fog so only its glow and outline get through,
with heavy bloom; cold moonlight as the key light; the character lit by a warm local light.

## Changes

| File | Action | Change |
|---|---|---|
| `modules/visualizer/maps/style.json` | MODIFY | Night palette in `time_of_day.night`: zenith `#04070d`, horizon `#0c1820`, fog near `#0a171c`, mid `#11232b`, far `#16303a`, sky ambient `#1a2a36`, moon key `#8fa8c8` 0.35, bloom 0.6, rays 0.8. New `armillary` table (radius, distance, glow colour, pulse). |
| `modules/visualizer/resolver/style.py` | MODIFY | World always at night ("gloam"); key elevation still sets moon direction. Emit `style.armillary.*` (ring axes from `sky.frame.N` and the ecliptic band, so it is the person's own sphere). Fog glow direction points at the armillary. |
| `modules/visualizer/renderer/geometry.js` | MODIFY | `armillaryMesh()`: low-poly rings (equator, ecliptic, two colures, meridian, horizon ring, small central globe), ~600 tris. Raise far hills into dark ridgelines. |
| `modules/visualizer/renderer/renderer.js` | MODIFY | Draw the armillary emissive in `PASS_WORLD` at ~55 units behind the soul, half sunk below the horizon, so `PASS_FOG` dims it to a glow; slow rotation and a gentle 0.08 Hz brightness breath. `PASS_RAYS` and bloom take it as the light source. |
| `modules/visualizer/schema/scene.schema.json` | MODIFY | Add `style.armillary`. |
| `modules/visualizer/renderer/scenes/*.scene.json` | MODIFY | Re-resolve both sample scenes. |
| `ui/prototype/js/app.js` | MODIFY | Soul view and hero mount `Soul.embedRenderer` with the sample scene; fall back to the 2D placeholder only without WebGL2. Channel list keeps working; image taps map to the renderer if it exposes regions, else to the list only. |
| `ui/prototype/js/soul.js` | MODIFY | Fallback sky repainted in the same night palette with a 2D armillary glow on the horizon. |
| `docs/visualizer/style.md`, `docs/visualizer/skybox.md` | MODIFY | Section 7.1/7.2 night palette and the armillary landmark. |
| `renderer/screens/*.png`, `ui/prototype/screens/*-09-soul.png` | MODIFY | New screenshots via `headless_check.cjs` and Playwright. |

## Open questions for the owner

1. Always night, or keep the chart's hour and only make night the default?
2. Armillary from the chart frame (self-contained), or from AstroFAIT's `sphere.sample.json`
   (needs a local Astrolog build for other charts)?
3. Switch the app's Soul screen to the WebGL renderer (2D only as fallback)?
