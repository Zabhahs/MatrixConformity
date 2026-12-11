# Visualizer: the skybox

The sky dome the soul is rendered in front of. It is drawn from the Jyotish engine's output
(`modules/jyotish/jyotish.py`, output described in
[`docs/index/jyotish-and-tools.md`](../index/jyotish-and-tools.md) A5), or from the Babylonian
reading (section 13) when that reading has the higher fidelity, as it always has without a Jyotish
chart. Its scene parameters
are the `sky.*` namespace; the machine-readable version of every mapping below is
[`modules/visualizer/maps/skybox.json`](../../modules/visualizer/maps/skybox.json).

Status of each mapping: **sourced** means the tradition (or plain astronomy) gives the
colour, direction, strength or geometry used, and the basis names where; **proposed** means a
choice made here, with a concrete value for the owner to tune. Classical texts are cited from
recall, in the lexicon's sense of the word (`modules/symbols/SCHEMA.md`).

## 1. The idea in one paragraph

The soul stands on the eastern horizon at the moment of birth, with its lagna rising directly
behind it. The ecliptic climbs out of the horizon behind the soul, carrying the 12 signs and 27
nakshatras as a coloured band; the seven grahas sit on it at their natal sidereal longitudes in
their traditional colours, bright where Jyotish calls them strong, and Rahu and Ketu are dark
rings, the eclipse points. That is the **natal sky** and it never moves. On top of it the
**as-of layer** changes with the date: the running mahadasha lord's graha becomes the light
source that lights the soul, the antardasha and pratyantardasha lords add smaller lights, and
during Sade Sati or Dhaiya Saturn's shadow lies over the signs around the natal Moon.

## 2. Inputs

From the profile (the 19 `jyotish.*` keys): `jyotish.lagna`, `jyotish.moon_sign`,
`jyotish.janma_nakshatra`, `jyotish.positions.<point>` for Sun, Moon, Mars, Mercury, Jupiter,
Venus, Saturn, RahuMean, RahuTrue, KetuMean, Asc (each `{lon, sign_pos, nakshatra, pada,
retro}`), `jyotish.mahadasha`, `jyotish.antardasha`, `jyotish.pratyantardasha`,
`jyotish.sade_sati_phase`, `jyotish.dhaiya`.

From the Jyotish engine block, gathered as `jyotish.extra.<key>` (the Yesod gather renames
`modules.jyotish.extra` to `jyotish.extra.*`; docs/audit/architecture-council/resolution.md §2.3):
`current.as_of`, `current.pratyantardasha_window`, `antardashas_in_current_md`,
`pratyantardashas_in_current_ad`, `mahadashas`, `saturn_transits`, `sade_sati_cycles`,
`ayanamsa_deg`, `lat`, `frame.ecliptic_tilt_deg`, `frame.asc_azimuth_deg`, `frame.mc_lon` and
`ecliptic_lat.<point>` (the frame and latitudes are described in `docs/modules/jyotish.md`,
"Frame and ecliptic latitudes"). The profile keys carry the running lords but not their dates; the
crossfades and the Saturn ghost need the dates.

From another namespace: the clarity namespace's 0-1 resolution value (star count, section 9).

From the subject's own record: `subject.birth.lat`, `.lon` and `.tz`, the birth place, for
`sky.observer` (section 6.1); without them the place the engine ran for (`jyotish.extra.lat`,
`jyotish.extra.lon`, and the zone in `jyotish.extra.birth_local`).

When the Babylonian reading leads, the Babylonian keys of section 13 (`babylonian.*` and
`babylonian.extra.*`); to choose the reading, `clarity.jyotish` and `clarity.babylonian`.

## 3. Coordinate frame

**Camera and compass.** The camera looks at the soul and past it to the **east** (`-z`). Up is
`+y`. South is to the right (`+x`), north to the left, west behind the camera. For a birth
south of the equator (`lat < 0`) left and right are mirrored, because the ecliptic then
culminates to the north.

**Ecliptic angle.** Every ecliptic object is placed by

```
theta(lon) = (Asc.lon - lon) mod 360
```

`theta = 0` is the east horizon point, directly behind the soul. `theta = 90` is the
culminating point, up and to the right. `theta = 180` is the west point behind the camera;
`theta = 270` is the lower culmination, below the horizon to the left.

This is the sky's real geometry: the ascendant is the point of the ecliptic rising in the east,
the signs that have already risen (the 12th, 11th ... 7th from the lagna) are above the
horizon, the ones still to rise (2nd ... 6th) below it (**sourced**, astronomy). Placing the
rising point behind the soul is **sourced** to the 1st house as tanu bhava, the body and the
self (BPHS ch. 11). In whole-sign terms the frame is the kendra cross of Jyotish: 1st house
east (behind the soul), 10th up, 7th west, 4th below.

**Dome direction.**

```
E = (0, 0, -1)                                  east point
C = (cos alt, sin alt, 0)   (x negated if lat<0) culminating point
N = unit normal of the E-C plane, upper side    ecliptic pole
position(lon, beta) = cos(beta) * (cos(theta) E + sin(theta) C) + sin(beta) N
```

`alt` (`sky.frame.culmination_alt`) = `jyotish.extra.frame.ecliptic_tilt_deg`, the altitude of the
nonagesimal (`theta = 90`, the ecliptic's highest point) at the birth instant, 0–180. The
ecliptic is the horizon tilted about the Asc direction, so with the sky turned until the
lagna lies at `-z` this frame is exact, not an approximation (**sourced**, astronomy; the
engine's tests check every point against its true horizon position). Above 90 the culmination
lies across the zenith, which is where a southern birth's ecliptic culminates, so
`sky.frame.mirror_x` is false with the engine frame. `N = unit(C × E)`, the north ecliptic pole
side. The lagna's true compass azimuth is `sky.frame.asc_azimuth` =
`jyotish.extra.frame.asc_azimuth_deg`; the camera looks toward it, so true east is turned
`asc_azimuth - 90` from `-z` (79.4° in the example, 10.6° north of east).

Fallback, for an engine JSON without `frame`: `alt = clamp(90 - |lat|, 20, 80)`, default 50
(the ecliptic culminates at `90 - lat ± 23.44°` through the day; the mean is used), mirrored
left/right when `lat < 0`, `N` the upper side, lagna due east (**proposed**).

`beta` is the graha's ecliptic latitude, `jyotish.extra.ecliptic_lat.<G>` (Moon up to ±5.3°, the
planets less; 0 when absent); it also sets the band's width.

**Horizon.** Everything below the horizon is multiplied by `sky.below_horizon_dim = 0.35` and
seen through a horizon haze, so the unrisen half is present but quiet. In the default view the
camera sees the lagna sign at the horizon behind the soul, the 12th sign rising up-right of
it, the 2nd sign sinking down-left. Orbiting the camera shows the rest.

**Day or night birth.** `sky.day_birth = 0 < theta(Sun) < 180` (Sun above the horizon,
**sourced**; BPHS separates day and night births in kala bala). Night birth: zenith `#06070b`,
horizon `#10131b`. Day birth: zenith `#0b1020`, horizon `#1a2238`, a dusk-blue rather than a
day sky so stars and grahas stay readable (**proposed**).

## 4. Signs, nakshatras, padas

The **zodiac band** is ±8° about the ecliptic (`sky.band.halfwidth_deg`). Its inner half is
divided into the 12 signs, its outer half into the 27 nakshatras; 108 pada ticks run along the
outer edge.

**Signs.** Each 30° segment takes its sign colour, opacity 0.08, boundary lines 0.18. The
lagna sign is raised to 0.22, the Moon sign (chandra lagna, the second ascendant of Jyotish
practice) to 0.18. Sign colours (**sourced**, BPHS ch. 4 rashi svarupa and Saravali):

| # | Sign | Colour named | Hex | Shimmer |
|---|---|---|---|---|
| 0 | Mesha | rakta, blood red | `#a8261d` | |
| 1 | Vrishabha | shveta, white | `#e9e6dc` | |
| 2 | Mithuna | parrot green | `#5da34a` | |
| 3 | Karka | patala, pale rose | `#e4a3a0` | |
| 4 | Simha | dhumra-pandu, smoky pale | `#b9ad8f` | |
| 5 | Kanya | citra, variegated | `#a99bb5` | 0.6 |
| 6 | Tula | krishna, black | `#1e1e26` | |
| 7 | Vrischika | suvarna, golden | `#c8952c` | |
| 8 | Dhanu | pingala, tawny | `#c79a4b` | |
| 9 | Makara | karbura, variegated | `#7c7a6a` | 0.6 |
| 10 | Kumbha | babhru, mongoose brown | `#8a6a4c` | |
| 11 | Meena | colour of the fish, sea-pale | `#8fb9b5` | |

The two variegated signs are drawn with a slow hue shimmer (0.02 Hz) through
`#c06a8a #6a8ac0 #8ac06a #c0a46a` around their base colour (**proposed** rendering of citra
and karbura). Tula's black segment reads as a dark gap in the band.

**Nakshatras.** Each 13°20' segment is tinted with the **disc colour of its Vimshottari lord**
(**sourced**: the lord assignment is BPHS ch. 46, and it is the engine's own rule
`NAKS[i] -> SEQ[i % 9]`). Opacity 0.04; +0.05 for each natal point in it, up to 0.2; the
janma nakshatra 0.25 (**proposed**). The full table (index, start, lord, junction star) is
`tables.nakshatras` in the map file.

**Junction stars.** The 27 yogataras (Surya Siddhanta ch. 8, with the usual modern
identifications: β Ari, 41 Ari, Alcyone, Aldebaran, λ Ori, Betelgeuse, Pollux, δ Cnc, ε Hya,
Regulus, δ Leo, Denebola, δ Crv, Spica, Arcturus, α Lib, δ Sco, Antares, λ Sco, δ Sgr, σ Sgr,
Altair, β Del, λ Aqr, α Peg, γ Peg, ζ Psc) are drawn as the brightest fixed stars, at their
catalogue positions converted to the sidereal frame. Spica is the anchor: Lahiri ayanamsa puts
it at 180.0°, 0° Tula (**sourced**). The nakshatras thus appear as the real star groups they
are named after, inside their band segments.

**Equinox marker.** A faint tick (opacity 0.12) at `(360 - ayanamsa_deg) mod 360`: the
tropical 0° Aries on the birth date, the gap between the two zodiacs (**proposed**).

## 5. The grahas

Each graha `G` sits at `position(positions.G.lon, ecliptic_lat.G)`.

**Colour (sourced).** The disc takes the graha's body colour from Brihat Jataka 2.4; the halo
takes its lustre from the Navagraha Stotra. Rahu's and Ketu's discs are dhumra, smoky (BPHS
ch. 3).

| Graha | Disc (Brihat Jataka 2.4) | Hex | Halo / light (Navagraha Stotra) | Hex | Light intensity | Size ° |
|---|---|---|---|---|---|---|
| Sun | tamra, copper-red | `#c46a3a` | japa-kusuma, hibiscus red | `#d7263d` | 1.00 | 3.0 |
| Moon | shukla, white | `#f2f2ee` | curd, conch and snow | `#eef1f6` | 0.85 | 2.8 |
| Mars | rakta, blood red | `#c2261c` | vidyut-kanti, lightning | `#efe8ff` | 0.90 | 0.9 |
| Mercury | harita, green | `#3f9e4d` | priyangu bud, dark green | `#3c6e5c` | 0.70 | 0.7 |
| Jupiter | pita, yellow | `#e3b51e` | kanchana, gold | `#e0b030` | 0.95 | 1.1 |
| Venus | citra, variegated (shimmer 0.6) | `#f4f0ff` | snow, jasmine, lotus fibre | `#f7f7f2` | 0.90 | 1.2 |
| Saturn | krishna, black | `#15151c` | nilanjana, blue-black collyrium | `#2e3a7a` | 0.55 | 0.9 |
| Rahu | dhumra, smoky dark | `#3a3d4a` | dhumra, smoke | `#6b6f80` | 0.50 | 1.8 ring |
| Ketu | dhumra, smoky | `#5a5048` | palasha flower, flame orange | `#e2531f` | 0.75 | 1.8 ring |

Sizes and light intensities are **proposed**: the two luminaries are drawn large, the five
star-planets by their usual naked-eye brightness. Saturn's black disc reads against the dark
dome by its blue-black halo.

**Brightness: dig bala (sourced, BPHS ch. 27).** Directional strength is greatest at one
angle and falls linearly to zero at the opposite one: Jupiter and Mercury in the 1st (theta 0),
Sun and Mars in the 10th (theta 90), Saturn in the 7th (theta 180), Moon and Venus in the 4th
(theta 270). `brightness = 0.7 + 0.6 * (1 - angdist(theta_G, strong_theta) / 180)`. The scale
is proposed. With `jyotish.extra.frame` the 10th point is the MC, `theta(frame.mc_lon)`, and the 4th
the IC opposite it; without it theta 90 stands in for the MC.

**Halo size: uchcha bala (sourced, BPHS ch. 3 and 27).** Strength is greatest at the
exaltation degree and least at the debilitation point opposite: Sun 10° Mesha, Moon 3°
Vrishabha, Mars 28° Makara, Mercury 15° Kanya, Jupiter 5° Karka, Venus 27° Meena, Saturn 20°
Tula. `glow_radius = size * (1.5 + 2.5 * (1 - angdist(lon_G, exaltation_lon) / 180))`.

**Retrograde (sourced).** A vakri graha takes full cheshta bala (BPHS ch. 27) and is at its
nearest and brightest. Drawn: brightness × 1.15 and a 6° fading trail toward increasing
longitude, the way it came (values proposed).

**Combustion (sourced).** Within its asta orb of the Sun (Moon 12°, Mars 17°, Mercury 14° or
12° retrograde, Jupiter 11°, Venus 10° or 8° retrograde, Saturn 15°; Surya Siddhanta ch. 9
and later manuals) a graha drowns in the Sun's glare: brightness × 0.4, halo mixed 60% toward
the Sun's light colour (factors proposed).

**Moon phase (sourced).** Elongation `e = (Moon.lon - Sun.lon) mod 360` gives tithi and paksha
(Surya Siddhanta ch. 2; paksha bala BPHS ch. 27). The disc is lit by `(1 - cos e) / 2`, lit
side toward the Sun, waxing when `e < 180`; Moon brightness × `(0.5 + 0.5 * illumination)`.

**Rahu and Ketu (sourced).** Chaya grahas, shadow planets with no body, the eclipse points
(BPHS ch. 3). Each is a dark occulting ring 1.8° across that hides the stars behind it, with a
3° smoky halo. They use the mean node, as the dashas document does; `RahuTrue` is a 0.3-opacity
tick beside Rahu, 0-1.5° away.

**Lagna (sourced geometry, proposed look).** The east point behind the soul carries a dawn
glow in the lagna sign's colour, intensity 0.55, spread 28° along the horizon. A variegated
lagna sign makes the dawn cycle slowly through its shimmer hues.

## 6. Natal sky and as-of sky

| Layer | Contents | Changes with the as-of date |
|---|---|---|
| Natal | frame, band, junction stars, equinox marker, grahas and nodes, Moon phase, lagna dawn, rim light, accent light | never |
| As-of | key light and the three dasha halos with their crossfades, Saturn veil, Saturn sign darkness, Saturn ghost | yes |

The engine computes the natal chart only; the only transit it reports is Saturn's, as a sign
relative to the natal Moon with entry and exit dates. So the as-of layer shows time as **light
and shadow on the birth sky**, not as moving planets.

**Timeline scrubber.** Moving it sets `sky.asof`. The natal layer stays still. The dasha lights
re-read the running lords from the engine lists for that date and crossfade at boundaries
(section 7); the Saturn layer re-reads `saturn_transits`. Inside the running mahadasha the
engine's lists cover the scrub; past its end the engine is re-run with `--asof` at the new date
(it lists Antardashas only for the running Mahadasha).

### 6.1 The sky now: the real hour, the armillary dome and the Eye-moon

The natal dome above is the birth sky. Around it the world keeps the **real hour**: the renderer
computes the real Sun's altitude for the viewer's place and the current clock and blends day,
golden hour and night continuously (style.md 7.2, `style.time_of_day`). The place is
`sky.observer = {lat, lon, tz}`, the birth place (maps/skybox.json rule 55); the app may pass the
device's location instead when the person has already allowed it. By day the world's key light is
the Sun at its real direction; at night it is the Moon from the natal accent direction
(`sky.light.accent.dir`), scaled by `sky.moon.illumination`. The dasha lights, halos and Saturn's
veil keep their meaning on top of that hour: they colour and veil the real sky, they no longer set
its time.

Over the whole sky vaults the **armillary**, the dome of the firmament (`scene.armillary`): the
subject's own chart sphere from AstroFAIT, Astrolog's `-XX -X3` wireframe computed on the server
from their birth data (astrofait-render.md section 5), in this document's frame (section 3: +y up,
east −z, the lagna at the east point), with Astrolog's own sign and graha glyphs
(`scene.armillary.glyphs`, astrofait-render.md section 6). It is the chart sphere seen from inside,
as Astrolog draws it (`renders/sphere.png`), centred on the soul and far larger than the land
(`style.armillary.dome_radius` 3000 against ridges at 800), so its upper hemisphere is the sky and
the ridgelines overlap its foot. Its zodiac carries the 12 sign glyphs about 4° tall and its degree
ticks; the graha glyphs sit at their chart places; the horizon, meridian and house circles converge
toward the horizon, where it fades into the gloam. Rings, ticks and house circles are red by day
and gold by night; the sign glyphs keep Astrolog's sign colours and the grahas Astrolog's object
colours. It belongs to both skies: by day it looks the way the Moon looks in daylight, pale,
washed into the blue, low contrast, impossibly distant and giant; at night it glows over the stars.
It turns about its `celestial_pole` at the real sidereal rate. A toggle (`setView("full")`) zooms
out to the whole globe. When no sphere can be computed it is null and the renderer draws horizon,
meridian, equator and ecliptic rings from `sky.frame` and `sky.band` instead.

In the sky hangs the **Eye-moon** (`style.sky_bodies`; owner, 2026-12-10, phase 2 amendment,
replacing the Earth that hung there before): a vast pale moon about 40° across, recreated from the owner's own reference image in this project's style, hanging
low in the sky behind the soul, always in view (`eye_moon_anchor` fixed; `moon` hangs it 14° left of
the real Moon and 6° up instead). It is washed into the daylight blue like
the daytime Moon, powder blue-white and very low contrast, dissolving into the haze at its lower
edge. Its face is engraved as if cut into stone: great sweeping bands like armillary rings crossing
it, fine filigree, and one large almond-shaped eye, the engraving a shade lighter and a shade darker
than the face, readable only up close. At night it glows faintly silver-blue against the stars. It
is lit by the real Sun. The real Moon stays small at its true place for the viewer and the clock (a
low-precision lunar ephemeris in the renderer), enlarged to 3°, its phase from the real Sun.

Under them the hour keeps the amended palette (style.md 7.1): a cobalt day with a pale cyan-white
horizon haze and a small white Sun; at golden hour a red sun, a huge red disc, in an orange and
amber sky with gold-rimmed dark clouds and the land in silhouette; a slate-teal night.

## 7. Dasha lighting, and how the sky relates to the soul's own colour

OBJECTIVE section 4 gives **base colour** to the mahadasha lord, Moon nakshatra and lagna, and
**colour shifting** to antardasha and pratyantardasha transitions and Sade Sati phase. The
skybox takes these as **light**: where the light comes from and what colour it is. The soul's
own material colour belongs to the `metal.*` namespace (the alchemical metal of a graha,
lead for Saturn, tin for Jupiter, as the lexicon's `metal_*` entries give it). The sky never
paints the soul; it lights it.

| Light | Source on the dome | Colour | Intensity | Status |
|---|---|---|---|---|
| Key, `sky.light.key.*` | the mahadasha lord's natal place | that lord's Stotra lustre | the lord's light intensity (table above) | colour sourced, direction proposed |
| Rim / back, `sky.light.rim.*` | the lagna dawn behind the soul | lagna sign colour | 0.45 | proposed |
| Accent, `sky.light.accent.*` | the natal Moon (seat of the janma nakshatra) | lustre of the janma nakshatra's lord | 0.30 | proposed |

So the three OBJECTIVE base-colour inputs become three lights from three real places in the
birth sky: the period lord from wherever it stood, the lagna from behind, the birth star from
the Moon.

**Halos on the dome.** Mahadasha lord: radius 40°, intensity 0.35. Antardasha lord: 22°, 0.22.
Pratyantardasha lord: 10°, 0.15, pulsing at 0.25 Hz. Each centred on the lord's natal place
(node position for Rahu and Ketu), coloured with its lustre. When two levels share a lord the
lower halo is dropped and the higher one gains +0.1 intensity, so Saturn-Saturn-Saturn is one
strong light, not three stacked ones. The whole dome is tinted 8% toward the mahadasha lustre.
A Mars mahadasha gives the key light a 0.15 flicker (vidyut-kanti, lightning).

**Colour shift.** Over the last 15% of the pratyantardasha window the small halo crossfades
to the next lord (next entry of `pratyantardashas_in_current_ad`, or at its end the next
antardasha lord); over the last 5% of the antardasha the middle halo crossfades the same way.
Both use `smoothstep`. A pratyantardasha lasts weeks, so the sky's small light visibly turns
over on the scrubber while the large one holds for years.

**Fallback direction.** If the profile has the mahadasha lord but no positions, the key light
comes from the lord's compass direction in Brihat Jataka 2.5 (Sun E, Venus SE, Mars S, Rahu
SW, Saturn W, Moon NW, Mercury N, Jupiter NE; Ketu, not listed there, NE opposite Rahu) at 30°
altitude, east being behind the soul (**sourced** directions, `tables.dik_vectors`).

**Where other namespaces should read the sky.** `metal.*` and `form.*` light the soul with
`sky.light.key.*`, `sky.light.rim.*` and `sky.light.accent.*` and keep their own base colour;
when they want the dasha colour shift on the soul itself, they read `sky.dasha.pd_blend` and
`sky.dasha.ad_blend` so the shift happens on the same frame in sky and soul. `motion.*` can
take the pd halo's 0.25 Hz pulse as a beat to align with.

## 8. Sade Sati, Dhaiya and Saturn now

Sade Sati is Saturn's transit through the 12th, 1st and 2nd signs from the natal Moon
(**sourced**, `docs/modules/jyotish.md`). With `m` the Moon sign index, the three signs `m-1,
m, m+1` form the **Saturn arc** of the band. A Saturn layer appears only while the engine
reports a phase:

| Status | Global veil | Darkness on the phase sign | On the other two arc signs | Also |
|---|---|---|---|---|
| rising (12th) | 0.20 | sign `m-1`: 0.55 | 0.25 | |
| peak (1st) | 0.40 | sign `m`: 0.70 | 0.25 | natal Moon brightness × 0.6 |
| setting (2nd) | 0.20 | sign `m+1`: 0.55 | 0.25 | signs left behind whiten: albedo lift up to 0.3 |
| dhaiya (4th) / (8th) | 0.08 | sign `m+3` / `m+7`: 0.30 | | |
| none | 0 | | | no ghost |

The veil mixes the dome toward Saturn's black `#15151c` and lowers the dasha halos' saturation
by `0.4 × veil`; the directions of the lights stay. The darkening is Saturn's krishna (Brihat
Jataka 2.4); the phases follow the lexicon's proposed bindings (rising and peak to `nigredo`,
peak also to `putrefactio` and `mortificatio`, setting to `albedo`). Values proposed.

**Saturn ghost.** Transit Saturn is a hollow ring in Saturn's halo colour, 0.9° across, at

```
seg = the saturn_transits segment holding asof
progress = (asof - seg.start) / (seg.end - seg.start)
ghost.lon = 30 * sign_of(seg.phase) + 30 * progress
sign_of: rising m-1, peak m, setting m+1, dhaiya (4th) m+3, dhaiya (8th) m+7
```

A segment that re-enters the sign behind (retrograde return) runs the estimate from 30° to 0°.
Outside reported phases Saturn's transit position is not known to the sky and no ghost is drawn.

## 9. Stars, and the sky with no Jyotish input

**Background stars.** `sky.stars.count = round(600 + 5400 * clarity)`, reading the clarity
namespace's 0-1 resolution value, so a thin profile has a sparse sky and a rich one a dense
sky. The seed is a hash of `birth_utc` (0 without it), so a person's sky is the same each
session.

**Missing input.** With no Jyotish chart (no `jyotish.positions.Asc`) and a Babylonian reading
(`babylonian.positions.*`), `sky.mode = babylonian` (section 13). With neither, `sky.mode = neutral`: zenith `#06070b`, horizon
`#10131b`, the star field, no band, no grahas, no Saturn layer; key light warm neutral
`#f1ece2`, intensity 0.8, from `[0.42, 0.57, -0.70]` (high on the right, ahead); no rim or
accent light. Partial input fills what it can: positions without dasha keys give the natal
sky with the neutral key light; dasha keys without positions give the neutral dome lit from
the Brihat Jataka directions.

## 10. Worked example (the engine's documented run)

Asc 354.49° (Meena), Sun 257.43°, Moon 314.05° Kumbha in Shatabhisha, KetuMean 114.70°; as of
2026-12-10, Saturn-Mars-Saturn, Saturn status setting (2nd).

- The lagna dawn behind the soul is Meena's sea-pale `#8fb9b5`, and the rim light is the same.
- Frame: the ecliptic stands 19.5° high at its culmination (`frame.ecliptic_tilt_deg`; the mean
  fallback would give 42.4°), and the lagna rises at azimuth 79.4°, 10.6° north of east. The MC
  (14°27' Dhanu) is at `theta = 100°`, at altitude 19.2°.
- Sun: `theta = 97°`, just past culmination: a day birth (the birth was at noon), so the dusk-blue
  dome. Sun and Mars are strongest at theta 90, so the Sun is near full dig bala.
- Moon: `theta = 40°`, up-right of the soul in the Kumbha segment; elongation 56.6°, a waxing
  crescent 23% lit.
- Ketu: `theta = 240°`, below the horizon on the left, a dark ring under the haze.
- Key light: Saturn's nilanjana blue `#2e3a7a`, intensity 0.55, from Saturn's natal place;
  pd halo merged into it (+0.1). Middle halo: Mars, lightning `#efe8ff`, 22°.
- Saturn setting (2nd) from Kumbha means Saturn in Meena, the lagna sign: the ghost ring sits
  on the horizon right behind the soul, the Meena segment darkened 0.55, veil 0.20, the
  Makara segment whitening as the phase runs out (it ends 2028-02-23).

## 11. Mapping table

| Profile key / engine field | Scene parameter | Rule | Status | Basis |
|---|---|---|---|---|
| none present | `sky.mode`, `sky.light.key.*`, `sky.background.*` | neutral dome, key `#f1ece2` 0.8 from `[0.42,0.57,-0.70]` | proposed | section 9 |
| `jyotish.positions.Asc` | `sky.mode`, `sky.frame.asc_lon`, `sky.frame.theta` | `theta = (Asc.lon - lon) mod 360`; east point behind soul | sourced | ascendant = rising ecliptic point; 1st house tanu (BPHS ch. 11) |
| `jyotish.positions.Asc` | `sky.frame.position` | `cos(beta)(cos theta E + sin theta C) + sin(beta) N` | sourced | ecliptic/horizon geometry |
| `jyotish.extra.frame.ecliptic_tilt_deg`, `jyotish.extra.frame.asc_azimuth_deg` | `sky.frame.culmination_alt`, `sky.frame.asc_azimuth`, `sky.frame.mirror_x` | tilt; Asc azimuth; mirror false | sourced | ecliptic/horizon geometry from RAMC, obliquity, latitude |
| `jyotish.extra.lat` (no `jyotish.extra.frame`) | `sky.frame.culmination_alt`, `sky.frame.mirror_x` | `clamp(90-|lat|,20,80)`; mirror if `lat<0` | proposed | mean culmination altitude |
| (chart mode) | `sky.below_horizon_dim` | 0.35 | proposed | |
| `jyotish.positions.Sun` | `sky.day_birth`, `sky.background.*` | day if `0<theta(Sun)<180`; colours section 3 | sourced / proposed colours | Sun above horizon; BPHS kala bala |
| `jyotish.lagna` | `sky.horizon_glow.*`, `sky.light.rim.*`, `sky.band.sign_opacity[lagna]` | sign colour, glow 0.55, rim 0.45, band 0.22 | proposed | colour from sign table (sourced) |
| `jyotish.lagna` (Kanya, Makara) | `sky.horizon_glow.colour` | hue cycle 0.02 Hz | proposed | citra / karbura |
| `jyotish.moon_sign` | `sky.band.sign_opacity[moon_sign]` | 0.18 | proposed | chandra lagna |
| (chart mode) | `sky.band.sign_colour`, `sky.band.sign_variegation` | sign table | sourced | BPHS ch. 4, Saravali |
| (chart mode) | `sky.band.nakshatra_colour` | lord's disc colour | sourced | BPHS ch. 46; engine `NAKS[i] -> SEQ[i%9]` |
| `jyotish.janma_nakshatra` | `sky.band.nakshatra_opacity[janma]` | 0.25 | proposed | |
| `jyotish.positions.*.nakshatra` | `sky.band.nakshatra_opacity[i]` | `min(0.04 + 0.05 n, 0.2)` | proposed | |
| (chart mode) | `sky.yogatara.*` | 27 junction stars; Spica at 180.0 | sourced | Surya Siddhanta ch. 8; Lahiri definition |
| `jyotish.extra.ayanamsa_deg` | `sky.equinox_marker.lon` | `(360 - ayanamsa_deg) mod 360` | proposed | |
| `jyotish.positions.<G>.lon` | `sky.graha.<G>.theta` | `theta(lon)` | sourced | geometry |
| `jyotish.extra.ecliptic_lat.<G>` | `sky.graha.<G>.beta` | `beta` in `position(lon, beta)`; 0 when absent | sourced | geometry |
| `jyotish.positions.<G>` | `sky.graha.<G>.disc_colour`, `.variegation` | graha table, disc | sourced | Brihat Jataka 2.4 |
| `jyotish.positions.<G>` | `sky.graha.<G>.glow_colour` | graha table, light | sourced | Navagraha Stotra |
| `jyotish.positions.<G>` | `sky.graha.<G>.size_deg` | graha table | proposed | luminaries large; naked-eye brightness |
| `jyotish.positions.<G>.lon` + Asc, `jyotish.extra.frame.mc_lon` | `sky.graha.<G>.brightness` | `0.7 + 0.6 (1 - angdist(theta, strong)/180)`; 10th/4th at MC/IC | sourced (scale proposed) | dig bala, BPHS ch. 27 |
| `jyotish.positions.<G>.lon` | `sky.graha.<G>.glow_radius_deg` | `size (1.5 + 2.5 (1 - angdist(lon, exalt)/180))` | sourced (scale proposed) | uchcha bala, BPHS ch. 3, 27 |
| `jyotish.positions.<G>.retro` | `sky.graha.<G>.retro_trail_deg`, `.brightness` | trail 6°, × 1.15 | sourced (values proposed) | cheshta bala, BPHS ch. 27 |
| `jyotish.positions.<G>.lon`, Sun | `sky.graha.<G>.combust`, `.brightness`, `.glow_colour` | within orb: × 0.4, halo 60% to Sun | sourced (factors proposed) | asta orbs, Surya Siddhanta ch. 9 |
| `jyotish.positions.Moon`, `.Sun` | `sky.moon.illumination`, `sky.moon.waxing`, `sky.graha.Moon.brightness` | `(1-cos e)/2`; `e<180`; × `(0.5+0.5 illum)` | sourced | tithi, Surya Siddhanta ch. 2; paksha bala |
| `jyotish.positions.RahuMean`, `.KetuMean`, `.RahuTrue` | `sky.graha.Rahu/Ketu.*`, `.node_style` | occulting ring 1.8°, halo 3°, true node tick | sourced | chaya grahas, BPHS ch. 3 |
| `jyotish.mahadasha` | `sky.light.key.*`, `sky.dasha.md_halo`, `sky.background.tint_amount` | lord's lustre from lord's natal place; halo 40°/0.35; tint 0.08 | sourced colour, proposed placement | OBJECTIVE s.4; Navagraha Stotra |
| `jyotish.mahadasha` without positions | `sky.light.key.dir` | Brihat Jataka compass direction at 30° | sourced | Brihat Jataka 2.5 |
| `jyotish.mahadasha` = Mars | `sky.light.key.flicker` | 0.15 | proposed | vidyut-kanti |
| `jyotish.antardasha` | `sky.dasha.ad_halo` | 22°, 0.22, lord's lustre | proposed | OBJECTIVE s.4 colour shifting |
| `jyotish.pratyantardasha` | `sky.dasha.pd_halo` | 10°, 0.15, 0.25 Hz | proposed | OBJECTIVE s.4 colour shifting |
| shared lords | `sky.dasha.ad_halo`, `sky.dasha.pd_halo` | merge into higher, +0.1 | proposed | |
| `jyotish.extra.current.pratyantardasha_window`, `jyotish.extra.pratyantardashas_in_current_ad` | `sky.dasha.pd_blend`, `sky.dasha.pd_next_lord` | smoothstep over last 15% | proposed | |
| `jyotish.extra.antardashas_in_current_md` | `sky.dasha.ad_blend`, `sky.dasha.ad_next_lord` | smoothstep over last 5% | proposed | |
| `jyotish.janma_nakshatra`, `jyotish.positions.Moon` | `sky.light.accent.*` | lord's lustre from the Moon, 0.30 | proposed | OBJECTIVE s.4 base colour |
| `jyotish.sade_sati_phase` (any phase) | `sky.saturn.arc`, `sky.saturn.ghost.visible` | signs `m-1..m+1` | sourced | Sade Sati doctrine, docs/modules/jyotish.md |
| `jyotish.sade_sati_phase` | `sky.saturn.veil`, `sky.saturn.sign_darkness`, `sky.saturn.albedo_lift` | section 8 table | proposed | Saturn krishna; lexicon bindings |
| `jyotish.dhaiya` | `sky.saturn.veil`, `sky.saturn.sign_darkness` | 0.08; 0.30 on `m+3` / `m+7` | proposed | |
| both `none` | `sky.saturn.*` | all 0, no ghost | proposed | |
| `sky.saturn.veil` | `sky.background.*`, `sky.dasha.saturation` | mix to `#15151c`; `1 - 0.4 veil` | proposed | |
| `jyotish.extra.saturn_transits` | `sky.saturn.phase_progress`, `sky.saturn.ghost.lon` | linear within the segment's sign | proposed | |
| clarity namespace | `sky.stars.count`, `sky.stars.seed` | `600 + 5400 clarity`; hash(birth_utc) | proposed | |
| scrubber | `sky.asof` and the as-of layer | natal layer fixed; lights and Saturn re-read | proposed | section 6 |
| `subject.birth.lat`, `.lon`, `.tz` (else `jyotish.extra.lat`, `.lon`, `.birth_local`) | `sky.observer` | `{lat, lon, tz}`; null when no place is known | proposed | owner, 2026-12-10: the time of day matches real life (section 6.1) |

## 12. What the engine does not output that this design uses or would use

| Needed | Used for | Today |
|---|---|---|
| Transit positions of all grahas at the as-of date | as-of ghosts of every graha, not only Saturn | only Saturn's sign relative to the Moon; the driver's `pos` call at `jd(asof)` would give them |
| MC, RAMC or local sidereal time | true dome orientation and the 10th point for dig bala | output since 2026-12-10 as `frame` (engine JSON, not the profile) |
| Ecliptic latitude of each graha | Moon up to ±5° off the ecliptic, the planets less | output since 2026-12-10 as `ecliptic_lat` (engine JSON, not the profile) |
| Speed in degrees per day | retrograde trail length, stationary grahas | only the `retro` boolean |
| Dates in the profile | crossfades, Saturn ghost, scrubber | dates are in the engine JSON, not among the 19 profile keys |
| Antardashas outside the running Mahadasha | scrubbing across a Mahadasha boundary | re-run with `--asof` |
| Birth-time confidence | how sharp the lagna dawn and frame should be (the ascendant moves about 15' per minute of birth time) | no field |
| Yogatara and background star catalogue | junction stars, star field | static data, not person-specific; not in the repo |

## 13. The Babylonian sky

The Babylonian reading complements the Jyotish one, and the gather holds both when both exist
(implementation_plan.md D7). The sky shows one of them: the reading with the higher fidelity of
those that can be drawn (`clarity.jyotish`, `clarity.babylonian`; a Jyotish chart needs
`jyotish.positions.Asc`), Jyotish on a tie, recorded as `sky.tradition` (rule 54). With full data
that is Jyotish. When the Babylonian reading leads, always so without a Jyotish chart,
`sky.mode = babylonian` (`maps/skybox.json` rules 43-53; implementation_plan.md section 2, Phase
4), and the two skies do not mix. The
cuneiform horoscopes have no ascendant, no houses and no lunar mansions
(docs/research/babylonian-sky/horoscopes.md 1.2), and no dasha periods, so this sky has no
lagna glow, no rim light, no nakshatra band, no dasha halos or dasha key light, and no Sade
Sati layer. The key light is the neutral one of section 9.

**Frame by input level** (`babylonian.extra.frame`):

| `frame_known` | `sky.frame.*` | `conventional` | `below_horizon_dim` | Rule | Status |
|---|---|---|---|---|---|
| `full` | `asc_lon`, `culmination_alt`, `asc_azimuth` from `ramc_deg`, `obliquity_deg`, `lat` and `zodiac.ayanamsa_deg` (`resolver/jy.py` `horizon_frame`, the same geometry as `modules/jyotish/jyotish.py` `frame()`); `mirror_x` false | false | 0.35 | 44 | sourced |
| `place` | as `full`, with `ramc_deg` the engine's conventional local noon, or the Sun's right ascension when it is null | true | 1.0 (the sky does not turn, so the noon horizon cannot say what is below it at the birth) | 45 | ruled (dimming) |
| `date` | `asc_lon` = the Sun's longitude (the Sun at the east point); `culmination_alt` = `clamp(90 - 32.54, 20, 80)` = 57.46, the mean frame of section 3 at Babylon's latitude, where the engine computes the calendar | true | 1.0 (no horizon) | 46 | ruled |

The `date` frame and the `place` frame's dimming 1.0 are ruled by the Babylonian council
(`docs/audit/babylonian-council/resolution.md` §2.3).

The east point is a frame reference, not an ascendant. `sky.day_birth` is set only for `full`
(rule 53); a conventional frame keeps the night dome. The real hour of section 6.1 (the world's day, golden
hour and night from the real Sun for `sky.observer`, rule 55) and the armillary dome are drawn in
this mode as in the chart mode; `sky.day_birth` and `sky.background.*` stay the birth sky's.

**Bodies** (rule 47): the seven of the horoscopes, `sky.graha.<Body>` for Moon, Sun, Jupiter,
Venus, Mercury, Saturn, Mars, with `god` and `name` (the horoscopes' writing). No Rahu, Ketu or
Asc. Colours are `tables.babylonian_bodies`: Mars is the "red star" (MUL Makrû, MUL ŠI.PA) in the
graha table's red, Jupiter MUL.BABBAR "the White Star" in white; no other colour is attested, so
the Sun, Moon, Venus, Mercury and Saturn reuse their graha colours (horoscopes.md 4). Sizes are
the graha sizes; brightness is uniform (1.0), as the Jyotish strengths have no Babylonian
counterpart. A planet with `babylonian.visibility.<Planet> = invisible` ("which had set, was
not visible") is drawn at brightness 0.35 with `visible` false (rule 48). The Moon's phase is
`babylonian.extra.moon` (rule 51).

**The Moon's uncertain sign** (rule 49). When `babylonian.extra.positions.<Body>.sign_uncertain`
is true (the Moon on a date-only reading), `sky.graha.<Body>.uncertain` is true,
`uncertain_arc = {start_lon, end_lon, signs}` is the body's `lon_range`, and
`uncertain_arc_deg` its length. The renderer draws the arc as a soft smear along the ecliptic and
the disc at reduced opacity.

**Band** (rule 50): twelve equal 30-degree segments from 0° of the Babylonian sidereal zodiac
(Britton 2010, SE mode 38), coloured from `tables.babylonian_signs` (key, Akkadian writing,
MUL.APIN constellation, gloss, land, colour, label_colour). No sign colours are attested; the signs
take the colour of their land in the Enūma Anu Enlil month-to-land scheme the engine uses for
eclipses (`modules/babylonian/data/lands.json`), in groups of three: Akkad (HiredMan, Lion, Pabilsag)
`#d9a441`, Elam (Stars, Furrow, GoatFish) `#6a90d4`, Amurru (Twins, Scales, GreatOne) `#e3d6b8`,
Subartu (Crab, Scorpion, Tails) `#b9714f`; neighbouring signs always belong to different lands. The
armillary reads the same table (`label_colour` for its labels). `sign_opacity` is 0.22 for
`babylonian.sun_sign`, 0.18 for the Moon's sign (0.13 for each of its two signs when uncertain),
0.08 otherwise, and is the band's fill weight: the renderer fills each segment with colour ×
`sign_opacity`, so the Sun's and the Moon's signs stand out. The colours and the fill weight are
ruled by the Babylonian council (`docs/audit/babylonian-council/resolution.md` §2.1). The equinox marker is
`(360 - zodiac.ayanamsa_deg) mod 360` (rule 52). The star seed hashes
`babylonian.extra.reading_utc`.

Engine fields read: `positions.<Body>.{lat, sign_uncertain, signs, lon_range}`,
`frame.{frame_known, ramc_deg, obliquity_deg, lat}`, `zodiac.ayanamsa_deg`,
`moon.{illuminated, waxing}`, `reading_utc`; profile keys `babylonian.positions.<Body>`,
`sun_sign`, `moon_sign`, `moon_sign_uncertain`, `visibility.<Planet>`.
