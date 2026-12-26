# Position of the systems designer

Fourth Tree of Life council, 2026-12-13. The matter is the owner's twenty-first statement
(`docs/VISION.md`): "continue & find something else to occupy hod if there are no journal entries.
the tree must be balanced. what sphere is doubled up on modules? hod cannot be empty. Ask the
questions and auto resolve open points in line with my sensibilities". The other seats are
[`classical-lurianic.md`](classical-lurianic.md) and [`kircher-hermetic.md`](kircher-hermetic.md).
I did not read them before writing this, so that this seat stays its own. The chair's reconciled
ruling will be `resolution.md` in this folder.

This is the seat that sat as the systems designer in
[`../tree-council-2/systems-designer.md`](../tree-council-2/systems-designer.md) and
[`../tree-council-3/systems-designer.md`](../tree-council-3/systems-designer.md). I hold to what it
ruled there:

- "World" is a property of a stage, not of a module. The chart computation is Chokhmah's Beriah work
  (tree-council-2 seat, §3).
- "Feedback re-enters at Atzilut. A retake, an explanation or a journal entry is a new observation"
  (same, §3).
- A station move "would change routes, the gather's route stamps and the body-zone shares", so the
  seat ratified the station table "with no failing case to justify" a move (same, §1). The owner has
  now named a failing case: an empty Hod.
- A value is a chart engine's essence when it cannot be rebuilt without the ephemeris (tree-council-3
  seat, Q4).
- Da'at may read opened vessels for measure; it writes measure, not values (tree-council-3 seat, Q3).
- Cross-sphere polar positions are pooled at the Yesod gather from shares made in each sphere
  (tree-council-3 seat, Q6, ruled as TC3-6 and TC3-7).
- Every reading lives under the module whose data it comes from; nothing flows up the tree
  (tree-council-3 seat, "My ground").

My ground is the data: one source per fact; no later stage writes into an earlier one; nothing
measured sits outside the registry; every reading lives under the module whose data it comes from;
old stored data stays readable.

**What I read** (the committed state, `git show HEAD:<path>`, because another workflow has unfinished
edits under `modules/`, `server/` and `ui/`): `docs/VISION.md` statements 13 to 21;
`docs/audit/tree-of-life.md` §1.1, §3.1, §3.2 and §6; `docs/audit/council/resolution.md` §1 to §4
and the audit tables; `docs/audit/council/jungian-alchemical.md` §3.4; `docs/audit/tree-council-2/`;
`docs/audit/tree-council-3/resolution.md` and `rulings.json` (TC3-5, TC3-6, TC3-7, TC3-11);
`docs/audit/babylonian-council/design.md` (its opening) and `resolution.md`;
`docs/audit/instrument-council/resolution.md` (section C and the change list); `docs/design/essence.md`
§0.2, §1.1, §1.3, §1.5, §2.3 and Appendix A; `docs/modules/aacs.md`; `docs/modules/anima-animus.md`;
`modules/structure/tree.json` (`sefirot`, `paths`, `graph`, `findings`, `ruling`);
`modules/structure/audit.py`; `modules/descent/gather.py`; `modules/profile/uprofile/registry.py` and
`registry/axes.json`; `modules/visualizer/maps/clarity.json` (`tables.importance_weights`,
`tables.body`); `modules/visualizer/resolver/fidelity.py`; `modules/visualizer/maps/skybox.json`;
`modules/insights/keys.py` and `rules/`; `modules/symbols/lexicon/` (every binding's key);
`modules/polar/data/lines.json`, `key.json` and `build_data.py`; `docs/design/polar-scripts/fmap.py`;
`modules/exams/defs/*.json`; `modules/consistency/check.py`; `server/examrunner/pipeline.py` (the birth
step); `ui/prototype/js/live.js` and `app.js` (the tree view); the tests and golden files named below.

**What I ran.** `python3 modules/structure/audit.py` on the committed `tree.json`: "INTEGRITY: OK",
"DESIGN (ruling.design_edges, routes, namespaces, proposals): OK", 8 of 22 channels carry a feed, 46
edges off the paths (19 in tracked documents). Then, in scratch copies of `tree.json` under
`/tmp/claude-0/s/459751242621/scratchpad/balance/`, I made each move of candidates (a) and (b) and ran
the same audit on the copy. The results are quoted below.

---

## 0. A correction to the task text, before anything else

The task gives Hod's channels as "Mem from Gevurah, Ayin from Tiferet, Peh with Netzach, Resh to
Yesod". Those are the Golden Dawn paths 23, 26, 27 and 30. The project's tree is the Ari tree
(`tree.json` `meta.arrangement` = `"ari"`; ratified decision 1). On it Hod has four channels
(`tree.json` `paths[].joins`):

| Path | Letter | Joins | Class, attribution |
| --- | --- | --- | --- |
| 3 | Mem מ | Netzach–Hod | mother, water (the bottom horizontal) |
| 8 | Peh פ | Gevurah–Hod | double, Venus (Short / Long) |
| 20 | Ayin ע | Tiferet–Hod | simple, Capricorn |
| 22 | Qof ק | Hod–Yesod | simple, Pisces; Hod's route down (`ruling.routes.hod` = `[22]`) |

`tree.json` records the pairing itself: Ari 3 Mem is the Golden Dawn's 27 Peh, Ari 8 Peh is GD 23 Mem,
Ari 22 Qof is GD 30 Resh (`paths[].kircher_gd_same_pair`). Resh, Mercury's letter, joins Tiferet and
Yesod on the Ari tree; it does not touch Hod. Pardes 7:1 gives Hod one channel down ("1 from Hod",
`council/resolution.md` table of sources, confirmed).

On **Hod's planet**: the ratified tree puts the seven planets on the seven double letters, not on the
sefirot (`council/resolution.md` §0, decision 2). Mercury for Hod appears only as the Golden Dawn
column of `tree-of-life.md` §1.1 (marked recall) and in Hod's as-found basis in `tree.json`. Hod's one
double letter on the Ari tree is Peh, Venus. I use neither planet below as a ground.

---

## 1. What "balanced" means for this tree, from the project's rulings

**What the project has ruled or audited.**

- **Three pillars.** "right (mercy: Chokhmah, Chesed, Netzach); left (severity: Binah, Gevurah, Hod);
  middle (balance: Keter, [Da'at], Tiferet, Yesod, Malkhut)" (`tree-of-life.md` §1.1). Each
  sefira has its `pillar` in `tree.json`.
- **Three triads and Malkhut.** Supernal (Keter, Chokhmah, Binah), ethical (Chesed, Gevurah, Tiferet),
  astral (Netzach, Hod, Yesod), and Malkhut alone (same).
- **Balance as a condition of the vessels holding.** The first council confirmed the Zohar, Sifra
  di-Tzniuta 2:3: "before there was a balance … the first kings died" (`council/resolution.md`, table
  of sources, confirmed). The ruled descent maps the breaking of the vessels to "the melt: parts whose
  vessels are thin (low zone fidelity) drop back into the blob" (`tree.json` `ruling.descent`, EC 8:4,
  9:8). In this project, then, an empty or thin vessel is not only a gap on a diagram: the scene shows
  it.
- **Audit finding 1, "Ten stations occupied"**: "complies under a named arrangement (inputs counted
  as Keter)" (`tree-of-life.md` §6). An empty sefira was treated as a fault the arrangement had to
  answer.
- **Audit finding 2, "Double occupation"**: "complies under a named arrangement (Malkhut as one
  receiving stage)". Its evidence in `tree.json` still reads "Every module has a station of its own."
  That is no longer true (§2 below). A sefira holding two was treated as needing a named arrangement.
- **Audit finding 7, "Astral triad"**: "deviates … Hod (chat intake) has no feed to or from any
  module."

**My reading, for the owner to accept or refuse.** On the data, the tree is balanced when four things
hold:

1. **No sefira is empty for a person.** "Occupied" has to mean "holds a reading this person can
   give", not "has a module placed there". Hod has three occupants placed (intake, journal, the text
   analysis), yet for a person who uploads no chat and writes no journal it holds no key. The gather
   then stamps nothing at Hod, the Hod zone of the body (`left_leg`, owned by the journal row at 0.68,
   `clarity.json` `tables.body.matrix_static`) has no fidelity, and the prototype's tree view draws an
   empty ring at Hod (`ui/prototype/js/app.js`, the `tree()` function reads `FID.journal`). That is
   the failing case the owner names.
2. **Each side pillar holds a reading on each of its three spheres.** Right against left is counted by
   spheres held, not by namespaces, because a namespace is not a module (Da'at holds two, Malkhut
   nine).
3. **A sefira holds two modules only where the two behave as one vessel in the data**: one input, one
   weight, one place in each output. Otherwise the double needs a named arrangement, as finding 2
   says.
4. **Nothing flows up or sideways.** A move must not make one sphere's reading depend on a sphere
   below or beside it, except Da'at's reads for measure, which are ruled lawful (TC3-3).

---

## 2. The owner's question: which spheres hold two modules

From `tree.json` `ruling.namespace_stations` as committed:

| Sphere | Namespaces it holds | Modules with their own scorer |
| --- | --- | --- |
| Keter | `subject` | none (the givens) |
| **Chokhmah** | `jyotish`, `babylonian` | **two**: the Jyotish engine and the Babylonian engine |
| Binah | `pas` | one |
| Da'at (uncounted) | `consistency`, `clarity` | one check and its measure |
| Chesed | `qcae` | one |
| Gevurah | `raadsr` | one |
| Tiferet | `borderline` (and the relay) | one |
| Netzach | `soir` | one |
| Hod | `intake`, `journal` | two namespaces of the person's own writing, both optional |
| **Yesod** | `anima_animus`, `aacs` (and the gather) | **two**: the Anima / Animus form and the AACS |
| Malkhut | `insights`, `sky`, `metal`, `form`, `motion`, `familiar`, `style`, `scene`, `writeup` | the outputs, ruled one receiving stage |

**The answer: Chokhmah and Yesod.** Each holds two scored modules.

Two facts about how they got there, both checkable:

- **Neither double was placed by a tree council.** The first council's placement table names one
  occupant for each: the Chokhmah row says `"occupant": "jyotish"`, the Yesod row
  `"anima_animus (+ gather / map layer)"` (`tree.json` `ruling.placements`). The Babylonian reading was
  set at Chokhmah by the Babylonian council's design ("fit with the architecture (station Chokhmah,
  D7)", `babylonian-council/design.md`, opening). The AACS was set at Yesod in the instrument
  council's registration list ("`tree.json` (`aacs` at Yesod)", `instrument-council/resolution.md`,
  change list), with its document saying "Station: Yesod, beside the Anima / Animus module"
  (`docs/modules/aacs.md`).
- **They are not the same kind of double.** Jyotish and Babylonian read one input (the birth record)
  and the project already treats them as one vessel with two faces: one weight
  (`importance_weights.jyotish` = 0.134, shared by the formula 1 − (1 − f_j)(1 − f_b),
  `clarity.json` `tables.shared_weight` basis); one sky (the higher fidelity draws it, `skybox.json`,
  `sky.tradition`); one body row (the Babylonian fills the Jyotish row while Jyotish is absent,
  `tables.body.row_stand_in`); and the owner's ruling "complement, higher fidelity" (D7). The AACS and
  the Anima / Animus form are the opposite: "two separate readings" that "expose different surfaces"
  (VISION statement 13, `instrument-council/resolution.md` C). They share no input, no ask-once
  overlap and no remap ("the `aacs` → `tmf_` remap is removed", same), each has its own weight (0.04
  and 0.134), and the AACS is in no body row.

---

## 3. Every candidate for Hod

How each was tested: what Hod is in the rulings (the station of "Hoda'ah, articulated word",
`tree.json` `sefirot.hod.ratified.basis`; "The *reading* of words as words is Hod's",
`council/jungian-alchemical.md` §3.4); its place on the left pillar under Gevurah; its four channels
(§0); whether the data is of Hod's kind; whether the sphere left behind is whole; pillars and triads
after; whether intake and journal stay beside it; whether anything would flow up or sideways; and
statements 16, 17, 19 and 20. For each I give what would change in the code as committed and whether
any output a person receives would change.

### (a) The Babylonian reading moves from Chokhmah to Hod

**Verdict: deviates.**

**For it.** It gives Hod a reading for nearly everyone. The Babylonian reading needs only a birth date
(`server/examrunner/pipeline.py`, the birth step: "the Babylonian reading and, with time and place,
Jyotish"), and the live prototype sends a person to the birth page first while birth data is missing
(`ui/prototype/js/live.js` line 78). No feed reads it: none of its 11 worked-out keys is read at
Tiferet or Da'at (`essence.md` Appendix A, readers "insights, scene, write-up"), and no symbol binding
uses a `babylonian.*` key (I checked every binding's key in `modules/symbols/lexicon/`). So the move
touches no feed. Pillar counts become three modules a side. The scholars may make a case from the omen
texts as written words; that is outside this seat.

**Against it, on the data.**

1. **It empties Chokhmah for a person who gives a date but no time or place.** Jyotish is "not run:
   birth time and place unknown" for them (`pipeline.py`; `live.js` lines 205 to 207). Today the
   Babylonian reading fills Chokhmah for that person. After the move Chokhmah holds nothing. The
   failing case moves from Hod to Chokhmah; it is not cured.
2. **The data is Chokhmah's kind.** By this seat's own test (tree-council-3, Q4) the Babylonian
   reading is a chart computation from the birth record and an ephemeris, the same kind as Jyotish,
   and the chart computation is Chokhmah's Beriah work (tree-council-2, §3). It is not the person's
   words, which is what Hod was placed for.
3. **Two inputs leave the paths.** The graph edges `input -> babylonian` and `about_you -> babylonian`
   lie on path 11, He, Keter–Chokhmah. Keter has no channel to Hod (Pardes 7:1: Keter's three lines go
   to Chokhmah, Binah and Tiferet). Both would have to be re-marked `off-path`. `audit.py` counts
   off-path edges from the stored `path` field and does not test it against the stations, so the
   audit would keep printing 46 unless that is done by hand. Done honestly, the count becomes 48 (21
   tracked). The chart take's pointer to the `subject.birth` observation (TC3-4 as corrected) would
   then be read across a pair with no channel.
4. **The one-vessel behaviour is split across two spheres.** The shared weight, the sky's choice and
   the body-row stand-in would each combine a Chokhmah vessel with a Hod vessel. These are made at
   Da'at (measure) and Malkhut (after the gather), so no feed rises. But the basis text "the
   birth-chart (Chokhmah) weight" would be false, and either the head (Chokhmah) zone goes dark for a
   date-only person (stand-in moved to the journal row) or a Hod reading keeps lighting Chokhmah's
   zone (stand-in kept).

**What would change.**

- `tree.json`: `namespace_stations.babylonian` = `hod`; graph node `babylonian` station `hod`; design
  edge `babylonian -> tiferet.relay` on 14 replaced by `babylonian -> yesod.gather` on 22; path 11's
  feed list loses `input -> babylonian`; the two graph edges re-marked `off-path`; the Hod placement
  row and `sefirot` lists. With only the namespace edited, the audit prints "INTEGRITY: 1 problem(s) …
  namespace babylonian: graph node at chokhmah, ruling.namespace_stations says hod". With the node and
  the design edge also edited it prints OK (scratch run).
- Route stamps: every `babylonian.*` key goes from `chokhmah, 14 9 10, Chet Resh Tav` to `hod, 22 10,
  Qof Tav` (scratch run of the audit's routes table). The relay no longer forwards it
  (`relay_namespaces` keeps only stations whose route passes Resh); the gather adds it in its
  lower-stations step (`LOWER` includes `hod`).
- Golden file and tests: `modules/descent/tests/fixtures/gathered_routes.json` holds 96 `babylonian.*`
  entries with `"chokhmah", [14, 9, 10]`; `modules/descent/tests/test_descent.py` asserts
  `station == "chokhmah"` twice.
- Registry: `axes.json` module row `babylonian` (`chokhmah`, `14 9 10`) is overwritten from `tree.json`
  at the next `sync`; the station occupant texts of Chokhmah and Hod.
- `essence.md` §2.3 and Appendix A: Chokhmah's worked-out keys 24 → 13, Hod's 2 → 13, passage 14 Chet
  → 22 Qof for 11 rows.
- Gather contract, BOTH CHARTS step: still true in words, but the two readings arrive by different
  routes.
- Polar: none (no polar line uses Babylonian answers).
- **What a person sees:** nothing in values, insights, write-up or sky, if the weights and stand-in are
  kept. If the stand-in follows the reading to Hod, a date-only person's head zone dims and their left
  leg lights; the sample scene `sample_babylonian_only` would change.

### (b) The AACS moves from Yesod to Hod

**Verdict: complies under a named arrangement:** *Hod holds what the person states outright about
themself in one stroke, the AACS's six direct ratings of their place on the masculine–feminine line,
beside their chats and journal; Yesod keeps the image: the TMF polarity, the stages and the type.*

**For it.**

1. **Yesod is left whole.** The AACS has no data tie to the Anima / Animus module: no shared input, no
   ask-once or merge overlap ("the one registry group that names the AACS … is `ask_both` and not
   compared", `docs/modules/aacs.md`), no remap, no feed. The owner ruled them separate surfaces
   (statement 13). Anima / Animus keeps all three of its reads.
2. **Nothing flows up or sideways.** The AACS's one reading, `aacs.continuum`, is made from its own six
   answers (`essence.md` Appendix A). It leaves Hod by Qof, downward, beside intake and journal. Its
   readers are the insights (`AACS-SIDE`) and Da'at's measure, both lawful.
3. **The one place it meets Yesod's data is a downward union.** The polar MF line holds 6 Anima /
   Animus items and 5 AACS items (`modules/polar/data/key.json`). After the move MF becomes a
   cross-sphere line: a Hod share leaving by Qof and a Yesod share made inside Yesod, pooled at the
   Yesod gather, exactly as TC3-6 and TC3-7 rule for the other cross-sphere lines.
4. **It changes the least.** No input moves on or off the paths (`input -> aacs` is off-path today and
   stays so). The relay is untouched. No feed, letter binding, sky key or golden file holds an `aacs`
   route (checked: no binding uses `aacs.*`; `gathered_routes.json` holds no `aacs` key; none of the
   four committed visualizer samples holds an `aacs` value).
5. **It cures the double the owner's words already separate,** and keeps the double they join
   (§2).
6. **The astral triad gains a theme**, as an observation, not a ground: Netzach (SOI-R: what is done
   and desired), Hod (AACS: where the person places themself), Yesod (Anima / Animus: the image) are
   three surfaces of one matter, joined by Mem, Qof and Tzadi.

**Against it.**

1. **Kind.** The AACS is a rating scale, not words, and Hod was placed for "words as words". By its
   name and construct ("Anima-Animus Continuum Scale", one masculine–feminine continuum) it sits close
   to what the first council placed at Yesod ("the covenant of union of male and female",
   `sefirot.yesod.basis`). The arrangement has to be named because it reads Hod as the station of the
   person's own outright statement, not only of their writing. That reading is mine; the textual case
   for or against it belongs to the scholars' seats.
2. **It is not a guarantee.** A person chooses exams (`server/examrunner/runner.py` checks requested
   exams against `exam_ids()`); the AACS is its own six-item exam. A person who takes no AACS and
   writes nothing still has an empty Hod. It is far more likely to be filled than the journal, whose
   daily loop is not built.
3. **It makes Hod hold three namespaces.** Intake and journal are optional; the AACS is the one a person
   fills by answering.

**What would change** (the full list is §5).

- `tree.json`: `namespace_stations.aacs` = `hod`; graph node `aacs` station `hod`; design edge
  `aacs -> yesod.gather` path `internal` → 22. With only the namespace edited the audit prints
  "INTEGRITY: 1 problem(s) … namespace aacs: graph node at yesod, ruling.namespace_stations says hod".
  With the node and design edge edited it prints "INTEGRITY: OK" and "DESIGN …: OK", and the off-path
  count stays 46 (scratch run).
- Route stamp: `aacs.*` from `yesod, 10, Tav` to `hod, 22 10, Qof Tav` (scratch run).
- **What a person sees:** no value, insight text or write-up changes. Three things can show: the
  route recorded with the `AACS-SIDE` insight's input; the MF line's "where made" label in the
  explorer; and, only if the body-row stand-in of §5 is adopted, the Hod zone of the scene and the Hod
  ring of the tree view, which light for a person who took the AACS and wrote no journal.

### (c) An instrument that now sits inside another module becomes Hod's

The instruments inside other modules are the exam definitions in `modules/exams/defs/` whose `module`
is not their own id: `pasq`, `pasqb` and `pas_wechsler` (module `pas`, Binah); `paibor` and
`borderline_pas` (module `borderline`, Tiferet; `borderline_pas` holds PAS parts `pasqc`, `pasqbs`, the
perspective-under-arousal part `ptarousal` and Borderline blocks); `type_modes` (module `anima_animus`,
Yesod).

**Verdict: deviates, for each.**

- **`type_modes`** (the eight Jungian type modes, 24 items, `anima_animus.type.*`). The strongest of
  the set, because it is a separate block. But it is one of the Anima / Animus module's three reads,
  and the module's point is that "the least-deployed (inferior) function is the one that carries the
  anima/animus" (`docs/modules/anima-animus.md` §3; "Type says through which function the figure
  speaks"). Taking it away leaves Yesod's reading incomplete: the carrier of the operative figure
  would need a Hod value. That would flow downward on Qof, so it does not rise, but it breaks "every
  reading under the module whose data it comes from" and statement 19. The keys would also have to be
  renamed out of `anima_animus.*`, so old takes need a read-forward. The instrument is a draft ("The
  SL-TDI item set is not yet in hand", same).
- **`paibor`** and the Borderline blocks of **`borderline_pas`**. The coordinate reads the PAI-BOR
  features inside Tiferet at M2 (`essence.md` §2.3). At Hod they would rise from Hod to Tiferet on
  Ayin. That is the direction the owner removed for SOI-R and Anima / Animus (statement 17).
- **`pas_wechsler`**, **`pasq`**, **`pasqb`**, and the PAS parts of `borderline_pas`. PAS's readings
  (contact, compensation, digit symbol, regression) are made from them; at Hod, Binah's readings would
  depend on a sphere below it. Rising. Binah would also lose its essence.
- **`ptarousal`** feeds Chesed's perspective-under-arousal reading; the same objection.

### (d) The person's written explanations of conflicting answers, taken in at Hod as their own words

**Verdict: complies under a named arrangement:** *an explanation is the person's own written word,
kept in Hod's working store as the journal entries are; Da'at reads it when it opens Hod's vessel, for
measure only.* It does not, alone, meet "Hod cannot be empty".

**For it.** Of every candidate this is the closest to Hod's kind: free text the person writes about
themself. This seat already grouped "an explanation or a journal entry" as feedback of one kind
(tree-council-2, §3), and so did the first council ("Or chozer is feedback: retakes, divergence
explanations, the journal", `council/resolution.md`, the descent table). Da'at reading Hod for measure
is ruled lawful (TC3-3).

**Against it.**

1. A person has explanations only when two answers conflict and they choose to write. Many will have
   none.
2. Today the explanation is stored inside Da'at's own session record, on the divergence it explains
   (`modules/consistency/check.py` writes `"explanation"` on each divergence; the server's
   `POST /api/exam-sessions/<id>/explanations`). It is read by the fidelity measure
   (`fidelity.py`, the `explained_factor`), by two insight rules (`unexplained()` in `rules/data.json`
   and `rules/cross.json`) and by the write-up's consistency template. Moving it means a join between
   Da'at's divergence and Hod's text in each of those readers, and old explanations stay in the old
   records (append-only), so for old data there would be two homes unless they are read forward.
3. The ruled descent places "divergent answers and their explanations, kept" with "the light kept in
   Yesod" (`tree.json` `ruling.descent`). That is a correspondence of stages, not a station, but it
   should be restated if they move.

**What a person would see:** nothing, if the joins are made correctly.

### (e) Hod keeps intake and journal only, and something guarantees they are never empty

**Verdict: deviates as the answer to statement 21.**

**For it.** No tree data changes. Hod stays as the first council placed it. Hod's essence stays the
counts of the page (TC3-5).

**Against it.** Only a required written entry would guarantee a non-empty Hod, for example a first
journal line before the exams. That would add a step the owner has not asked for, and the owner's own
words assume there may be "no journal entries" and ask for "something else". The daily loop that would
produce entries is planned, not built (`docs/audit/loop-council/`). Until then, nothing in the code
guarantees an entry.

### (f) Other candidates

- **(f1) Only the Babylonian omens move to Hod** (`babylonian.omens`, a lookup of the stored positions
  in `modules/babylonian/data/omens.json`). **Deviates.** The reading is made from Chokhmah's essence;
  at Hod it would read another sphere with no channel between them (Chokhmah's lines are He, Shin,
  Gimel, Zayin and Chet). It also splits one module across two spheres.
- **(f2) The "About you" givens are read at Hod.** **Deviates.** They are Keter's (`subject.*`); Keter
  has no channel to Hod; storing them at Hod would be a second copy, which TC3-11 refuses.
- **(f3) The observer ratings of polarity** (the drafted observer form, `anima_animus.polarity.observer`:
  another person's words about the subject). **Deviates for now.** It is drafted, needs a second
  person, and would take a part out of Yesod's polarity read.
- **(f4) Leave Hod empty and draw it as present at zero.** **Deviates.** It answers the diagram, not the
  owner: "hod cannot be empty".

### Summary

| Candidate | Verdict | Hod filled for | Sphere left whole | Up or sideways flow | Person sees |
| --- | --- | --- | --- | --- | --- |
| (a) Babylonian → Hod | deviates | anyone with a birth date | no: Chokhmah empty without birth time | none; 2 inputs leave the paths | nothing, or head zone dims for date-only |
| (b) AACS → Hod | complies under a named arrangement | anyone who takes the AACS | yes | none | route label, MF label; Hod zone if stand-in adopted |
| (c) type_modes, PAS forms, PAI-BOR, parts | deviates | varies | no | rising, or a split module | — |
| (d) explanations → Hod | complies under a named arrangement | only those who explain | yes | none (Da'at reads for measure) | nothing |
| (e) guarantee journal | deviates | only if writing is forced | yes | none | an added step |
| (f1)–(f4) | deviates | — | — | off-path or a copy | — |

---

## 4. Recommendation: one arrangement of the whole tree

**Move the AACS to Hod (candidate b), under the named arrangement above. Keep the Babylonian reading at
Chokhmah. Do not move the explanations now.** Adopt the one measure change that makes Hod visibly
filled: the AACS stands in for the journal row of the body, as the Babylonian reading already stands
in for the Jyotish row.

Why this one, on the data: it is the only candidate that fills Hod without emptying another sphere for
some person, it cuts no data tie, it moves no input on or off the paths, it adds no upward or sideways
flow, and its one meeting with Yesod's data (the MF line) becomes a pooled union at the Yesod gather,
which the third council already ruled for 15 lines. It follows the owner's own words: statement 13
separates the AACS from the Anima / Animus form; D7 joins the two charts.

**Every sphere's occupants after it:**

| Sphere | Pillar | Occupants |
| --- | --- | --- |
| Keter | middle | the givens: "About you" and birth data (`subject.*`) |
| Chokhmah | right | Jyotish and the Babylonian reading (`jyotish.*`, `babylonian.*`) |
| Binah | left | PAS (`pas.*`) |
| Da'at (uncounted) | middle | the consistency check and the fidelity measure (`consistency.*`, `clarity.*`) |
| Chesed | right | QCAE (`qcae.*`) |
| Gevurah | left | RAADS-R (`raadsr.*`) |
| Tiferet | middle | Borderline (`borderline.*`, statement 17) and the relay |
| Netzach | right | SOI-R (`soir.*`) |
| **Hod** | left | **the AACS (`aacs.*`)**, chat intake (`intake.*`), the journal (`journal.*`), the text analysis when built |
| Yesod | middle | Anima / Animus (`anima_animus.*`) and the gather |
| Malkhut | middle | the outputs: scene, write-up, insights |
| the letters / the vessels | — | the symbol lexicon / the Universal Profile store |

**Balance after it,** by the four tests of §1:

1. *No sefira empty for a person who gives a birth date and takes the exams.* Chokhmah is filled by
   the Babylonian reading even without a birth time; Hod by the AACS even without a journal. A person
   who skips the AACS and writes nothing still has an empty Hod; nothing short of a required step
   closes that.
2. *Each side pillar holds a reading on each of its three spheres.* Right: Chokhmah, Chesed, Netzach.
   Left: Binah, Gevurah, Hod. Modules a person fills by answering or by giving a birth date: right
   four (two at Chokhmah), left three, plus intake and journal on the left. The importance weights do
   not change; grouped by pillar they become right 0.336 (0.134 + 0.106 + 0.096), left 0.396 (0.173 +
   0.106 + 0.077 + 0.04), middle 0.268 (0.134 + 0.134). Today the left is 0.356 and the middle 0.308.
3. *What remains doubled: Chokhmah.* That is acceptable on the data because the two charts already
   behave as one vessel: one input, one shared weight, one sky, one body row, ruled "complement" by the
   owner (D7). Hod holds three namespaces, but intake and journal were placed together as one occupant
   by the first council, and the AACS is the only one a person fills by answering. Da'at's two
   namespaces are one screen and its output. Malkhut's nine are ruled one stage. Audit finding 2 should
   be restated to say so, since its evidence ("Every module has a station of its own") is out of date.
4. *Nothing flows up or sideways.* Checked in §3 (b).

**Open points resolved in line with the owner's statements.**

- *Which double to undo:* the one statement 13 separates (AACS), not the one D7 joins (the charts).
- *Whether Hod's emptiness should show:* statement 21 says it cannot be empty, so the body stand-in is
  adopted and the Hod ring reads the AACS too.
- *Explanations:* not moved. Statement 19 keeps the original essence unless contact is needed; moving
  them changes three readers and gives old explanations two homes, for an occupant many people never
  fill.
- *Weights:* unchanged. No statement asks for a new weight, and statement 14's AACS weight (0.04) was
  set for what the AACS reveals, not for where it sits.

---

## 5. What the move changes on the tree

For the recommended move of `aacs` from Yesod to Hod, from the committed code.

**On the tree itself.**

- **Route to Malkhut:** from Tav alone (10; Yesod's own) to Qof then Tav (22, 10), the same route as
  intake and journal. Letters `Tav` → `Qof Tav`.
- **Channel down (the essence design's passage):** `aacs.continuum` from "Yesod, 10 Tav" to "Hod,
  22 Qof" (`essence.md` Appendix A).
- **Letter and planet bindings:** no symbol binding uses an `aacs.*` key, so the letter layer does not
  change. Qof is a simple letter (Pisces, `paths[22].sy_attribution`); Tav is a double (Moon). No
  planet binding goes by the AACS today.
- **Input route (decision 4, still open):** `input -> aacs` stays off-path. If decision 4 is taken as
  option A, the AACS's label is Bet then Ayin (`[4, 20]`), as for intake and journal.
  `ruling.proposals.input_routes.routes` has no `aacs` entry today at all (it predates the AACS); one
  would be added.
- **Feeds and design edges:** one design edge changes: `aacs -> yesod.gather`, path `internal` → 22.
  No feed into or out of the AACS exists, so none moves.

**In `tree.json`.** `ruling.namespace_stations.aacs` = `"hod"`; `graph.nodes[aacs].station` = `"hod"`
(its label "beside the TMF" restated); the design edge above and its note; the Hod row of
`ruling.placements` gains `aacs` in its occupant text (the row count stays 13, which `audit.py`
checks); `sefirot[hod].ratified.assigned` gains `aacs.*`; finding 2's evidence restated (§4). The
graph edges `aacs -> profile`, `aacs -> fidelity` and `aacs -> insights` keep their paths (vessel write,
off-tree, 10).

**`audit.py` and its verdict line.** No code change. After the three edits the audit prints
"INTEGRITY: OK" and "DESIGN …: OK"; its routes table shows `aacs | hod | 22 10 | Qof Tav`; off-path
edges stay 46 (scratch run). Tests that pin the old station: `modules/structure/tests/test_audit.py`
line 42 (`nodes["aacs"]["station"] == "yesod"`) and
`modules/profile/uprofile/tests/test_registry.py` line 101 (`("yesod", 6)`).

**The registry.** `registry/axes.json` module row `aacs` (`"station": "yesod"`, `"route": "10"`) is
overwritten from `tree.json` at the next `sync` (`registry.py`, "A module's station and route come from
tree.json's ruling"), so the stored module row in the profile database becomes `hod`, `22 10`. The
station occupant texts of Hod ("intake: chat and journal") and Yesod should name the AACS where it now
is. No observation carries a station, so no stored value changes.

**The gather.** Table-driven: `route_for_key` stamps the new route. `LOWER` already holds `hod` and
`yesod`, so the AACS is still added in the gather's lower-stations step; the relay does not see it,
before or after. BOTH CHARTS is untouched. The route stamp the insights record with `AACS-SIDE`'s input
changes.

**Clarity, weights and the fidelity measure.** `importance_weights.aacs` stays 0.04; the fidelity
measure is per module and does not change. The basis text of the AACS entry in `clarity.json` ("a
separate module at Yesod beside the TMF") is restated. **The one measure change recommended:**
`tables.body.row_stand_in` gains `"journal": ["aacs"]`. `row_fidelity` takes the higher of the row's
own fidelity and its stand-ins' (`fidelity.py`, `row_fidelity`). For a person with an AACS take and no
journal, the journal row's fidelity rises from nothing to the AACS's. That row owns the Hod zone
(`left_leg`, 0.68) and has shares in `face` (0.3387) and `feet` (0.2107). For a person with a journal,
the row keeps the higher of the two.

**The polar lines.** `modules/polar/data/lines.json` MF: `spheres` `["Yesod"]` → `["Hod", "Yesod"]`;
`made_at` follows the build rule (`build_data.py`: `"Da'at"` for a line whose spec says so, else
`"read time"`), so `docs/design/polar-spec.json`'s MF entry and `docs/design/polar-scripts/fmap.py`
(`'aacs': 'Yesod'`) change with it. The position's number does not change: MF is a `signed_mean`, and
TC3-7's shares carry the sums and counts, so pooling a Hod share and a Yesod share gives the mean over
the same items (an inference from the rule's kind and the share contents; `score.py` uses `made_at`
only as a label). In `essence.md` §2.3 MF moves from the one-sphere list ("inside Yesod (MF, DRAW,
FACE)") to the cross-sphere list: by my count 6 one-sphere lines become 5, 15 pooled become 16, and two
shares are added.

**The essence design.** `essence.md` §0.2 (Yesod row, Hod row), §1.1 counts row "aacs (Yesod)", §1.3
row "Yesod (`aacs`)", §2.3 (Hod 2 → 3 worked-out keys, Yesod 35 → 34) and Appendix A's one row.

**The insights, write-up and skybox.** `AACS-SIDE` reads `aacs.continuum` from the gather; its text is
unchanged and `keys.py`'s check that the key has a route still passes. The write-up has no AACS
template. The skybox reads no AACS key.

**Stored data and golden files.** None. `aacs.*` keeps its name; no stored observation carries a
station or route; `gathered_routes.json` holds no `aacs` key; none of the four committed visualizer
samples holds an AACS value, so their scenes do not change even with the stand-in.

**Documents that name the station** (other workflows' or the owner's to edit): `docs/modules/aacs.md`
("Station: Yesod, beside the Anima / Animus module"); `tree-of-life.md` §3.1 and §6; the station lists
in `tree-decisions-explained.md`.

**What a person sees differently.**

1. With the stand-in: a person who took the AACS and wrote no journal sees the Hod part of the figure
   hold instead of melting, and small rises in the face and feet zones. A person with a journal sees
   no change unless their AACS fidelity is higher than their journal's.
2. The prototype's tree view (`ui/prototype/js/app.js`, `tree()`) labels Hod "Chat + journal" and draws
   its ring from the journal alone. It would name the AACS and draw the ring from the higher of the
   two. (That view still draws the Golden Dawn lines, including Hod–Malkhut; that predates this
   matter.)
3. The explorer shows the MF line as made from two spheres.
4. Values, insight texts, the write-up and the sky do not change.

---

## 6. Departures found on the way

1. **Audit finding 2 is out of date.** Its evidence says "Every module has a station of its own";
   Chokhmah and Yesod each hold two (§2).
2. **The two doubles have no council placement row.** `ruling.placements` names Jyotish alone at
   Chokhmah and Anima / Animus alone at Yesod (§2).
3. **`audit.py` does not test a graph edge's stored path against its stations.** Under candidate (a)
   the audit would keep printing 46 off-path edges with two false `path: 11` entries. Design edges are
   tested; graph edges are not. Offered as an observation, not added.
4. **`ruling.proposals.input_routes` has no AACS entry** (it lists qcae, raadsr, soir, intake, journal
   and anima_animus).
5. **The polar data writes `made_at: "Da'at"` for every cross-sphere line,** while TC3-6 rules them
   pooled at the Yesod gather. Not this council's matter; noted because the MF line would join them.
6. **The prototype's tree view is hard-coded** and does not draw the Babylonian reading or the AACS at
   all (`app.js`, `tree()`).

---

## 7. Where I am unsure, and what would settle it

- **U1. Whether a birth date is required.** The comparison of (a) and (b) for "never empty" turns on how
  many people give a date and how many take the AACS. I found the prototype sends a person to the birth
  page first (`live.js` line 78), but I did not find a rule that the date is required. *Settled by:*
  the owner, or the server's account flow.
- **U2. Whether the AACS is in every person's battery.** A person picks exams; the AACS is "always
  asked" only in the sense that it is never merged with the TMF (`docs/modules/aacs.md`). *Settled by:*
  the battery the live prototype offers by default.
- **U3. Whether Hod may be read as the station of the person's outright statement.** That is the named
  arrangement of (b). It is a reading of Hod's kind, and the tradition's case belongs to the other two
  seats. *Settled by:* those seats and the owner.
- **U4. Whether the owner wants the stand-in.** It is the only change a person sees in the scene. If
  refused, Hod is filled on the tree and in the gather, but the Hod zone stays dark without a journal.
  *Settled by:* the owner.
- **U5. The essence build now in the working tree** may change how the gather and the readings are
  called. I read only the committed code. The move is a change to `tree.json` and the tables that read
  it, so I expect it to hold, but the scratch audit runs are against the committed `audit.py`.
  *Settled by:* running `audit.py` and the descent and registry tests after that build lands.
- **U6. The tradition beyond the rulings.** I cited only texts the earlier councils confirmed (Pardes
  7:1, 7:3; Sifra di-Tzniuta 2:3; EC 8:4, 9:8 through `tree.json`) and only for what they read them
  for. *Settled by:* the scholars' seats.
