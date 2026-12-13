# Fourth tree council: classical Lurianic seat

Council of 2026-12-13 on the balance of the tree and on Hod. The owner's words (`docs/VISION.md`,
twenty-first statement):

> continue & find something else to occupy hod if there are no journal entries.
>
> the tree must be balanced
>
> what sphere is doubled up on modules? hod cannot be empty
>
> Ask the questions and auto resolve open points in line with my sensibilities

Earlier words that bear on it: "those values need to go with the correct module to comply with the
sefira" (statement 16); Borderline stays at Tiferet (statement 17); "we should maintain the original
essence except where it necessitates contact with other data for transformations upon the descent"
(statement 19); "ensure compliance with that style of kabbalah and sefirot" (statement 20, item 3).

This seat is the seat of [`../council/classical-lurianic.md`](../council/classical-lurianic.md), and of
the Lurianic scholar in [`../tree-council-2/`](../tree-council-2/lurianic-scholar.md),
[`../architecture-council/`](../architecture-council/lurianic-scholar.md) and
[`../tree-council-3/`](../tree-council-3/lurianic-scholar.md). It holds to what it ruled there. This
paper is one seat's position. The ruling is for the chair.

**How the sources stand.** No text of the tradition was re-read in this session. Every citation
below was read by an earlier council, and is marked with where:

| Mark | Meaning |
|---|---|
| **confirmed (C1)** | read on Sefaria by the first council and listed in `council/resolution.md` §1 |
| **read (S1)** | read by this seat in the first council (`council/classical-lurianic.md`, "Source base"), not re-read by the resolution |
| **read (C2)** | read by this seat in the second tree council |
| **recall** | from knowledge, not read in any session of this project |

Where I reason beyond the rulings and these texts, I write "inference" and say what it rests on.
Files of the project were read as committed (`git show HEAD:<path>`); another workflow is changing
code under `modules/`, and its unfinished edits are not judged here.

---

## 0. The project's tree, stated first

This section reports the rulings and the files. Nothing in it is new.

### 0.1 What each sphere holds today

From `modules/structure/tree.json`, `ruling.namespace_stations` (checked):

| Sphere | Pillar | Triad | Holds (namespaces) |
|---|---|---|---|
| Keter | middle | supernal | `subject` (the givens: "About you", birth data) |
| Chokhmah | right | supernal | `jyotish`, `babylonian` |
| Binah | left | supernal | `pas` |
| Da'at (uncounted) | middle | | `consistency`, `clarity` |
| Chesed | right | ethical | `qcae` |
| Gevurah | left | ethical | `raadsr` |
| Tiferet | middle | ethical | `borderline` (and the relay, which is not a module) |
| Netzach | right | astral | `soir` |
| Hod | left | astral | `intake`, `journal` (and the planned text analysis) |
| Yesod | middle | astral | `anima_animus`, `aacs` (and the gather, which is not a module) |
| Malkhut | middle | | the outputs: `insights` and the scene namespaces, the write-up |

Pillars and triads are from `tree.json` `sefirot[]` and `tree-of-life.md` §1.1.

### 0.2 How the two second occupants got there

- **The ratified station table names one module at Chokhmah and one at Yesod.** "Chokhmah
  Jyotish ... Yesod Anima / Animus + gather" (`tree.json` `meta.ratified_decisions` 4, from
  `tree-council-2/resolution.md`, ruling 1). The ratified basis of Chokhmah reads "The first point,
  the seed fixed at birth ... All three members", and its `ratified.assigned` is `["jyotish"]`.
- **The Babylonian reading was put at Chokhmah by a build commit,** not by a tree council: commit
  `bbd5b2c` (2026-12-10), "Babylonian namespace at Chokhmah". The Babylonian council ruled colours,
  creatures, the date frame and confidence; it did not rule a station
  (`babylonian-council/resolution.md` §2).
- **The AACS was put at Yesod by the instrument council's change list:** "`tree.json` (`aacs` at
  Yesod)" (`instrument-council/resolution.md`, "Change list"). Its decision C calls it "a new module
  beside the TMF". No tree seat weighed the station.
- **The first audit's test of double occupation** found "No module shares a station"
  (`tree-of-life.md` §3.2), and the verdict was "complies under a named arrangement (Malkhut as one
  receiving stage)" (`council/resolution.md`, findings table, item 2). That arrangement covers
  Malkhut only. It was written before the two second occupants existed. No later council has re-run
  the test.

### 0.3 Hod in the rulings

- **What Hod is.** "Hod. Ratified: intake (chat), journal (journal / blog intake), analysis_tool
  (text analysis) ... Hoda'ah, articulated word (Sha'arei Orah 3-4; Kircher p. 306 'Deus eloquiorum').
  All three members" (`tree.json` `sefirot[hod].ratified`). This seat's basis in the first council:
  "This quality is also called Hod ... of the root *hoda'ah*"; the thanksgivings and *Modim* "are
  affixed in this place"; "the prophets draw prophecy from Netzach and Hod" (Sha'arei Orah 3-4
  §§28-30, 48, read S1). "Hod is a branch of Gevurah" (Pardes 8:24, read S1). Netzach and Hod are
  "the thighs" (Pardes 8:23, confirmed C1; read C2).
- **Its planet.** No ruling gives a planet to a sphere. The ruled planets sit on the seven double
  letters (`tree.json` `meta.ratified_decisions` 2). "Mercury" for Hod is the Golden Dawn table
  (`tree-of-life.md` §1.1, marked recall; `tree.json` `sefirot[hod].basis`, the as-found text). It
  is a correspondence, not a basis.
- **Its channels on the project's tree.** The brief named them Mem, Ayin, Peh and Resh. Those are the
  Golden Dawn letters (`tree-of-life.md` §4, rows 23, 26, 27, 30). On the ratified Ari tree, with the
  derived letters (`tree.json` `paths[]`, checked), Hod's four channels are:

  | n | Letter | Joins | Class | Short / Long attribution | Use today |
  |---|---|---|---|---|---|
  | 8 | Peh | Gevurah–Hod | double, vertical | Venus | none |
  | 20 | Ayin | Tiferet–Hod | simple, diagonal | Capricorn | none |
  | 3 | Mem | Netzach–Hod | mother, horizontal | water | none |
  | 22 | Qof | Hod–Yesod | simple, diagonal | Pisces | Hod's descent to the gather |

  Hod's route to Malkhut is Qof (22), then Tav (10) (`ruling.routes`: `"hod": [22]`).
- **Its essence.** "The written page is a given of the input world ... Hod's essence is the page's
  first readings: the counts" (`tree-council-3/resolution.md`, TC3-5, a named arrangement).
- **What Hod holds for most people.** The intake reads a chat export, and journal or blog writing,
  that the person uploads (`docs/modules/intake.md` §9). A person who uploads nothing gives Hod
  nothing. The brief says the in-app daily loop that would write journal entries is planned, not
  built; I did not check that claim.
- **What a person sees of an empty Hod.** In the figure, the left leg zone is Hod's, and its only
  owner is `journal` ("left_leg ... sefirah hod ... owners {journal: 1.0}",
  `modules/visualizer/maps/clarity.json`, `tables.body`). With no journal, that zone's fidelity is 0.

### 0.4 The verdict words

As the third council adopted them (`tree-council-3/resolution.md` §0.5): **complies** (fits the
ratified tree as it stands); **complies under a named arrangement** (fits only if a named reading is
ratified); **deviates** (does not fit, and the evidence says what is missing).

---

## 1. What "balanced" means for this tree

### 1.1 From the project's rulings

1. **Three lines.** "Right (mercy: Chokhmah, Chesed, Netzach); left (severity: Binah, Gevurah,
   Hod); middle (balance: Keter, [Da'at], Tiferet, Yesod, Malkhut)" (`tree-of-life.md` §1.1). The
   station plan is "yosher, the form of Adam in three lines" (`tree.json` `ruling.descent`;
   `council/resolution.md` §4.3).
2. **The pillars by content.** The first audit found that the content fits the pillars: the right
   expands outward, the left gives form, the middle integrates (`tree-of-life.md` §3.2, "Pillars").
3. **Three triads and Malkhut.** Supernal, ethical, astral (`tree-of-life.md` §1.1). Each triad has
   one sphere on each line.
4. **Ten occupied.** "Ten stations occupied: complies under a named arrangement" (the givens counted
   as Keter; `tree-council-3/resolution.md` C15). No ruling allows a counted sphere to stand empty.
5. **One namespace per instrument.** The profile is "one namespace per station, never merged"
   (`council/resolution.md` §2.1). Two modules at one sphere are two vessels side by side. No
   ruling forbids that, and none has ratified it for Chokhmah or Yesod (§0.2 above).

### 1.2 From the tradition, as this seat read it

- **The lines are what makes the vessels hold.** The kings broke because "they were not clothed one
  within another ... nor divided into lines, all the mercies to the right line, all the gevurot to
  the left, and the deciders in the middle, but each one was divided by itself" (EC 9:8, confirmed
  C1). The Zohar gives the same reason in one word: "before there was a balance (*matkela*) ... the
  first kings died" (Sifra di-Tzniuta 2:3, confirmed C1).
- **Each level is a pair with a decider.** The mothers are "the palm of guilt and the palm of
  innocence, and the tongue of edict decides between them" (SY 3:1, confirmed C1). On this tree the
  three mothers lie on the three horizontals, the only lines that join right to left: Shin
  (Chokhmah–Binah), Alef (Chesed–Gevurah), Mem (Netzach–Hod) (`council/resolution.md` §3; applying
  the verse to the lines is the first council's inference).
- **Netzach and Hod are one king.** Among the seven kings, Netzach and Hod go out as one (EC 8:4,
  read S1; the resolution confirms the list of seven kings). They are "the thighs" (Pardes 8:23).
- **The form of Adam is whole.** Yosher is "three lines in the form of the supernal Adam ... 248
  limbs ... the image of God" (EC 1:2 seg. 6, confirmed C1).
- **A vessel is given its measure.** The line gives "influence according to their need only" (EC 1:2
  seg. 5, confirmed C1). "The vessel gives division, boundary and measure to the lights" (EC 4:3,
  confirmed C1).

### 1.3 What follows (inference, from 1.1 and 1.2)

- **Balance is right against left at each level, with the middle deciding.** It is not an equal
  count down the whole tree. The middle line is the line of the deciders, and it gathers ("Yesod
  receives them all and bestows into Malkhut", Pardes 8:26, confirmed C1). A second occupant on the
  middle line does not tip right against left.
- **A counted sphere with nothing in it breaks the balance.** The texts give Hod its own quality and
  its own place. The only sphere the texts read here describe as having "nothing of her own" is
  Malkhut (EC 8:4, confirmed C1). An empty Hod leaves half of one king without light and one limb of
  the yosher form dark. For most people today, Mem joins a lit Netzach to a dark Hod.
- **Two modules at one side sphere is a weight on that side,** not a breaking of the vessel. Each
  module keeps its own namespace, so no vessel holds light beyond its measure. But when the side
  sphere is doubled and its partner across the horizontal is not, the pair is out of balance.
- **The tradition does not count instruments.** What it asks is that each sphere hold what is of
  its own kind, and each line its own kind. A count is a fair measure of balance for this tree only
  together with the test of kind. I use both below.

**The tree today, by those tests:**

| Level (mother) | Right | Left | Balanced? |
|---|---|---|---|
| Supernal (Shin) | Chokhmah: 2 modules | Binah: 1 | no: right doubled |
| Ethical (Alef) | Chesed: 1 | Gevurah: 1 | yes |
| Astral (Mem) | Netzach: 1 | Hod: 0 for a person who uploads nothing | no: left empty |
| Middle line | Keter givens, Borderline, Yesod: 2 modules | | the deciders; a doubled Yesod tips no side |

By pillar: right 4 modules, left 2 modules plus the optional intake and journal.

---

## 2. Which spheres hold two modules

**Chokhmah and Yesod.** Chokhmah holds `jyotish` and `babylonian`. Yesod holds `anima_animus` and
`aacs` (`tree.json` `ruling.namespace_stations`, checked).

Three other spheres hold more than one namespace, but not two modules:

- **Hod** holds `intake` and `journal`. They are two kinds of upload read by one intake, ruled
  together as one "language station" (`tree.json` `sefirot[hod].proposed.basis`). For a person who
  uploads nothing they hold nothing.
- **Da'at** holds `consistency` and `clarity`: the screen and its output. It is uncounted.
- **Malkhut** holds every output: ruled "one receiving stage" (`council/resolution.md`, findings
  item 2).

Inside modules there are several exams, but each belongs to one module: PAS has `pasq`, `pasqb` and
`pas_wechsler`; Borderline has `paibor` and `borderline_pas`; Anima / Animus has `anima_animus` and
`type_modes` (`modules/exams/defs/*.json`, field `module`, checked). These are not doubled modules.

---

## 3. Every candidate for Hod

Each candidate is tested against: what Hod is (§0.3); whether the data is of Hod's kind; whether the
sphere it leaves stays whole; the pillars and triads after; whether intake and journal stay beside
it; whether anything would then flow up or sideways; and the owner's statements.

### (a) The Babylonian reading moves from Chokhmah to Hod

**Verdict: complies under a named arrangement.** The arrangement: *Chokhmah holds the point of
birth: the Jyotish chart, which needs the birth instant and place. Hod holds the Babylonian reading:
the sky of the birth day read by sign and by omen, with no ascendant. Its essence stays the sky's
first readings (TC3-4). The birth date reaches Hod as the other inputs below Keter do (decision 4).*

**For it.**

1. **It is the only move that balances both faults at once.** Chokhmah goes from 2 to 1, Hod from
   0 to 1. Every horizontal pair is then 1 against 1 (table in §4). Right and left hold 3 modules
   each.
2. **It is guaranteed.** "The Babylonian engine runs on every birth, with or without the time and
   place" (`docs/modules/jyotish.md`, line 13). Every person who gives a birth date then has Hod
   lit, with or without a journal. This answers "find something else to occupy hod if there are no
   journal entries" in the owner's own terms.
3. **Chokhmah's ratified basis is a point.** Chokhmah is "the first point, the seed fixed at birth"
   (`tree.json` `sefirot[chokhmah].ratified.basis`; Zohar, Bereshit 1:2, confirmed C1: "a concealed
   supernal point shone ... it is called Beginning"). The Jyotish chart turns on a point: the lagna,
   the rising degree at the birth instant and place. The Babylonian horoscopes "have no ascendant and
   no houses" (`docs/modules/babylonian.md`, citing Rochberg 1998, pp. 2, 50). At the date level the
   Babylonian reading covers a window of up to 50 hours, not an instant (same file, "Inputs").
   *Inference:* the Babylonian reading is not a reading of the point, so it was never Chokhmah's in
   the sense of the ratified basis.
4. **Its matter is articulated signs, which is Hod's kind.** The Babylonian module gives its reading
   as omen lines: "If a child is born when planet X has come forth" (TCL 6 14), "born in the region
   of sign X" (LBAT 1593), and a prediction for each body's place (MLC 2190) (`docs/modules/
   babylonian.md`; the insights rules `BAB-OMEN-*`, `docs/modules/insights.md`). Hod is
   "articulated word" (ratified basis). Sha'arei Orah places the drawing of prophecy in Netzach and
   Hod (gates 3-4 §48, read S1). *Inference:* reading signs into words is of the Netzach-Hod level,
   and of its left side. *Recall, not a basis:* Babylonian scholars spoke of the stars as a heavenly
   writing (the title of F. Rochberg's book *The Heavenly Writing*, 2004).
5. **Its model is a warning, which is the left line's kind.** The yardstick of the Babylonian work
   is "the Chaldeans' warning to Alexander" (`babylonian-council/resolution.md`, opening). Hod is a
   branch of Gevurah (Pardes 8:24, read S1); "Judgement is Gevurah" (Tikkunei Zohar 17b, confirmed
   C1). *Inference:* a reading made to warn belongs on the line of judgement.
6. **Chokhmah is left whole.** Jyotish keeps its whole namespace, its feed from Keter on He and its
   two feeds into Borderline on Chet. The ratified table for Chokhmah ("Chokhmah Jyotish") is then
   exact again.
7. **Nothing rises or crosses.** The Babylonian reading feeds no other module. Its engine imports
   only its own code (`modules/babylonian/engine.py`, imports checked). The Borderline coordinate does
   not read it: the owner's seventeenth statement lists the coordinate's inputs as "its own readings
   plus PAS, QCAE, RAADS-R and Jyotish". The two charts meet only at the gather: "BOTH CHARTS:
   jyotish.* and babylonian.* are both gathered when both are stored ... where only one can be shown
   the output takes the one with the higher fidelity" (`tree.json` `ruling.gather_contract`). That
   meeting is at Yesod and in Malkhut, below both Chokhmah and Hod. It stays where it is.
8. **No polar line changes.** None of the 21 lines draws on Chokhmah or Hod (`docs/design/
   polar-spec.json`, `axes[].spheres`, checked; also `tree-council-3/resolution.md`, "What was
   read").
9. **Intake and journal stay beside it** at Hod, with their essence (TC3-5) unchanged.

**Against it.**

1. **Hod's ratified basis is the person's own words.** This seat ruled Hod for "the subject's own
   words, both confession and exchange" (`council/classical-lurianic.md` §1). Omen lines are the
   tradition's words about the person, not the person's words. The fit of kind (points 4 and 5
   above) is an inference, and weaker than the intake's fit.
2. **Both charts read the same birth.** The owner's ruling D7 makes them complements. The Da'at
   measure treats them as one: "The birth-chart (Chokhmah) weight ... multiplies 1 - (1 - f_j)(1 -
   f_b)" (`clarity.json` `tables.shared_weight`). After the move, one birth is read at two spheres.
   *Answer:* complementing is a matter of measure (Da'at) and of what is shown (Malkhut), and both
   stay as they are. Only the word "(Chokhmah)" in that table's basis would be wrong.
3. **A feed leaves the paths.** Today the birth date reaches the Babylonian engine on He (11), a
   ruled channel: "input -> babylonian: birth date ..." (`tree.json` `paths[11].feed`). Keter has no
   channel to Hod. After the move the birth date reaches Hod off the paths, like the answer sheets of
   QCAE, RAADS-R, SOI-R, Anima / Animus and the intake, until decision 4 is taken. Under option A it
   would be labelled down Bet (4) and then Ayin (20), both downward. He keeps its Jyotish feed, so
   the count of channels with a feed (8 of 22) does not change.
4. **For a person who gives only a birth date, Chokhmah becomes empty.** Jyotish needs the time and
   place (`docs/modules/jyotish.md`, "Inputs"). Today such a person has Chokhmah lit by the
   Babylonian reading and Hod dark. After the move, Hod is lit and Chokhmah is dark. *Inference:* a
   dark Chokhmah is the true picture for a person whose birth instant is not known, because Chokhmah
   is the point. The person can light it by adding time and place, as the Babylonian insights
   already invite ("birth time (and place) to add Jyotish", `docs/modules/insights.md`, rules table).
   The owner's words name Hod; they do not speak of this case. It is listed for the owner in §5.
5. **Hod would hold two kinds:** a sky reading beside the person's writing. For a person who
   uploads nothing, Hod holds the Babylonian reading only.

**The sphere it leaves:** whole. **Pillars after:** right 3, left 3 plus the optional intake and
journal. **Triads after:** every triad has one module on its right and one on its left.

### (b) The AACS moves from Yesod to Hod

**Verdict: deviates.**

**For it.** The AACS is always asked ("both are always asked", `instrument-council/resolution.md`,
decision C), so Hod would be lit for every person who takes it. Yesod keeps Anima / Animus and stays
whole. The AACS is a direct self-statement (the owner's thirteenth statement: "AACS is direct"), and
*hoda'ah* also means an admission. *Inference:* that last point is weak, since every questionnaire
is a self-statement.

**Against it.**

1. **Its matter is Yesod's.** Every AACS item asks for "a place on the masculine–feminine line"
   (`instrument-council/vision.md`, item 9). Yesod is the *shoshvin* "that binds and unites groom and
   bride ... the *ammah* that unites male with female" (Pardes 8:23, confirmed C1). The ratified basis
   of Yesod names exactly that union. Hod's basis (articulated word) does not touch it.
2. **It does not balance the tree.** Chokhmah stays doubled. The right pillar keeps 4 modules
   against 3 on the left. The supernal pair stays 2 against 1.
3. **It splits a one-sphere line.** AACS items 2 to 6 are on the MF line, which is "worked out where
   read, from Yesod answers only" (`polar-spec.json`, MF; `keying_guidance.aacs`). At Hod, MF would
   draw on Hod and Yesod. It would become a cross-sphere line, open only if the owner allows the
   gather to pool (`tree-council-3/resolution.md`, choice 1). It would also be the first polar line
   to draw on Hod.
4. **The person meets it at Yesod.** "Its `aacs.*` reading at Yesod opens from the clickable anima /
   animus on the soul, beside the TMF polarity" (`instrument-council/vision.md`, item 8).

### (c) An instrument now inside another module becomes Hod's

**Verdict: deviates, for each one weighed.** Each takes a part from a whole module, against "we
should maintain the original essence" (statement 19).

| Instrument (module, sphere) | The case for Hod | What it takes from its sphere |
|---|---|---|
| `type_modes`, the Jungian eight-mode set (Anima / Animus, Yesod; status `draft`) | A separate exam with its own 24 items. Some traditions set the intellect at Hod (recall; not this seat's tradition). | The type read: the least-deployed mode "carries the anima/animus" (`docs/modules/anima-animus.md`, Beebe). Yesod would lose `anima_animus.type.*`, which the figure's carrier reads. Its items sit on cross-sphere lines such as OPEN (`polar-spec.json`), which would gain Hod. As a draft it is not asked, so it would not fill Hod. |
| The RAADS-R language subscale (Gevurah) | Hod is a branch of Gevurah (Pardes 8:24, read S1), and Peh joins them. The architecture council proposed a Peh feed `intake.text.language <-> raadsr.language`. | The RAADS-R total and its fixed cut points, which are the reason RAADS-R sits at Gevurah ("RAADS-R holds the fixed cut points", `council/classical-lurianic.md` §1). A total without the language items is not the published instrument. |
| `paibor`, the PAI-BOR (Borderline, Tiferet) | none of Hod's kind | Borderline's own questions. The owner kept Borderline at Tiferet with "its own questions give pure readings that nothing else touches" (statement 17). |
| `pas_wechsler`, `pasq`, `pasqb` (PAS, Binah) | Some Wechsler subtests are verbal (recall). | PAS is built from these; Binah would be left without its reading. The Wechsler scores are also a Keter given on Vav (12). |

### (d) The person's written explanations of conflicting answers are taken in at Hod

**Verdict: complies under a named arrangement,** but it does not answer the owner's need, so I do not
recommend it now. The arrangement: *an explanation is a page of the person's own writing, like a
journal entry. It is stored in Hod's vessel, Hod's counts read it, and Da'at's divergence record
keeps a pointer to it for its measure.*

**For it.** It is the person's own words, given in answer to a question: *hoda'ah* in both senses,
acknowledgement and admission. The first council lists "retakes, divergence explanations, journal"
together as the returning light that sharpens the measure (`council/resolution.md` §4.2, §4.3).
Da'at may read Hod's vessel for measure as rising light (TC3-3), so nothing new would rise as a
value. Statement 16 ("those values need to go with the correct module to comply with the sefira")
points this way.

**Against it.**

1. **It is not guaranteed.** An explanation is asked only when a divergence is flagged, and stored
   only if the person writes one (`docs/modules/consistency.md`: "stores the subject's explanation
   with the divergence"; `consistency.unexplained` counts those without one). A person whose answers
   do not conflict, or who leaves the prompt blank, still gives Hod nothing.
2. **Today it is filed where its reader is.** TC3-1 files each answer "under the sphere whose
   readings use it". The reader of an explanation today is Da'at's measure (`clarity.json`
   `tables.consistency.explained_factor`). Hod has no reading that uses it until the text analysis
   exists.

### (e) Hod keeps only intake and journal, and something guarantees they are never empty

**Verdict: complies with the tree, and does not meet statement 21.** The owner asked for "something
else to occupy hod if there are no journal entries". A guarantee would mean asking every person to
write or upload something before they can go on. That would be a new requirement on the person,
which the owner has not given. It is not mine to add. It also leaves Chokhmah doubled.

### (f) Other candidates

1. **Jyotish moves to Hod and the Babylonian reading stays at Chokhmah.** *Deviates.* Jyotish is
   the point (lagna). It feeds Borderline (`jyotish.dasha`, `.sade_sati` on Chet, `paths[14].feed`),
   and the coordinate reads it (statement 17). From Hod, that feed would rise on Ayin, from Hod up to
   Tiferet. The rising feeds were removed by the owner (statement 17).
2. **Split the Babylonian reading: positions stay at Chokhmah, the omens go to Hod.** *Deviates.*
   The omens are a reading of the positions. A reading is worked out on its home sphere's first
   channel down (TC3-2). Chokhmah has no channel to Hod. The route Chet then Ayin, through Tiferet,
   runs downward, but Hod's vessel would then store nothing of its own: it would only pass on a
   Chokhmah reading. Hod would still be empty as a vessel.
3. **A stand-in in the picture.** The figure already lets the Babylonian fidelity stand in for the
   Jyotish row (`clarity.json` `body.row_stand_in`; `resolver/fidelity.py`, line 380). A like
   stand-in could light the left leg when there is no journal. *Deviates.* It lights a zone with no
   vessel behind it. Every value reaches an output through the gather from a vessel
   (`council/resolution.md` §4.4). Hod would still hold nothing.
4. **The Babylonian reading sits at Chokhmah when Jyotish is absent, and at Hod when Jyotish is
   present.** *Deviates.* A namespace has one station ("REFUSE: a namespace with no station ... is a
   load error", `ruling.gather_contract`). A vessel that moves with the data has no fixed place in
   the form.
5. **SOI-R moves from Netzach to Hod.** *Deviates.* It empties Netzach, and SOI-R is appetite on the
   right line (ratified basis; Pardes 8:24, read S1).

### Summary of verdicts

| Candidate | Verdict | Fills Hod for every person? | Balances right against left? |
|---|---|---|---|
| (a) Babylonian to Hod | complies under a named arrangement | yes, with a birth date | yes |
| (b) AACS to Hod | deviates | yes, if taken | no |
| (c) type modes, RAADS-R language, PAI-BOR, PAS parts | deviates | some | no |
| (d) explanations at Hod | complies under a named arrangement | no | no |
| (e) guarantee intake and journal | complies with the tree; misses statement 21 | only by a new requirement | no |
| (f1) Jyotish to Hod | deviates | yes, with full birth data | yes, by count |
| (f2) split the Babylonian reading | deviates | no (stores nothing) | no |
| (f3) stand-in in the picture | deviates | no (picture only) | no |
| (f4) a moving station | deviates | | |
| (f5) SOI-R to Hod | deviates | yes | no (Netzach empty) |

---

## 4. Recommendation: one arrangement of the whole tree

**Move the Babylonian reading from Chokhmah to Hod, under the arrangement named in (a). Leave every
other module where it is.**

| Sphere | Pillar | Occupants after |
|---|---|---|
| Keter | middle | the subject's givens: "About you", birth data |
| Chokhmah | right | Jyotish |
| Binah | left | PAS |
| Da'at (uncounted) | middle | the consistency check, the fidelity metric |
| Chesed | right | QCAE |
| Gevurah | left | RAADS-R |
| Tiferet | middle | Borderline; the relay |
| Netzach | right | SOI-R |
| Hod | left | **the Babylonian reading**; intake (chat) and journal when the person uploads them; the planned text analysis |
| Yesod | middle | Anima / Animus, AACS; the gather |
| Malkhut | middle | the scene, the write-up, the insights |

| Level (mother) | Right | Left |
|---|---|---|
| Supernal (Shin) | Jyotish | PAS |
| Ethical (Alef) | QCAE | RAADS-R |
| Astral (Mem) | SOI-R | Babylonian (+ intake, journal) |

**What remains doubled, and whether that is acceptable.**

- **Yesod stays doubled (Anima / Animus and AACS). Acceptable.** Yesod is on the middle line, the
  line of "the deciders" (EC 9:8), so it tips neither side. Yesod is the sphere that "receives them
  all" (Pardes 8:26). Both modules measure the one matter Yesod's ratified basis names: the union of
  male and female (Pardes 8:23). The owner wants them kept as two readings ("they expose different
  surfaces", statement 13). Moving either would split the MF line, or empty Yesod of its partner
  image.
- **Hod holds the Babylonian reading and, when given, the intake and journal. Acceptable.** For a
  person who uploads nothing, Hod holds one module. Where there is writing, it sits beside the reading
  in its own namespaces, as now.
- **Da'at and Malkhut hold several namespaces,** as already ruled (§2).

**Confidence:** medium. The balance case is strong. The case of kind for the Babylonian reading at
Hod is an inference (§3a, points 3 to 5). This seat holds it because statement 21 asks for both
balance and a Hod that is never empty, and (a) is the only candidate that gives both without breaking
a module. The arrangement needs the owner's ratification, like every named arrangement.

---

## 5. What the move changes on the tree

Listed for the chair and the systems seat. Nothing here is changed by this paper.

**Station and route.**

- `tree.json` `ruling.namespace_stations`: `"babylonian": "hod"`.
- `sefirot[chokhmah].assigned` loses the `babylonian.*` entries; `sefirot[hod].assigned` gains them.
  `ruling.placements`: the Hod occupant gains "babylonian". The ratified station table
  (`meta.ratified_decisions` 4) and its copies (`tree-of-life.md` "Ratified decisions",
  `tree-council-3/resolution.md` §0.2, `docs/ARCHITECTURE.md` "The tree ruling",
  `docs/modules/babylonian.md`) would name it at Hod once the owner ratifies.
- **Route to Malkhut:** from Chet (14), Resh (9), Tav (10) to Qof (22), Tav (10). The station
  routes in `ruling.routes` do not change (`"hod": [22]`).
- **First channel down** (TC3-2): the Babylonian readings are worked out on Qof instead of Chet.
  The registry's label "the channel the reading leaves by" changes for each Babylonian reading.
- **Letters and planets on the route:** Chet (Cancer) and Resh (Mercury) drop off; Qof (Pisces)
  comes on; Tav (Moon) stays (`paths[]`, Short / Long). Any symbol binding that reads a
  `babylonian.*` key travels Qof, then Tav ("LETTERS", `ruling.gather_contract`).
- **The relay and the gather:** `babylonian.*` leaves the relay at Tiferet and is added by the gather
  with the other lower stations (`modules/descent/gather.py`, `LOWER = ("netzach", "hod", "yesod")`).
  The test fixture `modules/descent/tests/fixtures/gathered_routes.json` records Babylonian routes and
  would change. "BOTH CHARTS" stays as written.

**Feeds and design edges.**

- `ruling.design_edges`: `babylonian -> tiferet.relay`, path 14, becomes `babylonian ->
  yesod.gather`, path 22.
- `paths[11].feed`: "input -> babylonian" leaves He and joins the inputs below Keter that have no
  channel (decision 4: off the paths under option B; labelled Bet then Ayin under option A). `audit.py`
  would list it among the off-path edges.
- `paths[14].proposed_feed` ("DESCENT: jyotish.* and babylonian.* ...") names Jyotish only;
  `paths[22].proposed_feed` adds `babylonian.*` to Hod's descent.
- No other feed changes. The Babylonian reading feeds no module, and none of the 21 polar lines
  draws on it.

**Measure (Da'at).**

- `clarity.json` `tables.shared_weight` can stay as it is: it is Da'at's measure, and both charts
  still read one birth. Its basis should drop "(Chokhmah)". With it kept, no fidelity number changes.

**What a person would see differently.**

- **The left leg** (Hod's zone) is lit by the Babylonian fidelity for every person with a birth
  date, with or without a journal. This needs a `babylonian` row in `clarity.json` `tables.body`
  owning a share of `left_leg` beside `journal`. The size of that share is the design seat's to set.
  Hod's shares in the face and feet stay Hod's, as the owner decided ("Netzach and Hod maintain their
  share", `meta.ratified_decisions` 7). Only which rows fill them changes.
- **The right side of the head** (Chokhmah's zone) is lit by Jyotish only. Today the Babylonian
  fidelity stands in for the Jyotish row (`body.row_stand_in`); that stand-in would go. A person who
  gave only a birth date would see that zone dark until they add time and place.
- **The explain view, the write-up's attributions and the insights' inputs** name station Hod and
  route Qof for Babylonian values (`ruling.provenance_fields`: namespace, station, route).
- **Unchanged:** the sky, the armillary, the Babylonian familiar, the Babylonian insights and the
  write-up's Babylonian text. They read the same keys through the same gather. I did not check
  whether the write-up orders its sections by station; if it does, the Babylonian section would move.

---

## 6. Where I am unsure, and what would settle it

1. **The case of kind for (a).** It rests on inferences: the omen lines as articulated signs, the
   warning as the left line's work, and the point as Chokhmah's mark. A reading of a classical text
   that sets divination by signs at Netzach and Hod would settle it. I know of none that I have read.
2. **Sha'arei Orah 3-4 and Pardes 8:24 (on Hod)** were read by this seat in the first council and
   were not re-read by its resolution. A re-read would raise them to confirmed.
3. **EC 8:4, Netzach and Hod as one king,** is from this seat's first-council reading. The
   resolution confirmed the list of seven kings but did not quote that detail.
4. **The date-only case.** Whether the owner accepts a dark Chokhmah for a person who gives no birth
   time is the owner's intent, not a matter of the tree. If not, no candidate weighed here fills both
   Chokhmah and Hod from a birth date alone.
5. **The journal loop.** The brief says it is planned, not built. I did not check. When it exists,
   Hod gains the person's own words for every person who writes, beside the Babylonian reading.

---

## 7. Summary for the owner

| Question | Answer |
|---|---|
| What does "balanced" mean here? | Right against left at each level (Chokhmah–Binah, Chesed–Gevurah, Netzach–Hod), the middle line deciding, and no counted sphere empty (EC 9:8; SY 3:1; Sifra di-Tzniuta 2:3). |
| Which spheres hold two modules? | **Chokhmah** (Jyotish, Babylonian) and **Yesod** (Anima / Animus, AACS). Neither second occupant was placed by a tree council. |
| (a) Babylonian to Hod | **complies under a named arrangement**: Chokhmah keeps the point of birth (Jyotish); Hod reads the birth day's sky in signs and omens. |
| (b) AACS to Hod | **deviates**: its matter is Yesod's union of male and female; it leaves the right pillar heavier; it splits the MF line. |
| (c) an instrument inside a module | **deviates**: each takes a part from a whole module. |
| (d) explanations at Hod | **complies under a named arrangement**, but it is not guaranteed; not recommended now. |
| (e) guarantee intake and journal | **complies with the tree; does not meet your statement 21**. |
| (f) Jyotish to Hod, split readings, a picture stand-in, a moving station, SOI-R to Hod | **deviate**. |
| Recommendation | Move the Babylonian reading to Hod. Then each level is one against one, each pillar holds three modules, and Hod is lit for every person who gives a birth date. Yesod stays doubled, which is acceptable on the middle line. |
| The cost | The birth date reaches Hod off the paths until decision 4 is taken. A person who gives only a birth date sees Chokhmah dark instead of Hod. |
