# Resolution of the fourth Tree of Life council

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
(statement 19); "ensure compliance with that style of kabbalah and sefirot" (statement 20, item 3);
"AACS is direct. they expose different surfaces" (statement 13).

**Decided by delegation (statement 21).** The owner handed the choice to the council: "auto resolve
open points in line with my sensibilities". So this council decides. It does not hand the choice back.
The council weighed, in this order: the owner's words, then the project's earlier rulings, then the
weight of the seats.

**How the owner reverses it.** Say "Babylonian back to Chokhmah". The builder then undoes the list in
"The changes to make" item by item, and Hod is again empty for a person who uploads nothing.

The machine copy of the rulings is [`rulings.json`](rulings.json).

**Corrected after verification (2026-12-13).** Two verifiers tried to refute this resolution and to
break its list of changes against the code. The decision stands: the Babylonian reading moves to Hod.
Some of the reasons given for it were wrong or overstated, and the list of changes would have failed
two test suites. The corrections are in the section "Corrections after verification" (C4-1 to C4-23).
The rulings TC4-1 to TC4-11 are kept as first written, each with a note that points to its
correction. Four sections were rewritten to match the corrections, and each says so: "For the owner",
"What a person will see differently", "The changes to make" and "Questions for the owner".

---

## For the owner

*Rewritten after verification, 2026-12-13. The first version said the move makes three modules on
each side pillar. That is true only if the chat intake is left out of the count. It also left
Chokhmah's part of the figure dark for some people. See C4-1 and C4-2.*

**Your question: which sphere is doubled up?** Two spheres hold two modules each. **Chokhmah** holds
Jyotish and the Babylonian reading. **Yesod** holds Anima / Animus and the AACS. Before this council,
no tree council had ruled on where either second module sits (TC4-2, C4-11).

**What the council decided.**

- **The Babylonian reading moves from Chokhmah to Hod** (TC4-3). The server runs it on every birth
  date it is given. So Hod holds a reading for anyone who gives a birth date, on a server where the
  Babylonian engine is set up.
- **Why this move and not the AACS.** You asked which sphere is doubled, right after "the tree must be
  balanced". Chokhmah's double sits on the right pillar and weighs that side down. Yesod's double sits
  on the middle line and tips neither side. Moving the Babylonian reading takes the double off the
  right pillar and fills Hod. Moving the AACS fills Hod but leaves Chokhmah doubled (C4-1, C4-5).
- **What "balanced" comes to, person by person** (C4-1).
  - A person who gives a full birth record (date, time and place), takes the exams and uploads
    nothing: each level holds one module on the right and one on the left. Jyotish against PAS, QCAE against RAADS-R,
    SOI-R against the Babylonian reading.
  - The same person after uploading chat or journal writing: Hod holds that writing as well, so the
    lowest level holds one module against two. This happens whichever module goes to Hod, because your
    words keep the journal at Hod and ask for "something else" only "if there are no journal entries".
  - A person who gives a birth date but no time or place: Jyotish cannot run, so nothing is stored at
    Chokhmah. Under the AACS move this person would have been the balanced one.
- **Chokhmah's part of the figure stays lit for a person with no Jyotish chart** (C4-2). The
  Babylonian reading keeps standing in for Jyotish in the figure, as the approved plan "Babylonian sky
  backup for Jyotish" made it. It now also stands in for the journal in Hod's part of the figure.
- **Hod keeps the chat and journal intake** beside the Babylonian reading (TC4-6).
- **Yesod stays doubled, and may** (TC4-5). It is on the middle line, so it tips neither side. Both of
  its modules read the masculine–feminine line, which is Yesod's own matter.
- **The explanations of conflicting answers stay with the consistency check** (TC4-7).
- **Nothing flows up.** The birth date now reaches Hod with no ruled channel. When the input labels of
  decision 4 are applied (owner-delegation point T9), it is labelled Bet then Ayin, both downward, as
  the chat intake is (TC4-9, C4-6).

**Where Hod is still empty** (C4-9). Hod still holds nothing for a person who gives no birth date and
uploads nothing. The exams can be reached without birth data. It is also empty on a server where the
Babylonian engine is not set up, and when a run of the engine fails. The AACS move would have left a
similar gap: anyone who skips the AACS.

**What you will see.** For a person with a Babylonian reading and no journal, Hod's part of the figure
(the left leg, and Hod's shares of the face and feet) now lights from the Babylonian reading. Every
other part of their figure brightens a little, and the left leg becomes the last part to melt.
Chokhmah's part lights as it does today, with the same small rise. A Babylonian value's stamp in the
gather and in the explain view says Hod, Qof, Tav. Values, insight texts, the write-up, the sky and
the overall clarity do not change. The full list is in "What a person will see differently".

**Questions for the owner.** Three. They are at the end, each with the answer the council has assumed.

---

## 0. The tree as it stands (checked)

This section reports the files. Nothing in it is new. Files were read as committed
(`git show HEAD:<path>`), because another workflow has unfinished edits under `modules/`, `server/`
and `ui/`.

### 0.1 Who sits where

From `modules/structure/tree.json` `ruling.namespace_stations`, `ruling.placements` and
`ruling.routes`:

| Sphere | Pillar | Holds today | Route to Malkhut |
| --- | --- | --- | --- |
| Keter | middle | `subject.*`: "About you", birth data | Bet 4, Resh 9, Tav 10 |
| Chokhmah | right | `jyotish.*`, `babylonian.*` | Chet 14, Resh 9, Tav 10 |
| Binah | left | `pas.*` | Yod 16, Resh 9, Tav 10 |
| Da'at (uncounted) | middle | `consistency.*`, `clarity.*` | Bet 4, Resh 9, Tav 10 |
| Chesed | right | `qcae.*` | Lamed 17, Resh 9, Tav 10 |
| Gevurah | left | `raadsr.*` | Nun 18, Resh 9, Tav 10 |
| Tiferet | middle | `borderline.*`, and the relay | Resh 9, Tav 10 |
| Netzach | right | `soir.*` | Tzadi 21, Tav 10 |
| Hod | left | `intake.*`, `journal.*`, the planned text analysis | Qof 22, Tav 10 |
| Yesod | middle | `anima_animus.*`, `aacs.*`, and the gather | Tav 10 |
| Malkhut | middle | `insights.*` and the scene namespaces, the write-up | |

The facts in the task text check out, with two corrections below.

- **Hod for most people.** The intake reads a chat export or journal writing that the person uploads
  (`docs/modules/intake.md` §9). The exams in `modules/exams/defs/` belong to aacs, anima_animus,
  borderline, pas, qcae, raadsr and soir. None belongs to intake or journal. A person who uploads
  nothing gives Hod nothing.
- **What a person sees of an empty Hod.** Hod's part of the figure is the `left_leg` zone. Its only
  owner is `journal` (`modules/visualizer/maps/clarity.json`, `tables.body.zone_defs.left_leg`). With
  no journal its fidelity has nothing to draw on. The prototype's tree view draws Hod's ring from the
  journal alone (`ui/prototype/js/app.js`, `tree()`).

### 0.2 Two corrections to the task text

1. **Hod's channels.** The task named them Mem, Ayin, Peh and Resh. Those are the Golden Dawn letters.
   On the project's Ari tree (`tree.json` `paths[]`) Hod's channels are **Mem 3** (Netzach–Hod),
   **Peh 8** (Gevurah–Hod), **Ayin 20** (Tiferet–Hod) and **Qof 22** (Hod–Yesod). Only Qof leads down.
   All four seats made this correction. The letters are derived (`letter_derived`, ratified decision 5).
2. **Hod's planet.** No ruling gives a planet to a sphere. The seven planets sit on the seven double
   letters (ratified decision 2). "Mercury" for Hod is the Golden Dawn table, a correspondence only.
   This resolution rests nothing on a sphere's planet.

### 0.3 How the two second modules got there

- **Babylonian at Chokhmah:** set by a build commit, `bbd5b2c` (2026-12-10), "Babylonian namespace at
  Chokhmah". The Babylonian council's design paper wrote "fit with the architecture (station Chokhmah,
  D7)" as its remit (`babylonian-council/design.md`, opening). Its resolution ruled colours, creatures,
  the date frame and confidence, not a station. `sefirot[chokhmah].ratified.assigned` is still
  `["jyotish"]`.
- **AACS at Yesod:** set by the instrument council's change list, "`tree.json` (`aacs` at Yesod)"
  (`instrument-council/resolution.md`). Its seats were psychometrics, systems and vision. None weighed
  the sefira.
- **The first audit's test of double occupation** found "No module shares a station"
  (`tree-of-life.md` §3.2). That was before either second module existed.

---

## How the council ran

Four seats each wrote a paper. The chair read each in full and checked their claims against the files
named in "What was read".

| Seat | Paper | Recommends |
| --- | --- | --- |
| Classical Lurianic (L) | [`classical-lurianic.md`](classical-lurianic.md) | Babylonian to Hod |
| Kircher-Hermetic (K) | [`kircher-hermetic.md`](kircher-hermetic.md) | AACS to Hod, explanations to Hod |
| Jungian-alchemical (J) | [`jungian-alchemical.md`](jungian-alchemical.md) | AACS to Hod |
| Systems designer (D) | [`systems-designer.md`](systems-designer.md) | AACS to Hod, with a body stand-in |

Three seats recommend moving the AACS. One recommends moving the Babylonian reading. The council
decides for the Babylonian reading and overrules three seats. The reason is the owner's words, which
rank above the weight of the seats. All three seats that chose the AACS wrote that if the owner means
equal weight on the two side pillars, only the Babylonian move gives it (K §7, J §6 question 1, D §4
test 2). The council reads the owner's words that way (TC4-1).

*Corrected in C4-3: the last two sentences misreport the three seats. K and J wrote about a count, not
weight, and kept their dissent. D §4 test 2 says nothing of the kind.*

## What was read

- **The tradition.** No text was re-read for this resolution. Every citation of the tradition below
  rests on a reading the first council confirmed (`council/resolution.md`, table of sources) or on a
  seat's own earlier reading, and says which.
- **The project's files**, read or run by the chair: the four seat papers; `docs/VISION.md` statements
  1, 6, 13 and 16 to 21; `tree.json` (`meta.ratified_decisions`, `sefirot`, `paths` 4, 9, 10, 11, 14,
  20, 22, `graph`, `findings`, `ruling`); `audit.py`; `council/resolution.md` (table of sources,
  placements); `tree-council-2/resolution.md` ruling 1; `tree-council-3/resolution.md` (§0.2, "For the
  owner", TC3-1 to TC3-5, TC3-28, C3) and `rulings.json`; `tree-of-life.md` (ratified decisions, §3.2,
  §6); `babylonian-council/design.md` (opening); `instrument-council/resolution.md`;
  `docs/modules/babylonian.md` and `jyotish.md`; `docs/design/essence.md` (§1.1, §1.3, §2.3,
  Appendix A); `docs/ARCHITECTURE.md`; `docs/system-map.html`; `docs/PRD.md` (the station table);
  `clarity.json` (`tables.body`, `shared_weight`, `importance_weights`); `fidelity.py`
  (`row_fidelity`, `CHART_READINGS`); `descent/gather.py` (`LOWER`, `relay_namespaces`);
  `server/examrunner/pipeline.py` (the birth step); `registry/axes.json` (stations, the babylonian
  module row); `docs/design/polar-spec.json` (the spheres of every line); the symbol lexicon (no
  binding reads a `babylonian.*` key); the tests and golden files named in "The changes to make".
- **Run.** `audit.py` on the committed `tree.json`, then on a scratch copy with the move made (five
  edits: the namespace station, the graph node, the design edge, the two input edges re-marked
  off-path, and He's feed list). Both print "INTEGRITY: OK" and "DESIGN ...: OK". After the move:
  off-path edges 48 (21 in tracked documents), up from 46 (19); the routes table shows
  `babylonian | hod | 22 10 | Qof Tav`; He's feed column shows `input -> jyotish`. The scratch files
  are under `/tmp/claude-0/s/459751242621/scratchpad/balance/tc4/`.

---

## Rulings at a glance

"named" = complies under a named arrangement.

| Ruling | Question | L | K | J | D | Ruling |
| --- | --- | --- | --- | --- | --- | --- |
| TC4-1 | What balanced means | pairs, no empty sphere | no count; one body per sphere | no count; one content per sphere | spheres held, not counts | **one against one at each level, no empty sphere, the middle may hold more** (K, J, D overruled on count) |
| TC4-2 | Which spheres are doubled | Chokhmah, Yesod | Chokhmah, Yesod | Chokhmah, Yesod | Chokhmah, Yesod | **Chokhmah and Yesod** |
| TC4-3 | Babylonian to Hod | named | deviates | deviates | deviates | **named; decided** (K, J, D overruled) |
| TC4-4 | The other candidates | AACS deviates | AACS named | AACS named | AACS named | **each refused** (K, J, D overruled on the AACS) |
| TC4-5 | Yesod stays doubled | acceptable | (moves AACS) | (moves AACS) | (moves AACS) | **named; may stay** |
| TC4-6 | Intake and journal stay at Hod | yes | yes | yes | yes | **yes; Hod's arrangement named** |
| TC4-7 | Explanations of conflicting answers | stay | to Hod | stay | stay | **stay with Da'at** (K overruled) |
| TC4-8 | Route, channel, letters | listed | (for AACS) | (for AACS) | listed for both | **Qof then Tav** |
| TC4-9 | Feeds and edges the move would turn | listed | listed | listed | listed | **none turns upward; two leave the paths** |
| TC4-10 | Measure and the figure | stand-in goes, new left-leg share | design matter | design matter | stand-in on the journal row | **the stand-in moves to the journal row** |
| TC4-11 | Earlier rulings amended | | | | | **eight records, on statement 21** |

*Corrected after verification (2026-12-13):* TC4-1 item 2 is a reading for this decision only, and Hod
holds two modules for a person who uploads (C4-1). TC4-9's verdict is "deviates until decision 4 is
applied; then complies" (C4-6). TC4-10: the stand-in stays on the Jyotish row and is added to the
journal row (C4-2). TC4-11: ten records, no ratified decision 8 (C4-7, C4-12).

---

## Rulings

### TC4-1. What "balanced" means for this tree

*Corrected in C4-1 (the count, items 1 to 3), C4-3 (the seats) and C4-9 (item 1, where Hod is still
empty). Item 2 is the council's reading for this decision only, not a lasting rule of the tree.*

**Ruling.** The tree is balanced when four things hold:

1. **No counted sphere is empty by design.** Each holds a reading the person gives in the app's usual
   course. The owner's own words name Hod: "hod cannot be empty".
2. **Right is weighed against left at each level, one module against one.** The three levels are
   Chokhmah–Binah, Chesed–Gevurah and Netzach–Hod. So each side pillar holds three modules.
3. **The middle line may hold more than one module at a sphere.** It is the line that decides between
   the two sides and that gathers. A second module there tips neither side.
4. **Every value still descends on its route.** Nothing moves up or sideways to make a count come out,
   apart from Da'at's reads for measure, which are already ruled lawful (TC3-3).

Each module must also sit where its kind fits. Where the fit rests on a reading of the sphere, the
council names that reading as an arrangement.

**Why.** The owner wrote three sentences together: Hod is empty, "the tree must be balanced", "what
sphere is doubled up on modules?". Read together, they ask for a module to come out of a doubled sphere
so that the tree balances and Hod is filled. *Inference:* the plainest sense of "balanced" for a tree of
three pillars is that the two side pillars weigh the same. Today the right holds four modules (Jyotish,
Babylonian, QCAE, SOI-R). The left holds two (PAS, RAADS-R), plus the intake and journal only for
people who upload. The tradition's balance is also right against left, with a middle between them. The
first council confirmed: the kings broke because they were "not in lines, 'each by itself, therefore
they died'" (EC 9:8), and "before there was a balance … the first kings died" (Zohar, Sifra
di-Tzniuta 2:3). It also confirmed SY 3:1, "the tongue decides" between two palms, and put the three
mother letters on the three horizontals, the only lines that join right to left (`council/resolution.md`
§3; applying the verse to the lines is that council's inference).

**Where the seats stand.** L reads balance as right against left at each level, with no counted sphere
empty. K, J and D read it as "each pair held on both sides" and say no ruling counts modules. All three
add that if the owner means a count, only the Babylonian move gives it. The council takes the owner's
statement 21 as the ruling text on this point, and overrules K, J and D where they leave the count out.
Their other tests (one kind per sphere, nothing rising) are kept in items 3 and 4 and in the sentence
after them.

### TC4-2. Which spheres hold two modules

*Corrected in C4-11 (the third council listed both second modules as ratified, without a ruling) and
C4-1 (Hod holds two modules for a person who uploads, after the move).*

**Ruling.** **Chokhmah** (Jyotish and the Babylonian reading) and **Yesod** (Anima / Animus and the
AACS). All four seats agree.

- Neither second module was placed by a tree council (§0.3).
- These are not doubles: Hod's `intake` and `journal` (two kinds of upload read by one intake, both
  optional); Da'at's `consistency` and `clarity` (one check and its measure; Da'at is uncounted);
  Malkhut's outputs (ruled "one receiving stage", `council/resolution.md`, findings item 2).
- The exams inside modules are not doubles. Each belongs to one module (`modules/exams/defs/*.json`,
  field `module`): PAS has `pasq`, `pasqb` and `pas_wechsler`; Borderline has `paibor` and
  `borderline_pas`; Anima / Animus has `anima_animus` and `type_modes`.
- Audit finding 2 still says "Every module has a station of its own" (`tree.json` `findings[1]`). That
  is out of date. TC4-11 restates it.

### TC4-3. The Babylonian reading moves from Chokhmah to Hod

**Ruling: complies under a named arrangement. Decided by delegation (statement 21).**

*Corrected in C4-1 (reason 1), C4-2 (overruled point 5 is withdrawn), C4-5 (the AACS case), C4-6
(the birth data off the paths) and C4-8 ("the point", read as the ascendant, is an inference). The
decision stands.*

**The arrangement:** *Chokhmah holds the point of birth: the Jyotish chart, which turns on the rising
degree at the birth instant and place. Hod holds the Babylonian reading: the sky of the birth day read
by sign and by omen, with no ascendant. Hod is the station of articulated word: the omen sentences of
the birth sky, for everyone who gives a birth date, and the person's own page, when they give one. The
Babylonian reading keeps its essence, the sky's first readings (TC3-4). The birth date reaches Hod as
the other inputs below Keter reach their spheres (decision 4).*

**Why this module.**

1. **It is the only move that meets both of the owner's tests.** Chokhmah goes from two modules to
   one, and Hod from none to one. Each level is then one against one, and each side pillar holds three.
   Of every candidate the four seats weighed, no other does both (TC4-4).
2. **It fills Hod for every person who gives a birth date.** The server runs the Babylonian engine on
   every birth record, "from whatever is given (date; date and zone; date and place; date, time and
   place)" (`server/examrunner/pipeline.py`, `birth`). Jyotish runs only "when the time and the place
   are known" (same). A birth chart is at the heart of the app the owner described: "consult the
   babylonian horoscope + jyotish breakdown" (statement 1).
3. **Chokhmah's ratified basis is a point.** "The first point, the seed fixed at birth (Zohar Bereshit
   1:2; Tikkunei Zohar 17a ...)" (`tree.json` `sefirot[chokhmah].ratified.basis`; Zohar Bereshit 1:2,
   "the concealed supernal point, 'Beginning'", confirmed by the first council). Jyotish turns on a
   point: the lagna. The Babylonian horoscopes "have no ascendant" (`docs/modules/babylonian.md`,
   citing Rochberg 1998), and "No ascendant is computed" (same file). With a date only, the reading
   covers a window of up to 50 hours, not an instant (same file, "Inputs"). *Inference:* the Babylonian
   reading is not a reading of the point. The ratified station table already names Jyotish alone at
   Chokhmah (decision 4).
4. **Hod's ratified basis is articulated word.** "Hoda'ah, articulated word (Sha'arei Orah 3-4; Kircher
   p. 306 'Deus eloquiorum')" (`sefirot[hod].ratified.basis`). The Babylonian reading gives its
   meaning in omen sentences: "If a child is born when ..." (`babylonian.omens`, from
   `modules/babylonian/data/omens.json`; the `BAB-OMEN-*` insight rules). *Inference:* sentences read
   from signs fit "articulated word". This is the reading the arrangement names.
5. **Jyotish stays whole.** It keeps its namespace, its feed from Keter on He and its two feeds into
   Borderline on Chet.
6. **Nothing rises or crosses** (TC4-9). The Babylonian reading feeds no module. The Borderline
   coordinate does not read it: the owner listed its inputs as "its own readings plus PAS, QCAE,
   RAADS-R and Jyotish" (statement 17). No symbol binding reads a `babylonian.*` key. No polar line
   draws on Chokhmah or Hod (`polar-spec.json`: the lines draw on Binah, Chesed, Gevurah, Netzach,
   Tiferet and Yesod).
7. **Its essence does not change** (statement 19). The engine, its 37 stored values and its 11
   worked-out readings (as `essence.md` §1.1 counts them) stay as they are. Only the station, the route and the channel the readings
   leave by change.

**Why the three seats against it are overruled, point by point.**

- **"It is Chokhmah's kind: the natal sky"** (K, J, D). The ratified basis of Chokhmah is the point,
  not the zodiac. "The zodiac (mazzalot)" appears only in Chokhmah's as-found basis, from the Golden
  Dawn tables. K's "sphere of the fixed stars" is Kircher's heaven for Chokhmah, a correspondence.
  Chokhmah keeps a fixed-star reading in any case: Jyotish's `janma_nakshatra`. The first audit itself
  found the "given at birth" on both sides of the top level already: "inputs, Jyotish and PAS are the
  two 'given at birth' readings" (`tree-of-life.md` §3.2, "Supernal triad"). A birth reading on the
  left pillar is not foreign to it.
- **"The two charts are one body: one figure row, one weight, one gather step, D7"** (K, J, D). Each of
  these is kept where it lives. The one weight is Da'at's measure, and Da'at may read both vessels
  (TC3-3). The gather's step "BOTH CHARTS" is at Yesod, below both spheres, and stays as written. Which
  chart draws the sky is chosen in Malkhut after the gather, as D7 rules. Only the figure row changes,
  because a part of the figure shows its own sphere (TC4-10).
- **"The omens are not the person's words"** (K, J). True. The ratified basis says "articulated word",
  not "the person's own words". The arrangement names this reading, and that is why the verdict is
  "named" and not "complies".
- **"The birth data leaves its ruled channel, He"** (K, J, D). True, and accepted. It does not turn
  upward. It joins the five answer-sheet deliveries already off the paths (QCAE, RAADS-R, SOI-R,
  Anima / Animus, the intake) until decision 4 is taken (TC4-9).
- **"A date-only person sees Chokhmah dark instead of Hod"** (J, D, and L as a cost). True. The
  council holds that a dim Chokhmah is the true picture when the birth instant is not known, because
  Chokhmah is the point. The app already asks for the time: the Babylonian insights invite it
  (`NEXT-BABYLONIAN-TO-JYOTISH`), and the owner asked to "allow user to enter birth certificate
  verified time & recalculate jyotish" (statement 1). This is the one question put to the owner.
- **"Hod would hold two kinds"** (L, K, J). True when the person uploads. The arrangement joins them
  under articulated word (TC4-6).

**Confidence:** medium. The case for balance is strong and rests on the owner's words. The case that
the Babylonian reading is of Hod's kind is an inference, named as an arrangement.

### TC4-4. Why not the other candidates

**Ruling: each is refused.**

*Corrected in C4-5: the AACS case is restated at full strength and answered point by point. Reason 3
is withdrawn (choice 1 is resolved, C4-4). Reason 5 is replaced. Reason 1 is restated per level
(C4-1). "Jyotish is the point" below is an inference (C4-8).*

- **(b) The AACS moves from Yesod to Hod** (K, J, D: named; L: deviates). Refused, for five reasons.
  1. **It does not balance the tree.** Chokhmah stays doubled. The right pillar keeps four modules
     against three. The top level stays two against one. It fails TC4-1, item 2.
  2. **Its matter is Yesod's.** Yesod's ratified basis is the *shoshvin* "that unites"
     (`sefirot[yesod].ratified.basis`; Pardes 8:23, "Yesod the *shoshvin* and the *ammah*", confirmed
     by the first council). Every AACS item asks for a place on the masculine–feminine line.
  3. **It would make the MF line wait on an open choice.** MF is one of the six one-sphere lines, made
     inside Yesod (TC3-8). AACS items 2 to 6 are on it. At Hod, MF would draw on two spheres and could
     be made only by pooling at the Yesod gather, which is the owner's choice 1 and is not answered. If
     the owner said no, MF and the ideal-self ghost could not be made in a way that complies.
  4. **The Mercury argument (K) rests on a sphere's planet,** which the ratified tree does not use
     (§0.2). Its sources are cited from recall.
  5. **It does not fill Hod for everyone.** A person chooses exams (D §3b). The Babylonian reading
     needs only a birth date.
  J's case, that the AACS reads the conscious stated position and not the inner figure, is a fair
  reading of what the scale measures. It does not overcome reasons 1 and 3. The council overrules K, J
  and D on this candidate.
- **(c) An instrument from inside another module** (`type_modes`, the TMF block, the RAADS-R language
  subscale, `paibor`, `borderline_pas`, the PAS exams, `ptarousal`). All four seats: deviates. Each takes
  a part from a whole module, against statements 16 and 19. Some would also rise: the Borderline
  exams are read by the coordinate inside Tiferet, and PAS's readings would depend on a sphere below
  Binah.
- **(d) The person's written explanations as Hod's occupant.** All four seats: named, but they exist
  only when two answers conflict and the person writes. They cannot keep Hod from being empty. See
  TC4-7.
- **(e) Keep Hod as it is and require a journal entry or upload.** All four seats: does not meet
  statement 21. It would add a step the owner has not asked for. The owner asked for "something else".
- **Jyotish to Hod, Babylonian stays** (L, J: deviates). Jyotish feeds Borderline on Chet
  (`paths[14].feed`). From Hod that feed would rise on Ayin to Tiferet, the direction the owner removed
  (statement 17). Jyotish is the point.
- **Split the Babylonian reading** (omens at Hod, positions at Chokhmah) (all: deviates). The omens are
  read from the positions. Hod would store nothing of its own, and one module would sit at two spheres.
- **A picture stand-in alone** (light Hod's zone with no module there) (all: deviates). It lights a zone
  with no vessel behind it.
- **A station that moves with the data** (L: deviates). A namespace has one station ("REFUSE",
  `ruling.gather_contract`).
- **SOI-R to Hod** (L, J: deviates). It empties Netzach.
- **Both the Babylonian reading and the AACS to Hod** (J: deviates). The left pillar would then hold
  four against three. One imbalance replaces another.
- **The "About you" givens, observer ratings, a name-number reading** (K, D: deviate or not
  recommended). The givens are Keter's and would become a second copy. The observer form is a draft and
  needs a second person. No name is collected, and the owner asked for the numerology register "down
  the line".

### TC4-5. Yesod stays doubled, and may

**Ruling: complies under a named arrangement.** This is the first tree-council ruling on the AACS's
station. It confirms the instrument council's placement.

*Corrected in C4-11 (the third council had listed the AACS at Yesod as ratified, without a ruling) and
C4-4 (reason 3: with choice 1 resolved, MF would not be blocked if the AACS moved).*

**The arrangement:** *Yesod holds the masculine–feminine line read two ways: as the inner image and the
person's relation to it (Anima / Animus), and as the person's direct placement of themself (the AACS).
The two stay separate readings, with separate weights and no overlap (statement 13), and they meet in
Yesod, where the MF line is made.*

**Why it may stay doubled.**

1. **Yesod is on the middle line.** It tips neither side (TC4-1, item 3). It "receives them all and
   bestows into Malkhut" (Pardes 8:26, confirmed by the first council).
2. **Both modules read Yesod's own matter:** the union of male and female (Pardes 8:23).
3. **The MF line stays a one-sphere line** made inside Yesod (TC3-8). It needs no pooling and no
   answer to choice 1.
4. **The owner's words keep the two as two readings** ("they expose different surfaces", statement 13).
   They do not ask for two places.

### TC4-6. Intake and journal stay at Hod beside the Babylonian reading

*Corrected in C4-1 (Hod's double is named as a double on a side sphere) and C4-7 (TC3-5 is amended,
not unchanged).*

**Ruling: yes.** The chat intake, the journal and the planned text analysis stay at Hod. Their essence
stays "the counts of the page" (TC3-5, unchanged). The Babylonian reading brings its own essence, the
sky's first readings (TC3-4). Each keeps its own namespace, "one namespace per station, never merged"
(`council/resolution.md` §2.1). Hod's named arrangement is the one in TC4-3. When the person uploads
nothing, Hod holds the Babylonian reading alone. When they upload, Hod holds both, side by side.

### TC4-7. The explanations of conflicting answers stay with Da'at

**Ruling: they stay where they are,** a field of each divergence in `consistency.divergences`.

**Why.** TC3-1 files an answer "under the sphere whose readings use it". The reader of an explanation
today is Da'at's measure (`clarity.json` `tables.consistency.explained_factor`), two insight rules and
the write-up's consistency template (D §3d). Hod has no reading that uses them until the text analysis
exists. They cannot fill Hod: they exist only when two answers conflict and the person writes. Moving
them now would give old explanations two homes. L, J and D agree. K is overruled. When the text
analysis is built, Hod's counts may read them by pointer (TC3-11); that is for a later council.

### TC4-8. The Babylonian reading's new route, channel, letters and planets

**Ruling.**

| | Before | After |
| --- | --- | --- |
| Station | Chokhmah | Hod |
| Route to Malkhut | Chet 14, Resh 9, Tav 10 | Qof 22, Tav 10 |
| Channel the readings leave by (TC3-2) | Chet 14 (Chokhmah → Tiferet) | Qof 22 (Hod → Yesod), downward |
| Letters on the route | Chet (simple, Cancer), Resh (double, Mercury), Tav (double, Moon) | Qof (simple, Pisces), Tav (double, Moon) |
| Passes the Tiferet relay | yes | no: the gather adds it with the lower stations |

- `ruling.routes` does not change. Hod's route is already `[22]`.
- **Planets.** Under ratified decision 2 the planets sit on the double letters. Resh (Mercury) leaves
  the Babylonian route; Tav (Moon) stays. No planet is given to the sphere itself (§0.2).
- **Symbol bindings.** No binding in the lexicon reads a `babylonian.*` key (checked). A binding
  "travels with the route of the station of each binding's key" (`ruling.gather_contract`, LETTERS),
  so no binding moves.
- **The relay and the gather.** The relay forwards the namespaces whose station's route passes Resh
  (`gather.py`, `relay_namespaces`). Hod's does not, so `babylonian.*` leaves the relay. The gather adds
  it in its lower-stations step (`LOWER = ("netzach", "hod", "yesod")`). "BOTH CHARTS" stays as
  written: both namespaces are still gathered when both are stored.

### TC4-9. Feeds and edges the move would turn

*Corrected in C4-6 (the verdict is "deviates until decision 4 is applied", not "complies") and C4-20
(the row `babylonian -> fidelity` names an edge the graph does not have).*

**Ruling: no feed or edge turns upward. Two input edges leave the ruled paths. Nothing else moves.**

| Edge | Before | After |
| --- | --- | --- |
| `input -> babylonian` (birth date) | He 11, Keter → Chokhmah, a ruled feed | off the paths: Keter has no channel to Hod (Pardes 7:1, as the first council read it). Under decision 4 option A it would be labelled Bet 4 then Ayin 20, both downward |
| `about_you -> babylonian` (`subject.birth.*`) | He 11 | off the paths, the same |
| The chart take's pointer to the `subject.birth` observation (TC3 C3) | on He | delivered the same way as the two edges above |
| `babylonian -> tiferet.relay` (design edge) | Chet 14 | becomes `babylonian -> yesod.gather` on Qof 22, downward |
| `babylonian -> fidelity` (Da'at's reads) | off-tree, for measure | unchanged: rising light, lawful (TC3-3) |
| Babylonian into any module | none | none |

- He keeps its Jyotish feed. 8 of 22 channels still carry a feed.
- Off-path edges go from 46 (19 in tracked documents) to 48 (21). Checked in a scratch run of
  `audit.py`.
- `audit.py` reads a graph edge's stored `path` field and does not test it against the stations
  (D §6, item 3). So the two edges must be re-marked by hand. A new check is not added here; the owner
  has not asked for one.

### TC4-10. Measure and the figure

*Corrected in C4-2: the Babylonian reading keeps standing in for the Jyotish row and also stands in
for the journal row. `row_stand_in` becomes `{"jyotish": ["babylonian"], "journal": ["babylonian"]}`.
Item 2 below is replaced.*

**Ruling.**

1. **One birth-chart weight stays.** `clarity.json` `tables.shared_weight` keeps both charts under the
   single weight `importance_weights.jyotish` (0.134) with `1 − (1 − f_j)(1 − f_b)`. It is Da'at's
   measure, and Da'at reads both vessels. Only the words "(Chokhmah)" in its basis go. No importance
   weight changes.
2. **The figure's stand-in moves with the station.** `tables.body.row_stand_in` changes from
   `{"jyotish": ["babylonian"]}` to `{"journal": ["babylonian"]}`. `row_fidelity` takes the higher of
   a row's own fidelity and its stand-ins' (`fidelity.py`). So:
   - the journal row, which owns Hod's zone (`left_leg`, 0.68 in `matrix_static`) and Hod's shares of
     `face` (0.3387) and `feet` (0.2107), takes the higher of the journal's and the Babylonian
     reading's fidelity;
   - the Jyotish row, which owns Chokhmah's zone (`head_right`, 0.68), takes Jyotish's own fidelity
     only.
   No zone share and no matrix value changes. This follows D's mechanism (a stand-in, not a new row)
   and L's direction (the stand-in leaves Chokhmah). L's proposal of a new `babylonian` row with its own
   share of `left_leg` is not taken: it would need a new share, and the stand-in needs none.
3. **Ratified decision 7 is untouched.** Netzach and Hod keep their shares in `face` and `feet`. Those
   shares are now filled by Hod's own reading when there is no journal.
4. **The sky and the familiar** still take the chart with the higher fidelity, Jyotish on a tie (D7).

### TC4-11. Earlier rulings amended, on statement 21

*Corrected in C4-7, C4-11 and C4-12: TC3-5, the third council's §0.3 and TC3-4 condition, the
architecture council's §5.6 and the plan's approval are added; ratified decisions get no item 8. The
full corrected list is in C4-7.*

**Amended:**

1. **The ratified station table** (`tree-council-2/resolution.md`, ruling 1; `tree.json`
   `meta.ratified_decisions` 4): "Hod intake + journal" becomes "Hod the Babylonian reading, intake +
   journal". "Yesod Anima / Animus + gather" becomes "Yesod Anima / Animus, AACS + gather" (TC4-5).
   "Chokhmah Jyotish" stands, and is now exact.
2. **The first council's placement table** (`council/resolution.md` §2.1; `tree.json`
   `ruling.placements`): the Hod row's occupant gains the Babylonian reading; the Yesod row's gains the
   AACS. The table keeps 13 rows.
3. **The first council's path table, row 11** (He, "(keep)", `council/resolution.md` §3): He keeps the
   Jyotish feed. The Babylonian part of the feed leaves (TC4-9).
4. **TC3-4 and its correction C3**, for the Babylonian reading only: its bookkeeping ("the moment and
   place this chart was computed for", the input level, the ayanamsa, the window) is Hod's, read only by
   the Babylonian functions. Its pointer to the `subject.birth` observation is delivered off the paths,
   not on He, until decision 4. Its essence, the sky's first readings, is unchanged. For Jyotish, TC3-4
   and C3 stand as written.
5. **The third council's station table** (`tree-council-3/resolution.md` §0.2) and the passages that
   apply TC3-2 to the Babylonian reading (`essence.md` §1.1, §1.3, §2.3, Appendix A): Chet 14 becomes
   Qof 22.
6. **Audit finding 2, "Double occupation"** (`tree-of-life.md` §3.2 and §6; `tree.json`
   `findings[1]`): its verdict stays "complies under a named arrangement". Its evidence is restated:
   Malkhut is one receiving stage; Yesod holds Anima / Animus and the AACS under TC4-5; every other
   counted sphere holds one module.
7. **The records that name Chokhmah as the Babylonian station**, none of them a council ruling: commit
   `bbd5b2c`; the remit line of `babylonian-council/design.md`; `docs/modules/babylonian.md`;
   `implementation_plan.md` line 102 (`namespace_stations.babylonian = chokhmah`), a plan of record that
   this council does not edit and that this ruling supersedes.
8. **The figure's stand-in** (`clarity.json` `tables.body.row_stand_in`), a design table (TC4-10).

**Not amended:**

- D7 (the two readings complement each other; the higher fidelity leads where only one can be shown)
  and the gather's "BOTH CHARTS" step.
- TC3-2 (a reading is worked out on its home sphere's first channel down). It is applied, not changed.
- TC3-5 (Hod's essence for the page is its counts). TC3-8 (MF is a one-sphere line at Yesod).
- Ratified decision 7 (Netzach and Hod keep their shares in `face` and `feet`).
- Decision 4 (inputs below Keter) stays open. The Babylonian input joins the deliveries it covers.
- Statement 17's list of what the coordinate reads (Jyotish, not the Babylonian reading).
- `ruling.routes`, the letters, the four worlds.
- The instrument council's placement of the AACS at Yesod. It is confirmed (TC4-5).

---

## Corrections after verification (2026-12-13)

Two verifiers tried to refute this resolution and applied its list of changes to a copy of the code.
Each of their findings was checked again for this section, against the committed files
(`git show HEAD:<path>`, commit `3e158b4`) and by applying the corrected list to a fresh copy of that
commit and running every test suite. Where a finding was right, the correction is below. The
decision stands. C4-1 and C4-5 give the reasons it stands after the corrections.

The owner-delegation paper (`docs/audit/owner-delegation/resolutions.json`, owner's copy
`docs/OPEN-ITEMS.md`) is cited below. Another workflow was still writing it when this section was
written. Its points are cited as read on 2026-12-13.

### C4-1. The count, person by person and level by level

*Corrects:* "For the owner"; TC4-1 items 1 to 3; TC4-2; TC4-3 reason 1; TC4-4(b) reason 1; TC4-6.

**What was wrong.** The resolution counted the left pillar today as "two (PAS, RAADS-R), plus the
intake and journal only for people who upload", and said the move gives three modules on each side
pillar. The first audit counted the intake as the left pillar's third module: "The left (PAS,
RAADS-R, intake) gives form: structure, boundary, words" (`tree-of-life.md` §3.2). Counted that way,
across the app, the move gives right 3 against left 4, and the AACS move gives 4 against 4. The
resolution also said only the middle line may hold two modules (TC4-1 item 3), while after the move
Hod holds two for anyone who uploads (TC4-6).

**The count, checked.** Modules a person fills on each side sphere, with every exam taken. "R" is the
right pillar, "L" the left. "Off" lists the levels where the right and left spheres differ.

| Person | Today | Babylonian to Hod | AACS to Hod |
| --- | --- | --- | --- |
| Full birth record, no upload | R 4, L 2. Off: Chokhmah 2–1, Hod 0–1 | R 3, L 3. Off: none | R 4, L 3. Off: Chokhmah 2–1 |
| Full birth record, upload | R 4, L 3. Off: Chokhmah 2–1 | R 3, L 4. Off: Hod 2–1 | R 4, L 4. Off: Chokhmah 2–1, Hod 2–1 |
| Date only, no upload | R 3, L 2. Off: Hod 0–1 | R 2, L 3. Off: Chokhmah 0–1 | R 3, L 3. Off: none |
| Date only, upload | R 3, L 3. Off: none | R 2, L 4. Off: Chokhmah 0–1, Hod 2–1 | R 3, L 4. Off: Hod 2–1 |
| No birth date, no upload | R 2, L 2. Off: Chokhmah 0–1, Hod 0–1 | the same as today | R 2, L 3. Off: Chokhmah 0–1 |

So the verifier is right on the arithmetic. Each candidate balances exactly one of the four people who
give a birth date. By pillar totals across the app, the AACS move comes out level (4 and 4) and the
Babylonian move does not (3 and 4).

**Why the decision still stands.**

1. **The AACS's pillar totals come from two imbalances that cancel.** Its 4 against 4 is Chokhmah's
   double on the right set against Hod's double on the left. The Lurianic seat's test counts that as
   two pairs out of balance, not as balance: "when the side sphere is doubled and its partner across
   the horizontal is not, the pair is out of balance" (`classical-lurianic.md` §1.3). The same seat
   wrote that "A count is a fair measure of balance for this tree only together with the test of
   kind" (same place). Counted level by level, the Babylonian move leaves fewer pairs out of balance
   for a person with a full birth record, and the AACS move fewer for a person with a date only.
2. **The case the owner named, and the case the app is built toward.** The owner named the person
   with no journal: "find something else to occupy hod if there are no journal entries". For that
   person, the Babylonian move balances every level when the birth record is full. The app is built to
   get a full record. The owner's first statement asks to "consult the babylonian horoscope + jyotish
   breakdown" and to "allow user to enter birth certificate verified time & recalculate jyotish"
   (`docs/VISION.md`, statement 1). The prototype sends a signed-in person to the birth page while
   their birth data is missing (`ui/prototype/js/live.js` line 78). *Inference:* the person with a
   full record and no journal is the usual case; the date-only person is short of an input the app
   asks for.
3. **Hod's double for a person who uploads comes with every candidate.** The owner's words keep the
   journal at Hod and ask for something else "if there are no journal entries". A module has one
   station (`ruling.gather_contract`, REFUSE). So whatever fills Hod is still stored there when the
   person uploads. The AACS move gives Hod the same double.
4. **The owner's question points at a double.** "What sphere is doubled up on modules?" follows "the
   tree must be balanced". Of the two doubles, Chokhmah's is on a side pillar and weighs it down.
   Yesod's is on the middle line. *Inference:* the owner asked for the double that unbalances the tree
   to be undone, and that is Chokhmah's.

**TC4-1, corrected.**

1. **Item 1** now reads: for a person who gives a full birth record and takes the exams, on a server
   where both chart engines are set up, no counted sphere is empty and Hod is filled without an
   upload. It is not met for the people named in C4-9. For a person with a date only, nothing is stored at Chokhmah; its
   part of the figure is lit by the backup chart (C4-2).
2. **Item 2** now reads: *for this decision only*, the council reads "balanced" as: at each level, the
   right sphere and the left sphere each hold one module that a person fills in the app's usual
   course, without an upload. This is the council's inference from statement 21. It is not a lasting
   rule of the tree and binds no later placement, such as the numerology register the owner asked for
   "down the line". A lasting count rule would be the owner's to set (Questions for the owner, 2).
3. **Item 3** now reads: the middle line may hold two modules at a sphere; Yesod does (TC4-5). On a
   side pillar, Hod holds the person's own writing beside the Babylonian reading when they upload.
   That is a double on a side sphere, named as such (TC4-6 as corrected). It is accepted for the
   reason in point 3 above.
4. **Item 4** is unchanged.

**TC4-2, corrected.** "Not doubles: Hod's `intake` and `journal`" stays true of those two namespaces
on their own (one intake reads both kinds of upload). After the move, Hod holds two modules for a
person who uploads: `babylonian` and the intake (`modules/babylonian/` and `modules/intake/`, each
with its own scorer).

### C4-2. Chokhmah for a person with a birth date and no time or place

*Corrects:* TC4-1 item 1; TC4-3, the overruled point "A date-only person sees Chokhmah dark"; TC4-10
item 2; "Questions for the owner" 1.

**What was wrong.** The resolution left Chokhmah's part of the figure dark for a date-only person and
assumed the owner would accept it, because "Chokhmah is the point". The same argument would make an
empty Hod "the true picture" for a person who has written nothing, and the owner refused that ("hod
cannot be empty"). The Babylonian module was built and approved as a backup for Jyotish. The plan is
titled "Implementation plan: Babylonian sky backup for Jyotish". Its status is "approved
("continue"), building". It says: "When the Jyotish inputs are incomplete (no birth time, or no
place) it is the only birth chart" (`implementation_plan.md` lines 1 to 14). The figure's stand-in
`{"jyotish": ["babylonian"]}` carried out that backup role, and TC4-10 would have removed it.

**Correction, decided by delegation** (statement 21, in line with "hod cannot be empty" and the
approved plan). `clarity.json` `tables.body.row_stand_in` becomes:

```json
{"jyotish": ["babylonian"], "journal": ["babylonian"]}
```

The Jyotish row keeps the stand-in it has today. The journal row gains one. `row_fidelity` takes the
higher of a row's own fidelity and its stand-ins' (`fidelity.py`, line 381), so each row takes the
higher of its own module and the Babylonian reading.

**The arrangement:** *the backup chart. In the figure, the Babylonian reading stands in for Jyotish in
Chokhmah's part, because the approved plan made it the backup chart. It stands in for the journal in
Hod's part, because statement 21 asks for something to occupy Hod when there are no journal entries.
A stand-in lights a part of the figure only. It moves no value and no station.*

- **Why it is lawful.** The figure's parts are worked out from Da'at's measure, and Da'at reads every
  vessel (TC3-3). The zones are drawn in Malkhut after the gather. Nothing flows up.
- **Said plainly.** For a date-only person, nothing is stored at Chokhmah. Only its part of the figure
  is lit.
- **How it differs from the refused "picture stand-in alone"** (TC4-4). That option would have lit
  Hod with no module at Hod for anyone. Chokhmah holds Jyotish, and Jyotish is missing only for want of
  a birth time and place.
- **Its cost.** For a date-only person who uploads nothing, one reading lights two parts of the
  figure. The overall clarity does not count it twice: `clarity.total` does not read the figure's rows
  (`fidelity.py`, `total()`; checked: the totals of all four samples are unchanged, C4-15).
- **As today, for both charts.** The stand-in applies whenever it is higher, not only when Jyotish is
  absent, as today. A person with both charts whose Babylonian fidelity is above their Jyotish
  fidelity sees Chokhmah's part at the Babylonian figure, as today.

The overruled point "a dim Chokhmah is the true picture" (TC4-3) is withdrawn. Question 1 to the owner
is replaced (see "Questions for the owner").

**The `hod` row of owner-delegation T24.** T24 renames the `journal` row to `hod` once this council's
ruling on Hod is settled, and leaves to this council "whether Hod's other occupant joins this row".
Ruling: the Babylonian reading does not join the `hod` row's weighting. It stands in for the row:
`row_stand_in` becomes `{"jyotish": ["babylonian"], "hod": ["babylonian"]}` when T24 is applied. The
reason: the owner's words ask for something to occupy Hod "if there are no journal entries", which is
a stand-in. Weighting a sky reading into the measure of the person's writing would mix it into what
the architecture council measures "from the subject's own words" (§5.6, proposed).

### C4-3. How the council ran: the three seats, as they wrote

*Corrects:* "How the council ran"; TC4-1, "Where the seats stand".

**What was wrong.** The resolution said all three seats that chose the AACS wrote that "if the owner
means equal weight on the two side pillars, only the Babylonian move gives it (K §7, J §6 question 1,
D §4 test 2)". They did not.

- K §7: "If the owner meant equal counts per pillar, candidate (a) is the only one that gives three
  and three, and it deviates for the reasons in (a)." K §1: "No ruling counts modules per pillar."
- J §6, question 1: "If the owner says they do mean bare count, only (a) gives three against three,
  and this seat would record its dissent on kind." J §1.2: balance "is not equal weight".
- D §4 test 2 makes no such statement. It gives the importance weights by pillar: today right 0.336
  and left 0.356. D §3(a) lists "Pillar counts become three modules a side" as a point for the move,
  and rules the move "deviates".

All three seats spoke of a count, not of weight, and kept their dissent. Each left the intake out of
that count, as the chair did (C4-1).

**What decides the reading of "balanced".** The chair's inference, not the owner's words and not the
seats'. The reason for it: the owner's next sentence, "what sphere is doubled up on modules?", counts
modules.

**The weight reading, answered.** By importance weight (`clarity.json` `importance_weights`), the
side pillars are already close today: right 0.336 (Jyotish 0.134, QCAE 0.106, SOI-R 0.096), left
0.356 (PAS 0.173, RAADS-R 0.106, journal 0.077). The two charts share the one weight 0.134, split in
proportion to their fidelity (`fidelity.py`, `weight()`). After the move, part of that weight sits on
the left. With `sample_full`'s fidelities (Jyotish 0.847, Babylonian 0.488) the split is 0.085 and
0.049, so right 0.287 and left 0.405. The AACS move gives right 0.336 and left 0.396 (D §4). Under a
weight reading neither move helps, and the tree is nearest even as it stands. The council does not
take the weight reading, for the reason above.

### C4-4. Choice 1 is resolved; TC4-4(b) reason 3 is withdrawn

*Corrects:* TC4-4(b) reason 3; TC4-5 reason 3.

**What was wrong.** The resolution held against the AACS that MF "could be made only by pooling at
the Yesod gather, which is the owner's choice 1 and is not answered". The owner handed the open points
to the councils in statement 21. The owner-delegation paper resolves choice 1 (point T1, class B):
the 15 positions that draw on several spheres are "Pooled at the Yesod gather at every descent, and
never stored (option B)".

**Correction.** Reason 3 is withdrawn. Its true size: with the AACS at Hod, MF and the ideal-self
ghost would join the pooled lines (15 would become 16), and MF would be the first polar line to draw
on Hod. That is design work, not a block. TC4-5 reason 3 stays true as a fact (MF stays a one-sphere
line at Yesod) but is no longer a reason against moving the AACS.

### C4-5. The AACS case at full strength, answered

*Corrects:* TC4-4(b); TC4-11 item 7.

The case for moving the AACS instead, with every point the verifiers raised:

1. **No input edge leaves the paths.** True today. The AACS's answers already reach it off the paths
   (`input -> aacs`, `path: "off-path"`), and would stay so at Hod. The Babylonian move takes two edges
   off He (46 off-path edges become 48). *Answer:* this lasts until decision 4 is applied.
   Owner-delegation point T9 resolves decision 4: deliveries that run downward are labelled on the
   paths, the intake's as Bet then Ayin. The Babylonian delivery to Hod is the same, Bet then Ayin,
   both downward. When T9 is applied, these two edges take that label and the difference goes away
   (C4-6).
2. **Statement 13 separates the AACS from Anima / Animus; D7 joins the two charts** (D §4). *Answer:*
   statement 13 was said of overlaps between item contents ("they dont seem like overlaps to me. AACS
   is direct. they expose different surfaces", `docs/VISION.md`). It asks that two readings stay two,
   and they do (TC4-5). It names no sphere. D7 is the owner's ruling that the two charts complement each
   other: "both are gathered, and where only one can be shown the one with the higher fidelity leads"
   (`implementation_plan.md` §0). It too names no sphere. All of it is kept: both charts are gathered,
   they share one weight, the sky takes the higher fidelity, and the backup stands in for Jyotish in
   the figure (C4-2).
3. **The count.** See C4-1.
4. **The owner approved a plan that put the Babylonian reading at Chokhmah.** True, and the resolution
   should have said so. `implementation_plan.md` is "approved ("continue"), building" and says
   "`babylonian.*`, at station Chokhmah" (line 11) and "`namespace_stations.babylonian = chokhmah`"
   (line 102). The `TODO.md` entry for the module is marked "(owner, 2026-12-10)" and says
   "`babylonian.*` at Chokhmah" (line 162). K §2 noted that the owner's own words for the station are
   not in `docs/VISION.md`. *Answer:* statement 21 is later. It asks for balance and for Hod to be
   filled, asks which sphere is doubled, and hands the open points to the councils. That later word and
   its delegation are what override the plan's station. The plan's purpose, a backup for Jyotish, is
   kept: the server still runs the reading on every birth date, the sky still takes the chart with the
   higher fidelity (D7), and the figure keeps the backup on the Jyotish row (C4-2).

**The kind of each module, answered.** J's case is that the AACS reads the person's conscious, stated
position, and that a direct statement of oneself is *hoda'ah*, acknowledgement (J §4(b)). The
council's case is that the omen sentences of the birth sky are "articulated word" (TC4-3 reason 4).
Both read the same ratified basis of Hod. Both are inferences. Neither seat has read a text that puts
a self-rating, or a reading by signs, at Hod. On kind, the council does not find one stronger than the
other. TC4-4(b) reason 2 is restated: every AACS item places the person on the masculine–feminine
line, which is Yesod's matter of union (Pardes 8:23). That is a reason the AACS may stay at Yesod. It is
not a reason it could not sit at Hod. The decision rests on C4-1, not on kind.

**TC4-4(b) reason 5 is replaced.** "A person chooses exams ... The Babylonian reading needs only a
birth date" was not evidence that more people give a birth date than take the AACS. The evidence there
is: the prototype sends a signed-in person to the birth page while birth data is missing, before the
exams (`live.js` line 78), and statement 1 asks for "a few questions a day", so the exams are taken
over days. *Inference:* a person has a birth date on file before they reach the AACS. No usage data
exists to check it.

**Kept:** reasons 1 (restated in C4-1) and 4 (the Mercury argument rests on a sphere's planet, which
the ratified tree does not use).

### C4-6. TC4-9's verdict: deviates until decision 4 is applied

*Corrects:* TC4-9 (verdict), TC4-11 item 4, `rulings.json` TC4-9.

**What was wrong.** TC4-9 said "complies" for a change that adds two edges to a finding ruled
"deviates" (`tree.json` `findings[9]`, "Feeds off the paths"). TC3-4 gave "complies" because "The
birth data reaches Chokhmah on He, a ruled feed".

**Correction.** TC4-9's verdict is: **deviates until decision 4 is applied; then complies.** For the
Babylonian reading, a ruled feed (He) becomes a delivery off the paths. Decision 4 is resolved in the
owner-delegation paper (T9, class B, status "to apply"): "Record the three deliveries that run
downward as on the paths: SOI-R by Bet then Samekh, the intake and journal by Bet then Ayin, Anima /
Animus by Bet then Resh." The Babylonian delivery to Hod runs Bet 4 (Keter to Tiferet) then Ayin 20
(Tiferet to Hod), both downward, the same route as the intake's. So whoever applies T9 labels the two
Babylonian input edges the same way. Until then they are off the paths: 48 off-path edges (21 in
tracked documents), up from 46 (19).

TC4-11 item 4 is corrected the same way: for the Babylonian reading, TC3-4's "complies" becomes
"deviates until decision 4 is applied (T9); then complies". For Jyotish, TC3-4 and C3 stand.

### C4-7. Earlier rulings amended: the full list

*Corrects:* TC4-11; TC4-6.

**What was wrong.** TC4-11 listed TC3-5 as not amended, though after the move Hod also stores the
Babylonian reading's 33 first readings (`essence.md` §1.3). It left out the architecture council's
§5.6, the third council's §0.3 and TC3-4 condition, and the plan's approval.

**TC4-11, corrected.** Amended, on statement 21:

1. The ratified station table (`tree-council-2/resolution.md`, ruling 1; `tree.json`
   `meta.ratified_decisions` item 4), as in TC4-11 item 1. Recorded on item 4 itself; no item 8
   (C4-12).
2. The first council's placement table (`council/resolution.md` §2.1; `ruling.placements`), as in
   TC4-11 item 2.
3. The first council's path table, row 11 (He), as in TC4-11 item 3.
4. TC3-4 and C3, for the Babylonian reading only, as corrected in C4-6.
5. **TC3-5.** At Hod, the Babylonian reading's essence is the sky's first readings (TC3-4). The
   intake's and the journal's essence stays the counts of the page, as TC3-5 ruled, unless
   owner-delegation point T11 is applied. T11 refuses TC3-5 and makes the entries themselves Hod's
   essence. It says it is applied "only once the fourth tree council's ruling on Hod is settled, and
   worded to fit it". This ruling concerns the Babylonian reading. It does not stand in T11's way.
6. **The third council's tables and condition** (`tree-council-3/resolution.md`): §0.2 (the Chokhmah
   and Hod rows), §0.3 (row 11, "birth data to the chart engines"; row 14, "descent of `jyotish.*`,
   `babylonian.*`"; row 22) and TC3-4's condition ("registered as Chokhmah bookkeeping"). For the
   Babylonian reading: station Hod, channel Qof 22, bookkeeping Hod's. The `essence.md` passages that
   apply TC3-2 to it: Chet 14 becomes Qof 22.
7. **The architecture council's §5.6** (proposed). How Hod's own fidelity is worked out stays as
   written: "coverage from the subject's own words". The figure row that shows it also takes the
   Babylonian stand-in, a reading that is not the person's own words (C4-2).
8. Audit finding 2, "Double occupation" (`tree-of-life.md` §3.2 and §6; `tree.json` `findings[1]`).
   Verdict stays "complies under a named arrangement". Evidence: "Malkhut holds the outputs as one
   stage that receives and manifests. Yesod holds Anima / Animus and the AACS, one masculine-feminine
   line read two ways (tree-council-4, TC4-5). Hod holds the Babylonian reading and, when the person
   uploads, the intake and journal (tree-council-4, TC4-6, as corrected). Every other counted station
   holds one module. Da'at is uncounted."
9. **The records that name Chokhmah as the Babylonian station.** Commit `bbd5b2c`; the remit line of
   `babylonian-council/design.md`; `docs/modules/babylonian.md`; the `TODO.md` entry marked "(owner,
   2026-12-10)"; and `implementation_plan.md` (lines 11, 95 to 105 and 264), a plan the owner approved
   ("continue"). None is a council ruling. The plan is not edited by this council. Statement 21's later
   words and its delegation override its station (C4-5, point 4).
10. The figure's stand-in (`clarity.json` `tables.body.row_stand_in`), as corrected in C4-2.

**Not amended:** D7 and the gather's "BOTH CHARTS" step; TC3-2 (applied, not changed); TC3-8;
ratified decision 7; statement 17's list of what the coordinate reads; `ruling.routes`, the letters,
the four worlds; the instrument council's placement of the AACS (confirmed, TC4-5). Decision 4 is no
longer listed as open: it is resolved by owner-delegation T9 and waits to be applied.

**TC4-6, corrected.** "Their essence stays the counts of the page (TC3-5, unchanged)" becomes: their
essence is as TC3-5 rules, or as T11 rules once it is applied (item 5 above).

### C4-8. "Chokhmah is the point" is an inference, and rests on the ascendant only

*Corrects:* "For the owner" (first version); TC4-3 reason 3 and its overruled point 5; TC4-4
("Jyotish is the point").

The confirmed text is Zohar Bereshit 1:2, "the concealed supernal point, 'Beginning'"
(`council/resolution.md`, table of sources). Reading that point as the lagna is the project's
inference. At full input the Babylonian reading is also computed for the birth instant and place
(`docs/modules/babylonian.md`, Inputs: level `full`, reading moment "the birth instant"). What
separates the two readings is the ascendant and the frame built on it: Jyotish computes them; "No
ascendant is computed" for the Babylonian reading (same file, Frame). Jyotish also stores much more
than its ascendant (positions, nakshatra, periods). Wherever the resolution says "Chokhmah is the
point" or "Jyotish is the point", read: *inference: Chokhmah's point, read as the ascendant*. The
decision does not rest on it (C4-1, C4-5).

### C4-9. Where Hod is still empty

*Corrects:* "For the owner" (first version: "Hod is no longer empty for a person with no journal and
no chat upload"); TC4-1 item 1.

The owner wrote "hod cannot be empty" with no condition. After the move, Hod still holds nothing for:

1. **A person who gives no birth date and uploads nothing.** The prototype sends only the home route
   to the birth page (`live.js` line 78: `if (name === "home") name = ... "birth" : "exams"`), so
   `#/exams` can be reached without birth data. No rule that the date is required was found. For this
   person Chokhmah is empty too.
2. **A person whose server has no Babylonian ephemeris driver set.** `_babylonian` returns "not run:
   MC_BABYLONIAN_DRV is not set" (`server/examrunner/pipeline.py` line 553).
3. **A person whose engine run fails** ("failed: ...", same file).

TC4-1 item 1 holds for anyone who gives a birth date, on a server with the Babylonian engine set up,
whose run succeeds. The AACS move would have left a similar gap: anyone who skips the AACS. Question 3
to the owner asks whether the birth date should be required; the answer assumed meanwhile is no.

### C4-10. The essence build's M2 step must not open the Babylonian reading at Tiferet

*Corrects:* "The changes to make" (first version) item 31.

`essence.md` line 518 (M2) and its build plan (line 1457) hand Borderline a document opened for
"Chokhmah (`jyotish`, `babylonian`), Binah, Chesed, Gevurah and Tiferet only (TC3-20)", by
`open_snapshot(snapshot, at, ["jyotish", "babylonian", "pas", "qcae", "raadsr", "borderline"])`.
After the move `babylonian` belongs to Hod, below Tiferet. Opening it at M2 would read upward,
against TC3-20 and statement 17. The list becomes `["jyotish", "pas", "qcae", "raadsr",
"borderline"]`. No Borderline value changes: `modules/borderline/` reads no `babylonian` key
(checked: no match in the committed tree).

### C4-11. The third council had listed both second modules as ratified, without a ruling

*Corrects:* TC4-2; TC4-5.

`tree-council-3/resolution.md` §0.2 lists "Chokhmah | Jyotish, and the Babylonian reading beside it"
and "Yesod | Anima / Animus, AACS, and the Yesod gather" under "Ratified 'as is'", citing
`tree-council-2/resolution.md` ruling 1 and `ruling.namespace_stations`. The second council's table
(ratified decision 4) names "Chokhmah Jyotish" and "Yesod Anima / Animus + gather". It predates both
second modules. `namespace_stations` held them because of build and change-list edits (§0.3). So the
third council listed both without ruling on either. TC4-2 ("Neither second module was placed by a tree
council") stands, with this said. TC4-5 stays the first tree-council ruling on the AACS's station.

### C4-12. No ratified decision 8

*Corrects:* "The changes to make" (first version) item 10.

`audit.py` line 35 accepts only decisions numbered 1 to 7: `if [d.get("n") ...] != list(range(1,
8)): err.append("meta.ratified_decisions: expected decisions 1..7")`. Adding item 8 makes the audit
fail ("INTEGRITY: 1 problem(s)") and two tests in `modules/structure/tests/` fail (checked again on
a scratch copy for this correction). The amendment is recorded on item 4 instead, in two fields the audit does not
count: `amended_by` and `amendment`. No code changes.

### C4-13. The 26 Babylonian keys that carry their own station

*Corrects:* "The changes to make" (first version) item 14.

Twenty-six of the 48 `babylonian.*` entries in `registry/axes.json` `axes[]` carry their own
`"station": "chokhmah"` (counted in the committed file). The registry sync stores
`a.get("station") or station_of[module]` (`registry.py` line 80), so a key's own station wins over its
module's. Without this edit a store is left mixed (26 keys at Chokhmah, 22 at Hod) and
`test_registry.py` `test_every_axis_has_its_modules_station` fails. With the 26 set to `"hod"`, a store
ingested from `sample_full` holds all 48 Babylonian axes at Hod (checked).

### C4-14. The scene command drops the armillary from `sample_full`

*Corrects:* "The changes to make" (first version) item 24.

The committed `sample_full` scene holds an `armillary` object; the other three hold `null`. The
command given (and `docs/visualizer/resolver.md` line 106) has no `--armillary`, so a rebuilt
`sample_full` scene loses it, and the resolver test `test_sample_scenes_carry_the_contract` fails.
`sample_full` is rebuilt with `--armillary visualizer/astrofait/sphere.sample.json`. Checked: rebuilt
from the unmoved commit with that flag, all four scenes equal the committed files byte for byte.

### C4-15. The figure's body plan, which the first list did not name

*Corrects:* "What a person will see differently" (first version) items 1 and 2.

The body plan (`clarity.body_plan`, and its copy in the scene's explain view) changes for a person with
a Babylonian reading and no journal. The verifier's figures were for the first version, in which the
stand-in left the Jyotish row. With the corrected stand-in (C4-2) the head is not darkened. The
figures are in "What a person will see differently", item 2. Also unnamed before: every zone of such a
person's figure brightens a little, because the journal row has a share in every zone (0.04 at the
least, `matrix_static.journal`); and the content hash of `clarity.json` in each scene's `maps` entry
changes in all four scenes, which no person sees.

### C4-16. Where the new station shows

*Corrects:* "What a person will see differently" (first version) item 3.

The write-up holds no station, route or letters field and does not change (0 differences in all four
samples). The insights output records only a `routes` map; the insight screens drop it
(`server/examrunner/outputs.py` line 13, `INSIGHT_SCREEN_FIELDS`), so only the JSON export carries it.
The station, route and letters change in the gather and in the scene's explain view. Restated in
"What a person will see differently", item 4.

### C4-17. The prototype has no Babylonian fidelity

*Corrects:* "The changes to make" (first version) item 22.

`ui/prototype/js/app.js` `FID` (lines 95 to 104) has no `babylonian` entry, and `tree()` reads
`FID[n[4]].F`. Hod's ring stays on `FID.journal`. In the case the prototype shows (`sample_full`), the
journal's fidelity 0.662 is above the Babylonian reading's 0.488 (checked with the resolver), so under
the stand-in the ring would be the same. Only the label changes.

### C4-18. Other files that name the Babylonian station

*Corrects:* "The changes to make" (first version), Documents and Code comments.

Found with `git grep` over the committed tree. Each is now in "The changes to make", either with its
edit or named as a record left as it is: `modules/descent/gather.py` line 377; `docs/modules/profile.md`
line 88; `docs/design/derived-keys.md` lines 271, 291 and 934 to 981; `docs/design/dimensionality.md`
lines 374, 541 and 616; `docs/design/axes.md` lines 586 and 588; `docs/research/product/architecture.md`
line 503; `docs/research/babylonian-sky/integration.md` lines 60 and 328; `docs/audit/data-chain/review.md`
line 314; `docs/audit/tree-council-3/systems-designer.md` line 71; `docs/visualizer/clarity-and-scene.md`
lines 598 and 624 (the file never mentions `row_stand_in`); `docs/visualizer/resolver.md` line 106;
`docs/audit/tree-council-3/resolution.md` §0.3 and TC3-4; `docs/design/essence.md` lines 98, 232, 371,
432 to 434, 518, 537, 575 to 577, 1262 to 1272, 1457 and 1519 to 1520; `TODO.md` line 162;
`implementation_plan.md` lines 11, 95 to 105 and 264.

### C4-19. What the essence build must know

*Corrects:* "The changes to make" (first version) items 16 and 31.

1. M2: C4-10.
2. Registry `passages` rows (`essence.md` §4.2), if the build has added them: each of the 11
   `babylonian.*` rows needs station `hod` and passage path 22, letter Qof, from `hod`, to `yesod`. Not
   only the channel.
3. `essence.md` §1.4 (lines 429 to 438) and lines 575 to 577: for the Babylonian reading the birth
   pointer reaches Hod with no ruled channel until decision 4 is applied (C4-6), and
   `babylonian.frame.lat` is read only by Hod's functions.
4. `essence.md` §2.3, recounted from Appendix A (no `babylonian` reading is read at Tiferet or at
   Da'at; their readers are the insights, the scene and the write-up): Chokhmah (jyotish) 13
   worked-out keys, 4 read at Tiferet, 4 read at Da'at; Hod (babylonian, intake, journal) 13, 0, 1. The
   totals stay 172, 30, 56.
5. The build plan's groups are by module. Group 1, "Da'at and Hod", no longer holds all of Hod, and
   group 2, "The chart engines", now spans Chokhmah and Hod. Only the names are affected.
6. The before-and-after comparison (`essence.md` §10, `tools/compare/`) would report every difference
   this move makes. `allowed.json` entries must each name a Build plan group, and this move is in none.
   So the move lands after the comparison has passed (see "The changes to make", "Before you start").
7. The working-tree `modules/babylonian/readings.py` and `modules/descent/passage.py` were not judged
   here; the verifier read that they take the channel from `tree.json`.

### C4-20. TC4-9's row `babylonian -> fidelity`

The graph has no `babylonian -> fidelity` edge. It has `profile -> fidelity` ("vessel read"), through
which Da'at reads every module's vessel, and separate edges for the journal and the AACS. Da'at reads
the Babylonian vessel through the `profile -> fidelity` read, as it does today. The row is dropped from
TC4-9's table. No edge is added.

### C4-21. Stored data

Checked against the code. Every `open_store` runs the registry sync (`db.py` line 42), so the module
row and its 48 axes become Hod at the next open. No station or route is stored per observation; they
are read from the module row (`store.py`, `routes()` and `provenance`). So a Babylonian take stored
before the move reports station Hod and route "22 10" after it. Values decode unchanged. An imported
bundle is re-synced; its own copy of `axes.json` keeps Chokhmah as a record. Nothing fails. Keeping the
station a take was scored under would be a new decision, and no owner word asks for it.

### C4-22. The polar lines need nothing

Checked: no line in `modules/polar/data/lines.json` names Chokhmah or Hod, and no `key.json` item
comes from `babylonian`, `jyotish`, `journal` or `intake`. MF draws on the AACS and Anima / Animus,
both at Yesod, so it stays a one-sphere line. The polar tests pass before and after.

### C4-23. The corrected list, run

The corrected list (A to E of "The changes to make") was applied to a fresh copy of commit `3e158b4`
under `/tmp/claude-0/s/459751242621/scratchpad/balance/fa`, with the unmoved copy beside it under
`/tmp/claude-0/s/459751242621/scratchpad/balance/fb`. Results:

- `audit.py`: exit 0, "INTEGRITY: OK", "DESIGN (...): OK", "OFF-PATH EDGES (Ari): 48 (21 in tracked
  documents, 27 in untracked documents)", routes row `babylonian | hod | 22 10 | Qof Tav`, He's feed
  column `input -> jyotish`.
- Tests: `modules/structure/tests` 20 OK; consistency, qcae, soir, raadsr, anima_animus, aacs, pas,
  borderline, descent, insights, writeup, visualizer/resolver: OK; visualizer/astrofait OK (skipped
  4); babylonian OK (skipped 3); polar OK (skipped 2); `uprofile` OK (skipped 2); server OK (skipped
  3); `python3 -m writeup.cli check` exit 0; `headless_check.cjs`: 20 screenshots, no error line.
- The descent golden file: 96 differences, all of them the station and route of the 48 `babylonian.*`
  keys of `sample_full`.

The apply script is `/tmp/claude-0/s/459751242621/scratchpad/balance/apply_final.py`.

---

## What a person will see differently

*Rewritten after verification, 2026-12-13 (C4-2, C4-15, C4-16). Figures are from the four sample
profiles, before and after, run on the corrected list.*

1. **Hod's part of the figure, for a person with a Babylonian reading and no journal.** The journal
   row now takes the Babylonian reading's fidelity, where today it has nothing. That row has a share in
   every zone (0.68 of the left leg, 0.3387 of the face, 0.2107 of the feet, 0.1111 of the crown, 0.0827
   of the envelope, 0.0684 of the tail, 0.04 of each other zone). So every zone brightens, most of all
   the left leg, face and feet. The gathered values `clarity.zone.*` change to match.
   - `sample_babylonian_only` (date only; Babylonian fidelity 0.143): left leg 0.008387 → 0.10541;
     face 0.017341 → 0.065666; feet 0.017341 → 0.047403; head, right side 0.099703 → 0.10541; crown
     0.023295 → 0.039147; throat 0.051267 → 0.056974; envelope 0.017341 → 0.02914; tail 0.014342 →
     0.024101; head (left side), chest, back, both arms, belly, loins and right leg 0.008387 → 0.014094.
   - `sample_babylonian_place` (date and place; fidelity 0.299): left leg 0.014628 → 0.21774; face
     0.030243 → 0.13141; feet 0.030243 → 0.093178; head, right side 0.205792 → 0.21774; crown 0.040629
     → 0.073813; throat 0.057508 → 0.069456; envelope 0.030243 → 0.054945; tail 0.025013 → 0.045444;
     the other eight zones 0.014628 → 0.026576.
2. **The order in which the figure's parts melt,** for the same person (`clarity.body_plan`;
   `melt_order` ranks the parts by how firmly they are held, lowest first: 0 drips first, 12 last). The
   left leg goes from 4th to 12th: it becomes the last part to melt. The face goes 9 → 11 and the head
   12 → 10. In `sample_babylonian_only` the neck goes 11 → 9 and the feet 10 → 8; in
   `sample_babylonian_place` the neck 11 → 8 and the feet 10 → 9. In both, the torso goes 8 → 7, the
   right leg 7 → 6, the right arm 6 → 5 and the loins 5 → 4. Every part's resolve, definition, held
   and sharpness rise a little.
3. **A person with a journal** sees the higher of the journal's and the Babylonian reading's fidelity in
   Hod's part. In `sample_full` the journal's 0.662 is above the Babylonian 0.488, so nothing changes.
4. **Where a Babylonian value says it came from.** Station `hod`, route `[22, 10]`, letters Qof, Tav,
   instead of `chokhmah`, `[14, 9, 10]`, Chet, Resh, Tav.
   - In the gather: 48 keys in `sample_full`, 45 in `sample_babylonian_only`, 47 in
     `sample_babylonian_place`.
   - In the scene's explain view, for the two Babylonian-only samples (the inputs of the familiar and
     of the sky band and frame entries). `sample_full`'s scene does not change here: Jyotish leads.
     *Noted when the move was applied, 2026-12-13: this names too few entries. Every explain entry
     that takes a Babylonian input changes its stamp, 114 in each Babylonian-only scene:
     `sky.graha.*` (104 in `sample_babylonian_only`, 102 in `sample_babylonian_place`), `sky.frame.*`
     (3 and 5), `sky.moon.illumination` and `.waxing`, `sky.mode`, `sky.equinox_marker.lon`,
     `sky.stars.seed`, `sky.band.sign_opacity` and `familiar.unit`. Only the station, route and letters change; no value does. With the 16
     `clarity.zone.*` entries and `clarity.body_plan` (items 1 and 2), 131 explain entries change in
     each of these two scenes.*
   - In the insights JSON export, the `routes` map: 32 values in `sample_full`, 28 in each
     Babylonian-only sample. The insight screens do not show routes.
   - Not in the write-up: it shows no station, route or letters.
5. **The profile store** reports station Hod and route "22 10" for every Babylonian take, old or new,
   after its next open (C4-21).
6. **The audit report** shows `babylonian | hod | 22 10 | Qof Tav` and 48 off-path edges (21 in
   tracked documents), until decision 4 is applied (C4-6).
7. **The prototype's tree view.** Hod's label reads "Babylonian sky; chat + journal". Its ring is
   unchanged. Chokhmah's label stays "Jyotish".
8. **Not seen by a person:** the content hash of `clarity.json` in each scene's `maps` entry changes in
   all four scenes.
9. **Unchanged:** every module value; every insight text; the write-up (0 differences in all four
   samples); the sky, the familiar and the armillary; `clarity.total` (0.733793, 0.085497, 0.019119
   and 0.040025 for the four samples, before and after); Da'at's gates; every polar line; Chokhmah's
   part of the figure, apart from the small rise in item 1; and everything in `sample_jyotish_only`
   apart from the hash.

---

## The changes to make

*Rewritten after verification, 2026-12-13 (C4-2, C4-10, C4-12 to C4-19). This list replaces the first
one. Line numbers are those of commit `3e158b4`.*

**Before you start.**

- Apply these after the other workflow's edits under `modules/`, `server/` and `ui/` have landed, on
  the files as they then stand.
- Apply them after the essence build's before-and-after comparison (`essence.md` §10, `tools/compare/`)
  has passed. Do not add this move's differences to `tools/compare/allowed.json`; they belong to no
  Build plan group. After the move, every difference from the post-essence state must be one listed in
  "What a person will see differently".
- If owner-delegation T24 (the `journal` row renamed `hod`) has been applied, read `journal` as `hod`
  in C1 and C3. If T9 (the decision 4 labels) has been applied, see T4.

**A. `modules/structure/tree.json`**

- **T1.** `ruling.namespace_stations.babylonian`: `"chokhmah"` → `"hod"`.
- **T2.** `graph.nodes[id = babylonian]`: `station` → `"hod"`; keep `station_as_found: "chokhmah"`;
  `label` "Babylonian sky reading (beside Jyotish)" → "Babylonian sky reading (Hod; complements
  Jyotish)".
- **T3.** `ruling.design_edges`: replace `{"from": "babylonian", "to": "tiferet.relay", "path": 14,
  "kind": "line"}` with `{"from": "babylonian", "to": "yesod.gather", "path": 22, "kind": "line",
  "note": "babylonian.* sits at Hod (tree-council-4, TC4-3); it descends Qof beside intake and
  journal"}`.
- **T4.** `graph.edges` `input -> babylonian` and `about_you -> babylonian`: `path` 11 →
  `"off-path"`; keep `gd_path`; add `"note": "off the paths since tree-council-4 (TC4-9): Keter has no
  channel to Hod. Labelled Bet then Ayin [4, 20], like the intake, when decision 4 is applied"`. If T9
  has already been applied, give these two edges the label T9 gave the intake's edges instead.
- **T5.** `paths[n = 11].feed`: remove the item that begins "input -> babylonian". Add
  `"removed_feed": "input -> babylonian removed 2026-12-13: the Babylonian reading sits at Hod
  (docs/audit/tree-council-4/resolution.md, TC4-3); Keter has no channel to Hod"`.
- **T6.** `paths[n = 14].proposed_feed`: "DESCENT: jyotish.* and babylonian.* (the two readings
  complement each other) relayed down to Tiferet" → "DESCENT: jyotish.* relayed down to Tiferet".
- **T7.** `paths[n = 22].proposed_feed`: append "; DESCENT: babylonian.* to the Yesod gather
  (TC4-3)".
- **T8.** `sefirot[chokhmah].assigned`: move the 11 entries that begin `babylonian` to the end of
  `sefirot[hod].assigned`. `sefirot[hod].ratified.assigned`: append "babylonian (the Babylonian sky
  reading)"; add `"amended_by": "docs/audit/tree-council-4/resolution.md (decided by delegation,
  statement 21)"`. `sefirot[yesod].ratified.assigned`: append "aacs"; add the same `amended_by`.
- **T9.** `ruling.placements`: the Hod row's `occupant` → "babylonian, intake, journal, text
  analysis"; the Yesod row's → "anima_animus, aacs (+ gather / map layer)". Add `"amended_by":
  "tree-council-4 TC4-11"` to both. The table keeps 13 rows (`audit.py` line 91 checks it).
- **T10.** `meta.ratified_decisions[n = 4]`: add `"amended_by":
  "docs/audit/tree-council-4/resolution.md, TC4-11 (decided by delegation, statement 21)"` and
  `"amendment": "Hod holds the Babylonian reading, and the intake and journal when the person uploads;
  Chokhmah holds Jyotish; Yesod holds Anima / Animus and the AACS. Effect: namespace_stations
  babylonian = hod; route Qof, Tav."`. **Do not add an item 8** (`audit.py` line 35; C4-12).
- **T11.** `findings[1].evidence` → the text in C4-7 item 8. The verdict stays.
- **T12.** `ruling.proposals.input_routes.routes`: add `"babylonian": [4, 20]`.
- **T13.** Leave `ruling.routes`, `ruling.gather_contract` and the relay text as they are.

**B. The registry, `modules/profile/uprofile/registry/axes.json`**

- **R1.** `modules[code = babylonian]`: `station` → `"hod"`, `route` → `"22 10"`.
- **R2.** `axes[]`: the 26 `babylonian.*` entries that carry `"station": "chokhmah"` (lines 1001 to
  1293 at `3e158b4`; `babylonian.ayanamsa_deg` is one): `station` → `"hod"`. Afterwards all 48
  `babylonian.*` axes resolve to Hod (C4-13).
- **R3.** `stations[code = chokhmah].occupant` → "Jyotish"; `stations[code = hod].occupant` → "the
  Babylonian sky reading; intake: chat and journal"; `stations[code = yesod].occupant` → "Anima /
  Animus, the AACS, and the Yesod gather".
- **R4.** If the essence build has added `passages` rows: each of the 11 `babylonian.*` rows gets
  station `"hod"` and passage `{"path": 22, "letter": "Qof", "from": "hod", "to": "yesod"}`.

**C. The measure, `modules/visualizer/maps/clarity.json`**

- **C1.** `tables.body.row_stand_in` → `{"jyotish": ["babylonian"], "journal": ["babylonian"]}`
  (C4-2).
- **C2.** `tables.shared_weight.basis`: "The birth-chart (Chokhmah) weight" → "The birth-chart
  weight".
- **C3.** `tables.body.zone_defs.left_leg.basis`: append " The Babylonian reading stands in for the
  journal row (row_stand_in; tree-council-4, TC4-10)."
- **C4.** `tables.body.zone_defs.head_right.basis`: append " The Babylonian reading still stands in
  for the Jyotish row, as the backup chart (row_stand_in; tree-council-4, TC4-10 as corrected)."

**D. Code comments only** (no logic changes)

- **D1.** `modules/visualizer/resolver/fidelity.py` line 15: "The two birth-chart readings
  (Chokhmah)." → "The two birth-chart readings (Jyotish at Chokhmah, the Babylonian reading at Hod)."
  Line 380: "(tables.body.row_stand_in: the Babylonian reading fills the Jyotish row while Jyotish is
  absent)" → "(tables.body.row_stand_in: the Babylonian reading stands in for the Jyotish row and the
  journal row; each row takes the higher fidelity)".
- **D2.** `modules/descent/gather.py` line 30: "both namespaces relay whenever both are stored" →
  "both namespaces are gathered whenever both are stored (jyotish.* by the relay, babylonian.* with the
  lower stations)". Line 377: "# 3. lower stations: soir (Tzadi), intake and journal (Qof),
  anima_animus (at Yesod)" → "# 3. lower stations: soir (Tzadi), babylonian, intake and journal (Qof),
  anima_animus (at Yesod)".
- **D3.** `ui/prototype/js/app.js` `tree()`: the Hod entry's label "Chat + journal" → "Babylonian
  sky; chat + journal". Keep its ring on `FID.journal` (C4-17). The comment above the list: append
  "; Hod also holds the Babylonian reading (tree-council-4)".

**E. Tests and golden files** (from `modules/`)

- **E1.** `modules/descent/tests/test_descent.py`: lines 338 and 343, `(14, 9, 10)` → `(22, 10)`;
  lines 339 and 359, `"chokhmah"` → `"hod"`; line 332, the docstring "(babylonian.*, Chokhmah)" →
  "(babylonian.*, Hod)".
- **E2.** `python3 -m descent.tests.test_descent --write-golden`. It rewrites
  `modules/descent/tests/fixtures/gathered_routes.json`. Expected difference: 96 lines, the station
  (`"chokhmah"` → `"hod"`) and route (`[14, 9, 10]` → `[22, 10]`) of the 48 `babylonian.*` keys of
  `sample_full`. Nothing else.
- **E3.** The four committed scenes:
  - `python3 -m visualizer.resolver resolve --profile visualizer/samples/sample_full.json --armillary
    visualizer/astrofait/sphere.sample.json -o visualizer/renderer/scenes/sample_full.scene.json
    --validate`
  - for each of `sample_jyotish_only`, `sample_babylonian_only` and `sample_babylonian_place`:
    `python3 -m visualizer.resolver resolve --profile visualizer/samples/<s>.json -o
    visualizer/renderer/scenes/<s>.scene.json --validate`
  - Expected differences: as in "What a person will see differently", items 1, 2, 4 and 8.
- **E4.** `ui/prototype/js/data.js`: leave as it is. It is a dated copy of one insights run (CHANGELOG
  row 46) and keeps 32 old route stamps `[14, 9, 10]`.
- **E5.** No other test or golden file changes. `uprofile/tests/test_registry.py` passes once R2 is
  done. `insights/tests/test_engine.py` line 308 and `structure/tests/test_audit.py` line 110 name
  Chokhmah only for Jyotish or for a corrupted copy, and pass.

**F. The essence build** (for its builder, in its own files)

- **F1.** M2: `server/examrunner/pipeline.py` `score_borderline` opens `["jyotish", "pas", "qcae",
  "raadsr", "borderline"]`, without `"babylonian"` (C4-10). The same in `essence.md` lines 518 and
  1457 (G6).
- **F2.** The `passages` rows: R4.

**G. Documents**

- **G1.** `docs/audit/tree-of-life.md`: after the list under "Ratified decisions", add a dated
  paragraph: "Decided by delegation (statement 21), 2026-12-13: Hod holds the Babylonian reading
  beside the intake and journal; Chokhmah holds Jyotish; Yesod holds Anima / Animus and the AACS
  (`tree-council-4/resolution.md`)." In §3.2 ("Double occupation?") and in the §6 table row 2, add a
  dated note with the evidence of C4-7 item 8. The list of the owner's own decisions stays at three.
- **G2.** `docs/ARCHITECTURE.md` line 25: "Babylonian sky backup | Chokhmah" → "Babylonian sky backup |
  Hod". Line 275: "Hod (`intake.*`, `journal.*`) down Qof" → "Hod (`babylonian.*`, `intake.*`,
  `journal.*`) down Qof".
- **G3.** `docs/system-map.html`: in the parts table (line 479), after the intake row, add a row
  "Babylonian sky reading | Hod | `modules/babylonian/` | Code, tested in CI on a stub driver". At
  line 401, "Hod: Qof" → "Hod: Qof (babylonian.*, intake.*, journal.*)".
- **G4.** `docs/modules/babylonian.md` line 292: "station Chokhmah" → "station Hod (tree-council-4,
  TC4-3); route Qof, Tav". In "Beside Jyotish", add: "In the figure the reading stands in for Jyotish
  (Chokhmah's part) and for the journal (Hod's part); each part takes the higher fidelity
  (`tables.body.row_stand_in`)."
- **G5.** `docs/modules/profile.md` line 88: `babylonian` | Chokhmah | 14 9 10 → `babylonian` | Hod |
  22 10.
- **G6.** `docs/design/essence.md`:
  - line 98 (§0.2 table): the Chokhmah row → "Jyotish | `jyotish.*`"; the Hod row → "the Babylonian
    reading; chat and journal intake | `babylonian.*`, `intake.*`, `journal.*`";
  - line 232 (§1.1): "babylonian (Chokhmah)" → "babylonian (Hod)";
  - line 371 (§1.3): "Chokhmah (`babylonian`)" → "Hod (`babylonian`)"; "11 readings worked out on
    Chet" → "11 readings worked out on Qof";
  - lines 432 to 434 (§1.4): add "For the Babylonian reading, which sits at Hod, the birth data
    reaches Hod with no ruled channel until decision 4 is applied (tree-council-4, TC4-9 as
    corrected)";
  - lines 575 to 577: "Only Chokhmah's own functions read it" → "Only the home sphere's own functions
    read it: Chokhmah's for the Jyotish angles, Hod's for `babylonian.frame.lat`";
  - lines 518 and 1457: drop `babylonian` from M2 (F1); line 518's "Chokhmah (`jyotish`,
    `babylonian`)" → "Chokhmah (`jyotish`)";
  - line 537 (§2.3): the Chokhmah row → "Chokhmah (jyotish) | 14 Chet ח, Chokhmah → Tiferet | 13 | 4
    | 4"; the Hod row → "Hod (babylonian, intake, journal) | 22 Qof ק, Hod → Yesod | 13 | 0 | 1"; the
    totals stay;
  - lines 1262 to 1272 (Appendix A, the 11 `babylonian.*` rows): "Chokhmah | 14 Chet" → "Hod | 22
    Qof";
  - lines 1519 to 1520 (build plan groups): add a note that group 1 no longer holds all of Hod and
    group 2 spans Chokhmah and Hod.
- **G7.** `docs/PRD.md` station table: the Chokhmah row (line 199) → "Jyotish engine | `subject.birth.*`
  | `jyotish.*`: the Vedic chart and its time periods"; the Hod row (line 207) → "Babylonian engine;
  chat and journal intake | `subject.birth.*`; chat exports, journal entries, blog posts |
  `babylonian.*`: the ancient Babylonian birth reading; `journal.*` writing statistics, `intake.*`
  manifest".
- **G8.** `docs/design/axes.md` lines 586 and 588: "babylonian.* — Babylonian engine (Chokhmah)" →
  "(Hod)"; "Station: Chokhmah." → "Station: Hod."
- **G9.** `docs/design/derived-keys.md`: line 271, "Jyotish, Babylonian (Chokhmah)" → "Jyotish
  (Chokhmah), Babylonian (Hod)"; line 291, "Keter to Yesod and Chokhmah: copies" → "Keter to Yesod
  and Hod: copies"; rows 32 to 79 (lines 934 to 981), home "Chokhmah" → "Hod".
- **G10.** `docs/design/dimensionality.md`: line 374, "Babylonian engine (Chokhmah)" → "Babylonian
  engine (Hod since tree-council-4)". After the table at line 541, add: "Since tree-council-4
  (2026-12-13) `babylonian.*` sits at Hod and descends 22, 10 with the lower stations; the counts in
  this paper (here and at line 616) are of their date."
- **G11.** `docs/visualizer/clarity-and-scene.md`: line 598, "Hod chat and journal intake (and the
  text analysis)" → "Hod the Babylonian reading, chat and journal intake (and the text analysis)";
  line 624, the `left_leg` row: append "; the Babylonian reading stands in (row_stand_in)"; after that
  table, add: "`tables.body.row_stand_in`: the Babylonian reading stands in for the `jyotish` row and
  the `journal` row; each row takes the higher fidelity (tree-council-4, TC4-10 as corrected)."
- **G12.** `docs/visualizer/resolver.md` line 106: give the command for `sample_full` with
  `--armillary visualizer/astrofait/sphere.sample.json` (E3).
- **G13.** `docs/audit/tree-council-3/resolution.md`: add a dated line after the §0.2 table, after
  the §0.3 table and after TC3-4's condition: "Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7):
  the Babylonian reading sits at Hod; its channel is Qof 22; its bookkeeping is Hod's; its birth data
  reaches Hod off the paths until decision 4 is applied." After TC3-5, add: "Amended 2026-12-13 by
  tree-council-4 (C4-7 item 5): at Hod, the Babylonian reading's essence is the sky's first
  readings."
- **G14.** `docs/audit/council/resolution.md` (§2.1 table, and §3 row 11), `docs/audit/tree-council-2/resolution.md`
  (ruling 1) and `docs/audit/architecture-council/resolution.md` (§5.6): add a dated line under each:
  "Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7)", with the item's text from C4-7.
- **G15.** `TODO.md` line 162: after "`babylonian.*` at Chokhmah", add "(at Hod since tree-council-4,
  2026-12-13)".
- **G16.** Left as they are, as records of their date: `implementation_plan.md` (not edited by this
  council), `docs/research/product/architecture.md` line 503, `docs/research/babylonian-sky/integration.md`
  lines 60 and 328, `docs/audit/data-chain/review.md` line 314, `docs/audit/tree-council-3/systems-designer.md`
  line 71, the four seat papers of this council, commit `bbd5b2c`.
- **G17.** Not changed: `modules/polar/` and `docs/design/polar-spec.json` (C4-22), the symbol
  lexicon, `ruling.routes`, every importance weight, `audit.py`.

**H. Commands that must pass afterwards**

From the repository root:

```
python3 modules/structure/audit.py
python3 -m unittest discover -s modules/structure/tests
(cd modules && for s in consistency qcae soir raadsr anima_animus aacs pas borderline descent insights writeup visualizer/resolver visualizer/astrofait babylonian polar; do python3 -m unittest discover -s $s/tests -t . || exit 1; done)
(cd modules/profile && python3 -m unittest discover -s uprofile/tests -t .)
(cd server && python3 -m unittest discover -s tests -t .)
(cd modules && python3 -m writeup.cli check)
(cd modules/visualizer/renderer && node headless_check.cjs)
```

Expected: the audit exits 0 and prints "INTEGRITY: OK", "DESIGN (ruling.design_edges, routes,
namespaces, proposals): OK", "OFF-PATH EDGES (Ari): 48 (21 in tracked documents, 27 in untracked
documents)", the routes row `babylonian | hod | 22 10 | Qof Tav`, He's feed column `input -> jyotish`
and the input routes line ending "babylonian 4 20". If T9 has already been applied, the off-path count
is lower by the edges T9 relabels. Every test suite ends "OK". The write-up check exits 0. The
headless check prints no error line. These all passed on the corrected list at `3e158b4` (C4-23). Run
them again once the other workflow's edits have landed.

---

## Departures noted on the way (not ruled here)

1. `audit.py` does not test a graph edge's stored path against its stations (D). Not added; no owner
   word asks for it.
2. `ruling.proposals.input_routes` has no AACS entry (D). Under decision 4 option A it would be
   `[4, 9]`, Bet then Resh, both downward, as Anima / Animus's. Owner-delegation T9 does not name the
   AACS. Not ruled here.
3. The polar data writes `made_at: "Da'at"` for cross-sphere lines, while TC3-6 rules them pooled at
   Yesod (D). Already listed by the third council.
4. The prototype's tree view is hard-coded and still draws the Golden Dawn lines (D). Change D3 touches
   only Hod's label.

## Where the council is unsure

1. **The case of kind for the Babylonian reading at Hod** rests on inferences (the omen sentences as
   articulated word; the point as Chokhmah's mark). No seat has read a text that sets reading by signs
   at Hod.
2. **Sha'arei Orah 3-4 and Pardes 8:24 on Hod** were read by the Lurianic seat in the first council
   and not confirmed by its resolution. They are cited here only through Hod's ratified basis.
3. **Whether every person gives a birth date.** The prototype sends a person to the birth page first
   (`ui/prototype/js/live.js` line 78, as D reports). No rule that the date is required was found.
   Statement 1 puts the birth chart at the heart of the app. Who is left with an empty Hod is in C4-9.
4. **The essence build in the working tree** may change how the gather is called. The scratch audit
   ran against the committed `audit.py` and `tree.json`. Rerun it, and the descent and registry tests,
   after that build lands.
5. **The owner-delegation paper was still being written** when the corrections were made. C4-2, C4-4,
   C4-5, C4-6 and C4-7 cite its points T1, T9, T11 and T24 as read on 2026-12-13. If any of them
   changes, those corrections should be read again.
6. **The count by person** (C4-1) assumes every exam is taken. No usage data exists to say which kind
   of person is most common.

## Questions for the owner

*Rewritten after verification, 2026-12-13. The first question was answered against the owner's words
(C4-2); it is replaced.*

1. **One reading can now light two parts of the figure.** For a person with no Jyotish chart, the
   Babylonian reading lights Chokhmah's part, as the backup chart of the approved plan. For a person
   with no journal, it also lights Hod's part. Is that what you want? *Assumed meanwhile: yes* (C4-2).
   Saying no would leave Chokhmah's part dark for a person who gives a birth date without a time or
   place.
2. **Should the tree keep a lasting count: one module on each side sphere?** The council read
   "balanced" that way for this decision only (TC4-1 item 2, as corrected in C4-1). *Assumed
   meanwhile: no lasting rule.* A later placement on a side sphere, such as the numerology register,
   would be weighed on its own.
3. **Should the birth date be required before the exams?** Without it, Hod and Chokhmah stay empty
   for a person who uploads nothing (C4-9). *Assumed meanwhile: no.* The app keeps sending a person
   to the birth page first, as it does now, and asks nothing more.

---

## Changes made in this resolution

- `docs/audit/tree-council-4/resolution.md` (this file) and [`rulings.json`](rulings.json). No other
  file was changed.
- 2026-12-13, after verification: the same two files. The corrections were tested on scratch copies
  under `/tmp/claude-0/s/459751242621/scratchpad/balance/`. Nothing was committed.
- 2026-12-13, when the move was applied: one dated note under item 4 of "What a person will see
  differently" (the explain entries that change). No ruling changed.
