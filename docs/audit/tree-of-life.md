# Audit: the module structure against the Tree of Life and Sefer Yetzirah

## Ratified decisions

The owner has decided:

1. **The tree is the Lurianic (Ari) tree.** Kircher's tree, chosen first, has been replaced.
   Where this audit uses the Kircher / Golden Dawn paths, the Ari tree now governs.
2. **The seven double letters take the planets of the Short / Long recension** of Sefer
   Yetzirah: Bet Saturn, Gimel Jupiter, Dalet Mars, Kaf Sun, Peh Venus, Resh Mercury, Tav Moon.
3. **The RAADS-R cover-page gender field means the gender the subject identifies with.**

Decided by delegation (statement 21), 2026-12-13: Hod holds the Babylonian reading beside the intake
and journal; Chokhmah holds Jyotish; Yesod holds Anima / Animus and the AACS
(`tree-council-4/resolution.md`).

The council's three opinions are reconciled in
[`council/resolution.md`](council/resolution.md). It gives:

- the station placements;
- the Ari path table, with letters derived from the Sefer Yetzirah classes and order;
- the ruling on how the light reaches the outputs: through Yesod only, with direct reads of a
  vessel limited to provenance;
- its consequences for the visualizer and insights designs;
- the decisions still open.

`modules/structure/tree.json` and `audit.py` have been updated to match. The text below is the
audit as written.

The owner asked "to check the way the modules interact with each other and perform an audit that
ensures the data structure complies with the 'tree of life' sephiroth and the sefer yetzirah."
This document does three things. It states the two reference structures and where they come from.
It draws the module interaction graph as the documents declare it. It then audits that graph
against the reference structures, gives a verdict per item, and closes with a proposed
restructuring for the owner to ratify. No existing file was changed.

Machine-readable versions:
[`modules/structure/tree.json`](../../modules/structure/tree.json) (stations, paths, graph,
findings), [`modules/structure/audit.py`](../../modules/structure/audit.py) (integrity check and
tables; run `python3 audit.py` from `modules/structure/`) and
[`modules/structure/proposed_lexicon_kabbalah.json`](../../modules/structure/proposed_lexicon_kabbalah.json)
(62 proposed lexicon entries).

**How the traditional statements are known.** Each statement about the Tree or Sefer Yetzirah
(SY) carries an access mark, following the lexicon's `sources[].access` convention. Here every
one is `recall`. A full-text translation could not be read because this session's network
policy refused the host, so no statement below is marked `full text`. Where recall is uncertain,
the confidence is stated: low or medium-low for the Saadia and Gra planet tables, and the Gra
tree is not reproduced at all. Chapter and mishnah numbers follow the Gra-Ari recension as
numbered in Aryeh Kaplan, *Sefer Yetzirah: The Book of Creation* (1990); other editions number
differently. Westcott's (1887) and Kalisch's (1877) translations are the texts to
check against.

**What was read.** `docs/ARCHITECTURE.md`, `docs/OBJECTIVE.md`, `docs/index/dimensions.md`,
`docs/index/jyotish-and-tools.md` A5, every `docs/modules/*.md`, `modules/symbols/SCHEMA.md` and
the lexicon (via `symbols.py validate` and a scan of all 252 entries). Also read, because they
declare feeds: the visualizer layer documents `docs/visualizer/{skybox,metals,motion}.md`. These
were untracked in git at audit time, so their edges are kept apart and marked in the graph.
`modules/consistency/`, `modules/insights/` and `modules/intake/adapters/journal.py` appeared
while the audit ran. They are untracked and still being written, so they were not audited; the
proposal only places them.

---

## 1. The reference structures

### 1.1 The Tree of Life

**The ten sefirot** (recall; sources: Cordovero, *Pardes Rimonim*; Kircher, *Oedipus Aegyptiacus*
II, 1652; Golden Dawn correspondences as printed in Crowley, *777*, 1909; body members from
*Tikkunei Zohar*, second introduction, "Patach Eliyahu"):

| # | Sefirah | Meaning | Pillar | Triad | Body (Patach Eliyahu) | Golden Dawn sphere |
|---|---|---|---|---|---|---|
| 1 | Keter | crown; will before differentiation | middle | supernal | (not given a member) | primum mobile |
| 2 | Chokhmah | wisdom; the first point, the father (Abba) | right | supernal | brain | zodiac (mazzalot) |
| 3 | Binah | understanding; the mother (Imma), the palace that gives form | left | supernal | heart ("Binah is the heart") | Saturn |
| 4 | Chesed | loving-kindness; outflow | right | ethical | right arm | Jupiter |
| 5 | Gevurah | strength; restraint, judgement (din) | left | ethical | left arm | Mars |
| 6 | Tiferet | beauty; balance of 4 and 5, the centre | middle | ethical | torso | Sun |
| 7 | Netzach | victory, endurance; appetite | right | astral | right thigh | Venus |
| 8 | Hod | splendour; acknowledgement, articulated form | left | astral | left thigh | Mercury |
| 9 | Yesod | foundation; covenant, union, gathers all above into Malkhut | middle | astral | sign of the covenant | Moon |
| 10 | Malkhut | kingdom; Shekhinah, receives all, has no light of its own | middle | (alone) | mouth ("the Oral Torah") | the elements |

- **Da'at** (knowledge) is the hidden union of Chokhmah and Binah on the middle pillar. Where Keter
  is left out of the count, Da'at is counted in its place, so the number stays ten (SY 1:4, "ten
  and not nine, ten and not eleven"). The Golden Dawn treats it as the non-sefirah over the Abyss.
- **Three pillars:** right (mercy: Chokhmah, Chesed, Netzach); left (severity: Binah, Gevurah,
  Hod); middle (balance: Keter, [Da'at], Tiferet, Yesod, Malkhut).
- **Three triads and Malkhut:** supernal (1-3), ethical or moral (4-6), astral or natural (7-9),
  and Malkhut alone.
- **Four worlds**, on two schemes:
  - *YHVH scheme* (used in `tree.json` as `world`). The tip of the Yod is Keter; Yod is Chokhmah
    and Atzilut (emanation); He is Binah and Beriah (creation); Vav is the six from Chesed to
    Yesod and Yetzirah (formation); the final He is Malkhut and Assiah (action).
  - *Triad scheme* (`world_alt_by_triad`). Atzilut is the supernal triad, Beriah the ethical,
    Yetzirah the astral, Assiah Malkhut.
  - In Lurianic teaching each world holds a whole tree; both schemes above are simplifications of
    that.

**The 22 paths: three arrangements.**

- **Kircher / Golden Dawn tree (audited here).** Paths 11-32 run in alphabet order: 11 Alef
  Keter-Chokhmah, 12 Bet Keter-Binah, 13 Gimel Keter-Tiferet, 14 Dalet Chokhmah-Binah, 15 He
  Chokhmah-Tiferet, 16 Vav Chokhmah-Chesed, 17 Zayin Binah-Tiferet, 18 Chet Binah-Gevurah, 19 Tet
  Chesed-Gevurah, 20 Yod Chesed-Tiferet, 21 Kaf Chesed-Netzach, 22 Lamed Gevurah-Tiferet, 23 Mem
  Gevurah-Hod, 24 Nun Tiferet-Netzach, 25 Samekh Tiferet-Yesod, 26 Ayin Tiferet-Hod, 27 Peh
  Netzach-Hod, 28 Tzadi Netzach-Yesod, 29 Qof Netzach-Malkhut, 30 Resh Hod-Yesod, 31 Shin
  Hod-Malkhut, 32 Tav Yesod-Malkhut. In this arrangement a letter's class has nothing to do with
  the path's geometry: Alef is a diagonal, Dalet a horizontal.
- **Ari (Lurianic) tree** (Vital, *Etz Chaim*, as diagrammed by Kaplan; recall). The letter class
  follows the geometry:
  - the 3 horizontals (Chokhmah-Binah, Chesed-Gevurah, Netzach-Hod) are the mothers;
  - the 7 verticals (Keter-Tiferet, Tiferet-Yesod, Yesod-Malkhut, Chokhmah-Chesed,
    Chesed-Netzach, Binah-Gevurah, Gevurah-Hod) are the doubles;
  - the 12 diagonals are the simples.

  Compared with the Golden Dawn tree it has no Netzach-Malkhut or Hod-Malkhut path, so Malkhut
  hangs from Yesod alone. It adds two crossing diagonals, Chokhmah-Gevurah and Binah-Chesed. If
  SY 3:4 ("fire above, water below, air between") is followed, the horizontals would carry Shin
  (top), Alef (middle) and Mem (bottom). That is an inference; the per-letter assignment of the
  doubles and simples on this tree is not reproduced here.
- **Gra tree** (Elijah of Vilna). It differs again from the Ari tree. Recall is not good enough to
  list it path by path; Kaplan's edition diagrams it. It is named so the owner can choose it, and
  it is not audited.

### 1.2 Sefer Yetzirah

All `recall`, Gra-Ari numbering.

- **1:1-2.** "Thirty-two wondrous paths of wisdom": ten sefirot *belimah* (of nothingness, or
  closed) and 22 letters of foundation, which are 3 mothers, 7 doubles and 12 simples (also
  rendered "elementals").
- **1:3-5.** The ten sefirot are like the ten fingers, five against five, with the covenant of
  unity in the middle. They are "ten and not nine, ten and not eleven" (1:4). Their measure is ten
  depths in five opposed pairs: beginning and end, good and evil, above and below, east and west,
  north and south (1:5).
- **1:9-12.** The breath of the living God; breath from breath (air); water from breath, in which
  chaos, void, mire and clay are engraved (earth comes from water); fire from water.
- **1:13.** The six extremities are sealed with the six permutations of Yod-He-Vav. One commonly
  printed assignment is above YHV, below YVH, east HYV, west HVY, south VYH, north VHY. Editions
  differ in which permutation goes to which direction.
- **Ch. 3, the three mothers.** Alef, Mem, Shin: a great secret sealed with six rings. Mem is
  water, Shin fire, Alef air, which "decides between them" (3:4). In the universe: water below,
  fire above, air between. In the year: cold, hot, temperate. In the soul: belly, head, chest.
  Earth is not a mother.
- **Ch. 4, the seven doubles.** Bet, Gimel, Dalet, Kaf, Peh, Resh, Tav each have two sounds, hard
  and soft (4:1), and a pair of opposites. In the Gra order (4:2-3) these are wisdom/folly,
  wealth/poverty, seed/desolation, life/death, dominance/subjugation, peace/war, grace/ugliness;
  the Short version lists the same pairs in another order. The doubles are the six directions plus
  the holy palace in the middle, which bears them all (4:3). In the universe, the year and the
  soul they are the seven planets, the seven days, and the seven gates of the head: two eyes, two
  ears, two nostrils, the mouth (4:6-14).
- **Ch. 5, the twelve simples.** He, Vav, Zayin, Chet, Tet, Yod, Lamed, Nun, Samekh, Ayin, Tzadi,
  Qof are:
  - the twelve diagonal boundaries (5:2);
  - the twelve signs, Aries to Pisces in order;
  - the twelve months, Nisan to Adar;
  - the twelve faculties (Short order: sight, hearing, smell, speech, taste, coition, action,
    motion, anger, laughter, thought, sleep; the Gra order differs);
  - the twelve leading organs.
- **6:1-3.** The Teli is in the universe like a king on his throne, as the cycle is in the year
  and the heart in the soul. Commentators read the Teli as the celestial dragon or axis. Shabbetai
  Donnolo (*Sefer Hakhmoni*, 946; recall) reads it with the head and tail of the dragon, the lunar
  nodes.
- **The cube of space.** The text gives six directions, a centre and twelve diagonal boundaries,
  which are the faces, centre and edges of a cube. Assigning the letters to a cube as such is a
  later construction (Golden Dawn; Paul Foster Case). It is not a statement of SY.

**Planet-to-double-letter tables.** This is where the recensions disagree. The confidence is that
of recall, stated per column.

| Letter | Short | Long | Saadia | Gra | Golden Dawn |
|---|---|---|---|---|---|
| Bet | Saturn | Saturn | Sun | Moon | Mercury |
| Gimel | Jupiter | Jupiter | Venus | Mars | Moon |
| Dalet | Mars | Mars | Mercury | Sun | Venus |
| Kaf | Sun | Sun | Moon | Venus | Jupiter |
| Peh | Venus | Venus | Saturn | Mercury | Mars |
| Resh | Mercury | Mercury | Jupiter | Saturn | Sun |
| Tav | Moon | Moon | Mars | Jupiter | Saturn |
| *Confidence* | medium | medium | low | medium-low | high |

The Short and Long columns are the Chaldean order (Saturn to Moon) laid on B-G-D-K-P-R-T. The
Saadia column, as recalled, is the same cycle started at the Sun. The Golden Dawn order does not
come from any SY recension.

**Choices used in the audit:**

- the Kircher / Golden Dawn tree for path geometry, with the Ari tree given wherever it changes a
  finding;
- the YHVH scheme for the four worlds;
- the Short / Long planet table as the working attribution, because it is the only one that
  agrees with an order the project already holds (the lexicon's metal sequence, section 4).

Every per-recension value is kept in `tree.json` (`paths[].sy_attribution`).

---

## 2. The module interaction graph as it stands

Nodes are modules, the inputs, the store, the metric, each visualizer channel and the write-up.
Edges are every feed a document declares. The full list of 75 edges, each with its `file:line`,
is in the appendix and in `tree.json`. Of these, 59 come from tracked documents and 16 from the
untracked visualizer layer documents.

**Structural facts** (from `audit.py`):

| | Tracked documents | With the untracked visualizer documents |
|---|---|---|
| Nodes | 21 | 25 |
| Edges | 59 | 75 |
| Sources (no in-edge) | `input`, `pasf_kb` | also `vis.form` (referenced by motion.md, no document) |
| Sinks (no out-edge) | `analysis_tool`, the six channels, `writeup` | `vis.clarity` stops being a sink (it feeds sky and metal); `vis.metal` is a new sink |
| Cycles | none | none |
| Connected components | 1 | 1 |

There are no cycles because nothing written downstream is read back upstream. The only loop is
internal to Anima / Animus: the polarity read feeds its own routing
(`docs/modules/anima-animus.md`, `docs/index/dimensions.md` §4.2). That is one module, so it is
not a graph edge.

**Module to module** (tracked; inputs, profile and outputs left out):

| Module | Fed by modules | Feeds modules |
|---|---|---|
| intake | none | none |
| jyotish | none | borderline, symbols |
| pas | none (pasf_kb is a tool) | borderline, symbols |
| qcae | none | borderline, raadsr, symbols |
| raadsr | qcae | borderline |
| soir | none | borderline, symbols |
| anima_animus | none | borderline, symbols |
| borderline | anima_animus, jyotish, pas, qcae, raadsr, soir | symbols |
| symbols | anima_animus, borderline, jyotish, pas, qcae, soir (bindings) | none (feeds only channels and write-up) |

Added 2026-12-12 (`docs/audit/data-chain/review.md` 13): `tree.json` now draws `aacs` at Yesod (fed by
none, feeds no module; writes `aacs.*`, read by Da'at and one insight) and `about_you` at Keter (the
`subject.*` part of the input record, asked once, read by Jyotish, the Babylonian reading, SOI-R norms,
the RAADS-R cover and the Anima / Animus routing). `audit.py` checks that every namespace a sefirah holds
in `ruling.namespace_stations` has a graph node there. The counts above are those of 2026-12-10.

Added 2026-12-12 (docs/VISION.md, seventeenth statement: "l agree with your three recommendations on
tiferet"; with the sixteenth, "drop copied feeds"): Tiferet now holds an instrument with its own questions
(the `borderline_pas` and `paibor` exams, every Borderline reading computed from those answers only) and the
balancing coordinate, separated: the coordinate is the one place where other spheres' readings meet, and it
reads only what descends to Tiferet (PAS by Yod, QCAE by Lamed, RAADS-R by Nun, Jyotish by Chet), each from
its home module's key. The two rising feeds are removed: SOI-R (Netzach, path 19 Samekh: `soir.behavior`,
`soir.desire_behavior_gap`) and Anima / Animus (Yesod, path 9 Resh: `anima_animus.projection`,
`anima_animus.stage`). `tree.json` drops their four graph edges (71 edges to 67 among the tracked
documents) and their path feeds (occupied paths 10 / 22 to 8 / 22; paths 9 and 19 are listed with the
verdict "removed" under `proposals.empty_paths`); Resh keeps the descent from the relay to the gather. The
feed values are no longer copied into `borderline.*`. In the table above, soir and anima_animus now feed
symbols only, and borderline is fed by jyotish, pas, qcae and raadsr. `audit.py`'s verdict line is unchanged
("complies under a named arrangement: 7, complies: 3, deviates: 10").

- **No feed in or out.** Chat intake has no feed to or from any other module. Its one out-edge goes
  to the "analysis tool" (`docs/modules/intake.md:13`), which has no specification and no
  consumer (`docs/ARCHITECTURE.md:61-62`). It joins the rest of the graph only through the shared
  `input` node.
- **The shape is a star, not a tree.** Six of the seven measuring modules feed the borderline
  composite, and only one module-to-module feed bypasses it: QCAE to RAADS-R.
- **RAADS-R is the only module with no lexicon binding** (bindings: jyotish 65, anima_animus 49,
  borderline 27, pas 9, soir 2, qcae 1).

**Feeds declared in one document and missing in another:**

1. QCAE to the Sound channel is declared at `docs/OBJECTIVE.md:232-233`. It is missing from the
   channel table at `:271`.
2. Jyotish to Borderline is in the feed table (`docs/modules/borderline.md:175-176`). It is
   missing from OBJECTIVE's list of what the composite synthesizes (`docs/OBJECTIVE.md:157-158`).
3. OBJECTIVE says Borderline uses the "QCAE empathy split" (`:158`). The declared feed is emotion
   contagion against perspective taking (`borderline.md:172`), not `qcae.split`.
4. OBJECTIVE's "optional supplementary screeners" (`:158`) are declared nowhere else.
5. The QCAE to RAADS-R cross-check (`docs/OBJECTIVE.md:229-230`) does not appear in
   `docs/modules/raads-r.md` or `docs/modules/qcae.md`.
6. Texture reads a RAADS-R "structure" subscale (`docs/OBJECTIVE.md:267`) that does not exist
   (`docs/modules/raads-r.md:185-188`).
7. No source-module document (pas, qcae, raads-r, soi-r, anima-animus, jyotish) declares its
   outgoing feeds. They are declared only from the target side, in `borderline.md:162-176` and
   OBJECTIVE §4. Anima / Animus is the exception: it declares its write-up and lexicon links
   (`anima-animus.md:56`, `:82`, `:188-193`).
8. `docs/index/dimensions.md` is out of date against the documents it indexes:
   - its line references no longer match (it cites `qcae.md:282-303`, but `qcae.md` has 116
     lines; it cites OBJECTIVE's channel table at `:256-261`, which is now `:265-272`);
   - it says `soir.desire_behavior_gap` has no target, but `borderline.md:169` now names DSM
     criterion 4;
   - its Anima / Animus key list (`figure.classical|compensatory|eros`) predates the module's
     current `figure.step.1-6`;
   - its namespace list omits `symbol.*` (`OBJECTIVE.md:253`).

---

## 3. Mapping the modules to the Tree

### 3.1 Proposed assignment (as found)

Each station's reason comes from the sefirah's traditional meaning in section 1.1.

| Sefirah | Module / dimensions | Reason |
|---|---|---|
| Keter | **the inputs**: birth data, Wechsler scores, answers, chat exports | The source before any differentiation. No module sits here and there is no namespace for it. |
| Chokhmah | **Jyotish** (`jyotish.*`) | The first point, the seed given at birth; the Golden Dawn sphere of Chokhmah is the zodiac. |
| Binah | **PAS** (`pas.ei/rf/au.*`, `pas.digit_symbol`, `pas.normal_level`) | The mother that gives the seed form over time; Saturn, time and limit. PAS builds an inborn Primitive pattern into Basic and Contact layers through time. |
| Chesed | **QCAE** (`qcae.*`) | Loving-kindness, outflow towards the other: empathy. |
| Gevurah | **RAADS-R** (`raadsr.*`) | Restraint, boundary, judgement: circumscription, sensory boundary, and the only fixed diagnostic cut-points in the system. |
| Tiferet | **Borderline composite** (`borderline.*`) | The centre and heart, the balance of all; the most-connected station. The composite has no input of its own and balances every module into one coordinate of how the self holds together. |
| Netzach | **SOI-R** (`soir.*`) | Appetite and endurance; Venus. |
| Hod | **Chat intake** | Articulation, form in words; Mercury the messenger. |
| Yesod | **Anima / Animus** (`anima_animus.*`) | The covenant of union of male and female, the Moon, the store of images. The lexicon's `luna` reads Luna as the anima, and Jung's term for anima / animus is "soul-image" (CW 6, Definitions; recall), the name of this project's output. |
| Malkhut | **Universal Profile, the six channels, the write-up** (and the untracked sky, metal, motion, form layers) | Receives all, has no light of its own, the mouth. The profile computes nothing; the outputs make it manifest. |
| *Da'at* (uncounted) | the **analysis tool**, the **fidelity metric**, the **PASF knowledgebase** | Knowledge that is hidden or has no formula, and is not a module. |
| *the letters* | the **Symbol lexicon** | Not a station. It is fed by bindings from six modules and feeds every channel and the write-up, so it sits between the stations and the output as the letters sit between the sefirot. |

The Golden Dawn planets of the seven lower stations line up with these reasons in four places:
Netzach / Venus with SOI-R, Hod / Mercury with intake, Yesod / Moon with Anima / Animus, and
Binah / Saturn with PAS's time-laid layers. The other three (Chesed / Jupiter, Gevurah / Mars,
Tiferet / Sun) are neutral.

### 3.2 Testing the fit

- **All ten stations occupied?** Only if the inputs are counted as Keter. The documented modules
  number nine (`docs/OBJECTIVE.md:20-30`), and two of them sit off the stations (the lexicon on
  the letters; intake is at Hod). Keter holds something with no namespace.
- **Double occupation?** No module shares a station. Malkhut holds the profile, the six channels
  and the write-up, which is acceptable as a single receiving-and-manifesting stage. Da'at has
  three candidates.
  *Note, 2026-12-13 (tree-council-4, C4-7 item 8):* Malkhut holds the outputs as one stage that
  receives and manifests. Yesod holds Anima / Animus and the AACS, one masculine-feminine line read
  two ways (tree-council-4, TC4-5). Hod holds the Babylonian reading and, when the person uploads,
  the intake and journal (tree-council-4, TC4-6, as corrected). Every other counted station holds
  one module. Da'at is uncounted.
- **Pillars.** The right pillar (Jyotish, QCAE, SOI-R) expands outward: the given, empathy,
  appetite. The left (PAS, RAADS-R, intake) gives form: structure, boundary, words. The middle
  (inputs, Borderline, Anima / Animus, outputs) integrates. The content fits. The flow does not:
  no feed runs down either side pillar (paths 16, 18, 21, 23 are all empty).
- **Triads.**
  - Supernal triad: inputs, Jyotish and PAS are the two "given at birth" readings (natal chart,
    Primitive pattern). Two of its three paths carry feeds.
  - Ethical triad: QCAE, RAADS-R and Borderline is the one triangle whose three paths all carry
    feeds (19, 20, 22).
  - Astral triad: SOI-R, intake and Anima / Animus has no feed on any of its three paths, and Hod
    is cut off.
  - Malkhut receives on 29 and 32 but not on 31.
- **Da'at.** There is something hidden and uncounted, but it is three unrelated things, none of
  them specified.
- **Four worlds against the pipeline.** The input stage matches Atzilut and the rendered output
  matches Assiah. Scoring and the composite are not divided by a world boundary.
  - On the YHVH scheme, scoring (Binah in Beriah, everything else in Yetzirah) and the composite
    (Tiferet, Yetzirah) overlap.
  - On the triad scheme, scoring spans Atzilut (Jyotish, PAS), Beriah (QCAE, RAADS-R) and
    Yetzirah (SOI-R, Anima / Animus, intake). The composite sits in Beriah and is fed from
    Yetzirah below it.
  - The pipeline's three processing stages (score, compose, render) therefore do not line up with
    the worlds.

---

## 4. Paths: the existing feeds on the 22 paths

Station-to-station feeds under the as-found assignment, on the Kircher / Golden Dawn tree.
"Existing feed" lists only feeds in tracked documents unless marked.

| n | Letter | Class | SY attribution (Short; others in tree.json) | Joins | Ari tree | Existing feed | Proposed feed |
|---|---|---|---|---|---|---|---|
| 11 | א Alef | mother | air | Keter - Chokhmah | diagonal | input -> jyotish (`ARCHITECTURE.md:53`) | (keep) |
| 12 | ב Bet | double | Saturn (Gra Moon, GD Mercury) | Keter - Binah | diagonal | input -> pas (`ARCHITECTURE.md:39`) | (keep) |
| 13 | ג Gimel | double | Jupiter (Gra Mars, GD Moon) | Keter - Tiferet | vertical | unoccupied | subject.* -> borderline: the "optional supplementary screeners" (`OBJECTIVE.md:158`) |
| 14 | ד Dalet | double | Mars (Gra Sun, GD Venus) | Chokhmah - Binah | horizontal | unoccupied | jyotish.dasha / sade_sati -> pas: timing tag on PAS observations |
| 15 | ה He | simple | Aries / Nisan / sight | Chokhmah - Tiferet | diagonal | jyotish.dasha, jyotish.sade_sati -> borderline (`borderline.md:175-176`) | (keep) |
| 16 | ו Vav | simple | Taurus / Iyar / hearing | Chokhmah - Chesed | vertical | unoccupied | jyotish.dasha -> qcae: timing tag on QCAE retakes |
| 17 | ז Zayin | simple | Gemini / Sivan / smell | Binah - Tiferet | diagonal | pas.contact, .compensation, .digit_symbol, .regression -> borderline (`borderline.md:164-167`) | (keep) |
| 18 | ח Chet | simple | Cancer / Tammuz / speech | Binah - Gevurah | vertical | unoccupied | pas.rf.primitive -> raadsr: rigidity against circumscribed interests |
| 19 | ט Tet | simple | Leo / Av / taste | Chesed - Gevurah | horizontal | qcae -> raadsr cross-check (`OBJECTIVE.md:229-230`) | (keep; declare it in raads-r.md and qcae.md) |
| 20 | י Yod | simple | Virgo / Elul / coition | Chesed - Tiferet | diagonal | qcae.contagion_vs_perspective -> borderline (`borderline.md:172`) | (keep) |
| 21 | כ Kaf | double | Sun (Gra Venus, GD Jupiter) | Chesed - Netzach | vertical | unoccupied | qcae.affective / cognitive -> soir: empathy context for attitude |
| 22 | ל Lamed | simple | Libra / Tishrei / action | Gevurah - Tiferet | diagonal | raadsr.social_relatedness, .sensory_motor -> borderline (`borderline.md:170-171`) | (keep) |
| 23 | מ Mem | mother | water | Gevurah - Hod | vertical | unoccupied | intake.text.language -> raadsr.language |
| 24 | נ Nun | simple | Scorpio / Cheshvan / motion | Tiferet - Netzach | diagonal | soir.behavior, soir.desire_behavior_gap -> borderline (`borderline.md:168-169`) | (keep) |
| 25 | ס Samekh | simple | Sagittarius / Kislev / anger | Tiferet - Yesod | vertical | anima_animus.projection, .stage -> borderline (`borderline.md:173-174`) | (keep) |
| 26 | ע Ayin | simple | Capricorn / Tevet / laughter | Tiferet - Hod | diagonal | unoccupied | intake.text -> borderline.bollas.widening_gyre, .merger_through_affliction, dsm.8 |
| 27 | פ Peh | double | Venus (Gra Mercury, GD Mars) | Netzach - Hod | horizontal | unoccupied | intake.chat timeline -> soir.behavior (Peh, the mouth) |
| 28 | צ Tzadi | simple | Aquarius / Shevat / thought | Netzach - Yesod | diagonal | unoccupied | soir.desire -> anima_animus eros routing step |
| 29 | ק Qof | simple | Pisces / Adar / sleep | Netzach - Malkhut | **absent** | soir -> rhythm (`OBJECTIVE.md:270`); soir.* write; soir -> motion (untracked) | (keep) |
| 30 | ר Resh | double | Mercury (Gra Saturn, GD Sun) | Hod - Yesod | diagonal | unoccupied | intake.text partner language -> anima_animus.polarity.observer, .face |
| 31 | ש Shin | mother | fire | Hod - Malkhut | **absent** | unoccupied | intake.* namespace; intake -> write-up and insights |
| 32 | ת Tav | double | Moon (Gra Jupiter, GD Saturn) | Yesod - Malkhut | vertical | anima_animus -> sound (`OBJECTIVE.md:271`), -> write-up (`anima-animus.md:56`); write; motion (untracked) | (keep; under the proposal all channels arrive here) |

**Counts.**

- **11 of the 22 paths are occupied** by existing feeds: 11, 12, 15, 17, 19, 20, 22, 24, 25, 29
  and 32.
- **11 are unoccupied:** 13, 14, 16, 18, 21, 23, 26, 27, 28, 30 and 31.
- All 13 borderline feeds run on a path, and so does the QCAE to RAADS-R cross-check.

**Off-path.** 26 station-to-station edges join two sefirot with no path between them:

- 14 are feeds in tracked documents:
  - five inputs that enter below Keter's three paths (into QCAE, RAADS-R, SOI-R, Anima / Animus
    and intake);
  - nine channel or write-up feeds that go from an upper station straight to Malkhut:
    pas -> texture, raadsr -> texture, jyotish -> base colour and -> colour shift,
    qcae -> sound, borderline -> rhythm, -> sound and -> write-up, jyotish -> write-up.
- 5 are namespace writes to the profile in tracked documents (from PAS, Jyotish, RAADS-R,
  Borderline and QCAE).
- 7 are in the untracked visualizer documents.

They fall on ten pairs that have no path: Keter to Chesed, Gevurah, Netzach, Hod and Yesod; and
Chokhmah, Binah, Chesed, Gevurah and Tiferet to Malkhut. The pattern is simple: on the tree,
Malkhut is reached only through Netzach, Hod and Yesod, but the outputs read the upper stations
directly.

There are also 4 edges into or out of Da'at (off-tree by definition), 16 letter-layer edges (the
lexicon), and 6 internal Malkhut edges (profile to the write-up, and between visualizer layers).

**On the Ari tree.** There is no Netzach-Malkhut path, so SOI-R -> rhythm, the SOI-R write and
SOI-R -> motion go off-path, and occupancy falls to 10 of 22. The two extra diagonals
(Chokhmah-Gevurah, Binah-Chesed) carry no feed. Nothing else changes.

---

## 5. Sefer Yetzirah counts in the data

| Count | Where the project has it | Against SY | Reading |
|---|---|---|---|
| 3 | PAS: 3 dimensions × 3 levels (`pas.md`, `OBJECTIVE.md:42-61`); Anima / Animus: 3 reads (stage, polarity, type); lexicon `tria_prima` (sulphur, mercury, salt) | 3 mothers: air, water, fire | No correspondence is declared. `tria_prima` echoes `axiom_of_maria` in the lexicon, not the mothers. |
| 4 → 3 | Lexicon: `element_earth`, `element_water`, `element_air`, `element_fire` | 3 mothers; earth formed from water (1:11) | **Deviates.** There are four elements where SY has three and derives the fourth. It complies with the Golden Dawn, which gives earth to Tav as a second attribution. |
| 6 | Six visualizer channels (`OBJECTIVE.md:265-272`); the skybox frame: east (lagna behind the soul), up, south, north, west, below (`docs/visualizer/skybox.md:41-60`, untracked) | Six directions sealed with YHV (1:13), with the holy palace in the middle (4:3) | The channels match in count but have no orientation or pairing of opposites. The skybox is a literal six-direction frame with the soul at the centre, which is SY's six plus the palace. |
| 7 | Lexicon: `planet_saturn/jupiter/mars/venus/mercury` + `sol` + `luna` = 7; `metal_*` = 7, chained in Chaldean order (`metal_lead` precedes `metal_tin`, …); the metal ladder in `docs/visualizer/metals.md` (untracked); 7 instruments with a namespace (`OBJECTIVE.md:253`, less `symbol.*`) | 7 doubles: planets, days, gates | The count complies. The Chaldean order is the Short / Long recension's order on B-G-D-K-P-R-T, so the order **complies under the Short / Long recension** and deviates from the Gra and the Golden Dawn. No days, gates or opposites are held anywhere. |
| 9 | Jyotish: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu (`jyotish.md:16-17`); Vimshottari, 9 lords | 7 planets, plus the Teli (6:1-3) | **Deviates in count**. It complies if Rahu and Ketu are read as the Teli, which is not a planet. `metals.md:116` (untracked) already sends a node dasha to its dispositor and gives the nodes side channels (smoke, fleck), which is the same move. The lexicon has no Rahu, Ketu or Teli entry. |
| 12 | Jyotish: 12 sidereal rashis, Lahiri (`jyotish.md:15`), Mesha … Meena | 12 simples: He … Qof = Aries … Pisces, Nisan … Adar | The count and order comply, under a named zodiac. Jyotish is sidereal; SY's mazzalot are named constellations, and the Golden Dawn reads them tropically. The lexicon has no sign entries. Months and faculties are not held. |
| 27 | Jyotish: 27 nakshatras | none | No SY structure. (22 letters plus 5 final forms make 27, but SY does not count the final forms.) |
| 10 | PAS: 3 × 3 + Digit Symbol = 10 readings; `OBJECTIVE.md` §2 lists 9 modules (10 with the inputs as Keter) | 10 sefirot, "ten and not nine" (1:4) | PAS echoes "ten" internally. The module count is ten only by counting the inputs. |
| 13 | Borderline feeds (`borderline.md:162-176`) | none | No SY structure. |
| 22, 32 | none | 22 letters; 32 paths | **Deviates.** No count of axes, keys or feeds equals 22 or 32. Profile keys: PAS 12, QCAE 9, RAADS-R 5, SOI-R 4, Jyotish 19, Anima / Animus about 40, Borderline open-ended. |

---

## 6. Verdicts

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | Ten stations occupied | complies under a named arrangement (inputs counted as Keter) | §3.2; `OBJECTIVE.md:20-30` |
| 2 | Double occupation | complies under a named arrangement (Malkhut as one receiving stage) | §3.1. *Note, 2026-12-13 (tree-council-4, C4-7 item 8):* Malkhut holds the outputs as one stage that receives and manifests. Yesod holds Anima / Animus and the AACS, one masculine-feminine line read two ways (TC4-5). Hod holds the Babylonian reading and, when the person uploads, the intake and journal (TC4-6, as corrected). Every other counted station holds one module. Da'at is uncounted. |
| 3 | Da'at present and uncounted | complies | analysis tool (`intake.md:13`), fidelity (`OBJECTIVE.md:257-258`), pasf_kb |
| 4 | Pillars carry vertical flow | deviates | paths 16, 18, 21, 23 empty |
| 5 | Supernal triad | deviates | 14 empty |
| 6 | Ethical triad | complies | 19, 20, 22 all occupied |
| 7 | Astral triad | deviates | 27, 28, 30 empty; Hod cut off |
| 8 | Malkhut's three incoming paths | deviates | 31 empty (no `intake.*` namespace) |
| 9 | Tiferet as the centre | complies | 6 of its 8 paths occupied; all 13 borderline feeds on-path |
| 10 | Feeds off the paths | deviates | 26 edges, 10 pairs (§4) |
| 11 | Four worlds against the pipeline | deviates | scoring and composite share a world (§3.2) |
| 12 | Ari tree as the arrangement | complies under a named arrangement | loses path 29: 10 of 22 occupied |
| 13 | 7 planets, 7 metals against the 7 doubles | complies under the Short / Long recension | Chaldean chain in the lexicon |
| 14 | 9 grahas against the 7 doubles | complies under a named arrangement (nodes = Teli) | `jyotish.md:16-17`; SY 6:1-3 |
| 15 | 12 rashis against the 12 simples | complies under a named arrangement (sidereal zodiac) | `jyotish.md:15` |
| 16 | 4 elements against the 3 mothers | deviates (complies only under the Golden Dawn) | lexicon `element_*` |
| 17 | 6 channels against the 6 directions | complies under a named arrangement (count only; skybox frame) | `OBJECTIVE.md:265-272`; `skybox.md:41-60` |
| 18 | Axis totals against 10, 22, 32 | deviates | §5 |
| 19 | Feeds declared in one document and missing in another | deviates | §2, eight items |
| 20 | Lexicon as the letter layer | deviates | no Kabbalistic tradition, no letter, path or sign entries |

Totals: 3 comply, 7 comply under a named arrangement, 10 deviate.

---

## 7. Proposed restructuring (for the owner to ratify)

This is a proposal. Nothing in it has been applied to any module document.

### 7.1 Stations

| Sefirah | Proposed occupant | Change |
|---|---|---|
| Keter | `subject.*`, one input record per subject: birth data, Wechsler scores, answer sheets, raw journal / blog texts, chat exports | new; names Keter, so ten stations are ten by name (1:4) |
| Chokhmah | Jyotish | unchanged |
| Binah | PAS, with the PASF knowledgebase as its own reference corpus | pasf_kb moves out of Da'at |
| *Da'at* (uncounted) | cross-exam consistency check (`modules/consistency/`, being written) and the fidelity metric | new; the hidden knowledge of how the stations agree, driving clarity |
| Chesed | QCAE | unchanged |
| Gevurah | RAADS-R | unchanged |
| Tiferet | Borderline composite | unchanged; under option A below it also relays |
| Netzach | SOI-R | unchanged |
| Hod | the language station: chat intake, journal / blog intake of the subject's own writing (`modules/intake/adapters/journal.py`, being written), the text analysis (the "analysis tool", now specified), and an `intake.*` namespace | new inputs and namespace |
| Yesod | Anima / Animus, and the visualizer's map layer (profile to scene parameters, `symbol.active` evaluation) | adds the image layer: both are the "soul-image" |
| Malkhut | the rendered soul-image, the write-up, and an insights output (`modules/insights/`, being written) | the profile leaves the station |
| *vessels* | the Universal Profile: one namespace per station, never merged | not a station; this is `OBJECTIVE.md:7-8` in Lurianic terms (each sefirah its own vessel) |
| *letters* | the Symbol lexicon, with a new tradition `kabbalah.sefer_yetzirah` | adds the 22 letters, 22 paths, 10 sefirot, Da'at and the Teli (`proposed_lexicon_kabbalah.json`) |

### 7.2 Paths

The "Proposed feed" column of the table in section 4 fills all eleven empty paths. Most of the
proposed feeds use material the documents already name: the supplementary screeners, the
dasha / Sade Sati timing window, Bollas's "widening gyre" (talk that circles, read from text), the
desire / behaviour gap, and eros routing. Path 31 also closes the "no `intake.*` namespace" open
point in `ARCHITECTURE.md:154`.

### 7.3 The off-path reads into Malkhut: two options

- **Option A, strict.** The six channels and the write-up read only from Yesod (path 32), with
  Netzach (29) and Hod (31) on the Golden Dawn tree. Upper values reach Yesod through Tiferet
  (15, 17, 20, 22 into Tiferet, then 25). This makes the borderline station a relay that forwards
  every upper namespace intact as well as computing its composite, so the "never merged" rule
  (`OBJECTIVE.md:7-8`) still holds. The map layer at Yesod is the one place where profile values
  become scene parameters, which `docs/visualizer/*` already behaves as.
- **Option B, named arrangement.** Reading a station's vessel is not a feed. The profile is the
  vessels, and the outputs read them as Malkhut receives from all through the middle pillar. Only
  station-to-station feeds must lie on paths. Under B, the nine channel / write-up reads and the
  five writes stop counting as off-path. The five inputs below Keter remain off-path unless the
  `subject.*` record is read by each station through Keter's three paths (11, 12, 13).

### 7.4 Sefer Yetzirah alignment

- **Three mothers.** Keep the four elements as alchemy holds them, and add the mother letters as
  a separate tradition: Alef echoes air, Mem water, Shin fire. Earth is then marked as derived (or
  as Tav's under the Golden Dawn).
- **Seven doubles.** The working attribution is the one the lexicon's Chaldean order already
  follows (Short / Long). Rahu and Ketu bind to `sy_teli`, not to a letter.
- **Twelve simples.** Bind each simple letter to the rashi of the same name on `jyotish.lagna` and
  `jyotish.moon_sign`; the lexicon gains the signs it lacks.
- **Six directions.** Pair the six channels as three opposed directions:
  - base colour / colour shift (the colour that holds against the colour that moves);
  - texture / rhythm (form in space against form in time);
  - sound / clarity.

  The soul at the skybox centre is the holy palace.

### 7.5 What the owner must ratify

1. **Which tree.** Kircher / Golden Dawn (audited: 11 of 22 occupied), Ari (class follows
   geometry; Malkhut hangs from Yesod only; 10 of 22), or Gra (not reproduced here; it needs
   Kaplan's diagram or a full text).
2. **Which planetary attribution for the seven doubles.** Short / Long (matches the lexicon's
   Chaldean metal order), Gra, Saadia, or Golden Dawn. The Saadia and Gra columns above are recall
   at low and medium-low confidence; check them against a full text before relying on them.
3. **Which four-worlds scheme.** YHVH or triad.
4. **Option A or B** for the reads into Malkhut (§7.3).
5. **The station assignment itself**, especially:
   - SOI-R at Netzach against Yesod (Yesod is also the sexual covenant);
   - Anima / Animus at Yesod against Tiferet (the Sol-Luna union);
   - the Universal Profile as vessels against Yesod (the gatherer).
6. **Whether Rahu / Ketu are the Teli**, which keeps the planets at seven.
7. **Whether the proposed tradition `kabbalah.sefer_yetzirah`** and its 62 entries go into the
   lexicon. The validator would need the tradition id added to its list. The schema has no
   relation type for "joins two stations", so paths use `part_of` both ends.

---

## Appendix: every edge

Generated from `modules/structure/tree.json`. Stations follow the as-found assignment; "Path" is
the Golden Dawn path number, or why the edge is not station-to-station.

| # | From | To | Value | Declared at | Stations | Path |
|---|---|---|---|---|---|---|
| 1 | input | jyotish | birth date, local time, IANA zone, lat, lon | `docs/ARCHITECTURE.md:53; docs/modules/jyotish.md:11` | keter -> chokhmah | 11 |
| 2 | input | pas | weighted Wechsler subtest scores | `docs/ARCHITECTURE.md:39; docs/modules/pas.md:45` | keter -> binah | 12 |
| 3 | input | qcae | 31 answers | `docs/ARCHITECTURE.md:40` | keter -> chesed | off-path |
| 4 | input | raadsr | 80 answers | `docs/ARCHITECTURE.md:41` | keter -> gevurah | off-path |
| 5 | input | soir | 9 answers | `docs/ARCHITECTURE.md:42` | keter -> netzach | off-path |
| 6 | input | anima_animus | routing inputs, polarity and type reads | `docs/ARCHITECTURE.md:43; docs/modules/anima-animus.md:24-31` | keter -> yesod | off-path |
| 7 | input | intake | chat exports | `docs/ARCHITECTURE.md:27` | keter -> hod | off-path |
| 8 | intake | analysis_tool | chunk_NNN.txt + manifest.json | `docs/modules/intake.md:13; docs/ARCHITECTURE.md:61` | hod -> daat | off-tree (Da'at is not on the 22 paths) |
| 9 | pasf_kb | pas | PASF knowledgebase text (interpretation corpus) | `docs/OBJECTIVE.md:71-73; tools/pasf_kb.py:1-5` | daat -> binah | off-tree (Da'at is not on the 22 paths) |
| 10 | pas | borderline | feed pas.contact | `docs/modules/borderline.md:164` | binah -> tiferet | 17 |
| 11 | pas | borderline | feed pas.compensation | `docs/modules/borderline.md:165` | binah -> tiferet | 17 |
| 12 | pas | borderline | feed pas.digit_symbol | `docs/modules/borderline.md:166` | binah -> tiferet | 17 |
| 13 | pas | borderline | feed pas.regression | `docs/modules/borderline.md:167` | binah -> tiferet | 17 |
| 14 | soir | borderline | feed soir.behavior | `docs/modules/borderline.md:168` | netzach -> tiferet | 24 |
| 15 | soir | borderline | feed soir.desire_behavior_gap | `docs/modules/borderline.md:169` | netzach -> tiferet | 24 |
| 16 | raadsr | borderline | feed raadsr.social_relatedness | `docs/modules/borderline.md:170` | gevurah -> tiferet | 22 |
| 17 | raadsr | borderline | feed raadsr.sensory_motor | `docs/modules/borderline.md:171` | gevurah -> tiferet | 22 |
| 18 | qcae | borderline | feed qcae.contagion_vs_perspective | `docs/modules/borderline.md:172` | chesed -> tiferet | 20 |
| 19 | anima_animus | borderline | feed anima_animus.projection | `docs/modules/borderline.md:173` | yesod -> tiferet | 25 |
| 20 | anima_animus | borderline | feed anima_animus.stage | `docs/modules/borderline.md:174` | yesod -> tiferet | 25 |
| 21 | jyotish | borderline | feed jyotish.dasha | `docs/modules/borderline.md:175` | chokhmah -> tiferet | 15 |
| 22 | jyotish | borderline | feed jyotish.sade_sati | `docs/modules/borderline.md:176` | chokhmah -> tiferet | 15 |
| 23 | qcae | raadsr | cross-check of the autistic signature (low cognitive / high affective) | `docs/OBJECTIVE.md:229-230` | chesed -> gevurah | 19 |
| 24 | qcae | vis.sound | not specified | `docs/OBJECTIVE.md:232-233` | chesed -> malkhut | off-path |
| 25 | pas | vis.texture | PAS levels | `docs/OBJECTIVE.md:267` | binah -> malkhut | off-path |
| 26 | raadsr | vis.texture | sensory and 'structure' subscales (no 'structure' subscale exists) | `docs/OBJECTIVE.md:267` | gevurah -> malkhut | off-path |
| 27 | jyotish | vis.base_colour | Mahadasha lord, Moon nakshatra, lagna | `docs/OBJECTIVE.md:268` | chokhmah -> malkhut | off-path |
| 28 | jyotish | vis.colour_shift | Antardasha, Pratyantardasha, Sade Sati phase | `docs/OBJECTIVE.md:269` | chokhmah -> malkhut | off-path |
| 29 | soir | vis.rhythm | SOI-R facets | `docs/OBJECTIVE.md:270` | netzach -> malkhut | 29 |
| 30 | borderline | vis.rhythm | borderline coordinate | `docs/OBJECTIVE.md:270` | tiferet -> malkhut | off-path |
| 31 | anima_animus | vis.sound | anima / animus stage | `docs/OBJECTIVE.md:271` | yesod -> malkhut | 32 |
| 32 | borderline | vis.sound | borderline state vector | `docs/OBJECTIVE.md:271` | tiferet -> malkhut | off-path |
| 33 | fidelity | vis.clarity | fidelity metric | `docs/OBJECTIVE.md:272` | daat -> malkhut | off-tree (Da'at is not on the 22 paths) |
| 34 | profile | fidelity | coverage, retakes, consistency, confidence | `docs/OBJECTIVE.md:257-258` | malkhut -> daat | off-tree (Da'at is not on the 22 paths) |
| 35 | pas | profile | namespace pas.* | `docs/OBJECTIVE.md:252-253` | binah -> malkhut | off-path |
| 36 | jyotish | profile | namespace jyotish.* | `docs/OBJECTIVE.md:252-253` | chokhmah -> malkhut | off-path |
| 37 | soir | profile | namespace soir.* | `docs/OBJECTIVE.md:252-253` | netzach -> malkhut | 29 |
| 38 | raadsr | profile | namespace raadsr.* | `docs/OBJECTIVE.md:252-253` | gevurah -> malkhut | off-path |
| 39 | borderline | profile | namespace borderline.* | `docs/OBJECTIVE.md:252-253` | tiferet -> malkhut | off-path |
| 40 | anima_animus | profile | namespace anima_animus.* | `docs/OBJECTIVE.md:252-253` | yesod -> malkhut | 32 |
| 41 | qcae | profile | namespace qcae.* | `docs/OBJECTIVE.md:252-253` | chesed -> malkhut | off-path |
| 42 | symbols | profile | namespace symbol.* | `docs/OBJECTIVE.md:252-253` | letters -> malkhut | letter layer |
| 43 | anima_animus | writeup | operative figure's stage spread is primary | `docs/modules/anima-animus.md:56, :82` | yesod -> malkhut | 32 |
| 44 | jyotish | writeup | current dasha and Sade Sati context | `docs/OBJECTIVE.md:289-291` | chokhmah -> malkhut | off-path |
| 45 | borderline | writeup | composite with its contributing weights | `docs/OBJECTIVE.md:289-291` | tiferet -> malkhut | off-path |
| 46 | profile | writeup | each dimension's reading; changes since last snapshot | `docs/OBJECTIVE.md:289-291` | malkhut -> malkhut | internal (same station) |
| 47 | symbols | vis.texture | stored values of active symbols | `docs/OBJECTIVE.md:248, :274-276` | letters -> malkhut | letter layer |
| 48 | symbols | vis.base_colour | stored values of active symbols | `docs/OBJECTIVE.md:248, :274-276` | letters -> malkhut | letter layer |
| 49 | symbols | vis.colour_shift | stored values of active symbols | `docs/OBJECTIVE.md:248, :274-276` | letters -> malkhut | letter layer |
| 50 | symbols | vis.rhythm | stored values of active symbols | `docs/OBJECTIVE.md:248, :274-276` | letters -> malkhut | letter layer |
| 51 | symbols | vis.sound | stored values of active symbols | `docs/OBJECTIVE.md:248, :274-276` | letters -> malkhut | letter layer |
| 52 | symbols | vis.clarity | stored values of active symbols | `docs/OBJECTIVE.md:248, :274-276` | letters -> malkhut | letter layer |
| 53 | symbols | writeup | definitions, sources, correspondences | `docs/OBJECTIVE.md:248; docs/modules/symbols.md:73-74` | letters -> malkhut | letter layer |
| 54 | jyotish | symbols | 65 bindings (jyotish.* -> symbol) | `modules/symbols/lexicon/*.json bindings; docs/modules/symbols.md:45-48` | chokhmah -> letters | letter layer |
| 55 | anima_animus | symbols | 49 bindings (anima_animus.* -> symbol) | `modules/symbols/lexicon/*.json bindings; docs/modules/symbols.md:45-48; docs/modules/anima-animus.md:188-193` | yesod -> letters | letter layer |
| 56 | borderline | symbols | 27 bindings (borderline.* -> symbol) | `modules/symbols/lexicon/*.json bindings; docs/modules/symbols.md:45-48` | tiferet -> letters | letter layer |
| 57 | pas | symbols | 9 bindings (pas.* -> symbol) | `modules/symbols/lexicon/*.json bindings; docs/modules/symbols.md:45-48` | binah -> letters | letter layer |
| 58 | soir | symbols | 2 bindings (soir.* -> symbol) | `modules/symbols/lexicon/*.json bindings; docs/modules/symbols.md:45-48` | netzach -> letters | letter layer |
| 59 | qcae | symbols | 1 bindings (qcae.* -> symbol) | `modules/symbols/lexicon/*.json bindings; docs/modules/symbols.md:45-48` | chesed -> letters | letter layer |
| 60 | jyotish | vis.sky | 19 jyotish.* keys and engine JSON | `docs/visualizer/skybox.md:25-37` (untracked) | chokhmah -> malkhut | off-path |
| 61 | vis.clarity | vis.sky | clarity 0-1 -> star count | `docs/visualizer/skybox.md:39` (untracked) | malkhut -> malkhut | internal (same station) |
| 62 | jyotish | vis.metal | positions, dasha lords, Sade Sati, Dhaiya | `docs/visualizer/metals.md:87-101` (untracked) | chokhmah -> malkhut | off-path |
| 63 | symbols | vis.metal | symbol.active (nigredo, albedo, rubedo, viriditas, cauda_pavonis, sol_niger) | `docs/visualizer/metals.md:9-11, :101` (untracked) | letters -> malkhut | letter layer |
| 64 | vis.clarity | vis.metal | clarity -> roughness | `docs/visualizer/metals.md:309` (untracked) | malkhut -> malkhut | internal (same station) |
| 65 | vis.sky | vis.metal | horizon radiance -> envRim | `docs/visualizer/metals.md:310` (untracked) | malkhut -> malkhut | internal (same station) |
| 66 | vis.motion | vis.metal | tempo scale -> drift | `docs/visualizer/metals.md:311` (untracked) | malkhut -> malkhut | internal (same station) |
| 67 | vis.form | vis.motion | form.attempts, form.primary, form.tracks, form.hidden | `docs/visualizer/motion.md:19-27` (untracked) | malkhut -> malkhut | internal (same station) |
| 68 | qcae | vis.motion | qcae.* inputs normalised 0-1 | `docs/visualizer/motion.md:44-86` (untracked) | chesed -> malkhut | off-path |
| 69 | raadsr | vis.motion | raadsr.* inputs normalised 0-1 | `docs/visualizer/motion.md:44-86` (untracked) | gevurah -> malkhut | off-path |
| 70 | soir | vis.motion | soir.* inputs normalised 0-1 | `docs/visualizer/motion.md:44-86` (untracked) | netzach -> malkhut | 29 |
| 71 | pas | vis.motion | pas.* inputs normalised 0-1 | `docs/visualizer/motion.md:44-86` (untracked) | binah -> malkhut | off-path |
| 72 | borderline | vis.motion | borderline.* inputs normalised 0-1 | `docs/visualizer/motion.md:44-86` (untracked) | tiferet -> malkhut | off-path |
| 73 | anima_animus | vis.motion | anima_animus.* inputs normalised 0-1 | `docs/visualizer/motion.md:44-86` (untracked) | yesod -> malkhut | 32 |
| 74 | jyotish | vis.motion | jyotish.* inputs normalised 0-1 | `docs/visualizer/motion.md:44-86` (untracked) | chokhmah -> malkhut | off-path |
| 75 | symbols | vis.motion | lexicon symbol for ghost forms | `docs/visualizer/motion.md:29-31` (untracked) | letters -> malkhut | letter layer |
