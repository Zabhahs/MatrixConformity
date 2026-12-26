# Resolution of the Tree of Life council

This document reconciles the three council opinions on where MatrixConformity's modules sit on
the Tree of Life:

- [`kircher-hermetic.md`](kircher-hermetic.md);
- [`classical-lurianic.md`](classical-lurianic.md);
- [`jungian-alchemical.md`](jungian-alchemical.md).

It answers the audit [`../tree-of-life.md`](../tree-of-life.md) and the council brief, applies
the owner's decisions, and rules on the owner's question 3. The machine-readable form is in
[`modules/structure/tree.json`](../../../modules/structure/tree.json): `meta.ratified_decisions`,
`paths` (the Ari tree) and `ruling`. The check is
[`modules/structure/audit.py`](../../../modules/structure/audit.py); its output is in the appendix.

The members answered a brief that named Kircher's tree. Two of them wrote before the owner chose
the Ari tree; the classical member revised for it. Where a member's argument depends on
Kircher's geometry, this document says so.

---

## 0. Ratified decisions (the owner's, final)

1. **The tree is the Lurianic (Ari) tree.** Kircher's *Systema Sephirothicum* was chosen first
   and has been replaced.
2. **The seven double letters take the planets of the Short / Long recension of Sefer
   Yetzirah:** Bet Saturn, Gimel Jupiter, Dalet Mars, Kaf Sun, Peh Venus, Resh Mercury, Tav Moon.
3. **The RAADS-R cover-page gender field means the gender the subject identifies with.**

---

## 1. What was checked in this resolution

The marks follow the lexicon's access marks. **Confirmed** means this resolution read the passage
in this session and it says what the member cites. Sefaria was read through its API
(`/api/v3/texts/<Ref>`), and Kircher through the archive.org OCR of item `bub_gb_XjfzMnomDQoC`.

| Citation (member) | Where read | Result |
|---|---|---|
| SY 1:4 "ten and not nine, ten and not eleven" (C) | Sefaria, Warsaw 1884 | confirmed |
| SY 2:2 the 22 letters form "the soul of every formed being" (C) | Sefaria | confirmed |
| SY 3:1-8 mothers: the tongue decides; fire the heavens, water the earth, air between (C) | Sefaria | confirmed |
| SY 4:3 doubles against seven edges, "the Holy Palace in the centre" (C) | Sefaria | confirmed |
| SY 4:5-11 Bet Saturn … Tav Moon (C, K) | Sefaria, Warsaw 1884 with the Sefaria Community Translation | confirmed: the ratified Short / Long order |
| Gra planets: Bet Moon, Gimel Mars, Dalet Sun, Kaf Venus, Peh Mercury, Resh Saturn, Tav Jupiter (audit table, "medium-low") | Sefaria, *Sefer Yetzirah Gra Version* 4:8-14 (Kaplan) | confirmed; the audit's Gra column is right |
| SY 5:1 "twelve diagonal borders" (C) | Sefaria | confirmed. The Hebrew lists the simples ה"ו ז"ח ט"י ל"נ ס"ע צ"ק (Samekh before Ayin); the Sefaria English prints "ʽAyin-Samekh". The Hebrew order is used. |
| Pardes Rimonim 4:4: the light is like water poured into coloured vessels (C) | Sefaria | confirmed |
| Pardes 4:6: the action is done essentially through the vessels (C) | Sefaria | confirmed |
| Pardes 7:1: the 22 channels, the variant readings, and the editor's note on Cordovero's own figure (*Or Ne'erav* VI:2) (C) | Sefaria | confirmed; the arousal from below (*hit'orerut*) is in the same chapter |
| Pardes 7:2: Binah brings the letters "from potential to actuality" (C) | Sefaria | confirmed |
| **Pardes 7:3: "Malkhut receives shefa only through Yesod"**; the Netzach and Hod channels to Malkhut "do not stand at all" (C) | Sefaria | **confirmed** (כי ברור הוא שהמלכות לא תקבל שפע כ"א ע"י היסוד) |
| **Pardes 8:23: Yesod the *shoshvin* and the *ammah*; Malkhut has three aspects in the union, toward Yesod, toward Tiferet, and toward Gedulah, Gevurah, Netzach and Hod** (C) | Sefaria | **confirmed** |
| Pardes 8:24: Netzach sealed with the power of life (C) | Sefaria | confirmed |
| **Pardes 8:26: "Yesod receives them all and bestows into Malkhut… they have no permission to bestow on the lower ones except through her"** (C) | Sefaria | **confirmed** |
| **Etz Chaim 1:2: tzimtzum, kav, the circles, yosher in the form of Adam, inner and surrounding light** (C) | Sefaria, Hebrew and English | **confirmed**. Seg. 5 adds a sentence the members did not quote, used in §4 below. |
| EC 4:3: the vessel gives division, boundary and measure; *or yashar* and *or chozer*, with the vessels made on the return (C) | Sefaria | confirmed |
| EC 6:5: *or yashar* is mercy, *or chozer* is din (C) | Sefaria | confirmed |
| EC 8:1: the Nekudim were emanated "in their circles alone, without yosher"; Ecclesiastes 7:29 (C) | Sefaria | confirmed |
| EC 8:2: masach and parsa (C) | Sefaria | confirmed |
| EC 8:4: the seven kings are Da'at to Malkhut; one light stayed in Yesod's vessel "to give life to the vessel of Malkhut, which has nothing of her own" (C) | Sefaria | confirmed |
| EC 9:1: Da'at the first king; mayin nukvin raised through Da'at (C) | Sefaria | confirmed |
| EC 9:8: not clothed one within another, not in lines, "each by itself, therefore they died" (C) | Sefaria | confirmed; the same passage says the kings went out first "in their circles alone" |
| EC 10:1 the twelve partzufim; EC 10:3 "each became a soul to the next… clothed one within another" (C) | Sefaria | confirmed |
| Zohar, Bereshit 1:2: the concealed supernal point, "Beginning" (C) | Sefaria | confirmed |
| Zohar, Vayechi: "she has no light of her own" (C) | Sefaria | confirmed at **81:829**; the member cites 81:830 |
| Zohar, Sifra di-Tzniuta 2:3: "before there was a balance… the first kings died" (C) | Sefaria | confirmed |
| Tikkunei Zohar 17a: "mocha chokhmah", "Binah libba", "Malkhut peh, Torah she-be'al peh" (C, J) | Sefaria | confirmed |
| Tikkunei Zohar 17b: "Judgement is Gevurah" (C) | Sefaria | confirmed |
| Bahir 61 (tzaddik, foundation of the world) and 83 (circumcision and partner counted as one) (C) | Sefaria, Community Translation numbering | confirmed |
| Sha'arei Orah 5:2: YHVH the pillar, unifying from below and bestowing from above (C) | Sefaria, trans. Markel | confirmed |
| Sha'arei Orah 2:2 and 2:66: Yesod "the end of the nine levels" draws all conduits into Lordship (C) | Sefaria | confirmed |
| Kircher, *Oed. Aeg.* II.i p. 300: the seminal reasons go "most of all into Tiferet alone, the heart of the world… then by the mediation of Yesod… collected by Malkhut" (K) | archive.org OCR | confirmed ("in Tiphereth solam, cor Mundi … mediante Iesod seu fundamento tandem a Malcuth sublunari Mundo collectae") |
| Sha'arei Orah 3-4, 6, 7; EC 4:1, 9:7, 10:5; Pardes 8:9; Knorr; Mathers; other Kircher pages | not re-read | as each member marked them |
| Jungian member's sources (Jung CW, Scholem, Aesch Mezareph, Fludd, Khunrath) | not available here | `recall`, as the member marked them |

C = classical-lurianic, K = kircher-hermetic, J = jungian-alchemical.

---

## 2. Placements

### 2.1 Table

All three members reached the same station for every module, each independently. Confidence is
the member's own: Kircher and Jungian give numbers, Classical gives words. "Best source" is the
strongest text the member gives, marked **(confirmed)** where §1 confirmed it.

| Station | Occupant | Kircher-hermetic | Classical-lurianic | Jungian-alchemical | Ruling |
|---|---|---|---|---|---|
| Keter | `subject.*` input record: birth data, Wechsler scores, answer sheets, chat and journal exports | Keter, 0.85; Kircher pp. 292, 295 | Keter, medium-high; EC 1:2 (confirmed) | Keter, 0.7; *Aesch Mezareph* | **Keter** |
| Chokhmah | Jyotish | Chokhmah, 0.9; Kircher pp. 217, 292 | Chokhmah, high; Zohar Bereshit 1:2, TZ 17a (confirmed) | Chokhmah, 0.8; Fludd | **Chokhmah** |
| Binah | PAS, with the PASF knowledgebase | Binah, 0.85; Kircher p. 290 *Intelligentia* | Binah, high; Pardes 7:2, TZ 17a (confirmed) | Binah, 0.85; *Aesch Mezareph* (lead) | **Binah** |
| *Da'at* (uncounted) | cross-exam consistency check and the fidelity metric | Da'at on canal 3 (Keter-Tiferet), 0.65; Knorr s.v. Avir | Da'at, high; EC 9:1 (confirmed) | Da'at, 0.65; CW 8 | **Da'at, on the Keter-Tiferet line (Ari Bet)** |
| Chesed | QCAE | Chesed, 0.8; Kircher pp. 294-295 | Chesed, high; Sha'arei Orah 7 | Chesed, 0.7 | **Chesed** |
| Gevurah | RAADS-R | Gevurah, 0.7; Kircher pp. 294, 308 | Gevurah, high; TZ 17b (confirmed) | Gevurah, 0.75 | **Gevurah** |
| Tiferet | Borderline composite, and the Tiferet relay (§4) | Tiferet, 0.75; Kircher p. 300 (confirmed) | Tiferet, high; Sha'arei Orah 5:2 (confirmed) | Tiferet, 0.75; Khunrath | **Tiferet** |
| Netzach | SOI-R | Netzach, 0.75; Kircher p. 295 (appetite) | Netzach, medium; Pardes 8:24 (confirmed) | Netzach, 0.8; lexicon `sulphur`, `green_lion` | **Netzach** |
| Hod | chat intake, journal / blog intake, the text analysis; `intake.*`, `journal.*` | Hod, 0.8; Kircher p. 306 "Deus eloquiorum" | Hod, medium-high; Sha'arei Orah 3-4 (*hoda'ah*) | Hod, 0.75 | **Hod** |
| Yesod | Anima / Animus, and the Yesod gather (the map layer, §4) | Yesod, 0.8; Kircher p. 294 (the personal genii) | Yesod, high; Pardes 8:23 (confirmed) | Yesod, 0.8; *Aion* ch. III | **Yesod** |
| Malkhut | rendered soul-image (every scene namespace), the write-up, the insights output | Malkhut 0.9, insights 0.65; Kircher p. 295 | Malkhut high, insights medium; Pardes 8:26 (confirmed) | Malkhut 0.9, insights 0.7; TZ 17a "Malkhut peh" (confirmed) | **Malkhut** |
| *vessels* | the Universal Profile: one namespace per station, never merged | vessels, 0.7; Kircher pp. 303-304 (ten glasses) | vessels, high; Pardes 4:4 (confirmed) | vessels, 0.7; Scholem | **the vessels of every station, not a station** |
| *letters* | the Symbol lexicon | letters of the 22 canals and the 32 paths, 0.75; Kircher p. 307 | letters, medium-high; SY 2:2 (confirmed) | letters, 0.65; CW 8 | **the letters on the paths** |

*Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7), decided by delegation (statement 21): the Hod row's occupant gains the Babylonian reading; the Yesod row's gains the AACS. The table keeps 13 rows.*

### 2.2 The contested placements

- **SOI-R: Netzach.** All three place it there. The case for Yesod is that Yesod is also the
  organ (Pardes 8:23, confirmed). Pardes 8:23 also makes Yesod the *union*, and SOI-R scores
  sex apart from union. The classical member's lower confidence (medium) is the honest one. The
  ratified tree gives SOI-R its proper route to the image: Tzadi (Netzach-Yesod), into the eros
  routing step.
- **Anima / Animus: Yesod.** Unanimous. Pardes 8:23 (confirmed) is decisive: Yesod is the
  *shoshvin* that unites groom and bride. Tav, the Moon under decision 2, is Yesod's channel
  to Malkhut.
- **The Universal Profile: the vessels.** Unanimous, on three independent images: Cordovero's
  water in coloured vessels (Pardes 4:4, confirmed), Kircher's ten glasses, and Luria's
  *kelim*. It has two consequences. A module's write to its own namespace is not a feed into
  Malkhut. And the vessels are not an inlet to Malkhut: an output that reads the profile directly
  is reading around Yesod (§4).
- **Chat and journal intake: Hod.** Unanimous, with the text analysis at the same station. The
  "analysis tool" leaves Da'at.
- **Cross-exam consistency: Da'at.** Unanimous. The Kircher member put it on canal 3,
  Keter-Tiferet. On the Ari tree that line exists (Bet), so that reading carries over: Da'at
  sits on the middle line, and its measure descends Bet, then Resh, then Tav.
- **Insights: Malkhut.** Unanimous, at the lowest confidence of the set (0.65, medium, 0.7). It
  is Malkhut's "conduct in the world" (Pardes 8:26, confirmed), the Oral Torah of the reading.
- **Symbol lexicon: the letters.** Unanimous. The Kircher member adds that the lexicon is the
  correspondence layer of all 32 paths, the sefirot included. That is recorded.

### 2.3 Positions superseded by decision 1

- **Kircher member:** the side canals Qof (Netzach → Malkhut) and Shin (Hod → Malkhut) as "the
  lawful bypass of the middle pillar".
- **Jungian member:** SOI-R → rhythm on Qof as "the one direct reach of a side station into
  Malkhut".

Neither channel exists on the Ari tree, and Pardes 7:3 (confirmed) rejects both. The members'
substantive conclusion, that no module reaches Malkhut directly, stands without them.

---

## 3. The 22 paths on the Ari tree

**How the letters were assigned.** The letter-to-path assignment below was **derived** from the
classes and the order of Sefer Yetzirah. It is not read from a tradition. The classical member
could not read a traditional letter-by-letter source. Kaplan's printed Ari diagram was not
available, and no text read in this session or by the council gives a letter for each Ari line.

What is sourced, and what is derived:

| Element | Basis | Status |
|---|---|---|
| The 22 lines | Pardes 7:1, editor's figure after *Or Ne'erav* VI:2: 3 lines from Keter, 4 from Chokhmah, 3 from Binah, 3 from Chesed, 2 from Gevurah, 3 from Tiferet, 2 from Netzach, 1 from Hod, 1 from Yesod | confirmed |
| No line from Netzach or Hod to Malkhut | Pardes 7:3 | confirmed |
| Which class goes on which kind of line | SY 3:1 (the mothers decide between two palms) puts them on the 3 horizontals, the only lines that join right to left. SY 5:1 puts the simples on the 12 diagonals. The doubles take the 7 verticals that remain (SY 4:3, seven edges). | the verses are confirmed; applying them to the lines is an inference |
| The mothers, letter by letter | SY 3:3 (fire the heavens, water the earth, air between) gives Shin the top horizontal, Alef the middle and Mem the bottom | the verse is confirmed; the placement is an inference |
| The doubles and simples, letter by letter | In SY order, onto their lines, with the lines ordered by upper end (Keter first), then by lower end | **derived by rule** |

`tree.json` flags every path `letter_derived: true` and carries the rule. The numbering 1-22
follows the classical opinion. The Kircher / Golden Dawn number and letter of the same pair are
given for reference.

| n | Letter | Class | Line | Joins | SY (Short / Long; Gra for doubles) | Kircher / GD letter on the same pair | Existing feed (tracked docs unless marked) | Proposed feed / role in the descent |
|---|---|---|---|---|---|---|---|---|
| 1 | ש Shin | mother | horizontal (top) | Chokhmah-Binah | fire | 14 Dalet | none | Jyotish timing → PAS |
| 2 | א Alef | mother | horizontal (middle) | Chesed-Gevurah | air, "the tongue that decides" | 19 Tet | QCAE → RAADS-R cross-check | (keep) |
| 3 | מ Mem | mother | horizontal (bottom) | Netzach-Hod | water | 27 Peh | none | chat timeline ↔ `soir.behavior` |
| 4 | ב Bet | double | vertical | Keter-Tiferet | Saturn (Gra Moon) | 13 Gimel | none | supplementary screeners → Borderline. Da'at sits on this line, and `consistency.*` / `clarity.*` and `subject.*` descend it to the Tiferet relay |
| 5 | ג Gimel | double | vertical | Chokhmah-Chesed | Jupiter (Gra Mars) | 16 Vav | none | Jyotish timing → QCAE retakes |
| 6 | ד Dalet | double | vertical | Binah-Gevurah | Mars (Gra Sun) | 18 Chet | none | `pas.rf.primitive` → RAADS-R |
| 7 | כ Kaf | double | vertical | Chesed-Netzach | Sun (Gra Venus) | 21 Kaf | none | QCAE → SOI-R context |
| 8 | פ Peh | double | vertical | Gevurah-Hod | Venus (Gra Mercury) | 23 Mem | none | `intake.text.language` ↔ `raadsr.language` |
| 9 | ר Resh | double | vertical | Tiferet-Yesod | Mercury (Gra Saturn) | 25 Samekh | Anima / Animus projection and stage → Borderline (rising) | **descent:** the Tiferet relay → the Yesod gather |
| 10 | ת Tav | double | vertical | Yesod-Malkhut | Moon (Gra Jupiter) | 32 Tav | Anima / Animus → sound, write-up; untracked: → motion, form, familiar, style, insights | **the only inlet to Malkhut:** Yesod gather → every output |
| 11 | ה He | simple | diagonal | Keter-Chokhmah | Aries | 11 Alef | birth data → Jyotish | (keep) |
| 12 | ו Vav | simple | diagonal | Keter-Binah | Taurus | 12 Bet | Wechsler scores → PAS | (keep) |
| 13 | ז Zayin | simple | diagonal (crossing) | Chokhmah-Gevurah | Gemini | none | none | Jyotish timing → RAADS-R retakes |
| 14 | ח Chet | simple | diagonal | Chokhmah-Tiferet | Cancer | 15 He | `jyotish.dasha`, `.sade_sati` → Borderline | **descent:** `jyotish.*` to the relay |
| 15 | ט Tet | simple | diagonal (crossing) | Binah-Chesed | Leo | none | none | PAS Primitive pattern → QCAE context |
| 16 | י Yod | simple | diagonal | Binah-Tiferet | Virgo | 17 Zayin | four PAS feeds → Borderline | **descent:** `pas.*` to the relay |
| 17 | ל Lamed | simple | diagonal | Chesed-Tiferet | Libra | 20 Yod | `qcae.contagion_vs_perspective` → Borderline | **descent:** `qcae.*` to the relay |
| 18 | נ Nun | simple | diagonal | Gevurah-Tiferet | Scorpio | 22 Lamed | RAADS-R social relatedness, sensory-motor → Borderline | **descent:** `raadsr.*` to the relay |
| 19 | ס Samekh | simple | diagonal | Tiferet-Netzach | Sagittarius | 24 Nun | SOI-R behaviour, desire gap → Borderline (rising) | (keep) |
| 20 | ע Ayin | simple | diagonal | Tiferet-Hod | Capricorn | 26 Ayin | none | intake / journal text → Bollas widening gyre, merger, DSM 8 |
| 21 | צ Tzadi | simple | diagonal | Netzach-Yesod | Aquarius | 28 Tzadi | none | `soir.desire` → eros routing; **descent:** `soir.*` to the gather |
| 22 | ק Qof | simple | diagonal | Hod-Yesod | Pisces | 30 Resh | none | partner language → `anima_animus.polarity.observer`, `.face`; **descent:** `journal.*`, `intake.*` to the gather |

*Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7): row 11 (He) keeps the Jyotish feed. The Babylonian part of the feed leaves: the Babylonian reading sits at Hod, and its birth data reaches Hod off the paths until decision 4 is applied (TC4-9, as corrected in C4-6).*

**What falls out of the derivation.** None of the following were built into the rule:

- Tav (Moon) falls on Yesod-Malkhut, Yesod's traditional sphere.
- Alef, "the tongue that decides", falls on Chesed-Gevurah, where the QCAE ↔ RAADS-R
  cross-check weighs empathy against boundary.
- Bet (Saturn) falls on Keter-Tiferet, the line Da'at sits on.

Occupancy is 10 of 22 (lines 2, 9, 10, 11, 12, 14, 16, 17, 18 and 19). Line 29 of the Kircher /
Golden Dawn tree is lost: SOI-R → rhythm, SOI-R → motion and the SOI-R write now go off-path or
become vessel writes.

---

## 4. Ruling on question 3: how the light becomes Adam

### 4.1 What the sources say

All citations here are confirmed (§1).

1. **Ein Sof, will, tzimtzum.** "There was a simple supernal light that filled all of
   existence." When it arose in His simple will to create, He contracted Himself and left an
   empty space (EC 1:2 seg. 2). The contraction "is to reveal the root of judgement" (seg. 3).
2. **The kav.** A single straight line descends from the surrounding light. Its upper end
   touches Ein Sof and its lower end does not. It is "like a thin tube" (seg. 4) and spreads
   slowly (seg. 5).
3. **The line alone gives measure.** The members did not quote this sentence of seg. 5, and it
   decides the coordinator's question:

   > "it is necessary that the illumination of the Infinite in the emanations be through that
   > line alone. For if the light were drawn to them also from all their surroundings, the
   > emanations would be in the aspect of the emanator himself, without limit and boundary …
   > and by the line being thin, it will draw to them influence according to their need only."

   The circles themselves are joined to their source "through that line" (seg. 5).
4. **Two aspects, both true.**
   - The ten as circles one within another, each with its own inner light and surrounding light
     (seg. 5, 7).
   - The ten as yosher, "three lines in the form of the supernal Adam, … 248 limbs, … the image
     of God" (seg. 6).

   "There are two aspects, the way of circles and the way of lines, and both are one" (seg. 6).
   "This physical world is the middle point, central among all the circles" (seg. 6). So every
   circle surrounds the lowest point.
5. **The vessels.** The vessel "gives division, boundary and measure to the lights". The vessels
   are made as the light returns upward: *or yashar* descends and *or chozer* rises (EC 4:3).
   *Or yashar* is mercy and *or chozer* is din (EC 6:5).
6. **The breaking.** The Nekudim "were emanated in their circles alone, without yosher" and
   broke. Adam Kadmon was made *yashar*; the Nekudim "sought many calculations, which are the
   circles" (EC 8:1). The reason is given directly: "they were not clothed one within another
   and bound, nor divided into lines … but each was divided by itself, therefore they died" (EC
   9:8). The Zohar gives the same reason: "before there was a balance … the first kings died"
   (Sifra di-Tzniuta 2:3).
7. **Da'at and the screen.**
   - Da'at is the first king, and the mayin nukvin rise through it (EC 9:1).
   - The masach and parsa limit the light so that the level below can receive it (EC 8:2).
8. **What remains for Malkhut.** One light stayed in Yesod's vessel "to give life to the vessel
   of Malkhut, which has nothing of her own" (EC 8:4).
9. **Tikkun.** Twelve partzufim are formed (EC 10:1). "Each became a soul to the next and each
   clothes the next", so that the created can receive the light (EC 10:3).
10. **Into Malkhut.**
    - "Malkhut receives shefa only through Yesod" (Pardes 7:3).
    - "Yesod receives them all and bestows into Malkhut" (Pardes 8:26).
    - Gikatilla's practice draws "all the conduits … until they all reach El Chai and thereby
      pour into Adonai" (Sha'arei Orah 2:66).
    - Kircher's route is "into Tiferet alone … then by the mediation of Yesod … collected by
      Malkhut" (p. 300).
11. **Malkhut faces all six.** In the union, Malkhut has three aspects: toward Yesod, toward
    Tiferet, and toward Gedulah, Gevurah, Netzach and Hod (Pardes 8:23).

### 4.2 The coordinator's proposal, weighed

| Element of the proposal | Ruling | Why |
|---|---|---|
| Both modes hold at once | **kept** | EC 1:2 seg. 6: "both are one". |
| The circles let every module touch the output directly, as diffuse surrounding light (sky, ambient light, a floor in every body zone, an armillary container) | **narrowed** | EC 1:2 seg. 5: the circles are fed through the line too, and light drawn in "from all their surroundings" would have no measure. Pardes 7:3 admits no second inlet. The surround keeps its *place* in the scene (around the figure, and as a uniform floor in every zone) and its *role* (lighting and enclosing, never shaping). It loses the direct read: its values descend like all others. A direct read of a vessel is limited to the members' "provenance only". |
| Yosher: anything that shapes the figure descends Tiferet, then Yesod, then Malkhut | **kept, and widened to every module value** | Pardes 7:3, 8:26; Sha'arei Orah 2:66. Because the circles also take their values from the line, the rule covers every value, not only shape. |
| The breaking of the vessels is the melt | **kept** | EC 8:1, 9:8: what is not clothed in lines falls. The parts with thin vessels (low zone fidelity) drip first. |
| Tikkun is the shake-off | **kept** | EC 10:3: re-clothing one within another. |
| The partzufim are the emergence stages | **narrowed** | EC 10:1: the partzufim are twelve faces that stand together, not a sequence in time. The six emergence stages (membrane to manifest) measure how far the tikkun has gone. The partzufim are groups of stations (§4.3). |
| Or chozer is feedback: retakes, divergence explanations, the journal | **kept, in Vital's sense** | EC 4:3: the returning light makes the vessels. Feedback builds each vessel's measure (fidelity); it carries no light down. Pardes 7:1 (the arousal from below) adds that it is required. |
| The masach is the consistency check at Da'at | **kept** | EC 9:1 (Da'at, first king, raises mayin nukvin) and EC 8:2 (the masach limits the light so that the level below can receive it). Clarity is the screen's output. |
| The four worlds are the pipeline stages | **kept, each world a whole tree** | EC 1:2 seg. 7 (trees within trees); audit §1.1. This resolves the audit's finding 11. That finding equated worlds with stations; read as stages, each world holds all ten stations. |

**Verdict on the split.** The coordinator's circles / line split survives as the distinction of
*what a light may do* in Malkhut: surround and light, or give form. It is narrowed to the
members' "provenance only" for *how a light gets there*. Every value enters Malkhut through Yesod.
An output reads a vessel directly only to name it.

### 4.3 The descent and what it is in the system

| Stage | In MatrixConformity |
|---|---|
| Ein Sof | the person, before and beyond any measurement |
| *Ratzon*, the will | the will to be read |
| Tzimtzum and *reshimu* | the empty profile schema, with its limits fixed in advance; the append-only store |
| Kav, the thin line that spreads slowly | one reading at a time entering the `subject.*` record; retakes append and never overwrite |
| Iggulim and *or makif* | the surround: each vessel's presence and fidelity, the floor in every body zone, the sky dome, the ambient and key light, the armillary view |
| Yosher, the form of Adam in three lines | the station plan (`tree.json`) and the body zones of the figure (clarity-and-scene §3.7) |
| The lights of the head (ears, nose, mouth, eyes) | the instruments: each is a gate through which the subject's light is taken in a bounded form |
| *Or yashar* and *or chozer* make the vessels | scoring: the key and cut points bound a response into its own namespace. Feedback (retakes, divergence explanations, journal) sharpens the measure. |
| The Nekudim, each by itself | each module scored alone, before any feed or gather |
| The breaking of the vessels | the melt: parts whose vessels are thin drop back into the blob (clarity-and-scene §3.2, §3.6) |
| The 288 sparks; the light kept in Yesod | divergent answers and their explanations, kept; the Yesod gather, which gives Malkhut what she shows |
| Da'at, the first king; the masach and parsa | the consistency check and the fidelity metric (the clarity main phase): how much light each vessel may show |
| Tikkun: lines and clothing | the feeds into Tiferet, the Tiferet relay and the Yesod gather; on screen, the shake-off |
| The partzufim | Atik: the will to be read. Arikh Anpin: `subject.*` (Keter). Abba and Imma: Jyotish and PAS. Ze'ir Anpin: the six stations from QCAE to Anima / Animus, around the composite. Nukva: the rendered soul-image and its texts. |
| The four worlds, each a whole tree | Atzilut: `subject.*`. Beriah: scoring into the vessels. Yetzirah: composition, the letters, the relay and the gather. Assiah: the resolver maps, the render, the write-up, the insights. |
| Adam in Assiah | the soul-image reaching *manifest* as fidelity rises |

### 4.4 The read / write rule for outputs

This is the design the owner asked for: how the light reaches the outputs.

**Malkhut's inlet.** Malkhut (every scene namespace, the write-up, insights) has one inlet:
the **Yesod gather**, on Tav (line 10).

**Line.** Every module value that sets any output parameter reaches the output only from the
Yesod gather. This covers the figure and its surroundings, image, sound and text.

- The value first descends its station's route:

  | Station | Route to Yesod |
  |---|---|
  | Keter (`subject.*`) | Bet (4) to the Tiferet relay, then Resh (9) |
  | Da'at (`consistency.*`, `clarity.*`) | Bet (4) to the Tiferet relay, then Resh (9) |
  | Chokhmah (`jyotish.*`, including the engine's `extra` block) | Chet (14), then Resh (9) |
  | Binah (`pas.*`) | Yod (16), then Resh (9) |
  | Chesed (`qcae.*`) | Lamed (17), then Resh (9) |
  | Gevurah (`raadsr.*`) | Nun (18), then Resh (9) |
  | Tiferet (`borderline.*`) | Resh (9) |
  | Netzach (`soir.*`) | Tzadi (21) |
  | Hod (`intake.*`, `journal.*`) | Qof (22) |
  | Yesod (`anima_animus.*`) | none: it is at the gather |
  | the letters (`symbol.active`) | the route of the station whose key the binding reads |

- The **Tiferet relay** forwards every upper namespace intact, never merged, beside
  `borderline.*`.
- The **Yesod gather** collects the relay, Netzach, Hod, Yesod's own namespace and the active
  symbols. It applies the as-of date and the module gates: a closed vessel contributes no key.
  It records each key's route.
- **POOL** (resolution T1 of `docs/OPEN-ITEMS.md`, decided by delegation under statement 21; built
  2026-12-26). After the gates, the gather adds the shares of each of the 15 polar lines that draw on
  several spheres that reached it and makes the position `polar.<line>`: the sums, the position, the
  band, the placement test, coverage, confidence and the list of shares pooled
  (`modules/descent/pool.py`, through `modules/polar` `score.line_numbers`). It reweights, fills in
  and changes no share. The position is a key of the namespace `polar` at Yesod, route Tav alone, and
  is stored by no take. A share a closed gate withheld is not added; the position is still placed if
  the shares that arrived meet the rule, and its record names the sphere that is missing (T5).

**Surround.** These pass as surrounding light, which means they reach every body zone and the
whole scene, may light, reflect and enclose, and set no figure-shaping parameter:

- `clarity.gate.<module>`: whether a vessel holds light;
- `clarity.<module>`, each module's fidelity F_m, and `clarity.daat`, `clarity.total` and the
  multipliers derived from them;
- the 0.04 floor and the uniform `*` shares of the zone matrix (clarity-and-scene §3.7.4);
- the sky dome, the ambient and key light, the atmospheric haze, and the armillary view.

These values also arrive through the gather: Da'at's on the middle line, and the sky's chart
positions with Jyotish's route. Figure-shaping parameters are form, body plan, motion, metal on
the figure, the familiar, the figure's own colour, sound, rhythm, and the texts.

**Provenance.** An output may read a vessel directly, without the gather, only for its
identity. The fields are:

- namespace, station and route;
- `observed_at`, `confidence`, `retake_count`, `rater`, `source`, `instrument`,
  `instrument_version`, `items_answered`, `items_total`;
- the names and values of keys it already received through the gather.

This is Malkhut's aspect toward all six (Pardes 8:23). Every output can name each station's
contribution: the explain view, the write-up's attributions, and the `inputs` of an insight.

**Writes.**

- A module writes only its own namespace, its vessel.
- Malkhut writes only its own record: `insights.*` and scene snapshots.
- Nothing Malkhut writes is read by a station as a source. It returns upward only as *or
  chozer*, through the subject: a retake, an explanation, a journal entry.

**Resolver order.** The order of `clarity-and-scene.md` §6.1 becomes:

1. load the snapshot;
2. letters (symbol bindings);
3. Da'at (clarity main phase);
4. Tiferet relay;
5. Yesod gather;
6. the maps: sky → metal → form → motion → familiar;
7. clarity compose;
8. style.

---

## 5. Consequences for the existing designs

`audit.py`'s Malkhut inlet check lists **51 edges** that read into Malkhut from somewhere other
than Yesod (19 from tracked documents, 32 from untracked ones; appendix). It also lists the seven
that enter from Yesod. The "untracked" label is the state when the graph was built. Commit
`28b7e85` has since added the visualizer and insights files to git, so all 51 are now in tracked
files. Each place and its change, by file:

### 5.1 `docs/visualizer/clarity-and-scene.md`

| Place | Now | Change |
|---|---|---|
| §6.1 Steps (:892-902) | load → bind symbols → maps | Insert after step 2: **2a Da'at** (the clarity main phase, the masach): reads vessel metadata, sets gates and fidelities. **2b Tiferet relay**: forwards `jyotish.*` (Chet), `pas.*` (Yod), `qcae.*` (Lamed), `raadsr.*` (Nun), `subject.*` and Da'at's `clarity.*` / `consistency.*` (Bet), with `borderline.*`, intact. **2c Yesod gather**: adds `soir.*` (Tzadi), `journal.*` / `intake.*` (Qof), `anima_animus.*` and `symbol.active`; applies as-of and gates; records each key's route. Every map, the write-up and insights read the gather. |
| §6.2 (:904-926) | "Clarity first. It reads only profile values, observation metadata…"; "A map may read its own namespace and any namespace earlier in the order" | The clarity main phase is Da'at's work. Reading vessel metadata is the masach's reading and is not a Malkhut read; its results reach the scene through the gather. Add to the load rule: a profile key is readable only as a gathered key. Any other access to `profile.modules[m]` is limited to the provenance fields of §4.4, and a key with no route is a load error, listed in `scene.unresolved`. |
| §6.3 (:964) | "A dotted name is a profile key" | "a gathered profile key". |
| §6.5 pseudocode (:1027-1061) | `Env(profile, scene, …)` | `daat = clarity_main(profile)`; `relay = tiferet_relay(profile, daat)`; `gather = yesod_gather(relay, profile, active)`; `Env(gather, scene, …)`. `explain[name].inputs` records each input's route. |
| §5 scene contract (:873, :884) | `explain` lists inputs | Add `route` per input (station and channel letters). This is the provenance view: Malkhut naming each station. |
| §3.4 per-module gating (:383-386) | each rule that reads a module's keys is gated | The gate is applied once, in the gather: a closed vessel puts no key in it. Defaults stay the null contribution. |
| §3.7 intro (:551-557) | "Every module reaches every zone through a floor" | State it as the ruling: the floor (0.04) and the `*` shares are the surrounding light. They carry each vessel's fidelity, not its values. The owner shares are the yosher figure. |
| §3.7.1, row 1 (:565) | Kircher's figure of the sefirotic man as a source, access recall | Kircher's tree is replaced (decision 1). Cite Tikkunei Zohar 17a, now `full text` (confirmed: "mocha chokhmah", "Binah libba", "Malkhut peh"). |
| §3.7.1, row 2 (:566) | module stations | Add the text analysis at Hod, the gather at Yesod, and the profile as vessels, not Malkhut. |
| §3.7.2, `face` (:583) and `feet` (:594) | Malkhut zones carry Hod (journal 0.4) and Netzach / Hod (soir 0.2, journal 0.2) shares. The basis given is "the Netzach and Hod legs run into them". | That basis relies on the Golden Dawn's Netzach-Malkhut and Hod-Malkhut paths, which the Ari tree does not have. Rebase on Pardes 8:23 (confirmed): Malkhut's aspect toward Netzach and Hod in the union. These are fidelity weights delivered through the gather, so the values can stay. |
| §3.7.2, `tail` (:593) | "where Yesod passes into Malkhut" | Name the channel: Tav (line 10). |
| §3.7.3 (:605-606) | "Malkhut receives every station" | "Malkhut receives every station through Yesod and faces all six (Pardes 8:23)". |
| §3.7.4 kalapurusha boost (:641-646) | reads `jyotish.positions.*`, `.lagna`, `.moon_sign` | Read them from the gather (Chokhmah's route). |

### 5.2 `modules/visualizer/maps/*.json`

Key names can stay; the resolver resolves them from the gather. What must change is listed here.

| Map | Direct reads now | Change |
|---|---|---|
| `skybox.json` | 19 `jyotish.*` keys and nine `engine:*` keys | Gathered `jyotish.*` and `jyotish.extra.*`: the engine block is part of Chokhmah's vessel and descends Chet, then Resh. Mark the map as surround in its header. |
| `metals.json` | 16 `jyotish.*`, `symbol.active` | gathered. The sheen sits on the figure, so it is the line. |
| `forms.json` | 78 module keys (anima_animus 18, borderline 21, jyotish 14, pas 10, qcae 6, raadsr 5, soir 4), `symbol.active` | gathered |
| `motion.json` | 85 module keys, and "jyotish engine: mahadashas…" | gathered; the engine lists become `jyotish.extra.*`. "Observation timestamps" are provenance and stay direct. |
| `familiar.json` | 32 `anima_animus.*`, 11 `jyotish.*`, `engine:ayanamsa_deg`, `birth.date` (rules 0, 5, 6) | The `anima_animus.*` reads are lawful (Yesod, Tav). `birth.date` is a raw Keter input read straight into Malkhut: name it `subject.birth.date` and route it Bet, then Resh. The engine key becomes `jyotish.extra.ayanamsa_deg`. |
| `style.json` | `jyotish.mahadasha` (rule 33), `symbol.active` (rules 7-8), `anima_animus.polarity.gap` (rule 42) | Rule 33: read `sky.graha.<lord>` (already in the surround; style.md:250-258 says the sky carries it) or the gathered key. Rules 7-8: gathered. Rule 42: lawful (Yesod). |
| `clarity.json` | `<module>.observation.*`, `history`, `key_meta`, `journal.*`, `consistency.*`, `jyotish.positions.*` | The main phase is Da'at, and its vessel metadata reads stay. `jyotish.positions.*` (the kalapurusha boost) is read from the gather. The compose phase reads only the scene and is Malkhut-internal. |

### 5.3 `docs/visualizer/*.md`

| File and place | Change |
|---|---|
| `skybox.md` §2 (:25-39) | inputs from the gather; add that the sky is surrounding light: it surrounds and lights the figure and sets no figure parameter |
| `metals.md` §3.1 (:87-101) | inputs from the gather |
| `motion.md` §1.1 (:44-56), §2 (:86-160) | inputs from the gather; the observation timestamps of §11.2 are provenance |
| `forms.md` §4.1 (:361-420), §7 (:640-646), Appendix B | rules read gathered keys. The symbol bindings are the letter layer and travel with the station of the key they read. |
| `familiar.md` §2 (:38-53) | the gather precedes the maps |
| `familiar.md` §5.1-5.3 (:258-304) | `birth.date` → `subject.birth.date`, routed Bet then Resh |
| `familiar.md` §3 | Jyotish tables read gathered keys |
| `familiar.md` §6 | Anima / Animus reads are lawful (Tav) |
| `style.md` :240, :250-258 | the mahadasha colour comes from the sky (surround), not from `jyotish.*` |
| `style.md` :421-423 | `symbol.active` from the gather |
| `style.md` :332, :452 | unchanged (Yesod) |
| `astrofait-render.md` §5 (:285-300) | The armillary is built by running Astrolog on the raw chart (`render.sh`, `$CHART`), a Keter → Malkhut read with a second chart computation. Build it from the gathered Jyotish positions, the "one set of positions" that §7 (:404-407) already recommends. |
| `astrofait-render.md` §7 | Keep the armillary as a view state; it is the surround (or makif) of the ruling. |

### 5.4 Insights: `docs/modules/insights.md` and `modules/insights/`

| Place | Change |
|---|---|
| §1 `run --profile` (:24-36) | The engine reads the gathered snapshot, the output of resolver step 2c or the same gather function called as a library, not the raw profile. `profile.py` loads through it. |
| §1 `--intake-manifest` | The manifest's volume and span become Hod's `intake.*` namespace in the profile and reach insights through Qof and the gather. The engine no longer reads the manifest file directly. |
| §1 `check` (:44-48) | Add: every key in a rule's `requires` has a route to Yesod (`tree.json` `ruling.routes`). |
| §3 Inputs (:63-90) | Keys are gathered keys. `extra.mahadashas` etc. become `jyotish.extra.*`. |
| §7 ranking (:205-213) | Its fidelity reads observation confidence, completeness and retakes. These are provenance fields and stay direct. |
| §8 `insights.*` (:227-242) | The write-back is Malkhut's own record and stays. `inputs` is provenance; add `route`. Nothing upstream reads `insights.*` as a source. |
| `rules/*.json` | No key renames. The cross-module rules (`cross.json`, 30) compare namespaces that the Tiferet relay forwards together, which is lawful. `jyotish.json` timing reads `extra.*` → `jyotish.extra.*`. `writing.json` reads `intake.*` from the Hod namespace. |

### 5.5 Places outside this task's files (listed, not changed)

| Place | Change |
|---|---|
| `docs/OBJECTIVE.md` §4 channel table (:265-272) and §5 write-up (:287-291) | "Driven by" names the origin station; the values arrive through Yesod. The write-up's per-dimension reading is a vessel read (`profile → writeup`) and becomes a gather read with provenance. |
| `docs/modules/symbols.md` (:73-74) | "Feeds every visualizer channel" becomes "through the gather". |
| `modules/structure/proposed_lexicon_kabbalah.json` | The 22 `sy_path_11` … `sy_path_32` entries and the letter-path relations follow the Golden Dawn geometry and letters. They need to be regenerated on the Ari table of §3. |

---

## 6. Changes made in this resolution

- **`modules/structure/tree.json`**
  - `meta`: the three ratified decisions; `arrangement: "ari"`; the planet attribution.
  - `paths`: the 22 Ari channels with `line`, class, letter, `letter_derived: true` and the
    rule. The SY attributions are re-marked as confirmed where §1 confirmed them, and each path
    carries the Kircher / Golden Dawn letter of the same pair and its feeds on the Ari tree.
  - The superseded Kircher / Golden Dawn table moves to `paths_kircher_golden_dawn`.
  - `sefirot[].ratified` and `daat.ratified`: the station assignment of §2.
  - Graph: the profile is moved to `vessels`, the analysis tool to Hod and the PASF knowledgebase
    to Binah. Five nodes are added (`journal`, `consistency`, `insights`, `vis.familiar`,
    `vis.style`) and 32 edges found in the current designs (marked `added`, `untracked`).
  - Each edge's `path` is recomputed on the Ari tree, with the old value kept as `gd_path`.
  - `ruling`: the placements, the Malkhut inlet, the read / write rule, the surrounding-light
    keys, the provenance fields, the routes, the coordinator's elements weighed, the descent
    table, and the ruled design edges.
  - `findings`: notes on items 8, 11, 12 and 13. The verdicts are the audit's and are unchanged.
- **`modules/structure/audit.py`**: the integrity checks are now for the Ari tree. They check:
  - the channel count per upper sefirah against Pardes 7:1;
  - that there is no Netzach-Malkhut or Hod-Malkhut line;
  - that the two crossing diagonals are present;
  - that each class follows its line;
  - the `letter_derived` flag;
  - the Short / Long planets on the doubles;
  - the three ratified decisions.

  Occupancy is printed for the Ari tree. The new **Malkhut inlet check** reports every edge that
  reads into Malkhut from anywhere but Yesod, and runs the same check on the ruled design, which
  gives 0. A corrupted copy of the tree (a Netzach-Malkhut line, a wrong planet, a class
  mismatch) fails integrity as it should.

---

## 7. Decisions still open for the owner

1. **The Ari letters.** Accept the letter-by-letter assignment derived in §3, or supply a
   traditional source to replace it, such as Kaplan's Ari diagram. The derived letters drive the
   path names, the lexicon's path entries and any letter shown in the image.
2. **The four worlds.** Accept the reading ruled in §4.2: the four worlds are the four pipeline
   stages, each a whole tree. The alternatives are the YHVH scheme or the triad scheme (audit §7.5
   item 3).
3. **Inputs below Keter.** `subject.*` into QCAE, RAADS-R, SOI-R, Anima / Animus and intake is
   off-path on the Ari tree, because Keter's lines go only to Chokhmah, Binah and Tiferet. Either
   record these inputs as descending Bet to Tiferet and out along Tiferet's lines, or leave them
   off-path.
4. **The empty channels.** Whether to adopt the proposed feeds of §3 on lines 1, 3-8, 13, 15 and
   20-22, recast from audit §7.2 onto the Ari geometry.
5. **Rahu and Ketu as the Teli** (audit §7.5 item 6; unchanged).
6. **The lexicon tradition `kabbalah.sefer_yetzirah`** (audit §7.5 item 7). If it is adopted,
   its 22 path entries must first be regenerated on the Ari table.
7. **The zone shares of Netzach and Hod in Malkhut's zones** (`face`, `feet`). Keep them on the
   Pardes 8:23 basis of §5.1, or move those shares to Yesod.
8. **The partzufim.** The ruling narrows the coordinator's "partzufim are the emergence stages"
   to "the stages measure the tikkun; the partzufim are station groups". The owner may prefer the
   coordinator's mapping.
9. **The documents outside this task** (§5.5): `OBJECTIVE.md` §4-5, `symbols.md`.

---

## Appendix: `audit.py` output

Run from `modules/structure/` on 2026-12-10 (exit code 0).

```
INTEGRITY: OK

RATIFIED DECISIONS
  1. The tree is the Lurianic (Ari) tree. Kircher's Systema Sephirothicum was chosen first and has been replaced.
  2. The seven double letters take the planets of the Short / Long recension of Sefer Yetzirah.
  3. The RAADS-R cover-page gender field means the gender the subject identifies with.

GRAPH (tracked documents): 21 nodes, 59 edges
  sources (no in-edge): input, pasf_kb
  sinks (no out-edge):  analysis_tool, vis.texture, vis.base_colour, vis.colour_shift, vis.rhythm, vis.sound, vis.clarity, writeup
  cycles: none
  weakly connected components: 1 

GRAPH (tracked + untracked documents): 30 nodes, 107 edges
  sources (no in-edge): input, pasf_kb
  sinks (no out-edge):  analysis_tool, vis.texture, vis.base_colour, vis.colour_shift, vis.rhythm, vis.sound, writeup, vis.metal, vis.familiar, vis.style
  cycles: none
  weakly connected components: 1 

MODULE-TO-MODULE DEGREE (all documents, excluding input/profile/outputs):
| module       | station  | fed by modules                                     | feeds modules               |
|--------------|----------|----------------------------------------------------|-----------------------------|
| intake       | hod      | -                                                  | -                           |
| jyotish      | chokhmah | -                                                  | borderline, symbols         |
| pas          | binah    | -                                                  | borderline, symbols         |
| qcae         | chesed   | -                                                  | borderline, raadsr, symbols |
| raadsr       | gevurah  | qcae                                               | borderline                  |
| soir         | netzach  | -                                                  | borderline, symbols         |
| anima_animus | yesod    | -                                                  | borderline, symbols         |
| borderline   | tiferet  | anima_animus, jyotish, pas, qcae, raadsr, soir     | symbols                     |
| symbols      | letters  | anima_animus, borderline, jyotish, pas, qcae, soir | -                           |
| journal      | hod      | -                                                  | -                           |
| consistency  | daat     | -                                                  | -                           |

PATH OCCUPANCY (Ari tree, ratified; letters derived from the SY classes and order)
| n  | letter    | class  | line                | SY (Short/Long)      | joins            | Kircher/GD same pair | existing feed                                                                                                                                                                               |
|----|-----------|--------|---------------------|----------------------|------------------|----------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1  | ש Shin*   | mother | horizontal (top)    | fire                 | chokhmah-binah   | 14 Dalet             | unoccupied                                                                                                                                                                                  |
| 2  | א Alef*   | mother | horizontal (middle) | air                  | chesed-gevurah   | 19 Tet               | qcae -> raadsr                                                                                                                                                                              |
| 3  | מ Mem*    | mother | horizontal (bottom) | water                | netzach-hod      | 27 Peh               | unoccupied                                                                                                                                                                                  |
| 4  | ב Bet*    | double | vertical            | Saturn (gra Moon)    | keter-tiferet    | 13 Gimel             | unoccupied                                                                                                                                                                                  |
| 5  | ג Gimel*  | double | vertical            | Jupiter (gra Mars)   | chokhmah-chesed  | 16 Vav               | unoccupied                                                                                                                                                                                  |
| 6  | ד Dalet*  | double | vertical            | Mars (gra Sun)       | binah-gevurah    | 18 Chet              | unoccupied                                                                                                                                                                                  |
| 7  | כ Kaf*    | double | vertical            | Sun (gra Venus)      | chesed-netzach   | 21 Kaf               | unoccupied                                                                                                                                                                                  |
| 8  | פ Peh*    | double | vertical            | Venus (gra Mercury)  | gevurah-hod      | 23 Mem               | unoccupied                                                                                                                                                                                  |
| 9  | ר Resh*   | double | vertical            | Mercury (gra Saturn) | tiferet-yesod    | 25 Samekh            | anima_animus -> borderline                                                                                                                                                                  |
| 10 | ת Tav*    | double | vertical            | Moon (gra Jupiter)   | yesod-malkhut    | 32 Tav               | anima_animus -> insights; anima_animus -> vis.familiar; anima_animus -> vis.form; anima_animus -> vis.motion; anima_animus -> vis.sound; anima_animus -> vis.style; anima_animus -> writeup |
| 11 | ה He*     | simple | diagonal            | Aries (Taleh)        | keter-chokhmah   | 11 Alef              | input -> jyotish                                                                                                                                                                            |
| 12 | ו Vav*    | simple | diagonal            | Taurus (Shor)        | keter-binah      | 12 Bet               | input -> pas                                                                                                                                                                                |
| 13 | ז Zayin*  | simple | diagonal (crossing) | Gemini (Teomim)      | chokhmah-gevurah | none                 | unoccupied                                                                                                                                                                                  |
| 14 | ח Chet*   | simple | diagonal            | Cancer (Sartan)      | chokhmah-tiferet | 15 He                | jyotish -> borderline                                                                                                                                                                       |
| 15 | ט Tet*    | simple | diagonal (crossing) | Leo (Aryeh)          | binah-chesed     | none                 | unoccupied                                                                                                                                                                                  |
| 16 | י Yod*    | simple | diagonal            | Virgo (Betulah)      | binah-tiferet    | 17 Zayin             | pas -> borderline                                                                                                                                                                           |
| 17 | ל Lamed*  | simple | diagonal            | Libra (Moznayim)     | chesed-tiferet   | 20 Yod               | qcae -> borderline                                                                                                                                                                          |
| 18 | נ Nun*    | simple | diagonal            | Scorpio (Akrav)      | gevurah-tiferet  | 22 Lamed             | raadsr -> borderline                                                                                                                                                                        |
| 19 | ס Samekh* | simple | diagonal            | Sagittarius (Keshet) | tiferet-netzach  | 24 Nun               | soir -> borderline                                                                                                                                                                          |
| 20 | ע Ayin*   | simple | diagonal            | Capricorn (Gedi)     | tiferet-hod      | 26 Ayin              | unoccupied                                                                                                                                                                                  |
| 21 | צ Tzadi*  | simple | diagonal            | Aquarius (Deli)      | netzach-yesod    | 28 Tzadi             | unoccupied                                                                                                                                                                                  |
| 22 | ק Qof*    | simple | diagonal            | Pisces (Dagim)       | hod-yesod        | 30 Resh              | unoccupied                                                                                                                                                                                  |
  * letter derived by rule (paths[0].letter_rule), not read from a traditional letter-by-letter source

  occupied 10 / 22; unoccupied: 1, 3, 4, 5, 6, 7, 8, 13, 15, 20, 21, 22

OFF-PATH EDGES (Ari): 42 (15 in tracked documents, 27 in untracked documents)
  tracked feeds: 15
    input (keter) -> qcae (chesed)   docs/ARCHITECTURE.md:40
    input (keter) -> raadsr (gevurah)   docs/ARCHITECTURE.md:41
    input (keter) -> soir (netzach)   docs/ARCHITECTURE.md:42
    input (keter) -> anima_animus (yesod)   docs/ARCHITECTURE.md:43; docs/modules/anima-animus.md:24-31
    input (keter) -> intake (hod)   docs/ARCHITECTURE.md:27
    qcae (chesed) -> vis.sound (malkhut)   docs/OBJECTIVE.md:232-233
    pas (binah) -> vis.texture (malkhut)   docs/OBJECTIVE.md:267
    raadsr (gevurah) -> vis.texture (malkhut)   docs/OBJECTIVE.md:267
    jyotish (chokhmah) -> vis.base_colour (malkhut)   docs/OBJECTIVE.md:268
    jyotish (chokhmah) -> vis.colour_shift (malkhut)   docs/OBJECTIVE.md:269
    soir (netzach) -> vis.rhythm (malkhut)   docs/OBJECTIVE.md:270
    borderline (tiferet) -> vis.rhythm (malkhut)   docs/OBJECTIVE.md:270
    borderline (tiferet) -> vis.sound (malkhut)   docs/OBJECTIVE.md:271
    jyotish (chokhmah) -> writeup (malkhut)   docs/OBJECTIVE.md:289-291
    borderline (tiferet) -> writeup (malkhut)   docs/OBJECTIVE.md:289-291
  tracked writes: 0
  not station-to-station: {'internal (same station)': 9, "off-tree (Da'at is not one of the 22 channels; it sits on the Keter-Tiferet line)": 4, 'vessel read': 2, 'vessel write (own namespace)': 9, 'letter layer': 18}
  on a Kircher / GD path but off the Ari tree: soir->vis.rhythm, soir->profile, anima_animus->profile, soir->vis.motion

MALKHUT INLET CHECK: edges reading into Malkhut from anywhere but Yesod (Pardes 7:3; only channel 10 Tav)
  from keter (1):
    input -> vis.familiar: birth.date (Western fallback, proposed key)   modules/visualizer/maps/familiar.json rules 0, 5, 6; docs/visualizer/familiar.md §5.3  [untracked]
  from chokhmah (11):
    jyotish -> vis.base_colour: Mahadasha lord, Moon nakshatra, lagna   docs/OBJECTIVE.md:268
    jyotish -> vis.colour_shift: Antardasha, Pratyantardasha, Sade Sati phase   docs/OBJECTIVE.md:269
    jyotish -> writeup: current dasha and Sade Sati context   docs/OBJECTIVE.md:289-291
    jyotish -> vis.sky: 19 jyotish.* keys and engine JSON   docs/visualizer/skybox.md:25-37  [untracked]
    jyotish -> vis.metal: positions, dasha lords, Sade Sati, Dhaiya   docs/visualizer/metals.md:87-101  [untracked]
    jyotish -> vis.motion: jyotish.* inputs normalised 0-1   docs/visualizer/motion.md:44-86  [untracked]
    jyotish -> vis.form: 14 jyotish.* keys   modules/visualizer/maps/forms.json inputs; docs/visualizer/forms.md §4.1, Appendix B  [untracked]
    jyotish -> vis.familiar: 11 jyotish.* keys and engine ayanamsa (yoni, rashi, vahana)   modules/visualizer/maps/familiar.json inputs; docs/visualizer/familiar.md §4-6  [untracked]
    jyotish -> vis.style: jyotish.mahadasha (weather, god rays)   modules/visualizer/maps/style.json rule 33; docs/visualizer/style.md:240, :258  [untracked]
    jyotish -> vis.clarity: jyotish.positions.*, lagna, moon_sign (kalapurusha zone boos   docs/visualizer/clarity-and-scene.md §3.7.4 (:641-646); maps/clarity.json tables.body.kalapurusha  [untracked]
    jyotish -> insights: jyotish.* and engine extra (timing windows)   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
  from binah (4):
    pas -> vis.texture: PAS levels   docs/OBJECTIVE.md:267
    pas -> vis.motion: pas.* inputs normalised 0-1   docs/visualizer/motion.md:44-86  [untracked]
    pas -> vis.form: 10 pas.* keys   modules/visualizer/maps/forms.json inputs; docs/visualizer/forms.md §4.1, Appendix B  [untracked]
    pas -> insights: pas.* (29 single + cross rules)   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
  from chesed (4):
    qcae -> vis.sound: not specified   docs/OBJECTIVE.md:232-233
    qcae -> vis.motion: qcae.* inputs normalised 0-1   docs/visualizer/motion.md:44-86  [untracked]
    qcae -> vis.form: 6 qcae.* keys   modules/visualizer/maps/forms.json inputs; docs/visualizer/forms.md §4.1, Appendix B  [untracked]
    qcae -> insights: qcae.*   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
  from gevurah (4):
    raadsr -> vis.texture: sensory and 'structure' subscales (no 'structure' subscale e   docs/OBJECTIVE.md:267
    raadsr -> vis.motion: raadsr.* inputs normalised 0-1   docs/visualizer/motion.md:44-86  [untracked]
    raadsr -> vis.form: 5 raadsr.* keys   modules/visualizer/maps/forms.json inputs; docs/visualizer/forms.md §4.1, Appendix B  [untracked]
    raadsr -> insights: raadsr.*   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
  from tiferet (6):
    borderline -> vis.rhythm: borderline coordinate   docs/OBJECTIVE.md:270
    borderline -> vis.sound: borderline state vector   docs/OBJECTIVE.md:271
    borderline -> writeup: composite with its contributing weights   docs/OBJECTIVE.md:289-291
    borderline -> vis.motion: borderline.* inputs normalised 0-1   docs/visualizer/motion.md:44-86  [untracked]
    borderline -> vis.form: 21 borderline.* keys   modules/visualizer/maps/forms.json inputs; docs/visualizer/forms.md §4.1, Appendix B  [untracked]
    borderline -> insights: borderline.*   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
  from netzach (4):
    soir -> vis.rhythm: SOI-R facets   docs/OBJECTIVE.md:270
    soir -> vis.motion: soir.* inputs normalised 0-1   docs/visualizer/motion.md:44-86  [untracked]
    soir -> vis.form: 4 soir.* keys   modules/visualizer/maps/forms.json inputs; docs/visualizer/forms.md §4.1, Appendix B  [untracked]
    soir -> insights: soir.*   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
  from hod (2):
    journal -> insights: journal.word_count, entry_count, span_days   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
    intake -> insights: intake.* from the chat manifest   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
  from daat (2):
    fidelity -> vis.clarity: fidelity metric   docs/OBJECTIVE.md:272
    consistency -> insights: consistency.divergences   modules/insights/rules/*.json requires; docs/modules/insights.md §3, §11  [untracked]
  from letters (12):
    symbols -> vis.texture: stored values of active symbols   docs/OBJECTIVE.md:248, :274-276
    symbols -> vis.base_colour: stored values of active symbols   docs/OBJECTIVE.md:248, :274-276
    symbols -> vis.colour_shift: stored values of active symbols   docs/OBJECTIVE.md:248, :274-276
    symbols -> vis.rhythm: stored values of active symbols   docs/OBJECTIVE.md:248, :274-276
    symbols -> vis.sound: stored values of active symbols   docs/OBJECTIVE.md:248, :274-276
    symbols -> vis.clarity: stored values of active symbols   docs/OBJECTIVE.md:248, :274-276
    symbols -> writeup: definitions, sources, correspondences   docs/OBJECTIVE.md:248; docs/modules/symbols.md:73-74
    symbols -> vis.metal: symbol.active (nigredo, albedo, rubedo, viriditas, cauda_pav   docs/visualizer/metals.md:9-11, :101  [untracked]
    symbols -> vis.motion: lexicon symbol for ghost forms   docs/visualizer/motion.md:29-31  [untracked]
    symbols -> vis.form: symbol.active (candidate forms)   modules/visualizer/maps/forms.json inputs; docs/visualizer/forms.md §4.1, Appendix B  [untracked]
    symbols -> vis.familiar: symbol.active (lexicon beasts)   modules/visualizer/maps/familiar.json inputs; docs/visualizer/familiar.md §4-6  [untracked]
    symbols -> vis.style: symbol.active colour and texture words (palette, CLUT)   modules/visualizer/maps/style.json rules 7-8; docs/visualizer/style.md:421-423  [untracked]
  from vessels (1):
    profile -> writeup: each dimension's reading; changes since last snapshot   docs/OBJECTIVE.md:289-291
  as found: 51 edges read into Malkhut from outside Yesod (19 tracked, 32 untracked), from 11 stations; 7 edges enter from Yesod
  ruled design (ruling.design_edges): 0 edges into Malkhut from outside Yesod

STATIONS (as found -> ratified)
| sefirah           | pillar | world    | as found                                 | ratified                                                               |
|-------------------|--------|----------|------------------------------------------|------------------------------------------------------------------------|
| Keter             | middle | atzilut  | input (birth data, Wechsler scores, ques | subject.* input record: birth data, Wechsler scores, answer sheets, ch |
| Chokhmah          | right  | atzilut  | jyotish                                  | jyotish                                                                |
| Binah             | left   | beriah   | pas                                      | pas; pasf_kb (reference corpus of PAS)                                 |
| Chesed            | right  | yetzirah | qcae                                     | qcae                                                                   |
| Gevurah           | left   | yetzirah | raadsr                                   | raadsr                                                                 |
| Tiferet           | middle | yetzirah | borderline                               | borderline (composite); tiferet relay: forwards every upper namespace  |
| Netzach           | right  | yetzirah | soir                                     | soir                                                                   |
| Hod               | left   | yetzirah | intake                                   | intake (chat); journal (journal / blog intake); analysis_tool (text an |
| Yesod             | middle | yetzirah | anima_animus                             | anima_animus; yesod gather: the map layer every output reads (resoluti |
| Malkhut           | middle | assiah   | profile (Universal Profile)              | rendered soul-image (all scene namespaces); writeup; insights          |
| Da'at (uncounted) | middle | -        | analysis_tool; fidelity; pasf_kb         | consistency (cross-exam consistency check); fidelity metric (clarity m |

COUNCIL PLACEMENTS (ruling.placements)
| station  | occupant                               | kircher             | classical              | jungian            | ruling                                      | status                     |
|----------|----------------------------------------|---------------------|------------------------|--------------------|---------------------------------------------|----------------------------|
| keter    | subject.* input record                 | 0.85                | medium-high            | 0.7                | Keter                                       | agreed                     |
| chokhmah | jyotish                                | 0.9                 | high                   | 0.8                | Chokhmah                                    | agreed                     |
| binah    | pas, pasf_kb                           | 0.85                | high                   | 0.85               | Binah                                       | agreed                     |
| daat     | consistency, fidelity metric           | 0.65                | high                   | 0.65               | Da'at, on the Keter-Tiferet line            | contested; agreed          |
| chesed   | qcae                                   | 0.8                 | high                   | 0.7                | Chesed                                      | agreed                     |
| gevurah  | raadsr                                 | 0.7                 | high                   | 0.75               | Gevurah                                     | agreed                     |
| tiferet  | borderline (+ relay)                   | 0.75                | high                   | 0.75               | Tiferet                                     | agreed                     |
| netzach  | soir                                   | 0.75                | medium                 | 0.8                | Netzach                                     | contested; agreed          |
| hod      | intake, journal, text analysis         | 0.8                 | medium-high            | 0.75               | Hod                                         | contested; agreed          |
| yesod    | anima_animus (+ gather / map layer)    | 0.8                 | high                   | 0.8                | Yesod                                       | contested; agreed          |
| malkhut  | rendered soul-image, writeup, insights | 0.9 (insights 0.65) | high (insights medium) | 0.9 (insights 0.7) | Malkhut                                     | insights contested; agreed |
| vessels  | Universal Profile                      | 0.7                 | high                   | 0.7                | the vessels of every station; not a station | contested; agreed          |
| letters  | symbol lexicon                         | 0.75                | medium-high            | 0.65               | the letters on the paths                    | contested; agreed          |

FINDINGS (audit of 2026-12-10; notes where the ruling changes them)
| item                                                                        | verdict                            | ruling note                                                  |
|-----------------------------------------------------------------------------|------------------------------------|--------------------------------------------------------------|
| 1. Ten stations occupied                                                    | complies under a named arrangement |                                                              |
| 2. Double occupation                                                        | complies under a named arrangement |                                                              |
| 3. Da'at present and uncounted                                              | complies                           |                                                              |
| 4. Pillars carry vertical flow                                              | deviates                           |                                                              |
| 5. Supernal triad                                                           | deviates                           |                                                              |
| 6. Ethical triad                                                            | complies                           |                                                              |
| 7. Astral triad                                                             | deviates                           |                                                              |
| 8. Malkhut's three incoming paths                                           | deviates                           | Void on the ratified Ari tree: Malkhut has one incoming chan |
| 9. Tiferet as the centre                                                    | complies                           |                                                              |
| 10. Feeds off the paths                                                     | deviates                           |                                                              |
| 11. Four worlds against the pipeline                                        | deviates                           | Resolved by reading each world as a whole tree (Lurianic): t |
| 12. Ari tree as the arrangement                                             | complies under a named arrangement | Ratified (decision 1).                                       |
| 13. Seven planets and seven metals in the lexicon against the seven doubles | complies under a named arrangement | Ratified (decision 2); Short / Long and Gra columns now full |
| 14. Jyotish nine grahas against the seven doubles                           | complies under a named arrangement |                                                              |
| 15. Twelve signs against the twelve simples                                 | complies under a named arrangement |                                                              |
| 16. Elements against the three mothers                                      | deviates                           |                                                              |
| 17. Six visualizer channels against the six directions                      | complies under a named arrangement |                                                              |
| 18. Axis totals against 10, 22, 32                                          | deviates                           |                                                              |
| 19. Feeds declared in one document and missing in another                   | deviates                           |                                                              |
| 20. Symbol lexicon as the letter layer                                      | deviates                           |                                                              |

complies under a named arrangement: 7, complies: 3, deviates: 10
```
