# Babylonian council: visual and systems design position

Councilor: visual and systems designer, who knows the skybox, familiar and armillary maps, the
resolver and the renderer. Remit: the Babylonian sign colours, the familiar's Babylonian tier, the
armillary's date-only frame and the rendering side of the D3 confidences; legibility, coherence with
the Jyotish counterparts, and fit with the architecture (station Chokhmah, D7). Written
independently of the Assyriology and measurement positions, which I have not read.

Yardstick: the owner's launch instruction, a real, tradition-grounded Babylonian reading "including
correct modification to the armillary display", modelled on the Chaldeans' warning to Alexander
(Diodorus 17.112; Arrian 7.16-18; Plutarch, *Alexander* 73-75); and ruling D7: the Babylonian
reading complements Jyotish and never overrides it; where only one can be shown (skybox, familiar)
the higher-fidelity reading leads (repo, `implementation_plan.md:215-221`).

Access marks: **repo** (read in this repository, with line numbers), **run** (computed or rendered
here; the scripts and images are in the session scratchpad, not committed), **recall** (from
knowledge of the published work, not re-read here). Confidence: **high**, **medium**, **low**.

## 0. Votes

| # | Item | Vote | Confidence |
|---|---|---|---|
| 1 | Sign colours | **Change.** Colour the twelve signs by the four lands of the eclipse month scheme, one hue per land, in the glaze colours of Babylon's Ishtar Gate: Akkad `#d9a441`, Elam `#6a90d4`, Amurru `#e3d6b8`, Subartu `#b9714f`. One table for skybox and armillary; armillary label tints `#e2bb70 #8facdf #eae0ca #ca947b` | medium (structure and legibility); low (which hue goes to which land) |
| 2a | Seven proposed creatures | Keep all seven: HiredMan `ram`, Twins `lion`, Furrow `crow`, Scales `scorpion`, Pabilsag `horse`, GreatOne `dog`, Tails `fish`. All render with existing geometry | medium |
| 2b | Distinctness | Add an optional per-sign `fantastic_form` to `tables.babylonian` so the two shared species split at stage 4: Twins a two-headed lion, Lion the winged lion (`flying_lion` geometry), Scorpion a scorpion-man; Scales none | low |
| 2c | Second level | **Yes, one:** a no-routing Babylonian familiar (the parallel of rule 8's unsexed vahana): the Moon's (else the Sun's) sign creature, unsexed, stage 1, visibility 0.25 × local(babylonian). No dasha-lord bond (no periods in the tradition) | medium |
| 3 | Date-only frame | **Keep the frame** (ecliptic pole up, Sun at the east point, no horizon, neutral ground, no diurnal turn). Change the view: default pitch 0.45 rad in the date frame (0.22 now), the uncertain Moon's disc and halo at 0.45 opacity, HUD wording "the zodiac laid flat (ecliptic pole up)" | medium |
| 4 | Confidences 0.35 / 0.45 / 0.55 | Keep | low |

## 1. Sign colours

### 1.1 What exists

- `modules/babylonian/data/signs.json` carries no colours (repo, whole file).
- The skybox gives twelve hues 30° apart at one saturation and value, `#a6593f` … `#a63f59`
  (repo, `modules/visualizer/maps/skybox.json:2184-2296`, rule 50 at `:1508-1516`), with the basis
  "no colours of the signs are attested".
- The armillary uses a different scheme: two muted tones alternating, `#b8a782` and `#8e9bb3`, "to
  show the boundaries without claiming a scheme" (repo, `modules/visualizer/astrofait/armillary.html:56-69`).

So one zodiac has two palettes in two views. The UI document puts viewport colours in the maps
alone (repo, `docs/ui/frutiger-aero.md:131-134`), and the armillary should read the same table
(`sphere.py` already copies the sign names into `sign_names[]`; the colour can travel with them).

### 1.2 How the Babylonian band actually renders

Whenever the Babylonian reading leads, the rest of the profile is usually thin, so the scene is
dark and grey:

| Scene (run) | `style.grade_saturation` | `style.colour_bits` | Band fill per segment | Band edge line |
|---|---|---|---|---|
| `sample_babylonian_only` (date) | 0.23 | 3 (8 levels, step 36/255) | ≤ 12/255 | 50-73/255 |
| `sample_babylonian_place` | 0.23 | 3 | ≤ 12/255 | 50-73/255 |
| `sample_full` (Jyotish leads) | 0.84 | 5 | | |

The fill is `colour × boundary_opacity (0.18) × 0.25 × k`, with `k = 0.6 + 3 × sign_opacity`
(repo, `renderer/renderer.js:112`, `:269`, `:390`); the frame is then desaturated by
`mix(luma, c, saturation)` and cut to `colour_bits` (repo, `shaders/atmosphere_post.glsl:329-332`).
At 3 bits and saturation 0.23 the hue of a segment is nearly gone and its fill is a third of one
colour step. What survives is the brightness of the boundary lines. A palette for this band
therefore has to work in lightness first; hue only shows once the profile fills and saturation
rises.

### 1.3 Measurements (run)

CIEDE2000 between neighbouring signs; colour-vision deficiency simulated with Machado, Oliveira
and Fernandes (2009), severity 1.0; "grey" is the renderer's desaturation at 0.2; contrast is the
WCAG ratio against the darkest and lightest backgrounds in use (`#06070b` skybox zenith, `#0b0c10`
armillary date ground, `#0b1020` night ground).

| Palette | Adjacent ΔE00 min: normal / protan / deutan / tritan / grey | Min contrast on background |
|---|---|---|
| Skybox, 12 hues (current) | 6.0 / **1.4** / 3.1 / 2.9 / 3.0 | **2.4** |
| Armillary, 2 tones (current) | 26.4 / 26.9 / 28.3 / 26.0 / 8.0 | 6.8 |
| Jyotish signs (reference, sourced) | 3.7 / 4.4 / 3.2 / 2.2 / 2.7 | 1.1 (Tula black, by design) |
| **Four lands (proposed)** | 22.3 / 18.4 / 15.0 / 13.9 / **15.8** | **5.0** |

ΔE00 below about 3 is hard to see. The current skybox hues merge for protan and deutan viewers
(HiredMan/Stars 1.4) and in grey; three of them fall below 3:1 against the sky, which is under
the usual floor for graphics. The two tones are safe but say nothing, and their lightness gap is
small (L* 69/64). The four-land palette alternates light and dark in sign order (L* 71, 60, 86,
55), so the boundaries read in grey and at 3 bits, and the hues stay apart for all three
deficiencies.

### 1.4 Grounding

- **Babylonian planet colours.** Only two are attested, Mars the "red star" and Jupiter "the White
  Star" (repo, `docs/research/babylonian-sky/horoscopes.md:260-280`). The Babylonian signs have no
  planetary rulers (the domiciles are Greek), and the planets' "secret houses" (*bīt niṣirti*)
  cover seven signs of twelve (recall; Rochberg-Halton, JAOS 108, 1988). A planet scheme cannot
  colour the band. Not adopted.
- **The four lands.** The eclipse reading that frames the whole module, and the owner's model of
  it, the warning of 323 BCE, assigns an eclipse to a land by month: I/V/IX Akkad, II/VI/X Elam,
  III/VII/XI Amurru, IV/VIII/XII Subartu (repo, `modules/babylonian/data/lands.json`;
  `docs/research/babylonian-sky/alexander.md:178`; `implementation_plan.md:27-31`). Through the
  schematic month-sign correspondence this groups the signs in trines: Akkad HiredMan, Lion,
  Pabilsag; Elam Stars, Furrow, GoatFish; Amurru Twins, Scales, GreatOne; Subartu Crab, Scorpion,
  Tails. Rochberg-Halton reads this trigonal land scheme as a Babylonian root of the Greek
  triplicities (recall; JAOS 108, 1988, and JNES 43, 1984). The Assyriology councilor is better
  placed than I am to confirm the zodiacal form; the month form is in the repository. The grouping
  ties the band to the reading the subject actually gets (`babylonian.eclipse.land`), and
  neighbouring signs always belong to different lands, so four colours give twelve distinct
  boundaries.
- **The hues.** No land colours are attested. The four are the glaze colours of Nebuchadnezzar
  II's Ishtar Gate and Processional Way at Babylon: yellow beasts, blue ground, white, brown-red
  detail (recall; Vorderasiatisches Museum, Berlin). They are proposed. Their assignment to lands is
  arbitrary except that the warm-light and cool-dark members alternate in sign order. They avoid the
  Western element wheel (fire red, earth green, air yellow, water blue), so the band does not read
  as the tropical scheme.

### 1.5 Vote

| Sign | Land | Colour | Armillary label |
|---|---|---|---|
| HiredMan, Lion, Pabilsag | Akkad | `#d9a441` | `#e2bb70` |
| Stars, Furrow, GoatFish | Elam | `#6a90d4` | `#8facdf` |
| Twins, Scales, GreatOne | Amurru | `#e3d6b8` | `#eae0ca` |
| Crab, Scorpion, Tails | Subartu | `#b9714f` | `#ca947b` |

- One table, `skybox.json` `tables.babylonian_signs[i].colour` (plus a `land` field), read by
  `sphere.py` into the armillary data; `BAB_SIGN_HEX` in `armillary.html:68` goes.
- Armillary labels use the tints (25% toward white): at the page's label alpha 0.8 they give 5.0:1
  or more on both grounds, meeting the project's own text figure of 4.5:1 (repo,
  `docs/ui/frutiger-aero.md:562`); the raw colours at 0.8 give 3.6:1 for Subartu and 4.2:1 for Elam.
- Status stays `proposed`. Confidence: medium for the land grouping and the lightness rhythm, low
  for the land-to-hue assignment.
- If the Assyriology councilor rejects the zodiacal land grouping: keep the armillary's two-tone
  idea in both views, with a wider lightness gap (`#d9a441` and `#6a90d4`), rather than twelve
  hues.

Related finding (no vote asked): the Sun's sign (the "region" of LBAT 1593) and the Moon's sign
are raised only through `k` (0.84 to 1.26), so the emphasis that rule 50 specifies (0.22, 0.18
against 0.08; repo, `skybox.json:1512`) changes the fill by less than one colour step at 3 bits.
The design reads more clearly if the Babylonian fill uses `sign_opacity` itself as its weight, as
`docs/visualizer/skybox.md` section 4 describes the Jyotish opacities.

## 2. Familiar creatures

### 2.1 Renderability and coherence

All seven proposed species are ordinary creatures in `tables.creatures` with silhouettes and part
lists (repo, `familiar.json`, `tables.creatures`): `ram`, `lion`, `crow`, `scorpion`, `horse`,
`dog`, `fish`. Nothing new has to be built for stages 1-3. They come from the same bestiary as the
Jyotish yoni, vahana and rashi tiers, so a subject whose leading reading changes (a birth time
added) sees a creature of the same family. Where the Jyotish rashi table has a creature, the
Babylonian row agrees: Mesha/HiredMan ram, Dhanu/Pabilsag horse, Vrischika/Scorpion scorpion,
Meena/Tails fish (repo, `familiar.json` `tables.rashi`; `docs/visualizer/familiar.md:343-356`).
Where Jyotish gives a human figure and no creature (Mithuna, Kanya, Tula, Kumbha), the Babylonian
tier fills the gap, which it has to, since it is the creature tier when it leads.

| Sign | Creature | Design note | Vote | Confidence |
|---|---|---|---|---|
| HiredMan | `ram` | Same as Mesha and Aries; a reader moving between readings sees no jump | keep | medium |
| Twins | `lion` | Repeats the Lion sign's species; Nergal's lion is the nearest attested animal | keep, split at stage 4 (2b) | medium |
| Furrow | `crow` | The Raven stands beside the Furrow in the sky (Corvus by Spica). It is also the nigredo bird of the coat system (`familiar.md` 4.4), so it carries a dark look; acceptable, since the coat follows `form.surface` anyway | keep | medium |
| Scales | `scorpion` | "Pincer of the Scorpion" for the same stars; repeats the Scorpion's species | keep | medium |
| Pabilsag | `horse` | Its centaur fantastic form is already Babylonian (`fantastic_form.babylonian`) | keep | high |
| GreatOne | `dog` | Gula's dog; renders with the yoni dog | keep | medium |
| Tails | `fish` | Same as Meena and Pisces | keep | medium |

Duplicate species are normal in this system (14 yoni animals over 27 nakshatras; horse and lion
twice among the vahanas), and a subject sees one creature, so the two shared species are not a
defect. The one practical effect: a Moon range across Scales and Scorpion gives two candidates of
the same animal, so the candidate flicker shows nothing; the sky's smear still shows the
uncertainty.

### 2.2 Stage 4 and distinctness (2b)

Only three species have a Babylonian fantastic form (cow → `winged_bull`, horse → `centaur`,
goat → `sea_goat`; repo, `tables.creatures.*.fantastic_form.babylonian`), so nine signs of twelve
stay ordinary at stage 4, where every Jyotish creature becomes luminous (`familiar.md` 6.3). And the
fantastic form is set per species, so Twins and Lion, Scales and Scorpion, cannot differ even
there. Proposal: an optional `fantastic_form` on the rows of `tables.babylonian`, overriding the
species' own. Candidates that the part vocabulary already builds (repo, `familiar.md` 8.1,
`tables.parts`):

| Sign | Fantastic form | Parts | Basis |
|---|---|---|---|
| Twins | two-headed lion | lion with `head_round` 2, `mane` 2 | Nergal's double lion-headed mace on the kudurru stones (recall; Green and Black, *Gods, Demons and Symbols of Ancient Mesopotamia*, 1992) |
| Lion | winged lion (reuse `flying_lion` geometry with a Babylonian basis) | as `flying_lion` | the winged lion-griffin of Assyrian reliefs (recall; Ninurta temple, Nimrud) |
| Scorpion | scorpion-man (*girtablullû*) | `torso` 2, `head`, `arm` 2, `bow`, `coil` 4, `stinger`, `talon` 2 | the scorpion-people of *Gilgamesh* IX; scorpion-men archers on kudurrus and seals (recall) |
| Scales, and the rest | none | | |

Status proposed; I leave the attestation to the Assyriology councilor. Confidence: low.

### 2.3 Second level (2c)

With Jyotish but no Anima/Animus data the familiar is the janma lord's vahana, unsexed, faint, at
stage 1, "the creature waiting to be claimed" (repo, `familiar.md:197-201`; `familiar.json` rule 8,
`:824-842`). With the Babylonian reading leading and no Anima/Animus data no rule fires (rules 0-8,
repo `familiar.json:733-842`), and the scenes show it (run): `sample_jyotish_only` has
`familiar.present` true, tier `vahana`, a lion at visibility 0.096; `sample_babylonian_only` and
`sample_babylonian_place` have `familiar.present` false. The two traditions differ here only
because of a missing rule.

- **Vote: add the no-routing tier.** When `not clarity.gate.anima_animus and clarity.gate.babylonian
  and clarity.babylonian > clarity.jyotish`: tier `babylonian`, species
  `tables.babylonian[babylonian_unit(...).sign].creature`, sex none, stage 1, visibility
  `0.25 × local('babylonian')`. Jyotish needs a second table for this case because the yoni
  carries a sex and the vahana does not; the Babylonian sign creatures carry none (concord 1,
  `familiar.md` 5.5), so the same creature serves, and when the figure arrives it is claimed
  rather than replaced. Visibility in the samples would be 0.020 (date) and 0.045 (place): faint,
  as the clarity of a date-only reading is. Confidence: medium.
- **No time-lord bond.** Rules 26-27 bind the creature to the running dasha lord (repo,
  `familiar.json:1016-1026`; `familiar.md:238-242`). The horoscopes have no periods; inventing one
  would contradict them. Confidence: high.
- Not voted (Assyriology): a static rim colour from the planet whose secret house is the unit's
  sign (seven signs) would reuse the rim-glow mechanism of rule 26. I record it as an option only.

## 3. The date-only frame

### 3.1 What it is

`sphere.py` puts the ecliptic north pole at +y and the Sun's longitude at the east point (−z),
behind the soul; no horizon, no diurnal turn; the equator and Paths are drawn from the celestial
pole (repo, `astrofait/sphere.py:229-231`; `docs/visualizer/astrofait-render.md:389`). The page
gives it a neutral ground `#0b0c10` and no below-horizon dimming (repo, `armillary.html:273`,
`:265`), the HUD says "no horizon, no hour, no place", and the Moon's possible range is an arc with
end ticks and "Sîn ?" (repo, `armillary.html:197-203`, `:365`).

### 3.2 Is it honest?

Yes. The flat ring is not a sky at any place or hour, and it does not pretend to be one: no
compass letters, no Zenith, no dusk ground, no turning. It is visibly a different kind of picture
from the `place` and `full` frames, which tilt the ring against a real horizon. The Moon's range
says what the reading says (two signs, not one). The Sun at the east point mirrors the lagna's
place in the Jyotish sphere (repo, `astrofait-render.md:387`), and it is the same anchor the
skybox date frame uses (repo, `skybox.json:1450-1462`, rule 46), so the two views agree where it
matters. The skybox tilts its ring (culmination 57.46° at Babylon's latitude) while the armillary
lays it flat; the dome needs a tilt to show the band at all, the armillary does not. I keep both.

Considered and rejected: the Sun at the west point, for the Babylonian day that begins at sunset
(repo, `modules/babylonian/engine.py:107-113`). It would bring the Sun to the near side of the
armillary, but in the skybox the west point is behind the camera, and the input is a civil date,
not a Babylonian day.

### 3.3 Is it clear?

Not yet. At the default pitch of 0.22 rad (repo, `armillary.html:76`) the flat ring is seen
almost edge-on: the Sun sits on the far arc against the soul's capsule, and Ištar, Nabû, Ninurta
and Šamaš stack within about 120 px above it (repo, `armillary.babylonian.date.png`). The inner
planets always travel with the Sun, so this crowding happens for every date-only birth. I rendered
the sample at pitches 0.45 and 0.60 (run, Playwright on a scratch copy): at 0.45 the ring opens to
an ellipse, Šamaš clears the capsule, the four labels separate and the near arc stays above the HUD;
at 0.60 the near arc runs into the HUD. The full and place frames keep 0.22, which suits a horizon.

The Moon's disc is drawn at full opacity even when its sign is uncertain (repo,
`armillary.html:222`), while the skybox draws it "at reduced opacity" (repo, `skybox.json:1504`).
At 0.45 opacity (run) the disc still marks the noon position and no longer looks as certain as
Marduk's.

"Ecliptic up" in the HUD can be read as the ecliptic standing upright, which is what the skybox
basis says ("drawn upright", `skybox.json:1461`) for a different geometry. "The zodiac laid flat
(ecliptic pole up)" names what is shown.

### 3.4 Vote

Keep the frame. In the date frame only: `state.pitch = 0.45` on load; disc and halo alpha 0.45 for
a body with `sign_uncertain`; HUD "date only: the zodiac laid flat (ecliptic pole up), Šamaš (the
Sun) at the east point; no horizon, no hour, no place". The committed screenshot
`armillary.babylonian.date.png` would be regenerated by `headless_check.cjs`. Confidence: medium.

## 4. Confidence values (D3)

What they drive (repo, `docs/visualizer/clarity-and-scene.md` 2.1, 3.1; `clarity.json:1431-1440`;
`modules/babylonian/engine.py:24`), with a single take (R 0.393, K 0.5) and nothing else measured:

| Input | Coverage | Q | F_babylonian | `sky_detail` | Stars | local saturation | No-routing familiar (2c) |
|---|---|---|---|---|---|---|---|
| date | 1/3 | 0.35 | 0.136 | 0.109 | 415 | 0.27 | 0.020 |
| date + place | 2/3 | 0.45 | 0.299 | 0.239 | 854 | 0.34 | 0.045 |
| full | 1 | 0.55 | 0.488 | 0.390 | ≈1,780 | 0.43 | 0.073 |

- Coverage already steps the three levels; the confidences add 0.027 at most to F (date or place at
  0.55 would give 0.163 and 0.325). The sky's density doubles at each level, which reads as a
  monotone gain in clarity. Visually the values are sound.
- Their structural effect is at full data, where the two readings compete for the sky and the
  familiar (rule 54). Jyotish's confidence falls with birth-time uncertainty, `1 − 0.6 ·
  min(1, u/120)` (repo, `clarity-and-scene.md` 2.5), so with 0.55 the Babylonian reading leads once
  u > 75 min. At 75 min the lagna smear is 18.8° wide (0.2507°/min; repo, `clarity.json:1190`), and
  a window of that width crosses a sign boundary for 63% of births: the lagna, which organises the
  whole Jyotish sky, is by then more often ambiguous than not, while the Babylonian sky needs no
  lagna. A switch there is visually defensible. With exact times (u ≤ 15) Jyotish leads, as D7
  expects.

Vote: keep 0.35 / 0.45 / 0.55. Confidence: low (the value is the measurement councilor's; I vote
only on what it does on screen).

## 5. Fit with the architecture

All four votes stay inside the Chokhmah reading's own namespace and the maps that read it
(`skybox.json`, `familiar.json`, `sphere.py`/`armillary.html`); none touches Jyotish, and none
changes which reading leads except through the confidence already in force. The colour vote
removes the one place where the armillary chose its own viewport colours, so both views read one
table, as the other viewport colours do.

## Sources

- Repository: files and lines as cited above.
- Run: palette metrics (CIEDE2000; Machado, Oliveira and Fernandes, "A physiologically-based model
  for simulation of color vision deficiency", IEEE TVCG 15, 2009, matrices at severity 1.0; WCAG
  2.x contrast ratio); scene values from `modules/visualizer/renderer/scenes/*.scene.json`; renders
  of `armillary.html` variants at 1280x800 in headless Chromium.
- Recall: F. Rochberg-Halton, "Elements of the Babylonian Contribution to Hellenistic Astrology",
  JAOS 108 (1988) 51-62, and "New Evidence for the History of Astrology", JNES 43 (1984) 115-140;
  J. Black and A. Green, *Gods, Demons and Symbols of Ancient Mesopotamia* (1992); the Ishtar Gate
  and Processional Way, Vorderasiatisches Museum, Berlin; *Gilgamesh* IX.
