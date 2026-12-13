# Position of the Kircher-Hermetic seat

Fourth Tree of Life council, 2026-12-13. The matter is the owner's twenty-first statement
(`docs/VISION.md`):

> continue & find something else to occupy hod if there are no journal entries.
>
> the tree must be balanced
>
> what sphere is doubled up on modules? hod cannot be empty
>
> Ask the questions and auto resolve open points in line with my sensibilities

Earlier words that bear on it: "those values need to go with the correct module to comply with the
sefira" (sixteenth statement); Borderline stays at Tiferet (seventeenth); "we should maintain the
original essence except where it necessitates contact with other data for transformations upon the
descent" (nineteenth); "ensure compliance with that style of kabbalah and sefirot" (twentieth, item 3).

This seat holds to what it ruled at the first council
([`../council/kircher-hermetic.md`](../council/kircher-hermetic.md)): Hod is the language station
under Kircher's seal "Deus eloquiorum"; each sefira is read by its heaven, its planet and its angel;
the profile is the vessels, one glass per station. One thing has changed since that paper. Kircher's
tree was replaced by the Ari tree ("The tree is the Lurianic (Ari) tree. Kircher's tree, chosen first,
has been replaced", `tree-of-life.md`, "Ratified decisions" 1). So this seat no longer argues from
Kircher's lines. It argues from what each sefira *is* in Kircher and the Hermetic tables (heaven,
planet, angel, faculty), on the ratified Ari lines. My ground is the planetary and angelic
correspondences, the celestial spheres, and which body of knowledge belongs under which sefira.

The data was read from the committed tree (`git show HEAD:...`), not the working tree, where another
workflow is editing code.

---

## Texts and access

**Read at the first council** means read by this seat then (OCR of the archive.org scans) and cited
from that paper, not re-read in this session. **Recall** means from knowledge, not opened in this
session. Nothing is cited as read in this session from a text of the tradition.

| Work | Place | Used for | Access |
|---|---|---|---|
| Kircher, *Oedipus Aegyptiacus* II.i, Cl. IV | cap. VIII, pp. 292-295 (Hod: Elohim Tzevaot, Michael, Mercury, "disciplina Domini", origin of animals; faculty "appetite toward lower things, through action"; Chokhmah: "stellarum fixarum globus", the sphere of the fixed stars); cap. III p. 217 (Ratziel and the zodiac); cap. IX p. 300 (a cut branch denies influx to the next lower); pp. 303-304 (one light through ten coloured glasses); p. 306 (the seal "Deus eloquiorum") | what Hod and Chokhmah are | read at the first council |
| Mathers, *The Kabbalah Unveiled* (1887), Introduction | §§41, 56 (worlds made first "could not subsist, as the equilibrium of balance was not yet perfect") | what balance means | read at the first council |
| Pardes Rimonim 8:23 | "the thighs, which are Netzach and Hod"; Yesod the *shoshvin* | Hod's pair and Yesod's union | confirmed by the first and second councils |
| Pardes Rimonim 7:3 | Malkhut receives only through Yesod | no line from Hod to Malkhut | confirmed by the first council |
| Ptolemy, *Tetrabiblos* I.6 | the Moon and Venus feminine; the Sun, Saturn, Jupiter and Mars masculine; Mercury common to both | Mercury and gender | recall |
| *Brihat Parashara Hora Shastra*, ch. 3 | Mercury (with Saturn) neither male nor female | Mercury and gender in Jyotish | recall |
| Ovid, *Metamorphoses* IV | Hermaphroditus, son of Mercury and Venus, joined with Salmacis into one body of both sexes | Mercury and the joined sexes | recall |
| Jung, "The Spirit Mercurius", *Collected Works* 13 | Mercurius as the double, hermaphroditic figure of alchemy | the same | recall |
| Rochberg, *Babylonian Horoscopes* (1998), pp. 9-10 | Mercury is the star of Nabû | the Babylonian gods of the planets | via `modules/babylonian/data/gods.json` (status "sourced") |
| Rochberg, *The Heavenly Writing* (Cambridge 2004) | the book's title: the sky read as writing | the case for the Babylonian reading at Hod | recall (title only) |

---

## 0. The project's tree, stated first

This section quotes the project's rulings and data. Nothing in it is new.

- **Arrangement.** The Ari tree, 22 lines after Pardes 7:1; "No line from Netzach or Hod to Malkhut"
  (Pardes 7:3). Mothers on the 3 horizontals, doubles on the 7 verticals, simples on the 12 diagonals;
  the letter on each line is derived and flagged `letter_derived` (`tree-council-2/resolution.md`,
  ruling 2). The doubles take the Short / Long planets: "Bet Saturn, Gimel Jupiter, Dalet Mars, Kaf
  Sun, Peh Venus, Resh Mercury, Tav Moon" (`council/resolution.md` §0, decision 2).
- **Hod's four lines on this tree** (`tree.json` `paths`):

  | n | Letter | Class and attribution | Joins | Use today |
  |---|---|---|---|---|
  | 8 | Peh | double, Venus | Gevurah–Hod (Hod receives from Gevurah) | none |
  | 20 | Ayin | simple, Capricorn | Tiferet–Hod (Hod receives from Tiferet) | none; proposed label for inputs (decision 4) |
  | 3 | Mem | mother, water | Netzach–Hod (horizontal) | none |
  | 22 | Qof | simple, Pisces | Hod–Yesod (Hod gives to Yesod) | descent of `intake.*`, `journal.*` |

  **A correction to the task text.** The task lists Hod's lines as "Mem from Gevurah, Ayin from Tiferet,
  Peh with Netzach, Resh to Yesod". Those are the letters of Kircher's and the Golden Dawn's tree (this
  seat's first paper, §5, canals 13, 16, 17 and 20). On the ratified Ari tree only Ayin is the same. The
  others are Peh from Gevurah, Mem with Netzach and Qof to Yesod, as in the table. This paper uses the
  Ari letters.
- **Routes.** Keter and Da'at: Bet, then Resh. Chokhmah: Chet, then Resh. Binah: Yod, then Resh. Chesed:
  Lamed, then Resh. Gevurah: Nun, then Resh. Tiferet: Resh. Netzach: Tzadi. Hod: Qof. Yesod: none. Then
  every value takes Tav (`tree.json` `ruling.routes`; `council/resolution.md` §4.4).
- **Essence.** Each sphere stores its own answers. A reading of one sphere is worked out on that
  sphere's first channel down (TC3-1, TC3-2). Hod's essence is "the counts of the page"; the page itself
  is an input given (TC3-5).
- **Answer sheets reach their sphere with no channel** until decision 4 is taken. Under option A they
  would be labelled down Bet and then out along one of Tiferet's lines (TC3-1, "Still off the paths";
  `tree-decisions-explained.md`, decision 4).

**Who sits where today** (`tree.json` `ruling.namespace_stations`; `modules/profile/uprofile/registry/axes.json`):

| Sphere | Pillar | Occupants | Asked of everyone? |
|---|---|---|---|
| Keter | middle | `subject.*`: About you, birth data | yes |
| Chokhmah | right | `jyotish.*`, `babylonian.*` | yes (the Babylonian reading runs on a birth date alone; `docs/modules/babylonian.md`, "Beside Jyotish") |
| Binah | left | `pas.*` | yes |
| Da'at (uncounted) | middle | `consistency.*`, `clarity.*` | made, not asked |
| Chesed | right | `qcae.*` | yes |
| Gevurah | left | `raadsr.*` | yes |
| Tiferet | middle | `borderline.*`, and the relay | yes |
| Netzach | right | `soir.*` | yes |
| Hod | left | `intake.*`, `journal.*`, the text analysis | **no**: only if the person uploads a chat or writes a journal |
| Yesod | middle | `anima_animus.*`, `aacs.*`, and the gather | yes ("both are always asked", `instrument-council/resolution.md` C) |
| Malkhut | middle | the scene, the write-up, `insights.*` | made, not asked |

The last column is checkable: the eleven exams in `modules/exams/defs/` belong to the modules aacs,
anima_animus (two exams: `anima_animus`, `type_modes`), borderline (`borderline_pas`, `paibor`), pas
(`pas_wechsler`, `pasq`, `pasqb`), qcae, raadsr and soir. None belongs to intake or journal.

The task's facts check out against the committed tree, with the one correction on Hod's letters above.

---

## 1. What "balanced" means for this tree

The project's rulings first.

1. **Three pillars.** "right (mercy: Chokhmah, Chesed, Netzach); left (severity: Binah, Gevurah, Hod);
   middle (balance: Keter, [Da'at], Tiferet, Yesod, Malkhut)" (`tree-of-life.md` §1.1). The audit tested
   the pillars by **content**: "The right pillar (Jyotish, QCAE, SOI-R) expands outward: the given,
   empathy, appetite. The left (PAS, RAADS-R, intake) gives form: structure, boundary, words. The middle
   (inputs, Borderline, Anima / Animus, outputs) integrates. The content fits" (§3.2). It tested them
   separately by **flow** ("Pillars carry vertical flow: deviates", finding 4). No ruling counts modules
   per pillar.
2. **Triads.** Supernal (1-3), ethical (4-6), astral (7-9), and Malkhut alone (§1.1). The audit's verdict
   on the astral triad (SOI-R, intake, Anima / Animus) was "deviates ... Hod cut off" (finding 7).
3. **A sefira with nothing in it.** Finding 1, "Ten stations occupied", complies only under a named
   arrangement, now "the subject's givens counted as Keter" (C15). Occupancy is ruled per station. For
   one person, a vessel can still be empty: Da'at closes it (`clarity.gate.journal = coverage('journal') > 0`,
   `modules/visualizer/maps/clarity.json`), and the loop council's tree view shows a sphere "dark" until
   data reaches it (`loop-council/resolution.md` §5, item 7; proposed). Hod is the one counted sefira
   whose vessel the standard questions never fill (§0 table).
4. **A sefira holding two.** Finding 2, "Double occupation", "complies under a named arrangement (Malkhut
   as one receiving stage)". It was written on 2026-12-10, when "No module shares a station"
   (`tree-of-life.md` §3.2). Both of today's doubles came after it (§2 below). No tree council has given a
   verdict on them.

**This seat's reading, from its sources** (an inference, offered for the chair):

- Kircher's simile is one light through ten glasses, each of its own colour (pp. 303-304). A glass with
  nothing in it shows no colour. Kircher's own image for that is the cut branch: "the influx into the next
  lower is said to be denied" (p. 300). An empty Hod sends nothing down Qof to Yesod.
- Mathers' first worlds "could not subsist, as the equilibrium of balance was not yet perfect"
  (§§41, 56). Balance in this tradition is each force held by its counterpart, with the middle between
  them. It is not equal weight.
- So, for this tree, **balanced** means four things:
  1. every counted sefira holds an occupant the person is asked for, so no glass is dark by design;
  2. each sefira holds one body of knowledge (one kind of data, read one way). Two modules in one sefira
     are acceptable when they are one body, as Malkhut's outputs are one receiving stage and Da'at's two
     namespaces are one check and its measure;
  3. each side pillar holds content of its own kind (right: the given, the outflow, appetite; left:
     form, boundary, words), and each pair (Chokhmah–Binah, Chesed–Gevurah, Netzach–Hod) is held on
     both sides;
  4. every value still descends on its route; nothing moves up or sideways to make the count come out.

  Equal module counts per pillar are not on this list. No ruling asks for them, and the owner's two
  questions ask about an empty sphere and a doubled one, not about counts (inference).

---

## 2. Which spheres hold two modules

**Two spheres: Chokhmah and Yesod.**

- **Chokhmah: `jyotish` and `babylonian`.** Babylonian was placed there by the build of 2026-12-10
  (commit `bbd5b2c`, "Babylonian namespace at Chokhmah"). The station was written into the `TODO.md`
  entry of that day ("which profile keys it fills, with their station (Chokhmah)", commit `9aa5c80`).
  That entry is marked "(owner, 2026-12-10)", but the owner's own words for it are not in
  `docs/VISION.md`, so whether the owner chose the station cannot be checked from the repository.
  `tree.json` `sefirot` keeps Chokhmah's ratified list as `["jyotish"]`.
- **Yesod: `anima_animus` and `aacs`.** The AACS was placed "beside the Anima / Animus module" by the
  instrument council on 2026-12-12 (`instrument-council/resolution.md` C, change list: "`tree.json`
  (`aacs` at Yesod)"). That council's seats were psychometrics, systems and vision; none weighed the
  sefira. `tree.json` keeps Yesod's ratified list as `["anima_animus", "yesod gather ..."]`.

Not doubles, for the record:

- Da'at holds `consistency.*` and `clarity.*`: one check and the measure it makes, uncounted.
- Hod holds `intake.*` and `journal.*`: two namespaces of one language station, both optional.
- Malkhut holds the outputs: ruled one receiving stage (finding 2).

---

## 3. Every candidate for Hod

Verdict words as the third council defined them (TC3 §0.5): **complies**, **complies under a named
arrangement**, **deviates**.

### (a) Babylonian moves from Chokhmah to Hod: **deviates**

**For.**
- Hod's planet is Mercury (Kircher pp. 292-295; the Golden Dawn). In the Babylonian tradition Mercury is the
  star of Nabû (`gods.json`), the scribe god (recall). The Babylonians read the sky as writing (Rochberg's
  title, *The Heavenly Writing*; recall). The reading carries written omens (`data/omens.json`).
- It is asked of everyone who gives a birth date, so Hod would never be empty for them. On the owner's
  "hod cannot be empty" this is the strongest candidate.
- By bare count it makes the side pillars three modules each.

**Against.**
- **It is Chokhmah's kind of data.** Kircher's heaven for Chokhmah is the sphere of the fixed stars, and
  cap. III gives its intelligence Ratziel the zodiac (pp. 217, 292). The Babylonian reading is the seven bodies
  by sign on a sidereal zodiac at the birth moment, with the Moon's distance from a Normal Star
  (`docs/modules/babylonian.md`, "Zodiac and positions"; Rochberg 1998, ch. 3). That is a reading of the
  fixed-star sphere, as Jyotish is. Hod's heaven is Mercury alone; this reading is all seven planets.
- **The project already treats the two engines as one body.** The figure has no Babylonian row: it is a
  stand-in on the Jyotish row (`clarity.json` `tables.body.row_stand_in`: `{"jyotish": ["babylonian"]}`).
  Clarity counts both as one birth-chart weight, `1 − (1 − F_jyotish)(1 − F_babylonian)`
  (`chart_fidelity()`; `docs/modules/babylonian.md`, "Da'at"). The gather has a step for the pair
  ("BOTH CHARTS", `ruling.gather_contract`). The owner's ruling D7: the reading complements Jyotish, and
  where only one can be shown, the higher fidelity leads.
- **The omens are not the person's words.** Hod's essence is "the counts of the page" of the person's
  own writing (TC3-5). This seat ruled that "the subject's own writing and messages are things done"
  (first paper, Hod row). The omens are the scribes' sentences, chosen from the positions: a reading of
  Chokhmah's essence, not an essence of Hod.
- **The birth data would leave its line.** Today the birth data reach Chokhmah on He (Keter–Chokhmah), a
  ruled feed. There is no line from Keter to Hod. At Hod, the Babylonian input would be off the paths
  (or, under decision 4 option A, a label down Bet and Ayin). A feed that complies would become one that
  does not.
- **The pillar test by content breaks.** The right pillar holds "the given". Moving one of the two birth
  skies to the left puts the given on the side of form, and splits one sky across two pillars.
- The two charts would meet only at the Yesod gather, not on Chet together. That still works for the
  data, but it is a split for no gain in kind.

**Sphere left whole?** Yes: Jyotish stays. **Intake and journal beside it?** Yes. **Flow?** The input
leaves its line (above). **Owner's words.** It goes against statement 16 ("go with the correct module to
comply with the sefira") and D7.

### (b) AACS moves from Yesod to Hod: **complies under a named arrangement**

The arrangement, named: *the AACS is Hod's acknowledgement: the person's own stated place on the
masculine–feminine line, held under Mercury, the planet common to both. Hod is the station of what the
person states about themself, in words (chat, journal) or on a line (the AACS).*

**For.**
- **Mercury is the planet of both sexes.** Ptolemy puts Mercury "common" between the masculine and the
  feminine planets (*Tetrabiblos* I.6; recall). Jyotish counts Mercury neither male nor female (BPHS
  ch. 3; recall). Hermaphroditus is Mercury's son by Venus (Ovid, *Met.* IV; recall), and alchemy's
  Mercurius is the double, hermaphroditic figure (Jung, CW 13; recall). The AACS measures one thing: a
  place between "extremely masculine" and "extremely feminine", with "equally masculine and feminine" at
  its centre (`docs/modules/aacs.md`). By this seat's correspondences, that line is Mercury's own nature.
- **It is a statement, not an image.** Kircher's Yesod is the "cause and origin of the particular genii
  assigned to each person" (p. 294): the soul-image. That is the Anima / Animus module (TMF polarity,
  stage bank, type modes). The AACS is not an image. Its items are plain self-placements ("Where would
  you place yourself?", "How masculine or feminine do you feel?"). The owner said so: "AACS is direct.
  they expose different surfaces" (thirteenth statement). A direct statement of oneself is *hoda'ah*,
  acknowledgement, the word on which Hod was ratified ("Hoda'ah, articulated word", `tree.json`
  `sefirot` Hod, ratified basis). That the AACS is of Hod's kind is this seat's inference.
- **Yesod is left whole.** The AACS is a separate module with its own scorer (`modules/aacs/`). It feeds
  no Anima / Animus channel ("The AACS is a separate module (aacs.continuum) and does not feed this
  channel", `modules/visualizer/maps/forms.json`); the Anima scorer skips it (`OTHER_MODULES = ("aacs",)`);
  no Da'at group compares the two (`anima_presentation-aacs_self` is `ask_both`). Yesod keeps the
  soul-image and the gather, which is what was ratified there.
- **It still arrives beside the Anima.** Hod gives to Yesod on Qof, downward. The AACS reading reaches
  the gather beside `anima_animus.*` as it does today, one channel later.
- **The astral triad is filled.** Netzach (SOI-R), Hod (AACS), Yesod (Anima / Animus): three standing
  instruments under Venus, Mercury and the Moon. The verdict "Hod cut off" (finding 7) no longer
  describes the tree.
- It is asked of everyone. Hod stops being the one counted sefira the questions never fill.

**Against.**
- **Yesod is the union of male and female.** Pardes 8:23 makes Yesod the *shoshvin*; this seat placed the
  Anima at Yesod on the covenant of union. The masculine–feminine theme has its home there. The answer
  given above: Yesod unites; the AACS does not unite anything. It states where the person stands, and
  that statement descends to the place of union.
- **Hod becomes two kinds.** By §1, point 2, a sefira should hold one body of knowledge. Hod would hold a
  rating scale and the language station. The named arrangement joins them under *hoda'ah*. That is why
  the verdict is "under a named arrangement", not "complies".
- **The MF polar line becomes a two-sphere line.** Today MF is one of the six one-sphere lines, made
  inside Yesod from AACS, TMF and own-presentation items (TC3-8; `docs/design/polar-axes.md`, line 7).
  With the AACS at Hod, MF joins the cross-sphere set (15 becomes 16) and is made where the shares meet,
  at the Yesod gather. That hangs on the owner's choice 1 (may the gather pool the shares?). The place of
  meeting does not change: it is Yesod either way. The ideal-self ghost (`aacs.1` with `tmf_2`,
  `modules/polar/data/rule.json`) is in the same position.
- It is a later addition, and the AACS weight in clarity is small (0.04), so it fills Hod lightly.

**Sphere left whole?** Yes. **Pillars after.** Right: Chokhmah (two engines, one sky), Chesed, Netzach.
Left: Binah, Gevurah, Hod (AACS, and text when given). **Intake and journal beside it?** Yes, unchanged.
**Flow?** Answers reach Hod with no channel, as they reach Yesod today (TC3-1); under decision 4 option A
the label would be Bet then Ayin, downward, as Bet then Resh is today. The reading descends Qof. Nothing
moves up or sideways. **Owner's words.** It answers "hod cannot be empty" and "what sphere is doubled up"
in one move. It keeps the AACS's essence whole (statement 19) and does not merge it with the TMF
(statement 13).

### (c) An instrument now inside another module becomes Hod's: **deviates**, for each one weighed

| Instrument | Now | What Hod would take away | Verdict |
|---|---|---|---|
| `type_modes` (Jungian eight modes) | Yesod, Anima / Animus | the function on which Beebe's model places the anima (`docs/modules/anima-animus.md`, sources); the Anima reading would lose an input | deviates |
| TMF polarity block | Yesod, Anima / Animus | the soul-image's own polarity; Yesod would hold only the stage bank | deviates |
| `pas_wechsler`, `pasq`, `pasqb` | Binah, PAS | the answers PAS is read from; Binah's *Intelligentia* (Kircher p. 290) would be emptied | deviates |
| `borderline_pas`, `paibor` | Tiferet, Borderline | Tiferet's own questions, given to it on the owner's seventeenth statement; Tiferet would hold only the coordinate | deviates |
| RAADS-R language subscale | Gevurah | not an instrument but part of one; Gevurah's scale would be split | deviates |

Each of these takes essence from a sphere that has one body of knowledge and gives Hod a part that
belongs to another reading. That breaks statement 16 and statement 19. The type modes were weighed with
care, because Jung's functions are about how a person perceives and judges, which is close to
Mercury's thought. But in this project they serve the Anima reading, so they are Yesod's.

### (d) The person's written explanations of conflicting answers, taken in at Hod: **complies under a named arrangement**

The arrangement: *the explanation is the person's own page. It is an input given, and Hod counts it
like any other page (TC3-5). Da'at keeps the divergence and the fact that it was explained.*

**For.** These are the person's own words about themself, prompted where their answers disagree: Hod's
kind exactly (*hoda'ah* is acknowledgement, and an explanation acknowledges). The owner ruled the
prompts ("if they answer conflicting, they may still be prompted to explain the difference and why",
third statement). The loop council already put them there: "the explanation goes to the journal and
intake side" (`loop-council/resolution.md` §3, row 14; proposed until the owner ratifies). Explanations
"do not change these values" at Da'at (`docs/modules/consistency.md`), so Da'at's measure is unchanged.

**Against.** They exist only when Da'at flags a divergence and the person answers. They cannot fill Hod
alone. Today the text is stored inside `consistency.divergences` (field `explanation`); moving it changes
Da'at's record.

**Owner's words.** Fits statements 3 and 16. Does not by itself meet "hod cannot be empty".

### (e) Hod keeps intake and journal only, and something guarantees they are never empty: **complies with the tree; does not meet statement 21**

Nothing on the tree forbids it. But no design can make a person write. The owner does not condone asking
for a whole instrument at once (third statement), and called the reflection screens "just another data
collection point" (seventh statement), not a duty. The owner's own words, "find something else to occupy
hod if there are no journal entries", ask for an occupant other than the journal. This candidate does not
give one.

### (f) Other candidates weighed

| Candidate | Verdict | Reason |
|---|---|---|
| The Babylonian omens alone at Hod | deviates | They are worked out from Chokhmah's positions (TC3-2: a reading belongs on its home's channel). Hod would store another sphere's reading and no essence of its own. |
| The Mercury lines of either chart (Budha, Nabû's star) at Hod | deviates | It splits one chart across two spheres; Chokhmah loses part of its sky. |
| The daily sky reading (sixth statement) | deviates | It is an output to the person: Malkhut. |
| Observer ratings of the person | deviates | Observer answers are answer rows of their own instrument's sphere (TC3-22). |
| A number reading of the person's name (the owner's numerology register, twentieth statement) | complies under a named arrangement in principle; not recommended | Hod as letters and numbers of a name would fit Kircher's "Deus eloquiorum". But no name is collected (no `subject.name` in the registry), the register was asked for "down the line", and it would add an input and a module the owner has not asked for. |

---

## 4. Recommendation: the whole tree

**Move the AACS to Hod (candidate b). Take the explanations of conflicting answers in at Hod as the
person's own page (candidate d). Keep the Babylonian reading at Chokhmah, beside Jyotish, under a named
arrangement.**

| Sphere | Pillar | Occupants after |
|---|---|---|
| Keter | middle | the subject's givens: About you, birth data |
| Chokhmah | right | Jyotish and the Babylonian reading: the birth sky in two traditions |
| Binah | left | PAS |
| Da'at (uncounted) | middle | the consistency check and the clarity measure |
| Chesed | right | QCAE |
| Gevurah | left | RAADS-R |
| Tiferet | middle | Borderline, and the relay |
| Netzach | right | SOI-R |
| **Hod** | left | **the AACS** (asked of everyone); the chat intake and the journal (when given); the explanations of conflicting answers (when given); the text analysis |
| Yesod | middle | Anima / Animus, and the gather |
| Malkhut | middle | the scene, the write-up, the insights |

**What remains doubled, and why it is acceptable.** Only Chokhmah. Its arrangement, named: *the two chart
engines are one reading of the birth sky, made in two traditions, in one glass.* It meets §1, point 2:
both read the planets by sign on a sidereal zodiac at the birth moment; the figure gives them one row;
clarity gives them one weight; the gather joins them in one step; the owner ruled that they complement
each other and the clearer leads (D7). Kircher's Chokhmah is the sphere of the fixed stars, and both
engines read that sphere. Splitting them would put one sky on two pillars. This is the same kind of
arrangement as Malkhut's "one receiving stage", which the project already accepts.

Hod is not doubled in the same sense, but it holds two kinds of statement (a scale and the person's
text) under one named arrangement (*hoda'ah*). That is the cost of this recommendation, and the chair
should weigh it.

**Balance after the move, by §1.**

1. Every counted sefira holds an occupant the person is asked for. Hod's glass is no longer dark by
   design.
2. Each sefira holds one body of knowledge, with Chokhmah's twin and Hod's two kinds named.
3. The pillars by content: right holds the given (the sky), the outflow (QCAE) and appetite (SOI-R); left
   holds structure (PAS), boundary (RAADS-R) and the person's own statements (Hod). Each pair is held on
   both sides. Netzach–Hod, the two thighs (Pardes 8:23), now both hold an instrument every person
   answers.
4. The triads: supernal (givens, the sky, PAS), ethical (QCAE, RAADS-R, Borderline) and astral (SOI-R,
   AACS, Anima / Animus) each hold three occupied spheres.
5. By bare module count the right pillar holds four (two of them one sky) and the left three standing,
   plus Hod's optional text. No ruling asks for equal counts.

---

## 5. What the move changes on the tree

For the AACS:

| Item | Now | After |
|---|---|---|
| `ruling.namespace_stations` | `"aacs": "yesod"` | `"aacs": "hod"` |
| Route to Malkhut | none at Yesod, then Tav (registry route `"10"`) | Qof, then Tav (route `"22 10"`, as `intake` and `journal`) |
| Channel the reading leaves by (TC3-2) | inside Yesod, then Tav | Qof (Hod–Yesod), downward |
| Letters on the route | Tav (Moon) | Qof (Pisces), then Tav (Moon) |
| Sefira's planet and angel (this seat's correspondences) | Moon, Gabriel (Kircher pp. 292-295) | Mercury, Michael (Kircher pp. 292-295) |
| `tree.json` `design_edges` | `aacs` → `yesod.gather`, path `"internal"` | `aacs` → `yesod.gather`, path 22 |
| `tree.json` `graph.nodes` and `sefirot` lists | `aacs` under Yesod | under Hod |
| Registry (`axes.json`) | station `yesod`, route `10` | station `hod`, route `22 10` |
| Symbol bindings | none read `aacs.*` (checked in `modules/symbols/`) | none; nothing to move |
| Polar MF line and the ideal-self ghost | one-sphere, made inside Yesod (TC3-8) | two-sphere (Hod and Yesod), made at the Yesod gather; depends on the owner's choice 1 (TC3-6, TC3-7) |
| Da'at | gate, fidelity, weight 0.04, `ask_both` group | unchanged; only the station named in its basis texts |
| Insight `AACS-SIDE` | reads `aacs.continuum` through the gather | the same value; its attribution shows Hod and Qof |
| Answer sheet | no channel to Yesod (decision 4 option A: Bet, Resh) | no channel to Hod (option A: Bet, Ayin) |
| Docs naming the station | `docs/modules/aacs.md` ("Station: Yesod"), `clarity.json` basis ("a separate module at Yesod"), `instrument-council/vision.md` | to be restated |

**What a person would see differently.**
- In the tree view, Hod lights once the AACS is answered, instead of staying dark until a chat or journal
  arrives (sphere states, `loop-council/resolution.md` §5, item 7).
- In the explain view and the write-up attributions, the AACS reading is named as Hod's, by Qof.
- In the figure, Hod's zone today is the left leg, owned by `journal` alone (`clarity.json`
  `zone_defs.left_leg`: `{"journal": 1.0}`), and the AACS has no row. Unless the design gives the AACS a
  share of Hod's zone, the left leg stays dark without a journal. Whether to give it one is a design
  proposal for the chair. The owner's decision that Netzach and Hod keep their shares in `face` and `feet`
  (`tree-council-2/resolution.md` §4) is not touched: those stay Hod's.
- Where the AACS reading opens in the app (today from the clickable anima / animus,
  `instrument-council/vision.md`) is a screen matter. Nothing on the tree requires it to move.
- The MF position and ghost show the same values if the owner allows pooling; if not, see choice 1.

For the explanations (candidate d):
- The explanation text joins Hod's page (the input store), and Hod's counts include it. Da'at keeps the
  divergence, when it was explained, and `consistency.unexplained`, as today. Which key carries the count
  is for the design to name.
- No route changes: Hod's text descends Qof.

For Chokhmah: nothing changes. The named arrangement is recorded.

---

## 6. Questions put, and resolved in line with the owner's words

The owner asked the council to "Ask the questions and auto resolve open points in line with my
sensibilities". These are this seat's proposals to the chair, not rulings.

1. *Does "balanced" mean equal module counts per pillar?* Resolved: no. It means no counted sphere left
   empty by design, and no sphere holding two separate readings. The owner's questions name an empty
   sphere and a doubled one.
2. *Is Chokhmah's pair a doubling to undo?* Resolved: no. It stays, named as one sky in two traditions,
   because the owner's D7 binds the two charts as complements.
3. *May MF become a two-sphere line?* Resolved: yes. It meets at Yesod either way, and it follows the
   owner's answer on pooling (choice 1).
4. *Should the explanations go to Hod?* Resolved: yes, as the loop council already proposed; they are the
   person's own words.
5. *Should the left leg light for the AACS?* Left to the design. The owner's decision on the Netzach and
   Hod shares stands.

---

## 7. Where I am unsure, and what would settle it

- **The AACS as Hod's kind.** That a self-rating is *hoda'ah* is my inference. The Lurianic seat's
  reading of Sha'arei Orah 3-4 on *hoda'ah* would settle whether acknowledgement covers a rating, not only
  speech.
- **Mercury and gender.** Ptolemy I.6, BPHS ch. 3, Ovid IV and Jung CW 13 are from recall, not opened in
  this session. Reading Ptolemy I.6 and BPHS ch. 3 would confirm the two places that carry the most
  weight.
- **Kircher's pages.** All Kircher citations are from this seat's first reading (OCR, archive.org), not
  re-read.
- **Who chose Chokhmah for the Babylonian reading.** Only the `TODO.md` entry names the station. If the
  owner chose it in words not in the repository, that strengthens §4.
- **Balance by count.** If the owner meant equal counts per pillar, candidate (a) is the only one that
  gives three and three, and it deviates for the reasons in (a). The owner's word would settle it.
- **The letters.** The letters on the Ari lines are derived. A traditional per-line source would change
  the letters named here (Qof, Peh, Mem), but not a verdict, since routes are stored by path number.

---

## 8. Verdicts at a glance

| Candidate | Verdict |
|---|---|
| (a) Babylonian to Hod | deviates |
| (b) AACS to Hod | complies under a named arrangement (the AACS as Hod's acknowledgement, under Mercury) |
| (c) An instrument from inside another module (type modes, TMF block, PAS exams, Borderline exams, RAADS-R language subscale) | deviates, each |
| (d) Explanations of conflicting answers at Hod | complies under a named arrangement (the explanation as the person's page) |
| (e) Intake and journal only, guaranteed | complies with the tree; does not meet statement 21 |
| (f) Omens alone; chart Mercury lines; daily sky; observer ratings | deviates |
| (f) A name-number reading | complies under a named arrangement in principle; not recommended |
| Chokhmah's two engines staying together | complies under a named arrangement (one birth sky in two traditions) |
| **Recommendation** | **(b) and (d); Babylonian stays at Chokhmah** |
