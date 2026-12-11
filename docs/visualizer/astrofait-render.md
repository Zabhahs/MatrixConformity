# Visualizer: AstroFAIT's chart graphics and the armillary

The Jyotish engine (`modules/jyotish/`) uses only the Swiss Ephemeris sources inside AstroFAIT, an
copy of Astrolog 7.80 by Walter D. Pullen, originally unmodified (github.com/zabhahs/astrofait, commit
`b28a3ab`), now kept as a system module in `modules/astrofait/` and maintained here. Astrolog also draws charts: wheels, a 3D chart sphere, local horizon maps, orbits,
globes, sky maps. This document catalogues those charts, records real headless renders of the
engine's documented example, assesses three ways of bringing them into the visualizer, and
describes the one in production: each subject's own chart sphere, computed on the server and drawn
by the renderer as the armillary, the dome of the firmament vaulting over the whole sky, with
Astrolog's own sign and graha glyphs (sections 5 and 6; style.md 7).

Files: [`modules/visualizer/astrofait/`](../../modules/visualizer/astrofait/)

| File | What it is |
|---|---|
| `build.sh` | builds the headless Astrolog from `modules/astrofait` (or a path given as the first argument) into `build/astrolog` (or a directory given as the second); used by the server's setups and by `render.sh` |
| `chart_sphere.py` | the per-subject chart sphere: runs that Astrolog for one birth and converts the wireframe; cached per birth; what the server puts in `scene.armillary` (section 5) |
| `sphere.py` | route (c): sphere JSON straight from an engine JSON (Babylonian or Jyotish; full, place or date frame), for `armillary.html` (section 5.1) |
| `render.sh` | builds a headless Astrolog into a work directory and renders every chart below; converts BMP to PNG, and the sphere to JSON with `chart_sphere.py`; `--babylonian` renders the Babylonian reference (section 5.1) |
| `glyphs.py` | reads Astrolog's turtle glyphs (`szDrawSign*`, `szDrawObjectDef*` in `modules/astrofait/xdata.cpp`) with `DrawTurtle`'s rules into polylines, and the sign colours; writes `glyphs.json` (section 6) |
| `glyphs.json` | the 12 sign glyphs, the 11 sphere objects' glyphs and the sign colours, committed; `chart_sphere.py` attaches it to every sphere as `glyphs` |
| `dw2json.py` | converts a `-XX -X3` Daedalus wireframe of the chart sphere into a JSON line set in the visualizer's frame (library for `chart_sphere.py`, and a command) |
| `sphere.sample.json` | `chart_sphere.py`'s output for the example chart (350 KB, 8 KB of it the glyphs); attached as the armillary of the sample scene `renderer/scenes/sample_full.scene.json` |
| `tests/test_chart_sphere.py` | time conversion, arguments, cache and failure handling; with the build, real Astrolog runs (the example chart must equal `sphere.sample.json`) |
| `tests/test_glyphs.py` | `DrawTurtle`'s rules, the table reader, glyphs traced by hand from Astrolog's strings, the sign colours, `glyphs.json` up to date, the command |
| `armillary.html` | standalone WebGL2 page: the sphere as a line armillary around a placeholder soul (the first prototype; also the Babylonian mode, section 5.1) |
| `armillary.png` | headless Chromium screenshot of that page |
| `renders/*.png` | the Astrolog renders listed in section 3 |

Example chart throughout: 1990-01-01 12:00 America/Los_Angeles (PST, 8 h west), 47.6 N 122.3 W,
sidereal Lahiri, whole-sign houses, the engine's run in
[`docs/index/jyotish-and-tools.md`](../index/jyotish-and-tools.md) A2.

## 1. How Astrolog draws, and what a headless build keeps

**Compile switches** (`astrolog.h:66-150`): `X11` (X window output, line 69), `WIN`/`WCLI`
(Windows), `GRAPH` (all graphics, line 109), `PS` (PostScript, 126), `META` (Windows metafile,
129), `WIRE` (Daedalus wireframe, 132), `SWISS` (Swiss Ephemeris, 114), `CONSTEL` (constellation
outlines, 144). `ISG` (screen graphics) is defined by `X11`, `WIN` or `WCLI` (`astrolog.h:330-351`).

**Headless build** (`build.sh`). Comment out `#define X11` and drop `-lX11` from the Makefile's `LIBS`
(Makefile lines 26-28 say so). Everything else stays: `GRAPH`, `PS`, `META`, `WIRE` all write
files. On this machine (g++, glibc) the whole program compiled in about 6 s with
`make -j8 LIBS="-lm -ldl"`; the binary is 1.6 MB and links only libc and libm. One chart takes
11-21 ms to render and write.

**File outputs without a screen** (`xdevice.cpp`):

| Switch | Output | Writer |
|---|---|---|
| `-Xb` (`-Xbn/c/v` X11 bitmap, `-Xba` ASCII, `-Xbb` 16-colour BMP, `-Xbw` 24-bit BMP) | raster | `WriteXBitmap` :903, `WriteAscii` :966, `WriteBmp` :988, `WriteBmp2` :259 |
| `-Xp`, `-Xp0` | encapsulated / full-page PostScript | `PsBegin` :1296, `PsEnd` :1333, PS branches in every primitive |
| `-XM` | Windows metafile | `MetaInit` :1437, `WriteMeta` :1504 |
| `-X3` | Daedalus wireframe: plain text, `DW#`, segment count, then `x1 y1 z1 x2 y2 z2` lines and colour-name lines | `WriteWire` :1536, `WireLine` :1596 |
| `-Xo <file>` | file name for any of the above | `BeginFileX` :1038 |

Not available headless: the interactive window, its hotkeys, `-Xn`/`-XN` animation (animation
redraws a window; a headless equivalent is a loop over `-qa` times writing one file per frame),
`-XB` root-window drawing. `-XI <file>` (a BMP drawn behind a chart) works in bitmap output.
Bitmaps are aliased one-pixel lines with Astrolog's own stroke font (`DrawTurtle`,
`xgeneral.cpp:1773`); `-Xx0` asks for antialiased lines. Colours are a fixed 16-entry palette
(`xdata.cpp:154`), changeable with the `-Yk` family of colour switches.

**Wireframes** are true 3D only for the chart sphere (`WireChartSphere`, `xdevice.cpp:2291`), the
globe and sky globe (`WireDrawGlobe` :1784) and the orbit chart (`WireChartOrbit` :2043); other
charts are written as flat 2D line sets. Glyphs and text are line strokes lying in the horizontal
plane of the wireframe. Planets are marked with small octahedra (`WireOctahedron` :1652).

## 2. Catalogue of Astrolog's charts

"Use" says which visualizer role a chart could fill: **skybox** (texture or geometry for the sky
dome of [`skybox.md`](skybox.md)), **container** (a sphere or armillary the soul and the familiar
sit inside), **explain** (a 2D chart for the UI's explain view, `scene.explain`,
[`clarity-and-scene.md`](clarity-and-scene.md) section 5), **widget** (phone home-screen widget).

| Switches | Chart (function) | What it shows | Use |
|---|---|---|---|
| `-v -X` | wheel (`XChartWheel`, xcharts1.cpp:69) | signs ring, 5° ring, houses, glyphs with pointers to exact degrees, aspect lines, sidebar | explain (Western style), widget |
| `-XJ -X` | Indian wheel (`XChartIndian`, :3792) | South, North or East Indian chart; planets as glyphs in sign/house boxes; aspect grid in the centre | **explain**, **widget** (the Jyotish-native 2D form) |
| `-w -X` | house wheel | wheel with equal-sized houses | explain |
| `-r0`, `-rt`, `-r2`..`-r6` `-X` | bi- to hexa-wheels (`XChartWheelRelation` xcharts2.cpp:355, `XChartWheelMulti` :450) | natal with transits or progressions in outer rings | widget (natal plus today) |
| `-g -X` | aspect grid (`XChartGrid`, xcharts1.cpp:496) | aspect and midpoint grid | explain (detail) |
| `-m -X` | dial / midpoint tree (`XChartMidpoint`, :2836) | 90° dial with midpoints | none |
| `-XX -X` | **chart sphere** (`XChartSphere`, :4081; `WireChartSphere` xdevice.cpp:2291) | the celestial sphere at birth: horizon, prime vertical, meridian, 3D house wedges, ecliptic with sign wedges, planets at longitude and latitude, aspect chords; `-XX0` views from outside; `-XF` adds constellations, `-XU` stars | **container**, skybox geometry reference, widget |
| `-Z -X` | local horizon (`XChartHorizon`, xcharts1.cpp:668) | rectangular sky facing south: azimuth across, altitude up, horizon line | skybox reference, widget |
| `-Z0 -X` | horizon dome (`XChartHorizonSky`, :1073) | zenith-centred circular sky, horizon a circle, below-horizon squeezed to the corners | skybox reference (a fisheye of the dome) |
| `-XZ <obj> -X` | telescope (`XChartTelescope`, :1463) | zoomed sky around one body, disc sizes, Moon phase | widget (Moon phase) |
| `-S -X` | solar system orbits (`XChartOrbit` :2506; 3D `WireChartOrbit`) | heliocentric orbits, planets, zodiac spokes | none for Jyotish (geocentric tradition) |
| `-XW`, `-XW0` | world map, Mollweide (`DrawMap`, xcharts0.cpp:1759) | continents; with `-XF` the **sky** as a rectangular constellation map, `-XU` adds stars | skybox texture (equatorial star map, max 1440x720) |
| `-XG`, `-XP` | globe, polar globe | Earth (or with `-XF` the sky) as a rotatable globe with astro-graph lines | none |
| `-L -X` | astro-graph (`XChartAstroGraph`, xcharts1.cpp:144) | where on Earth each planet is angular | none |
| `-Nl -X` | local space map (`XChartLocal`, :2115) | nearby cities, planet azimuth lines | none |
| `-l -X` | Gauquelin sectors (`XChartSector`, :2729) | 36-sector wheel | none |
| `-j -X` | dispositors (`XChartDispositor`, :3035) | rulership trees | explain (Western rulerships) |
| `-7 -X` | esoteric rays (`XChartEsoteric` xcharts2.cpp:925) | ray ephemeris | none |
| `-K -X` | calendar (`XChartCalendar` xcharts1.cpp:3441) | month grid with events | widget (month of transits) |
| `-E -X` | ephemeris graph (`XChartEphemeris` xcharts2.cpp:736) | planet longitudes over a year | explain (timeline); a Saturn-over-Moon track for Sade Sati |
| `-Zd -X` | rising/visibility (`XChartRising` :1441) | when up to three planets are above the horizon, day by time | none |
| transit graphs | `XChartTransit` (:1075) | transit-to-transit or transit-to-natal aspect timelines | explain (timeline) |
| `-8 -X` | planetary moons (`XChartMoons` xcharts1.cpp:3483) | moons around planets | none |
| `-rb -X` | biorhythm (`XChartBiorhythm` xcharts2.cpp:1664) | biorhythm curves | none |
| `-XI <bmp>` | background bitmap | any chart drawn over a picture | widget (chart over artwork) |

## 3. Renders of the example chart

Built and run by `render.sh` (Astrolog finds the `.se1` files in its working directory). Common
arguments:

```
CHART  = -qa 1 1 1990 12:00 8W 122.3W 47.6N -s Lahiri -c 14
GRAHAS = -R0 Sun Moon Mercury Venus Mars Jupiter Saturn Node South
```

`-qa` month day year time zone longitude latitude (zone `8W` = PST, no daylight time); `-s Lahiri`
the sidereal zodiac with the Lahiri ayanamsa; `-c 14` whole-sign houses; `-R0 ...` restricts the
chart to the seven grahas and the two nodes (Astrolog's default node is the mean node, the same as
the engine's `RahuMean`). The text chart (`astrolog $CHART $GRAHAS`) agrees with the engine to the
minute: Sun 17Sag26, Moon 14Aqu02, Mercury 1Cap50 R, Venus 12Cap27 R, Mars 16Sco30, Jupiter
11Gem22 R, Saturn 21Sag58, North Node 24Cap41, Ascendant 24Pis29.

Every command below ran and wrote its file (exit 0):

| Output | Command (after `astrolog $CHART $GRAHAS`) | Result |
|---|---|---|
| [`wheel.png`](../../modules/visualizer/astrofait/renders/wheel.png) | `-X -Xbw -Xw 800 800 -Xo wheel.bmp` | worked; 960x800 with the sidebar |
| [`wheel_south_indian.png`](../../modules/visualizer/astrofait/renders/wheel_south_indian.png) | `-XJ -X -Xbw -Xw 600 600 -Xo wheel_south_indian.bmp` | worked; Meena box marked as lagna |
| [`sphere.png`](../../modules/visualizer/astrofait/renders/sphere.png) | `-XX -X -Xbw -Xw 800 800 -Xo sphere.bmp` | worked; viewer inside, facing south |
| [`sphere_outside.png`](../../modules/visualizer/astrofait/renders/sphere_outside.png) | `-XX0 -X -Xbw -Xw 800 800 -Xo sphere_outside.bmp` | worked |
| [`sphere_constel.png`](../../modules/visualizer/astrofait/renders/sphere_constel.png) | `-XX -XF -X -Xbw -Xw 800 800 -Xo sphere_constel.bmp` | worked; constellation outlines on the sphere |
| [`horizon.png`](../../modules/visualizer/astrofait/renders/horizon.png) | `-Z -X -Xbw -Xw 1000 500 -Xo horizon.bmp` | worked |
| [`horizon_dome.png`](../../modules/visualizer/astrofait/renders/horizon_dome.png) | `-Z0 -X -Xbw -Xw 700 700 -Xo horizon_dome.bmp` | worked |
| [`orbit.png`](../../modules/visualizer/astrofait/renders/orbit.png) | `-S -X -Xs 300 -Xbw -Xw 700 700 -Xo orbit.bmp` | worked |
| [`telescope_moon.png`](../../modules/visualizer/astrofait/renders/telescope_moon.png) | `-XZ Moon -X -Xbw -Xw 500 500 -Xo telescope_moon.bmp` | worked; reports "Moon: 23% Full (area)", the same 23 % as skybox.md section 10 |
| [`globe.png`](../../modules/visualizer/astrofait/renders/globe.png) | `-XG -X -Xbw -Xw 600 600 -Xo globe.bmp` | worked |
| [`skymap_stars.png`](../../modules/visualizer/astrofait/renders/skymap_stars.png) | `-XW -XF -XU -X -Xs 400 -Xbw -Xw 2048 1024 -Xo skymap_stars.bmp` | worked; the map size follows `-Xs` (720x360 at 200, 1440x720 at 400), not `-Xw` |
| `sphere.eps` (not kept) | `-XX -Xp -Xo sphere.eps` | worked; 161 KB PostScript |
| `sphere.dw` (not kept) | `-XX -X3 -Xo sphere.dw` | worked; 9,688 segments, 277 KB |
| `sphere_asc.dw` → `sphere.sample.json` | `$GRAHAS Ascendant Midheaven -XX -X3 -Xo sphere_asc.dw` | worked; 9,756 segments; the converter's input |

BMP to PNG: `PIL.Image.open(f).save(png, optimize=True)` (Pillow 13.0.0); the BMPs are 0.75-2.3
MB each, the PNGs 3-129 KB.

What the renders look like: black ground, aliased one-pixel lines, Astrolog's stroke font and
Western glyphs, a 16-colour palette, a text sidebar on wheel and sphere. The sphere and the
horizon charts are the striking ones; the orbit chart is heliocentric and, with only the grahas, crowded at
the centre.

### 3.1 Geometry check against the engine

`dw2json.py` fits the ecliptic plane from the Sun and Ascendant markers of the wireframe and reads
every object's longitude and latitude back out of it (`--lon` takes the engine's values):

| Object | Engine lon | From wireframe | Error | Latitude from wireframe | Astrolog text |
|---|---|---|---|---|---|
| Sun | 257.4334 | 257.433 | +0.000 | +0.00 | +0:00' |
| Moon | 314.0481 | 314.069 | +0.021 | +1.87 | +1:51' |
| Mercury | 271.8333 | 271.841 | +0.008 | +0.74 | +0:44' |
| Venus | 282.4500 | 282.462 | +0.012 | +1.99 | +1:59' |
| Mars | 226.5000 | 226.517 | +0.017 | -0.03 | -0:02' |
| Jupiter | 71.3667 | 71.374 | +0.007 | -0.09 | -0:06' |
| Saturn | 261.9667 | 261.973 | +0.006 | +0.31 | +0:17' |
| Rahu | 294.6833 | 294.717 | +0.033 | +0.01 | +0:00' |
| Ketu | 114.6966 | 114.689 | -0.007 | +0.01 | +0:00' |
| Asc | 354.4883 | 354.484 | -0.004 | +0.00 | |

(Engine values to four decimals where the docs give them, otherwise from the printed sign
positions to the minute.) The wireframe's integer grid (radius 2,860 units) limits it to about
0.02°; within that the geometry is the engine's. `chart_sphere.py` checks with Astrolog's own
longitudes of the same chart instead (its text chart with `-sd =b0`, to 1e-7°), so production needs
no engine run; the ecliptic is fitted from the drawn ecliptic circle (section 5.1) and agrees with
the frame above within 0.01°.

Two facts the sphere shows that the skybox design does not use:

- **The Ascendant is not due east.** Its azimuth here is 79.4° (10.6° north of east). skybox.md
  puts the lagna at the east point by construction; the prototype turns the sphere 10.6° about the
  vertical to match (`align_yaw_deg`); its N/E/S/W letters are therefore turned 10.6° from true compass
  directions.
- **The ecliptic's real tilt.** At this birth the ecliptic stands only 19.5° above the southern
  horizon at its highest (the MC is at altitude 19.2°); skybox.md's frame uses the mean
  culmination `clamp(90 - |lat|, 20, 80)` = 42.4° for this latitude. The difference is the MC/RAMC.
  The engine now outputs it: the driver prints `MC`, `RAMC` and `Obliquity`, and `jyotish.py`
  writes them to `jyotish.extra.frame` (`mc_lon`, `ramc_deg`, the MC altitude and the ecliptic
  tilt; docs/modules/jyotish.md, Frame outputs), checked against Astrolog to the arcminute. Planet
  latitudes (Moon +1.9°, Venus +2.0°) are in the wireframe and now also in the engine's
  `ecliptic_lat`; the skybox as specified still draws every graha at latitude 0.

## 4. Integration routes

### 4.1 (a) Run Astrolog server-side or offline; consume images and wireframes

What was done here. One headless binary, one command per chart, files out.

- **Effort:** done for the prototype. A production version is a small service or a step after
  the engine run: build once, call with the profile's birth data, store PNG/JSON beside the
  engine JSON. 11-21 ms per chart.
- **Fidelity:** exactly Astrolog. Bitmaps are low-resolution pixel art (wheel/sphere sized at will;
  sky maps at most 1440x720), so as sky textures they are coarse; wireframes are resolution-free
  geometry and accurate to 0.02° (section 3.1). Styling is Astrolog's unless re-coloured with its
  colour switches or, for wireframes, re-styled after conversion (the prototype does this).
- **Constraints:** per chart and per date: anything that changes with the as-of date or the
  scrubber needs a new render (cheap, but a round trip). Astrolog's chart conventions are Western
  (aspect lines, Placidus-style 3D houses unless `-c` is set, Western glyphs); the Indian wheel is
  the exception. Glyph strokes in wireframes lie flat in the horizontal plane, so labels in 3D are
  better redrawn as sprites (the converter keeps only their anchor points by default).

### 4.2 (b) Astrolog compiled to WebAssembly with a canvas/WebGL device layer

Emscripten is not installed here, so this route was not built; the analysis is from the source.

**How drawing is abstracted.** There is no device interface or function table. Each primitive in
`xgeneral.cpp` is one C function containing an `#ifdef` branch per device (bitmap array,
PostScript, metafile, wireframe, X11, Windows), chosen at run time by `gs.ft` and `gi.fFile`.
Everything a chart draws goes through these:

| Primitive | Where | Notes for a new device |
|---|---|---|
| `DrawColor(ki)` | xgeneral.cpp:66 | set pen colour (index into the 16-colour `rgbbmp`) |
| `DrawThick(f)` | xgeneral.cpp:117 | line width toggle |
| `DrawPoint(x, y)` | xgeneral.cpp:141 | the base pixel; bitmap mode writes `BmpSetXY` (xdevice.cpp:83) |
| `DrawSpot(x, y)` | xgeneral.cpp:241 | a five-pixel dot |
| `DrawBlock(x1, y1, x2, y2)` | xgeneral.cpp:277 | filled rectangle; also `DrawLineX`/`DrawLineY` (extern.h:775-776) |
| `DrawBox(...)` | xgeneral.cpp:348 | rectangle outline (built from blocks or lines) |
| `DrawClearScreen()` | xgeneral.cpp:463 | clear to background |
| `DrawDash(x1, y1, x2, y2, skip)` | xgeneral.cpp:521 | the line; `DrawLine` is `DrawDash(..., 0)` (extern.h:772); `skip` > 0 is dotted/dashed (orb accuracy of aspect lines) |
| `DrawArc(x1, y1, x2, y2, rot, t1, t2)` | xgeneral.cpp:788 | ellipse outline or arc; `DrawEllipse`, `DrawCircle` are macros (extern.h:777-780) |
| `DrawEllipse2(...)` | xgeneral.cpp:864 | filled ellipse (planet discs in telescope/orbit) |
| `DrawCrescent(...)` | xgeneral.cpp:933 | Moon/planet phase shape, built from `DrawLineX` spans |
| `DrawFill(x, y, kv)` | xgeneral.cpp:1009 | flood fill; reads pixels back with `GetXY`, so a vector device needs a shadow bitmap or must skip it (wheel wedge fills, `DrawFillWheel` xcharts0.cpp:542) |
| `DrawSz(sz, x, y, dt)` | xgeneral.cpp:1087 | text; native fonts on PS/Windows, else the stroke font `DrawTurtle` (:1773) via lines |
| `DrawGlyph(ch, x, y, fi, scale)` | xgeneral.cpp:406 | font glyphs (Windows only); elsewhere `DrawSign`/`DrawObject`/`DrawAspect`/`DrawNakshatra` (:1212-1690) stroke them with `DrawTurtle` |
| bitmap blits | xdevice.cpp:312 `BmpCopyBlock`, :468 `FBmpDrawBack`, :576 `FBmpDrawMap`, :813 `FBmpAntialias` | `-XI` backgrounds, the world-map bitmap, antialiasing; bitmap mode only |
| wire 3D | xdevice.cpp:1596 `WireLine`, :1616 `WireSpot`, :1627 `WireCircle`, :1652 `WireOctahedron`, :1669 `WireSphere` | only used by the three true-3D charts |

So a vector canvas device needs: colour, width, point, line with dash, filled rectangle, ellipse
outline/arc, filled ellipse, text, and either flood fill or a shadow bitmap. The PostScript
branches (`#ifdef PS` in each primitive, plus `xdevice.cpp:1168-1351`) are a complete template:
canvas 2D maps nearly one-to-one onto PostScript.

Two concrete builds:

1. **Bitmap blit (least code).** Compile the program as is with `X11` off; add one exported
   function that sets switches (`FProcessCommandLine`), runs `DrawChartX()` (xcharts0.cpp:2279)
   into the in-memory 24-bit bitmap (`gi.fBmp`, `gs.ft = ftBmp`) and returns the buffer for
   `putImageData`. The `.se1` files (2.0 MB for the planet, Moon and asteroid files `sepl_18`, `semo_18`, `seas_18`; 2.2 MB for all eleven in the checkout) go into Emscripten's
   virtual file system, or positions are computed server-side and the WASM only draws. Estimated
   2-4 days including the JS glue; output looks exactly like section 3, re-rendered per frame
   (15 ms per chart natively allows live scrubbing).
2. **Vector device.** Add an `ftCanvas` (or a command-list) branch beside each PS branch, emitting
   draw calls to JS; WebGL needs its own tessellation of lines and text. More work (1-2 weeks) for
   crisp, re-stylable output; the wireframe path (`-X3`) already gives this for the sphere without
   touching C.

**Constraints:** Astrolog keeps all state in globals and is single-threaded (fine in WASM, one
chart at a time per instance); the interactive loop (`InteractX`, xscreen.cpp:598) is X11/Windows
only and would be replaced by JS event handling; the code is ~1.6 MB native, so expect a
multi-megabyte download with the ephemeris files.

### 4.3 (c) Re-implement the chosen chart in JavaScript from the engine's JSON

Use Astrolog's code as the reference for the geometry, draw in the visualizer's own stack.

- **Chart sphere:** the projection is about 40 lines (`WireSphereLocal`, `WireSphereZodiac`,
  `WireSpherePrime`, `WireSphereMeridian`, xdevice.cpp:2239-2285) plus loops for the great circles
  and sign wedges (:2327-2466). Inputs: sidereal longitudes, latitude and the RAMC, all of which
  the engine now outputs (`positions`, `ecliptic_lat`, `frame.ramc_deg`). 1-2 days.
- **South or North Indian chart for the explain view:** a fixed 4x4 grid (South) or diamond
  (North) with grahas listed per sign; well under a day in SVG, fully interactive (hover a graha to
  show its `scene.explain` entry), drawn in the skybox colours.
- **Fidelity:** whatever is built; no Astrolog look unless imitated. Resolution-free, re-stylable,
  animatable with the scrubber at frame rate.
- **Constraints:** needs the RAMC (or MC) and graha latitudes for full sphere accuracy; the
  driver prints both and the engine writes them to `frame` and `ecliptic_lat`.

### 4.4 Phone widgets

iOS widgets (WidgetKit) are SwiftUI views rendered on a timeline of entries; they cannot host a web
view or WebGL and do not animate continuously (only transitions between timeline entries). Android
app widgets are `RemoteViews` with a fixed set of view types (an `ImageView` takes a bitmap), no
web view, and periodic updates at most every 30 minutes through `updatePeriodMillis` (more often
through WorkManager or alarms). Both fit a **static image refreshed on a schedule**: route (a)
rendering a PNG per day (or per dasha change, or per hour for a "sky now" sphere), or route (c)
drawing natively in the app (SwiftUI `Path`/`Canvas`, Android `Canvas` into a bitmap) from the
engine JSON. A live, rotating sphere is not possible inside a widget; it is possible in the app
that owns the widget.

### 4.5 Recommendation per use

| Use | Route | Why |
|---|---|---|
| Skybox | (c), with (a) as the reference oracle | skybox.md is already a complete design driven by the engine JSON; Astrolog adds the true ecliptic frame (RAMC) and graha latitudes, which the engine can print, and the `-XX -X3` wireframe serves as a test fixture for the JS sky's positions (section 3.1) |
| Global container (the armillary) | (a), in production: `chart_sphere.py` on the server, `-XX -X3` → `dw2json.convert()` → `scene.armillary` → the renderer's tubes | a one-off per birth chart, cached; the armillary is static for a natal chart, and the sidereal turn is a rigid rotation about the pole, so nothing has to be recomputed while it animates |
| Explain view | (c): an SVG South/North Indian chart | Jyotish-native, tiny, interactive, in the project's colours; Astrolog's `-XJ` render is the reference for the layout |
| Phone widget | (a): server-rendered PNG on a timeline | widgets show images; the server keeps Astrolog and the ephemeris off the phone; the Astrolog look (sphere or Indian chart) is what the widget would show |

## 5. The chart sphere per subject: `scene.armillary`

The owner's decision (2026-12-10, `implementation_plan.md`): the armillary is built from AstroFAIT's
chart sphere, generated per subject from their own birth data on the server. In phase 2 (the same
day) it became the dome of the firmament: the chart sphere seen from inside, as `renders/sphere.png`
shows it, centred on the soul and far larger than the land, a glowing, half-faded hemisphere
vaulting over the whole sky with Astrolog's own sign and graha glyphs (section 6); rings, ticks and
house circles red by day and gold by night, the glyphs in Astrolog's colours; by day pale like the
daylight Moon, at night glowing over the stars (style.md 7.1-7.2).

**Pipeline.** `GET /api/me/scene` (server/examrunner/app.py) reads the account's birth record and
calls `chart_sphere.for_birth()`, then hands the result to the resolver (`resolve(..., armillary=...)`),
which puts it in the scene as `scene.armillary`. `chart_sphere.py`:

1. converts the birth to UTC (the record's `utc` when present, else the local date and time at the
   IANA zone or fixed offset); no birth time gives no sphere;
2. looks the birth up in the cache: `<cache>/<sha256>.json`, the hash of the UTC moment, latitude,
   longitude, the chart arguments and the converter's format version (no birth data in the name);
3. otherwise runs Astrolog twice in the ephemeris directory (`modules/astrofait`, where it finds
   the `.se1` files and `astrolog.as`, as `render.sh` does):
   `astrolog -qb M D Y HH:MM:SS 0 0 <lon>E|W <lat>N|S -s Lahiri -c 14 -R0 Sun Moon Mercury Venus
   Mars Jupiter Saturn Node South Ascendant Midheaven` with `-sd =b0` (the text chart: the eleven
   sidereal longitudes to 1e-7°) and with `-XX -X3 -Xo <tmp>/sphere.dw` (the wireframe). The time
   is given in UTC with daylight 0 and zone 0, so Astrolog's own zone and daylight defaults never
   enter;
4. converts the wireframe with `dw2json.convert()` (objects named Sun … Ketu, Asc, MC; the
   ecliptic fitted from the drawn ecliptic circle, section 5.1, with Astrolog's longitudes as the
   check; the celestial pole from the latitude), attaches `glyphs.json` as `glyphs` (section 6), and
   writes the cache file atomically. The format version in the cache key is 3 (2: the glyphs; 3: the
   ecliptic fitted from the zodiac circle): spheres cached before are computed again.

A computation takes about 0.1 s (two Astrolog runs of about 5-10 ms each, the rest the conversion); a
cached sphere is one file read.
Anything that fails (no Astrolog configured, the binary missing or exiting non-zero, no
wireframe, a conversion error) gives `null`, logged as stage `astrofait.sphere` (status and error,
never the birth data); the scene is still served. With `null` the renderer draws horizon, meridian,
equator and ecliptic rings from `sky.frame` and `sky.band`.

**Build and configuration.** `build.sh` compiles the headless binary from `modules/astrofait`
(about 5 s). `server/run.sh` builds it when missing and sets `MC_ASTROLOG`;
`.devcontainer/post-create.sh` builds it and runs a smoke sphere; the server image builds it in its
own Docker stage (`/app/bin/astrolog`); CI builds it and runs `tests/test_chart_sphere.py` and the
server's scene tests against it. Settings: `MC_ASTROLOG` (the binary; unset: no sphere),
`MC_ASTROLOG_EPHE` (default `modules/astrofait`), `MC_SPHERE_CACHE` (default `<data dir>/spheres`).

From `modules/`, for one birth:

```
python -m visualizer.astrofait.chart_sphere --date 1990-01-01 --time 12:00 --tz America/Los_Angeles \
    --lat 47.6 --lon -122.3 -o sphere.json
```

**The first prototype page** (`armillary.html`, below) draws the same JSON as a line armillary
around a placeholder soul; the renderer's armillary (first a distant landmark of low-poly tubes,
now the dome of the firmament) replaced it in the app.

![armillary](../../modules/visualizer/astrofait/armillary.png)

**Converter (`dw2json.py`).** Parses the wireframe, sorts segments back into the parts
`WireChartSphere` draws, in its order: segments on the sphere by colour (White horizon, Gray prime
vertical, DkGreen meridian and house wedges, DkBlue ecliptic and sign wedges), the four direction
spokes (from the centre), object markers (12-segment octahedra, `xdevice.cpp:1652`), aspect chords
(between markers), and glyph strokes (grouped into labels by drawing order: 24 sign labels, 24
house labels, 6 direction letters). Converts to the visualizer's frame (skybox.md section 3: +y up,
east −z, south +x, unit radius), turns the sphere about +y so the Ascendant sits exactly at east,
fits the ecliptic plane from the ecliptic circle itself (without it, from points that lie on it by
definition: Asc, Sun, nodes), tags each
ecliptic segment with its sign, checks every object's longitude, and writes the celestial pole for
the diurnal turn.

Astrolog's sphere frame, for reference: `x = r cos(alt) sin(270 − azi)`, `y = r cos(alt) cos(270
− azi)`, `z = −r sin(alt)`, azimuth 0 = north, 90 = east (`xdevice.cpp:2248-2253`,
`data.cpp:399`); callers pass negative altitude for points above the horizon (the zenith label is
drawn at −90, :2512-2517), so +z is up and the frame is left-handed. The converter maps
(x, y, z) → (x, z, y), which is right-handed with x south, y up, z west.

**JSON (`sphere.sample.json`, and every `scene.armillary`).**

```
source, frame, astrolog_radius, asc_azimuth_deg (79.38), align_yaw_deg (-10.62)
colours      ["#ffffff", ...]                 Astrolog palette entries used
vertices     [[x, y, z], ...]                  8,584 unique points, 4 decimals
groups       [{name, segments: [[v1, v2, colour], ...], sign?: [0..11 | -1]}]
             horizon 1080, prime_vertical 1080, meridian_houses 3240, zodiac 3216, spokes 4, aspects 12
objects      [{name, pos, astrolog_colour, marker_radius}]   11, in Astrolog's object order
ecliptic     {pole, lon0, lon90, fitted_from}  point(lon, b) = cos b (cos lon lon0 + sin lon lon90) + sin b pole
longitude_check [{name, given, from_wireframe, error_deg, beta_deg}]   given: Astrolog's text chart
celestial_pole [x, y, z]                       north celestial pole, for the diurnal turn
labels       [{kind: sign|house|direction, text, pos, colour}]
glyphs       {source, units, signs: {"1".."12": [polyline, ...]}, objects: {<objects[].name>: [...]},
              sign_colours: {"1".."12": "#rrggbb"}}      Astrolog's glyphs (section 6)
glyph_strokes (dw2json.py --keep-glyphs only) the glyph strokes as they lie in the wireframe
```

**Page (`armillary.html`).** WebGL2, no libraries, 246 lines. Serve the folder over http
(`python3 -m http.server`) and open `armillary.html`; `?src=other.json` loads another chart. It
draws the horizon, prime vertical, meridian and house wedges faintly, the ecliptic in the sign
colours of skybox.md section 4 with the ±8° band edges and the 27 nakshatra boundaries computed
from the fitted ecliptic, the grahas as discs and halos in the Brihat Jataka and Navagraha Stotra
colours of skybox.md section 5 (Rahu and Ketu as rings), the lagna as a glow at the east point
directly behind the placeholder soul (a wire capsule at the centre), Sanskrit names as screen-space
labels, everything below the horizon at `sky.below_horizon_dim` 0.35, on the day-birth dusk-blue
ground. The camera sways slowly behind the soul looking east. Keys: `d` turns the sky about the
celestial pole (westward, rising in the east), `a` switches to Astrolog's own colours, `h` hides
the house lines, `x` shows the aspect chords; drag to orbit, wheel to zoom.

Screenshot: headless Chromium through Playwright (`chromium.launch()` with no options, viewport
1280x800, page served from the folder on localhost); WebGL2 ran on the software rasterizer with no
page errors.

What the prototype shows for this chart: all seven grahas and Rahu sit low over the southern
horizon in a 60° arc from Mars (Vrischika) through Surya, Shani, Budha, Shukra to Chandra in
Kumbha, because the ecliptic is only 19.5° high at noon in a Seattle winter; Guru and Ketu are
below the northern horizon. The Meena lagna glows behind the soul at the east point.

The page no longer hard-codes this chart: the lagna's longitude and sign come from the data
(`lagna` from `sphere.py`, else the Asc entry of `longitude_check`, else the Asc marker read against
the ecliptic), the HUD is built from the data, groups the page does not know are drawn in a default
style instead of throwing, and the horizon, prime vertical, meridian, houses, spokes and compass
letters stay fixed while `d` turns the sky (dimming follows the turned position).

### 5.1 Babylonian mode (`sphere.py`, route (c))

Phase 5 of [`implementation_plan.md`](../../implementation_plan.md). The Babylonian engine
(`modules/babylonian`) gives a reading for every birth, beside Jyotish when the time and place are
known (the two complement each other, D7), and the armillary is built straight from its JSON by
`sphere.py` (route (c), section 4.3) for every input level; Astrolog stays the oracle. `sphere.py` reads the Jyotish engine JSON as well. The study behind it, with the
prototype it grew from, is
[`docs/research/babylonian-sky/armillary.md`](../research/babylonian-sky/armillary.md).

| File (`modules/visualizer/astrofait/`) | What it is |
|---|---|
| `sphere.py` | engine JSON → sphere JSON, either tradition, any frame; standard library only |
| `armillary.babylonian.{full,place,date}.json` | its output for the 1990 example at the three input levels |
| `samples_input/bab_{full,place,date}.engine.json` | the inputs: contract-shaped engine JSON (plan section 4.2); see their `_about` |
| `samples_input/bab_full.astrolog_ref.json` | Astrolog's object and star positions for the full chart (`render.sh --babylonian`), the test reference |
| `test_sphere.py` | unittest, standard library: `python3 -m unittest test_sphere -v` in this folder |
| `headless_check.cjs` | Playwright: every sample, and the Jyotish and Babylonian spheres together, load with no page errors; writes the screenshots below |

**Pipeline.**

```
python3 -m babylonian chart --date 1990-01-01 [--tz …] [--lat … --lon …] [--time …] --out chart.json
python3 sphere.py chart.json sphere.json            # or a Jyotish engine JSON (jyotish.py --out)
armillary.html?src=sphere.json
armillary.html?src=jyotish_sphere.json,babylonian_sphere.json   # both readings of one birth; t switches
```

The input is told apart by its `tradition` field (`"babylonian"`; absent means Jyotish). The sample
inputs were made with the engine's driver `modules/babylonian/build/drv_bab` (mode 38, Britton)
and its data files, before the engine's Python command existed; their `_about` says how.

**Frames** (all in the visualizer frame: unit sphere, +y up, east −z, south +x).

| `frame_known` | Input | How the sphere is placed |
|---|---|---|
| `full` | date, time, place | the true horizon frame from the engine's RAMC, latitude and obliquity: each point (λ + ayanamsa, β) → right ascension and declination → altitude and azimuth (the formula of `jyotish.py` `horizon()`), mapped to x = −cos alt cos az, y = sin alt, z = −cos alt sin az. Babylonian: no turn, so N, E, S and W are true. Jyotish: turned about +y so the lagna is due east (`align_yaw_deg`), as `dw2json.py` does, which keeps the existing look. |
| `place` | date, place | the same, at the conventional local-noon RAMC the engine gives (`frame.conventional` true). The page turns the sky from the start, since the hour is not known. |
| `date` | date only | the zodiac laid flat: the ecliptic north pole is +y and the Sun's longitude is at the east point (−z), behind the soul. No horizon and no diurnal turn; the celestial pole is given only to draw the equator and the Paths. The frame is kept as ruled by the Babylonian council (`docs/audit/babylonian-council/resolution.md` §2.3), still marked `conventional`. |

The ecliptic basis `{pole, lon0, lon90}` is computed for the frame, then every point uses the page's
own `eclPoint` formula. The north celestial pole is the ecliptic point (90 − ayanamsa, 90 − ε), the
equator is spanned by the points at right ascension 0 and 90 (sidereal longitudes −ayanamsa and
90 − ayanamsa).

**Groups.** Babylonian: `equator`, `path_anu_enlil` and `path_anu_ea` (declination ±17°, small
circles about the celestial pole), `zodiac` (1° segments tagged with their sign, Astrolog's 1/5/10°
ticks, a ±12° tick at each sign boundary), and `horizon` and `spokes` only when the place is known.
Jyotish: `horizon`, `prime_vertical`, `meridian_houses` (the meridian and the twelve whole-sign
house wedges, half circles from the north point through each cusp to the south point), `zodiac`
with Astrolog's full sign wedges, and `spokes`.

**JSON.** The fields the page already read are kept (`vertices`, `groups`, `objects[].pos`,
`ecliptic`, `labels`, `colours`, `celestial_pole`, `align_yaw_deg`); added:

```
tradition        "babylonian" | "jyotish"
frame_known      "full" | "place" | "date";  conventional  true for place and date
sid_mode, zodiac_name, ayanamsa_deg, obliquity_deg
chart            name, date, time, tz, lat, lon (Babylonian) / local, utc, lat, lon (Jyotish), for the HUD
objects[]        + lon, lat, sign (0-11), deg_in_sign, sign_uncertain;
                   Babylonian: god, writing (as in the horoscopes), sign_key, akkadian, signs, lon_range, retro
                   Jyotish: sign_name, nakshatra, pada, retro; Rahu, Ketu, Asc, MC as in sphere.sample.json
moon_range       {lon_lo, lon_hi, span_deg, signs, sign_uncertain, lat, arc: [[x, y, z] ...]}
                 null when the time (so the Moon's position) is known
normal_stars[]   {id, name, gloss, lon, lat, mag, sign, pos}
paths            {enlil: [17, 90], anu: [-17, 17], ea: [-90, -17], approximate: true, note}
sign_names[]     {key, akk, gloss} x 12, from modules/babylonian/data/signs.json (`akkadian`, and
                 `translation` without "The" or a parenthesis); a copy in sphere.py when it is absent;
                 Babylonian: + land, colour, label_colour from maps/skybox.json tables.babylonian_signs
                 (the skybox's table; a copy in sphere.py, BAB_LANDS, when it is absent)
labels[]         sign (Akkadian, with gloss), direction (only with a horizon), path
lagna            {lon, name} (Jyotish);  sun_altitude_deg, ramc_deg, lat (when there is a horizon)
```

**Both readings on one page.** `?src=` takes a comma-separated list of sphere files of one birth,
the leading reading (the higher fidelity; Jyotish with full data) first: the page loads them all,
shows the first, and `t` steps through them; the HUD names each reading and marks the one shown.
`headless_check.cjs` loads `sphere.sample.json,armillary.babylonian.full.json` and presses `t`.

**Page in Babylonian mode** (`armillary.html`, chosen by the data alone; `?src=` picks the file and
the default is still `sphere.sample.json`):

- the twelve signs labelled with their Akkadian name and gloss, e.g. "MUL.MUL · Stars", in their land's
  label tint;
- the bodies labelled with their gods (Sîn, Šamaš, Marduk, Ištar, Nabû, Ninurta, Nergal), with "?"
  when the sign is uncertain; no nakshatra ticks, house wedges, lagna glow or MC; the ±8° band is kept;
- the Moon's range as an arc with end ticks, labelled "Sîn's range" ("?" when it spans two signs);
  the Moon's disc and halo at opacity 0.45 when its sign is uncertain;
- the Normal Stars as small points, their names on hover;
- the equator always, the Paths of Enlil, Anu and Ea with `p`;
- dimming below the horizon only where there is one; the ground dusk blue while the Sun is up,
  night dark once it is 12° down, blended through twilight and following the turning sky; a neutral
  dark ground for the date frame;
- the diurnal turn on from the start for `place`, unavailable for `date`;
- the default pitch 0.45 rad in the `date` frame, so the flat ring opens to an ellipse and the bodies
  near the Sun clear the soul (0.22 in the `place` and `full` frames);
- the hover: at the `date` and `place` levels each body's range over the window the birth can fall
  in (`objects[].lon_range`), in whole degrees ("12° to 14° PA.BIL.SAG (Pabilsag) over the possible
  birth window"); at `full`, degree and minute;
- the HUD built from the data: chart, zodiac and mode, frame ("date only: the zodiac laid flat
  (ecliptic pole up), Šamaš (the Sun) at the east point; no horizon, no hour, no place"), and the
  Moon's range in whole degrees.

The pitch, the Moon's opacity, the HUD wording and the hover ranges are the Babylonian council's
rulings (`docs/audit/babylonian-council/resolution.md` §2.3).

| Key | Action |
|---|---|
| `d` | diurnal turn (on by default for `place`; not available for `date`) |
| `p` | Paths of Enlil, Anu and Ea (approximate declination bands) |
| `n` | labels for all Normal Stars (hover shows one) |
| `a` | Astrolog's colours |
| `h`, `x` | house lines, aspect lines (Jyotish) |
| `t` | the next reading, when `?src=` lists several |
| drag, wheel, hover | orbit, zoom, details of a body or star |

Colours: Mars red (MUL ŠI.PA / Makrû "red star") and Jupiter white (MUL.BABBAR "the White Star"),
from [`horoscopes.md`](../research/babylonian-sky/horoscopes.md) section 4; the research gives no
colour for the other bodies, which keep the graha colours by planet, and none for the signs. The signs
take the colour of their land in the Enūma Anu Enlil month-to-land scheme, in groups of three (Akkad
HiredMan, Lion, Pabilsag `#d9a441`; Elam Stars, Furrow, GoatFish `#6a90d4`; Amurru Twins, Scales,
GreatOne `#e3d6b8`; Subartu Crab, Scorpion, Tails `#b9714f`), with lighter label tints (`#e2bb70`,
`#8facdf`, `#eae0ca`, `#ca947b`), ruled by the Babylonian council (`docs/audit/babylonian-council/resolution.md`
§2.1). The page reads them from `sign_names[]`, so the skybox and the armillary share one table.

**`dw2json.py` changes** (the study's list, section 3.4):

- the sphere radius is the median point length of the first sphere part in the file (the horizon
  when drawn), so a wireframe without a horizon (`-YRZ 1 1 1 1 -XC`, `-YXe`) no longer raises
  `IndexError`;
- horizon, spokes, prime vertical, house labels and direction letters are optional;
- the extra stars of `-XU` (three-segment `WireSpot` dots) are kept as `stars` and named from
  `--stars`; Astrolog draws them in byte order of their Bayer ids (the Swiss Ephemeris numbers its
  stars by sorted search key, `sweph.cpp:6395`);
- the ecliptic is fitted from the ecliptic circle itself (`fitted_from: "zodiac circle"`); `--lon`
  is now only the check;
- `--tradition babylonian` gives Akkadian sign names, never turns the sphere and writes
  `tradition`, `frame_known` and the object longitudes; `--ayanamsa` with `--obliquity` places the
  celestial pole from the ecliptic (for `-YXe` frames).

On the existing pipeline the output is unchanged except for the ecliptic fit: vertices, segments,
objects, labels and the celestial pole are identical to `sphere.sample.json`; the fitted ecliptic
moves by under 0.01° and 3 of 3,216 zodiac segments at sign boundaries change their sign tag.
`sphere.sample.json` is `chart_sphere.py`'s output with this converter, so it has the zodiac-circle
fit; it also carries `glyphs` (section 6), which `dw2json.py` alone does not write and the check
leaves aside.

**`render.sh --babylonian`** renders the same birth with `-s 0.124546` (Britton on Astrolog's
Fagan/Bradley base), the seven bodies and no nodes, the Normal Stars with `-XU -YRU0 "<list>"`, and
converts `sphere_bab.dw` with `dw2json.py --tradition babylonian`; no longitudes are given. It also
writes `sphere_bab.ref.json`, kept as `samples_input/bab_full.astrolog_ref.json`. Without the flag
the script does what it did.

**Checks** (`test_sphere.py`, 14 tests, one of them run only with `DW2JSON_SPHERE_ASC_DW` set to
`render.sh`'s `out/sphere_asc.dw`):

| Check | Result |
|---|---|
| Jyotish: `sphere.py` from the engine JSON (stub driver) against `sphere.sample.json`, same frame (lagna due east) | every object within 0.027° (Rahu; Moon 0.025°), yaw −10.621° against −10.62° |
| Babylonian full against Astrolog's wireframe (`render.sh --babylonian`) | bodies within 0.023° (Moon; Jupiter 0.022°), the 31 Normal Stars Astrolog has within 0.05°, ecliptic pole within 0.03° |
| date frame | ecliptic pole +y, Sun at −z, no horizon, celestial pole ε from +y; Moon range 294.3°–322.4°, signs Goat-fish and Great One, the Moon the only body with `sign_uncertain` |
| place frame | `conventional`, the Sun where the horizon formula puts it for the engine's RAMC; Moon range in one sign (Great One) |
| all outputs | longitudes read back from the positions within 0.01°; the committed samples equal `sphere.py`'s output |
| sign colours | `sign_names[]` carry each sign's land, colour and label tint from `maps/skybox.json`, equal to the council's `rulings.json` |
| `dw2json.py` | a synthetic wireframe with no horizon converts (the old converter raised `IndexError`), stars named and placed; the existing pipeline still gives `sphere.sample.json` as above |

`node headless_check.cjs` (Playwright and its Chromium; the folder is served with
`python3 -m http.server` on a free port) loads the page with the default data and with each
Babylonian sample, waits for `window.__ready`, fails on any page error, console error or failed
request, checks the council's view (pitch 0.45 and the HUD wording in the `date` frame; hover ranges in
whole degrees at `date` and `place`, degree and minute at `full`), and writes the screenshots at 1280x800:

![Babylonian armillary, date only](../../modules/visualizer/astrofait/armillary.babylonian.date.png)

Date only (above): the zodiac laid flat, seen from behind the soul at pitch 0.45, Šamaš at the east
point, the gods along the ring, Sîn faint with "?" and its 28° range across the Goat-fish and the
Great One, the signs in their lands' colours, the Paths as two ellipses about the equator. Also
[`armillary.babylonian.place.png`](../../modules/visualizer/astrofait/armillary.babylonian.place.png)
(the noon sky, turning) and
[`armillary.babylonian.full.png`](../../modules/visualizer/astrofait/armillary.babylonian.full.png)
(the true horizon: Šamaš 19.4° up in the south, Marduk below the northern horizon).

Limits: the Paths as ±17° declination bands are the scholarly approximation (MUL.APIN defines them
by rising points on the horizon); the noon of the `place` frame and the east-point Sun of the
`date` frame are layout conventions, not observed sky; with all 32 star labels on (`n`) the view is
crowded, so they are off by default.

## 6. Astrolog's glyphs: `scene.armillary.glyphs`

The dome carries Astrolog's own glyphs, not a font: the 12 sign glyphs ride the ecliptic and the
graha glyphs sit at their chart places, drawn by the renderer as thin lit tubes
(`style.armillary.glyph_size_deg` 4, `graha_glyph_size_deg` 2.5). `glyphs.py` reads them from
Astrolog's source and `glyphs.json` keeps the result; `chart_sphere.py` attaches it to every sphere.

**Source.** Astrolog draws every glyph with a turtle string (`modules/astrofait/xdata.cpp`):
`szDrawSign` and the hi-res `szDrawSign2` for the signs, `szDrawObjectDef` and the hi-res
`szDrawObjectDef2` for the objects. `DrawSign` and `DrawObject` (`xgeneral.cpp`) use the hi-res
string at even scales, drawn at half the turtle scale, and fall back to the plain one where the
hi-res entry is empty. `glyphs.py` takes the hi-res string where there is one: the signs Libra and
Sagittarius and the objects Mercury, Venus and Saturn have none and use the plain glyph. Capricorn
is Astrolog's default first glyph (`gs.nGlyphCap` 1); the Ascendant and Midheaven are their own
glyphs, not the house-cusp numerals (`us.fHouseAngle` off). The sphere's objects map to Astrolog's
object table as Sun … Saturn 1-7, Rahu the North Node (16), Ketu the South Node (17), Asc the
Ascendant (22) and MC the Midheaven (31); the tests check each index against the table's own
comments.

**Rules** (`DrawTurtle` and `NFromPch`, `xgeneral.cpp`):

| Command | Meaning |
|---|---|
| `U` `D` `L` `R` | up, down, left, right (turtle y grows downward) |
| `E` `F` `G` `H` | up-right, down-right, down-left, up-left |
| digits after the letter | the length in turtle units; no digits is 1, `0` is 0 |
| `B` prefix | move without drawing |
| `N` prefix | draw, then put the cursor back where the stroke began (after `B` the cursor moves all the same, since `B` is tested first) |

Letters are taken in either case; any other command is an error (Astrolog prints "Bad draw turtle
action character"; `glyphs.py` refuses the string).

**Format.**

```
"glyphs": {
  "source": "Astrolog 7.80 (AstroFAIT) turtle glyphs, ...",
  "units":   "turtle strokes normalised: glyph height 1, centred on (0,0), +x right, +y up",
  "signs":   { "1": [[[x,y],[x,y],...], ...], ..., "12": [...] },   Aries..Pisces
  "objects": { "Sun": [...], "Moon": [...], ..., "Asc": [...], "MC": [...] },   keyed by objects[].name
  "sign_colours": { "1": "#ff0000", "2": "#ffff00", "3": "#00ff00", "4": "#0000ff", ... }
}
```

- A glyph is a list of polylines; a polyline is a list of `[x, y]` points. Each drawn stroke that
  starts where the last one ended extends the same polyline (an `N` stroke too); after a blank move
  or an `N` stroke the next stroke starts a new polyline.
- **Units.** Astrolog centres every glyph on the turtle's start point in a cell 8 turtle units high
  (16 in the hi-res tables). Coordinates are divided by that cell height and y is flipped, so a
  glyph is height 1 centred on (0, 0) and the glyphs keep Astrolog's sizes relative to each other:
  every glyph lies within −0.5 to 0.5 on both axes, and all but Cancer and Libra span the full
  height (Libra, y −0.375 to 0.25, is flatter, as Astrolog draws it). Rounded to 4 decimals.
- **Dots.** A polyline of two equal points is a dot: the Sun's centre (`U0`). Draw it as a small
  orb or a short stub; it has no direction.
- **Sign labels.** `labels[]` of kind `sign` carry `index` 0-11; their glyph is
  `signs[index + 1]`. Objects use `objects[name]`.
- **Sign colours.** Astrolog's sign colour table, `kSignA(s) = kObjA[cuspLo − 1 + s]`, which
  `InitColors` sets to the element colour of the sign (`kElemA`, or the settings file's `-YkC`): fire
  red, earth yellow, air green, water blue, in the default palette for black backgrounds
  (`rgbbmpDef`, which the renders use). Aries, Leo, Sagittarius #ff0000; Taurus, Virgo, Capricorn
  #ffff00; Gemini, Libra, Aquarius #00ff00; Cancer, Scorpio, Pisces #0000ff. The graha glyphs take
  `objects[].astrolog_colour`.
- Size: 536 points, about 8 KB as JSON.

**Command** (from `modules/`):

```
python -m visualizer.astrofait.glyphs                  # rewrite glyphs.json from modules/astrofait
python -m visualizer.astrofait.glyphs --check          # exit 1 if glyphs.json is out of date
python -m visualizer.astrofait.glyphs --svg sheet.svg  # also a contact sheet of every glyph
```

`--src` reads another Astrolog source directory; `-o -` writes to stdout. After `glyphs.json`
changes, regenerate `sphere.sample.json` (`render.sh`, or `chart_sphere.py` for the example chart) and the
sample scenes.

## 7. Assessment: does a global container add something the skybox does not?

What it adds:

- **The real frame.** The sphere is the true celestial sphere at birth: horizon, meridian, prime
  vertical, the ecliptic at its real tilt, grahas at their real latitudes. The skybox, as
  specified, approximates the frame (mean culmination 42.4° here against a true 19.5°; all grahas
  at latitude 0; lagna forced due east). That accuracy is better fed into the skybox itself (the
  driver now prints the RAMC and latitudes and the engine outputs them) than drawn a second time.
- **A view from outside.** Inside the skybox the person sees the sky; pulled back, the armillary
  shows the whole chart as one object with the soul at its centre, which no dome can (half of a
  dome is always behind the camera or below the horizon). It reads as an instrument, a "soul in
  its sphere".
- **Diurnal motion** as a rigid rotation, an easy and legible animation.

What it duplicates or costs: the ecliptic, grahas and lagna are already on the skybox dome; with
both visible the scene shows the same zodiac twice at two scales. Astrolog's sphere also brings
Western furniture (3D house wedges, aspect chords, prime vertical) that the Jyotish frame of the
skybox (whole signs, nakshatras, dasha light) does not use; the prototype dims it and hides the
aspects.

**Decided (owner, 2026-12-10):** the armillary is permanent, not a view state: first a landmark
far behind the soul over the horizon, then (phase 2, the same day) the dome of the firmament, the
subject's own chart sphere seen from inside and vaulting over the whole sky, red by day and gold by
night, with a toggle that zooms out to the whole globe (sections 5 and 6; style.md 7). The
assessment that led there, as written before the decision:

My view: the container is not a gimmick, but it is a **view state rather than a permanent layer**:
the camera pulling out of the skybox until the sky becomes the armillary around the soul (and back
in), sharing one set of positions. As a phone widget it works well as a static daily image (the
sphere or the South Indian chart, route (a)); a live rotating armillary belongs in the app, not
the widget. If only one thing is taken from Astrolog, it is the geometry check and the true
ecliptic frame for the skybox.
