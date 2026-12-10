# Visualizer: forms (`form.*`)

Design for the shapes the soul attempts in 3D. It answers the owner's question: how the alchemical symbols and Dante's spirits shape what the soul tries to manifest. The rendered soul (OBJECTIVE section 4) is one object. This document gives that object its vocabulary of forms and the rule that picks forms for a profile. How the object moves and fluctuates between forms belongs to `motion.*`. Colour of the sky and palette belongs to `sky.*`, the finish of metals to `metal.*`, and resolution to `clarity.*`. Forms read those namespaces where noted; they do not define them.

Machine-readable twin: [`modules/visualizer/maps/forms.json`](../../modules/visualizer/maps/forms.json). Every symbol id below exists in the lexicon (`modules/symbols/lexicon/`). Every choice here is a proposal for the owner to tune.

## 1. How the traditions shape the soul

Each tradition in the lexicon brings its own kind of shape.

- **Alchemy gives the soul a body and a laboratory.** The soul is matter in a vessel that undergoes operations. Several of its kinds map onto rendering roles. A **substance** is the solid. An **operation** is a deformation applied to that solid (calcination erodes it, solution melts it, separation cuts it, conjunction joins two bodies). A **stage** is the state of its surface (black, white, yellow, red). A **vessel** is a surface of revolution around it. The **seven metals** and **seven planets** are signs it carries: the traditional glyphs, built from circle, crescent, cross and arrow and extruded into relief.
- **The elements are the Platonic solids.** The Timaeus, recorded in the lexicon under `descartes_regular_solids`, gives fire the tetrahedron, air the octahedron, water the icosahedron and earth the cube, and gives the fifth solid, the dodecahedron, to the cosmos. Here the fifth is the quintessence. The lexicon also pairs Edinger's operations with elements through `echoes` (calcinatio with fire, solutio with water, sublimatio with air, coagulatio with earth). So each of those operations pulls the base toward its element's solid: calcination sharpens the form toward the tetrahedron, coagulation sets it toward the cube.
- **Descartes (Aczel) gives the rule for changing solids.** V - E + F = 2 holds for every convex polyhedron. A morph from one solid to another passes through truncations and duals (cube to octahedron, dodecahedron to icosahedron), so the count holds at every step. Kepler's nesting (`descartes_kepler_mysterium`) gives the one construction in which all five solids are present at once.
- **Jung's figures are bodies with attributes.** The anima, the animus, the shadow, the syzygy, the Self, the rebis, the king and the queen are never character models. Each is an abstract solid: a lathe, a capsule, a Platonic solid or an assembly. It carries attributes from a fixed vocabulary (veil, crown, halo, wings, second head, lamp, wreath, cowl, mask) and takes a pose (upright, recumbent, bowed, placed ahead, pressing). Stage spreads blend four constructions per figure.
- **Dante gives places, a path, and guides.** The Commedia is mostly geography: a funnel of nine rings, a mountain of seven ledges, nine nested spheres, a rose. These become **settings** behind the form. The poem is a journey, and the journey becomes a **track** the form sits on. Dante's guides and spirits are figures placed relative to the form: Virgil ahead with a lamp, Beatrice above, Bernard still and bowed toward the centre, the beasts pressing in from three sides, Geryon spiralling down.
- **The Chymical Wedding gives a seven-day path and a chain of vessels** (golden globe, egg, bird, two small figures). Both use the same grammar.
- **The media traditions (FMAB, Castlevania) are later readings of the same family.** The Gate is a setting, Truth is the primary's flat silhouette, and the series Rebis is two bodies stitched rather than grown together. They enter through `echoes` and use the same grammar.

The soul shown for a profile is therefore:

1. a primary form, with up to three secondary forms it is pulled toward;
2. deformed by the operations active for the profile;
3. surfaced by its stage;
4. carrying the signs of its metals and planets and the attributes of its figures;
5. held in a vessel;
6. set in a place;
7. sitting at a position on an ordered track.

## 2. Form grammar

### 2.1 Layer stack and evaluation order

The renderer evaluates one signed distance field for the soul and draws its setting and vessel around it:

```
setting      form.setting        large lathe or repeated field behind the form (in front of sky.*)
vessel       form.vessel         shelled lathe (onion 0.02) around the form, opacity, closure
base         form.primary        primitive; blended with form.attempts by motion.*
  layers     form.layers         core (Primitive), shell (Compensation), veneer (Modification)
  symmetry   form.symmetry       domain fold or repetition, strength form.conformity
  deform     form.deformations   up to 3 operators, applied in list order
  shape      form.facet, form.extroversion, form.cohesion, form.grain, form.union, form.polarity
attributes   form.attributes     unioned onto the base after deformation
companions   form.companions     guides drawn as small forms 0.8 ahead on the track
glyphs       form.glyphs         extruded 2D signs: inscribed (subtracted 0.02), plinth, orbit, floor, crown
shadow       form.shadow         dark offset copy of the deformed base
surface      form.surface        stage treatment, colour bands (colours from symbol values)
```

In pseudo-GLSL:

```
float soul(vec3 p) {
  p = fold(p, symmetry, conformity);                 // Cn / Dn / T / O / I fold, blended by conformity
  float d = mix_attempts(p);                         // motion.* blends form.attempts; form gives each SDF
  d = layers(d, p);                                  // core, shell (onion), veneer (onion)
  d = shape(d, p, facet, extroversion, grain);       // facet: normal quantisation toward the base solid
  for (op in deformations) d = apply(op, d, p);      // erode, melt, split, union, facet, rise ...
  d = opSmoothUnion(d, attributes(p), 0.05);
  d = opSmoothSubtract(d, glyphs_inscribed(p), 0.01);
  return d;
}
```

Primitives are the standard signed-distance set: sphere, ellipsoid, capsule, torus, box, cone, cylinder, the five Platonic solids (as intersections of face half-spaces), revolution of a 2D profile (lathe), extrusion of a 2D glyph, metaballs (smooth union of spheres) with fbm displacement for blobs. Operators: smooth union, subtraction and intersection (k), onion (shell), elongate, twist, bend, polar repeat, mirror, displacement, domain warp, and Voronoi crack subtraction.

### 2.2 What each kind contributes

Every lexicon `kind` has a role and a contribution. A symbol uses its kind's default when the forms table gives nothing more specific.

| Kind | Role | Contributes | Geometry | Writes | When not primary |
|---|---|---|---|---|---|
| `substance` | base | the solid the soul is made of | a signed-distance body: blob (metaballs plus fbm), a Platonic solid, a lathe, or an extruded glyph for metals | `form.base.primitive`, `form.base.solid`, `form.glyphs` | inscribed: its glyph is cut into the primary's surface, or a small copy orbits it |
| `figure` | base | an abstract body with attributes, never a character model | body primitive (lathe, capsule, Platonic solid or assembly) plus attributes from the attribute vocabulary, plus a pose (upright, recumbent, bowed, ahead, pressing, orbiting) | `form.base.primitive`, `form.attributes`, `form.figure_stage` | its attributes transfer to the primary (a crown, a veil, wings) at strength proportional to score; guides stand ahead on the track |
| `body` | base | a celestial or made body | sphere or assembly carrying the planet's glyph in relief and one signature attribute (Saturn's ring, Jupiter's bands, the sun's rays) | `form.base.primitive`, `form.glyphs` | an orbiting small sphere with its glyph, on the planetary ladder's radius for its rank |
| `stage` | surface | the state the whole form is in | surface treatment (albedo, roughness, translucency, emission) plus one global deformation (sinking, rising, fusing); no new solid | `form.surface`, `form.track.position` | stages are never primary; the highest-scoring stage, or the station at the track position, owns form.surface |
| `operation` | deformation | an operator applied to the primary's distance field | SDF operator with an amount a in 0..1: erode, melt, split, smooth-union pair, facet, rise, bubble, replicate, front, drip, vortex; Edinger's four elemental operations also bias the base toward their element's Platonic solid | `form.deformations` | up to three apply, in track order (operators do not commute) |
| `principle` | base or deformation | either an elemental solid (the four elements, sulphur, salt, mercurius) or a rule that rearranges the form (mirror, triad, alternation, conservation) | Platonic solid with glyph, or an arrangement/symmetry operator | `form.base.solid`, `form.deformations`, `form.symmetry` | elemental principles become secondary attractors; rule principles apply as deformations |
| `place` | setting | the spatial structure behind and around the form | large lathe or repeated field: funnel, mountain, nested spheres, forest lattice, tower, void; drawn in front of the sky | `form.setting` | one setting at a time; a track's realm wins over an isolated place |
| `number` | deformation | a count and a symmetry order | domain repetition: polar repeat (C_n), dihedral fold (D_n), ring stack (n concentric rings), phyllotaxis (n points), or a polyhedral group (T, O, I) | `form.symmetry` | the highest-scoring number sets form.symmetry.order; form.conformity decides how strictly the primary obeys it |
| `colour` | surface | banded or layered colour on the form | strata, braids or stacked slabs in the listed colours | `form.surface` | adds bands to form.surface |
| `event` | deformation | a one-shot change; the form records the event's peak shape, motion supplies the timing | one-shot operator: cut, prick, inflate, shatter, beam, gust, freeze | `form.deformations` | applies at amount 1 at its track station, 0 elsewhere |
| `emblem` | base or surface | a sign: either a composite emblem body or a glyph inscribed on the form | extruded 2D glyph (rings, segments, crescents, triangles) or an emblem assembly (ouroboros, tree, sun with rays) | `form.glyphs`, `form.base.primitive` | inscribed on the primary's surface, or placed under it as a plinth or floor glyph |
| `vessel` | vessel | the enclosure the form is held in | surface of revolution from a profile of (r, y) points, shelled (onion 0.02) and given an opacity; some vessels are assemblies (tower, castle, armour) | `form.vessel` | up to two nest (athanor around the vas); the vessel is always drawn around the primary, never as the primary |

Roles in the forms table are `base`, `deformation`, `surface`, `vessel` and `setting`. Numbers are deformations, because a count is a domain repetition. Principles are either `base` (the elements, sulphur, salt, mercurius) or `deformation` (mirror, triad, alternation, conservation, contrapasso). Emblems are either `base` (ouroboros, tree, sun) or `surface` (a sign inscribed on the form).

### 2.3 Platonic solids, elements and Euler's formula

| Solid | V | E | F | V - E + F | Faces | Group | Dual | Lexicon element | Kepler shell |
|---|---|---|---|---|---|---|---|---|---|
| tetrahedron | 4 | 6 | 4 | 2 | triangle | Td | tetrahedron | `element_fire` | between Jupiter and Mars |
| cube | 8 | 12 | 6 | 2 | square | Oh | octahedron | `element_earth` | between Saturn and Jupiter |
| octahedron | 6 | 12 | 8 | 2 | triangle | Oh | cube | `element_air` | between Venus and Mercury |
| icosahedron | 12 | 30 | 20 | 2 | triangle | Ih | dodecahedron | `element_water` | between Earth and Venus |
| dodecahedron | 20 | 30 | 12 | 2 | pentagon | Ih | icosahedron | `quintessence` | between Mars and Earth |

- **Facet.** `form.facet` blends the base's own normal toward the nearest face normal of `form.base.solid`. At 1 the base is the solid; at 0 it is smooth.
- **Morphs between solids** keep V - E + F = 2 at every step (`descartes_polyhedron_formula`). Tetrahedron to octahedron goes through the truncated tetrahedron. Cube to octahedron goes through the cuboctahedron. Icosahedron to dodecahedron goes through the icosidodecahedron. Motion picks the speed; the form supplies the intermediate solids.
- **Kepler nesting** (`descartes_kepler_mysterium`) is the one construction that holds all five solids at once. It is used when that symbol is primary, and as the recursion pattern when `form.depth` is 4 or more and `descartes_regular_solids` is active.

### 2.4 Glyphs: the traditional signs as constructions

Each glyph is drawn in a unit box [-1, 1]^2, with stroke width 0.12, as a union of 2D distance primitives: ring, disk, segment, arc, crescent (disk minus offset disk), and triangle outline. It is extruded to depth 0.25. An inscribed glyph is subtracted 0.02 into the surface. A plinth glyph is extruded under the figure. An orbiting glyph sits on a small sphere that circles the form at the radius of its rank on the planetary ladder.

| Glyph | Sign | Construction (unit box, stroke 0.12) |
|---|---|---|
| `sol` | gold, the sun | ring c(0,0) r 0.8; disk c(0,0) r 0.15 |
| `luna` | silver, the moon | crescent: disk c(0,0) r 0.8 minus disk c(0.35,0.1) r 0.7 (horns open to +x) |
| `mercury` | quicksilver, Mercury, mercurius | crescent c(0,0.78) r 0.3, horns up; ring c(0,0.15) r 0.38; segment (0,-0.23)-(0,-0.95); segment (-0.3,-0.62)-(0.3,-0.62) |
| `venus` | copper, Venus | ring c(0,0.35) r 0.45; segment (0,-0.1)-(0,-0.95); segment (-0.35,-0.55)-(0.35,-0.55) |
| `mars` | iron, Mars | ring c(-0.2,-0.2) r 0.5; segment (0.15,0.15)-(0.75,0.75); segment (0.75,0.75)-(0.35,0.75); segment (0.75,0.75)-(0.75,0.35) |
| `jupiter` | tin, Jupiter | arc c(-0.3,0.3) r 0.4 from 60 to 270 degrees (the hook); segment (-0.7,-0.1)-(0.7,-0.1) joined to the hook's end; segment (0.3,0.6)-(0.3,-0.9) |
| `saturn` | lead, Saturn | segment (-0.2,0.95)-(-0.2,-0.2); segment (-0.55,0.6)-(0.15,0.6); arc c(0.15,-0.2) r 0.35 from 180 to 360 degrees; segment (0.5,-0.2)-(0.35,-0.9) (the sickle's tail) |
| `fire` | element fire | triangle outline, apex up, side 1.6 |
| `water` | element water | triangle outline, apex down, side 1.6 |
| `air` | element air | triangle outline, apex up, side 1.6; segment (-0.55,0.05)-(0.55,0.05) |
| `earth` | element earth | triangle outline, apex down, side 1.6; segment (-0.55,-0.05)-(0.55,-0.05) |
| `sulphur` | sulphur | triangle outline, apex up, side 1.0, centre (0,0.35); segment (0,-0.15)-(0,-0.95); segment (-0.35,-0.55)-(0.35,-0.55) |
| `salt` | salt | ring c(0,0) r 0.8; segment (-0.8,0)-(0.8,0) |
| `stone` | the philosophers' stone, squared circle (Maier, Atalanta Fugiens, emblem 21) | ring r 1.0; triangle inscribed in it; square inscribed in the triangle; ring inscribed in the square |
| `quintessence` | the fifth (this design's construction; the tradition has no single sign) | pentagram inscribed in ring r 0.8 |
| `ouroboros` | the tail-eater | ring c(0,0) r 0.75 whose stroke tapers from 0.2 to 0.04; disk c(0.75,0) r 0.16 overlapping the thin end (the head) |
| `cross` | cross of the seal | segment (0,0.9)-(0,-0.9); segment (-0.6,0.3)-(0.6,0.3) |
| `rose` | rose | polar rose r = 0.8 cos(2 theta), filled |
| `rose_cross` | rose cross | cross; polar rose r = 0.3 cos(2.5 theta) at the crossing |
| `p_mark` | P of peccatum | segment (-0.3,0.8)-(-0.3,-0.8); arc c(-0.3,0.4) r 0.4 from -90 to 90 degrees |
| `dots` | figurate numbers | triangular arrangement of 1, 3, 6, 10 disks r 0.05 |
| `question` | Quod vitae sectabor iter? | arc c(0,0.4) r 0.35 from 160 to -60 degrees; segment (0.1,0.1)-(0,-0.3); disk c(0,-0.7) r 0.08 |
| `transmutation_circle` | the series' array | ring r 0.95; hexagram (two triangles) inscribed; ring r 0.4 |
| `pentagram` | alkahestry array | pentagram; ring r 0.9 |
| `flamel` | serpent on a cross, crowned and winged | cross; sine-wave stroke wound on the vertical; three-point crown above; two wing arcs |

### 2.5 Numbers to symmetry

| Number | Operator | Group | Lexicon symbols |
|---|---|---|---|
| 1 | none | C1 | `descartes_cogito` (one point) |
| 2 | mirror or two-body pair | sigma, C2 | `separatio`, `syzygy`, `rebis`, `descartes_est_et_non` |
| 3 | polar repeat 3 or triangle arrangement | D3 | `tria_prima`, `dante_number_three`, `dante_three_beasts`, `dante_three_circles`, `castlevania_trinity` |
| 1-2-3-4 | split, mediate, enclose | C1, C2, D3, SO(3) shell | `axiom_of_maria` |
| 4 | dihedral fold | D4 | `self_mandala`, `cw_four_roses`, `cw_four_ways`, the four elements on a tetrahedron's vertices |
| 5 | polar repeat 5 / dodecahedron | C5, I | `quintessence`, `cw_five_articles`, `fmab_alkahestry` |
| 6 | hexagram | D6 | `fmab_transmutation_circle`, `fmab_ouroboros_mark` |
| 7 | ring stack or ladder of 7 | order 7 | `dante_seven_terraces`, `dante_seven_ps`, `cw_seven_weights`, `cw_seven_floors`, `fmab_seven_homunculi`, the planetary ladder |
| 9 | ring stack of 9 counted 3 x 3 | C9 with C3 | `dante_nine_circles`, `dante_nine_heavens`, `dante_number_nine` |
| 33 + 33 + 33 + 1 | phyllotaxis | C3 plus centre | `dante_numbers_33_100` |
| 2^n | replication | C_(2^n) | `multiplicatio` |

`form.conformity` sets how strictly the primary obeys the fold. At 1 the fold is exact. At 0 the primary keeps its own group, and the number shows only in the arrangement of attributes and glyphs around it.

### 2.6 Figures and spirits as abstract solids

A figure is **body + attributes + pose**, never a character model.

- **Body.** The primitive is chosen by the figure's nature:
  - a lathe for receptive figures (queen, anima, Bernard's cowl);
  - a capsule or box for active ones (king, animus at the power stage);
  - a Platonic solid when the figure is an element or a temperament (senex is a cube);
  - an assembly for compound figures (rebis, griffin, the old man of Crete).
- **Attributes** come from a fixed vocabulary (`tables.attributes` in the JSON). When a figure is a secondary candidate scoring at least 0.3 of the primary, its attributes (not its pose) transfer to the primary at strength score / primary score. A strongly active Beatrice puts her veil on the anima, for example. A figure whose pose is `ahead` (a guide) is also drawn as its own small form in `form.companions`.
- **Pose.**
  - Guides stand ahead, 0.8 along the track direction (Virgil, Beatrice).
  - Pressing figures sit on a triangle and push inward (the three beasts).
  - Recumbent figures lie with their axis horizontal (sleeping Venus).
  - Bowed figures tilt toward the setting's centre (Bernard).
  - Descending figures follow a helix (Geryon).
- **Face.** A negative face adds `thorns` and raises `form.shadow` by 0.2.

| Attribute | Construction |
|---|---|
| `crown` | ring of n small tetrahedra (n from form.symmetry.order, default 7) at the top of the body |
| `half_crown` | the crown cut by a vertical plane |
| `crescent_crown` | the luna glyph extruded and set upright on the top |
| `veil` | translucent offset shell (onion 0.08) with flutter noise |
| `half_veil` | the veil on one side only |
| `halo` | thin torus (r 0.02) behind and above the body |
| `wings` | two thin swept membranes (span 1.1-1.6) |
| `second_head` | a second head sphere mirrored across x = 0 |
| `plinth` | the figure's glyph extruded under it as a base |
| `lamp` | small emissive sphere (r 0.08) ahead of the body |
| `wreath` | laurel torus with polar-repeated leaf bumps |
| `cowl` | hooded lathe over the body |
| `mask` | offset shell over the front hemisphere in another finish |
| `ribbon_cross` | two crossed bands over the shoulders |
| `collar` | torus with fibre displacement at the neck |
| `cape` | cloth shell hanging from the shoulders |
| `eye` | sphere with an iris disc |
| `blade` | thin cones extending from one side |
| `double` | an offset copy (the shadow's) |
| `ahead` | pose: placed 0.8 ahead of the form along the track direction |
| `in_vessel` | pose: held inside a flask at scale 0.4 |
| `thorns` | negative face: short cones pointing outward from the veil or shell |

### 2.7 PAS as three layers

The lexicon binds the PAS Primitive to `prima_materia` and Compensation and Modification to `coagulatio`, so the form is built in three layers:

- The **core** is the Primitive: the prima materia blob shaped by the three poles. E pushes lobes outward (`form.extroversion` > 0) and I cups the surface inward. R gives it facets (`form.facet` toward 1) and F smooths it. A adopts the setting's symmetry (`form.conformity` toward 1) and U keeps its own.
- The **shell** is Compensation: an onion layer whose thickness is set by u+ 0.0, u 0.2, c 0.6, c+ 1.0. On each PAS dimension it takes the shape of the opposite pole, because compensation works against the primitive. A cupped shell forms over an E core, a smooth shell over an R core.
- The **veneer** is Modification: a second, thinner onion layer by the same scale. Its permeability comes from Digit Symbol (l+ 0 to h+ 1): a permeable veneer takes up the setting's light.
- **Repression** (a strong primitive with c+ compensation) seals the shell. The core presses bumps against it from inside.

## 3. Forms of the principal symbols

Appendix A gives the form of every one of the 252 lexicon symbols. This section collects the ones the owner named, with the reasoning.

### 3.1 Prima materia, the colour stages, the stone

| Symbol | Form | Why |
|---|---|---|
| `prima_materia` | Metaball cluster of 7 spheres, smooth union k 0.35, fbm 0.12; faint warm and cool seeds inside | Formless, mixed, viscous; contains sol and luna. It is the **default primary** when no base symbol is active. |
| `massa_confusa` | Four element solids interpenetrating with hard union and curl-noise warp | The elements "mixed and at war" |
| `nigredo` | Surface: albedo 0.03, granular displacement, no rim light; the form sinks and flattens to 0.85 | Black, dense, light-absorbing, heavy |
| `viriditas`, `cauda_pavonis` | Budding capsules on the upper hemisphere; or thin-film iridescence with an 18-fold fan of eye-spots | Green growth in the dark; the many colours before the white |
| `albedo` | Displacement eased to 0, edges rounded, form returns to full height, cool subsurface white | Washed, smooth, cool |
| `citrinitas` | Translucent body lit from one side by an emissive core | The dawn of solar consciousness, lopsided light |
| `rubedo` | All seams fused (k 0.6), emissive red core, glossy thickened skin | Glowing, fused, warm |
| `philosophers_stone` | Sphere shell inscribing tetrahedron inscribing cube inscribing a dense faceted core: Maier's squared circle in 3D | Wholeness from the union of the four; group T shared by every nested part |
| `quintessence` | Dodecahedron at the centre of the four element solids placed on a tetrahedron's vertices | The fifth that joins the four |

### 3.2 Operations

Each operation is an SDF operator with an amount a in 0..1. Up to three apply, in the order of the `opus_operations` track (Ripley and Edinger, as chained in the lexicon).

| Operation | Operator | Element bias |
|---|---|---|
| `calcinatio` | erode inward with high-frequency noise; ash shed; flame tongues below | toward tetrahedron (fire) |
| `solutio` | melt: domain warp downward, smooth union with a pool plane | toward the icosahedron's rounded limit (water) |
| `separatio` | split by a plane; halves pushed apart, light half up, dark half down | none |
| `coniunctio` | two bodies approach and join, smooth-union k 0 -> 0.5 | none |
| `putrefactio` | slump, sag, pits | none |
| `mortificatio` | Voronoi fracture, fragments parted, desaturated, still | none |
| `coagulatio` | normals quantised to a solid's faces; crystalline | toward cube (earth) |
| `sublimatio` | stretch up, cut a band, top condenses as a smaller copy above | toward octahedron (air) |
| `fermentatio` | bubbles unioned on the surface, volume swells | none |
| `multiplicatio` | copies at half scale, count doubling per step | none |
| `projectio` | transmutation wavefront repaints the surface | none |
| `distillatio`, `circulatio` | droplet arc; ring vortex and twist | none |
| `solve_et_coagula` | holds the solutio and coagulatio end states; motion drives the phase | none |

### 3.3 Principles, elements, metals and planets

- **The three principles** each have a solid and a glyph:
  - Sulphur is an upward tetrahedron with flaring top edges and the sulphur glyph (triangle over cross).
  - Salt is a cubic hopper crystal with the salt glyph (circle with horizontal bar).
  - Mercurius is a liquid-metal dumbbell (two spheres on a thinning neck: Mercurius duplex) with the mercury glyph.
  - `tria_prima` arranges the three on a triangle (D3).
- **The four elements** are the four Timaeus solids, each face carrying its triangle glyph.
- **The seven metals** are their glyphs extruded, each with its texture deformation:
  - lead sags;
  - tin crackles;
  - iron rusts;
  - gold is polished;
  - copper has verdigris in its recesses;
  - quicksilver beads along its strokes;
  - silver reflects.
- **The seven planets** are small spheres carrying the same glyphs in relief, each with one signature feature:
  - Saturn has its ring;
  - Jupiter is oblate and banded;
  - Mars is rough;
  - Venus is smooth with streaks;
  - Mercury is small with a trailing copy.
- **Sol and luna.** Sol is a sphere with 12 rays on the icosahedron's vertices. Luna is a 3D crescent (sphere minus offset sphere).
- **Duplicates collapse.** Metal and planet are `equivalent_to` each other in the lexicon. When both are called up they collapse into one candidate (section 4.3), and the other's glyph rides along.

### 3.4 Rebis, the royal pair, the vessels

- **`red_king`** is an upright capsule with a crown of 7 tetrahedra, standing on a sol plinth.
- **`white_queen`** is a bell lathe with a crescent crown, standing on a luna plinth.
- **`rebis`** is one capsule with two heads at +/-0.25, coloured red and white across the mirror plane x = 0. It has two wing membranes and one crown spanning both heads. Its group is a single mirror, the shape of "one body, two natures".
- **`mixtum_compositum`**, the undifferentiated predecessor, is a prolate and an oblate ellipsoid fused off-axis with half-attributes. It is a C2 pair that has not separated.
- **`castlevania_rebis`** is two capsules joined by hard union along a grooved, stitched seam: forced, not grown.
- **Vessels** are lathes from (r, y) profiles:
  - `vas_hermeticum`: sealed egg flask;
  - `athanor`: furnace tower with an arched fire opening, nesting around the vas;
  - `pelican`: belly with two return arms;
  - `cw_golden_globe`: opaque gold sphere shell that opens on the egg;
  - `fmab_soul_armour`: hollow armour shell;
  - `castlevania_castle`: keep with spires and a gear ring.
- **`form.vessel.closure`** comes from RAADS-R social relatedness (proposed). It narrows the vessel's opening: 1 is fully sealed.

### 3.5 Jungian figures

| Symbol | Form |
|---|---|
| `shadow` | A dark, smudged, light-absorbing offset copy of the primary, displaced 0.3 away from the key light. Where owned (small polarity gap, later individuation position) it joins the primary by smooth union; where not, it stays apart. `form.shadow` sets its strength. |
| `anima_figure` | A soft lathe in a translucent veil shell. Its four stage constructions are blended by `form.figure_stage.anima`. **Eve**: a broad, low organic blob. **Helen**: a sculpted smooth lathe with its waist at the golden section. **Mary**: a veiled lathe with a halo torus and a cupped inner shell. **Sophia**: transparent, with a dodecahedral strut crown and inner points of light. |
| `animus_figure` | Firm and articulated, with four constructions blended by `form.figure_stage.animus`. **Power**: a wide rounded box on a broad stance. **Action**: an elongated tetrahedral prism pointing along the motion vector. **Word**: a column with an incised band of glyphs and a speaking aperture. **Meaning**: a lantern, a hollow icosahedral strut lattice with an inner light. |
| `syzygy` | The two constructions at scale 0.55 on a horizontal axis at x = +/-0.6, facing, joined by a thin bridge. C2. |
| `coniunctio` | The pair operator: smooth union of the two bodies, with k from `form.union` (1 - polarity gap). |
| `self_mandala` | Quaternity: a sphere inside a strut cube inside a thin sphere shell, four lobes on the equator, a still centre point. D4h. |
| `senex`, `puer` | A heavy cracked cube with an incised Saturn glyph; a light sphere with wings, raised above centre. |

`form.polarity` (from the AACS self rating) sets the proportion of attributes and colour taken from each side of a pair. At -1 the figure takes the queen's crescent crown, white and veil; at +1 the king's tetrahedral crown, red and plinth.

### 3.6 Dante

**Structure (settings).**

| Symbol | Construction |
|---|---|
| `dante_dark_wood` | Forest field: thorned capsule trunks on a jittered 0.4 grid, canopy closed, no straight lane |
| `dante_inferno` / `dante_nine_circles` | Inverted stepped funnel of nine annular terraces (ring k at radius R(1 - k/10), depth 0.6k), counted 3 x 3. The eighth ring is grooved into ten ditches (Malebolge). `dante_cocytus` is the ice disc at the bottom. |
| `dante_cocytus` | Ice disc in four zones; at the centre Lucifer as a triple-lobed C3 solid (red, yellow-white and black faces) with three pairs of blade wings, set in the ice to the chest |
| `dante_purgatorio` / `dante_seven_terraces` | Frustum mountain from a sea plane with seven annular ledges, each carrying its vice's treatment. The three `dante_gate_steps` slabs (white mirror, dark cracked, porphyry) sit at the foot. |
| `dante_seven_ps` | Seven incised P glyphs on the form's upper front; one is erased at each terrace station |
| `dante_wall_of_fire`, `dante_earthly_paradise` | A cylindrical flame curtain crossed once; then a plateau with an open forest and two streams |
| `dante_lethe`, `dante_eunoe` | Ribbons from one source. Lethe washes off inscriptions and the shadow's smudge; Eunoe restores and brightens the form's own glyphs. |
| `dante_paradiso` / `dante_nine_heavens` | Nine nested transparent shells (radii 1.5-6, logarithmic), each with its sign: Moon pearl; Mercury quick lights; Venus a ring dance; Sun two garlands of 12; Mars a Greek cross of lights; Jupiter letters that become an eagle; Saturn a golden ladder beyond sight; fixed stars a field; Primum Mobile a point with nine wheeling rings |
| `dante_empyrean` | No geometry: pure radiance |
| `dante_celestial_rose` | Concave paraboloid lathe of 12 petal tiers, each polar-repeated 24, white; the form at its centre |
| `dante_three_circles` | Three tori of one size on a shared centre, rotated 0/60/120 degrees about a common diameter, three colours, a human profile intaglio in the second |

**Guides, beasts and spirits (figures).**

| Symbol | Rendered as |
|---|---|
| `dante_three_beasts` | Three bodies on a triangle pressing inward (D3): the leopard a lithe spotted ellipsoid, the lion a maned stellated sphere, the she-wolf a gaunt ribbed capsule |
| `dante_virgil` | A matte laurel wreath around a steady lamp, 0.8 ahead of the form along the track; it stops at the summit of Purgatory |
| `dante_beatrice` | Three concentric shells in the virtue colours (white veil, green mantle, flame-red core), ahead and above; brightness steps up at each heaven station |
| `dante_bernard` | A still white cowl (hooded lathe) bowed toward the rose's centre, its axis pointing at the three circles; no motion |
| `dante_griffin` | One body split front/back: faceted gold eagle half with tetrahedral feather spikes, smooth white-and-red lion half, chariot wheels behind |
| `dante_geryon` | A swept tube along a descending two-turn helix, a smooth just face at one end and a hooked scorpion tail at the other, knot-and-circle pattern |
| `dante_old_man_of_crete` | A vertical stack: gold head, silver chest, copper belly, iron legs, one terracotta foot carrying the weight; cracks on all but the gold; four drip streams |
| `dante_theological_virtues` | A triple-helix braid of red, green and white tubes around the form |
| `dante_contrapasso` | An operator: the strongest active deformation is applied to its own source again, inverted and repeated without end |
| `dante_terza_rima` | A chain of tori linked along the track, each taking one link from the one before |

The lexicon's Dante entries name no other individual spirit; spirits mentioned inside definitions (Lucifer, Matelda, Cacciaguida, Piccarda) are rendered as parts of their place's construction.

### 3.7 The Chymical Wedding, Descartes, and the series

These use the same grammar (full list in Appendix A).

- **The Wedding.**
  - `cw_tower_of_olympus` is seven stacked square prisms on an island; the form rises one floor per station.
  - `cw_scales` hangs the form in one pan against seven ascending weights.
  - `cw_beheading` is a cap cut by a horizontal plane.
  - `cw_golden_globe` -> `cw_egg` -> `cw_bird` -> `cw_bird_sacrifice` -> `cw_homunculi` -> `cw_fire_from_above` is the chain of vessels and bodies: the bird's colour runs black, white, many as it advances.
  - `cw_four_roses` puts four rose curves in C4 around a ribbon cross.
- **Descartes.**
  - `descartes_regular_solids` selects the base solid.
  - `descartes_kepler_mysterium` nests the five solids.
  - `descartes_larvatus_prodeo` lays a mask shell over the front hemisphere.
  - `descartes_method` voxelises and re-enumerates the form.
  - `descartes_cogito` reduces everything to one bright point.
- **FMAB.**
  - `fmab_gate` is a carved double door in an infinite white void.
  - `fmab_truth` is the primary's own silhouette, flat and unlit.
  - `fmab_toll` removes one lobe of the form into particles; `fmab_automail` replaces it with jointed steel.
  - `fmab_equivalent_exchange` conserves volume: what grows in one place shrinks elsewhere.
  - `fmab_philosophers_stone` is a red gel icosahedron with faces pressing from inside.
- **Castlevania.**
  - `castlevania_infinite_corridor` is a receding repetition of door frames.
  - `castlevania_mirror` is an oval liquid-glass vessel the form steps through.
  - `castlevania_rebis` is the stitched two-body.

## 4. Selection: which forms the soul attempts

### 4.1 Lexicon bindings by dimension

The lexicon holds 153 bindings (50 sourced, 103 proposed). Each becomes a rule `dimension = condition -> form.candidates += symbol`. Grouped by dimension (s = sourced, p = proposed):

| Dimension | Condition -> symbol (status) |
|---|---|
| `anima_animus.anima.face` | negative -> `shadow` (p); positive or negative -> `anima_figure` (p) |
| `anima_animus.anima.stage.1` | Eve -> `anima_figure` (s); both stage spreads flat or low, figure not yet differentiated -> `mixtum_compositum` (s); spread moving between observations -> `transmutation` (p); spread moving toward higher stages across observations -> `individuation` (p) |
| `anima_animus.anima.stage.2` | any -> `cw_sleeping_venus` (p); Helen -> `anima_figure` (s) |
| `anima_animus.anima.stage.3` | any -> `dante_beatrice` (p); Mary -> `anima_figure` (s) |
| `anima_animus.anima.stage.4` | any -> `cw_virgo_lucifera` (p); any -> `dante_beatrice` (p); Sophia -> `anima_figure` (s); high -> `rebis` (p) |
| `anima_animus.animus.face` | negative -> `animus_figure` (s); negative -> `shadow` (p) |
| `anima_animus.animus.stage.1` | Man of physical power -> `animus_figure` (s); both stage spreads flat or low, figure not yet differentiated -> `mixtum_compositum` (s); spread moving between observations -> `transmutation` (p); spread moving toward higher stages across observations -> `individuation` (p) |
| `anima_animus.animus.stage.2` | Man of action -> `animus_figure` (s) |
| `anima_animus.animus.stage.3` | any -> `dante_virgil` (p); Man of the word -> `animus_figure` (s) |
| `anima_animus.animus.stage.4` | any -> `dante_bernard` (p); Man of meaning -> `animus_figure` (s); high -> `rebis` (p) |
| `anima_animus.figure.divergent` | true -> `anima_figure` (p); true -> `animus_figure` (p); true -> `castlevania_rebis` (p); true -> `separatio` (p); true -> `syzygy` (p) |
| `anima_animus.figure.operative` | anima -> `anima_figure` (s); anima -> `white_queen` (p); animus -> `animus_figure` (s); animus -> `red_king` (p); both -> `anima_figure` (s); both -> `animus_figure` (s); both -> `castlevania_rebis` (p); both -> `mixtum_compositum` (p); both -> `syzygy` (p); both, with both stage spreads at the higher stages -> `self_mandala` (p); both, with both stage spreads weighted at stages 3-4 -> `rebis` (p) |
| `anima_animus.input.orientation` | bisexual -> `syzygy` (p) |
| `anima_animus.input.presentation` | 4 (neither masculine nor feminine) -> `mixtum_compositum` (p); 4 (neither masculine nor feminine) -> `rebis` (p); 4 (neither masculine nor feminine) -> `syzygy` (p) |
| `anima_animus.polarity.gap` | large -> `projection_alchemical` (p); large -> `shadow` (p); small -> `coniunctio` (p) |
| `borderline.ampd.*` | Antagonism: high -> `calcinatio` (p) |
| `borderline.bollas.*` | Catastrophe affinity: high -> `mortificatio` (p); Fullness and emptiness: high -> `caput_mortuum` (p); Merger through affliction: high -> `coniunctio` (p); Retreat and return: high -> `solve_et_coagula` (p); Screen objects and the contractual false self: high -> `salt` (p); The vertiginous self: high -> `nigredo` (p); The vertiginous self: high -> `puer` (p); Turbulence as primary object: high -> `massa_confusa` (p); Widening gyre: high -> `solutio` (p) |
| `borderline.dsm.2` | high -> `projection_alchemical` (p); high -> `separatio` (p) |
| `borderline.dsm.3` | low -> `coagulatio` (p) |
| `borderline.dsm.4` | high -> `green_lion` (p); high -> `sulphur` (p) |
| `borderline.dsm.5` | high -> `mortificatio` (p) |
| `borderline.dsm.7` | high -> `ascensio_animae` (p); high -> `caput_mortuum` (p) |
| `borderline.dsm.8` | high -> `calcinatio` (p) |
| `borderline.dsm.9` | high -> `sublimatio` (p) |
| `borderline.features.*` | 1 Sudden mood shifts: high -> `mercurius` (p); 1 Sudden mood shifts: high -> `solve_et_coagula` (p); 23 Reckless person: high -> `puer` (p); 4 Intense moods: high -> `massa_confusa` (p) |
| `borderline.feeds.anima_animus.projection.value` | high -> `projection_alchemical` (p) |
| `borderline.feeds.pas.regression.value` | high -> `solutio` (p) |
| `borderline.states.*` | depressive: high -> `nigredo` (p) |
| `jyotish.antardasha` | Jupiter -> `dante_heaven_jupiter` (p); Jupiter -> `metal_tin` (s); Mars -> `dante_heaven_mars` (p); Mars -> `metal_iron` (s); Mercury -> `dante_heaven_mercury` (p); Mercury -> `metal_quicksilver` (s); Moon -> `dante_heaven_moon` (p); Moon -> `metal_silver` (s); Saturn -> `dante_heaven_saturn` (p); Saturn -> `metal_lead` (s); Sun -> `dante_heaven_sun` (p); Sun -> `metal_gold` (s); Venus -> `cauda_pavonis` (p); Venus -> `dante_heaven_venus` (p); Venus -> `metal_copper` (s) |
| `jyotish.dhaiya` | dhaiya (4th) or dhaiya (8th) -> `metal_lead` (p) |
| `jyotish.mahadasha` | Jupiter -> `dante_heaven_jupiter` (p); Jupiter -> `metal_tin` (s); Jupiter -> `planet_jupiter` (s); Mars -> `dante_heaven_mars` (p); Mars -> `metal_iron` (s); Mars -> `planet_mars` (s); Mercury -> `dante_heaven_mercury` (p); Mercury -> `metal_quicksilver` (s); Mercury -> `planet_mercury` (s); Moon -> `dante_heaven_moon` (p); Moon -> `luna` (s); Moon -> `metal_silver` (s); Saturn -> `dante_heaven_saturn` (p); Saturn -> `metal_lead` (s); Saturn -> `nigredo` (p); Saturn -> `planet_saturn` (s); Saturn -> `senex` (p); Sun -> `dante_heaven_sun` (p); Sun -> `metal_gold` (s); Sun -> `sol` (s); Venus -> `cw_sleeping_venus` (p); Venus -> `dante_heaven_venus` (p); Venus -> `metal_copper` (s); Venus -> `planet_venus` (s) |
| `jyotish.moon_sign` | any -> `luna` (p) |
| `jyotish.positions.*` | any -> `as_above_so_below` (p) |
| `jyotish.positions.Jupiter` | the graha's position -> `metal_tin` (s); the graha's position -> `planet_jupiter` (s) |
| `jyotish.positions.Mars` | the graha's position -> `metal_iron` (s); the graha's position -> `planet_mars` (s) |
| `jyotish.positions.Mercury` | the graha's position -> `mercurius` (p); the graha's position -> `metal_quicksilver` (s); the graha's position -> `planet_mercury` (s) |
| `jyotish.positions.Moon` | the graha's position -> `luna` (s); the graha's position -> `metal_silver` (s) |
| `jyotish.positions.Saturn` | the graha's position -> `metal_lead` (s); the graha's position -> `planet_saturn` (s) |
| `jyotish.positions.Sun` | the graha's position -> `metal_gold` (s); the graha's position -> `sol` (s) |
| `jyotish.positions.Venus` | the graha's position -> `metal_copper` (s); the graha's position -> `planet_venus` (s) |
| `jyotish.sade_sati_phase` | peak (1st) -> `mortificatio` (p); peak (1st) -> `nigredo` (p); peak (1st) -> `putrefactio` (p); rising (12th) -> `nigredo` (p); rising (12th), peak (1st) or setting (2nd) -> `metal_lead` (p); rising (12th), peak (1st) or setting (2nd) -> `planet_saturn` (p); rising (12th), peak (1st) or setting (2nd) -> `senex` (p); setting (2nd) -> `albedo` (p) |
| `pas.au.compensation` | u+, u, c or c+ -> `coagulatio` (p) |
| `pas.au.modification` | u+, u, c or c+ -> `coagulatio` (p) |
| `pas.au.primitive` | any -> `prima_materia` (p) |
| `pas.ei.compensation` | u+, u, c or c+ -> `coagulatio` (p) |
| `pas.ei.modification` | u+, u, c or c+ -> `coagulatio` (p) |
| `pas.ei.primitive` | any -> `prima_materia` (p) |
| `pas.rf.compensation` | u+, u, c or c+ -> `coagulatio` (p) |
| `pas.rf.modification` | u+, u, c or c+ -> `coagulatio` (p) |
| `pas.rf.primitive` | any -> `prima_materia` (p) |
| `qcae.emotion_contagion` | high -> `solutio` (p) |
| `soir.behavior` | high -> `green_lion` (p) |
| `soir.desire` | high -> `sulphur` (p) |

### 4.2 Proposed new bindings

These module outputs have no binding in the lexicon. The 46 bindings below are this document's proposals, kept in `forms.json` (origin `forms (new binding)`); the lexicon is unchanged. Thresholds use the published cut where one exists (RAADS-R) and otherwise the upper third of the stated range.

| Profile key | Condition | Symbol | Status | Basis |
|---|---|---|---|---|
| `raadsr.sensory_motor` | >= 16 (published cut) | `lumen_naturae` | proposed | Paracelsus' light of nature as scattered sparks: sensation arriving as many separate bright points rather than one dimmed field. |
| `raadsr.circumscribed_interests` | >= 15 (published cut) | `circulatio` | proposed | Jung reads circulatio as circumambulation of the centre, the repeated return to the same contents at new levels. |
| `raadsr.circumscribed_interests` | >= 15 (published cut) | `descartes_regular_solids` | proposed | A closed, fully enumerable family of forms studied for its own order, as Descartes studied the five solids. |
| `raadsr.social_relatedness` | >= 31 (published cut) | `vas_hermeticum` | proposed | The sealed vessel: the work held inside, little passing in or out. |
| `raadsr.language` | >= 4 (published cut) | `descartes_cryptic_sequences` | proposed | A private notation that others have to work out as they read. |
| `raadsr.total` | >= 65 (published cut) | `descartes_larvatus_prodeo` | proposed | 'I advance masked': a social face worn over a differently built interior, read as camouflaging. |
| `qcae.perspective_taking` | upper third of range (>= 30) | `sublimatio` | proposed | Edinger reads sublimatio as the gain in perspective from rising above a situation. |
| `qcae.online_simulation` | upper third of range (>= 27) | `castlevania_mirror` | proposed | A glass that opens onto another place and carries one through: imagining oneself in another's position. |
| `qcae.proximal_responsivity` | upper third of range (>= 12) | `pelican` | proposed | The pelican feeds those closest with its own blood: responsiveness to the feelings of those near. |
| `qcae.peripheral_responsivity` | upper third of range (>= 12) | `anima_mundi` | proposed | Feeling spread into the surrounding world, as the world soul pervades matter. |
| `qcae.split` | cognitive ahead by > 0.25 | `unio_mentalis` | proposed | Dorn's mental union separates the mind from the body's passions: understanding ahead of feeling. |
| `qcae.split` | affective ahead by > 0.25 | `luna` | proposed | Jung's Luna is the moist, feeling side whose light is received rather than generated. |
| `soir.attitude` | upper third of range | `planet_venus` | proposed | Venus, planet of love and union, read as an open stance toward union. |
| `soir.desire_behavior_gap` | desire well above behaviour | `cw_sleeping_venus` | proposed | Beauty seen and desired but not touched: desire that is not acted on. |
| `borderline.dsm.1` | high | `castlevania_lost_love` | proposed | A love that exists only as loss and as the motive for everything done: abandonment as the organising fear. |
| `borderline.dsm.6` | high | `cauda_pavonis` | proposed | Jung reads the peacock's tail as the many colours of the emotions breaking up the black, all present, none resolved. |
| `borderline.dsm.3` | high | `mercurius` | proposed | The shape-changing spirit that will not stay fixed; the converse of the lexicon's dsm.3 low -> coagulatio. |
| `borderline.states.anxiety` | high | `dante_three_beasts` | proposed | The beasts press and drive Dante back down the slope: threat felt as advancing pressure. |
| `borderline.states.dissociative` | high | `fmab_soul_armour` | proposed | A soul bound to a hollow body that cannot eat, sleep or feel. |
| `borderline.states.ptsd` | high | `dante_cocytus` | proposed | Locked in ice by the beating of wings: the freeze. |
| `borderline.cptsd.*` | negative self-concept: high | `fmab_toll` | proposed | What the Gate took is carried in the body afterwards. |
| `borderline.states.narcissistic` | high | `fmab_pride` | proposed | The first homunculus is a shadow full of eyes that spreads wherever light falls. |
| `pas.digit_symbol` | l+ or h+ | `solve_et_coagula` | proposed | The PAS reads extreme Digit Symbol as wide mood swings and an episodic quality: dissolving and setting in alternation. |
| `anima_animus.type.dominant` | IS or ES (sensation) | `element_earth` | proposed | The lexicon's element entries record that Jung links the four elements to the four functions; the pairing sensation-earth, intuition-fire, thinking-air, feeling-water is the common reading. The dominant function's element sets the base solid. |
| `anima_animus.type.inferior` | IS or ES (sensation) | `element_earth` | proposed | As for the dominant: Beebe places the anima/animus in the least-deployed function, so its element is the secondary solid the form is pulled toward. |
| `anima_animus.type.dominant` | IN or EN (intuition) | `element_fire` | proposed | The lexicon's element entries record that Jung links the four elements to the four functions; the pairing sensation-earth, intuition-fire, thinking-air, feeling-water is the common reading. The dominant function's element sets the base solid. |
| `anima_animus.type.inferior` | IN or EN (intuition) | `element_fire` | proposed | As for the dominant: Beebe places the anima/animus in the least-deployed function, so its element is the secondary solid the form is pulled toward. |
| `anima_animus.type.dominant` | IT or ET (thinking) | `element_air` | proposed | The lexicon's element entries record that Jung links the four elements to the four functions; the pairing sensation-earth, intuition-fire, thinking-air, feeling-water is the common reading. The dominant function's element sets the base solid. |
| `anima_animus.type.inferior` | IT or ET (thinking) | `element_air` | proposed | As for the dominant: Beebe places the anima/animus in the least-deployed function, so its element is the secondary solid the form is pulled toward. |
| `anima_animus.type.dominant` | IF or EF (feeling) | `element_water` | proposed | The lexicon's element entries record that Jung links the four elements to the four functions; the pairing sensation-earth, intuition-fire, thinking-air, feeling-water is the common reading. The dominant function's element sets the base solid. |
| `anima_animus.type.inferior` | IF or EF (feeling) | `element_water` | proposed | As for the dominant: Beebe places the anima/animus in the least-deployed function, so its element is the secondary solid the form is pulled toward. |
| `jyotish.pratyantardasha` | Sun | `metal_gold` | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. |
| `jyotish.pratyantardasha` | Moon | `metal_silver` | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. |
| `jyotish.pratyantardasha` | Mars | `metal_iron` | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. |
| `jyotish.pratyantardasha` | Mercury | `metal_quicksilver` | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. |
| `jyotish.pratyantardasha` | Jupiter | `metal_tin` | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. |
| `jyotish.pratyantardasha` | Venus | `metal_copper` | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. |
| `jyotish.pratyantardasha` | Saturn | `metal_lead` | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. |
| `jyotish.mahadasha` | Rahu | `fmab_eclipse` | proposed | Rahu is the eclipse node that swallows sun and moon; the series' eclipse is the joining of sun and moon. |
| `jyotish.mahadasha` | Rahu | `ouroboros` | proposed | Rahu and Ketu are the head and tail of the one dragon of the lunar nodes; the tail-eater holds both. |
| `jyotish.mahadasha` | Ketu | `cw_beheading` | proposed | Ketu is the headless body of the severed dragon; the Wedding's beheading is the severing that precedes renewal. |
| `jyotish.mahadasha` | Ketu | `ouroboros` | proposed | As for Rahu: the tail of the one dragon. |
| `jyotish.antardasha` | Rahu | `fmab_eclipse` | proposed | Rahu is the eclipse node that swallows sun and moon; the series' eclipse is the joining of sun and moon. |
| `jyotish.antardasha` | Rahu | `ouroboros` | proposed | Rahu and Ketu are the head and tail of the one dragon of the lunar nodes; the tail-eater holds both. |
| `jyotish.antardasha` | Ketu | `cw_beheading` | proposed | Ketu is the headless body of the severed dragon; the Wedding's beheading is the severing that precedes renewal. |
| `jyotish.antardasha` | Ketu | `ouroboros` | proposed | As for Rahu: the tail of the one dragon. |

Further outputs drive `form.*` parameters directly rather than through a symbol (section 4.4 and Appendix B): PAS primitives, compensation, modification and Digit Symbol; RAADS-R sensory-motor, circumscribed interests and social relatedness; the borderline coordinate; anima/animus polarity, gap, stage spreads, face, operative and divergent figure; Sade Sati and the dasha lords as track positions.

### 4.3 Ranking and slots

**Ranking rule.** Each candidate's score is the noisy-OR of its matched bindings (strength x 1.0 if sourced, x 0.7 if proposed). It then gains 0.25 of the score of each other candidate it echoes, contains, is part of or is an instance of, but only when that neighbour was called up by a different profile key. The primary is the top-scoring base-role candidate, ranked with transient keys (the dashas, Sade Sati, dhaiya) counted at 0.6. It and the next three base candidates become `form.attempts` with weights proportional to score (primary at least 0.4). The best operations, stage, vessel, place and number then fill the deformation, surface, vessel, setting and symmetry slots.

In full:

1. **Strength** of a matched binding: 1.0 for a categorical match; the spread weight for a stage condition; 0.5 at the cut rising linearly to 1.0 at the end of the range for high/low; 0.5 for `any`.
2. **Score** = 1 - product(1 - w_status x strength), with w_sourced 1.0 and w_proposed 0.7.
3. **Equivalents merge.** Two candidates joined by `equivalent_to` collapse into one. The higher score stays (on a tie, a figure beats a substance, which beats a body), and the other's glyph rides on it.
4. **Convergence.** Add 0.25 x the score of each neighbour the candidate `echoes`, `contains`, is `part_of` or is an `instance_of`, in either direction, if that neighbour was called up by at least one key that did not call up the candidate. One key echoing itself through several of its own symbols adds nothing.
5. **Timescale.** For the base slots only, strengths from transient keys are multiplied by 0.6. What the soul is going through deforms, colours, places and tracks the form; what the soul is chooses it.
6. **Track.** A direct track rule whose key is present sets `form.track`. Otherwise the track with the largest (sum of active station scores) x (1 + 0.1 x active stations) is chosen. Stations on the chosen track gain 0.1.
7. **Slots:**
   - **primary**: the top base candidate; `prima_materia` if there is none.
   - **secondary**: the next three base candidates. An active `opposes` partner of the primary always takes the third place.
   - **weights**: proportional to score, primary floored at 0.4.
   - **deformations**: the top three deformation-role candidates, in `opus_operations` order and then by score.
   - **surface**: the station at the track position when the track outscores the best stage; otherwise the best stage or colour.
   - **vessel**: the best vessel. If there is none and an operation is active, `vas_hermeticum`. `athanor` nests around the vas.
   - **setting**: the realm of a Dante, Wedding or series track; otherwise the best place.
   - **symmetry**: the best number; otherwise the primary's group.
   - **attributes**: from figures scoring at least 0.3 x primary, poses excluded.
   - **companions**: guides (pose `ahead`) scoring at least 0.3 x primary, drawn ahead of the soul.
   - **glyphs**: up to 7, from non-primary metals, planets, elements and principles, in planetary-ladder order.
8. **Ties**: sourced before proposed, then more bindings matched, then the later station on its track.

### 4.4 Worked example

The profile:

- Saturn Mahadasha, Sade Sati at its peak;
- anima operative, with stage spread Eve 0.1, Helen 0.2, Mary 0.5, Sophia 0.2;
- small polarity gap;
- high emotion contagion and widening gyre;
- dominant function IF, inferior ET.

Running the ranking (a reference implementation was used to check it) gives:

```json
{
 "form.candidates": [
   {"id": "dante_heaven_saturn", "score": 1.18},
   {"id": "mortificatio", "score": 1.18},
   {"id": "nigredo", "score": 1.01},
   {"id": "anima_figure", "score": 1.0},
   {"id": "metal_lead", "score": 1.0},
   {"id": "white_queen", "score": 0.95},
   {"id": "putrefactio", "score": 0.93},
   {"id": "senex", "score": 0.91},
   {"...": "7 more"}
 ],
 "form.primary": "anima_figure",
 "form.attempts": [
   {"id": "anima_figure", "weight": 0.4, "role": "base"},
   {"id": "white_queen", "weight": 0.22, "role": "base"},
   {"id": "element_water", "weight": 0.2, "role": "base"},
   {"id": "metal_lead", "weight": 0.18, "role": "base"}
 ],
 "form.deformations": [
   {"id": "solutio", "operator": "melt", "amount": 0.88},
   {"id": "putrefactio", "operator": "slump", "amount": 0.93},
   {"id": "mortificatio", "operator": "fracture", "amount": 1}
 ],
 "form.surface": {"id": "nigredo"},
 "form.vessel": {"id": "vas_hermeticum"},
 "form.setting": {"id": "dante_heaven_saturn"},
 "form.track": {"name": "opus_colours", "secondary": ["opus_operations", "commedia"]},
 "form.track.position": 0.16,
 "form.attributes": [
   {"name": "crescent_crown", "from": "white_queen", "strength": 0.95},
   {"name": "plinth", "from": "white_queen", "strength": 0.95},
   {"name": "veil", "from": "dante_beatrice", "strength": 0.69},
   {"name": "lamp", "from": "cw_virgo_lucifera", "strength": 0.39},
   {"name": "veil", "from": "cw_sleeping_venus", "strength": 0.39}
 ],
 "form.companions": [
   {"id": "dante_beatrice", "pose": "ahead", "strength": 0.69}
 ],
 "form.glyphs": [
   {"glyph": "saturn", "from": "metal_lead", "placement": "inscribed"},
   {"glyph": "water", "from": "element_water", "placement": "inscribed"},
   {"glyph": "air", "from": "element_air", "placement": "inscribed"}
 ]
}
```

Read in the grammar:

- The soul attempts the **anima figure**, with Mary's veil and halo dominant in the blend. It is pulled toward the **white queen**, toward **water's icosahedron** and toward **lead**, which carries the Saturn glyph because `planet_saturn` merged into it.
- It is **melted, slumped and fractured**, in that order.
- Its surface is the **nigredo**. It is held in the **sealed flask**, against Saturn's golden ladder.
- It sits at the **nigredo station** of the colour track (0.16).
- Beatrice (score 0.69, above 0.3 x primary) lends her veil and goes ahead as a companion.

The Saturn symbols do not take the primary. They all come from the two timing keys, so they colour, deform and place the form, but do not choose it.

## 5. Sequences as paths

`precedes`, `follows`, `transforms_into` and `part_of` chains in the lexicon give ordered tracks. Each station is a symbol and so has a form. `form.track.position` in 0..1 is a fractional index: the form at position p is the form of station floor(p x (n - 1)), moving toward the next station. The interpolation (SDF lerp, attribute fade, glyph swap) and its timing belong to `motion.*`; `form.*` supplies the stations and the position.

| Track | Stations (in order) | Note |
|---|---|---|
| `opus_colours` | `prima_materia` -> `nigredo` -> `viriditas` -> `cauda_pavonis` -> `albedo` -> `citrinitas` -> `rubedo` -> `philosophers_stone` | viriditas and cauda_pavonis are parallel stations between nigredo and albedo; a profile that calls neither passes straight through. |
| `opus_operations` | `calcinatio` -> `solutio` -> `separatio` -> `coniunctio` -> `putrefactio` -> `coagulatio` -> `sublimatio` -> `fermentatio` -> `multiplicatio` -> `projectio` |  |
| `royal_union` | `mercurial_fountain` -> `red_king` -> `white_queen` -> `coniunctio` -> `mortificatio` -> `ascensio_animae` -> `albedo` -> `fermentatio` -> `rebis` -> `philosophers_stone` | red_king and white_queen are one paired station; motion holds them together. |
| `individuation` | `mixtum_compositum` -> `shadow` -> `anima_figure` -> `animus_figure` -> `syzygy` -> `coniunctio` -> `rebis` -> `self_mandala` | anima_figure or animus_figure is the station used, by the operative figure; both when operative is both. |
| `planetary_ladder` | `metal_lead` -> `metal_tin` -> `metal_iron` -> `metal_gold` -> `metal_copper` -> `metal_quicksilver` -> `metal_silver` | Splendor Solis order Saturn to Moon; read in reverse it is Dante's heavens 1-7 (Moon to Saturn), so a position p on one is 1 - p on the other's first seven stations. |
| `elements_rotation` | `element_earth` -> `element_water` -> `element_air` -> `element_fire` -> `quintessence` | the first four loop (the rotation of the elements); quintessence is reached by leaving the loop. |
| `solve_et_coagula` | `solutio` -> `coagulatio` | two-station loop; position is a phase. |
| `dante_descent` | `dante_dark_wood` -> `dante_three_beasts` -> `dante_virgil` -> `dante_inferno` -> `dante_nine_circles` -> `dante_geryon` -> `dante_cocytus` |  |
| `dante_ascent` | `dante_purgatorio` -> `dante_gate_steps` -> `dante_seven_ps` -> `dante_seven_terraces` -> `dante_wall_of_fire` -> `dante_earthly_paradise` -> `dante_lethe` -> `dante_eunoe` -> `dante_beatrice` |  |
| `dante_heavens` | `dante_heaven_moon` -> `dante_heaven_mercury` -> `dante_heaven_venus` -> `dante_heaven_sun` -> `dante_heaven_mars` -> `dante_heaven_jupiter` -> `dante_heaven_saturn` -> `dante_heaven_fixed_stars` -> `dante_primum_mobile` -> `dante_empyrean` -> `dante_celestial_rose` -> `dante_bernard` -> `dante_three_circles` |  |
| `dante_guides` | `dante_virgil` -> `dante_beatrice` -> `dante_bernard` |  |
| `cw_seven_days` | `cw_invitation` -> `cw_dungeon_dream` -> `cw_four_roses` -> `cw_four_ways` -> `cw_dove_and_raven` -> `cw_virgo_lucifera` -> `cw_scales` -> `cw_seven_weights` -> `cw_golden_fleece` -> `cw_royal_persons` -> `cw_sun_house_play` -> `cw_beheading` -> `cw_moor_executioner` -> `cw_seven_ships` -> `cw_sleeping_venus` -> `cw_transgression` -> `cw_tower_of_olympus` -> `cw_golden_globe` -> `cw_egg` -> `cw_bird` -> `cw_bird_sacrifice` -> `cw_homunculi` -> `cw_fire_from_above` -> `cw_knights_golden_stone` -> `cw_doorkeeper` |  Days: 1: cw_invitation, cw_dungeon_dream; 2: cw_four_roses, cw_four_ways, cw_dove_and_raven, cw_virgo_lucifera; 3: cw_scales, cw_seven_weights, cw_golden_fleece; 4: cw_royal_persons, cw_sun_house_play, cw_beheading, cw_moor_executioner, cw_seven_ships; 5: cw_sleeping_venus, cw_transgression, cw_tower_of_olympus; 6: cw_golden_globe, cw_egg, cw_bird, cw_bird_sacrifice, cw_homunculi, cw_fire_from_above; 7: cw_knights_golden_stone, cw_doorkeeper |
| `descartes_night` | `descartes_stove_heated_room` -> `descartes_first_dream` -> `descartes_second_dream` -> `descartes_third_dream` -> `descartes_method` -> `descartes_cogito` |  |
| `descartes_solids` | `descartes_regular_solids` -> `descartes_kepler_mysterium` -> `descartes_polyhedron_formula` |  |
| `descartes_notebook_fate` | `descartes_queen_christina` -> `descartes_death_stockholm` -> `descartes_papers_in_seine` -> `descartes_leibniz_copy` -> `descartes_secret_notebook` |  |
| `fmab_gate` | `fmab_human_transmutation` -> `fmab_rebound` -> `fmab_gate` -> `fmab_truth` -> `fmab_toll` -> `fmab_automail` |  |
| `fmab_promised_day` | `fmab_dwarf_in_the_flask` -> `fmab_xerxes` -> `fmab_father` -> `fmab_nationwide_transmutation_circle` -> `fmab_promised_day` -> `fmab_eclipse` -> `fmab_final_exchange` |  |
| `castlevania_rebis` | `castlevania_dracula_and_lisa` -> `castlevania_lisa_burning` -> `castlevania_hell` -> `castlevania_rebis` -> `castlevania_resurrection` |  |
| `castlevania_forging` | `castlevania_hell` -> `castlevania_forging` -> `castlevania_night_creature` |  |
| `commedia` | `dante_dark_wood` -> `dante_three_beasts` -> `dante_virgil` -> `dante_inferno` -> `dante_nine_circles` -> `dante_geryon` -> `dante_cocytus` -> `dante_purgatorio` -> `dante_gate_steps` -> `dante_seven_ps` -> `dante_seven_terraces` -> `dante_wall_of_fire` -> `dante_earthly_paradise` -> `dante_lethe` -> `dante_eunoe` -> `dante_beatrice` -> `dante_heaven_moon` -> `dante_heaven_mercury` -> `dante_heaven_venus` -> `dante_heaven_sun` -> `dante_heaven_mars` -> `dante_heaven_jupiter` -> `dante_heaven_saturn` -> `dante_heaven_fixed_stars` -> `dante_primum_mobile` -> `dante_empyrean` -> `dante_celestial_rose` -> `dante_bernard` -> `dante_three_circles` | descent, ascent and heavens joined; the turn at Cocytus (index 6) inverts the vertical axis. |

- **Position** is the score-weighted mean index of the track's active stations / (n - 1), unless a direct rule drives it:
  - Sade Sati: rising 0.14, peak 0.16, setting 0.57 on `opus_colours`;
  - anima/animus stage mean m: 0.25 + 0.75 (m - 1) / 3 on `individuation`;
  - the dasha lord: its metal's station on `planetary_ladder` and its heaven's station on `dante_heavens`.
- **Mirrored tracks.** The planetary ladder (Splendor Solis, Saturn to Moon) read in reverse is Dante's heavens 1-7 (Moon to Saturn). A soul at p on one is at 1 - p on the other's first seven stations, so the descent through the flasks and the ascent through the heavens are one path seen from its two ends.
- **`commedia`** joins descent, ascent and heavens. At Cocytus (index 6) the vertical axis inverts, as Dante climbs down Lucifer's body and comes out climbing up. The setting's y-axis flips there; the form's does not.
- **Loops.** `solve_et_coagula` is a two-station loop whose position is a phase. In `elements_rotation` the four elements loop (earth, water, air, fire and back), and the quintessence is reached by leaving the loop.
- **Secondary tracks** (up to two) are listed in `form.track.secondary`. Motion can use them for short excursions; the form does not sit on them.

## 6. Parameters

| Parameter | Type | Range | Default | Meaning |
|---|---|---|---|---|
| `form.candidates` | list<{id, score, via, status}> | score 0..1 | [] | Every symbol called up for the profile with its score; input to slotting. |
| `form.attempts` | list<{id, weight, role}> | 1-4 entries, weights sum to 1, first is the primary | [{"id": "prima_materia", "weight": 1.0, "role": "base"}] | The forms the soul attempts: the primary and up to three secondary attractors. Motion moves between these. |
| `form.primary` | symbol id | any id with role base | "prima_materia" | The form the soul currently holds. |
| `form.base.primitive` | enum | ["blob", "solid", "lathe", "glyph", "assembly"] | "blob" | Primitive family of the primary. |
| `form.base.solid` | enum | ["none", "tetrahedron", "cube", "octahedron", "dodecahedron", "icosahedron"] | "none" | The Platonic solid the primary is built on or biased toward. |
| `form.symmetry` | {group, order} | group in C1, Cn, Dn, sigma, T, O, I, SO(3); order 1..100 | {"group": "C1", "order": 1} | Symmetry the form is folded into (from a number symbol or the primary). |
| `form.conformity` | float | [0, 1] | 0.5 | How far the primary adopts the symmetry of its vessel and setting (1) or keeps its own (0). |
| `form.facet` | float | [0, 1] | 0.5 | Smooth (0) to faceted, crystalline (1). |
| `form.extroversion` | float | [-1, 1] | 0.0 | Cupped, inward-folded (-1) to outward lobes and stellation (+1). |
| `form.grain` | float | [0, 1] | 0.3 | Amplitude and frequency of surface micro-structure. |
| `form.depth` | int | [1, 6] | 2 | Recursion depth of nested or self-similar constructions (Kepler nesting, multiplicatio, arbor, one-is-all); capped by form.detail. |
| `form.cohesion` | float | [0, 1] | 0.8 | Fused (1) to parts drifting apart (0); scales every smooth-union k and fragment offset. |
| `form.polarity` | float | [-1, 1] | 0.0 | Luna, queen, anima pole (-1) to Sol, king, animus pole (+1): proportion of attributes and colour taken from each side of a pair. |
| `form.union` | float | [0, 1] | 0.5 | Smooth-union k between paired bodies (syzygy, rebis, coniunctio). |
| `form.shadow` | float | [0, 1] | 0.0 | Strength and offset of the shadow double. |
| `form.figure_stage` | {anima: [4], animus: [4]} | each spread sums to 1 | {"anima": [0.25, 0.25, 0.25, 0.25], "animus": [0.25, 0.25, 0.25, 0.25]} | Blend weights of the four stage constructions of each figure. |
| `form.layers` | {core, shell, veneer, sealed, permeability} | core: symbol id; shell, veneer, permeability 0..1; sealed bool | {"core": "prima_materia", "shell": 0.0, "veneer": 0.0, "sealed": false, "permeability": 0.5} | PAS three-level build: core (Primitive), coagulated shell (Compensation), outer veneer (Modification). |
| `form.deformations` | list<{id, operator, amount}> | 0-3 entries, amount 0..1, applied in list order | [] | Operators applied to the primary's distance field. |
| `form.surface` | {id, treatment, bands} | id: stage or colour symbol | {"id": null, "treatment": "matte", "bands": []} | Surface state from the active stage or the track station. |
| `form.attributes` | list<{name, from, strength}> | names from tables.attributes | [] | Figure attributes carried by the primary. |
| `form.companions` | list<{id, pose, strength}> | 0-3; pose ahead | [] | Guides drawn as their own small forms 0.8 ahead of the soul along its track (Virgil, Beatrice), at scale 0.35 x strength. |
| `form.glyphs` | list<{glyph, from, placement}> | 0-7; placement inscribed \| orbit \| plinth \| floor \| crown | [] | Signs carried on or around the form. |
| `form.vessel` | {id, profile, opacity, closure} \| null | opacity, closure 0..1; up to two nested | null | Enclosure around the form. |
| `form.setting` | {id, structure} \| null | id: place or setting-role symbol | null | Spatial structure behind the form, in front of the sky. |
| `form.track` | {name, stations, secondary} | name from tables.tracks | null | The ordered path the form sits on, plus up to two secondary tracks. |
| `form.track.position` | float | [0, 1] | 0.0 | Fractional position along form.track (0 first station, 1 last). |
| `form.detail` | float | [0, 1] | 0.5 | Geometric resolution: SDF march steps, glyph edge sharpness, spark count, recursion cap. Read from clarity.* (owned by the clarity agent). |

## 7. Reading the other namespaces

- **`clarity.*` -> `form.detail`.** Resolution sets the SDF march step count, glyph edge sharpness, the number of sparks (`lumen_naturae`) and droplets, the recursion cap on `form.depth`, and whether the seeds inside `prima_materia` are visible. A low-clarity soul is the same form at lower resolution, not a different form.
- **`metal.*`.** For metal and planet forms, `form.*` names the symbol and its geometry; `metal.*` gives the finish (reflectance, tarnish, patina).
- **`sky.*`.** Draws behind `form.setting`. A setting with no geometry (`dante_empyrean`) leaves the sky's light as the setting.
- **`motion.*`.** Consumes `form.attempts` (the forms to move between and their weights), `form.deformations` (amounts it may animate), `solve_et_coagula`'s two end states, and `form.track` / `form.track.position`.

## Appendix A. Form of every lexicon symbol

252 of 252 lexicon symbols have a form; none fall back to the bare kind default. New symbols added to the lexicon fall back to their kind's default (section 2.2) until given a form.

### Classical alchemy (76)

| Symbol | Kind | Role | Primitive | Symmetry | Construction |
|---|---|---|---|---|---|
| `prima_materia` | substance | base | blob | C1 (none) | Metaball cluster of 7 spheres (r 0.25-0.45, centres jittered within r 0.5) joined by smooth union k 0.35; fbm displacement amplitude 0.12, frequency 2.5, 3 octaves. Two faint seeds inside, a warm one (sol) and a cool one (luna), visible only as clarity rises. |
| `massa_confusa` | substance | base | assembly | C1 (four groups fighting: T, O, O, I overlaid without a common axis) | The four element solids (tetrahedron, cube, octahedron, icosahedron, each circumradius 0.45) interpenetrating at the centre with hard union (no smoothing); a turbulence domain warp (curl noise, amplitude 0.2) tears their faces into each other. |
| `opus_magnum` | event | surface | op | C-infinity about y, broken by the helix | A helical band of the four stage colours (black, white, yellow, red) wound once around the base from bottom to top, band width 0.15; the band stands for the whole track, and the form's current track position is the band segment that glows. [operator track_band] |
| `nigredo` | stage | surface | op | inherits | Albedo 0.03, no rim light; fbm displacement amplitude 0.06, frequency 12 (granular); the base sinks 0.2 and flattens to y-scale 0.85; edges lose definition (smooth-union k of all internal seams raised by 0.1). |
| `albedo` | stage | surface | op | inherits | All displacement eased to 0; edges rounded by 0.05; the base returns to the centre and full height; cool white with thin subsurface rim; reflections show the setting faintly (moon-like). |
| `citrinitas` | stage | surface | op | inherits | The white body becomes translucent (transmission 0.4); an emissive core sphere r 0.3 lights it from one side (+x, dawn direction), so the glow is lopsided. |
| `rubedo` | stage | surface | op | inherits | Every internal seam is fused (smooth-union k to 0.6); emissive red core r 0.5 with steady glow; the outer surface thickens (offset +0.03) and becomes glossy. |
| `cauda_pavonis` | stage | surface | op | C18 about y on the upper hemisphere | Thin-film iridescence over the base; a fan of eye-spots (concentric disc decals of three rings each) polar-repeated n 18 around the vertical axis on the upper hemisphere. |
| `viriditas` | stage | surface | op | inherits | Buds: small capsules (r 0.03, length 0.05-0.15) grown along surface normals on the upper hemisphere at Poisson spacing 0.12, smooth-unioned k 0.02; moist green sheen. |
| `putrefactio` | operation | deformation | op | inherits, lowered toward C1 | Slump: y' = y * (1 - 0.3*a) with soft noise sag (amplitude 0.1*a); pits subtracted (spheres r 0.02-0.06, density 40 per unit area); edges soften (k +0.15). [operator slump] |
| `mortificatio` | operation | deformation | op | inherits, broken into cells | Fracture: Voronoi cells (3-7 seeds) subtracted along their walls (width 0.02*a); fragments pushed apart 0.04*a; desaturate 0.6*a; motion stops. [operator fracture] |
| `calcinatio` | operation | deformation | op | inherits, biased to T | Erosion: SDF offset inward 0.05*a with high-frequency noise (f 20); points shed from the surface as ash; pushes the base toward the tetrahedron (fire's solid) by facet blend 0.3*a; tongues of flame below (inverted cone displacement). [operator erode] |
| `solutio` | operation | deformation | op | inherits, lowered toward C-infinity about y | Melt: domain warp y' = y - 0.25*a*(1 - y)^2 with lateral wave; smooth union with a pool plane at y -1 (k 0.4*a); hard edges dissolve; pushes toward the icosahedron's rounded limit (water's solid). [operator melt] |
| `separatio` | operation | deformation | op | C2 or mirror (sigma) across the cut | Split: a plane through the centre (normal set by the opposites in play: horizontal for spirit/body, vertical for king/queen) cuts the base; halves translated apart +/-0.15*a; the light half tinted up, the dark half down. [operator split] |
| `coniunctio` | operation | deformation | op | C2 tending to the single body's own group | Union of a pair: the two bodies (halves, figures or the primary and its strongest secondary) approach along the pair axis and join by smooth union with k ramping 0 to 0.5*a; at a = 1 the seam is invisible. [operator smooth_union_pair] |
| `coagulatio` | operation | deformation | op | inherits, raised toward O | Setting: normals quantised toward the faces of the nearest Platonic solid (facet blend 0.8*a), noise frozen, surface becomes crystalline; pushes toward the cube (earth's solid). [operator facet] |
| `sublimatio` | operation | deformation | op | inherits, vertical axis emphasised | Rise: elongate along +y by 0.4*a; a horizontal band (y 0.2-0.35) subtracted so the top separates from the body; the detached top condenses as a smaller copy (scale 0.5) at y +1.1; particles drift upward; pushes toward the octahedron (air's solid). [operator rise] |
| `fermentatio` | operation | deformation | op | inherits | Leavening: Poisson spheres r 0.03-0.08 smooth-unioned on the surface (k 0.03), volume swells by 10*a percent; a warm ferment point (gold) at the centre. [operator bubble] |
| `multiplicatio` | operation | deformation | op | C_n with n = 2^step | Replication: the base repeated as copies at scale 0.5 in an expanding polar array, count doubling per step (1, 2, 4, 8, max 16); copies sit on a sphere r 1.4. [operator replicate] |
| `projectio` | operation | deformation | op | inherits | Transmutation front: a spherical wavefront from a contact point repaints the base with the target material; a 0.03 bulge travels with the front. [operator front] |
| `distillatio` | operation | deformation | op | C1 (one arc), C_n for n passes | Drops: a column of droplet spheres (r 0.04) rises from the top, condenses in an arc (radius 0.6) and falls back on the far side; repeated passes sharpen the base (displacement -15 percent per pass). [operator drip_arc] |
| `circulatio` | operation | deformation | op | C-infinity about y | Torus flow: twist about y (0.5*a turns per unit height) and a ring vortex, material rising on the outside and falling through the centre; the base becomes torus-like as a -> 1 (inner radius 0.15). [operator vortex] |
| `solve_et_coagula` | principle | deformation | op | inherits | Alternation: the form holds two end states, the solutio-deformed base and the coagulatio-deformed base; the phase between them is motion's to drive (form exposes both states). [operator alternate] |
| `unio_mentalis` | event | deformation | op | C-infinity about y | A bright inner sphere (r 0.25) leaves the base upward and joins a ring (torus R 0.4) above it; the body below dims to 0.5 brightness. [operator lift_core] |
| `chymical_wedding` | event | deformation | op | C2 | Coniunctio of two crowned bodies on a horizontal axis, a red king capsule and a white queen lathe, embracing (smooth union k 0.3); a processional ring (torus) beneath them. [attributes crown; operator smooth_union_pair] |
| `hieros_gamos` | event | deformation | op | C2 inside C-infinity | Coniunctio with a luminous ceremonial halo torus (R 1.2, r 0.02) around the joined pair. [attributes halo; operator smooth_union_pair] |
| `red_king` | figure | base | assembly | C7 crown on C-infinity body | Upright capsule (r 0.35, height 1.2), heavy base; crown of 7 small tetrahedra on a ring (R 0.3) at the top; stands on a sol-glyph plinth (extruded, depth 0.1). [glyph sol; attributes crown, plinth] |
| `white_queen` | figure | base | lathe | C-infinity about y | Bell lathe body, profile (0,-0.8) (0.5,-0.8) (0.35,-0.2) (0.22,0.3) (0.28,0.6) (0,0.8); a crescent crown (luna glyph, extruded) at the top; stands on a luna-glyph plinth. [glyph luna; attributes crescent_crown, plinth] |
| `rebis` | figure | base | assembly | sigma (bilateral mirror, x = 0) | One capsule body (r 0.35, height 1.0) with two head spheres (r 0.2) at (+/-0.25, 0.75); the body split in colour by the mirror plane x = 0 (red right, white left); two wing membranes (swept thin sheets, span 1.4); one crown spanning both heads. [attributes second_head, wings, crown] |
| `philosophers_stone` | substance | base | assembly | T (the group shared by all the nested parts) | The squared circle made solid (Maier, emblem 21): an outer sphere shell (r 1.0, thin, transparent) inscribing a tetrahedron, inscribing a cube, inscribing a dense faceted core sphere; all nested on shared centre; radiant core. [glyph stone] |
| `elixir_of_life` | substance | base | lathe | C-infinity about y | The stone liquefied: a teardrop lathe, profile (0,-0.9) (0.5,-0.5) (0.45,0.1) (0.15,0.6) (0,0.85), emissive red core, refractive surface. |
| `filius_philosophorum` | figure | base | assembly | C2 about y | A small radiant sphere (r 0.35) held between two large enclosing arcs (torus segments, one red and one white, R 0.8, 140 degrees each) like parentheses. |
| `mercurius` | principle | base | assembly | C2 (D-infinity-h as a dumbbell) | Mercurius duplex: two liquid-metal spheres (r 0.4) joined by a thinning neck (smooth union k 0.25), a dumbbell that can pinch apart; mirror-chrome surface; mercury glyph rides on the neck. [glyph mercury] |
| `sulphur` | principle | base | solid | T broken to C3v by the flame | Tetrahedron (circumradius 0.8), apex up, with flame displacement rising from its top edges (upward noise, amplitude 0.15); sulphur glyph (triangle over cross) inscribed on the front face. [solid tetrahedron; glyph sulphur] |
| `salt` | principle | base | solid | O (Oh) | Cube crystal (half-edge 0.55) with stepped hopper faces (each face subtracted by three nested inset squares, depth 0.03); salt glyph (circle with horizontal bar) inscribed. [solid cube; glyph salt] |
| `tria_prima` | principle | deformation | op | D3 | Triad arrangement: three sub-forms, sulphur's tetrahedron, mercurius's dumbbell and salt's cube, at the vertices of an equilateral triangle (circumradius 0.7) in the horizontal plane, scaled 0.45. [operator arrange_3] |
| `sol` | body | base | assembly | I | Sphere r 0.6 with 12 radial cones (base r 0.08, length 0.35) on the icosahedron's vertices; sun glyph (circle with central dot) on the front. [glyph sol] |
| `luna` | body | base | assembly | sigma (one mirror plane) | 3D crescent: sphere r 0.7 minus a sphere r 0.62 offset (0.3, 0.05, 0.1); soft edges (round 0.04). [glyph luna] |
| `sol_niger` | emblem | base | assembly | I | The sol construction inverted: black sphere r 0.6 with 12 cones subtracted inward instead of added; only a thin bright corona rim (fresnel) is visible. [glyph sol] |
| `caput_corvi` | emblem | base | assembly | sigma | Raven's head: glossy black ellipsoid (0.45, 0.4, 0.55) with a forward cone (beak, length 0.4); fine feather displacement. |
| `ouroboros` | emblem | base | assembly | C1 (an almost C-infinity ring with one seam) | Torus (R 0.7) whose tube radius tapers from 0.18 at the head to 0.03 at the tail; the head (ellipsoid) overlaps and swallows the tail; hexagonal scale pattern. [glyph ouroboros] |
| `green_lion` | emblem | deformation | op | C1 | Corrosion: a green mane-sphere (sphere r 0.4 with 30 radial cones, stellated) opens a mouth (subtracted sphere) onto a small gold sphere (sol, r 0.25), which dissolves where they touch; applied to the primary, the mane eats into its gold parts. [operator corrode] |
| `pelican` | vessel | vessel | lathe | C2 | Circulatory flask: lathe belly plus two return arms (tubes r 0.06 swept on semicircles) that leave the neck and re-enter the belly. [profile (0,-0.9) (0.6,-0.7) (0.75,-0.2) (0.5,0.4) (0.2,0.8) (0,1.0)] |
| `phoenix` | emblem | base | assembly | sigma | A tetrahedral flame body (apex up, circumradius 0.5) with two wing membranes of flame (span 1.6), rising from an ash disc (cylinder r 0.6, height 0.05). [attributes wings] |
| `mercurial_fountain` | emblem | vessel | assembly | C3 inside D4 | Square walled basin (box shell 1.6 x 0.4 x 1.6, wall 0.05) with a central column carrying three spouts (C3) and above it a two-headed serpent arch; sun, moon and star glyphs over the arch. [glyphs sol, luna] |
| `ascensio_animae` | event | deformation | op | C1 | The soul (sphere r 0.15, bright) detaches from the base and rises; the base dims and lies down (rotated 90 degrees about x) in a box coffin. [operator soul_rise] |
| `homunculus` | figure | base | assembly | C1 | A small curled capsule (r 0.12, bent 200 degrees) floating inside a vas_hermeticum flask at scale 0.4; translucent, faint fast pulse. [attributes in_vessel] |
| `athanor` | vessel | vessel | lathe | C-infinity about y broken by the opening | Furnace tower around the flask: lathe profile (0.9,-1.2) (0.9,0.6) (0.7,1.0) (0.35,1.2) (0.35,1.5) (0,1.5), with an arched fire opening subtracted at the base front; brick tiling; radiates heat. [profile (0.9,-1.2) (0.9,0.6) (0.7,1.0) (0.35,1.2) (0.35,1.5) (0,1.5)] |
| `vas_hermeticum` | vessel | vessel | lathe | C-infinity about y | Sealed egg flask: lathe profile (0,-1) (0.55,-0.85) (0.8,-0.4) (0.8,0.1) (0.55,0.55) (0.18,0.8) (0.12,1.2) (0,1.25); glass, closed at the top. [profile (0,-1) (0.55,-0.85) (0.8,-0.4) (0.8,0.1) (0.55,0.55) (0.18,0.8) (0.12,1.2) (0,1.25)] |
| `aqua_permanens` | substance | base | blob | C1 | Clear refractive liquid blob (metaballs, k 0.5) with continuous internal flow lines. |
| `alkahest` | substance | deformation | op | inherits | Universal dissolution: a growing noise field subtracted from the base (threshold rising with a), clean edges. [operator dissolve] |
| `caput_mortuum` | substance | base | assembly | C1 | Flat crumbly slab at the floor of the vessel (cylinder r 0.6, height 0.15) with Voronoi crumble; inert purple-brown. |
| `quintessence` | substance | base | solid | I (Ih) | Dodecahedron (the fifth solid, which the Timaeus gives to the cosmos), circumradius 0.7, nearly transparent, at the centre of the four element solids placed at the vertices of a tetrahedron (distance 1.1, scale 0.3). [solid dodecahedron; glyph quintessence] |
| `element_earth` | principle | base | solid | O (Oh) | Cube (Timaeus), half-edge 0.6, earth glyph (downward triangle with bar) on each face; dense, granular. [solid cube; glyph earth] |
| `element_water` | principle | base | solid | I (Ih) | Icosahedron (Timaeus), circumradius 0.9, water glyph (downward triangle) on each face; faces softly rounded (edge radius 0.08). [solid icosahedron; glyph water] |
| `element_air` | principle | base | solid | O (Oh) | Octahedron (Timaeus), circumradius 0.9, air glyph (upward triangle with bar) on each face; thin, slightly transparent. [solid octahedron; glyph air] |
| `element_fire` | principle | base | solid | T (Td) | Tetrahedron (Timaeus), circumradius 0.9, fire glyph (upward triangle) on each face; flickering upward displacement 0.05. [solid tetrahedron; glyph fire] |
| `metal_lead` | substance | base | glyph | C1 | Saturn glyph extruded (depth 0.25); heavy sag deformation (lower half widened 10 percent); dull grey. [glyph saturn] |
| `metal_tin` | substance | base | glyph | C1 | Jupiter glyph extruded (depth 0.25); crackle surface. [glyph jupiter] |
| `metal_iron` | substance | base | glyph | C1 | Mars glyph extruded (depth 0.25); rough rust displacement. [glyph mars] |
| `metal_gold` | substance | base | glyph | C-infinity (ring and point) | Sun glyph extruded (depth 0.25); untarnished polish. [glyph sol] |
| `metal_copper` | substance | base | glyph | sigma | Venus glyph extruded (depth 0.25); verdigris in the recesses. [glyph venus] |
| `metal_quicksilver` | substance | base | glyph | sigma | Mercury glyph extruded (depth 0.25) whose strokes bead into droplets (smooth union of spheres along the strokes). [glyph mercury] |
| `metal_silver` | substance | base | glyph | sigma | Moon glyph extruded (depth 0.25); cool reflective. [glyph luna] |
| `planet_saturn` | body | base | assembly | D-infinity-h | Sphere r 0.5 with a thin ring (torus R 0.85, r 0.02, tilted 27 degrees); Saturn glyph in relief. [glyph saturn] |
| `planet_jupiter` | body | base | assembly | D-infinity-h | Oblate sphere (0.6, 0.52, 0.6) with banded displacement (latitudinal sine, amplitude 0.01); Jupiter glyph in relief. [glyph jupiter] |
| `planet_mars` | body | base | assembly | SO(3) broken by the glyph | Sphere r 0.45 with a rough rust displacement (f 8, amplitude 0.03); Mars glyph in relief. [glyph mars] |
| `planet_venus` | body | base | assembly | SO(3) broken by the glyph | Smooth sphere r 0.5 with verdigris streaks; Venus glyph in relief. [glyph venus] |
| `planet_mercury` | body | base | assembly | SO(3) broken by the glyph | Small sphere r 0.35, quick, with a faint trailing copy; Mercury glyph in relief. [glyph mercury] |
| `emerald_tablet` | emblem | base | solid | sigma-h | Green gem slab (box 0.9 x 1.3 x 0.1, bevelled), its face carved with a mirror-symmetric relief (upper half reflected in the lower). |
| `as_above_so_below` | principle | deformation | op | adds sigma-h | Mirror across the horizontal plane y = 0: the lower half is the reflection of the upper, with inverted brightness. [operator mirror_y] |
| `axiom_of_maria` | number | deformation | op | C1 -> C2 -> D3 -> SO(3) shell | Four-step construction: one sphere splits into two (C2), a third appears between them on a triangle (D3), and the three are enclosed by a fourth, a sphere shell that holds them as one. [operator one_two_three_four] |
| `anima_mundi` | principle | setting | field | SO(3) | Volumetric density field filling the scene, density 1/(1 + r^2) centred on the form, slowly breathing; the form is its densest point. |
| `lumen_naturae` | principle | surface | op | inherits | Scintillae: emissive points scattered over the base (Poisson spacing 0.08), count rising with clarity. |
| `transmutation` | event | deformation | op | lerp of the two groups | SDF morph between the current base and a target base (lerp of distance fields), with the grain changing along a moving front. [operator morph] |
| `arbor_philosophica` | emblem | base | assembly | C3 branching | Branching tree: capsule segments in an L-system (branch angle 28 degrees, 3-5 levels, depth from form.depth) growing up from the floor of the vessel; seven small spheres as fruit, one per planetary metal. [glyphs saturn, jupiter, mars, sol, venus, mercury, luna] |

### Jungian alchemy (11)

| Symbol | Kind | Role | Primitive | Symmetry | Construction |
|---|---|---|---|---|---|
| `mixtum_compositum` | figure | base | assembly | C1 (a C2 pair that has not separated) | A prolate ellipsoid (0.35, 0.7, 0.35) and an oblate one (0.6, 0.3, 0.6) fused by smooth union k 0.45 along an off-axis seam (tilted 23 degrees); each carries half an attribute, half a crown on one, half a veil on the other; their lobes are offset by a quarter turn so the pair never settles into a mirror. [attributes half_crown, half_veil] |
| `unus_mundus` | principle | deformation | op | the setting's group | Seamless union of form, vessel and setting: smooth union of all three distance fields with k rising to 1, so nothing is outside the one body. [operator union_all] |
| `anima_figure` | figure | base | assembly | C-infinity about y | Body: soft lathe (profile of white_queen, waist 0.22) inside a translucent veil shell (onion offset 0.08, flutter noise). Four stage constructions blended by the stage spread: Eve, broad low organic blob, centre of mass at y -0.3; Helen, sculpted smooth lathe with waist at the golden section of its height; Mary, veiled lathe with a halo torus and cupped inner shell; Sophia, transparent with a dodecahedral strut crown and inner points of light. [attributes veil, halo, crown] |
| `animus_figure` | figure | base | assembly | C-infinity about y (power, word), C3 (action), I (meaning) | Body: firm, articulated. Four stage constructions blended by the stage spread: physical power, wide rounded box (0.6, 0.5, 0.45) on a broad stance; action, an elongated tetrahedral prism pointing along the motion vector; word, a column (cylinder r 0.25) with an incised band of glyphs and a speaking aperture; meaning, a lantern, a hollow icosahedral strut lattice with an inner light. [attributes lamp] |
| `syzygy` | figure | base | assembly | C2 about y | Two bodies (the anima and animus constructions at scale 0.55) on a horizontal axis at x = +/-0.6, facing, joined by a thin bridge capsule (r 0.03). |
| `shadow` | figure | base | assembly | the primary's group, displaced | A dark offset copy of the primary displaced away from the key light (behind and below, 0.3), smudged (smoothing raised, displacement low-passed), light-absorbing; where it is owned it joins the primary by smooth union, where it is not it stays apart. [attributes double] |
| `self_mandala` | figure | base | assembly | D4h | Quaternity: a sphere (r 0.45) inside a cube (half-edge 0.6, wire struts) inside a sphere shell (r 1.0, thin); four lobes on the equator (D4); a still centre point. |
| `individuation` | event | deformation | op | toward D4h | Drives the position on the individuation track; with position p the shadow's union with the primary rises (k 0.5*p) and the symmetry of the primary is raised toward D4. [operator integrate] |
| `projection_alchemical` | principle | deformation | op | C1 | Doubled image: a copy of the primary's strongest attribute is cast outward along the view axis 1.5 units onto another figure or onto a plane, sharp-edged but hollow (onion 0.01). [operator cast_copy] |
| `senex` | figure | base | solid | O | Heavy cube (half-edge 0.55), hard edges, crack network on every face; Saturn glyph incised; grey. [solid cube; glyph saturn] |
| `puer` | figure | base | assembly | sigma | Light sphere (r 0.35) with two wing membranes (span 1.1), positioned above centre (y +0.4). [attributes wings] |

### Dante, Commedia (39)

| Symbol | Kind | Role | Primitive | Symmetry | Construction |
|---|---|---|---|---|---|
| `dante_dark_wood` | place | setting | field | none (jittered lattice) | Forest field: vertical capsule trunks (r 0.05-0.09) by domain repetition on a 0.4 grid with jitter 0.15, thorn cones on the trunks, canopy closing overhead; no straight lane through it. |
| `dante_three_beasts` | figure | deformation | assembly | D3 (one body at each vertex) | Three bodies on a triangle (circumradius 1.3) pressing inward on the form: the leopard, a lithe ellipsoid (0.25, 0.2, 0.5) with spotted (Voronoi) surface; the lion, a sphere (r 0.3) with a mane of radial cones (stellated icosahedron); the she-wolf, a gaunt long capsule (r 0.12, length 0.8) with rib grooves. [operator press_inward] |
| `dante_virgil` | figure | base | assembly | C24 (wreath) | Guide: a matte laurel wreath (torus R 0.35, r 0.05, with 24 polar-repeated leaf bumps) around a small steady lamp sphere (r 0.08); placed 0.8 ahead of the form along the track direction; walks with it to the summit of Purgatory and there stops. [attributes wreath, lamp, ahead] |
| `dante_beatrice` | figure | base | assembly | SO(3) shells | Three concentric shells in the virtue colours: a white veil (outer, translucent, r 0.6), a green mantle (r 0.5), a flame-red core (r 0.35); placed ahead and above the form; brightness steps up at each heaven station. [attributes veil, ahead] |
| `dante_bernard` | figure | base | lathe | C-infinity broken by the bow | A still white cowl: hooded lathe (cone with a hood opening) bowed toward the centre of the rose, axis pointing at the three circles; no motion. [attributes cowl] |
| `dante_inferno` | place | setting | lathe | C9 order of rings, C-infinity about y | Inverted stepped funnel: nine annular terraces descending inward, ring k at radius R(1 - k/10) and depth 0.6k; the eighth ring grooved into ten concentric ditches (Malebolge); a flat ice disc at the bottom (Cocytus). |
| `dante_purgatorio` | place | setting | lathe | C7 order of ledges, C-infinity about y | Mountain: a frustum cone rising from a sea plane, seven annular ledges cut into its flank, the three gate steps at the foot, a level plateau with a light forest at the summit. |
| `dante_paradiso` | place | setting | assembly | SO(3) shells, order 9 | Nine concentric transparent sphere shells (radii 1.5 to 6, logarithmic), each rotating faster than the one inside; beyond them uniform light. |
| `dante_contrapasso` | principle | deformation | op | the deformation's own group, doubled | Mirror rule: the strongest active deformation is applied to its own source again, inverted in sign and repeated without end (the storm that drives, the split that divides). [operator reflect_deformation] |
| `dante_nine_circles` | number | deformation | op | C9 with emphasised C3 | Nine stacked concentric rings descending and narrowing around the base (ring radius 1.2 - 0.1k, y -0.12k), counted in three groups of three (incontinence, violence, fraud). [operator ring_stack] |
| `dante_gate_steps` | colour | surface | assembly | C1 stack | Three stacked slabs under the form (each 0.08 high): polished white marble (mirror), dark cracked stone, blood-red porphyry. |
| `dante_seven_ps` | emblem | surface | glyph | C1 row of 7 | Seven P glyphs (vertical stroke with an upper half-ring) incised on the upper front of the form in a row; one is erased at each terrace station. [glyph p_mark] |
| `dante_seven_terraces` | number | deformation | op | C7 order | Seven annular ledges cut into the base from bottom to top (ledge depth 0.04), each ledge carrying its vice's treatment: pride weighted down, envy seamed shut, wrath smoked, sloth running, avarice face down, gluttony thinned, lust in flame. [operator ledges] |
| `dante_wall_of_fire` | place | setting | lathe | C-infinity about y | A vertical cylindrical curtain of flame (r 1.3, upward noise displacement), crossed once by the form. |
| `dante_earthly_paradise` | place | setting | field | none (open lattice) | Plateau with an open forest (trunk spacing 1.0, rounded crowns) and two streams from one source; light wind. |
| `dante_griffin` | figure | base | assembly | C1 (front/back) | Two natures in one: a body split by a vertical plane, the front half faceted gold with tetrahedral feather spikes (eagle), the rear half smooth white mingled with red (lion), joined by smooth union k 0.1; two chariot wheels (tori) behind. |
| `dante_lethe` | substance | surface | op | inherits | A cool flowing ribbon passes over the form and washes it: inscriptions (the seven P's) and the shadow's smudge are erased. [operator wash] |
| `dante_eunoe` | substance | surface | op | inherits | A second ribbon from the same source restores and brightens the form's own glyphs. [operator restore] |
| `dante_theological_virtues` | colour | surface | assembly | C3 about y | Three swept tubes (r 0.03), red, green and white, braided as a triple helix around the form. |
| `dante_nine_heavens` | number | deformation | op | order 9, SO(3) | Nine nested sphere shells around the form, each rotating; order 9. [operator nested_shells] |
| `dante_heaven_moon` | place | setting | lathe | SO(3) | Heaven shell 1: pearl surface like a face seen in water. |
| `dante_heaven_mercury` | place | setting | lathe | C_n quick orbit | Heaven shell 2: small quick lights circling the form. |
| `dante_heaven_venus` | place | setting | lathe | C12 ring | Heaven shell 3: a circling dance of lights in one ring. |
| `dante_heaven_sun` | place | setting | lathe | C12 x 2 | Heaven shell 4: two concentric garlands of 12 lights each around the form. |
| `dante_heaven_mars` | place | setting | lathe | D4 | Heaven shell 5: a Greek cross of red lights on the shell. |
| `dante_heaven_jupiter` | place | setting | lathe | sigma (the eagle) | Heaven shell 6: lights that spell letters, then gather into an eagle silhouette. |
| `dante_heaven_saturn` | place | setting | lathe | translation along y | Heaven shell 7: a golden ladder (two rails, rungs every 0.15) rising beyond sight, lights moving up and down it. |
| `dante_heaven_fixed_stars` | place | setting | field | none (star field) | Heaven shell 8: a field of lights; the small earth visible below. |
| `dante_primum_mobile` | place | setting | lathe | C-infinity, order 9 | Heaven shell 9: transparent, fastest; a point of intense light with nine rings (angel orders) wheeling around it. |
| `dante_empyrean` | place | setting | field | SO(3) | No geometry: pure radiance surrounding everything. |
| `dante_celestial_rose` | emblem | setting | lathe | C24 per tier, C-infinity overall | Amphitheatre of petal tiers: a concave paraboloid lathe with 12 tiers, each tier a ring of petals polar-repeated n 24; white; the form at its centre. |
| `dante_three_circles` | emblem | base | assembly | D3 | Three tori of one size (R 0.6, r 0.04) sharing a centre, rotated about a common diameter at 0, 60 and 120 degrees; three colours; a human profile intaglio inside the second. |
| `dante_number_three` | number | deformation | op | D3 | Threefold repetition of the base about y. [operator polar_repeat] |
| `dante_number_nine` | number | deformation | op | C9 with C3 | Ninefold repetition, three groups of three. [operator polar_repeat] |
| `dante_numbers_33_100` | number | deformation | op | C3 + centre | Phyllotaxis of 100 points in three spiral arms of 33 plus one centre point. [operator phyllotaxis] |
| `dante_terza_rima` | principle | deformation | op | translation along the track | Interlocking chain: tori linked along the track, each taking one link from the one before (ABA BCB CDC). [operator chain] |
| `dante_cocytus` | place | setting | lathe | C3 (Lucifer) inside C-infinity | Frozen lake: flat ice disc (r 1.6) in four concentric zones; at its centre Lucifer, a triple-lobed solid (three ellipsoid faces, red, yellow-white and black, at 120 degrees) with three pairs of blade wings, locked in ice to the chest. |
| `dante_geryon` | figure | base | assembly | helical (screw axis) | A swept tube (r 0.15 tapering to 0.03) along a descending helix (2 turns, pitch 0.8), a smooth just face cap at the head end and a hooked scorpion tail at the other; knot-and-circle surface pattern. |
| `dante_old_man_of_crete` | figure | base | assembly | sigma broken by the clay foot | A vertical stack: gold sphere head, silver box chest, copper (brass) box belly, iron capsule legs, one terracotta foot taking the weight; a crack network on every part but the head; four drip streams falling from the cracks. |

### The Chymical Wedding (34)

| Symbol | Kind | Role | Primitive | Symmetry | Construction |
|---|---|---|---|---|---|
| `cw_seven_days` | stage | deformation | op | order 7 | Seven-station track; the form advances one station per day, quickening in the tower. [operator track] |
| `cw_christian_rosenkreutz` | figure | base | assembly | sigma | Plain linen capsule with a red ribbon crossed over the shoulders (two crossed bands) and four small rose knots. [attributes ribbon_cross] |
| `cw_invitation` | event | deformation | op | C1 | A gust: directional shear along x (0.2) and a blue winged sheet with star points arriving at the form. [operator gust] |
| `cw_seal` | emblem | surface | glyph | D4 (cross) | A red wax disc with a cross glyph pressed on the front of the form. [glyph cross] |
| `cw_dungeon_dream` | event | deformation | op | order 7 | A dark tower cylinder around the form; a rope descends seven times and lifts the form one step each time. [operator lift_steps] |
| `cw_four_roses` | emblem | surface | glyph | C4 | Four rose curves (r = cos 2 theta, extruded) set in C4 around a ribbon cross on the form. [glyph rose] |
| `cw_bread_salt_water` | substance | base | assembly | D3 | Three small bodies: a loaf ellipsoid, a salt cube, a water drop, on a triangle. |
| `cw_four_ways` | place | setting | assembly | C4 broken | Crossroad: four paths radiating from the form, unequal (short and steep, long and winding, pleasant, royal). |
| `cw_dove_and_raven` | emblem | deformation | assembly | C2 | Two birds (white and black ellipsoids with wing sheets) circling each other near the form and pulling it after them. [operator pull] |
| `cw_virgo_lucifera` | figure | base | lathe | C-infinity about y | Slender lathe with a flame at its top as the scene's light source; a blue robe sheet with star points. [attributes lamp] |
| `cw_scales` | event | deformation | assembly | sigma (two pans) | A balance beam above the form: the form hangs in one pan, weights are added to the other; the beam's tilt is the outcome. [operator weigh] |
| `cw_seven_weights` | number | deformation | op | order 7 | Seven cylinders of increasing size in a row, added one at a time. [operator count] |
| `cw_draught_of_oblivion` | substance | surface | op | inherits | Dulling: surface detail blurred, inscriptions faded. [operator dull] |
| `cw_golden_fleece` | emblem | surface | assembly | C-infinity about y | A gold fleece collar (torus with fibre displacement) around the form. [attributes collar] |
| `cw_flying_lion` | emblem | base | assembly | sigma | Heavy sphere (r 0.45) with two wing membranes: the fixed made volatile. [attributes wings] |
| `cw_fountain_lion` | emblem | vessel | assembly | C1 | A fountain column with a lion's sword blade and tablet; running water around the form's base. |
| `cw_royal_persons` | figure | base | assembly | D3 of C2 pairs | Six crowned capsules in three pairs on a triangle. [attributes crown] |
| `cw_sun_house_play` | event | setting | assembly | sigma | A proscenium frame (box arch) in front of the form; the wedding acted in advance as small figures. |
| `cw_beheading` | event | deformation | op | inherits | Cut: a horizontal plane removes the top 20 percent of each royal body; the cap falls; a golden goblet (lathe) catches the red. [operator cap_cut] |
| `cw_moor_executioner` | figure | base | assembly | C1 | A dark heavy block with an axe (box plus wedge), itself cut after the work. |
| `cw_seven_ships` | event | setting | assembly | translation, order 7 | Seven small hulls (half-ellipsoids) with flame points crossing dark water in a line. |
| `cw_sleeping_venus` | figure | base | lathe | C-infinity about x | A recumbent smooth lathe form (axis horizontal) under a silk coverlet shell in a vault. [attributes veil] |
| `cw_transgression` | event | deformation | op | C1 | A thin cone pricks the surface; the mark persists to the last station. [operator prick] |
| `cw_tower_of_olympus` | place | setting | assembly | D4 x order 7 | Square tower of seven stacked square prisms, each 0.9 the width of the one below, on an island disc; the form rises one floor per station. |
| `cw_seven_floors` | number | deformation | op | order 7 | Seven-level stacking of the form's stations. [operator stack] |
| `cw_golden_globe` | vessel | vessel | lathe | SO(3) | Gold sphere shell (r 1.1, opaque) split at the equator, heated by a focused beam; it opens on the egg. [profile (0,-1.1) (1.1,0) (0,1.1)] |
| `cw_egg` | substance | base | lathe | C-infinity about y | Ovoid lathe (1 : 1.3), smooth shell, slow warmth. |
| `cw_bird` | body | base | assembly | sigma | Ellipsoid body with two wings and a beak cone; colour runs black, white, many-coloured along its track position. [attributes wings] |
| `cw_bird_sacrifice` | event | deformation | op | C2 (two moulds) | The head is removed, the body calcined to ash and cast into two moulds. [operator cap_cut] |
| `cw_homunculi` | body | base | assembly | C2 | Two small translucent capsules side by side, still, waiting. |
| `cw_fire_from_above` | event | deformation | op | C-infinity about y | A vertical beam from above through a roof opening, flaring into the figures through trumpet cones. [operator beam_down] |
| `cw_knights_golden_stone` | emblem | base | assembly | C5 | Gold stone medallion with five arms. |
| `cw_five_articles` | principle | deformation | op | C5 | Fivefold repetition about the form's axis. [operator polar_repeat] |
| `cw_doorkeeper` | event | setting | assembly | sigma | A gate of two pillars and a lintel; the form stands still at the threshold. |

### Descartes (Aczel) (30)

| Symbol | Kind | Role | Primitive | Symmetry | Construction |
|---|---|---|---|---|---|
| `descartes_secret_notebook` | emblem | surface | glyph | C1 | A small closed book slab whose cover carries rows of figurate-number dots. [glyph dots] |
| `descartes_papers_in_seine` | event | deformation | op | inherits | Soaking: wrinkled displacement and wet sheen, then slow drying (displacement relaxes). [operator soak] |
| `descartes_leibniz_copy` | event | deformation | op | C2 (original and copy) | A copy of the form at lower resolution, offset beside it; the copy survives if the original fades. [operator copy] |
| `descartes_cryptic_sequences` | number | surface | op | T | The surface replaced by a lattice of points in figurate (tetrahedral) numbers: 1, 4, 10, 20. [operator figurate_lattice] |
| `descartes_regular_solids` | emblem | base | solid | the solids' groups T, O, I | The five regular solids; as primary, all five arranged on a ring (C5) around a common centre; as secondary, the selector of the primary's Platonic solid. [solid all] |
| `descartes_polyhedron_formula` | principle | deformation | op | preserves the group across duals | Invariant on morphs between solids: they pass through truncations and duals so V - E + F stays 2 at every step. [operator euler_invariant] |
| `descartes_stove_heated_room` | place | setting | assembly | D4 | A small warm box room closely enclosing the form; walls glow warm. |
| `descartes_three_dreams` | event | deformation | op | order 3 | Three-step sequence: whirlwind twist, spark burst, then two books appearing and vanishing. [operator sequence] |
| `descartes_first_dream` | event | deformation | op | C1 | Whirlwind: twist about a tilted axis; the left side spins, the right side shrinks (x < 0 scaled 0.8). [operator twist] |
| `descartes_melon` | emblem | base | solid | C12 about y | Ribbed ellipsoid (12 lobes). |
| `descartes_second_dream` | event | deformation | op | SO(3) burst | Sparks scattered from the form in one burst. [operator burst] |
| `descartes_third_dream` | event | deformation | op | C2 | Two book slabs appear beside the form and vanish. [operator appear] |
| `descartes_corpus_poetarum` | emblem | surface | glyph | sigma | An open book (two planes in a V) with a question glyph. [glyph question] |
| `descartes_est_et_non` | principle | deformation | op | C2 in time | The base alternates between solid and hollow (onion 0.02). [operator toggle] |
| `descartes_olympica` | emblem | surface | glyph | C1 | A closed private notebook slab carried at the form's side. |
| `descartes_larvatus_prodeo` | principle | surface | op | sigma | Mask: an offset shell (0.05) covering the front hemisphere in a different finish, hiding the base surface beneath. [attributes mask] |
| `descartes_polybius_cosmopolitanus` | figure | surface | op | sigma | A name-mask: the larvatus mask carrying a rose-cross glyph. [glyph rose_cross; attributes mask] |
| `descartes_rosicrucian_link` | principle | surface | glyph | D4 | A veiled rose-cross glyph (cross with a rose at the crossing) at opacity 0.4 on the form. [glyph rose_cross] |
| `descartes_faulhaber` | figure | deformation | op | translation | Columns of numbers: the form sliced into vertical columns of counted cells. [operator columns] |
| `descartes_kepler_mysterium` | emblem | base | assembly | each shell its own group; shared centre | Kepler's nesting: sphere (Saturn) > cube > sphere (Jupiter) > tetrahedron > sphere (Mars) > dodecahedron > sphere (Earth) > icosahedron > sphere (Venus) > octahedron > sphere (Mercury), each solid inscribed in the sphere outside it and circumscribing the sphere inside. [solid nested] |
| `descartes_copernican_danger` | event | deformation | op | inherits | Pressure: uniform compression 0.85 and a sudden stop. [operator compress] |
| `descartes_le_monde` | event | deformation | op | inherits | Withheld: the form closed in an opaque folio shell. [operator close] |
| `descartes_compass` | vessel | vessel | assembly | sigma | Mesolabe: hinged sliding arms (capsules) opening around the form and tracing curves (mean proportionals). |
| `descartes_doubling_cube` | principle | base | solid | C3v | A cube and its double (scale 2^(1/3)) nested on a shared corner. [solid cube] |
| `descartes_method` | principle | deformation | op | lattice | Grid decomposition: the form divided into ordered voxels (cell 0.1) and re-enumerated from simplest to most complex. [operator voxelise] |
| `descartes_cogito` | principle | base | solid | SO(3) | One bright sphere (r 0.2) at the centre; everything else fades to doubt. |
| `descartes_queen_christina` | figure | base | solid | O | Cold formal crystalline figure (octahedral ice). [solid octahedron] |
| `descartes_death_stockholm` | event | deformation | op | inherits | Freeze: displacement and motion stop, frost surface. [operator freeze] |
| `descartes_skull` | body | base | assembly | sigma | Ellipsoid cranium with two orbit subtractions and inked bands; separated from any body. |
| `descartes_loreto_vow` | event | deformation | op | translation | A pilgrimage: the form moves along a path toward a distant shrine point. [operator journey] |

### Fullmetal Alchemist: Brotherhood (35)

| Symbol | Kind | Role | Primitive | Symmetry | Construction |
|---|---|---|---|---|---|
| `fmab_equivalent_exchange` | principle | deformation | op | C2 (two pans) | Volume conservation: any volume added in one place is subtracted elsewhere (distance field renormalised to constant volume); two pans. [operator conserve_volume] |
| `fmab_three_steps` | operation | deformation | op | order 3 | Comprehend (wire lattice overlay), deconstruct (voxel shatter), reconstruct (re-form as the target). [operator three_steps] |
| `fmab_transmutation_circle` | emblem | surface | glyph | D6 | A floor glyph under the form: outer ring with inscribed hexagram and inner ring, flashing. [glyph transmutation_circle] |
| `fmab_human_transmutation` | operation | deformation | op | C1 | Tearing: black tendrils (thin swept tubes) pull the form apart from its centre, convulsive, then stop. [operator tear] |
| `fmab_human_transmutation_taboo` | principle | setting | assembly | sigma | A sealed door slab in front of the form. |
| `fmab_gate` | place | setting | assembly | sigma | A tall double-door slab (1.2 x 2 x 0.2) carved with a tree diagram, standing in an infinite white void. |
| `fmab_truth` | figure | base | assembly | the primary's group | A flat white unlit silhouette (outline only) that copies the primary's silhouette. |
| `fmab_toll` | event | deformation | op | breaks one symmetry element | One lobe or limb of the form dissolves into particles and is gone. [operator remove_part] |
| `fmab_philosophers_stone` | substance | base | solid | I broken by the faces | Rounded red icosahedron, translucent gel, with faces pressing outward from inside (bump displacements). [solid icosahedron] |
| `fmab_one_is_all` | principle | deformation | op | the form's group, scale-invariant | Self-similarity: the whole form repeated as detail on its own surface (recursion depth from form.depth). [operator self_similar] |
| `fmab_dwarf_in_the_flask` | figure | base | assembly | C-infinity | A black sphere with one eye inside a flask (vas at scale 0.5). [attributes eye, in_vessel] |
| `fmab_father` | figure | base | assembly | C-infinity, roots C12 | A seated still mass with pipe roots radiating down into the floor. |
| `fmab_xerxes` | place | setting | field | none | Dry ruins: broken column field around a faded floor circle. |
| `fmab_seven_homunculi` | figure | base | assembly | C7 | Seven distinct small bodies on a ring (R 0.8), each marked with the ouroboros glyph. [glyph ouroboros] |
| `fmab_lust` | figure | base | lathe | C1 | Slim dark lathe with five blade cones extending from one side. |
| `fmab_gluttony` | figure | base | solid | C-infinity | Round sphere with a dark interior cavity (a void Gate copy) opened at the front. |
| `fmab_envy` | figure | base | blob | C1 | A mass of many small ellipsoid faces under a shifting skin; beneath, a small weak core. |
| `fmab_greed` | figure | base | solid | O | A diamond-hard octahedral shell around a soft body. [solid octahedron] |
| `fmab_sloth` | figure | base | solid | D2 | Massive heavy rounded box (1.0 x 0.8 x 0.7). |
| `fmab_wrath` | figure | base | assembly | sigma | Steel-edged slim blade form with a single eye. [attributes eye, blade] |
| `fmab_pride` | figure | setting | op | C1 | Flat liquid darkness on the ground plane, full of eyes, spreading where light casts shadow. |
| `fmab_ouroboros_mark` | emblem | surface | glyph | D6 inside C1 | Winged ouroboros ring around a hexagram, tattooed on the form. [glyph ouroboros] |
| `fmab_hohenheim` | figure | base | solid | C-infinity | A worn capsule, translucent, with a dense red cloud of points inside: a living stone. |
| `fmab_nationwide_transmutation_circle` | emblem | setting | glyph | D6 | A country-sized circle glyph on the ground with nodes at the hexagram points. [glyph transmutation_circle] |
| `fmab_promised_day` | event | setting | op | C_n radial | Radial cracks across the ground and a darkening sky disc. |
| `fmab_eclipse` | event | base | assembly | C-infinity | A black disc occluding a bright disc, leaving a white rim. [glyphs sol, luna] |
| `fmab_alkahestry` | principle | surface | glyph | C5 | Fine flowing lines and five-pointed arrays distributed around the form. [glyph pentagram] |
| `fmab_dragons_pulse` | substance | setting | field | none | Branching veins under the ground plane, pulsing. |
| `fmab_elric_brothers` | figure | base | assembly | C2 broken | A pair: one body with a steel limb, one empty armour shell. |
| `fmab_automail` | body | deformation | op | breaks one symmetry element | One lobe replaced by articulated steel segments (capsules with joints). [operator replace_part] |
| `fmab_soul_armour` | vessel | vessel | assembly | sigma | A hollow armour shell (onion of a rounded box-capsule, wall 0.04) with a seal glyph drawn inside; empty. [glyph transmutation_circle] |
| `fmab_final_exchange` | event | deformation | op | SO(3) burst | The Gate slab shatters into light particles; release. [operator shatter_light] |
| `fmab_flamel` | emblem | surface | glyph | sigma | Serpent on a cross, crowned and winged, on the back of the form. [glyph flamel] |
| `fmab_chimera` | body | base | assembly | C1 | Two different solids fused by hard union (no smoothing), mismatched surfaces. |
| `fmab_rebound` | event | deformation | op | C1 | Violent recoil: outward arcs (lightning lines) and an inward collapse. [operator recoil] |

### Castlevania (27)

| Symbol | Kind | Role | Primitive | Symmetry | Construction |
|---|---|---|---|---|---|
| `castlevania_dracula` | figure | base | assembly | sigma | Tall dark capsule with a cape shell from the shoulders and brass instrument rings. [attributes cape] |
| `castlevania_lisa` | figure | base | lathe | C-infinity | Small linen lathe with a glass flask and herb sprigs. |
| `castlevania_lisa_burning` | event | deformation | op | C1 | Fire consumes from below without refining; smoke. [operator burn] |
| `castlevania_dracula_and_lisa` | figure | base | assembly | C2 broken | Two capsules of unequal height joined at the hands by a bridge. |
| `castlevania_castle` | vessel | vessel | assembly | C8 | Gothic keep cylinder with polar-repeated spires (cones, n 8) and a toothed gear ring around its middle; it can displace itself. |
| `castlevania_belmont_hold` | place | setting | assembly | translation | Underground barrel vault lined with shelves (box repetition). |
| `castlevania_forgemaster` | figure | base | assembly | C1 | A figure block with hammer and anvil. |
| `castlevania_forging` | operation | deformation | op | inherits | Casting: the form goes molten, then sets, and a spark is set into it. [operator cast] |
| `castlevania_night_creature` | body | base | assembly | sigma, swarm | Sinew-and-bone body with leathery wings, many copies swarming. [attributes wings] |
| `castlevania_hector` | figure | base | assembly | C1 | Soft small form with animal companions (small spheres) around it. |
| `castlevania_isaac` | figure | base | assembly | sigma | Weathered figure with engraved scar lines, walking. |
| `castlevania_isaac_journey` | event | setting | op | translation | Changing landscapes along the track. |
| `castlevania_mirror` | vessel | vessel | assembly | sigma | An oval frame with a liquid glass plane the form steps through. |
| `castlevania_saint_germain` | figure | base | assembly | sigma | Worn-coat figure with a door frame attribute. |
| `castlevania_infinite_corridor` | place | setting | field | translation, kaleidoscope C6 | Door frames repeated along a receding corridor, kaleidoscopic colour. |
| `castlevania_lost_love` | figure | base | assembly | the primary's group | A faint fading silhouette (opacity 0.2) at the far end of the corridor. |
| `castlevania_rebis` | body | base | assembly | C2 forced | Two bodies stitched into one: two capsules fused by hard union along a grooved seam with stitch marks; two hearts out of phase. [attributes second_head] |
| `castlevania_death` | figure | base | assembly | C1 | Cloaked cone with many mask ellipsoids. |
| `castlevania_resurrection` | event | deformation | op | inherits | Inflation from flat: the form fills out from a collapsed sheet. [operator inflate] |
| `castlevania_hell` | place | setting | field | none | Seething scorched rock basin with heat haze. |
| `castlevania_speakers` | figure | base | assembly | C1 | Travelling carts and woven cloth around the form. |
| `castlevania_sypha` | operation | deformation | op | T and O alternating | Elemental bursts: fire tetrahedra and frost spikes alternating from the form. [operator burst] |
| `castlevania_alucard` | figure | base | assembly | sigma | Slim form split light and dark (silk and steel), poised. |
| `castlevania_trinity` | figure | base | assembly | D3 | Three interlocking forms on a triangle. |
| `castlevania_council_of_sisters` | figure | base | assembly | C4 | Four seated forms around a square. |
| `castlevania_carmilla` | figure | base | assembly | C1 | Ice-and-silk figure with a crystalline crown. [attributes crown] |
| `castlevania_lenore` | figure | base | assembly | C-infinity | Soft polished figure with a ring. |

## Appendix B. Every selection mapping

Profile key -> scene parameter -> rule -> status -> basis. Origin `lexicon` rows are the lexicon's own bindings; `forms (new binding)` and `forms (direct)` are this document's proposals.

| Profile key | Scene parameter | Rule | Status | Basis |
|---|---|---|---|---|
| `pas.ei.primitive` | `form.candidates` | any: +prima_materia | proposed | The PAS Primitive level is the inherent pattern present from birth, the raw material on which the acquired layers are built, as the prima materia is the raw material of the opus. (lexicon) |
| `pas.rf.primitive` | `form.candidates` | any: +prima_materia | proposed | As for pas.ei.primitive: the native endowment is the first matter that compensation and modification work on. (lexicon) |
| `pas.au.primitive` | `form.candidates` | any: +prima_materia | proposed | As for pas.ei.primitive: the native endowment is the first matter that compensation and modification work on. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | Turbulence as primary object: high: +massa_confusa | proposed | Bollas's turbulence sought as the shape of the object is read as a chosen return to the unseparated, warring mass before differentiation. (lexicon) |
| `borderline.features.*` | `form.candidates` | 4 Intense moods: high: +massa_confusa | proposed | Intense, mixed and unseparated affect is the psychological face of the confused mass. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | both: +mixtum_compositum | proposed | When the module cannot route to one figure, the undifferentiated two-in-one is the image the project gives that state. (lexicon) |
| `anima_animus.input.presentation` | `form.candidates` | 4 (neither masculine nor feminine): +mixtum_compositum | proposed | A presentation that is neither masculine nor feminine holds masculine and feminine unseparated, as the mixtum compositum does. (lexicon) |
| `anima_animus.anima.stage.1` | `form.candidates` | both stage spreads flat or low, figure not yet differentiated: +mixtum_compositum | sourced | Gullì (2014, pp. 3, 11) reads the mixtum compositum as the undifferentiated image from which anima and animus figures later come to light. (lexicon) |
| `anima_animus.animus.stage.1` | `form.candidates` | both stage spreads flat or low, figure not yet differentiated: +mixtum_compositum | sourced | Gullì (2014, pp. 5, 11) stages the animus that differentiates out of the mixtum compositum at von Franz's first level, mere physical power. (lexicon) |
| `jyotish.sade_sati_phase` | `form.candidates` | peak (1st): +nigredo | proposed | Saturn is the planet of lead and of the nigredo, and the peak of Sade Sati is Saturn's transit over the natal Moon sign. (lexicon) |
| `jyotish.sade_sati_phase` | `form.candidates` | rising (12th): +nigredo | proposed | Saturn's approach to the Moon sign is read as the descent into the blackening. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Saturn: +nigredo | proposed | The Saturn period is read as a time under the rule of lead and the blackening. (lexicon) |
| `borderline.states.*` | `form.candidates` | depressive: high: +nigredo | proposed | Jung and Edinger read the nigredo as depression and the dark night of the soul. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | The vertiginous self: high: +nigredo | proposed | "The catastrophic feels enlivening": the subject lives near the black stage and is drawn back into it. (lexicon) |
| `jyotish.sade_sati_phase` | `form.candidates` | setting (2nd): +albedo | proposed | Saturn leaving the Moon sign is read as the washing that follows the blackening. (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Venus: +cauda_pavonis | proposed | Splendor Solis places the peacock under Venus; a Venus sub-period is read as a time of the many colours. (lexicon) |
| `jyotish.sade_sati_phase` | `form.candidates` | peak (1st): +putrefactio | proposed | The rotting under Saturn's heat is read into the peak of the Saturn transit. (lexicon) |
| `jyotish.sade_sati_phase` | `form.candidates` | peak (1st): +mortificatio | proposed | Saturn as the killer and the grave is read into the peak of Sade Sati. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | Catastrophe affinity: high: +mortificatio | proposed | The pull toward disaster and the "devoted victim" is read as an unconscious seeking of the killing operation. (lexicon) |
| `borderline.dsm.5` | `form.candidates` | high: +mortificatio | proposed | Self-harm is read as a concretised, unconscious mortificatio, carried out on the body instead of on the attitude. (lexicon) |
| `borderline.dsm.8` | `form.candidates` | high: +calcinatio | proposed | Edinger's calcinatio is the fire of frustrated desire and rage; intense anger is read as that fire. (lexicon) |
| `borderline.ampd.*` | `form.candidates` | Antagonism: high: +calcinatio | proposed | The hostile trait domain is read as fire turned outward, before it is contained in the vessel. (lexicon) |
| `borderline.feeds.pas.regression.value` | `form.candidates` | high: +solutio | proposed | Edinger's solutio is regression, the return of the dissolved state; the PAS return of the Primitive under stress is read as it. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | Widening gyre: high: +solutio | proposed | Bollas's flooding of the self and the listener is read as a solutio that is not contained. (lexicon) |
| `qcae.emotion_contagion` | `form.candidates` | high: +solutio | proposed | Being dissolved into another's feeling is read as the water operation. (lexicon) |
| `borderline.dsm.2` | `form.candidates` | high: +separatio | proposed | Alternation between idealisation and devaluation is read as a separatio stuck in its first cut, light and dark held apart without the later union. (lexicon) |
| `anima_animus.figure.divergent` | `form.candidates` | true: +separatio | proposed | When compensatory and eros figures diverge, the opposites have separated and are carried by two different figures. (lexicon) |
| `anima_animus.polarity.gap` | `form.candidates` | small: +coniunctio | proposed | A small gap between self and observer polarity is read as a figure owned and joined rather than projected onto the other. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | Merger through affliction: high: +coniunctio | proposed | Bollas's "communion of turbulence" is read as a lesser, unconscious coniunctio, the union that ends in the nigredo. (lexicon) |
| `pas.ei.compensation` | `form.candidates` | u+, u, c or c+: +coagulatio | proposed | The PAS Compensation is an acquired, fixed adjustment set in childhood on the Primitive, read as a first coagulation of the native matter. (lexicon) |
| `pas.rf.compensation` | `form.candidates` | u+, u, c or c+: +coagulatio | proposed | As for pas.ei.compensation. (lexicon) |
| `pas.au.compensation` | `form.candidates` | u+, u, c or c+: +coagulatio | proposed | As for pas.ei.compensation. (lexicon) |
| `pas.ei.modification` | `form.candidates` | u+, u, c or c+: +coagulatio | proposed | The PAS Modification is the adult surface laid over the Basic level, a second, less stable coagulation. (lexicon) |
| `pas.rf.modification` | `form.candidates` | u+, u, c or c+: +coagulatio | proposed | As for pas.ei.modification. (lexicon) |
| `pas.au.modification` | `form.candidates` | u+, u, c or c+: +coagulatio | proposed | As for pas.ei.modification. (lexicon) |
| `borderline.dsm.3` | `form.candidates` | low: +coagulatio | proposed | A stable self-image is read as a coagulated identity. (lexicon) |
| `borderline.dsm.9` | `form.candidates` | high: +sublimatio | proposed | Edinger warns that sublimatio carried too far loses the body; dissociation is read as that extreme. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | Retreat and return: high: +solve_et_coagula | proposed | Withdrawal to recover and return to the object is read as a dissolving and recoagulating rhythm. (lexicon) |
| `borderline.features.*` | `form.candidates` | 1 Sudden mood shifts: high: +solve_et_coagula | proposed | Rapid alternation of states is read as solve et coagula without the vessel that makes it cumulative. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | animus: +red_king | proposed | Jung reads the Rosarium pair as adept and soror; the king is the masculine figure the module calls the animus when it is the operative one. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | anima: +white_queen | proposed | Jung reads the queen of the Rosarium as the anima; she stands for the figure when the module routes to the anima. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | both, with both stage spreads weighted at stages 3-4: +rebis | proposed | Both figures developed and held together is the differentiated two-in-one the Rebis pictures, unlike the unseparated mixtum compositum. (lexicon) |
| `anima_animus.input.presentation` | `form.candidates` | 4 (neither masculine nor feminine): +rebis | proposed | A presentation that is neither masculine nor feminine is read as the double thing when the figures are differentiated. (lexicon) |
| `anima_animus.anima.stage.4` | `form.candidates` | high: +rebis | proposed | Sophia, the anima's fourth stage, joined with a developed animus is read as the Rebis. (lexicon) |
| `anima_animus.animus.stage.4` | `form.candidates` | high: +rebis | proposed | The man of meaning, the animus's fourth stage, joined with a developed anima is read as the Rebis. (lexicon) |
| `borderline.features.*` | `form.candidates` | 1 Sudden mood shifts: high: +mercurius | proposed | Mercurius is the volatile, shape-changing spirit that will not stay fixed. (lexicon) |
| `jyotish.positions.Mercury` | `form.candidates` | the graha's position: +mercurius | proposed | Mercurius takes his name and character from the planet; the philosophical principle is not the same as the metal, so this link is the project's. (lexicon) |
| `soir.desire` | `form.candidates` | high: +sulphur | proposed | Jung reads alchemical sulphur as desire and compulsion; sociosexual desire is read as its heat. (lexicon) |
| `borderline.dsm.4` | `form.candidates` | high: +sulphur | proposed | Impulsivity is read as sulphur's compulsive burning before it is bound. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | Screen objects and the contractual false self: high: +salt | proposed | The affectless fixed body that keeps the soul outside is read as salt without its bitterness and wisdom. (lexicon) |
| `jyotish.positions.Sun` | `form.candidates` | the graha's position: +sol | sourced | The alchemical canon gives the Sun as the planet of gold and of Sol (Splendor Solis, Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Sun: +sol | sourced | The Sun period is the period of the planet of gold in the planet-metal correspondence (Splendor Solis, Jung CW 14). (lexicon) |
| `jyotish.positions.Moon` | `form.candidates` | the graha's position: +luna | sourced | The alchemical canon gives the Moon as the planet of silver and of Luna (Splendor Solis, Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Moon: +luna | sourced | The Moon period is the period of the planet of silver in the planet-metal correspondence (Splendor Solis, Jung CW 14). (lexicon) |
| `jyotish.moon_sign` | `form.candidates` | any: +luna | proposed | The natal Moon sign is read as Luna's place in the chart. (lexicon) |
| `soir.behavior` | `form.candidates` | high: +green_lion | proposed | The green lion is raw instinctual appetite; sociosexual behaviour is read as its devouring. (lexicon) |
| `borderline.dsm.4` | `form.candidates` | high: +green_lion | proposed | Raw devouring appetite is read into impulsivity. (lexicon) |
| `borderline.dsm.7` | `form.candidates` | high: +ascensio_animae | proposed | The body left without its soul is read as chronic emptiness. (lexicon) |
| `borderline.dsm.7` | `form.candidates` | high: +caput_mortuum | proposed | Chronic emptiness is read as the spent residue left after the spirit has gone. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | Fullness and emptiness: high: +caput_mortuum | proposed | Bollas's emptiness after the storm is read as the dead head left in the vessel. (lexicon) |
| `jyotish.positions.Saturn` | `form.candidates` | the graha's position: +metal_lead | sourced | The alchemical canon assigns lead to Saturn (Splendor Solis, planetary flasks; Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Saturn: +metal_lead | sourced | The Saturn Mahadasha is ruled by the planet that the planet-metal correspondence assigns to lead (Splendor Solis; Jung CW 14). (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Saturn: +metal_lead | sourced | As for the Mahadasha: the sub-period lord is the planet of lead in the planet-metal correspondence. (lexicon) |
| `jyotish.sade_sati_phase` | `form.candidates` | rising (12th), peak (1st) or setting (2nd): +metal_lead | proposed | Sade Sati is Saturn's transit around the natal Moon, read as a time under lead. (lexicon) |
| `jyotish.dhaiya` | `form.candidates` | dhaiya (4th) or dhaiya (8th): +metal_lead | proposed | The small Saturn transit is read as a lighter weight of lead. (lexicon) |
| `jyotish.positions.Jupiter` | `form.candidates` | the graha's position: +metal_tin | sourced | The alchemical canon assigns tin to Jupiter (Splendor Solis, planetary flasks; Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Jupiter: +metal_tin | sourced | The Jupiter Mahadasha is ruled by the planet that the planet-metal correspondence assigns to tin (Splendor Solis; Jung CW 14). (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Jupiter: +metal_tin | sourced | As for the Mahadasha: the sub-period lord is the planet of tin in the planet-metal correspondence. (lexicon) |
| `jyotish.positions.Mars` | `form.candidates` | the graha's position: +metal_iron | sourced | The alchemical canon assigns iron to Mars (Splendor Solis, planetary flasks; Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Mars: +metal_iron | sourced | The Mars Mahadasha is ruled by the planet that the planet-metal correspondence assigns to iron (Splendor Solis; Jung CW 14). (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Mars: +metal_iron | sourced | As for the Mahadasha: the sub-period lord is the planet of iron in the planet-metal correspondence. (lexicon) |
| `jyotish.positions.Sun` | `form.candidates` | the graha's position: +metal_gold | sourced | The alchemical canon assigns gold to Sun (Splendor Solis, planetary flasks; Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Sun: +metal_gold | sourced | The Sun Mahadasha is ruled by the planet that the planet-metal correspondence assigns to gold (Splendor Solis; Jung CW 14). (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Sun: +metal_gold | sourced | As for the Mahadasha: the sub-period lord is the planet of gold in the planet-metal correspondence. (lexicon) |
| `jyotish.positions.Venus` | `form.candidates` | the graha's position: +metal_copper | sourced | The alchemical canon assigns copper to Venus (Splendor Solis, planetary flasks; Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Venus: +metal_copper | sourced | The Venus Mahadasha is ruled by the planet that the planet-metal correspondence assigns to copper (Splendor Solis; Jung CW 14). (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Venus: +metal_copper | sourced | As for the Mahadasha: the sub-period lord is the planet of copper in the planet-metal correspondence. (lexicon) |
| `jyotish.positions.Mercury` | `form.candidates` | the graha's position: +metal_quicksilver | sourced | The alchemical canon assigns quicksilver to Mercury (Splendor Solis, planetary flasks; Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Mercury: +metal_quicksilver | sourced | The Mercury Mahadasha is ruled by the planet that the planet-metal correspondence assigns to quicksilver (Splendor Solis; Jung CW 14). (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Mercury: +metal_quicksilver | sourced | As for the Mahadasha: the sub-period lord is the planet of quicksilver in the planet-metal correspondence. (lexicon) |
| `jyotish.positions.Moon` | `form.candidates` | the graha's position: +metal_silver | sourced | The alchemical canon assigns silver to Moon (Splendor Solis, planetary flasks; Jung CW 14). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Moon: +metal_silver | sourced | The Moon Mahadasha is ruled by the planet that the planet-metal correspondence assigns to silver (Splendor Solis; Jung CW 14). (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Moon: +metal_silver | sourced | As for the Mahadasha: the sub-period lord is the planet of silver in the planet-metal correspondence. (lexicon) |
| `jyotish.positions.Saturn` | `form.candidates` | the graha's position: +planet_saturn | sourced | The same planet: Jyotish's graha Saturn and the alchemical planet Saturn are one body, whose metal the alchemical canon gives as lead (Splendor Solis). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Saturn: +planet_saturn | sourced | The Saturn period is ruled by the planet the alchemical canon pairs with lead (Splendor Solis). (lexicon) |
| `jyotish.sade_sati_phase` | `form.candidates` | rising (12th), peak (1st) or setting (2nd): +planet_saturn | proposed | Sade Sati is Saturn's own transit, read as a time under the alchemical Saturn. (lexicon) |
| `jyotish.positions.Jupiter` | `form.candidates` | the graha's position: +planet_jupiter | sourced | The same planet: Jyotish's graha Jupiter and the alchemical planet Jupiter are one body, whose metal the alchemical canon gives as tin (Splendor Solis). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Jupiter: +planet_jupiter | sourced | The Jupiter period is ruled by the planet the alchemical canon pairs with tin (Splendor Solis). (lexicon) |
| `jyotish.positions.Mars` | `form.candidates` | the graha's position: +planet_mars | sourced | The same planet: Jyotish's graha Mars and the alchemical planet Mars are one body, whose metal the alchemical canon gives as iron (Splendor Solis). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Mars: +planet_mars | sourced | The Mars period is ruled by the planet the alchemical canon pairs with iron (Splendor Solis). (lexicon) |
| `jyotish.positions.Venus` | `form.candidates` | the graha's position: +planet_venus | sourced | The same planet: Jyotish's graha Venus and the alchemical planet Venus are one body, whose metal the alchemical canon gives as copper (Splendor Solis). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Venus: +planet_venus | sourced | The Venus period is ruled by the planet the alchemical canon pairs with copper (Splendor Solis). (lexicon) |
| `jyotish.positions.Mercury` | `form.candidates` | the graha's position: +planet_mercury | sourced | The same planet: Jyotish's graha Mercury and the alchemical planet Mercury are one body, whose metal the alchemical canon gives as quicksilver (Splendor Solis). (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Mercury: +planet_mercury | sourced | The Mercury period is ruled by the planet the alchemical canon pairs with quicksilver (Splendor Solis). (lexicon) |
| `jyotish.positions.*` | `form.candidates` | any: +as_above_so_below | proposed | Reading the natal planets as images of the person is the macrocosm-microcosm correspondence the Tablet states. (lexicon) |
| `anima_animus.anima.stage.1` | `form.candidates` | spread moving between observations: +transmutation | proposed | Movement of the stage spread across retakes is read as transmutation in progress. (lexicon) |
| `anima_animus.animus.stage.1` | `form.candidates` | spread moving between observations: +transmutation | proposed | As for the anima spread. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | anima: +anima_figure | sourced | The module's anima is Jung's and von Franz's anima (von Franz 1964, quoted in Gullì 2014, p. 2). (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | both: +anima_figure | sourced | Gullì (2014, pp. 4-5) holds that every person has both figures and finds the anima beside the animus in one analysand. (lexicon) |
| `anima_animus.anima.stage.1` | `form.candidates` | Eve: +anima_figure | sourced | von Franz (1964) gives Eve as the anima's first stage. (lexicon) |
| `anima_animus.anima.stage.2` | `form.candidates` | Helen: +anima_figure | sourced | von Franz (1964) gives Helen as the second stage. (lexicon) |
| `anima_animus.anima.stage.3` | `form.candidates` | Mary: +anima_figure | sourced | von Franz (1964) gives Mary as the third stage. (lexicon) |
| `anima_animus.anima.stage.4` | `form.candidates` | Sophia: +anima_figure | sourced | von Franz (1964) gives Sophia as the fourth stage. (lexicon) |
| `anima_animus.anima.face` | `form.candidates` | positive or negative: +anima_figure | proposed | The face read by the module colours the figure: the negative anima darkens it, the positive one clears it. (lexicon) |
| `anima_animus.figure.divergent` | `form.candidates` | true: +anima_figure | proposed | When the routes diverge the anima is held by one determination and the animus by another, both active. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | animus: +animus_figure | sourced | The module's animus is Emma Jung's and von Franz's animus (Emma Jung 1957; von Franz 1964). (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | both: +animus_figure | sourced | Gullì (2014, pp. 4-6) holds that every person has both figures and stages the animus in an analysand who also showed anima figures. (lexicon) |
| `anima_animus.animus.stage.1` | `form.candidates` | Man of physical power: +animus_figure | sourced | Emma Jung's power and von Franz's Tarzan; Gullì (2014, p. 5) applies this stage to an FtM analysand's dream figure. (lexicon) |
| `anima_animus.animus.stage.2` | `form.candidates` | Man of action: +animus_figure | sourced | Emma Jung's deed; von Franz's Hemingway. (lexicon) |
| `anima_animus.animus.stage.3` | `form.candidates` | Man of the word: +animus_figure | sourced | Emma Jung's word; von Franz's Lloyd George. (lexicon) |
| `anima_animus.animus.stage.4` | `form.candidates` | Man of meaning: +animus_figure | sourced | Emma Jung's meaning; von Franz's Gandhi. (lexicon) |
| `anima_animus.animus.face` | `form.candidates` | negative: +animus_figure | sourced | von Franz and Emma Jung describe the negative animus (quoted in Gullì 2014, p. 5). (lexicon) |
| `anima_animus.figure.divergent` | `form.candidates` | true: +animus_figure | proposed | When the routes diverge the animus is held by one determination and the anima by another, both active. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | both: +syzygy | proposed | When both figures are operative they are held as a pair, the syzygy. (lexicon) |
| `anima_animus.figure.divergent` | `form.candidates` | true: +syzygy | proposed | Divergent compensatory and eros figures are read as the two members of the syzygy carried by different routes. (lexicon) |
| `anima_animus.input.orientation` | `form.candidates` | bisexual: +syzygy | proposed | Attraction to more than one gender is read as desire in the field of the syzygy, after Schwartz-Salant. (lexicon) |
| `anima_animus.input.presentation` | `form.candidates` | 4 (neither masculine nor feminine): +syzygy | proposed | A presentation that is neither masculine nor feminine compensates toward both members of the pair. (lexicon) |
| `anima_animus.anima.face` | `form.candidates` | negative: +shadow | proposed | The figure's negative face is read as still mixed with the shadow. (lexicon) |
| `anima_animus.animus.face` | `form.candidates` | negative: +shadow | proposed | As for the anima's negative face. (lexicon) |
| `anima_animus.polarity.gap` | `form.candidates` | large: +shadow | proposed | A large self-observer gap shows what others see and the subject does not own. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | both, with both stage spreads at the higher stages: +self_mandala | proposed | Integration of both figures is read, after Gullì's closing mandala, as an image of the self. (lexicon) |
| `anima_animus.anima.stage.1` | `form.candidates` | spread moving toward higher stages across observations: +individuation | proposed | Movement up the stage spread across retakes is read as individuation in progress. (lexicon) |
| `anima_animus.animus.stage.1` | `form.candidates` | spread moving toward higher stages across observations: +individuation | proposed | As for the anima spread. (lexicon) |
| `anima_animus.polarity.gap` | `form.candidates` | large: +projection_alchemical | proposed | The anima/animus module reads the self-observer polarity gap as projection, the concept Jung found in alchemy. (lexicon) |
| `borderline.feeds.anima_animus.projection.value` | `form.candidates` | high: +projection_alchemical | proposed | The borderline feed of projection onto partners (idealisation and devaluation) is read as the projection Jung found in alchemy. (lexicon) |
| `borderline.dsm.2` | `form.candidates` | high: +projection_alchemical | proposed | Idealisation and devaluation are read as the contrasexual figure projected onto the partner and withdrawn. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Saturn: +senex | proposed | Saturn is the senex's planet; the Saturn period is read as a time of the old man. (lexicon) |
| `jyotish.sade_sati_phase` | `form.candidates` | rising (12th), peak (1st) or setting (2nd): +senex | proposed | Saturn's transit over the Moon is read as the senex weighing on feeling. (lexicon) |
| `borderline.bollas.*` | `form.candidates` | The vertiginous self: high: +puer | proposed | Living at the edge, enlivened by risk, is read as the puer's flight from limit. (lexicon) |
| `borderline.features.*` | `form.candidates` | 23 Reckless person: high: +puer | proposed | Recklessness is read as the puer refusing the senex. (lexicon) |
| `anima_animus.figure.operative` | `form.candidates` | both: +castlevania_rebis | proposed | The Rebis holds a masculine and a feminine soul in one body, the image of a profile whose operative contrasexual figure is both. (lexicon) |
| `anima_animus.figure.divergent` | `form.candidates` | true: +castlevania_rebis | proposed | The series' Rebis is a forced, unresolved union of two figures, which fits a profile whose compensatory and eros figures diverge. (lexicon) |
| `anima_animus.anima.stage.4 (present)` | `form.candidates` | +cw_virgo_lucifera | proposed | As the guide and mistress of the work who knows its order, she stands at the wisdom end of the anima spread. (lexicon) |
| `anima_animus.anima.stage.2 (present)` | `form.candidates` | +cw_sleeping_venus | proposed | Beauty seen with desire and forbidden is the romantic, aesthetic level that still carries sexual elements. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Venus: +cw_sleeping_venus | proposed | The figure is the goddess whose planet is the dasha lord Venus (Shukra), significator of love and beauty. (lexicon) |
| `anima_animus.animus.stage.3 (present)` | `form.candidates` | +dante_virgil | proposed | A guide who leads by speech, teaching and reason fits the man of the word. (lexicon) |
| `anima_animus.anima.stage.3 (present)` | `form.candidates` | +dante_beatrice | proposed | In the Jungian reading she is love raised to spiritual devotion, the Mary stage. (lexicon) |
| `anima_animus.anima.stage.4 (present)` | `form.candidates` | +dante_beatrice | proposed | As the teacher who explains the order of the heavens she shades into Sophia, wisdom. (lexicon) |
| `anima_animus.animus.stage.4 (present)` | `form.candidates` | +dante_bernard | proposed | A mediator of spiritual experience who opens the final meaning fits the man of meaning. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Moon: +dante_heaven_moon | proposed | Dante's heaven of Moon and the graha Chandra are the same planet; the correspondence of the soul-type to the dasha lord is this project's mapping. (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Moon: +dante_heaven_moon | proposed | The same planetary identity, at the sub-period level. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Mercury: +dante_heaven_mercury | proposed | Dante's heaven of Mercury and the graha Budha are the same planet; the correspondence of the soul-type to the dasha lord is this project's mapping. (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Mercury: +dante_heaven_mercury | proposed | The same planetary identity, at the sub-period level. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Venus: +dante_heaven_venus | proposed | Dante's heaven of Venus and the graha Shukra are the same planet; the correspondence of the soul-type to the dasha lord is this project's mapping. (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Venus: +dante_heaven_venus | proposed | The same planetary identity, at the sub-period level. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Sun: +dante_heaven_sun | proposed | Dante's heaven of Sun and the graha Surya are the same planet; the correspondence of the soul-type to the dasha lord is this project's mapping. (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Sun: +dante_heaven_sun | proposed | The same planetary identity, at the sub-period level. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Mars: +dante_heaven_mars | proposed | Dante's heaven of Mars and the graha Mangala are the same planet; the correspondence of the soul-type to the dasha lord is this project's mapping. (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Mars: +dante_heaven_mars | proposed | The same planetary identity, at the sub-period level. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Jupiter: +dante_heaven_jupiter | proposed | Dante's heaven of Jupiter and the graha Guru are the same planet; the correspondence of the soul-type to the dasha lord is this project's mapping. (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Jupiter: +dante_heaven_jupiter | proposed | The same planetary identity, at the sub-period level. (lexicon) |
| `jyotish.mahadasha` | `form.candidates` | Saturn: +dante_heaven_saturn | proposed | Dante's heaven of Saturn and the graha Shani are the same planet; the correspondence of the soul-type to the dasha lord is this project's mapping. (lexicon) |
| `jyotish.antardasha` | `form.candidates` | Saturn: +dante_heaven_saturn | proposed | The same planetary identity, at the sub-period level. (lexicon) |
| `raadsr.sensory_motor` | `form.candidates` | >= 16 (published cut): +lumen_naturae | proposed | Paracelsus' light of nature as scattered sparks: sensation arriving as many separate bright points rather than one dimmed field. (forms (new binding)) |
| `raadsr.circumscribed_interests` | `form.candidates` | >= 15 (published cut): +circulatio | proposed | Jung reads circulatio as circumambulation of the centre, the repeated return to the same contents at new levels. (forms (new binding)) |
| `raadsr.circumscribed_interests` | `form.candidates` | >= 15 (published cut): +descartes_regular_solids | proposed | A closed, fully enumerable family of forms studied for its own order, as Descartes studied the five solids. (forms (new binding)) |
| `raadsr.social_relatedness` | `form.candidates` | >= 31 (published cut): +vas_hermeticum | proposed | The sealed vessel: the work held inside, little passing in or out. (forms (new binding)) |
| `raadsr.language` | `form.candidates` | >= 4 (published cut): +descartes_cryptic_sequences | proposed | A private notation that others have to work out as they read. (forms (new binding)) |
| `raadsr.total` | `form.candidates` | >= 65 (published cut): +descartes_larvatus_prodeo | proposed | 'I advance masked': a social face worn over a differently built interior, read as camouflaging. (forms (new binding)) |
| `qcae.perspective_taking` | `form.candidates` | upper third of range (>= 30): +sublimatio | proposed | Edinger reads sublimatio as the gain in perspective from rising above a situation. (forms (new binding)) |
| `qcae.online_simulation` | `form.candidates` | upper third of range (>= 27): +castlevania_mirror | proposed | A glass that opens onto another place and carries one through: imagining oneself in another's position. (forms (new binding)) |
| `qcae.proximal_responsivity` | `form.candidates` | upper third of range (>= 12): +pelican | proposed | The pelican feeds those closest with its own blood: responsiveness to the feelings of those near. (forms (new binding)) |
| `qcae.peripheral_responsivity` | `form.candidates` | upper third of range (>= 12): +anima_mundi | proposed | Feeling spread into the surrounding world, as the world soul pervades matter. (forms (new binding)) |
| `qcae.split` | `form.candidates` | cognitive ahead by > 0.25: +unio_mentalis | proposed | Dorn's mental union separates the mind from the body's passions: understanding ahead of feeling. (forms (new binding)) |
| `qcae.split` | `form.candidates` | affective ahead by > 0.25: +luna | proposed | Jung's Luna is the moist, feeling side whose light is received rather than generated. (forms (new binding)) |
| `soir.attitude` | `form.candidates` | upper third of range: +planet_venus | proposed | Venus, planet of love and union, read as an open stance toward union. (forms (new binding)) |
| `soir.desire_behavior_gap` | `form.candidates` | desire well above behaviour: +cw_sleeping_venus | proposed | Beauty seen and desired but not touched: desire that is not acted on. (forms (new binding)) |
| `borderline.dsm.1` | `form.candidates` | high: +castlevania_lost_love | proposed | A love that exists only as loss and as the motive for everything done: abandonment as the organising fear. (forms (new binding)) |
| `borderline.dsm.6` | `form.candidates` | high: +cauda_pavonis | proposed | Jung reads the peacock's tail as the many colours of the emotions breaking up the black, all present, none resolved. (forms (new binding)) |
| `borderline.dsm.3` | `form.candidates` | high: +mercurius | proposed | The shape-changing spirit that will not stay fixed; the converse of the lexicon's dsm.3 low -> coagulatio. (forms (new binding)) |
| `borderline.states.anxiety` | `form.candidates` | high: +dante_three_beasts | proposed | The beasts press and drive Dante back down the slope: threat felt as advancing pressure. (forms (new binding)) |
| `borderline.states.dissociative` | `form.candidates` | high: +fmab_soul_armour | proposed | A soul bound to a hollow body that cannot eat, sleep or feel. (forms (new binding)) |
| `borderline.states.ptsd` | `form.candidates` | high: +dante_cocytus | proposed | Locked in ice by the beating of wings: the freeze. (forms (new binding)) |
| `borderline.cptsd.*` | `form.candidates` | negative self-concept: high: +fmab_toll | proposed | What the Gate took is carried in the body afterwards. (forms (new binding)) |
| `borderline.states.narcissistic` | `form.candidates` | high: +fmab_pride | proposed | The first homunculus is a shadow full of eyes that spreads wherever light falls. (forms (new binding)) |
| `pas.digit_symbol` | `form.candidates` | l+ or h+: +solve_et_coagula | proposed | The PAS reads extreme Digit Symbol as wide mood swings and an episodic quality: dissolving and setting in alternation. (forms (new binding)) |
| `anima_animus.type.dominant` | `form.candidates` | IS or ES (sensation): +element_earth | proposed | The lexicon's element entries record that Jung links the four elements to the four functions; the pairing sensation-earth, intuition-fire, thinking-air, feeling-water is the common reading. The dominant function's element sets the base solid. (forms (new binding)) |
| `anima_animus.type.inferior` | `form.candidates` | IS or ES (sensation): +element_earth | proposed | As for the dominant: Beebe places the anima/animus in the least-deployed function, so its element is the secondary solid the form is pulled toward. (forms (new binding)) |
| `anima_animus.type.dominant` | `form.candidates` | IN or EN (intuition): +element_fire | proposed | The lexicon's element entries record that Jung links the four elements to the four functions; the pairing sensation-earth, intuition-fire, thinking-air, feeling-water is the common reading. The dominant function's element sets the base solid. (forms (new binding)) |
| `anima_animus.type.inferior` | `form.candidates` | IN or EN (intuition): +element_fire | proposed | As for the dominant: Beebe places the anima/animus in the least-deployed function, so its element is the secondary solid the form is pulled toward. (forms (new binding)) |
| `anima_animus.type.dominant` | `form.candidates` | IT or ET (thinking): +element_air | proposed | The lexicon's element entries record that Jung links the four elements to the four functions; the pairing sensation-earth, intuition-fire, thinking-air, feeling-water is the common reading. The dominant function's element sets the base solid. (forms (new binding)) |
| `anima_animus.type.inferior` | `form.candidates` | IT or ET (thinking): +element_air | proposed | As for the dominant: Beebe places the anima/animus in the least-deployed function, so its element is the secondary solid the form is pulled toward. (forms (new binding)) |
| `anima_animus.type.dominant` | `form.candidates` | IF or EF (feeling): +element_water | proposed | The lexicon's element entries record that Jung links the four elements to the four functions; the pairing sensation-earth, intuition-fire, thinking-air, feeling-water is the common reading. The dominant function's element sets the base solid. (forms (new binding)) |
| `anima_animus.type.inferior` | `form.candidates` | IF or EF (feeling): +element_water | proposed | As for the dominant: Beebe places the anima/animus in the least-deployed function, so its element is the secondary solid the form is pulled toward. (forms (new binding)) |
| `jyotish.pratyantardasha` | `form.candidates` | Sun: +metal_gold | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. (forms (new binding)) |
| `jyotish.pratyantardasha` | `form.candidates` | Moon: +metal_silver | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. (forms (new binding)) |
| `jyotish.pratyantardasha` | `form.candidates` | Mars: +metal_iron | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. (forms (new binding)) |
| `jyotish.pratyantardasha` | `form.candidates` | Mercury: +metal_quicksilver | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. (forms (new binding)) |
| `jyotish.pratyantardasha` | `form.candidates` | Jupiter: +metal_tin | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. (forms (new binding)) |
| `jyotish.pratyantardasha` | `form.candidates` | Venus: +metal_copper | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. (forms (new binding)) |
| `jyotish.pratyantardasha` | `form.candidates` | Saturn: +metal_lead | proposed | The planet-metal correspondence the lexicon sources from Splendor Solis for the Mahadasha and Antardasha, carried to the third dasha level. (forms (new binding)) |
| `jyotish.mahadasha` | `form.candidates` | Rahu: +fmab_eclipse | proposed | Rahu is the eclipse node that swallows sun and moon; the series' eclipse is the joining of sun and moon. (forms (new binding)) |
| `jyotish.mahadasha` | `form.candidates` | Rahu: +ouroboros | proposed | Rahu and Ketu are the head and tail of the one dragon of the lunar nodes; the tail-eater holds both. (forms (new binding)) |
| `jyotish.mahadasha` | `form.candidates` | Ketu: +cw_beheading | proposed | Ketu is the headless body of the severed dragon; the Wedding's beheading is the severing that precedes renewal. (forms (new binding)) |
| `jyotish.mahadasha` | `form.candidates` | Ketu: +ouroboros | proposed | As for Rahu: the tail of the one dragon. (forms (new binding)) |
| `jyotish.antardasha` | `form.candidates` | Rahu: +fmab_eclipse | proposed | Rahu is the eclipse node that swallows sun and moon; the series' eclipse is the joining of sun and moon. (forms (new binding)) |
| `jyotish.antardasha` | `form.candidates` | Rahu: +ouroboros | proposed | Rahu and Ketu are the head and tail of the one dragon of the lunar nodes; the tail-eater holds both. (forms (new binding)) |
| `jyotish.antardasha` | `form.candidates` | Ketu: +cw_beheading | proposed | Ketu is the headless body of the severed dragon; the Wedding's beheading is the severing that precedes renewal. (forms (new binding)) |
| `jyotish.antardasha` | `form.candidates` | Ketu: +ouroboros | proposed | As for Rahu: the tail of the one dragon. (forms (new binding)) |
| `symbol.active[]` | `form.candidates` | +id with score from via and status | proposed | OBJECTIVE section 4: active symbols contribute to the channels; this is the entry point for symbols called up by bindings. (forms (direct)) |
| `pas.ei.primitive` | `form.extroversion` | E+ 1.0, E 0.5, I -0.5, I+ -1.0 | proposed | OBJECTIVE section 4 gives PAS levels the texture/form channel; E is turned outward, I inward, so lobes push out or the surface cups in. (forms (direct)) |
| `pas.rf.primitive` | `form.facet` | R+ 1.0, R 0.75, F 0.25, F+ 0.0 | proposed | R (regulated) as crystalline order, F (flexible) as the smooth fluid surface. (forms (direct)) |
| `pas.au.primitive` | `form.conformity` | A+ 1.0, A 0.75, U 0.25, U+ 0.0 | proposed | A (role-adaptive) takes on the setting's symmetry, U (role-uniform) keeps its own. (forms (direct)) |
| `pas.<dim>.primitive` | `form.layers.core` | prima_materia, shaped by that dimension's pole | proposed | The lexicon binds the PAS Primitive to prima_materia (inherent pattern, the raw material). (forms (direct)) |
| `pas.<dim>.compensation` | `form.layers.shell` | u+ 0.0, u 0.2, c 0.6, c+ 1.0 (mean over the three dimensions); the shell takes the opposite pole's shape on that dimension | proposed | The lexicon binds Compensation to coagulatio: an acquired fixed layer set over the Primitive. (forms (direct)) |
| `pas.<dim>.modification` | `form.layers.veneer` | u+ 0.0, u 0.2, c 0.6, c+ 1.0 (mean) | proposed | The lexicon binds Modification to a second, less stable coagulation, the adult surface. (forms (direct)) |
| `pas.<dim>.primitive at + strength and compensation c+` | `form.layers.sealed` | True | proposed | PAS trajectories: strong primitive with intense compensation is repression; the shell closes and the core presses on it from inside. (forms (direct)) |
| `pas.digit_symbol` | `form.layers.permeability` | l+ 0.0, l 0.25, m 0.5, h 0.75, h+ 1.0 | proposed | Digit Symbol estimates awareness of and inclination to interact with the environment; the veneer takes up the setting's light in proportion. (forms (direct)) |
| `raadsr.sensory_motor` | `form.grain` | score / 60; frequency doubles above the cut (16) | proposed | OBJECTIVE section 4 gives the RAADS-R sensory subscale the texture channel. (forms (direct)) |
| `raadsr.circumscribed_interests` | `form.depth` | 2 + round(3 * score / 42), capped by form.detail | proposed | OBJECTIVE section 4 gives the RAADS-R structure subscales the form channel; depth of ordered recursion. (forms (direct)) |
| `raadsr.social_relatedness` | `form.vessel.closure` | score / 117 | proposed | The vessel's opening narrows as social relatedness difficulties rise. (forms (direct)) |
| `borderline.coordinate` | `form.cohesion` | 1 - 0.7 * coordinate (normalised 0..1) | proposed | Bollas's turbulence and fragmentation, carried by the coordinate, loosen the form's unions. (forms (direct)) |
| `anima_animus.polarity.self` | `form.polarity` | AACS self rating rescaled to -1 (anima pole) .. +1 (animus pole) | proposed | The AACS is one continuum between the two poles. (forms (direct)) |
| `anima_animus.polarity.gap` | `form.shadow` | gap / max gap | proposed | The lexicon binds a large gap to shadow and projection and a small gap to coniunctio. (forms (direct)) |
| `anima_animus.polarity.gap` | `form.union` | 1 - gap / max gap | proposed | The lexicon binds a large gap to shadow and projection and a small gap to coniunctio. (forms (direct)) |
| `anima_animus.anima.stage.1-4` | `form.figure_stage.anima` | the spread, normalised | proposed | von Franz's four stages as four constructions blended by the stored spread. (forms (direct)) |
| `anima_animus.animus.stage.1-4` | `form.figure_stage.animus` | the spread, normalised | proposed | Emma Jung's four stages as four constructions blended by the stored spread. (forms (direct)) |
| `anima_animus.<figure>.face` | `form.attributes` | negative: +thorns on that figure | proposed | The lexicon reads the negative face as still mixed with the shadow. (forms (direct)) |
| `anima_animus.<figure>.face` | `form.shadow` | negative: +0.2 | proposed | The lexicon reads the negative face as still mixed with the shadow. (forms (direct)) |
| `anima_animus.figure.operative` | `form.primary` | anima_figure \| animus_figure \| syzygy (both) | proposed | Follows the lexicon's sourced bindings of the operative figure. (forms (direct)) |
| `anima_animus.figure.divergent` | `form.attempts` | true: anima_figure and animus_figure as near-equal secondary attractors | proposed | The lexicon reads divergence as both figures held by different routes, both active. (forms (direct)) |
| `anima_animus.<operative>.stage mean m` | `form.track` | individuation | proposed | Movement up the stage spread is read in the lexicon as individuation in progress. (forms (direct)) |
| `anima_animus.<operative>.stage mean m` | `form.track.position` | 0.25 + 0.75 * (m - 1) / 3 | proposed | Movement up the stage spread is read in the lexicon as individuation in progress. (forms (direct)) |
| `jyotish.sade_sati_phase` | `form.track` | opus_colours | proposed | Follows the lexicon's Sade Sati bindings: rising and peak to nigredo, setting to albedo. (forms (direct)) |
| `jyotish.sade_sati_phase` | `form.track.position` | rising 0.14, peak 0.16 (nigredo station, deepest), setting 0.57 (albedo station) | proposed | Follows the lexicon's Sade Sati bindings: rising and peak to nigredo, setting to albedo. (forms (direct)) |
| `jyotish.mahadasha` | `form.track.position` | on planetary_ladder and dante_heavens: the station of the lord's metal or heaven | proposed | Follows the lexicon's sourced planet-metal bindings and proposed heaven bindings. (forms (direct)) |
| `active metal, planet, element or principle symbols (not primary)` | `form.glyphs` | +their glyph, inscribed; planets orbit | proposed | Grammar: a sign that is not the primary is carried on the primary. (forms (direct)) |
| `clarity.* (clarity agent)` | `form.detail` | read directly | proposed | OBJECTIVE section 4 gives clarity/resolution to the fidelity metric; form reads it for geometric resolution. (forms (direct)) |
