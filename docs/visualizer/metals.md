# Visualizer: the planetary metal sheen (`metal.*`)

How the seven grahas give the soul a metallic sheen, a different one for each metal, that shows
at the edges where light catches. This is one layer of the "Texture of the Soul" visualizer
([OBJECTIVE section 4](../OBJECTIVE.md)).

- Machine-readable map: [`modules/visualizer/maps/metals.json`](../../modules/visualizer/maps/metals.json)
- Shader: [`modules/visualizer/shaders/metal_sheen.glsl`](../../modules/visualizer/shaders/metal_sheen.glsl)
- Symbols read: `metal_lead`, `metal_tin`, `metal_iron`, `metal_gold`, `metal_copper`,
  `metal_quicksilver`, `metal_silver` and `nigredo`, `albedo`, `rubedo`, `viriditas`,
  `cauda_pavonis`, `sol_niger` in [`modules/symbols/lexicon/alchemy.json`](../../modules/symbols/lexicon/alchemy.json).

## 1. In one paragraph

Each of the seven planets owns its alchemical metal (Splendor Solis; Jung CW 14, held in the
lexicon as `sourced` bindings). The chart and the running dashas give each planet a score.
The scores become seven weights that sum to 1. The weights do not mix the seven metals into
one grey alloy. Instead they divide the surface into regions: a field of cells, each cell
assigned one metal, with the share of cells per metal equal to its weight. That field is also
pulled toward a curvature ladder in the Chaldean order, so lead settles into hollows and
silver and quicksilver run to the sharpest convex edges. Each metal is a physically based
conductor with its own reflectance, edge tint, roughness, grain and way of tarnishing. The
sheen is weighted by a grazing-angle rim and a crease/silhouette edge factor, so it reads as
light catching the edges of the form while the body's own material carries the faces.

## 2. The seven metals as materials

F0 is base reflectance at normal incidence, linear RGB. "Measured" values are the conductor
table in *Real-Time Rendering* 4th ed., Table 9.2, which takes them from Hoffman's *Physics
and Math of Shading* (stated from recall). Lead and tin are not in that table; their values
are estimates. Roughness is perceptual (alpha = r squared). Anisotropy is 0 (isotropic) to 1.
The F82 tint is the Hoffman / OpenPBR edge-tint multiplier on Schlick at about 82 degrees
(1 = plain Schlick).

| Metal | Planet | F0 (linear) | F0 basis | F82 tint | Rough | Rough tarnished | Aniso | Tarnish path (early → late, film reflectance) | Base tarnish | Tarnishability |
|---|---|---|---|---|---|---|---|---|---|---|
| Lead | Saturn | 0.63, 0.63, 0.66 | estimate from n ≈ 1.9, k ≈ 3.5 near 550 nm | 0.98, 0.98, 1.00 | 0.45 | 0.75 | 0.0 | grey oxide 0.30, 0.31, 0.33 → lexicon lead grey `#5b5e66` = 0.105, 0.112, 0.133 | 0.45 | 1.0 |
| Tin | Jupiter | 0.74, 0.74, 0.73 | estimate | 0.97, 0.97, 0.97 | 0.25 | 0.60 | 0.3 | 0.40, 0.40, 0.38 → dull grey 0.22, 0.22, 0.21 | 0.25 | 0.8 |
| Iron | Mars | 0.562, 0.565, 0.578 | measured | 0.92, 0.93, 0.95 | 0.35 | 0.85 | 0.5 | lexicon iron grey `#5a5c60` = 0.102, 0.107, 0.117 (dark oxide) → rust 0.22, 0.07, 0.03 | 0.35 | 1.0 |
| Gold | Sun | 1.000, 0.782, 0.344 | measured | 1.00, 0.94, 0.86 | 0.18 | 0.18 | 0.1 | none | 0.0 | 0.0 |
| Copper | Venus | 0.955, 0.638, 0.538 | measured | 1.00, 0.90, 0.86 | 0.22 | 0.70 | 0.2 | cuprite brown 0.35, 0.12, 0.07 → lexicon viriditas `#4a7c3a` = 0.068, 0.202, 0.042 | 0.30 | 1.0 |
| Quicksilver | Mercury | 0.781, 0.780, 0.778 | measured | 1.00, 1.00, 1.00 | 0.02 | 0.30 | 0.0 | grey dust skin 0.45 → 0.30 | 0.10 | 0.4 |
| Silver | Moon | 0.972, 0.960, 0.915 | measured | 0.99, 0.99, 0.98 | 0.15 | 0.45 | 0.15 | sulphide yellow-brown 0.45, 0.35, 0.20 → lexicon sol niger `#121212` = 0.006 | 0.30 | 1.0 |

How each one looks and what it means (meanings from the lexicon entries):

- **Lead (Saturn).** Soft and dull; a fresh cut shines and quickly greys. Broad, low highlight,
  no grain. The basest metal and the start of the work: Saturn, the nigredo, melancholy, the
  old king; it transforms into gold.
- **Tin (Jupiter).** Bright white with a faint crystalline grain (anisotropy 0.3). Weathers
  slowly to a grey skin. Jupiter's metal, the second rung of the ladder.
- **Iron (Mars).** Hard, forged, hammered: the strongest anisotropy (0.5), a streaked highlight.
  Dark oxide first, then orange rust. Martial, red with rust.
- **Gold (Sun).** Warm, saturated rim; faint beaten-leaf grain; never tarnishes (tarnishability 0,
  `sourced` from the lexicon: "the perfect metal that does not tarnish"). The goal of the work,
  the king, the red stone.
- **Copper (Venus).** Warm and malleable; browns to cuprite, then greens to verdigris. Venus'
  metal, tied to the greening (viriditas) and the peacock's tail of the Venus flask.
- **Quicksilver (Mercury).** Liquid mirror: roughness 0.02, isotropic, a pinpoint highlight; at
  most a thin grey dust skin. The common body of the philosophical Mercurius, darting and
  elusive.
- **Silver (Moon).** Cool and burnished; its sulphide film goes yellow, brown, then black. The
  moon's metal, the goal of the white work.

The lexicon's `values.colour` for each metal stays the symbol's swatch for legends and the
"explain this colour" view. The shader uses the physical F0 above; where a lexicon colour fits
a tarnish state (lead grey, iron grey, viriditas, sol niger) it is used for that state.

### Rahu and Ketu

The nodes have no metal in the sevenfold alchemical correspondence. They act in two ways:

1. **Their weight goes to their dispositor.** When Rahu or Ketu runs a dasha, its points go to
   the lord of the sign the node occupies (`jyotish.positions.RahuMean` / `KetuMean`), as
   Parashari practice reads the nodes through their dispositor.
2. **They change the surface, not the metal mix.**
   - **Rahu → `metal.smoke`:** a smoky thin film over every metal, darkening the sheen and adding
     tempering colours that shift with the view angle (Rahu the eclipser, smoky in the Parashari
     description of the grahas).
   - **Ketu → `metal.fleck`:** the sheen breaks into sparse, brighter glints (Ketu, the headless
     node of separation).
   - Both are `(3·[MD] + 2·[AD] + 1·[PD]) / 6` for the node, so a Rahu Mahadasha gives
     `smoke = 0.5`, Rahu–Rahu–Rahu gives 1.

## 3. Which planets drive how much of each metal

### 3.1 Inputs

| Input | Exists today | Where |
|---|---|---|
| Sign of each graha | yes | `jyotish.positions.<graha>.lon` (sign = floor(lon / 30)) and `.sign_pos` |
| Degree within sign | yes | `lon mod 30` |
| Retrograde | yes | `jyotish.positions.<graha>.retro` |
| Lagna | yes | `jyotish.lagna` |
| Moon sign | yes | `jyotish.moon_sign` |
| Running MD / AD / PD lords | yes | `jyotish.mahadasha`, `jyotish.antardasha`, `jyotish.pratyantardasha` |
| Sade Sati / Dhaiya | yes | `jyotish.sade_sati_phase`, `jyotish.dhaiya` |
| Node signs | yes | `jyotish.positions.RahuMean`, `jyotish.positions.KetuMean` |
| Sign lords | needs computing | table below (BPHS) |
| Dignity (exalted / moolatrikona / own / debilitated) | needs computing | table below (BPHS ch. 3) |
| Combustion | needs computing | Sun distance from the two `lon` values, orbs below |
| Active symbols | needs computing | `symbol.active` is defined, but binding evaluation is not built yet ([symbols.md §4](../modules/symbols.md)) |

### 3.2 Formula

For each of the seven planets p:

```
S(p) = ( 0.5
       + 3.0 · [MD lord = p] + 2.0 · [AD lord = p] + 1.0 · [PD lord = p]
       + 2.0 · [lagna lord = p] + 1.5 · [Moon-sign lord = p]
       + (p = Saturn ? sadeSati : 0) )
       × dignityFactor(p) × (retro(p) ? 1.15 : 1) × (combust(p) ? 0.7 : 1)

metal.weight.<metal of p> = S(p) / Σ_q S(q)
```

- A Rahu or Ketu dasha lord is first replaced by its dispositor.
- `sadeSati`: peak 2.0; rising or setting 1.5; dhaiya (4th or 8th) 0.75; none 0.
- `dignityFactor`: exalted 1.5, moolatrikona 1.35, own 1.25, other 1.0, debilitated 0.6.
- Retrograde ×1.15 follows chesta bala, which counts a retrograde graha as strong. The same
  rule turns that metal's grain 90° (`metal.aniso_angle.<m> = π/2`), so a retrograde planet's
  highlight runs across the form instead of along it.
- Combust: within the orb of the Sun (table below), ×0.7.
- The base 0.5 keeps a trace of every metal on every soul. With nothing running and no dignity,
  each metal still has 0.5 / (sum) of the surface.

### 3.3 Tables (sourced, Parashari tradition)

Sign lords (BPHS): Mesha Mars, Vrishabha Venus, Mithuna Mercury, Karka Moon, Simha Sun,
Kanya Mercury, Tula Venus, Vrischika Mars, Dhanu Jupiter, Makara Saturn, Kumbha Saturn,
Meena Jupiter.

Dignity (BPHS ch. 3; degrees within the sign; checked in this order: exalted, debilitated,
moolatrikona, own, other):

| Graha | Exalted | Debilitated | Moolatrikona | Own |
|---|---|---|---|---|
| Sun | Mesha | Tula | Simha 0–20 | Simha |
| Moon | Vrishabha 0–3 | Vrischika | Vrishabha 3–30 | Karka |
| Mars | Makara | Karka | Mesha 0–12 | Mesha, Vrischika |
| Mercury | Kanya 0–15 | Meena | Kanya 15–20 | Mithuna, Kanya |
| Jupiter | Karka | Makara | Dhanu 0–10 | Dhanu, Meena |
| Venus | Meena | Kanya | Tula 0–15 | Vrishabha, Tula |
| Saturn | Tula | Mesha | Kumbha 0–20 | Makara, Kumbha |

Combustion orbs (Surya Siddhanta, as used in Parashari manuals), direct / retrograde:
Moon 12, Mars 17, Mercury 14 / 12, Jupiter 11, Venus 10 / 8, Saturn 15.

### 3.4 Worked examples

From the engine's real run (birth 1990-01-01 12:00 America/Los_Angeles, 47.6 N 122.3 W),
computed with the formula above:

| | A: as of 2026-12-10 | B: as of 1991-01-01 |
|---|---|---|
| Running | Saturn–Mars–Saturn; Sade Sati setting | Rahu–Ketu–Rahu (Rahu in Makara → Saturn, Ketu in Karka → Moon); Sade Sati rising |
| Notes | Saturn combust (4.5° from the Sun); Mars in own sign; Mercury, Jupiter, Venus retrograde | same natal notes |
| lead / tin / iron | 0.392 / 0.215 / 0.233 | 0.407 / 0.223 / 0.048 |
| gold / copper / quicksilver / silver | 0.037 / 0.043 / 0.043 / 0.037 | 0.039 / 0.045 / 0.045 / 0.194 |
| `metal.smoke` / `metal.fleck` | 0 / 0 | 0.667 / 0.333 |

Soul A is a lead body with tin and iron veins, iron bright (Mars running and in its own sign),
tin's grain turned by Jupiter's retrograde. Soul B is lead and tin with a silver rim, under a
smoky film broken into glints.

## 4. Tarnish and polish

```
metal.tarnish.<m> = clamp( base(m)
                         + 0.30 · [debilitated] − 0.20 · [exalted, moolatrikona or own]
                         + 0.15 · [combust]
                         − 0.25 · active(p)
                         + G
                         (+ 0.25 for copper if symbol.active has viriditas), 0, 1 ) × tarnishability(m)

active(p) = min(1, [MD = p] + 0.66·[AD = p] + 0.33·[PD = p])        a metal in use is kept polished
G = Sade Sati: peak 0.15, rising / setting 0.08, dhaiya 0.04
  + symbol.active: nigredo +0.20, sol_niger +0.15, albedo −0.20, rubedo −0.10
```

`base` and `tarnishability` are in the metals table (gold 0 / 0, so gold is always bright).
In the shader, tarnish `t` moves each metal:

- F0 from the polished value toward the film colour (early colour up to t = 0.35, then toward
  the late colour), and the F82 tint toward 1;
- roughness from `rough` to `rough tarnished`;
- anisotropy toward 0 (the film hides the grain).

So copper at t = 0.4 reads brown, at t = 1 green; iron goes dark, then rust; silver goes
yellow-brown, then black; lead and tin go flat grey; quicksilver only dims a little.

## 5. The edge shader

### 5.1 Where the sheen shows

```
rim  = (1 − N·V)^metal.rim_power                       grazing angles
mask = metal.rim_floor + (1 − metal.rim_floor) · max(rim, edge · metal.edge_gain)
```

`edge` is 0 on flat areas and 1 on creases and silhouettes. Use a baked per-vertex value when
the form has one, or `metalEdge(N, scale)` (screen-space `fwidth` of the normal). Light catches
the edge through the specular lobe itself (N·L, the half-vector and the Fresnel term all peak
toward grazing), so a light behind and to the side of the form gives the brightest sheen.

### 5.2 Distributing the metals over the surface

Averaging seven conductors gives one grey. Instead, each fragment draws a selection value `u`
and the metals take up the interval [0, 1) end to end, in the Chaldean order (lead, tin, iron,
gold, copper, quicksilver, silver), each as wide as its weight:

```
u = mix(cellHash, curvatureRank, metal.band_mix)          curvatureRank = 0.5 + 0.5 · curvature
```

- `cellHash` is a uniform random number per Voronoi cell of the object-space position
  (`metal.cell_scale` cells per unit), so with `band_mix = 0` each metal holds its weight's
  share of cells.
- `curvatureRank` runs from concave (0) to convex (1). With `band_mix = 1` the metals become
  bands: lead in the hollows, then tin, iron, gold, copper, and quicksilver and silver on the
  sharpest convex edges. The default 0.35 keeps the regions but pulls heavy metals down and
  quick ones up.
- Interval edges are soft (`metal.band_soft`), and the coverages telescope, so they always sum
  to 1. A zero-weight metal covers nothing.
- The two nearest cells are evaluated and blended over `metal.cell_blend` at their border.
- The field drifts slowly (`metal.drift`) so the veins move across the form over time.

Curvature comes from a baked attribute, or from `metalCurvature(N, P, scale)`, which reads the
screen-space derivatives of world-space normal and position (positive on convex surfaces).

### 5.3 Shading model per metal

- Anisotropic GGX distribution with height-correlated Smith visibility.
- Fresnel: Schlick with the F82-tint correction, `F(μ) = Schlick(μ) − a·μ·(1 − μ)^6`, with `a`
  set so F at μ = 1/7 equals `f82 · Schlick(1/7)`. Gold and copper get a warmer, deeper rim;
  iron a slightly cooler one.
- Grain direction: the surface tangent rotated by `metal.aniso_angle.<m>`.
- Sky reflection at the rim: `F(N·V) · envRim · metal.env_gain · (1 − roughness)`, where
  `envRim` is the sky map's horizon radiance.
- Clarity: roughness × `mix(1.6, 1.0, metal.clarity_input)`, so a low-fidelity soul has broad,
  soft highlights and a high-fidelity one has sharp sheen.
- Rahu smoke: multiplies the sheen by `mix(1, 0.35 · film + 0.1, smoke)`, where `film` is a cosine
  rainbow of N·V (thin-film tempering colours).
- Ketu fleck: keeps only glint cells (`metal.fleck_scale` per unit) whose hash exceeds
  `0.85 · fleck`, brightened by `1 + 1.5 · fleck`.

### 5.4 Blending with the body

The sheen is a layer over the soul's non-metal body, whose material belongs to the form layer.
The shader returns the added radiance and an attenuation for the body:

```
final = bodyRadiance · bodyAtten + metalSheen(...)
bodyAtten = 1 − clamp(Σ coverage_m · luminance(F_m(N·V)) · mask · metal.coverage, 0, 1)
```

Where the sheen is strong (a bright metal at a grazing edge), the body gives way; on faces
turned to the viewer the body shows through, with `metal.rim_floor` of the sheen over it.

### 5.5 Function

`metal_sheen.glsl` (GLSL ES 3.00) defines:

```glsl
vec3 metalSheen(vec3 N, vec3 T, vec3 V, vec3 L, vec3 lightRadiance, vec3 envRim,
                vec3 pObj, float curvature, float edge, float time,
                MetalMaterial m[METAL_COUNT], MetalGlobals g, out float bodyAtten);
float metalCurvature(vec3 N, vec3 P, float scale);
float metalEdge(vec3 N, float scale);
```

`MetalMaterial` holds one metal's table row plus its `metal.weight`, `metal.tarnish` and
`metal.aniso_angle`. `MetalGlobals` holds the scalar `metal.*` parameters. Upload in the order
of `tables.metal_order`. For more lights, call once per light and add the results; use the
`bodyAtten` from the key light.

The shader was compiled, linked and rendered in headless Chromium (WebGL2, SwiftShader) with
the default parameters, worked examples A and B, and each metal alone at tarnish 0 and 1.

## 6. Parameters

| Parameter | Range | Default | Meaning |
|---|---|---|---|
| `metal.weight.<m>` (7) | 0–1, sum 1 | 1/7 each | Share of the surface each metal holds |
| `metal.tarnish.<m>` (7) | 0–1 (gold 0; quicksilver ≤ 0.4) | base × tarnishability | Polish (0) to full tarnish (1) |
| `metal.aniso_angle.<m>` (7) | 0 or π/2 | 0 | Grain direction; π/2 when the planet is retrograde |
| `metal.smoke` | 0–1 | 0 | Rahu thin film |
| `metal.fleck` | 0–1 | 0 | Ketu glints |
| `metal.fleck_scale` | 10–200 | 60 | Glint cells per unit |
| `metal.intensity` | 0–4 | 1.0 | Overall sheen gain |
| `metal.rim_power` | 1–8 | 3.0 | Thinness of the grazing rim |
| `metal.rim_floor` | 0–1 | 0.08 | Sheen on faces turned to the viewer |
| `metal.edge_gain` | 0–4 | 1.5 | Gain on the crease / silhouette factor |
| `metal.env_gain` | 0–2 | 0.6 | Sky reflection at the rim |
| `metal.coverage` | 0–1 | 0.85 | How much of the body the sheen takes over |
| `metal.band_mix` | 0–1 | 0.35 | Cell regions (0) vs curvature bands (1) |
| `metal.band_soft` | 0–0.2 | 0.03 | Soft boundary between metals |
| `metal.cell_scale` | 0.5–20 | 3.0 | Regions per unit |
| `metal.cell_blend` | 0–0.5 | 0.12 | Blend across a region border |
| `metal.drift` | 0–0.2 | 0.02 | Region scroll, units per second |
| `metal.clarity_input` | 0–1 | 1.0 | Clarity read from the clarity map |
| `metal.weight_lerp_seconds` | 0–10 | 1.5 | Glide time when values change |

## 7. Reading other layers

The metal layer defines only `metal.*`. It reads:

- **clarity:** the clarity map's 0–1 sharpness value into `metal.clarity_input`.
- **sky:** the sky map's horizon radiance into the shader's `envRim`.
- **motion:** the motion map's tempo scale multiplies `metal.drift` (1 if none is given).
- **form:** the body material and its radiance (`bodyRadiance` above), the mesh normal, tangent
  and, when the form layer bakes them, curvature and edge attributes.

## 8. Mapping table

| Profile key | Scene parameter | Rule | Status | Basis |
|---|---|---|---|---|
| (correspondence) | `metal.weight.<m>` | metal m is read from its planet: lead Saturn, tin Jupiter, iron Mars, gold Sun, copper Venus, quicksilver Mercury, silver Moon | sourced | Splendor Solis planetary flasks; Jung CW 14; lexicon `metal_*` |
| (all) | `metal.weight.<m>` | S(p) starts at 0.5; weights = S / ΣS | proposed | every chart holds all seven grahas |
| `jyotish.mahadasha` | `metal.weight.<m>` | +3.0 to the lord's S (nodes → dispositor) | proposed | lexicon binding `metal_*` on `jyotish.mahadasha` (sourced link); points this project's |
| `jyotish.antardasha` | `metal.weight.<m>` | +2.0 to the lord's S | proposed | lexicon binding on `jyotish.antardasha`; points this project's |
| `jyotish.pratyantardasha` | `metal.weight.<m>` | +1.0 to the lord's S | proposed | extends the lexicon's MD / AD bindings one level |
| `jyotish.lagna` | `metal.weight.<m>` | +2.0 to the lagna lord's S | proposed | lagna lord rules the body; sign lords BPHS |
| `jyotish.moon_sign` | `metal.weight.<m>` | +1.5 to the Moon-sign lord's S | proposed | second reference point of a reading; sign lords BPHS |
| `jyotish.sade_sati_phase`, `jyotish.dhaiya` | `metal.weight.lead` | Saturn S + 2.0 peak, 1.5 rising / setting, 0.75 dhaiya | proposed | lexicon `metal_lead` bindings (a time under lead) |
| `jyotish.positions.<p>.lon` | `metal.weight.<m>` | S × 1.5 / 1.35 / 1.25 / 1.0 / 0.6 by dignity | proposed (table sourced) | BPHS ch. 3 dignity table |
| `jyotish.positions.<p>.retro` | `metal.weight.<m>`, `metal.aniso_angle.<m>` | S × 1.15; grain turned π/2 | proposed | chesta bala (BPHS) |
| `jyotish.positions.<p>.lon`, `jyotish.positions.Sun.lon` | `metal.weight.<m>`, `metal.tarnish.<m>` | combust: S × 0.7, tarnish + 0.15 | proposed (orbs sourced) | Surya Siddhanta orbs |
| `jyotish.positions.RahuMean`, `jyotish.positions.KetuMean` | `metal.weight.<m>` | node dasha points go to the dispositor | proposed | Parashari reading of nodes through their dispositor |
| `jyotish.mahadasha/antardasha/pratyantardasha` = Rahu | `metal.smoke` | (3·MD + 2·AD + 1·PD) / 6 | proposed | Rahu the eclipser, smoky (BPHS ch. 3) |
| `jyotish.mahadasha/antardasha/pratyantardasha` = Ketu | `metal.fleck` | (3·MD + 2·AD + 1·PD) / 6 | proposed | Ketu, the headless node of separation |
| (metal identity) | `metal.tarnish.gold` | always 0 | sourced | lexicon `metal_gold` (Splendor Solis; Jung CW 14) |
| `jyotish.positions.<p>`, running lords | `metal.tarnish.<m>` | base + 0.30 deb − 0.20 strong + 0.15 combust − 0.25 active + G, × tarnishability | proposed | how each metal weathers; a metal in use stays polished |
| `jyotish.sade_sati_phase`, `jyotish.dhaiya` | `metal.tarnish.<m>` | G + 0.15 peak, 0.08 rising / setting, 0.04 dhaiya | proposed | lexicon `nigredo` bound to Sade Sati, ruled by Saturn and lead |
| `symbol.active` ∋ nigredo / sol_niger / albedo / rubedo | `metal.tarnish.<m>` | G + 0.20 / + 0.15 / − 0.20 / − 0.10 | proposed | lexicon: blackening, black sun, washing, final fire |
| `symbol.active` ∋ viriditas | `metal.tarnish.copper` | + 0.25 | proposed | lexicon `viriditas` names the verdigris of copper |
| `symbol.active` ∋ cauda_pavonis | `metal.smoke` | max(smoke, 0.3) | proposed | lexicon `cauda_pavonis`: the play of colours under Venus |
| clarity map | `metal.clarity_input` | roughness × mix(1.6, 1.0, clarity) | proposed | OBJECTIVE §4: clarity follows profile fidelity |
| sky map | (shader `envRim`), `metal.env_gain` | rim reflects the sky × 0.6 | proposed | metals mirror their surroundings at grazing angles |
| motion map | `metal.drift` | 0.02 × tempo scale | proposed | regions move in step with the soul's motion |
| (lexicon order) | `metal.band_mix` | 0.35; intervals in Chaldean order, concave → convex | proposed | lexicon `precedes` / `follows` (Splendor Solis flask order) |
| (any change) | all `metal.*` | glide over 1.5 s | proposed | dasha steps read as a turn of the surface |
