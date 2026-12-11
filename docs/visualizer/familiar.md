# Visualizer: the familiar (`familiar.*`)

The owner: "represent the anima/animus near the soul as an animal or fantastic creature relevant
to the jyotish reading, or if lacking, their western zodiac."

The familiar is a second, smaller figure beside the soul: the anima or animus as a creature. Its
species comes from the birth chart, its sex and the way it grows from the Anima / Animus module,
and its behaviour from the soul's motion. Every scene parameter here is named `familiar.*`.

| File | Content |
|---|---|
| `modules/visualizer/maps/familiar.json` | The map: inputs, parameters, rules, and every table below (`yoni`, `vahana`, `rashi`, `babylonian`, `western`, `creatures`, `parts`, `units`, `stage_constructions`, `carriers`, `coats`, `lexicon_sequence`, `functions`, `worked_example`) |
| `docs/visualizer/familiar.md` | This document |

Each mapping row is marked `sourced` when the link is stated in a traditional source, a module
document or the lexicon, and `proposed` when it is this design's own. Numbers are always this
design's own. Sources follow the lexicon's `access` convention (`docs/modules/symbols.md` section
7): every traditional statement here is `recall` (stated from knowledge of the work, not re-read
in this project) unless marked otherwise; the repository's own documents and lexicon entries are
`full text`.

---

## 1. The idea in one paragraph

Each of the 27 nakshatras has a yoni, an animal with a sex, and the tradition uses it to judge the
sexual compatibility of two people. The familiar is the yoni animal of the chart point that the
anima/animus routing points to: the janma nakshatra for the classical figure, the point opposite
the lagna for the compensatory figure, the partner significator (Venus or Jupiter) for the eros
figure. The nakshatra gives the species, the figure gives the sex. At stage 1 the creature is a
rough, half-formed animal; at stage 2 the living animal; at stage 3 the animal as a bearer, a
vahana; at stage 4 its fantastic form from the Puranas and temple art (Airavata, Uchchaihshravas,
Garuda, the yali, the makara). A positive face shows its benign aspect and steadies the soul; a
negative face shows the menacing aspect, often a demon of the same shape from the Krishna and Devi
stories, and stalks the soul. Without Jyotish the tropical Sun sign gives the creature; without a
birth date the lexicon's alchemical beasts do.

## 2. Place in the pipeline

The resolver order of `clarity-and-scene.md` section 6.1 is clarity → sky → metal → form → motion
→ style. The familiar reads clarity (gates and local clarity), sky (the dome direction of its chart
point, graha glow colours), form (`form.surface`, the colour stage) and motion (the soul's state),
and style draws it (`style.familiar_*` in `style.json` reads `familiar.*`). It runs after motion and
before style:

**clarity → sky → metal → form → motion → familiar → style.**

Snapshot parameters are resolved once per profile snapshot. Parameters under `familiar.frame.*`
are written every frame by the renderer from the per-frame `motion.*` values, as motion's own
per-frame values are.

---

## 3. Jyotish tables

### 3.1 Yoni: the animals of the 27 nakshatras

Fourteen animals, each held by two nakshatras of opposite sex (the mongoose by one; Abhijit carries
its other sex in the 28-nakshatra scheme). Seven pairs of animals are enemies (horse and buffalo,
elephant and lion, sheep and monkey, serpent and mongoose, dog and deer, cat and rat, cow and
tiger). Names are the engine's `NAKS` spellings (`modules/jyotish/jyotish.py`). Sources:
Muhurta Chintamani, vivaha prakarana (yoni koota); Narada Samhita (recall). Status: sourced.

| # | Nakshatra | Span (sidereal) | Lord | Yoni | Sex | Partner | Enemy | Creature id | Note |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Ashwini | 0.00-13.33 | Ketu | ashva | male | Shatabhisha | buffalo | `horse` |  |
| 2 | Bharani | 13.33-26.67 | Venus | gaja | male | Revati | lion | `elephant` |  |
| 3 | Krittika | 26.67-40.00 | Sun | mesha (ram / ewe; aja, goat, in some lists) | female | Pushya | monkey | `ram` | The animal is given as sheep (mesha) in most lists, goat (aja) in some. |
| 4 | Rohini | 40.00-53.33 | Moon | sarpa | male | Mrigashira | mongoose | `serpent` | A minority of tables swap the sexes of the Rohini / Mrigashira serpents. |
| 5 | Mrigashira | 53.33-66.67 | Mars | sarpa | female | Rohini | mongoose | `serpent` | A minority of tables swap the sexes of the Rohini / Mrigashira serpents. |
| 6 | Ardra | 66.67-80.00 | Rahu | shvan | female | Mula | deer | `dog` |  |
| 7 | Punarvasu | 80.00-93.33 | Jupiter | marjara | female | Ashlesha | rat | `cat` |  |
| 8 | Pushya | 93.33-106.67 | Saturn | mesha (ram / ewe; aja, goat, in some lists) | male | Krittika | monkey | `ram` | The animal is given as sheep (mesha) in most lists, goat (aja) in some. |
| 9 | Ashlesha | 106.67-120.00 | Mercury | marjara | male | Punarvasu | rat | `cat` |  |
| 10 | Magha | 120.00-133.33 | Ketu | mushaka | male | PurvaPhalguni | cat | `rat` |  |
| 11 | PurvaPhalguni | 133.33-146.67 | Venus | mushaka | female | Magha | cat | `rat` |  |
| 12 | UttaraPhalguni | 146.67-160.00 | Sun | go (bull / cow) | male | UttaraBhadrapada | tiger | `cow` |  |
| 13 | Hasta | 160.00-173.33 | Moon | mahisha | female | Swati | horse | `buffalo` |  |
| 14 | Chitra | 173.33-186.67 | Mars | vyaghra | female | Vishakha | cow | `tiger` |  |
| 15 | Swati | 186.67-200.00 | Rahu | mahisha | male | Hasta | horse | `buffalo` |  |
| 16 | Vishakha | 200.00-213.33 | Jupiter | vyaghra | male | Chitra | cow | `tiger` |  |
| 17 | Anuradha | 213.33-226.67 | Saturn | mriga (deer; shasha, hare, in some lists) | female | Jyeshtha | dog | `deer` | Deer (mriga) in most lists; hare (shasha) in some. |
| 18 | Jyeshtha | 226.67-240.00 | Mercury | mriga (deer; shasha, hare, in some lists) | male | Anuradha | dog | `deer` | Deer (mriga) in most lists; hare (shasha) in some. |
| 19 | Mula | 240.00-253.33 | Ketu | shvan | male | Ardra | deer | `dog` |  |
| 20 | PurvaAshadha | 253.33-266.67 | Venus | vanara | male | Shravana | ram | `monkey` |  |
| 21 | UttaraAshadha | 266.67-280.00 | Sun | nakula | male | Abhijit (28-nakshatra scheme) | serpent | `mongoose` | The mongoose has no partner among the 27; in the 28-nakshatra scheme Abhijit carries the other sex. Tables differ on Uttara Ashadha's sex (male in most, female in some). |
| 22 | Shravana | 280.00-293.33 | Moon | vanara | female | PurvaAshadha | ram | `monkey` |  |
| 23 | Dhanishta | 293.33-306.67 | Mars | simha | female | PurvaBhadrapada | elephant | `lion` |  |
| 24 | Shatabhisha | 306.67-320.00 | Rahu | ashva | female | Ashwini | buffalo | `horse` |  |
| 25 | PurvaBhadrapada | 320.00-333.33 | Jupiter | simha | male | Dhanishta | elephant | `lion` |  |
| 26 | UttaraBhadrapada | 333.33-346.67 | Saturn | go (bull / cow) | female | UttaraPhalguni | tiger | `cow` |  |
| 27 | Revati | 346.67-360.00 | Mercury | gaja | female | Bharani | lion | `elephant` |  |

### 3.2 Vahanas: the mounts of the nine grahas

Sources: Navagraha iconography (dhyana verses; the planetary images of the Puranas; South Indian
temple shrines); Vishnu Purana II.12 for the planetary chariots; Rig Veda 1.50.8-9 for Surya's seven
mares (recall). BPHS describes the grahas' bodies, not their mounts. Status: sourced.

| Graha | Vahana (chosen) | Creature id | Variants in other accounts |
|---|---|---|---|
| Sun | chariot drawn by seven horses (saptashva), Aruna as charioteer | `horse` | a single-wheeled chariot with seven horses named for the seven metres (Vishnu Purana) |
| Moon | antelope (mriga) | `deer` | chariot of ten white horses (Vishnu Purana) |
| Mars | ram (mesha) | `ram` | goat; chariot of eight red horses (Vishnu Purana) |
| Mercury | lion (simha) | `lion` | horse; chariot of eight wind-coloured horses (Vishnu Purana) |
| Jupiter | elephant (gaja) | `elephant` | chariot of eight pale horses (Vishnu Purana) |
| Venus | horse (white) | `horse` | crocodile (makara); chariot of horses born of the earth (Vishnu Purana) |
| Saturn | crow (kaka) | `crow` | vulture (gridhra); buffalo; iron chariot with piebald horses (Vishnu Purana) |
| Rahu | lion (simha), dark | `lion` | tiger; chariot of eight black horses (Vishnu Purana) |
| Ketu | vulture (gridhra) | `vulture` | eagle; chariot of eight smoke-coloured horses (Vishnu Purana) |

### 3.3 Rashis: the figures and classes of the twelve signs

Sources: Brihat Jataka ch. 1 (v. 5 for the figures; the biped, quadruped, watery and insect
classes), BPHS ch. 4 (recall). Four signs have human figures (Mithuna, Kanya, Tula, Kumbha);
for these the familiar column gives the sign lord's vahana (proposed).

| Sign | Figure (Brihat Jataka 1.5) | Class | Lord | Familiar | Basis | Habitat |
|---|---|---|---|---|---|---|
| Mesha | a ram | chatushpada (quadruped) | Mars | `ram` | the sign's own figure | ground |
| Vrishabha | a bull | chatushpada (quadruped) | Venus | `cow` | the sign's own figure | ground |
| Mithuna | a man and a woman, holding a mace and a lute | dvipada (biped) | Mercury | `lion` | human figure: the vahana of the sign lord Mercury | upright |
| Karka | a crab | jalachara (watery); keeta (insect) in some lists | Moon | `crab` | the sign's own figure | water |
| Simha | a lion | chatushpada (quadruped) | Sun | `lion` | the sign's own figure | ground |
| Kanya | a maiden in a boat, holding grain and a lamp | dvipada (biped) | Mercury | `lion` | human figure: the vahana of the sign lord Mercury | upright |
| Tula | a man holding a balance | dvipada (biped) | Venus | `horse` | human figure: the vahana of the sign lord Venus | upright |
| Vrischika | a scorpion | keeta (insect) | Mars | `scorpion` | the sign's own figure | burrow |
| Dhanu | a man with a bow whose hind part is a horse | first half dvipada, second half chatushpada | Jupiter | `horse` | the sign's own figure | upright (0-15), ground (15-30) |
| Makara | a deer-faced crocodile (mrigasya), a sea-creature | first half chatushpada, second half jalachara | Saturn | `makara` | the sign's own figure | ground (0-15), water (15-30) |
| Kumbha | a man carrying an empty pot on his shoulder | dvipada (biped) | Saturn | `crow` | human figure: the vahana of the sign lord Saturn | upright |
| Meena | two fish, head to tail | jalachara (watery) | Jupiter | `fish` | the sign's own figure | water |

### 3.4 Fantastic beings available to the familiar

Makara (the sea-creature of the sign Makara, Ganga's and Varuna's mount), Garuda (Vishnu's
eagle-man), the naga and Shesha (the many-hooded serpent), the vyala or yali (the composite
leonine temple guardian, with the shardula and the gajasimha), Airavata and Uchchaihshravas (risen
from the churning of the ocean), Kamadhenu (the wish-cow), Nandi, Yama's buffalo and four-eyed dogs,
Mushika, Kubera's jewel mongoose, Jatayu and Kakabhushundi. Each ordinary creature points to one of
them (section 8).

---

## 4. Selection rule

### 4.1 Which unit picks the familiar

The Anima / Animus module evaluates six routing steps in order and stores every answer; the
operative figure is the first answer (`anima_animus.figure.operative`, `.basis`). The research
document groups the steps into three determinations: classical (sex at birth), compensatory
(presentation, gender identity) and eros (the desired partner). The familiar reads the chart point
that belongs to the determination that decided:

| Route | Module steps | Unit | Point | Without birth time | Why |
|---|---|---|---|---|---|
| eros | steps 1, 3 | kalatra karaka of the desired sex | nakshatra of Venus for anima, of Jupiter for animus | unchanged (Venus and Jupiter move slowly) | Yoni koota is the marriage-matching (sexual) compatibility of two people. The eros figure is the figure of the desired partner; the tradition's significator of the partner is Venus for a wife (BPHS ch. 32) and Jupiter for a husband (stree jataka). |
| compensatory | steps 2, 4 | the 7th point (descendant) | nakshatra of Asc + 180 deg | 7th from the Moon (chandra lagna) | The lagna is the self and body (tanu); the 7th house is the other and the partner (kalatra). The compensatory figure is the opposite of the conscious attitude, so it is read at the point opposite the lagna. On the dome this point is always at theta 180, in front of the soul: the familiar faces the soul. |
| present_body | step 5 | the lagna | nakshatra of Asc | the Moon (chandra lagna) | Step 5 routes by present sex, the body as it is now; the lagna is the body (tanu bhava). |
| classical | step 6 | the janma nakshatra | nakshatra of the Moon | unchanged, with candidates | The janma nakshatra is the unit of yoni koota itself, fixed at birth as the classical figure is fixed by sex at birth. |
| default | step 7 (both) | the janma nakshatra, as a pair | nakshatra of the Moon; the yoni and its partner | unchanged, with candidates | With no figure decided the familiar is the yoni pair of the janma nakshatra, male and female of one species: a syzygy. |

Why the yoni and not the vahana or the rashi as the primary unit:

- **The yoni carries a sex**, so it can meet the figure's sex; vahanas and most rashi figures do
  not.
- **The yoni is the tradition's animal of sexual nature**: yoni koota scores how two people's
  animals meet in marriage. The anima and animus are the soul-figures of relatedness and desire.
- **27 nakshatras** distinguish people more finely than 12 signs, and four signs have human
  figures.
- The **vahana** is a graha's mount, without sex. It is used when there is no routing (4.3) and to
  bind the familiar to the running dasha lord (4.6).
- The **rashi** figure is used when the nakshatra is too uncertain (5.2) and for the makara hybrid
  and the habitat (4.5).

Why these points: the 7th house is the house of the partner and of the other, opposite the lagna
(self and body); the compensatory figure is the opposite of the conscious attitude, so it is read
at the opposite point, and on the dome this point is always in front of the soul (theta 180): the
compensatory familiar faces the soul. Venus is the significator of the wife (BPHS ch. 32) and
Jupiter that of the husband in a woman's chart (stree jataka); the eros figure is the figure of the
desired partner, so it is read at the significator of the desired sex. The janma nakshatra is the
unit yoni koota itself reads, given at birth as the classical figure is given by sex at birth.
Step 5 (present sex) reads the lagna, the body as it is now.

### 4.2 Sex: species from the chart, sex from the figure

- The nakshatra fixes the **species**. The figure fixes the **sex**: anima → female, animus →
  male. The familiar is the figure in creature form, so for a subject whose operative figure is
  the same-sex one (a gay man with an eros animus) the familiar is the same sex as the subject.
- The yoni's own sex is kept as **concord** (1 when it equals the figure's sex). A discordant
  familiar keeps the yoni sex's features at 0.35: a lioness with a faint mane, a doe with short
  antler buds, a tusker cow elephant with stub tusks. Concord is the chart and the psyche agreeing.
- **Both** (step 7, nothing decided): the yoni pair. The janma nakshatra's animal and its partner
  nakshatra's animal of the other sex, the same species, circle the soul in opposite directions:
  a syzygy (lexicon `syzygy` ← operative both).
- **Divergent**: section 6.2.

### 4.3 No routing: the unsexed vahana

With Jyotish but no Anima / Animus data there is no figure to give a sex. The familiar is the
vahana of the janma nakshatra's lord, unsexed, at stage 1, faint (visibility 0.25 × local
clarity of Jyotish): the creature waiting to be claimed.

When the Babylonian reading leads instead (`clarity.babylonian > clarity.jyotish`, always so
without a Jyotish chart) and there is no Anima / Animus data, rule 9 gives the Babylonian
counterpart: the creature of the Moon's Babylonian sign, or of the Sun's when the Moon's sign is
uncertain over the window, or the first sign of the range when that one is uncertain too
(`babylonian_unit(..., true)`); unsexed, at stage 1, faint (visibility 0.25 × local clarity of
Babylonian), with no period lord (the horoscopes have no dasha; rules 27-28 skip the tier). The
sign creatures carry no sex, so when the figure arrives rule 6 claims the same creature. Ruled by
the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2, item 2d).

### 4.4 When a fantastic creature is chosen

1. **Stage 4.** The fantastic form is the stage-4 construction; its weight is the figure's stage-4
   share. A Sophia or a man of meaning gives a luminous fantastic creature; a spread around stage 2
   gives the living animal with a trace of its fantastic form. Each ordinary creature names its
   fantastic form per tradition (section 8; the cow by sex: Nandi for the bull, Kamadhenu for the
   cow).
2. **Makara.** When the chart point lies in the sign Makara, the sign's own figure is a
   sea-creature, deer-faced on a crocodile's body (Brihat Jataka 1.5). Any creature read there
   grows the makara's fish tail and fins, at 0.6 + 0.4 × the fantastic weight, at every stage.
3. **The lexicon's alchemical beast.** When `form.surface` is a colour stage, the familiar wears
   it as a coat after the colour birds of the alchemists (raven black, swan white, peacock
   many-coloured, phoenix red) and the Chymical Wedding's bird (black, then white, then
   many-coloured; lexicon `cw_bird`). With no birth date the beast itself comes from the lexicon
   (5.4).

| `form.surface.id` | Coat colour | Look |
|---|---|---|
| `nigredo` | `#0b0b0b` | black, glossy like the raven's head (caput_corvi) |
| `viriditas` | `#4a7c3a` | green, raw (the green lion) |
| `cauda_pavonis` | `#126e82` | iridescent eyes over the hide or plumage (the peacock's tail) |
| `albedo` | `#f4f4f0` | white (the swan and the dove of the whitening) |
| `citrinitas` | `#e4b92b` | yellow-gold |
| `rubedo` | `#9b111e` | red, with flame at the edges (the phoenix, the red lion) |

### 4.5 Habitat and operation from the sign

The class of the unit's sign sets how the creature meets the floor: a quadruped sign keeps it on
the ground; a biped sign (Mithuna, Kanya, Tula, Kumbha, the first half of Dhanu) lets it rear
upright at stages 3-4; a watery sign (Karka, Meena, the second half of Makara) makes it glide
half-sunk in a rippling floor plane; the insect sign (Vrischika) brings it up out of the floor.
The sign also names the alchemical process of the twelve (Pernety: calcination under Aries through
projection under Pisces) that gives the look of the familiar's own shape changes, using the row of
the same operation in motion's `tables.transitions` where the lexicon has it.

### 4.6 The dasha lord's mount

When the species is the vahana of the running mahadasha lord (`lord_bond` 1) or antardasha lord
(0.5), the familiar carries the lord's glow colour (`sky.graha.<lord>.glow_colour`) on its rim and
turns toward the lord's place on the dome at dasha boundaries.

### 4.7 The rule in four lines

1. The operative step names a chart point: eros → the nakshatra of Venus (anima) or Jupiter
   (animus); compensatory → the 7th point; present sex → the lagna; classical or none → the janma
   nakshatra.
2. That nakshatra's yoni is the species; the figure is the sex (anima female, animus male); with no
   routing the janma lord's vahana, unsexed (with the Babylonian reading leading, its sign creature).
3. The stage-4 share brings in the fantastic form; a point in Makara adds the makara's tail; the
   soul's colour stage is the coat.
4. Without a reliable nakshatra the sign figure; when the Babylonian reading has the higher fidelity
   (always so without Jyotish) the Babylonian sign figure of the Moon (or the Sun); with neither
   reading the tropical Sun sign; without a birth date the lexicon's beast for the figure's stage.

---

## 5. Partial birth data, the Western fallback and the Babylonian tier

### 5.1 What each level of birth data allows

| Birth data | Usable units | Not usable |
|---|---|---|
| Date, time, place | all | |
| Date and place, no time (`birth_time_uncertainty_min` 720) | Venus, Jupiter, Sun nakshatras (they move 0.1-1.3 degrees a day, so the day's window almost always lies in one nakshatra); the Moon sign (about half of all days); the janma nakshatra as 1-2 candidates (the Moon moves 12-15 degrees a day, close to one nakshatra) | lagna, 7th point, houses; the dasha balance only approximately |
| Date only (no place, so no time zone) | as above with a window of about 50 hours (local offsets −12 to +14) | the janma nakshatra is often 2-3 candidates |
| Approximate time (u minutes) | everything, with a window of speed × u: the lagna moves 0.2507 degree per minute, the Moon 0.00915 (`clarity.json`) | |

Without the lagna the compensatory route reads the 7th from the Moon and step 5 reads the Moon
(chandra lagna, the tradition's substitute lagna). The eros route needs no birth time at all.

### 5.2 Candidates

For each unit the window [lon − w, lon + w] (w = point speed × uncertainty) is cut at nakshatra
boundaries; each nakshatra gets the share of the window it covers. One or two candidates: the
familiar is drawn as the heavier and flickers to the other in proportion to its weight (at low
clarity, where the familiar is a haze or afterimage, the flicker reads as an animal that has not
decided). Three or more: the unit's sign figure is used if the sign is stable (tables.rashi);
otherwise the Western fallback.

### 5.3 Western fallback: the tropical Sun sign

Without Jyotish and without a Babylonian reading (a birth date ingested without the engine), the
Sun's tropical longitude from the birth date (low-precision formula in
`tables.functions.sun_tropical`) gives the sign. The Sun moves about one degree a day, so only the
ingress day has two candidates. Seven signs have animal figures; for the twins, the maiden, the
scales and the water-bearer the creature comes from the myth or the alchemy attached to the sign.

| Sign | From (tropical) | Figure | Creature | Fantastic form | Process (Pernety) | Lexicon operation | Basis | Status |
|---|---|---|---|---|---|---|---|---|
| Aries | 0 | ram | `ram` | `golden_ram` | calcination | `calcinatio` | Aries is the ram of the Golden Fleece (Hyginus II.20); the Chymical Wedding's guests receive the Fleece with the flying lion (lexicon cw_golden_fleece). | sourced |
| Taurus | 30 | bull | `cow` | `winged_bull` | congelation | `coagulatio` | The ox of the four living creatures, winged; later set on the fixed sign Taurus. | sourced |
| Gemini | 60 | twins | `swan` | `double_swan` | fixation | none | The Dioscuri hatched from Leda's egg after Zeus came to her as a swan (Hyginus, Fabulae 77); the white swan is the alchemists' bird of the whitening. | proposed |
| Cancer | 90 | crab | `crab` | `lunar_crab` | dissolution | `solutio` | Hera's crab Karkinos (Hyginus II.23); the sign of the Moon. | sourced |
| Leo | 120 | lion | `lion` | `flying_lion` | digestion | none | The Nemean lion (Hyginus II.24); the alchemists' green lion and red lion; the Chymical Wedding's flying lion. | sourced |
| Virgo | 150 | maiden | `deer` | `unicorn` | distillation | `distillatio` | The unicorn is caught only in a virgin's lap (Physiologus), Jung's 'paradigm of the unicorn'; Lambspring's forest holds the deer and the unicorn together. | proposed |
| Libra | 180 | scales | `dove` | `peacock` | sublimation | `sublimatio` | Libra is Venus's sign; the dove is Venus's bird; the peacock fills the flask under Venus in Splendor Solis (lexicon cauda_pavonis, planet_venus). | proposed |
| Scorpio | 210 | scorpion | `scorpion` | `phoenix` | separation | `separatio` | The eagle of the four living creatures stands on Scorpio's fixed quarter; later lore gives the sign three forms, scorpion, eagle and phoenix. | sourced |
| Sagittarius | 240 | archer | `horse` | `centaur` | ceration | none | Most authors make the archer a centaur; Eratosthenes makes him Crotus the satyr (Hyginus II.27 reports both). | proposed |
| Capricorn | 270 | sea-goat | `goat` | `sea_goat` | fermentation | `fermentatio` | The Babylonian goat-fish; Pan / Aegipan turning half-fish as he leapt into the Nile (Hyginus II.28). | sourced |
| Aquarius | 300 | water-bearer | `eagle` | `eagle_of_lights` | multiplication | `multiplicatio` | Aquarius is Ganymede, carried up by Zeus's eagle Aquila (Hyginus II.16, II.29); the eagle of lights speaks in Dante's heaven of Jupiter (lexicon dante_heaven_jupiter). | proposed |
| Pisces | 330 | fishes | `fish` | `aion_fishes` | projection | `projectio` | The two fishes swimming apart on one cord, which Jung reads as the aeon of Christ and Antichrist (Aion). | sourced |

The tropical signs have no yoni sex: concord is 1 and the figure alone sets the sex.

### 5.4 No birth date: the lexicon's beasts

| Figure | Stage 1 | Stage 2 | Stage 3 | Stage 4 |
|---|---|---|---|---|
| anima | `crow` in `nigredo` (lexicon `caput_corvi`) | `peacock` in `cauda_pavonis` (lexicon `cauda_pavonis`) | `swan` in `albedo` | `phoenix` in `rubedo` (lexicon `phoenix`) |
| animus | `lion` in `viriditas` (lexicon `green_lion`) | `lion` | `lion` in `rubedo` | `flying_lion` in `rubedo` (lexicon `cw_flying_lion`) |
| both | `griffin` (lexicon `dante_griffin`) | `griffin` (lexicon `dante_griffin`) | `griffin` (lexicon `dante_griffin`) | `griffin` (lexicon `dante_griffin`) |

The stage is the dominant stage of the figure's spread. The lexicon holds the raven's head
(`caput_corvi`), the peacock's tail (`cauda_pavonis`), the phoenix, the green lion, the flying lion
(`cw_flying_lion`), the Chymical Wedding's bird (`cw_bird`), the griffin (`dante_griffin`), the
ouroboros (Shesha's ring), the pelican, the three beasts and the Golden Fleece. It holds no entries
for the white swan, the red lion, the eagle as such, the unicorn or the toad; the creatures table
carries the swan, the eagle and the unicorn, and the red lion is the lion in the rubedo coat.

### 5.5 Babylonian tier: the Babylonian sign figures

The familiar is one creature, so it reads one birth-chart reading: the one with the higher fidelity,
Jyotish on a tie (`clarity.jyotish >= clarity.babylonian`; implementation_plan.md D7), recorded as
`familiar.tradition`. Both readings stay in the gather. With the figure (`clarity.gate.anima_animus`)
and the Babylonian reading leading (always so without a Jyotish chart), rule 6 takes the creature
from the Babylonian sign (implementation_plan.md D4), ahead of the Western fallback; the Western
tier stays for a birth date with neither reading. With full data Jyotish leads and the Jyotish tiers
apply (rules 2-4, 8). Without the figure, rule 9 (section 4.3) takes the same creature, unsexed
and faint.

- **Unit.** The Moon's Babylonian sign (`babylonian.positions.Moon`, kind `babylonian_moon`) when
  `babylonian.moon_sign_uncertain` is false; otherwise the Sun's (`babylonian_sun`). The horoscopes
  always give the Moon's sign (Rochberg 1998 p. 39); on a date-only reading it changes within the
  50-hour window on about 92% of dates, and within the civil day on about 44% when a zone or a place
  is known (docs/research/babylonian-sky/horoscopes.md 6 (a); docs/audit/babylonian-council/measurement.md
  2.2).
- **Candidates.** The Babylonian signs overlapped by the body's `lon_range`
  (`babylonian.extra.positions.<Body>.lon_range`), weighted by share.
- **Fantastic form.** `tables.creatures.<species>.fantastic_form.babylonian`; null where the
  tradition gives none, and the creature then stays itself at stage 4.
- **Not used.** Yoni sex (concord is 1), the dasha-lord bond (rules 27-28), the rashi habitat.
- **Clarity.** `0.5 × (local(anima_animus) + local(babylonian))`; without the figure (rule 9)
  `0.25 × local(babylonian)`.

| Sign | From | Constellation | Figure | Creature | Fantastic form | Basis | Status |
|---|---|---|---|---|---|---|---|
| HiredMan | 0 | LÚ.ḪUN.GÁ | the Hired Man, a farm labourer | `ram` | none | The Babylonian figure is a man, the hired labourer (ḪUN 'The Hireling'); no animal of his is attested. The ram is the later Greek figure on the same stars, kept so the familiar is a creature. Kept, ruled by the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2). | ruled |
| Stars | 30 | MUL.MUL / GU4.AN.NA | the Stars (the Pleiades); the Bull of Heaven | `cow` | `winged_bull` | The sign is written GU4.AN 'Bull of Heaven' as well as MUL.MUL 'The Stars'; a nativity omen reads 'born in Taurus, the Bull of Heaven (is) Great Anu of heaven' (BM 32224). The bull of tables.creatures.cow. | sourced |
| Twins | 60 | MAŠ.TAB.BA.GAL.GAL | the Great Twins | `lion` | none | The Great Twins are a pair of gods, Lugal-irra and Meslamta-ea, both names of Nergal, whose emblem is the lion-headed standard; no animal of the Twins themselves is attested. Kept, ruled by the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2). | ruled |
| Crab | 90 | AL.LUL | the Crab | `crab` | none | ALLA 'The Crab'. | sourced |
| Lion | 120 | UR.GU.LA | the Lion | `lion` | none | UR.A 'The Lion'. | sourced |
| Furrow | 150 | AB.SÍN | the Furrow: the barley ear held by the goddess Šala | `crow` | none | The figure is a goddess (Šala) holding an ear of barley; she has no animal of her own. The Raven (UGA.MUŠEN), the star of Adad, Šala's consort, stands beside the Furrow in MUL.APIN. Kept, ruled by the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2). | ruled |
| Scales | 180 | ZI.BA.AN.NA | the Scales | `scorpion` | none | The Scales are an object, not a creature. The same stars are called the Pincer of the Scorpion in Text 1 (Rochberg 1998 p. 57), so the scorpion stands for them. Kept, ruled by the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2). | ruled |
| Scorpion | 210 | GÍR.TAB | the Scorpion | `scorpion` | none | GÍR.TAB 'The Scorpion'. The scorpion-man (girtablullû) is not in tables.creatures, so the scorpion has no Babylonian fantastic form here. | sourced |
| Pabilsag | 240 | PA.BIL.SAG | Pabilsag, the archer | `horse` | `centaur` | Pabilsag is drawn as a winged centaur archer; the horse is its animal half and the centaur its fantastic form. Kept, ruled by the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2). | ruled |
| GoatFish | 270 | SUḪUR.MÁŠ | the Goat-fish (suḫurmāšu) | `goat` | `sea_goat` | MÁŠ 'The Goat-fish': the goat whose fantastic form is the sea-goat. | sourced |
| GreatOne | 300 | GU.LA | the Great One: Ea, the Giant (GU.LA, 'Giant, Ea', MUL.APIN I ii 20) | `fish` | none | MUL.APIN I ii 20 reads mul GU.LA dÉ-a 'Giant, Ea'; GU.LA is not the goddess Gula, whose constellation is the She-goat. Ea, god of the Apsû, is drawn with streams of water and fish flowing from his shoulders, so the fish of Ea's streams stands for the sign (his emblem beast, the goat-fish, is already the GoatFish sign's). Ruled by the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2; docs/audit/babylonian-council/assyriology.md 2): the dog rested on reading GU.LA as Gula. | ruled |
| Tails | 330 | KUN.MEŠ | the Tails: the cords of the Swallow and Anunītu | `fish` | none | The Tails join the Swallow (SIM.MAḪ; 'the Swallow's Ribbon' among the Normal Stars) and the goddess Anunītu. The swallow is not in tables.creatures, so the fish of the later figure stands for the sign. Kept, ruled by the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2). | ruled |

Sources per row: `tables.babylonian.<sign>.sources` (horoscopes.md 3.1, Rochberg 1998 p. 29; MUL.APIN;
for GreatOne, assyriology.md 2). The creatures were ruled by the Babylonian council (docs/audit/babylonian-council/resolution.md 2.2,
rulings.json `familiar_creatures`); the fantastic forms per sign are open.

---

## 6. How the Anima / Animus outputs shape the familiar

### 6.1 Which figure it embodies

The familiar embodies the **operative** figure. The three determinations (classical,
compensatory, eros) each give a creature, and all three are stored in `familiar.determinations`
for the explain view; only the operative one is drawn, plus the divergent one when the flag is set.

### 6.2 Divergence: one creature that shifts

When `anima_animus.figure.divergent` is true the familiar is **one creature that shifts** between
the operative figure's creature and the divergent figure's creature. The divergent creature is read
through the unit of the highest-priority divergent step (the lowest step number in
`divergent_steps`), in the other sex. The share of each cycle it spends as the second creature is
clamp(0.5 × (number of divergent steps) / (number of steps that answered), 0.15, 0.45), so the
operative creature always holds most of the time. It changes creature when the soul changes form
(during motion's transits), and when the soul splits (`motion.phase` = split, which a divergent
routing makes more likely through motion's `p_split`) both creatures stand at once, one beside each
partial form. One shifting creature, not two: the figure is one figure seen two ways (lexicon
`separatio`, `syzygy` ← divergent). Two creatures are drawn only for the figure "both".

### 6.3 Stage: from a rough animal to a luminous fantastic one

The four stage constructions are blended by the operative figure's spread, the same blend
`form.figure_stage` uses for the soul's own figure:

| Stage | Name | Construction | Anima flavour | Animus flavour |
|---|---|---|---|---|
| 1 | rough | Torso and head fused into one blob; legs as fused stubs in pairs; no ears, horns or tail detail; vertices jittered 0.05 radius; centre of mass 0.2 low. The species reads only by silhouette. | Eve: rounded, heavy-bellied, nuzzling close to the ground | Physical power: forequarters x1.3, head low, a charging stance |
| 2 | animal | The full part list in natural proportion; the species and its sex are legible. | Helen: elongated, graceful line, slow sinuous turns, bright eyes | Action: head up, directed movement along a line, a purposeful trot |
| 3 | bearer (vahana) | The animal as a mount: caparison (forms attribute 'cape') and garland ('wreath'); slower, upright carriage. | Mary: couchant or kneeling, facing the soul, a halo | Word: carries a lamp ahead; its mouth emits concentric rings on the beat (motion.pulse_phase) |
| 4 | luminous | The fantastic form (the creature's fantastic_form): translucent body, inner points of light, luminous edges, floating 0.1 radius above the floor. | Sophia: transparent, with a crown ('crown') and inner points of light | Meaning: a halo and a lamp turned into a star above the head |

Stage 1 uses 40% of the creature's parts. Stage 4 is the fantastic form's mesh; the ordinary mesh
and the fantastic mesh cross-dissolve by the stage-4 weight, in PS1 fashion, rather than morph.

### 6.4 Face: the same creature benign or menacing

The positive face is the benign aspect (tables.creatures `positive_face`), the negative face the
menacing one (`negative_face`). For several animals the tradition gives the menacing aspect as a
demon of the same shape: Keshi the horse, Kuvalayapida the elephant, Arishta the bull, Kaliya the
serpent (Bhagavata Purana X), Mahishasura the buffalo (Devi Mahatmya), Maricha's golden deer and
Kakasura the crow (Ramayana). A negative familiar also grows one part of its enemy yoni at 0.5
strength (the horse grows the buffalo's horns, the elephant the lion's mane, the serpent the
mongoose's bristles) and takes the forms attribute `thorns`. A positive familiar compensates the
soul; a negative one mirrors and amplifies it (section 7.3).

### 6.5 Polarity and the self/observer gap

- **Polarity self → dimorphism.** 0.4 + 0.6 × |2 × norm(polarity.self) − 1|: the further the
  conscious attitude lies toward one pole, the more strongly sexed the compensating creature is
  drawn (CW 6: compensation in degree). Near the middle the creature's sex features are faint.
- **Gap → distance.** The self/observer gap is the module's projection signal. gap_n =
  |gap| / polarity span. Distance = 1.1 + 2.4 × clamp(gap_n / 0.3) soul radii. At gap_n ≥ 0.3
  (the resolver's "large") the familiar is **afar**: it stands out in the sky, in front of the dome
  at its own nakshatra, carried out of the soul into the world. At a small gap it stays within
  reach and joins the soul when the soul rests (lexicon `coniunctio` ← gap small).

### 6.6 The inferior type mode as the carrier

The inferior mode carries the figure (Beebe). It sets the creature's manner, its default gaze, a
small element mark, and the sureness of its gait (0.3 + 0.7 × the mode's normalised score: an
undeveloped carrier stumbles and lurches).

| Inferior mode | Element | Orientation | Manner | Default gaze | Element mark |
|---|---|---|---|---|---|
| IS | earth | introverted | stays close behind the soul at a fixed spot and returns to it; slow, deliberate steps | ground | legs x1.15 and dust at the feet |
| ES | earth | extraverted | ranges wide on the ground, touching and nosing things, paws the floor | world | legs x1.15 and dust at the feet |
| IN | fire | introverted | hovers behind, eyes half closed, seen in flickers; leaps now and then to a far point | sky | flame tips on tail and mane (2 x flame) |
| EN | fire | extraverted | darts and leaps between points around the soul, changing direction often | sky | flame tips on tail and mane (2 x flame) |
| IT | air | introverted | perches or stands still at a high point and watches with a fixed gaze; moves in straight lines | viewer | ears or crest lengthened into feather points (crest) |
| ET | air | extraverted | patrols a regular polygon around the soul | viewer | ears or crest lengthened into feather points (crest) |
| IF | water | introverted | keeps near and low, gazes at the soul, slow flowing movement, breathes with the soul | soul | fins at the joints (2 x fin), sinuous gait |
| EF | water | extraverted | approaches, nuzzles, circles close, answers every change in the soul | soul | fins at the joints (2 x fin), sinuous gait |

---

## 7. Behaviour toward the soul

### 7.1 Place

The familiar keeps to the side of the soul where its chart point stands on the dome
(`familiar.home_dir`, the horizontal part of `sky.frame.position` at the unit's longitude): the
compensatory familiar in front of the soul, facing it; a Venus familiar high on the side of the
culmination; a janma-nakshatra familiar wherever the Moon stands. It sits at `familiar.distance`
in that direction, scaled to `familiar.scale` of the soul's radius.

### 7.2 Base behaviour (snapshot)

First match wins:

| Behaviour | When | What it does |
|---|---|---|
| `afar` | gap_n ≥ 0.3 | Stands in the sky at its nakshatra, facing the soul from far off |
| `blocking` | negative face and stage 1 share ≥ 0.4 | Stands ahead of the soul on its track (`motion.track_direction`) facing it, as the three beasts turn Dante back (lexicon `dante_three_beasts`) |
| `stalking` | negative face | Circles at 1.3 × distance with irregular approaches from the soul's blind side, eyes on it |
| `guarding` | positive face, stage 3 dominant | Stands before the soul facing outward, as Nandi before the shrine and the yali at the gate |
| `behind` | positive face, introverted carrier, home on the far half of the dome (theta within 90 of 0) | Keeps still behind the soul at its home point, between it and the lagna dawn, looking over its shoulder |
| `facing` | positive face, introverted carrier, home on the near half (theta within 90 of 180) | Lies still in front of the soul at its home point, facing it |
| `circling` | otherwise | Orbits at its distance, 0.03-0.12 revolutions per second by arousal |

Attention: 0.5 + 0.5 × stage_mean with a positive face, 0.9 with a negative face (it fixates), 0.6
unknown. Gaze: the carrier's default; `viewer` when stage 3 dominates (the bearer addresses the
world).

### 7.3 Reactions (every frame)

| Soul state (motion) | Positive face (compensates) | Negative face (mirrors) |
|---|---|---|
| melts, fails or collapses: `motion.style` = solutio, `motion.phase` = snapback or collapse, `motion.pain_inst` ≥ 0.6 | **steadying**: comes to the soul and stands against it, still (its own tremor 0): the fixed point the soul re-forms around | closes to 0.8 × distance and circles faster; at the start of a collapse it lunges to 0.7 radius, then draws back over 1 s |
| secure rest: `motion.settle` ≥ 0.5 | **resting** at the soul's feet, or **perched** on it if winged or air-carried; breathes with the soul (`motion.breath_period_s`, in phase) | keeps stalking |
| anger flare: `motion.flare_env` > 0.3 | crouches, steps back 0.2 radius, its colour cools toward the hologram blue by 0.5 × `motion.heat` | rears, rises toward the soul, grows spikes at 0.6 × `motion.spike_amp`, warms by `motion.heat` |
| emotion: `motion.emotion.valence`, `.arousal`, `.dominance` | opposes it: valence −0.5 × v + 0.2 (calm, head and tail level when the soul is dark), arousal 0.6 − 0.5 × (a − 0.4) (quiet when the soul is agitated, lively when it is flat), dominance −0.6 × d (yields when the soul dominates, swells protectively when it submits) | amplifies it: same valence, arousal × 1.3, same dominance |
| emergence: `motion.definition` | definition = min(familiar.clarity, motion.definition + 0.1): it condenses with the soul and is never far ahead of it | same |
| the soul's own ghost of the figure (`motion.ghosts`, source the operative figure) | lights up (eyes and outline × 1 + visibility) and turns to the ghost: they are the same figure | same |
| split (`motion.phase` = split), divergent | both creatures stand, one at each partial form | same |
| pulse (`motion.pulse_phase`) | footfalls on the beat; a missed step with probability 0.15 × (1 − sureness) per stride | same |
| dasha boundary (`motion.period_boundary` > 0.5) and `lord_bond` > 0 | turns toward its lord's place on the dome | same |

Valence carries the head and tail (up when positive); arousal sets gait tempo and orbit speed;
dominance swells the creature by up to 10% and moves it toward the soul.

### 7.4 Clarity

The familiar comes from two modules, so its clarity is 0.5 × (local(anima_animus) + local(jyotish))
(`local` as in `clarity-and-scene.md` 3.1; the same value `style.familiar_stage` uses).
Resolution 0.15 + 0.85 × clarity; visibility 0.3 + 0.7 × clarity. At a haze it is a pair of eyes
in the fog; at an afterimage it is seen in its trail; at an apparition a low-poly ghost; at a
figure a creature with legible species and sex. With the Western or lexicon tier,
local(jyotish) is the clarity curve's share only, so the familiar stays dimmer than a
chart-derived one.

---

## 8. Form

### 8.1 Grammar

The familiar is built the way the forms layer builds a figure (`forms.md` 2.6): **body +
attributes + pose, never a character model**. Its body is an assembly of the forms primitives
(ellipsoid, capsule, box, cone, torus, lathe), each given a fixed low-poly tessellation so the
triangle count is known; the forms attribute vocabulary supplies wings, halo, crown, lamp, cape
(the caparison), eye, thorns and double. A creature is a short list of parts; its budget is the sum
of its parts, times the LOD factor [0.4, 0.6, 0.8, 0.9, 1.0] by `clarity.geometry_lod` 1-5. Every
creature fits in 44-340 triangles, a few hundred with its fantastic form.

| Part | Triangles | Construction |
|---|---|---|
| `torso` | 20 | ellipsoid, icosahedron tessellation (20 faces) |
| `shell` | 20 | flattened ellipsoid (crab, tortoise-like carapace), 20 faces |
| `head` | 12 | box, bevel-free (12 faces) |
| `head_round` | 20 | ellipsoid, 20 faces |
| `snout` | 12 | box tapering forward (12 faces) |
| `neck` | 16 | capsule as a 4-sided tapered prism, one joint (16 faces) |
| `leg` | 16 | capsule as a 4-sided tapered prism, one knee (16 faces) |
| `leg_thin` | 8 | 3-sided prism, one segment (8 faces) |
| `arm` | 16 | capsule as a 4-sided prism, one elbow (16 faces) |
| `tail` | 24 | capsule chain, 3 segments, 4 sides (24 faces) |
| `tail_thin` | 12 | 3-sided prism chain, 2 segments (12 faces) |
| `tail_fan` | 8 | fan of 4 triangles, double-sided (8 faces) |
| `coil` | 8 | one 4-sided ring band of a swept body (8 faces per segment) |
| `ear` | 4 | tetrahedron |
| `ear_flap` | 8 | octahedron flattened to a plate |
| `horn` | 8 | cone, 4 sides with base (8 faces) |
| `antler` | 12 | three joined cones, unbased (12 faces) |
| `tusk` | 8 | cone, 4 sides (8 faces) |
| `trunk` | 32 | capsule chain, 4 segments, 4 sides (32 faces) |
| `mane` | 32 | ring of 8 radial cones (stellated collar, 32 faces) |
| `ruff` | 16 | ring of 4 radial cones (16 faces) |
| `crest` | 8 | ridge of 4 thin triangles along the neck or back |
| `hump` | 8 | half octahedron |
| `dewlap` | 4 | thin double-sided plate |
| `wing` | 8 | swept membrane, fan of 4 triangles, double-sided (forms attribute 'wings', one side) |
| `beak` | 8 | cone, 4 sides |
| `talon` | 4 | tetrahedron |
| `hood` | 12 | fan of 6 triangles, double-sided |
| `fin` | 4 | double-sided triangle pair |
| `pincer` | 16 | two cones on a 4-sided prism |
| `stinger` | 8 | cone, 4 sides |
| `eye` | 2 | emissive quad (forms attribute 'eye' at low poly) |
| `plume` | 8 | cone, 4 sides, thin |
| `halo` | 16 | torus 8 x 1 segments (forms attribute 'halo') |
| `caparison` | 12 | cloth shell over the back (forms attribute 'cape') |
| `flame` | 8 | cone with upward noise |
| `jewel` | 4 | tetrahedron, emissive |
| `lamp` | 8 | octahedron, emissive (forms attribute 'lamp') |
| `crown` | 16 | ring of 4 small tetrahedra (forms attribute 'crown') |
| `bow` | 8 | bent 2-segment prism |
| `rock` | 8 | octahedron (the mountain a vanara carries) |
| `cord` | 12 | 3-sided prism chain |

### 8.2 Ordinary creatures

| Id | Creature | Size | Silhouette | Features (part x count) | Tris | Sex shows as | Positive face | Negative face | Fantastic form |
|---|---|---|---|---|---|---|---|---|---|
| `horse` | horse (ashva) | large | long horizontal body on four long legs, neck raised forward at 45 degrees, head a long box | torso, neck, head, snout, leg 4, tail, crest, ear 2, eye 2 | 168 | male: arched, heavier neck and full crest (stallion); female: finer neck, low crest (mare) | a steady courser: head carried low, walks at the soul's pace, ears forward toward it | rearing, ears flat, white of the eye showing, nostrils flared; the run turns into a bolt away and back. Demon form: Keshi, the horse demon (Bhagavata Purana X.37). Enemy yoni: buffalo | jyotish: `uchchaihshravas`; western: `centaur` |
| `elephant` | elephant (gaja) | huge | massive rounded body, columnar legs, large flat ears, trunk hanging to the ground | torso, head_round, trunk, ear_flap 2, leg 4, tail_thin, tusk 2, eye 2 | 184 | male: tusks; female: no tusks (the Asian elephant) | calm, trunk curled toward the soul, ears fanning slowly | in musth: dark streak from the temple, ears out, trunk raised, a lumbering charge. Demon form: Kuvalayapida, the maddened elephant (Bhagavata Purana X.43). Enemy yoni: lion | jyotish: `airavata`; western: `airavata` |
| `ram` | ram / ewe (mesha; goat in some lists) | medium | compact woolly body on short legs, blunt head with curled horns | torso, neck, head, horn 2, leg 4, tail_thin, ear 2, eye 2 | 152 | male: great curled horns; female: small horns or none | grazing near the soul, head down, unhurried | head lowered, horns forward, pawing, then a butting charge. Enemy yoni: monkey | jyotish: `agni_ram`; western: `golden_ram` |
| `serpent` | serpent (sarpa, naga) | medium | a swept coil of eight segments ending in a raised head with a hood | coil 8, head, hood, eye 2 | 92 | male: broad hood; female: narrow hood | coiled at rest around the soul's base, head low, slow tongue | hood spread, raised to strike, swaying in time with the soul's tremor. Demon form: Kaliya, the poisoning serpent (Bhagavata Purana X.16). Enemy yoni: mongoose | jyotish: `shesha`; western: `shesha` |
| `dog` | dog (shvan) | medium | lean body on four legs, pointed muzzle, upright ears, curled tail | torso, neck, head, snout, ear 2, leg 4, tail, eye 2 | 160 | male: heavier neck ruff; female: lighter frame | sits at the soul's side, ears up, tail moving on the beat | hackles up, teeth bared, low prowl, a growl on the beat. Enemy yoni: deer | jyotish: `yama_dog`; western: `yama_dog` |
| `cat` | cat (marjara) | small | supple body, round head with triangular ears, long tail | torso, head_round, ear 2, leg 4, tail, eye 2 | 140 | male: broader head; female: finer head | curled close, eyes half shut, tail around its feet | back arched, tail puffed, eyes wide and shining, stalking in a crouch. Enemy yoni: rat | jyotish: `vyala`; western: `vyala` |
| `rat` | rat (mushaka) | small | small low body, cone-shaped head, round ears, long naked tail | torso, snout, ear 2, leg 4, tail_thin, eye 2 | 120 | male: larger; female: smaller | sitting up at the soul's feet, whiskers moving, quick and bright | gnawing at the soul's edge; afterimage copies make it a swarm. Demon form: Gajamukhasura before Ganesha subdued him into the rat (Mudgala / Ganesha Purana). Enemy yoni: cat | jyotish: `mushika`; western: `mushika` |
| `cow` | bull / cow (go, vrisha) | large | deep body on four legs, humped shoulders, lyre or heavy horns, dewlap | torso, neck, head, snout, horn 2, hump, dewlap, leg 4, tail_thin, ear 2, eye 2 | 176 | male: hump and heavy horns (bull); female: lyre horns, no hump (cow) | lying couchant facing the soul, ruminating, a steady presence | pawing the ground, head swinging, a heavy charge. Demon form: Arishta, the bull demon (Bhagavata Purana X.36). Enemy yoni: tiger | jyotish: male `nandi`, female `kamadhenu`; western: `winged_bull` |
| `buffalo` | buffalo (mahisha) | large | massive low body, head held low, wide swept-back horns | torso, head, snout, horn 2, leg 4, tail_thin, ear 2, eye 2 | 148 | male: very wide horns, heavier neck; female: lighter horns | still, half-sunk as in water, eyes on the soul | horns lowered, steam from the nostrils, stamping. Demon form: Mahishasura, the buffalo demon (Devi Mahatmya). Enemy yoni: horse | jyotish: `yama_buffalo`; western: `yama_buffalo` |
| `tiger` | tiger (vyaghra) | large | long low body, round head, long tail; stripes as banded facets | torso, head_round, ear 2, leg 4, tail, ruff, eye 2 | 156 | male: cheek ruff, heavier forequarters; female: no ruff, longer body line (tigress) | lying watchful at the soul's side, tail tip moving | crouched low, shoulders up, the stalk and the spring. Enemy yoni: cow | jyotish: `shardula`; western: `shardula` |
| `deer` | deer / antelope (mriga; hare in some lists) | medium | slender body on thin legs, long neck, large ears; antlers on the male | torso, neck, head, snout, ear 2, leg 4, tail_thin, antler 2, eye 2 | 172 | male: antlers; female: no antlers | grazing near, ears turning toward the soul, startling and returning | gleaming gold, it shows itself and bounds away, drawing the eye from the soul. Demon form: Maricha's golden deer, the lure (Ramayana, Aranya Kanda). Enemy yoni: dog | jyotish: `mriganka`; western: `unicorn` |
| `monkey` | monkey (vanara) | medium | upright round body, long arms and legs, long curling tail | torso, head_round, arm 2, leg 2, tail, ear 2, eye 2 | 140 | male: larger, with a mane of hair; female: smaller | sitting on its haunches, watching, offering | chattering mimic: copies the soul's gestures out of time, snatches. Enemy yoni: ram | jyotish: `vanara`; western: `vanara` |
| `mongoose` | mongoose (nakula) | small | long low body, pointed head, short legs, bushy tail | torso, head, snout, leg 4, tail, ear 2, eye 2 | 144 | male: larger; female: smaller | upright on its hind legs, alert, close to the soul | fur bristling, darting in and out in a frenzy. Enemy yoni: serpent | jyotish: `nakula_jewel`; western: `nakula_jewel` |
| `lion` | lion (simha) | large | powerful body, large round head, mane (male), tufted tail | torso, head_round, mane, leg 4, tail, ear 2, eye 2 | 172 | male: mane; female: no mane (lioness) | lying couchant before the soul like a temple guardian, head up | roaring, mane raised, crouched to spring. Enemy yoni: elephant | jyotish: `simha_yali`; western: `flying_lion` |
| `crow` | crow (kaka) | small | compact body, strong beak, folded wings, fan tail | torso, head_round, beak, wing 2, tail_fan, leg_thin 2, eye 2 | 92 | male: larger beak; female: smaller | perched on the soul's shoulder, head cocked, watching | harsh calls, pecking at the soul's surface, wheeling overhead. Demon form: Kakasura, the crow who attacked Sita (Ramayana) | jyotish: `kakabhushundi`; western: `kakabhushundi` |
| `vulture` | vulture (gridhra) | medium | hunched body, bare long neck, hooked beak, broad wings | torso, neck, head, beak, wing 2, tail_fan, leg_thin 2, ruff, eye 2 | 116 | male: larger ruff; female: smaller ruff | perched high and still above the soul, wings half-open as a canopy | circling and waiting, dropping lower whenever the soul weakens | jyotish: `jatayu`; western: `jatayu` |
| `eagle` | eagle | medium | broad-winged raptor, hooked beak, fan tail, talons | torso, head_round, beak, wing 2, tail_fan, leg_thin 2, talon 2, eye 2 | 100 | male: smaller (raptor females are larger); female: larger | perched upright and level-eyed beside the soul | stooping at the soul with talons out, then pulling up | jyotish: `garuda`; western: `eagle_of_lights` |
| `crocodile` | crocodile (nakra; makara's body) | large | long low body, splayed legs, long jaws, heavy tail | torso, head, snout, leg 4, tail, crest, eye 2 | 144 | male: larger, heavier jaw; female: smaller | lying still at the soul's feet, jaws closed | only eyes and back above the floor plane; jaws open | jyotish: `makara`; western: `makara` |
| `crab` | crab (karka) | small | flat carapace, two raised pincers, six legs | shell, pincer 2, leg_thin 6, eye 2 | 104 | male: one larger pincer; female: equal pincers, broader shell | settled against the soul, pincers folded | pincers raised and open, scuttling round the soul | jyotish: `lunar_crab`; western: `lunar_crab` |
| `scorpion` | scorpion (vrischika) | small | low body with pincers, tail of four segments curled over the back to a sting | torso, coil 4, stinger, pincer 2, leg_thin 8, eye 2 | 160 | male: slimmer; female: broader | still, tail lowered, guarding the soul's base | tail high and arched, sting flicking toward the soul | jyotish: `phoenix`; western: `phoenix` |
| `fish` | fish (matsya, meena) | small | spindle body, fins, forked tail | torso, fin 3, tail_fan, eye 2 | 44 | male: brighter colour; female: fuller body | circling slowly at the soul's height | darting, flashing, scattering | jyotish: `aion_fishes`; western: `aion_fishes` |
| `swan` | swan | medium | boat-shaped body, long S-neck, folded wings | torso, neck 2, head, beak, wing 2, eye 2 | 92 | male: thicker neck, larger knob at the beak; female: finer | gliding beside the soul, neck curved toward it | wings half-raised, neck forward, hissing | jyotish: `double_swan`; western: `double_swan` |
| `dove` | dove | small | small round body, small head, fan tail | torso, head_round, beak, wing 2, tail_fan, eye 2 | 76 | male: puffed breast; female: slimmer | settling on the soul, still | beating its wings against the soul, a flurry | jyotish: `peacock_display`; western: `peacock_display` |
| `goat` | goat (aja) | medium | lean body, straight back-swept horns, beard | torso, neck, head, horn 2, leg 4, tail_thin, ear 2, crest, eye 2 | 160 | male: long horns and beard; female: short horns, small beard | standing on a high point near the soul, looking out | rearing on its hind legs, horns forward | jyotish: `sea_goat`; western: `sea_goat` |
| `peacock` | peacock (mayura) | medium | slender body, crest, long train | torso, neck, head, plume 3, wing 2, tail_fan, leg_thin 2, eye 2 | 116 | male: the train; female: no train (peahen) | train open behind the soul like a nimbus | harsh cries, the train shaken in the soul's face | jyotish: `peacock_display`; western: `peacock_display` |

### 8.3 Fantastic forms

| Id | Fantastic form | Built on | Silhouette | Features (part x count) | Tris | Positive face | Negative face | Note |
|---|---|---|---|---|---|---|---|---|
| `uchchaihshravas` | Uchchaihshravas, the seven-headed white horse | `horse` | the horse with seven heads fanned on seven necks, wings of light | torso, neck 7, head 7, leg 4, tail, crest, wing 2, eye 2 | 332 | all seven heads turned to the soul, hovering a hand above the ground | the seven heads scatter in seven directions, neighing out of phase | Born from the churning of the ocean; Indra's horse. The seven heads echo Surya's seven horses. |
| `airavata` | Airavata, the white elephant of Indra | `elephant` | white elephant with four tusks and a caparison, halo behind the head | torso, head_round, trunk, ear_flap 2, leg 4, tail_thin, tusk 4, caparison, halo, eye 2 | 228 | standing behind the soul, trunk raised in blessing | trumpeting, the caparison torn, tusks lowered | Born from the churning of the ocean; Brihaspati (Jupiter) is Indra's guru. |
| `agni_ram` | the ram of Agni | `ram` | the ram with a fleece of standing flames and glowing horns | torso, neck, head, horn 2, leg 4, tail_thin, ear 2, flame 6, eye 2 | 200 | the flames burn upright and steady, a hearth beside the soul | the flames gutter and flare; it butts sparks at the soul | Agni's mount is a ram; Mars, whose vahana is also the ram, is fiery. |
| `golden_ram` | the golden ram (Chrysomallos) | `ram` | the ram with a golden fleece and wings | torso, neck, head, horn 2, leg 4, tail_thin, ear 2, wing 2, eye 2 | 168 | flying low around the soul, the fleece shining | the fleece hangs flayed; it flies off and returns | Lexicon cw_golden_fleece. |
| `shesha` | Shesha (Ananta), the many-hooded serpent | `serpent` | coils closing into a ring around the soul; five hoods fanned overhead | coil 16, head 5, hood 5, eye 10 | 268 | the coils form a seat and the hoods a canopy over the soul | the ring tightens; the hoods strike in turn | The ring of coils echoes the ouroboros (lexicon ouroboros). |
| `yama_dog` | the four-eyed dog of Yama (Shyama or Sabala) | `dog` | the dog with four eyes and a broad muzzle; with a second, spotted dog when the familiar is a pair | torso, neck, head, snout, ear 2, leg 4, tail, ruff, eye 4 | 180 | guarding the path, the four eyes open on the soul | the four eyes glowing, barring the way | Rig Veda: two dogs, one dark (Shyama), one spotted (Sabala); with mode pair both appear. |
| `vyala` | vyala (yali), the horned leonine guardian | `cat` | feline rearing on its hind legs, short horns, a mane | torso, head_round, ear 2, leg 4, tail, horn 2, mane, eye 2 | 188 | rearing beside the soul as a pillar guardian | rearing over the soul, claws out | The temple vyala is the composite feline guardian of South and Central Indian architecture. |
| `shardula` | shardula, the winged striped vyala | `tiger` | the tiger with short horns and wings | torso, head_round, ear 2, leg 4, tail, ruff, horn 2, wing 2, eye 2 | 188 | wings folded around the soul | wings spread, springing | Shardula is the tiger-form of the vyala in temple sculpture. |
| `simha_yali` | simha-yali / gajasimha, the lion with the elephant's trunk | `lion` | the lion with horns and a curled trunk | torso, head_round, mane, leg 4, tail, ear 2, horn 2, trunk, eye 2 | 220 | seated upright before the soul as a gate guardian | trunk lashing, roaring | The lion-elephant composite joins the lion and elephant, the enemy yonis, in one body. |
| `mushika` | Mushika, the mount of Ganesha | `rat` | the rat grown to a mount, crowned, a caparison on its back | torso, snout, ear 2, leg 4, tail_thin, crown, caparison, jewel, eye 2 | 152 | carrying a sweet, waiting at the soul's feet | crown askew, gnawing at the soul's base | The gandharva Krauncha, cursed into a rat, became Ganesha's mount. |
| `nandi` | Nandi, the bull of Shiva | `cow` | the white bull couchant, garlanded, a bell at the neck, halo | torso, neck, head, snout, horn 2, hump, dewlap, leg 4, tail_thin, ear 2, caparison, jewel, halo, eye 2 | 208 | couchant, facing the soul as Nandi faces the shrine | risen, head swinging, the bell clanging | Nandi sits facing the sanctum. |
| `kamadhenu` | Kamadhenu (Surabhi), the wish-cow | `cow` | the cow with wings, a fanned peacock tail and a human face | torso, neck, head, horn 2, dewlap, leg 4, ear 2, wing 2, tail_fan, plume 3, eye 2 | 192 | standing close, wings folded over the soul | wings raised, withholding | Surabhi rose from the churning of the ocean. |
| `winged_bull` | the winged bull (the ox of the four living creatures) | `cow` | the bull with wings and a halo | torso, neck, head, snout, horn 2, hump, leg 4, tail_thin, ear 2, wing 2, halo, eye 2 | 204 | standing at the soul's side, wings raised behind it | head lowered, wings beating | Ezekiel 1:10; Revelation 4:7. |
| `yama_buffalo` | the buffalo of Yama | `buffalo` | the black buffalo with a ring (the noose) floating at its horns and a caparison | torso, head, snout, horn 2, leg 4, tail_thin, ear 2, halo, caparison, eye 2 | 176 | standing still as a judge, the ring level | the ring drops over the soul's head | Yama rides a buffalo and carries a noose. |
| `mriganka` | Mriganka, the deer in the Moon | `deer` | the deer with a crescent between its antlers, made of moonlight | torso, neck, head, snout, ear 2, leg 4, tail_thin, antler 2, halo, eye 2 | 188 | stepping lightly around the soul, the crescent lit | golden, glinting, leading away (Maricha's lure) | Chandra's mount is the antelope; the Moon is 'deer-marked'. |
| `unicorn` | the unicorn | `horse` | a white horse-like body with a single long horn and a beard | torso, neck, head, snout, leg 4, tail, crest, ear 2, horn, eye 2 | 176 | lying with its head in the soul's lap | horn lowered at the soul, untameable | Western fallback for Virgo; its ordinary form is the deer (Lambspring). |
| `vanara` | the vanara at full stature (Hanuman's form) | `monkey` | the monkey grown tall, floating, holding a mountain-peak in one hand | torso, head_round, arm 2, leg 2, tail, ear 2, rock, crown, eye 2 | 164 | hovering at the soul's side, offering the peak | growing huge and burning (the burning of Lanka) | The vanara who leaps the ocean and carries the mountain of herbs. |
| `nakula_jewel` | the jewel-spitting mongoose of Kubera | `mongoose` | the mongoose with jewels falling from its mouth | torso, head, snout, leg 4, tail, ear 2, jewel 6, eye 2 | 168 | jewels spill at the soul's feet | it hoards the jewels and bares its teeth |  |
| `garuda` | Garuda, the eagle-man | `eagle` | eagle body with human arms, a crown and a halo, wings wide | torso, head_round, beak, wing 2, tail_fan, leg_thin 2, talon 2, arm 2, crown, halo, eye 2 | 164 | hovering above the soul with hands joined | talons out, the eater of serpents stooping | Vishnu's mount; enemy of the nagas. |
| `jatayu` | Jatayu, the vulture-king | `vulture` | the vulture crowned, with immense wings | torso, neck, head, beak, wing 2, tail_fan, leg_thin 2, ruff, crown, eye 2 | 132 | wings spread over the soul in defence | wounded, one wing cut, falling and rising | Jatayu died defending Sita. |
| `kakabhushundi` | Kakabhushundi, the crow-sage | `crow` | the crow with a crest and a halo, perched still | torso, head_round, beak, wing 2, tail_fan, leg_thin 2, crest, halo, eye 2 | 116 | perched on the soul's shoulder, telling (its beak opens on the beat) | silent, eyes closed, turned away | The crow who narrates the Ramayana in the Ramcharitmanas. |
| `makara` | makara, the sea-creature | `crocodile` | deer- or elephant-headed crocodile with a fish's tail and fins | torso, head, snout, leg 2, tail, antler 2, trunk, fin 2, tail_fan, eye 2 | 176 | swimming in the air around the soul, the tail curling | jaws open, circling below | The sign Makara is mrigasya, deer-faced (Brihat Jataka 1.5); Ganga's and Varuna's mount; Kama's banner. |
| `centaur` | the centaur archer | `horse` | horse body with a human torso, arms drawing a bow | torso 2, head, arm 2, bow, leg 4, tail, eye 2 | 184 | bow lowered, walking beside the soul | bow drawn on the soul | Dhanu is 'a man with a bow whose hind part is a horse' (Brihat Jataka 1.5). |
| `sea_goat` | the sea-goat | `goat` | goat's forequarters and horns ending in a fish's coiled tail | torso, neck, head, horn 2, leg 2, coil 4, tail_fan, crest, eye 2 | 148 | swimming up the air beside the soul | diving, dragging downward |  |
| `flying_lion` | the flying lion (the red lion) | `lion` | the lion with wings: the fixed made volatile | torso, head_round, mane, leg 4, tail, ear 2, wing 2, eye 2 | 188 | wings raised, lying before the soul | roaring in the air above the soul | Lexicon cw_flying_lion; the red lion is the green lion ripened (rubedo). |
| `phoenix` | the phoenix | `eagle` | a flame-bodied bird rising from an ash disc, wings of flame | torso, head, beak, wing 2, tail_fan, plume 5, flame 4, eye 2 | 140 | burning steadily above the soul | burning down to ash, rising, burning again without rest | Lexicon phoenix: the end of the opus, the red stone. |
| `double_swan` | the double-necked swan | `swan` | one swan body with two necks and heads, facing each other | torso, neck 4, head 2, beak 2, wing 2, eye 4 | 148 | the two heads turned to the soul in harmony | the two heads turned against each other | The twin of Gemini as one body; echoes the rebis (lexicon rebis). |
| `lunar_crab` | the lunar crab | `crab` | the crab whose carapace is a crescent, legs of light | shell, pincer 2, leg_thin 6, halo, eye 2 | 120 | resting in the soul's shadow, shell glowing | pincers closing on the soul's edge | Cancer is the Moon's sign. |
| `aion_fishes` | the two fishes of Aion | `fish` | two luminous fishes joined by a cord, swimming in opposite directions | torso 2, fin 6, tail_fan 2, cord, halo, eye 4 | 116 | circling the soul in opposite directions, the cord a ring | pulling apart, the cord taut across the soul |  |
| `eagle_of_lights` | the eagle of lights | `eagle` | an eagle drawn by points of light | torso, head_round, beak, wing 2, tail_fan, leg_thin 2, talon 2, lamp 6, eye 2 | 148 | hovering above the soul, speaking with one voice | the lights scatter and re-form | Lexicon dante_heaven_jupiter. |
| `peacock_display` | the peacock of all colours | `peacock` | the peacock with its train fully opened into a wheel of eyes | torso, neck, head, plume 12, wing 2, leg_thin 2, eye 2 | 180 | the wheel of the train turns slowly behind the soul | the eyes of the train stare; it screams | Lexicon cauda_pavonis, planet_venus. |
| `griffin` | the griffin | `eagle` | eagle in front, lion behind: two natures in one body | torso, head, beak, wing 2, talon 2, leg_thin 2, leg 2, tail, eye 2 | 140 | drawing slowly around the soul as the griffin draws the chariot | the halves pull apart | Lexicon dante_griffin, which echoes rebis. |

---

## 9. Parameters

| Parameter | Type | Range | Default | Meaning |
|---|---|---|---|---|
| `familiar.present` | bool | [false, true] | false | Whether a familiar is drawn at all. |
| `familiar.tier` | enum | ["yoni", "rashi", "vahana", "babylonian", "western", "lexicon", "none"] | "none" | Which table chose the creature: the nakshatra yoni, the sign figure, a graha's vahana (no routing), the Babylonian sign figure (the Babylonian reading leads: familiar.tradition), the tropical sign (no birth-chart reading), the lexicon sequence (no birth date). |
| `familiar.tradition` | enum | ["jyotish", "babylonian", null] | null | The birth-chart reading the familiar's chart tiers read: the one with the higher fidelity (clarity.jyotish, clarity.babylonian), Jyotish on a tie; null with neither. Both readings stay in the profile (implementation_plan.md D7). |
| `familiar.mode` | enum | ["single", "shifting", "pair", "none"] | "none" | One creature; one creature shifting between the operative and the divergent figure's creature; two creatures (figure 'both'). |
| `familiar.figure` | enum | ["anima", "animus", "both", "none"] | "none" | The figure the familiar embodies: anima_animus.figure.operative. |
| `familiar.route` | enum | ["eros", "compensatory", "present_body", "classical", "default", "none"] | "none" | The determination that decided the operative figure (from anima_animus.figure.basis), which names the chart unit read. |
| `familiar.unit` | {kind, lon, nakshatra, pada, sign} | null | null | The chart point the creature is read from: kind karaka_venus | karaka_jupiter | seventh | lagna | moon | chandra_seventh | sun_tropical. |
| `familiar.candidates` | list<{species, sex, weight, nakshatra|sign}> | 1-2 entries, weights sum to 1 | [] | Creatures still possible under birth-time uncertainty; the renderer flickers between them by weight. |
| `familiar.species` | creature id | keys of tables.creatures | null | The ordinary creature (stages 1-3). |
| `familiar.fantastic_form` | creature id | keys of tables.creatures | null | The creature's fantastic form (stage 4 construction) for its tradition. |
| `familiar.sex` | enum | ["female", "male", "both", "none"] | "none" | Sex the creature is drawn in: the figure's (anima female, animus male). |
| `familiar.yoni_sex` | enum | ["female", "male", null] | null | Sex the nakshatra's own yoni carries. |
| `familiar.concord` | float | [0, 1] | 1 | 1 when the yoni's sex equals the figure's; 0 when it differs (the creature keeps a residue of the yoni's sex features at 0.35). |
| `familiar.stage_spread` | [4] floats | sums to 1 | [1, 0, 0, 0] | Blend weights of the four stage constructions (rough, animal, bearer, luminous): the figure's stage spread. |
| `familiar.stage_mean` | float | [0, 1] | 0 | (sum k p_k - 1) / 3 over familiar.stage_spread (the same measure as motion's stage_mean). |
| `familiar.fantastic` | float | [0, 1] | 0 | Weight of the fantastic form: stage 4 share. |
| `familiar.hybrid` | enum | [null, "makara"] | null | Makara overlay when the unit lies in the sign Makara: fish tail and fins at 0.6 + 0.4 x fantastic. |
| `familiar.habitat` | enum | ["ground", "upright", "water", "burrow"] | "ground" | How the creature meets the floor, from the class of the unit's sign: quadruped, biped (rears upright at stages 3-4), watery (glides half-sunk in a rippling floor plane), insect (rises out of the floor). |
| `familiar.coat` | symbol id | ["nigredo", "viriditas", "cauda_pavonis", "albedo", "citrinitas", "rubedo", null] | null | Alchemical colour stage laid over the creature's hide or plumage: form.surface.id when it is a colour stage. |
| `familiar.face` | enum | ["positive", "negative", "unknown"] | "unknown" | The figure's face. |
| `familiar.menace` | float | [0, 1] | 0.5 | 1 negative, 0 positive, 0.5 unknown; for 'both' the larger of the two faces. |
| `familiar.enemy_feature` | creature id | keys of tables.creatures | null | With a negative face: the enemy yoni whose signature part the creature grows (horns, mane, tusks, hood) at 0.5 strength. |
| `familiar.dimorphism` | float | [0.4, 1] | 0.7 | How strongly the creature's sex features show: 0.4 + 0.6 x |2 x polarity.self - 1|. |
| `familiar.second` | {species, fantastic_form, sex, figure, route, unit, stage_spread, face} | null | null | The second creature: the divergent figure's (mode shifting) or the yoni partner (mode pair). |
| `familiar.shift_share` | float | [0, 0.5] | 0 | Share of each cycle spent as the second creature (shifting); 0.5 for a pair. |
| `familiar.determinations` | {classical, compensatory, eros} | null | null | The creature each determination would give (unit, species, sex), for the explain view. |
| `familiar.carrier` | enum | ["IS", "ES", "IN", "EN", "IT", "ET", "IF", "EF", null] | null | The inferior type mode, which carries the figure. |
| `familiar.element` | enum | ["earth", "air", "fire", "water", null] | null | Element of the carrier's function: sensation earth, thinking air, intuition fire, feeling water. |
| `familiar.sureness` | float | [0.3, 1] | 0.5 | How sure the gait is: 0.3 + 0.7 x norm(score of the inferior mode). Low values stumble and lurch. |
| `familiar.response` | enum | ["compensate", "mirror"] | "compensate" | How it answers the soul's state: positive face opposes and steadies; negative face mirrors and amplifies. |
| `familiar.lord` | graha | null | null | The running dasha lord whose vahana the species is, if any. |
| `familiar.lord_bond` | float | [0, 1] | 0 | 1 when the species is the mahadasha lord's vahana, 0.5 the antardasha lord's. |
| `familiar.operation` | symbol id | null | null | Alchemical operation of the unit's sign (the twelve processes): the look of the familiar's own shape changes. |
| `familiar.scale` | float | [0.3, 1.3] | 0.55 | Size relative to the soul's radius. |
| `familiar.distance` | float (soul radii) | [0.6, 6] | 1.5 | Home distance from the soul's centre. |
| `familiar.home_theta` | degrees | [0, 360] | 0 | sky.frame.theta of the unit: the side of the soul the familiar keeps to (0 behind, toward the lagna; 180 in front). |
| `familiar.home_dir` | vec3 | unit | [0, 0, -1] | Horizontal part of sky.frame.position(unit lon, 0): the direction it keeps to; for 'afar' the full dome direction. |
| `familiar.behaviour` | enum | ["circling", "behind", "facing", "guarding", "stalking", "blocking", "resting", "perched", "afar", "steadying"] | "circling" | Base behaviour before per-frame reactions. |
| `familiar.attention` | float | [0, 1] | 0.6 | Share of time its gaze holds its target. |
| `familiar.gaze` | enum | ["soul", "viewer", "sky", "world"] | "soul" | Default gaze target. |
| `familiar.clarity` | float | [0, 1] | 0 | 0.5 x (local('anima_animus') + local('jyotish')): the same value style.familiar_stage reads. |
| `familiar.resolution` | float | [0.15, 1] | 0.15 | 0.15 + 0.85 x familiar.clarity. |
| `familiar.visibility` | float | [0, 1] | 0 | Opacity multiplier. |
| `familiar.triangle_budget` | int | [0, 700] | 0 | Triangles of the meshes drawn (ordinary and fantastic, each when its weight >= 0.1), times the LOD factor. |
| `familiar.colour` | hex | null | null | Creature colour: coat, else the fantastic form's colour when fantastic >= 0.5, else the species colour. style.familiar_tint reads it. |
| `familiar.symbol` | creature id | null | null | Id of the creature currently shown (style reads it as the creature symbol id). |
| `familiar.lexicon_id` | symbol id | null | null | Lexicon entry of the shown creature when one exists (caput_corvi, green_lion, ouroboros, phoenix, cw_flying_lion, dante_griffin, cauda_pavonis, cw_golden_fleece). |
| `familiar.frame.behaviour` | enum | ["circling", "behind", "facing", "guarding", "stalking", "blocking", "resting", "perched", "afar", "steadying", "pouncing", "retreating"] | "circling" | Behaviour this frame. |
| `familiar.frame.position` | vec3 (soul radii) | null | [0, 0, -1.5] | Position this frame. |
| `familiar.frame.velocity` | vec3 (radii/s) | null | [0, 0, 0] | Velocity this frame (style trails read it). |
| `familiar.frame.heading` | vec3 | unit | [0, 0, 1] | Facing direction this frame. |
| `familiar.frame.pose` | enum | ["stand", "walk", "run", "couchant", "rear", "crouch", "perch", "fly", "coil", "swim"] | "stand" | Pose this frame. |
| `familiar.frame.valence` | float | [-1, 1] | 0 | Expressed valence of the familiar (head and tail carriage). |
| `familiar.frame.arousal` | float | [0, 1] | 0.3 | Expressed arousal (gait tempo, orbit speed). |
| `familiar.frame.dominance` | float | [-1, 1] | 0 | Expressed dominance (swell, approach). |
| `familiar.frame.definition` | float | [0, 1] | 0 | min(familiar.clarity, motion.definition + 0.1): it becomes defined as the soul does. |
| `familiar.frame.resonance` | float | [0, 1] | 0 | Visibility of motion's ghost of the operative figure: eyes and outline glow by 1 + resonance. |
| `familiar.frame.split` | bool | [false, true] | false | Both creatures shown at once (mode shifting during motion.phase split). |
| `familiar.frame.form_mix` | float | [0, 1] | 0 | Share of the second creature in the shown mesh (shifting) this frame. |

---

## 10. Worked example: the engine's documented run

**Chart** (`docs/index/jyotish-and-tools.md` A5): 1990-01-01 12:00 America/Los_Angeles, 47.6 N
122.3 W. Asc 354.49 (Meena, Revati 3), Moon 314.05 (Kumbha, Shatabhisha 3), Venus Makara 12°27'
(Shravana 1, retrograde), Jupiter Mithuna 11°22' (Ardra 2, retrograde). As of 2026-12-10:
Saturn–Mars–Saturn, Sade Sati setting.

**Assumed routing:** the Anima / Animus values of `modules/visualizer/samples/sample_full.json`
(synthetic): a straight man, presentation 3; steps 2-6 anima, step 1 null; operative anima,
decided at step 2 (compensatory); not divergent; anima spread [0.15, 0.45, 0.30, 0.10], positive
face; polarity self 22/60, observer 19/60, gap 3/60; inferior IF scored 41/100. Clarity from
`clarity-and-scene.md` 2.9 case 3: anima_animus 0.772, jyotish 0.847, curve 0.961.

**Determinations:**

| Determination | Unit | Longitude | Nakshatra, pada | Sign | Yoni | Familiar |
|---|---|---|---|---|---|---|
| compensatory (operative) | 7th point (Asc + 180) | 174.4883 | Chitra 1 | Kanya 24.49 | tiger, female | a tigress |
| classical | Moon (janma nakshatra) | 314.0481 | Shatabhisha 3 | Kumbha 14.05 | horse, female | a mare |
| eros | Venus (kalatra karaka; anima) | 282.45 | Shravana 1 | Makara 12.45 | monkey, female | a she-monkey |

**The familiar: a tigress.** The compensatory route reads the 7th point, 174.49 (Kanya 24°29'),
Chitra pada 1, whose yoni is the female tiger; the anima is female, so concord is 1. Its stage
spread is mostly the living animal (stage 2, Helen: a long graceful line, slow sinuous turns) with
a bearer's caparison and kneeling carriage at 0.30 and a trace (0.10) of its fantastic form, the
winged shardula. Chitra lies in Kanya, a biped sign, so at its stage 3-4 weight (0.40) it rises
upright. The 7th point sits at theta 180 on the dome: the tigress keeps to the front of the soul,
facing it. With `form.surface` in albedo (the Sade Sati setting phase) she is white. The inferior
IF makes her a water-carried, introverted familiar: close and low, gazing at the soul, breathing
with it, with fins at the joints; the positive face, the introverted carrier and a home on the
near half of the dome give `facing`: she lies still between the soul and the viewer, facing the
soul. The gap is small (gap_n 0.17), so she stays at 1.5 radii. The tiger is no running
lord's vahana (Saturn's crow, Mars's ram), so `lord_bond` is 0. When the soul melts she comes to
it and holds still against it; when it flares she crouches and cools; when it settles she lies
down at its feet.

| Parameter | Value |
|---|---|
| `familiar.tier` | yoni |
| `familiar.mode` | single |
| `familiar.figure` | anima |
| `familiar.route` | compensatory |
| `familiar.unit` | {"kind": "seventh", "lon": 174.4883, "nakshatra": "Chitra", "pada": 1, "sign": "Kanya"} |
| `familiar.species` | tiger |
| `familiar.sex` | female |
| `familiar.yoni_sex` | female |
| `familiar.concord` | 1 |
| `familiar.fantastic_form` | shardula |
| `familiar.stage_spread` | [0.15, 0.45, 0.3, 0.1] |
| `familiar.stage_mean` | 0.45 |
| `familiar.fantastic` | 0.1 |
| `familiar.hybrid` | null |
| `familiar.habitat` | upright |
| `familiar.coat` | albedo (with form.surface.id = albedo, the Sade Sati setting phase) |
| `familiar.face` | positive |
| `familiar.menace` | 0 |
| `familiar.enemy_feature` | null |
| `familiar.dimorphism` | 0.56 |
| `familiar.carrier` | IF |
| `familiar.element` | water |
| `familiar.sureness` | 0.587 |
| `familiar.response` | compensate |
| `familiar.lord` | null |
| `familiar.lord_bond` | 0 |
| `familiar.operation` | distillatio |
| `familiar.scale` | 0.788 |
| `familiar.distance` | 1.5 |
| `familiar.home_theta` | 180.0 |
| `familiar.behaviour` | facing |
| `familiar.attention` | 0.725 |
| `familiar.gaze` | soul |
| `familiar.clarity` | 0.870 |
| `familiar.resolution` | 0.89 |
| `familiar.visibility` | 0.909 |
| `familiar.triangle_budget` | 352 |
| `familiar.colour` | #f4f4f0 (albedo coat) |

Values for `sample_full.json` without its Babylonian reading. With it (the full Babylonian reading
beside Jyotish, which still leads) the creature is the same; the higher total raises the curve, so
`familiar.clarity` is 0.873 and `familiar.visibility` 0.911.

**Date only, same birth date** (place known, no time):

- Classical (janma nakshatra): Shatabhisha (horse, female) 0.94, PurvaBhadrapada (lion, male) 0.06. A mare with a 6% flicker of a lioness.
- Compensatory (7th from the Moon, no lagna): Magha (rat, male) 0.447, PurvaPhalguni (rat, female) 0.553. The species is certain (a rat, Magha and Purva
  Phalguni being the rat pair); only the yoni sex, and so the concord, is uncertain.
- Eros (Venus): Shravana throughout the day, a she-monkey; Venus is in Makara, so she carries the
  makara's fish tail.

**Western fallback, same birth date:** tropical Sun 281.15
(Capricorn 11.15°), far from a cusp: a she-goat
(anima), stage 2 dominant, standing on a high point near the soul, with the sea-goat at weight
0.10; her shape changes in the manner of fermentatio (the process under Capricorn).

**Divergent variant** (same chart): Gay man, masculine, prefers a masculine partner (module case table): step 1 animus (operative, eros), steps 2, 4, 5, 6 anima; divergent_steps [2, 4, 5, 6]; animus spread [0.30, 0.40, 0.20, 0.10], anima spread as above. The operative
animus reads Jupiter in Ardra 2 (Mithuna), the female dog: A male dog (Jupiter in Ardra, a female yoni: concord 0, so a faint residue of the bitch's lighter frame) that shifts into the tigress of the 7th point for a third of each cycle (shift_share = clamp(0.5 x 4/6, 0.15, 0.45) = 0.333). Ardra lies in Mithuna (biped), so the dog stands upright when its stage 3-4 weight is high. In a motion split both creatures stand at once.

---

## 11. Mapping table

| Input | `familiar.*` parameter | Rule | Status | Basis |
|---|---|---|---|---|
| `anima_animus.figure.operative` | `familiar.figure`, `familiar.sex` | copy; anima → female, animus → male, both → pair | sourced | anima-animus.md: operative figure; the figures' sexes |
| `anima_animus.figure.basis` | `familiar.route` | step 1, 3 → eros; 2, 4 → compensatory; 5 → present_body; 6 → classical; 7 → default | proposed | anima-animus.md routing table; research doc 3.2 determinations |
| `jyotish.positions.Venus` / `.Jupiter` | `familiar.unit` (eros) | nakshatra of Venus (anima) or Jupiter (animus) | proposed | BPHS ch. 32 (Venus kalatra karaka); stree jataka (Jupiter for the husband), recall |
| `jyotish.positions.Asc` | `familiar.unit` (compensatory) | nakshatra of Asc + 180 | proposed | 7th house = partner, the other (BPHS bhava significations, recall) |
| `jyotish.positions.Asc` | `familiar.unit` (present_body) | nakshatra of Asc | proposed | 1st house = tanu, the body |
| `jyotish.positions.Moon`, `jyotish.janma_nakshatra` | `familiar.unit` (classical, default) | janma nakshatra | sourced | yoni koota is read from the janma nakshatra (Muhurta Chintamani, recall) |
| unit nakshatra | `familiar.species`, `familiar.yoni_sex` | tables.yoni | sourced | Muhurta Chintamani, Narada Samhita (recall) |
| `familiar.yoni_sex`, `familiar.sex` | `familiar.concord` | 1 if equal, else 0 (residue 0.35) | proposed | species from the chart, sex from the figure |
| `jyotish.observation.birth_time_uncertainty_min` | `familiar.candidates`, `familiar.tier` | window = speed x u; >2 nakshatras → rashi; unstable sign → western | proposed | clarity.json sky jitter speeds (0.2507 and 0.00915 deg/min) |
| unit sign | `familiar.species` (rashi tier) | sign figure; human signs → lord's vahana | sourced / proposed | Brihat Jataka 1.5; BPHS ch. 4 |
| `jyotish.janma_nakshatra` without anima_animus | `familiar.species` (vahana tier) | vahana of the nakshatra lord, unsexed, stage 1, visibility 0.25 x local(jyotish) | proposed | vahana table (Navagraha iconography, recall) |
| `babylonian.positions.Moon` / `.Sun` without anima_animus, Babylonian leading | `familiar.species` (babylonian tier, rule 9) | Moon's sign creature (else Sun's; first sign when uncertain), unsexed, stage 1, visibility 0.25 x local(babylonian), no lord | ruled | Babylonian council, docs/audit/babylonian-council/resolution.md 2.2 |
| `subject.birth.date` without Jyotish | `familiar.species` (western tier) | tropical Sun sign creature | sourced / proposed | Hyginus II; tetramorph; Physiologus; Pernety (recall) |
| anima_animus without birth date | `familiar.species` (lexicon tier) | colour birds (anima), lion green → red → winged (animus), griffin (both), by dominant stage | proposed | lexicon caput_corvi, cauda_pavonis, phoenix, green_lion, cw_flying_lion, dante_griffin |
| `familiar.species` | `familiar.fantastic_form` | tables.creatures.*.fantastic_form by tradition (and sex for the cow) | sourced | MBH (Uchchaihshravas, Airavata, Surabhi, Garuda), RV 10.14 (Yama's dogs), Ramayana, temple vyala, etc. (recall) |
| `anima_animus.<fig>.stage.1-4` | `familiar.stage_spread`, `familiar.stage_mean`, `familiar.fantastic` | copy; mean; stage 4 share | sourced (spread) / proposed (look) | anima-animus.md stage spreads; forms.md anima/animus stage constructions |
| unit sign = Makara | `familiar.hybrid` | makara tail and fins at 0.6 + 0.4 x fantastic | sourced (form) / proposed (rule) | Brihat Jataka 1.5 (mrigasya) |
| unit sign and degree | `familiar.habitat` | biped → upright, quadruped → ground, watery → water, insect → burrow | sourced (classes) / proposed (use) | Brihat Jataka ch. 1; BPHS ch. 4 |
| unit sign | `familiar.operation` | the twelve processes by sign | proposed | Pernety (recall) |
| `form.surface` | `familiar.coat`, `familiar.colour` | colour stage → coat | proposed | alchemical colour birds; lexicon cw_bird |
| `anima_animus.<fig>.face` | `familiar.face`, `familiar.menace`, `familiar.response` | positive → 0, compensate; negative → 1, mirror; unknown 0.5 | sourced (face) / proposed (response) | anima-animus.md face; CW 9ii compensation and possession |
| `anima_animus.<fig>.face` = negative | `familiar.enemy_feature` | enemy yoni's signature part at 0.5 | sourced (enmity) / proposed (use) | Muhurta Chintamani yoni enmities |
| `anima_animus.polarity.self` | `familiar.dimorphism` | 0.4 + 0.6 x abs(2 x norm - 1) | proposed | CW 6: compensation in degree |
| `anima_animus.polarity.gap` | `familiar.distance`, `familiar.behaviour` = afar | 1.1 + 2.4 x clamp(gap_n / 0.3); afar at gap_n ≥ 0.3 | proposed | anima-animus.md gap = projection; lexicon projection_alchemical, coniunctio |
| `anima_animus.figure.divergent`, `.divergent_steps` | `familiar.mode` = shifting, `familiar.second`, `familiar.shift_share` | second creature from the highest-priority divergent step; share clamp(0.5 x n_div / n_answering, 0.15, 0.45) | proposed | anima-animus.md divergence; lexicon separatio, syzygy |
| `anima_animus.type.inferior`, `.type.<mode>` | `familiar.carrier`, `familiar.element`, `familiar.gaze`, `familiar.sureness` | tables.carriers; 0.3 + 0.7 x norm(score) | sourced (carrier) / proposed (look) | Beebe; anima-animus.md type read |
| `jyotish.mahadasha`, `.antardasha` | `familiar.lord`, `familiar.lord_bond` | species is the lord's vahana → 1 (MD), 0.5 (AD) | proposed | vahana table |
| `sky.frame.theta`, `sky.frame.position` | `familiar.home_theta`, `familiar.home_dir` | direction of the unit's point on the dome | proposed | skybox.md section 3 |
| stage, size class | `familiar.scale` | size x (0.85 + 0.3 x stage_mean), x 1.15 when fantastic ≥ 0.5 | proposed |  |
| face, stage, carrier | `familiar.behaviour`, `familiar.attention` | afar > blocking > stalking > guarding > behind > circling | proposed | lexicon dante_three_beasts (blocking); Nandi and the yali as guardians |
| `clarity.*` | `familiar.clarity`, `.resolution`, `.visibility`, `.triangle_budget` | 0.5 x (local(anima_animus) + local(jyotish)); LOD factor | proposed | clarity-and-scene.md 3.1; style.familiar_stage |
| `motion.phase`, `motion.pain_inst`, `motion.style` | `familiar.frame.behaviour` steadying / pouncing | collapse, snapback, pain ≥ 0.6, solutio | proposed | compensation vs possession |
| `motion.settle`, `motion.breath_period_s` | `familiar.frame.behaviour` resting / perched | settle ≥ 0.5; breathes in phase | proposed | motion.md contentment |
| `motion.flare_env`, `motion.heat`, `motion.spike_amp` | `familiar.frame.pose`, tint, spikes | crouch and cool, or rear and flare | proposed | motion.md tension and anger |
| `motion.emotion.valence`, `.arousal`, `.dominance` | `familiar.frame.valence`, `.arousal`, `.dominance` | opposed (compensate) or amplified (mirror) | proposed | motion.md emotion space |
| `motion.definition` | `familiar.frame.definition` | min(familiar.clarity, definition + 0.1) | proposed | motion.md emergence |
| `motion.ghosts` | `familiar.frame.resonance` | visibility of the operative-figure ghost | proposed | motion.md hidden traits |
| `motion.phase` = split | `familiar.frame.split`, `familiar.frame.form_mix` | both creatures shown; shifts on transits | proposed | motion.md split; divergent figure |
| `motion.pulse_phase` | gait | footfalls on the pulse; stumbles 0.15 x (1 - sureness) | proposed | motion.md rhythm |
| `motion.period_boundary` | `familiar.frame.heading` | turns to the lord's dome position | proposed | motion.md timeline |

---

## 12. Where the traditional sources differ, and the choice made

| Point | Accounts | Chosen |
|---|---|---|
| Sexes within yoni pairs | Most tables (Muhurta Chintamani) as in 3.1; a minority swap Rohini / Mrigashira and other pairs | Muhurta Chintamani |
| Uttara Ashadha's mongoose | male in most, female in some; Abhijit holds the other in the 28-nakshatra scheme | male |
| Sheep or goat (Krittika, Pushya) | mesha (sheep) in most, aja (goat) in some | ram / ewe |
| Deer or hare (Anuradha, Jyeshtha) | mriga (deer) in most, shasha (hare) in some | deer |
| Surya's mount | seven horses (Rig Veda); a one-wheeled chariot of seven horses (Vishnu Purana) | horse |
| Chandra's mount | antelope (iconography); chariot of ten white horses (Vishnu Purana) | antelope (deer) |
| Mangala's mount | ram; goat; chariot of eight red horses | ram |
| Budha's mount | lion; horse; chariot of eight horses | lion |
| Guru's mount | elephant; chariot of eight horses | elephant |
| Shukra's mount | horse; crocodile; chariot of horses | horse |
| Shani's mount | crow; vulture; buffalo; iron chariot | crow |
| Rahu's mount | lion; tiger; chariot of eight black horses | lion |
| Ketu's mount | vulture; eagle; chariot of eight horses | vulture |
| Karka's class | jalachara (watery) in most; keeta (insect) in some | watery |
| Significator of the husband | Jupiter (stree jataka); Venus for both sexes (BPHS's kalatra karaka); Mars in some modern practice | Jupiter for the animus, Venus for the anima |
| Sagittarius | a centaur (most); Crotus the satyr (Eratosthenes) | centaur |
| Scorpio's higher forms | scorpion only (classical); eagle (fixed-sign tetramorph); phoenix (later lore) | scorpion, phoenix as fantastic |
| Aquarius's creature | a man (tetramorph); Ganymede's eagle (Hyginus) | eagle |
| Alchemical processes by sign | Pernety's twelve under the signs; Ripley's twelve gates in a different order and not zodiacal | Pernety |

---

## Sources

Every traditional source is `recall` unless marked; the lexicon and the repository's documents
are `full text`.

- `MC`: Daivajna Rama, Muhurta Chintamani (c. 1600), vivaha prakarana, yoni koota (the fourteen yonis, their sexes and enmities) (recall)
- `NS`: Narada Samhita, marriage chapter, yoni koota (recall)
- `BPHS4`: Brihat Parashara Hora Shastra, ch. 4 (rashi forms and classes) (recall)
- `BPHS32`: Brihat Parashara Hora Shastra, ch. 32 (karakas: Venus for the wife) (recall)
- `STREE`: Stree jataka tradition (female horoscopy) as taught in Parashari practice, Jupiter as significator of the husband in a woman's chart (recall)
- `BJ`: Varahamihira, Brihat Jataka, ch. 1 v. 5 (forms of the signs); ch. 1 (biped, quadruped, watery and insect signs) (recall)
- `VP`: Vishnu Purana, II.12 (the chariots and horses of the planets) (recall)
- `RV150`: Rig Veda, 1.50.8-9 (the seven bay mares draw Surya) (recall)
- `NAV`: Navagraha iconography: dhyana verses and the planetary images of the Puranas (Matsya Purana) and South Indian temple shrines, vahanas of the nine grahas (recall)
- `RV1014`: Rig Veda, 10.14.10-12 (Shyama and Sabala, the four-eyed broad-nosed dogs of Yama) (recall)
- `BHAG`: Bhagavata Purana, book X: 16 (Kaliya), 36 (Arishta the bull), 37 (Keshi the horse), 43 (Kuvalayapida the elephant) (recall)
- `DM`: Devi Mahatmya (Markandeya Purana), Mahishasura, the buffalo demon (recall)
- `RAM`: Valmiki Ramayana, Aranya Kanda (Maricha's golden deer; Jatayu); Sundara Kanda (Kakasura, told by Sita) (recall)
- `MBH`: Mahabharata, Adi Parva: the churning of the ocean (Uchchaihshravas, Airavata, Surabhi); Garuda (recall)
- `RCM`: Tulsidas, Ramcharitmanas, Uttara Kanda (Kakabhushundi, the crow-sage) (recall)
- `TEMPLE`: South and Central Indian temple sculpture, vyala / yali, shardula, gajasimha guardians (recall)
- `MUDG`: Mudgala Purana; Ganesha Purana, Mushika, the rat mount of Ganesha (recall)
- `KUB`: Kubera / Jambhala iconography, the mongoose (nakula) that spits jewels (recall)
- `AGNI`: Agni iconography (Puranic and temple), the ram (mesha) as Agni's mount (recall)
- `SHESHA`: Vishnu Purana; Bhagavata Purana, Shesha / Ananta, the many-hooded serpent (recall)
- `KAM`: Kamadhenu / Surabhi in Puranic and popular iconography, the wish-cow: cow's body, wings, a woman's face, a peacock's tail (recall)
- `NANDI`: Shaiva iconography, Nandi, the bull of Shiva (recall)
- `YAMA`: Yama iconography, the buffalo mount; the noose (recall)
- `MRIG`: Chandra's epithets Mriganka, Shashanka ('deer-marked', 'hare-marked'), the animal in the Moon (recall)
- `HYG`: Hyginus, De Astronomia, book II: 16 Aquila, 20 Aries, 21 Taurus, 23 Cancer, 24 Leo, 27 Sagittarius, 28 Capricornus, 29 Aquarius (recall)
- `HYGF`: Hyginus, Fabulae, 77 (Leda and the swan; the Dioscuri) (recall)
- `ERAT`: Eratosthenes (pseudo-), Catasterismi, 28 (Sagittarius as Crotus the satyr, not a centaur) (recall)
- `TETRA`: Ezekiel 1:10; Revelation 4:7, the four living creatures (man, lion, ox, eagle), later set on the fixed signs (recall)
- `PHYS`: Physiologus, the unicorn caught in a virgin's lap (recall)
- `CW12`: Jung, Psychology and Alchemy (CW 12), Part III, 'The paradigm of the unicorn' (recall)
- `LAMB`: The Book of Lambspring (Musaeum Hermeticum, 1625), figure 3: the deer and the unicorn in the forest (recall)
- `AION`: Jung, Aion (CW 9ii), chs. 6-13, the sign of the fishes (recall)
- `PERN`: Pernety, Dictionnaire mytho-hermetique (1758), the twelve processes of the work under the twelve signs (recall)
- `ROS`: Rosarium Philosophorum (1550), the green lion devouring the sun (recall)
- `CHW`: The Chymical Wedding of Christian Rosenkreutz (1616), the flying lion with the Golden Fleece; the bird hatched from the egg (recall)
- `DANTE`: Dante, Commedia, Inferno I (leopard, lion, she-wolf); Purgatorio XXIX (griffin); Paradiso XVIII-XX (the eagle of lights) (recall)
- `ALCH_BIRDS`: Alchemical colour birds (Splendor Solis; Mylius, Philosophia Reformata; read by Jung, CW 12 and CW 14), raven (black), swan or dove (white), peacock (many colours), phoenix (red) (recall)
- `GOLDENFLEECE`: Apollonius, Argonautica; Hyginus II.20, the golden ram (Chrysomallos) and its fleece (recall)
- `BABYL`: Babylonian star lore (MUL.APIN), the goat-fish (suhurmashu), forerunner of Capricornus (recall)
- `LEX`: MatrixConformity symbol lexicon (modules/symbols/lexicon), entry named in the row (full text)
