# Each sphere keeps its essence; what is made from it is worked out at the passage

Design document for the owner. Nothing here has been built. It answers the nineteenth and twentieth
statements of `docs/VISION.md`:

> If it is possible to reduce derivatives except upon transformation sphere to sphere, do so. we
> should maintain the original essence except where it necessitates contact with other data for
> transformations upon the descent. Adam Kadmon emanates to man and there will be corruption in
> the world, but we do not need to enable excessive corruption

> 1) do what is best given my instructions 2) yes do this but make sure the old build is
> recoverable on other branch for testing 3) ensure compliance with that style of kabbalah and
> sefirot

**Which state this describes.** The working tree at commit `9aea7ce`, with the rewritten audit
`docs/design/derived-keys.md` (not yet committed) and its machine table
`/tmp/claude-0/s/459751242621/scratchpad/reduce/table.json`. The registry names **360 keys**; one more,
`consistency.score.paibor`, is registered only through the family `consistency.score.*`, so the table
has **361** rows. The build before any reduction is kept on branch `claude/pre-reduction-build` (on the
remote), which points at `9aea7ce`. The commit after it, `bd46235`, adds the number register, the PRD
and the changelog, and leaves the registry unchanged.

**The council has ruled, and its rulings were then verified.** The third tree council ruled on this
design: [`docs/audit/tree-council-3/resolution.md`](../audit/tree-council-3/resolution.md). Two verifiers
then tested the resolution and this design against the records and the code. All 40 of their findings
were confirmed. The council's rulings are corrected in the resolution's section "Corrections after
verification" (C1 to C25); this document is corrected to match. A section changed by a ruling is marked
"as ruled, TC3-n"; one changed after verification is marked "corrected, Cn". Where the owner's word is
needed, the section says so. The document ends with the build plan.

**Words used here.**

- **Sphere**: one sefira of the Tree of Life and the modules that sit on it (QCAE sits on Chesed).
- **Take**: one stored administration of an exam, or one run of a chart engine, in the profile store
  (an observation of role `take`).
- **Answer set**: answers stored on an observation of role `responses`: answers given in a session
  where their sphere has no take, or an observer's answers. An answer set is never a take.
- **Essence**: what a sphere received and keeps as it was: the person's answers, or what the sky or
  the page says before anything is made from it.
- **Reading**: any value made from the essence (a sum of answers, a total, a gap, a band, a rank).
- **Passage**: the channel (path) between two spheres, and the moment data crosses it.
- **Worked out**: computed when it is needed, from the stored essence, and not stored.
- **Opening a vessel**: the moment the code loads a sphere's stored takes for a date, so that readers
  further down can use them.
- **Relay** and **gather**: the two steps of `modules/descent/` that carry values down the tree to the
  outputs (the Tiferet relay and the Yesod gather).
- **Share**: one sphere's part of a polar line that draws on several spheres, worked out from that
  sphere's answers alone (section 8).
- **Pointer**: what a take stores for a fact kept in another sphere's record: where it is, not the
  value (sections 1.2 and 1.4).
- **TC3-n**: a ruling of the third tree council. **Cn**: a correction made after verification.

---

## 0. The project's tree, stated first

The owner asked that the reduction comply with "that style of kabbalah and sefirot". The project has
ruled what that style is. This section quotes the rulings; nothing in it is new, except where a
correction is marked.

### 0.1 Tradition and arrangement

- **The Lurianic (Ari) tree.** "The tree is the Lurianic (Ari) tree. Kircher's tree, chosen first,
  has been replaced" (`docs/audit/tree-of-life.md`, "Ratified decisions" 1;
  `docs/audit/council/resolution.md` §0, decision 1; `modules/structure/tree.json` `meta.arrangement`
  = `"ari"`).
- **Its 22 channels** follow "Pardes 7:1, editor's figure after *Or Ne'erav* VI:2". "No line from
  Netzach or Hod to Malkhut" (Pardes 7:3). The two crossing diagonals Chokhmah–Gevurah and
  Binah–Chesed are present (`council/resolution.md` §3, table "What is sourced, and what is derived").
- **Letter classes follow the line.** The 3 horizontals carry the mothers, the 7 verticals the
  doubles, the 12 diagonals the simples (`council/resolution.md` §3).
- **The letters on each line are derived, not read from a source.** "Kept as derived, and the
  `letter_derived` flag stays" (`docs/audit/tree-council-2/resolution.md`, ruling 2). Routes are
  stored by path number, so a later source would change only the labels.
- **The doubles take the Short / Long planets.** Bet Saturn, Gimel Jupiter, Dalet Mars, Kaf Sun, Peh
  Venus, Resh Mercury, Tav Moon (`council/resolution.md` §0, decision 2).
- **The four worlds are stages of the pipeline, each a whole tree.** Atzilut is the input, Beriah the
  scoring, Yetzirah the composition (Da'at, letters, relay, gather), Assiah the output
  (`tree-council-2/resolution.md`, ruling 3; `tree.json` `ruling.worlds`). The boundaries are
  contracts: "atzilut -> beriah: a stored observation", "beriah -> yetzirah: snapshot(as_of)",
  "yetzirah -> assiah: the gathered set on Tav (path 10)".
- **Corrected, C2: this design changes two of those contracts.** Beriah no longer writes the readings;
  it writes the essence, and each station's readings are worked out by its own `readings.py` when a
  vessel is opened, which happens inside Yetzirah's as-of step. So the Beriah row ("writes each
  station's own namespace, scored alone") and the boundary "beriah -> yetzirah: snapshot(as_of)" are
  amended on the owner's statement 20, item 2, with the named arrangement *Beriah's work is done when a
  vessel is opened; each station's `readings.py` is its Beriah code, called from Yetzirah*. The owner
  ratifies or refuses it (resolution, "For the owner", choice 6).

### 0.2 Which sefira holds which module

Ratified as is by the second council (`tree-council-2/resolution.md`, ruling 1; `tree.json`
`meta.ratified_decisions` 4; `ruling.namespace_stations`):

| Sefira | Holds | Namespaces |
| --- | --- | --- |
| Keter | the subject's input record | `subject.*` |
| Chokhmah | Jyotish | `jyotish.*` |
| Binah | PAS | `pas.*` |
| Da'at (uncounted) | the consistency check and the fidelity metric | `consistency.*`, `clarity.*` |
| Chesed | QCAE | `qcae.*` |
| Gevurah | RAADS-R | `raadsr.*` |
| Tiferet | Borderline, and the Tiferet relay | `borderline.*` |
| Netzach | SOI-R | `soir.*` |
| Hod | the Babylonian reading; chat and journal intake | `babylonian.*`, `intake.*`, `journal.*` |
| Yesod | Anima / Animus, AACS, and the Yesod gather | `anima_animus.*`, `aacs.*` |
| Malkhut | the scene, the write-up, the insights | `insights.*` and the scene namespaces |
| the vessels | the Universal Profile store: "one namespace per station, never merged" | not a station |
| the letters | the symbol lexicon, on the paths | `symbol.*` |

The council's placement table names Keter's occupant as "`subject.*` input record: birth data,
Wechsler scores, answer sheets, chat and journal exports" (`council/resolution.md` §2.1). As ruled,
TC3-1 and TC3-28, corrected C16: on the owner's statement 20 (item 2), the answer sheets are kept in each
station's vessel, and Keter's record keeps the givens that belong to no single station (section 1.2).
The audit's verdict "Ten stations occupied: complies under a named arrangement (inputs counted as
Keter)" still holds; its arrangement is renamed "the subject's givens counted as Keter" (C15).

### 0.3 Paths, letters and the direction of flow

Data moves **down** the tree. Malkhut has one inlet: "Malkhut receives shefa only through Yesod"
(Pardes 7:3, confirmed in `council/resolution.md` §1; `tree.json` `ruling.malkhut_inlet`: Yesod, path
10, Tav). Each station's values descend a fixed route to Yesod (`council/resolution.md` §4.4;
`tree.json` `ruling.routes`):

| Station | Route to Yesod | Then |
| --- | --- | --- |
| Keter, Da'at | 4 Bet ב (Keter–Tiferet), then 9 Resh ר (Tiferet–Yesod) | 10 Tav ת (Yesod–Malkhut) |
| Chokhmah | 14 Chet ח (Chokhmah–Tiferet), then 9 Resh | 10 Tav |
| Binah | 16 Yod י (Binah–Tiferet), then 9 Resh | 10 Tav |
| Chesed | 17 Lamed ל (Chesed–Tiferet), then 9 Resh | 10 Tav |
| Gevurah | 18 Nun נ (Gevurah–Tiferet), then 9 Resh | 10 Tav |
| Tiferet | 9 Resh | 10 Tav |
| Netzach | 21 Tzadi צ (Netzach–Yesod) | 10 Tav |
| Hod | 22 Qof ק (Hod–Yesod) | 10 Tav |
| Yesod | none: it is the gather | 10 Tav |
| the letters | the route of the station whose key the binding reads | |

- The other 13 channels (1 Shin, 2 Alef, 3 Mem, 5 Gimel, 6 Dalet, 7 Kaf, 8 Peh, 11 He, 12 Vav,
  13 Zayin, 15 Tet, 19 Samekh, 20 Ayin) carry no step of this descent. In the document graph that
  `audit.py` draws, 8 of the 22 channels carry a feed: 2 Alef (QCAE to RAADS-R), 10 Tav, 11 He and
  12 Vav (inputs to the chart engines and PAS), 14 Chet, 16 Yod, 17 Lamed and 18 Nun (into the
  Borderline coordinate). Running `python3 modules/structure/audit.py` today prints "INTEGRITY: OK" and
  "DESIGN (ruling.design_edges, routes, namespaces, proposals): OK".
- **Two rising feeds were removed** on the owner's word: SOI-R on Samekh (19) and Anima / Animus on
  Resh (9) no longer feed the coordinate. "Resh keeps the descent from the relay to the gather"
  (`tree-of-life.md`, "Added 2026-12-12"; statement 17).
- **The relay** "forwards every upper namespace intact, never merged, beside `borderline.*`". **The
  gather** "applies the as-of date and the module gates ... It records each key's route"
  (`council/resolution.md` §4.4). The relay does "No gate, no merge, no arithmetic"
  (`architecture-council/resolution.md` §2.3).
- **Writes.** "A module writes only its own namespace, its vessel. Malkhut writes only its own record
  ... Nothing Malkhut writes is read by a station as a source" (`council/resolution.md` §4.4,
  "Writes").
- **Inputs below Keter.** Answer sheets go to QCAE, RAADS-R, SOI-R, Anima / Animus and the intake
  with no channel of their own: Keter's only lines run to Chokhmah, Binah and Tiferet. Recording them
  "via Bet, as a label only" is recommended and not decided (`architecture-council/resolution.md` §4.1;
  `tree-decisions-explained.md`, decision 4). The decisions page adds: "Two of A's hops (Lamed, Nun)
  run upward."

### 0.4 How Da'at is treated

- Da'at is **not counted** among the ten: "ten and not nine, ten and not eleven" (SY 1:4). It sits
  **on the Keter–Tiferet line, Bet** (`council/resolution.md` §2.1 and §2.2; `tree.json` `daat`).
- It holds the **consistency check and the fidelity metric**. Its basis: "Da'at is the first king,
  through which mayin nukvin rise (EC 9:1, full text)" (`tree.json` `daat.ratified.basis`).
- The fidelity step is **the screen (masach)**: "The masach is the consistency check at Da'at ...
  Clarity is the screen's output" (`council/resolution.md` §4.2). "Reading vessel metadata is the
  masach's reading and is not a Malkhut read" (§5.1).
- Da'at changes **measure, not values**: "Text evidence changes the *measure* of a vessel (fidelity,
  consistency), never another station's value" (`architecture-council/resolution.md` §5.6).
- Edges into and out of Da'at are, in `audit.py`'s words, "off-tree (Da'at is not one of the 22
  channels; it sits on the Keter-Tiferet line)" (corrected, C19).

### 0.5 What the audit's verdict words mean

No file defines them. Their meaning here is an **inference** from how `tree-of-life.md` §6 and
`tree.json` `findings` use them. The three seats of the third council read them the same way, and its
resolution adopts this reading (§0.5 there):

- **complies**: the item fits the ratified tree as it stands (for example "Ethical triad: complies,
  19, 20, 22 all occupied").
- **complies under a named arrangement**: the item fits only if a stated reading is adopted, and the
  reading is named so the owner can ratify or refuse it (for example "Ten stations occupied: complies
  under a named arrangement (inputs counted as Keter)"; "9 grahas against the 7 doubles: complies
  under a named arrangement (nodes = Teli)").
- **deviates**: the item does not fit, and the evidence says what is missing (for example "Feeds off
  the paths: deviates, 26 edges").

### 0.6 How the owner's ruling is read here (corrected, C1, C5, C10)

Statement 19 allows a derivative only "upon transformation sphere to sphere", and keeps "the original
essence except where it necessitates contact with other data". Read against section 0.3:

- Inside a sphere, only the essence is stored, with its bookkeeping (dates, versions, provenance,
  pointers).
- A reading made from one sphere's essence is not stored. It is **removed** when nothing reads it, or
  **worked out** by one function each time its vessel is opened, and leaves by its sphere's first
  channel when something further down reads it.
- A new stored value is made only where data from different spheres meets: the Borderline coordinate
  at Tiferet, Da'at's comparisons, divergences and ask-once record, the active symbols (the letters) and the
  fired insights (Malkhut). The SOI-R norm position (Netzach meets Keter) was in this list until the owner's
  choice 8 was settled by delegation (T8 of `docs/OPEN-ITEMS.md`, 2026-12-19): it is worked out on Tzadi from
  SOI-R's answers and the About you answers the take points to, and stored no more (group 3, section 1.3).
- The cross-sphere polar positions would also be made where data meets, at the Yesod gather, but not
  stored (section 8).

Three of these readings need the owner's confirmation (resolution, "For the owner", choice 5):

- **(a)** "The coordinate is the only place mixing happens" (statement 17) is read as the only mixing
  at Tiferet (TC3-17). Four records say "the coordinate is the one mixing point" with no such limit
  (`docs/ARCHITECTURE.md` line 32, `docs/system-map.html` line 488, `tree-of-life.md` line 243,
  `docs/modules/borderline.md` line 231). So this reading narrows a recorded ruling (C1). The polar
  pooling at Yesod is open only if the owner confirms it.
- **(b)** "Sums of answers worked out where they are read" (statement 20) is read as one function per
  reading, run each time the vessel is opened, never stored. It replaces the earlier rule "Each fact has
  one place it is computed, at the stage where its inputs are settled, and later stages read it"
  (`docs/ARCHITECTURE.md`, "The tree ruling") (C5).
- **(c)** Whether the values made where spheres meet may stay stored under "each sphere should store
  only its answers" is not settled by any ruling (C10).

---

## 1. What each sphere stores after the change

### 1.1 The counts (corrected, C3, C9, C13, C21, C22, C23)

From the audit's table (361 rows). "Stored after" is essence, made where spheres meet, bookkeeping
and the doubtful keys left untouched.

| Module (sphere) | Essence keys | Made where spheres meet | Bookkeeping | Doubtful | Stored after | Worked out at the passage | Removed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| borderline (Tiferet) | 0 | 1 | 9 | 0 | 10 | 55 | 31 |
| anima_animus (Yesod) | 4 | 0 | 0 | 0 | 4 | 34 | 13 |
| babylonian (Hod) | 33 | 0 | 4 | 0 | 37 | 11 | 0 |
| pas (Binah) | 0 | 0 | 0 | 0 | 0 | 21 | 16 |
| jyotish (Chokhmah) | 17 | 0 | 1 | 0 | 18 | 13 | 0 |
| journal (Hod) | 15 | 0 | 0 | 0 | 15 | 1 | 3 |
| soir (Netzach) | 0 | 3 | 4 | 0 | 7 | 8 | 2 |
| consistency (Da'at) | 0 | 3 | 0 | 0 | 3 | 11 | 2 |
| subject (Keter) | 6 | 0 | 2 | 6 | 14 | 0 | 0 |
| qcae (Chesed) | 0 | 0 | 0 | 0 | 0 | 10 | 1 |
| intake (Hod) | 5 | 0 | 1 | 0 | 6 | 1 | 3 |
| raadsr (Gevurah) | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| insights (Malkhut) | 0 | 1 | 2 | 0 | 3 | 0 | 0 |
| aacs (Yesod) | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| symbol (the letters) | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| **Total** | **80** | **9** | **23** | **6** | **118** | **172** | **71** |

Of the 172 worked out, 11 have no producer today (Borderline slots whose instruments are not asked);
of the 71 removed, 17 have none. A person who takes everything holds at most 333 values today and 118
after (`derived-keys.md`, "The totals"; the 333 includes `consistency.score.paibor`, which a person holds
when PAI-BOR answers are compared).

**Since then (2026-12-13, decided by delegation, T11 of `docs/OPEN-ITEMS.md`).** The journal's essence is its
entries, kept as answer rows, not its counts. Of the journal's 15 stored counts, 2 are now worked out
(`journal.entries_count`, `journal.words`) and 13 removed. The journal row above then reads 0 stored, 3 worked
out, 16 removed, and the totals 103 stored, 174 worked out, 84 removed (the registry's counts). The table keeps
the audit's figures.

**And since group 5 and group 5b (2026-12-20).** The pas row keeps its figures (21 worked out, 16 removed). Group 5 left 19 of the 21
worked-out readings stored on a new take, marked `kept_stored` in the registry. Group 5b (X22 (ii) of `docs/OPEN-ITEMS.md`, decided
by delegation, 2026-12-20) takes them out: a new PAS take stores none of the 21, and none of the key observations a PASQ part or a
supplement folded into the take would have given. One thing stays stored: a session that gives the supplements and no PAS take
stores 12 of the 21 as key observations, as the scorer made them, because with no take they are all the profile's PAS block has (the
block's observation, with the scale fields the clarity reads, is the latest of them). Those 12 passages rows keep `kept_stored`, now
with that reason. The registry holds this, not a list in code (see "Group 5b, as built").

**And since X13 of `docs/OPEN-ITEMS.md` (2026-12-13, decided by delegation, applied with group 2).**
`babylonian.omens` is essence by the test of section 1.4 (b) and held stored. The babylonian row then reads 38 stored
and 10 worked out, and the totals 104 stored, 173 worked out, 84 removed (the registry's counts since group 2).

**And since T8 of `docs/OPEN-ITEMS.md` (2026-12-19, decided by delegation, applied with group 3).** The SOI-R norm
position is worked out on Tzadi, not stored: seven keys move from held "stored" to held "passage" (`soir.norm.sex`,
`group`, `age_outside_table`, `refused`, `z.behavior`, `z.attitude`, `z.desire`). The soir row then reads 0 stored (the
take keeps up to three pointers and no value), 15 worked out and 2 removed, and the totals 97 stored, 180 worked
out, 84 removed (the registry's counts since group 3). Four or more fewer values are stored per take: seven values
leave it and up to three pointer ids are added (the birth date, and the gender identity and sex at birth, which the
norm row's sex is read from; the council counted two pointers and five fewer). The two sex pointers are both kept
because the row's sex is read from the gender identity first and the sex at birth second; storing only the one that
chose the row would give the same readings.

**And since X21 of `docs/OPEN-ITEMS.md` (2026-12-20, decided by delegation, statement 28; part one).** The four
Anima / Animus routing answers (`anima_animus.input.sex_now`, `orientation`, `presentation`, `partner_presentation`) had
two homes on a new take: the answer rows and a stored value. They keep the answer rows. The four keys move from held
"stored" to held "passage": `anima_animus.readings.work_out` makes each again from the rows (a pointer where "About you"
gave it), so the gather, the clarity map, the forms and the symbol dimensions that read them find them as before, and a
new take stores none. The Yesod row for Anima / Animus then reads 38 worked out and 13 removed, and the totals 93
stored, 184 worked out, 84 removed (the registry's counts since part one). They are not held "removed", as the two
About-you inputs of group 4 are: those two are read by nothing, while these four are read by the clarity map, the forms and
the symbol dimensions. A take stored before keeps its four values and is read as before.
What changed after verification: the engine's three period lists are essence, not worked out (C22);
`pas.normal_level` is a reading the PAS function needs, not removed (C23); the 24 PAI-BOR features are
worked out from PAI-BOR answer rows, not stored (C21); the self-harm flag is worked out once its answers
are stored (C13); `consistency.score.paibor` was missing and is worked out on Bet.

**And the answers.** The questionnaire spheres store their answers as their essence, beside these
keys. Today QCAE (31 answers and 6 perspective-under-arousal answers), SOI-R (9) and AACS (6) store
them as answer rows; RAADS-R stores its 80 in the take's side block. PAS, Anima / Animus and
Borderline store none: up to **272 per person** must be added (PAS 146, Anima / Animus 62, Borderline
64: its 40 item answers and the 24 PAI-BOR answers as given) before their readings can stop being
stored (`derived-keys.md`, "What a take stores besides its keys").

**The polar values (C9).** They are not registry keys, so the table above does not count them. Under
option B (section 8), at every descent: 40 shares of six numbers each (240 numbers) and 15 pooled
positions, each with its band, flag, coverage and confidence, are worked out; the 6 one-sphere lines
are worked out too. Nothing is stored. Under option A, 15 positions per person would be stored and the
6 one-sphere lines worked out.

And since group 7 (2026-12-20): the 6 one-sphere lines and the 40 shares are registry keys, held "passage" (X4 and T1), so the 46 are
counted in the registry: 230 passage keys and 407 axes. Since group 8 (2026-12-26) the 15 pooled positions are registry keys too, held
"pooled" (T1): 15 more axes (422 in all) and none of them stored. The count of 184 in the tables below is of the keys before group 7.

| Polar values | Stored | Worked out at each descent |
| --- | ---: | ---: |
| Option B (the council's verdict: complies under a named arrangement, for the owner) | 0 | 40 shares, 15 positions, 6 one-sphere lines |
| Option A (deviates) | 15 positions | 6 one-sphere lines |

### 1.2 In what shape the answers are stored, and where (as ruled, TC3-1, TC3-11, TC3-12; corrected, C14, C16, C20, C23, C24)

Three options. The council took A.

- **A. Answer rows on the sphere's own observation (ruled, TC3-1).** Each answer is one row of the
  store's `response` table, filed under its item (`item` table: instrument and code). Both tables exist
  (`modules/profile/uprofile/migrations/0001_init.sql`); QCAE, SOI-R and AACS already use them
  (`uprofile/ingest.py` `RESPONSE_MAPS`). An answer is filed under the sphere whose readings use it,
  not under the exam that asked it: the `borderline_pas` exam asks Borderline's 40, QCAE's 6
  perspective-under-arousal items and PAS's 27 supplement items, and each goes to its own sphere. When
  the sphere has a take in that session, the rows sit on the take. When it has none (PAS supplements in a
  session with no PAS take; perspective under arousal in a session with no QCAE take), they sit on an
  observation of role `responses` of that sphere and session, which the store already supports
  (`ingest.py` `responses`, "one 'responses' observation per exam") (C23).
- **B. Each answer a registry key** (`qcae.answer.17`). Rejected: about 400 more keys in the `axis`
  and `value` tables, readings and answers mixed in one list, and every pivot view of the store
  widened. It gives readers nothing option A does not. PAI-BOR's items are kept this way today
  (`borderline.features.*`); after the change they too are answer rows (C21).
- **C. All answers in Keter's input record** (`docs/design/polar-axes.md` (f), step 2, and (h) item 3,
  recorded there as "decided by delegation"). Rejected (TC3-1); those two places in `polar-axes.md`
  are superseded by the owner's statement 20, item 2 (TC3-24). For it: the council's placement table
  names "answer sheets" among Keter's occupants (§0.2), and the four-worlds ruling has Atzilut write
  "`subject.*` observations". Against it: the owner's statement 20 answers "yes do this" to "whether
  each sphere should store only its answers"; every sphere would then store nothing of its own; and the
  answers would reach QCAE, RAADS-R, SOI-R, Anima / Animus and AACS only over the undecided route below
  Keter (§0.3).

**Why A complies (as ruled, TC3-1: complies under a named arrangement).** The four-worlds ruling says
"every station has work in every world" (EC 1:2 seg. 5, read in `tree-council-2/resolution.md`). The
arrangement, as the council named it: *each station's answer sheet is its own Atzilut work. It is
handed to that station's scorer and kept in that station's vessel, filed under the sphere whose
readings use it. Keter's input record keeps the givens that belong to no single station: the "About
you" answers and the birth data.* The owner's statement 20, item 2 ("yes do this") answers the
substance, and the amendment of the two earlier records rests on it (C16). Statement 16 ("those values
need to go with the correct module to comply with the sefira") supports it; it was said about
registering the values held outside the registry. Handing an answer sheet to Chesed, Gevurah, Netzach,
Hod or Yesod still uses no channel until the owner takes decision 4.

**Registered how.** So that nothing measured sits outside the registry (statement 15), every stored
answer is listed in the registry (section 4.3): its exam and item, the sphere it is filed under, its
answer scale, and the readings made from it. Whether the ingest should also refuse an answer row whose
item is not listed is the owner's (choice 7; C14).

**One source per fact (corrected, C20).** The exam runner keeps two stores that are read after a
session today:

- its `answer` table (`server/examrunner/migrations/0001_init.sql`), every answer of every session.
  `runner.earlier_answers` reads it for Borderline and the perspective-under-arousal block, and the
  export copies it into `exam_sessions` (`app.py` `export`, `runner.visible_answers`);
- `exam_session.consistency`, each finished session's whole check result: comparisons, divergences,
  scores and `extra.filled_responses`, a copy of every answer. Every later finish combines these copies
  (`app.py` `_checks_around`, passed as `prior_checks`), every explanation edits and re-combines them
  (`app.py` `explain`, `pipeline.explain`), and the follow-up prompts read them (`runner.follow_ups`).

After the change the profile is the one source. The answers stored with the sphere's observation are
what every reader uses; `runner.earlier_answers` goes, and the carry-over it did is read from the
profile (section 5). Each session's check result is stored as that session's Da'at record in the
profile, and the finish, `explain` and the follow-up prompts read it there; the runner's copy is no
longer read. Whether the export keeps the runner's answers in `exam_sessions` is the owner's (choice 7).

Two copies that this raises:

- **The consistency take (as ruled, TC3-12; corrected, C20)** keeps a copy of every answer it compared
  in its side block (`extra.filled_responses`, `modules/consistency/check.py` `run`), and `combine()`
  copies the latest check's `extra` with it. New session records stop storing it; the scorers still
  receive the filled answers in memory during the finish. The combined consistency is worked out from
  the session records' comparisons and divergences alone. Nothing reads the copy in old takes as a
  source.
- **Answers given once (as ruled, TC3-11; corrected, C24).** Ask-once: an answer in one exam fills an
  item of another. The fills: "About you" into the Anima / Animus routing (sex at birth, gender
  identity, and sex now when it is not asked) and into the RAADS-R cover (gender, age)
  (`modules/exams/build.py` `PROFILE_FILL`); and the consistency check's filled answers between exams,
  which the RAADS-R tests show filling RAADS-R item 68 from QCAE item 7. The council ruled that a marked
  copy deviates (finding 7 of the data-chain review). Instead:
  - the answer is stored once, where it was asked;
  - the receiving observation stores a **pointer**: the source observation id, the source item and
    `via` (the runner already keeps `via`);
  - when the receiving vessel is opened, `open_take` follows the pointer, through any chain
    (`cover.gender`, then Anima / Animus, then "About you"), to its first stored answer, and puts the
    value into that sphere's `Essence`, so the reading function sees one sphere's essence and stays pure;
  - the store is append-only, so the pointed-to observation never changes: an old take keeps the value
    it was scored with, and a correction is a new observation that a later take points to;
  - Da'at keeps recording fills in `consistency.asked_once`, but only those made through the
    consistency registry's ask-once overlaps; "About you" fills are not in it
    (`/tmp/claude-0/s/459751242621/scratchpad/reduce/verify/askonce.py`: with "About you" giving sex at
    birth and gender identity, it holds one record, RAADS-R `cover.gender` from Anima / Animus
    `gender_identity`). A check that the two agree is the owner's (choice 7).

  The delivery is the same input-world delivery as any answer sheet: off the paths until decision 4.

### 1.3 What each sphere stores, module by module (as ruled, TC3-4, TC3-11, TC3-22; corrected, C3, C4, C13, C20, C21, C22, C23)

| Sphere | Essence after the change | Bookkeeping kept | No longer stored |
| --- | --- | --- | --- |
| Keter (`subject`) | the six "About you" answers | `subject.birth.offset_source`, `time_check` | nothing; the 6 doubtful birth lookups stay stored as they are, as Keter's givens (T16 of `docs/OPEN-ITEMS.md`, decided by delegation 2026-12-13) |
| Chokhmah (`jyotish`) | the sky's first readings: 9 body positions (the seven planets, Rahu mean and true) and the ascendant, `frame.ramc`, `mc`, `obliquity`, `saturn.transits`, and the engine's three period lists (C22) | `ayanamsa_deg`; the zone argument the engine ran with when it differs from the stored zone; a **pointer** to the `subject.birth` observation the engine ran on (C3) | 13 readings worked out on Chet (signs, Ketu, running periods, Sade Sati, frame angles), the six dated readings among them (X17) |
| Hod (`babylonian`) | 33 first readings (positions, calendar, visibility, rise and set, eclipses, lunar three), and the omens (X13 of `docs/OPEN-ITEMS.md`, section 1.4) | `input_level`, `ayanamsa_deg`, `reading_utc`, `window`; a pointer to the `subject.birth` observation (C3) | 10 readings worked out on Qof (signs, eclipse picks, waxing, frame) |
| Binah (`pas`) | up to 146 answers: PASQ 70, PASQB 36 shown and up to 3 pole choices, Wechsler 10 scores (the test form in the take's metadata), pasqc 15, pasqbs 12 with the pole each was worded from; supplements given without a PAS take on an answer set (C23) | provenance; the pole shown with each pasqbs answer | all 37 PAS keys (21 worked out on Yod, `pas.normal_level` among them; 16 removed). Since group 5b (2026-12-20) a new take stores none of the 21 and none of the 16; a session that gives the supplements and no take stores 12 of the 21 as key observations (`kept_stored` in the registry, 1.1) |
| Chesed (`qcae`) | 31 answers and 6 perspective-under-arousal answers (on an answer set when QCAE was not taken in that session) | provenance | 10 worked out on Lamed, 1 removed (`qcae.total`) |
| Gevurah (`raadsr`) | 80 answers with the "before 16" part, moved from the side block into answer rows; the 12 cover fields stay in the side block as now; pointers for the filled cover fields | provenance | 6 worked out on Nun |
| Tiferet (`borderline`) | 64 answers: DSM 18, ICD-11 4, Bollas 18, and PAI-BOR's 24 as given (C21) | the 9 feed switches (`borderline.feeds.*.state`) | 55 worked out on Resh (the 24 PAI-BOR features and the self-harm flag among them), 31 removed |
| Tiferet, the meeting | `borderline.coordinate` | the formula record in the side block; the feed takes and reading versions it used (TC3-10) | |
| Netzach (`soir`) | 9 answers | provenance; a **pointer** to the observation each of the birth date and the answers the norm row's sex is read from was given in (`about_you_from`; T8, 2026-12-19) | 15 worked out on Tzadi (the facets and the gap, and the whole norm position: `soir.norm.sex`, `group`, `age_outside_table`, `refused`, `z.*`, `mean.*`), 2 removed |
| Netzach meets Keter | nothing stored: the norm position is made from SOI-R's answers and the pointed-to About you answers when the vessel is opened (T8, choice 8, which the owner left to the build; before it, `soir.norm.z.behavior`, `attitude` and `desire` were made at the take) | | |
| Hod (`journal`, `intake`) | the journal entries themselves, as answer rows (T11, 2026-12-13; it replaces the 15 journal counts of option b of 1.5); 5 chat counts | `intake.coverage` | 3 journal readings and 1 chat span worked out on Qof; 16 journal counts and 3 chat keys removed |
| Yesod (`anima_animus`) | 4 routing answers as answer rows (`sex_now`, `orientation`, `presentation`, `partner_presentation`; a pointer when it was filled from "About you", TC3-11; made again from the rows, not stored, X21); 62 answers (self polarity 6, stage 32, type modes 24); each observer's 6 answers on an answer set whose `rater` is the observer, linked to the take of its session (TC3-22, C23) | the routing order, observer count, item status and scorer settings in the side block; pointers to the "About you" sex at birth and gender identity the routing reads (TC3-11) | 38 worked out inside Yesod, leaving by Tav (the 4 routing answers among them since X21), 13 removed |
| Yesod (`aacs`) | 6 answers | provenance | `aacs.continuum` worked out inside Yesod, leaving by Tav |
| Da'at (`consistency`) | none of its own: Da'at reads answers, it holds none | | 11 worked out on Bet (the combined consistency among them), 2 removed |
| Da'at, the meeting | each session's record: its `consistency.comparisons`, `divergences`, `asked_once`, without the answer copy (C20) | the skipped overlaps and sources in the side block | |
| the letters | `symbol.active` | | |
| Malkhut | `insights.active` | `insights.unlock`, `blocked` | |

Two notes on Borderline:

- **The PAI-BOR features (corrected, C21).** `borderline.features.1`–`24` are the PAI-BOR answers
  reversed where keyed and rescaled to 0–1; when PAI-BOR was not taken, features 1, 4, 5 and 10 are
  means of DSM and Bollas answers (`modules/borderline/scorer.py` `score_features`, `params.json`
  `mapped_from_free_items`). A key cannot be both an answer and a reading, so the raw PAI-BOR answers are
  stored as answer rows and all 24 features are worked out on Resh. An old take's stored feature is read
  as stored, which is what today's outputs use.
- **The self-harm flag (corrected, C13).** Once step 0b stores its two answers (dcs.5a, dcs.5b), it is
  worked out on Resh from them at every opening, whatever the gates later decide, so the gather always
  has it to raise through a closed gate (`descent/gather.py` `RAISED_THROUGH_GATES`), as the owner ruled.
  Until then it is stored as now, and old takes keep theirs.

### 1.4 The chart engines: what is their essence? (as ruled, TC3-4; corrected, C3, C22)

- **(a) The birth data alone.** Every chart key is worked out by running the engine again at the
  passage. Rejected: the engines need a compiled driver and the ephemeris files
  (`MC_JYOTISH_DRV`, `MC_JYOTISH_EPHE`, `MC_BABYLONIAN_DRV`), which the insights, the write-up and the
  scene do not have; a run is slow; and a newer ephemeris could move a value, so an old reading would
  change after the fact.
- **(b) The sky's first readings (ruled, TC3-4: complies).** A chart key is essence when it needs the
  ephemeris, or when the engine made it from more than is stored: positions, angles, eclipses, rise and
  set, heliacal events, Saturn's transits, the calendar date, and the three period lists. What can be
  rebuilt exactly from those without the ephemeris is worked out on Chet. This is the audit's test
  (`derived-keys.md`, "Judgement calls").
- **(c) Everything the engine returns** (today). Rejected: it stores readings that restate the first
  readings.

**The period lists (corrected, C22).** The first design worked the three lists out from the Moon and
the birth instant. That does not reproduce the engine. Rebuilt for the test chart
(`modules/profile/uprofile/tests/fixtures/jyotish_engine_synthetic.json`), all 9 sub-period rows differ
from the engine's by 1 or 2 days and 4 of 9 sub-sub-period rows differ
(`/tmp/claude-0/s/459751242621/scratchpad/reduce/verify/jy_asof.py`); the major periods match for rows 1
to 7 and are a day off in rows 8 and 9 (`jy_md.py`); and on 2026-07-16 and 2026-07-17 the running
sub-sub-period and sub-period change (`jy_boundary.py`). The engine computes them from the full birth
instant and rounds to the day (`modules/jyotish/jyotish.py`). So the three lists are essence. The running
periods are worked out on Chet from them, as `descent/asof.py` `period_lists` does today (with its
sub-period layout for dates outside the stored lists). `jyotish.saturn.sade_sati_cycles` is worked out
from the stored transits by the engine's own rule (phases joined, gaps under 400 days closed,
`jyotish.py`); old takes that hold only the cycles keep them.

**The Babylonian omens (2026-12-13, decided by delegation, X13 of `docs/OPEN-ITEMS.md`).**
`babylonian.omens` is essence by the test of (b). The omen rules (`babylonian/reading.py` `select`)
read the heliacal events' Julian dates, the Moon's latitude speed at the reading and at the window's
ends, and the watch; these need the ephemeris and a take does not keep them. The key is held stored;
group 2 marked it so in the registry (its `passages` row and `not_made` mark are gone), and section 4.2 and
Appendix A follow.

**The birth data the engine ran on (corrected, C3).** The council first registered the birth instant and
latitude as Chokhmah bookkeeping. That is a copy of Keter's birth data, which the data-chain review lists
as a duplicate, and it is the pattern TC3-11 rejects for answers. Instead each chart take stores a
pointer to the `subject.birth` observation the engine ran on (its `observation_id`). When the chart's
vessel is opened (Chokhmah's for Jyotish, Hod's for the Babylonian reading), `open_take` looks it up
and puts the latitude into that sphere's `Essence`. The birth data reaches Chokhmah on He, a ruled feed
(`council/resolution.md` §3, row 11, "(keep)"), so for Jyotish this is on the paths. For the
Babylonian reading, which sits at Hod, the birth data reaches Hod with no ruled channel until decision
4 is applied (tree-council-4, TC4-9 as corrected). The store is append-only, so if the person later
corrects the birth data, the old take still points to what it was computed from. With the period lists kept as essence, only the latitude is read
(by `jyotish.frame.asc_azimuth`, `ecliptic_tilt` and `babylonian.frame.lat`). What the engine was given
that is not a Keter fact stays bookkeeping: the zone argument it ran with when that differs from the
stored zone (`engine_tz`), the ayanamsa, the Babylonian input level.

### 1.5 The journal and chat: what is their essence? (as ruled, TC3-5)

- **(a) The written page alone.** The counts would all be readings. But the entries live in the
  intake store (`modules/intake/store.py`), outside the profile, and are not registered; making them
  the essence would put the essence outside the registry.
- **(b) The page's first readings (ruled, TC3-5: complies under a named arrangement).** The counts
  that cannot be rebuilt from other counts stay as Hod's essence (20); the two spans are worked out on
  Qof; 6 restating counts are removed. The entries stay where they are.

**The arrangement, as the council named it:** *the written page is a given of the input world, held in
the intake store and read by nothing downstream. Hod's essence is the page's first readings: the
counts.* It needs a name because the counts are themselves made from the entries, so this design is
choosing where the essence begins. The owner may refuse it. The page still reaches Hod with no channel
until decision 4 (under option A: Bet, then Ayin). The planned text analysis is made by a language
model and cannot be rebuilt exactly; by the same test as the charts, its outputs will be stored as
essence.

**Refused by delegation (2026-12-13, T11 of `docs/OPEN-ITEMS.md`): (a) for the journal.** The journal entries
are Hod's essence. `intake stats --journal --entries` gives each writer's entries; the journal take keeps them
as answer rows (instrument `journal`, codes `<n>.<field>`: text, title, UTC and local time, epoch, whether the
time was inferred, source, conversation, quoted paragraphs), named in `registry/items.json` as entry rows. The
counts are worked out when the vessel is opened, by `modules/intake/readings.py` `journal_counts`, the same code
`intake stats --journal` reports with: `journal.entries_count`, `journal.words` and `journal.span_days`, the
three that are read. The other 16 counts are removed: nothing reads them. Built with group 1. A take stored
before keeps its three read counts as stored; its other 16 leave it when it is opened (section 6). `--entries`
is an option, off by default: a stats document without the entries still stores the three read counts, as the
only source of them. **The chat counts stay as in (b).** The store reads the chat export's manifest, which
gives counts and chunk files, not the messages, so there is nothing yet to work them out from; filing the chat
messages as entries needs an export that carries them, which nothing writes today. Both are departures from
T11, which names the journal and the chat entries; they wait for the owner (Build plan, group 1 as built).

---

## 2. What a passage is

### 2.1 On the tree (as ruled, TC3-2, TC3-3; corrected, C5)

**The rule (TC3-2: complies).** A reading is worked out **on its home sphere's own channel of
descent**: the first path of its station's route in `tree.json` `ruling.routes` (section 0.3). It is
worked out at the moment a descent opens that sphere's vessel, by the one function of its home module,
and only if something below reads it. From there it travels the rest of the route as a value. No reader
below works it out again.

- **Yesod and Da'at.** Yesod's route is empty. Its own readings are worked out inside Yesod when its
  vessel is opened, and leave by Tav. Da'at's own readings leave by Bet, from Da'at's place on it.
- **What the label means.** The passage named for a reading is the channel it leaves by. It is not the
  moment it is worked out, which is always the opening of the vessel.
- **"Where they are read" (corrected, C5).** The owner's twentieth statement speaks of sums of answers
  "worked out where they are read". The earlier rule "Each fact has one place it is computed, at the
  stage where its inputs are settled, and later stages read it" (`docs/ARCHITECTURE.md`, "The tree
  ruling") does not support this design: here a reading is computed again at every opening. The
  owner's statement amends that rule to: **one function per reading, kept in its home module, run each
  time the vessel is opened, never stored.** The owner is asked to confirm this reading (choice 5b).

Why this rule:

- It is the owner's "transformation sphere to sphere": the first channel is where the essence leaves
  its own sphere. Inside the sphere nothing made from the essence alone is stored.
- Each reading has one function and one passage, so no reading is made by two pieces of code.
- It fits the letters. A symbol binding "travels with the route of the station whose key it reads"
  (`council/resolution.md` §4.4), so the letters need the reading on that route.
- The relay still forwards intact. It receives readings already worked out and adds no arithmetic.

**Alternatives rejected.**

- *At the last channel (Tav) for readings only Malkhut reads, and earlier only where an earlier reader
  needs it.* This keeps the essence whole a little longer. Rejected: it gives two rules where one
  serves; 38 worked-out readings are bound by the letters and 56 are read by Da'at before the relay
  runs; and the relay and the gather would have to carry raw answers of the upper spheres down to
  Yesod.
- *Each output calls the function itself.* Nothing would be stored either way. Rejected for the same
  two reasons: Da'at and the letters read before any output runs, and raw answers would have to travel
  down. The data-chain review found what happens when readers carry their own code instead of one
  function (`docs/audit/data-chain/review.md`, findings 3 and 6: running periods and the SOI-R norm
  position each computed twice).

**Da'at (as ruled, TC3-3: complies).** Da'at reads the opened vessels at the same moment, as the
screen. Its reads are off the 22 paths by ruling, and they set measure (fidelity, gates), never another
station's value (§0.4). It does not move a reading's passage. It reads the same single opening the
descent uses, stores none of those readings, and sends none of them down as a value. It reads each
vessel when it is opened, not "on Tzadi, Qof or Tav": Da'at runs before the relay and the gather, so it
never reads from Malkhut's inlet.

**One passage per reading.** No reading in this design crosses a second channel. The declared Alef
feed (QCAE to RAADS-R cross-check, `tree.json`) is not built; if it is built, its place is ruled then
(TC3-27).

### 2.2 In the code: four moments (as ruled, TC3-20, TC3-21; corrected, C4, C17, C25)

| Moment | Code | What is worked out |
| --- | --- | --- |
| **M1. The output descent** (scene, insights, write-up, export) | `descent.gather.as_of_view()` opens each take, the earlier ones included, through one new step, `descent/passage.py` `open_take()`, which calls the home module's `readings.work_out()`. The letters (`resolver/binder.py`), Da'at (`resolver/fidelity.py` `Daat`), the relay and the gather all read that one opened view. | every worked-out reading, once per descent |
| **M2. Tiferet takes in what descends to it** (a Borderline take, or a re-score after a PAS, QCAE, RAADS-R or Jyotish take) | `server/examrunner/pipeline.py` `score_borderline()` receives, instead of the raw snapshot, a snapshot-shaped document built from an opening at the finish date: `{"modules": {m: {"observation", "values"}}}` for Chokhmah (`jyotish`), Binah, Chesed, Gevurah and Tiferet only (TC3-20), with the worked-out readings in `values`. That is the shape `borderline/feeds.py` `flatten` reads; an `as_of_view` result (`{"blocks": ...}`) would leave every feed empty (C25). SOI-R's and Anima / Animus's readings are not in reach. | the 30 readings the coordinate reads |
| **M3. The next PAS take** (which PASQB variants to show, how pasqbs is worded) | `runner._profile_filled`, `pipeline.pasqbs_poles` read `pas.*.primitive` from the opened PAS vessel. | 3 PAS readings, used inside Binah for its own questions. This is not a passage: the reading does not leave its sphere and nothing is stored. As ruled, TC3-21 (complies under a named arrangement): *Binah's own work in the input world, choosing which of its own questions to ask from its own earlier answers.* Corrected, C17: that the four-worlds ruling allows this is the council's inference. The ruling's feedback clause reads "retakes, explanations and journal entries re-enter as new atzilut observations"; M3 writes nothing, and the answers it shapes re-enter as a new observation. The data-chain review lists the read as a backward edge; whether "no later stage writes into an earlier one" covers it is the owner's (choice 6). |
| **M4. Netzach meets Keter** (an SOI-R take) | `pipeline.score_soir()` reads the birth date and sex at the take, as now, and the pipeline records, on the take, the observation each was given in (`about_you_from`, from `about_you_pointer`). | the norm position, worked out on Tzadi from SOI-R's answers and the pointed-to About you answers when the vessel is opened (T8, decided by delegation 2026-12-19, choice 8: a pointer worked out on Tzadi). As ruled, TC3-9 (complies under a named arrangement): the delivery of the birth date and sex is labelled on decision 4's input route, Bet then Samekh; without decision 4 it stays listed as off the paths. Before T8 the position was stored (made where spheres meet; C4: data-chain finding 6 offered two fixes and the code took that one). |

Two changes keep M1 to one opening per descent: `resolver/resolve.py` `gather()` and `resolve()` pass
the view that `daat_phase()` opened into `descend()`, instead of the raw snapshot (today each opens it
again). M1 and M2 are separate descents: each calls the same function on the same stored essence, and
neither stores the reading.

**A difference M2 brings (C25).** Today the `jyotish.dasha` feed records the running periods stored on
the day the chart was entered, because the raw snapshot is not re-read for the date. An opening at the
finish date records the periods of the finish date. That feed is recorded only, so the coordinate does
not change; its feed record in the Borderline side block can. It is listed among the allowed differences
before the comparison runs (section 10).

*As built (2026-12-20, X24 of `docs/OPEN-ITEMS.md`, decided by delegation).* `Pipeline._run` hands `score_borderline()` the document
`passage.open_snapshot` builds at the finish date (the snapshot's date set to the finish date) for `passage.reaching("borderline")`:
the modules whose passages row leaves by a channel that ends at Tiferet's sphere, and Tiferet's own module. The sphere is the one
`tree.json` gives the `borderline` namespace, the channels are the registry's passages rows (worked out from `tree.json`), and
Da'at, which sits on a channel and is no sefirah, is left out: the set is jyotish (Chokhmah), pas (Binah), qcae (Chesed), raadsr
(Gevurah) and borderline (Tiferet). It is not written in code. SOI-R, Anima / Animus and Keter's answers are not in the document. The
C25 difference does not show: the Borderline take stores only the nine feed switches (VISION, sixteenth statement), never the
values the feeds read, so no output carries the periods the `jyotish.dasha` feed read. No allowed entry was added; the comparison
passes with none. The server test `test_tiferet_takes_in_the_profile_opened_at_the_finish_for_the_spheres_that_reach_it` fails if the
pipeline hands the scorer the stored profile again, and shows Jyotish's running periods in the document are those of a later finish
date. `borderline/feeds.py` `computed()` is narrowed (see "Group 6, as built").

### 2.3 Every worked-out reading, by home sphere (as ruled, TC3-2, TC3-4, TC3-15; corrected, C3, C9, C22)

| Home sphere (modules) | Passage: path, letter, from → to | Worked-out keys | of them read at Tiferet | read at Da'at |
| --- | --- | ---: | ---: | ---: |
| Chokhmah (jyotish) | 14 Chet ח, Chokhmah → Tiferet | 13 | 4 | 4 |
| Binah (pas) | 16 Yod י, Binah → Tiferet | 21 | 19 | 10 |
| Chesed (qcae) | 17 Lamed ל, Chesed → Tiferet | 10 | 4 | 6 |
| Gevurah (raadsr) | 18 Nun נ, Gevurah → Tiferet | 6 | 3 | 4 |
| Tiferet (borderline) | 9 Resh ר, Tiferet → Yesod | 55 | 0 | 1 |
| Netzach (soir) | 21 Tzadi צ, Netzach → Yesod | 15 | 0 | 3 |
| Hod (babylonian, intake, journal) | 22 Qof ק, Hod → Yesod | 14 | 0 | 3 |
| Yesod (aacs, anima_animus) | 10 Tav ת, Yesod → Malkhut | 39 | 0 | 18 |
| Da'at (consistency) | 4 Bet ב, the Keter–Tiferet line Da'at sits on | 11 | 0 | 9 |
| **Total** | | **184** | **30** | **58** |

Since T11 of `docs/OPEN-ITEMS.md` (2026-12-13), Hod's row holds `journal.entries_count` and `journal.words`
as well: they are worked out from the journal's entries, and Da'at's clarity map reads both. Before T11 the
row read 13 and 1, and the totals 172 and 56. Since X13 (2026-12-13) `babylonian.omens` is held stored, not worked
out: Hod's row reads 14 and the total 173. Since T8 (2026-12-19) Netzach's row reads 15 (the seven norm keys are worked
out on Tzadi) and the total 180. Since X21 (2026-12-20) Yesod's row reads 39 (the four Anima / Animus routing answers are
made again from the answer rows) and the total 184. (Since group 7, 2026-12-20, the 46 polar readings are added to the passage keys, 230 in all; the table below counts the keys as before.) The two read-at columns were counted by the audit before X21 and are
not counted again: the clarity map reads the four routing answers, so Da'at's column is higher by the keys it reads.
| Polar values under option B (the 46 are passage keys since group 7; the 15 pooled are held "pooled" since group 8) | Passage (46) and pooled (15) | Worked out at each descent |
| --- | --- | ---: |
| shares of the 15 cross-sphere lines | each sphere's own channel (Yod, Lamed, Nun, Resh; inside Yesod) | 40 |
| the 15 pooled positions | made at the Yesod gather, leave by Tav | 15 |
| the 6 one-sphere lines | Nun (SENSES, MANNER), Tzadi (SEX), inside Yesod (MF, DRAW, FACE) | 6 |

Every key with its passage, what it is made from and who reads it: **Appendix A**.

Cases that need a word:

- **Yesod's own readings** have no route to Yesod. They are worked out inside Yesod when its vessel is
  opened, and leave by Tav, on the way to Malkhut (TC3-2). Da'at reads them at that opening.
- **Da'at's own readings** (`consistency.count`, `unexplained`, `score.*`, and the combined
  comparisons and divergences) are worked out from Da'at's stored session records when Da'at's vessel is
  opened; they descend on Bet (C20).
- **Jyotish's running periods** (`jyotish.mahadasha`, `antardasha`, `pratyantardasha`,
  `sade_sati_phase`, `dhaiya`, `pratyantardasha_window`) depend on the date. Their function takes the
  as-of date and reads the engine's stored lists (C22). `descent/asof.py` already does this work; it
  moves to `modules/jyotish/readings.py`, the station-side reader the architecture council placed there
  (`architecture-council/resolution.md` §2.2, "a Jyotish as-of reader called by the gather"). As ruled,
  TC3-15 (complies): it is called from the gather's as-of view through the opening of Chokhmah's vessel.
  The gather contract's as-of step ("call each station's registered as-of reader",
  `architecture-council/resolution.md` §2.3, line 123) is re-worded to "open each take dated on or
  before the as-of date through its station's `readings.py`", and `tree.json`'s AS-OF step gains that
  sentence (C19). The contract is still marked "proposed" in `tree.json`. The insights' period windows
  read the gathered value. Four of these readings are read at Tiferet: the Sade Sati phase and the three
  running periods, through the `jyotish.dasha` and `jyotish.sade_sati` feeds, recorded and not applied.
- **`babylonian.frame.lat`** and the Jyotish frame angles read the latitude of the birth observation the
  engine ran on, through the take's pointer (C3). Only the home sphere's own functions read it:
  Chokhmah's for the Jyotish angles, Hod's for `babylonian.frame.lat`; the gather still
  passes no side block down.
- **`soir.norm.*`** (since T8, 2026-12-19) are worked out on Tzadi from SOI-R's answers, the birth date and the
  sex the take points to (`about_you_from`: for each, the observation it was given in) and the published table
  (`modules/soir/norms.json`): the row's sex, group and whether the age was outside the table, z per facet, the
  group's mean per facet, or the refusal. A take stored before T8 holds them and keeps them as stored; the published
  mean of its recorded row is still worked out from that row.
- **`borderline.dsm.*`** and the PAI-BOR features are read by the coordinate inside Tiferet, at M2, by
  the same function, in memory. That is Tiferet using its own essence to make its own meeting value; it
  is not a passage.

---

## 3. One function per reading

### 3.1 The convention (as ruled, TC3-2, TC3-7, TC3-8, TC3-18; corrected, C3, C14, C23, C25)

- **One file per home module:** `modules/<module>/readings.py` (for `journal` and `intake`, in
  `modules/intake/`). It is the only place a reading of that namespace is computed. This includes the
  polar shares and the one-sphere polar lines of that namespace: the home `readings.py` calls the
  polar rule and key in `modules/polar` as a library (TC3-7, TC3-8).
- **Its contents:**

  ```python
  HOME = "qcae"                     # the namespace; its station comes from tree.json
  VERSION = "1"                     # recorded on each take scored under it (TC3-18)

  def work_out(essence, as_of=None) -> dict:
      """Every reading of the namespace its essence allows: {key: value}.
      A reading whose inputs are missing is left out, as the scorer leaves it out today."""

  READINGS = {                      # reading -> what it is made from (checked against the registry)
      "qcae.perspective_taking": ("QCAE", "1-10"),
      ...
  }
  ```

- **The essence passed in** is one object, `descent.passage.Essence`, built by `open_take` for one
  sphere and one take, by the rule of section 5:
  - `module`, `take` (the take's observation: provenance, scale fields, `instrument_version`);
  - `answers`: `{instrument: {item: answer}}`, the take's own answer rows, with any carried-over group
    (section 5, rule 4) and every pointer already resolved;
  - `answer_sets`: the sphere's role-`responses` observations that belong to this take (observers of
    its session, each with its `rater`), and for PAS every supplement set on or before the as-of date;
  - `values`: the take's stored keys (its essence and bookkeeping; in an old take, also its stored
    readings);
  - `extra`: the take's own side block;
  - `history`: for PAS only, the earlier PAS takes and answer sets in time order, for the replay of
    section 5, rule 6; for Da'at only, every session record on or before the as-of date.
- **Pure.** The function reads nothing else: not the store, not another namespace, not the clock. The
  only date it sees is `as_of`, and only Jyotish uses it. Values held by pointer (sections 1.2, 1.4) are
  looked up by `open_take` before the function is called, so the function still sees one `Essence`. A
  test of this (each `work_out` is handed one sphere's `Essence`, and a `readings.py` imports no other
  station's module and not the store) is offered to the owner, not added (choice 7; C14).
- **Versioned (as ruled, TC3-18).** A worked-out reading must not change after the fact, for the same
  reason section 1.4(a) gives for the ephemeris. Each reading function carries `VERSION`; each take
  records the version it was scored under (`instrument_version` exists), and `open_take` calls that
  version. The Borderline coordinate records the versions it read (section 5). Keeping every old version
  callable is listed for the owner (choice 7); without it, changing a function would move old readings.
- **The bodies (corrected, C25).** `work_out` calls the code that computes these values now, but not
  through code that reaches outside the sphere:
  - QCAE: `qcae.scoring.score_qcae(answers)` and `qcae.signals.readings(values)`;
  - RAADS-R: the subscale and signal code (`raadsr/key.py`, `raadsr/signals.py`) on an essence whose
    pointers are already resolved. Not `raadsr.scorer.score`, which imports Da'at's consistency check
    and builds a new consistency registry on every call to fill item 68 from QCAE 7 (that fill is a
    pointer now);
  - SOI-R: `soir.scoring` and `soir.norms` for the published means;
  - AACS: `aacs.scoring.continuum`;
  - PAS: the replay of today's `pas.observe.score`, `pas.supplement.apply` and `pas.signals.readings`
    (section 5, rule 6);
  - Anima / Animus: `anima_animus.scoring` (routing, stages, faces, polarity with its observers, types);
  - Borderline: `borderline.scorer`'s own-answer parts (DSM, ICD-11, Bollas, the features, the flag),
    without importing `borderline/feeds.py`;
  - Da'at: `consistency.check.combine` over the session records and `consistency.check.scores`;
  - Jyotish: the period code of `descent/asof.py` (`period_lists`, `jyotish_at`) and `jyotish.py frame()`;
  - Babylonian: the sign fields, the eclipse pick and the omen lookup used today;
  - Hod: the journal's counts by `modules/intake/readings.py` `journal_counts` over the take's entries (since
    T11; `intake stats --journal`, `modules/intake/cli.py`, reports with the same function), and the spans by
    `span_days_epochs` (the journal, for a take stored before its entries) and `span_days_dates` (the chat
    intake), in the same file.
  The scorers keep calling the same code for anything they still store.
- **Called only when a vessel is opened.** `descent/passage.py` `open_take()` is the one caller in the
  output descent (M1); the opened view is what `score_borderline` and the runner read (M2, M3). Readers
  never import a scorer to compute a reading. Places that compute a reading today and would read the
  gathered value instead: the insights engine's SOI-R norm functions and Babylonian eclipse picks, its
  `profile.py` period windows, the skybox map's `sky.moon.waxing` and frame, the cut-point test in
  `resolver/form.py` (`derived-keys.md`, "Judgement calls"; `data-chain/review.md`, "One source per
  fact"), and `borderline/feeds.py` `computed()`, which works out `pas_stress`, `autistic_overlap` and
  `qcae_signature` from feed values. `computed()` stays only for a feed whose state is "fixed" (a stated
  value, not a home module's reading), at the coordinate. When a feed is on, the coordinate reads the
  home key from the opened view; the opening also fills a home key an old take lacks, so the "take
  stored before the home module wrote the key" case no longer needs `computed()` (C25).
- **Tests.** Each `readings.py` has a test that its values equal the stored values of the same takes on
  the pre-reduction build (section 10).

### 3.2 Worked example, end to end: QCAE to the Borderline coordinate

1. **The session finishes.** `pipeline.score_qcae()` stores the take `qcae-<session>`: 31 answer rows
   under instrument `QCAE`, items `1`–`31`, and 6 under `QCAE:ptarousal_responses`; its provenance
   (`observed_at`, `instrument_version`, `items_answered`, `items_total`). No reading is stored. Today
   the take also stores the nine `qcae.*` scores, `qcae.perspective_taking_stability` and
   `qcae.contagion_vs_perspective`.
2. **Tiferet takes in what descends to it (M2).** In the same finish, `score_borderline()` receives the
   snapshot-shaped document of Chokhmah, Binah, Chesed, Gevurah and Tiferet opened at the finish date
   (TC3-20, C25). Opening Chesed's vessel calls `qcae.readings.work_out(essence)`, on **path 17, Lamed,
   Chesed → Tiferet**. It returns `qcae.perspective_taking`, `qcae.emotion_contagion`,
   `qcae.perspective_taking_stability` and, from them, `qcae.contagion_vs_perspective` (through
   `qcae.signals.contagion_vs_perspective`). `borderline/feeds.py` reads the last one as the feed
   `qcae.contagion_vs_perspective` and the signal `qcae_signature` (its `HOME` table). The coordinate
   is computed and stored as `borderline.coordinate`, with
   `borderline.feeds.qcae.contagion_vs_perspective.state` = `on`. Nothing of QCAE is stored under
   `borderline.*`.
3. **The person opens the insights (M1).** `GET /api/me/insights` → `resolve.gather()` → `daat_phase()`
   opens the vessels once. The same function gives the same QCAE readings. The letters bind
   `qcae.emotion_contagion`; Da'at compares this take's subscales with the earlier take's (that take
   is opened too) for its retest agreement; the relay forwards `qcae.*` with route `(17, 9, 10)`; the
   gather stamps the route; an insight rule that requires `qcae.perspective_taking` reads it from the
   gather. The coordinate is read as stored.

As ruled, TC3-13 (complies), corrected C21: the relay forwards readings, not answers. It forwards whole
keys of each upper namespace, readings and polar shares included, with no arithmetic. The answer rows
stay in their vessels. Essence that is stored as keys still descends as it is: the About you answers,
the chart positions and period lists, Hod's counts. The PAI-BOR features now descend as readings.

---

## 4. The registry (as ruled, TC3-16; corrected, C3, C14)

`modules/profile/uprofile/registry/axes.json` stays the one list of every name anything reads. It
gains three things. As ruled, TC3-16 (complies, with additions), each addition the council asked for
is written into the subsection it belongs to.

### 4.1 What a sphere stores (as ruled, TC3-4, TC3-16)

Each entry in `axes[]` gains `held`:

- `"stored"`: essence, made where spheres meet, bookkeeping, or doubtful (118 keys; 103 since T11; 104 since X13; 97
  since T8; 93 since X21);
- `"passage"`: worked out at the passage (172 keys; 174 since T11; 173 since X13; 180 since T8; 184 since X21; 230 since group 7, with the 46 polar readings);
- `"removed"`: nothing reads it (71 keys; 84 since T11). The entry stays so that values in old takes still
  decode; the store keeps axis ids (`registry.py` `sync`). In a take stored before its key was removed, the
  reading made from it may still read it when the vessel is opened, before it is dropped: `journal.first` and
  `journal.last` make `journal.span_days` for a journal take stored before its entries were kept (the
  passages row names them, with that condition);
- `"pooled"` (TC3-16): made at the Yesod gather from shares, not stored. Used only for the 15
  cross-sphere polar positions (15 keys since group 8, `polar.people` to `polar.care`; the pooling step was ratified by T1).

`consistency.score.paibor` is named in `axes[]` (today it is registered only through the family
`consistency.score.*`, status "proposed"). The chart takes' pointer to the birth observation is
registered as a `stored` bookkeeping entry of `jyotish` and `babylonian` (C3). The counts above are those
of the table's 361 rows and do not include it.

### 4.2 What is worked out at a passage (as ruled, TC3-2, TC3-16)

A new list `passages`, one row per worked-out reading:

```json
{"key": "qcae.perspective_taking", "home": "qcae", "station": "chesed",
 "passage": {"path": 17, "letter": "Lamed", "from": "chesed", "to": "tiferet"},
 "made_from": [{"answers": "QCAE", "items": "1-10"}],
 "function": "qcae.readings.work_out", "version": "1"}
```

For Yesod the passage is written as made inside Yesod and leaving by Tav; for Da'at, as Bet from
Da'at's place on it (TC3-2).

*As built (2026-12-13).* The rows keep no station or passage: both are worked out from `tree.json` when the registry
is loaded. `babylonian.omens` has no row: it is held stored (X13 of `docs/OPEN-ITEMS.md`, section 1.4). A row may
carry `kept_stored` with a reason: its function makes the reading, but a session with no take of the module stores it as a key
observation, as its scorer made it (a take never does). 12 PAS rows carry it since group 5b: the supplements given alone. Before,
19 PAS rows carried it from group 5 to group 5b, while a new take stored them too. No Jyotish row carries it since X17: the six
dated Jyotish readings carried it for a while in group 2, and a new take no longer stores them.

A pooled position has several homes and is made at the gather, so it takes a row of its own kind
(TC3-16), only on the owner's ratification, for example:

```json
{"key": "polar.READ", "held": "pooled", "station": "yesod", "route": [10],
 "shares": [{"key": "pas.polar_share.READ", "passage": 16},
            {"key": "qcae.polar_share.READ", "passage": 17},
            {"key": "raadsr.polar_share.READ", "passage": 18},
            {"key": "anima_animus.polar_share.READ", "passage": "inside yesod"}],
 "rule": "polar rule and key, as a library"}
```

The key names in this example are illustrative; the names are fixed when the shares are built.

### 4.3 The answers (as ruled, TC3-11, TC3-22, TC3-26)

A new file `registry/items.json`, generated from the 465 item definitions in
`modules/exams/defs/*.json` (the definitions sessions are asked with). One row per item: exam, item,
the sphere it is filed under, the instrument name of its answer row, its answer scale, the readings
made from it, and `stored: false` with a reason for items that are not measurements (for example the
RAADS-R cover fields, which stay in the side block). The consistency registry
(`modules/consistency/registry/items.json`, 243 items of 8 exams) keeps its own overlap fields. The
generator files each answer under its own item, not under the definition's `profile_key`: the
definitions name `borderline.icd11.pattern.4` and `.9`, which are removed, as the `profile_key` of
`icd11bp.1`–`4` (`borderline_pas.json` lines 581, 597, 613, 629).

As ruled, TC3-26: the item list has one source, by generation, not by a check that two lists agree.
`modules/exams/build.py` already makes the exam definitions from the consistency registry for the
exams it covers (`REGISTRY = "modules/consistency/registry/items.json"`), and `registry/items.json` is
generated from the definitions.

Two more row kinds (TC3-16):

- **pointer rows** for filled answers (TC3-11) and for the chart takes' birth observation (C3): the
  receiving exam and item (or chart module), and the source it points to;
- **observer rows** (TC3-22, C23): observer answers are answer rows like any other, on an answer set
  whose `rater` is the observer.

### 4.4 Checks: offered to the owner, not added (corrected, C14, C24)

`CLAUDE.md` asks that no rule or guardrail be added without the owner's word. The checks below are
therefore offered, each with the ordained rule it would enforce or marked new, and none is added until
the owner says so (resolution, "For the owner", choice 7):

- every key a reader names is a `stored`, `passage` or `pooled` entry (statement 15, "no values
  outside" the registry); and a key registered only through a family is named before it is used (same);
- every answer row stored is a registered item, and the ingest refuses one that is not (same);
- every `passages` row names an existing function, and its `made_from` items are registered under the
  same home (new);
- every `passages` row runs downward: `from` is the home station and `to` is the lower end of the path,
  the first channel of the home station's route; Yesod's rows read "inside Yesod, then Tav" and Da'at's
  "Bet, from Da'at's place" (the ruled routes, `council/resolution.md` §4.4);
- the purity test of section 3.1 (every reading under the module whose data it comes from);
- every pointer row points to a stored answer (one source per fact);
- for fills made through ask-once overlaps only, the pointer and `consistency.asked_once` agree,
  following a pointer chain to its first stored answer (new; C24);
- no take written by the pipeline after the change carries a `passage`, `removed` or `pooled` key, while
  old takes still load (statement 20, item 2);
- any path that reads an export back into a store drops its `readings` block (one source per fact);
- every value's input spheres lie on or above its own station, with Da'at's measure records left out
  as reads off the paths (new; the systems seat's offer).

---

## 5. Time, and which answers make the essence (as ruled, TC3-10, TC3-12, TC3-14; corrected, C20, C22, C23)

**The essence of a sphere at an as-of date D.** The first design took "the latest complete set of
answers per instrument across the sphere's takes". Checked against the code, that changes outputs: a
Wechsler session followed by a PASQ-only session would keep Wechsler's answers and give `pas.formula`
"8.9(I+u+cFccAuu+)" and `pas.stress` 0.2361, where today gives "(E+o?Ru?U+c?)" and 0.4445
(`verify/pas_cross.py`); an AACS session with 5 of 6 answered would be passed over for an older one; a
QCAE retake with item 5 skipped would bring back the older take's perspective taking; and observers would
lose today's mean over raters. So the rule is today's, read from the profile instead of the runner
(corrected, C23):

1. **The current take** is the latest observation of role `take` of the module observed on or before D,
   as `descent/gather.py` `as_of_view` picks it today. Earlier takes are opened too, each with its own
   answers, for Da'at's retest agreement (`fidelity.py` `a_retest`) and the insights' history
   (`Gather.history`).
2. **Its answers** are the answer rows of that take. A retake replaces the earlier take: a skipped item
   stays missing, and a subscale whose items are not all answered is left out, as each scorer does now
   (`qcae/scoring.py` `score_qcae`: "A subscale is scored only when all its items are answered").
3. **Answer sets are never the current take.** Answers given in a session where their sphere has no take
   (pasqc and pasqbs without a PAS take; perspective under arousal without a QCAE take) and each
   observer's answers are stored on observations of role `responses`. Filed as takes, a supplement-only
   PAS observation or an observer's observation would become the module's current take: on the sample,
   `clarity.pas` falls from 0.7612 to 0.6026 (`verify/pas_supp_main.py`), and Da'at's retest would compare
   the person with an observer. Retake counts (`export.py` `_obs`) count takes only.
4. **Carry-over across sessions happens only where today's pipeline does it** (`pipeline.py`
   `EARLIER_GROUPS`): the perspective-under-arousal block for QCAE, and each Borderline block (dcs,
   icd11bp, bollas) and PAI-BOR for Borderline. When the current take's session lacks the group, the
   group comes from the latest earlier observation of the sphere (take or answer set) whose set is
   complete, meaning every item of the group shown on that session's path was answered; when none is
   complete, from the latest with any answer of the group. That is `runner.earlier_answers`'s rule
   ("a newer partial set does not hide a complete older one"). Each stored answer set therefore also
   records which items of each group were shown.
   **As built (2026-12-13, decided by delegation, X11 of `docs/OPEN-ITEMS.md`).** The rule runs once,
   at the finish. The take then names the earlier observation the group is read from (observation field
   `carried_over`), and the session's observations record the carry-over items it showed and left
   unanswered (`unanswered`). The scorer and every later opening read the same answers; no answer is
   copied. A group carried from a session finished before step 0b has `carried_over.from` null, and its
   readings stand as stored (X12).
5. **Observers** are the role-`responses` observations with `rater` = observer linked to the current
   take's session (field `session`), each kept apart; `anima_animus.polarity.observer` is their mean, as
   `anima_animus/scoring.py` `polarity` computes it today ("mean over observers").
6. **PAS is replayed.** Today each PAS score folds in the profile's current PAS block (`prior`), so a
   later take's readings can depend on earlier ones (the pasqbs poles, the formula, the signals), and the
   supplements are key observations that outlive a later take until a newer value covers them
   (`descent/gather.py` `_key_values`). So the PAS function replays every PAS take and answer set on or
   before D, in time order, through today's code: `pas.observe.score` with `prior` set to the block built
   so far, and `pas.supplement.apply` for the supplements. It rebuilds the block today's pipeline would
   have stored (the takes' values, the supplements as key observations with their `key_meta`) and reads
   it as the gather reads it today. An old take with stored readings enters the replay as its stored
   block, never re-derived. This keeps three things today's code depends on: a Wechsler reading outranks
   a PASQ reading only inside one session; `pas.normal_level` tells `pas/supplement.py` that a Wechsler
   take is current (dropped, a later pasqc session would write its modification readings over the
   Wechsler take, `verify/pas_nl_drop.py`); and the supplements keep their own confidence.
7. **A take is stored only when today's scorer would store it.** AACS needs 5 of 6 answers
   (`aacs/scoring.py` `continuum`); the guard that refuses an AACS take tests whether the function yields
   `aacs.continuum`, not whether the take's `values` are empty (section 9).
8. **Pointers** are resolved to their first stored answer before the function is called (section 1.2).

**The as-of date.** The view keeps takes observed on or before the date, as now (`descent/gather.py`
`as_of_view`). Readings made from answers do not depend on the date. The running periods do: their
function receives the date and reads the engine's stored lists (section 2.3).

**Old readings and new answers in one sphere (as ruled, TC3-14).** An earlier instrument of a sphere
may exist only as stored readings of an old take, while a later session adds answers to another of its
instruments (an old PAS take, then a new PASQB-only session). For PAS this is the replay of rule 6: the
old take enters as its stored block. The compensation readings need the primitive pole, and only the old
stored reading has it.

**Combining finished sessions (consistency; corrected, C20).** Each session's own check result (its
comparisons, divergences and ask-once record, without `extra.filled_responses`) is stored in the profile
as that session's Da'at record, observation id `consistency-<session>`. An explanation appends a new
record for that session (`consistency-<session>-x<n>-<tag>`), as `pipeline.explain` names it today. The
combined consistency is worked out on Bet by today's `consistency.check.combine`, from the latest record
of each session in the order the sessions finished, and `consistency.score.*`, `count` and
`unexplained` by the same `scores()` code. A profile written before the change holds combined takes, not
session records: its latest combined take enters the combination as one record, placed before the
sessions that finished after it. That `combine` gives the same result that way is an inference from its
code (a later comparison of an overlap replaces an earlier one, and the ask-once records are the latest
per item); section 10 checks it.

**A Borderline re-score (as ruled, TC3-10: complies)** (a PAS, QCAE, RAADS-R or Jyotish take changed
what descends to Tiferet) stores the new coordinate and its feed switches as **key observations** of
Tiferet (`Store.append_keys`), not as a new take. The take that holds the answers stays current, so the
answers are never copied into a second take. This also keeps the fix for data-chain finding 1 (a
re-score that wiped the item readings). Each stored coordinate also records, as bookkeeping, which take
of each feed sphere it read (their observation ids) and the version of each reading function it used
(TC3-18). Then it stays traceable once those readings are no longer stored, and an as-of view can pick
the coordinate that belongs to its date. No feed value is copied.

---

## 6. Old stored data (as ruled, TC3-14: complies; corrected, C22)

- **Nothing stored is rewritten.** The store is append-only (`ingest.py`: "the store is append-only,
  so a correction or retake needs a new observation_id"). Old takes stay as they are.
- **Takes that carry stored readings.** A stored reading of an old take is read as stored, never
  replaced. The opening fills only what the take lacks. This is the rule `descent/legacy.py` already
  follows ("a key the take already holds is never replaced"). Where an old take holds both answers and
  readings (RAADS-R's answers in the side block; the takes of step 0b), the stored reading wins, so a
  reading never has two live sources. For PAS see section 5, rule 6.
- **Except readings that depend on the date (corrected, C22).** For `jyotish.mahadasha`, `antardasha`,
  `pratyantardasha`, `sade_sati_phase`, `dhaiya` and `pratyantardasha_window`, an old take's stored value
  is its value on its own reference date only (`asof.reference_date`: the engine's as-of). For any other
  as-of date the value is re-read from the take's lists or cycles, as `asof.jyotish_at` does today. Frozen,
  an old sample take would show `jyotish.sade_sati_phase` "setting (2nd)" at 2028-06-01, where today shows
  "none" ("no Sade Sati cycle holds that date", `verify/asof_old.py`).
- **Earlier takes keep their side blocks.** Today `as_of_view` keeps `extra` only when the main take is
  the latest stored take, and notes "engine block left out with the later take"; the export gives
  `history` entries their `values` only, and the ingest stores history takes from `values` alone. After
  the change several readings need a take's side block or bookkeeping (the pole shown with each pasqbs
  answer, Anima / Animus's scorer settings). So the opened view keeps each take's own `extra`, the export
  gives each `history` entry its `answers`, `extra` and answer sets, and the ingest stores them.
- **Takes that lack stored answers** (from the audit's step "What a take stores"):
  - **PAS**: no answers in any take; up to 146 per person are only in the runner's table.
  - **Anima / Animus**: no answers; 62 per person, and each observer's 6.
  - **Borderline**: no DSM, ICD-11 or Bollas answers (40 per person); PAI-BOR's 24 only as rescaled
    features.
  - **RAADS-R**: answers present, but in the side block (`extra.items`). The opening step reads them
    from there for old takes. A take written since X21 (2026-12-20) has its answers as answer rows and no `extra.items`.

  Their stored readings stand until the person takes that exam again. The answers in the runner's
  table are not copied into the profile: a copy written now would sit beside readings made earlier,
  perhaps by another scorer version, and would be a second source for the same answers. A one-off
  check script (writes nothing) compares those stored readings with readings worked out from the
  runner's answers and lists any difference for the owner.
- **Removed keys in old takes** are dropped when the vessel is opened, as `legacy.py` already drops
  keys that are no longer readings. Nothing reads them, so no insight, write-up or scene output changes.
  The gather's own key set does change: for `sample_full`, 10 keys leave it (`qcae.total`,
  `anima_animus.input.sex_at_birth`, `anima_animus.input.gender_identity`, five `borderline.ampd.*`
  keys, `borderline.icd11.pattern.score`, `borderline.icd11.severity`), so the descent's test file
  `modules/descent/tests/fixtures/gathered_routes.json` is regenerated with exactly that difference.
- **The profile store's rows.** `axis` rows for passage and removed keys stay, so old values decode.
  The `value`, `response`, `time_window` and `observation` rows are untouched.
- **Sample and fixture profiles** (`modules/visualizer/samples/*.json`, the insights and descent
  fixtures) are old-style takes. They stay valid and test this path.

---

## 7. Da'at and Tiferet after the change (as ruled, TC3-3, TC3-17, TC3-20; corrected, C1, C11, C20)

**Da'at.**

- *The consistency check* reads the session's answers across exams, as now, in memory during the
  finish. It stores what the meeting made in that session: the comparisons, the divergences and the
  ask-once record, as the session's record (C20).
- *The fidelity metric* (`resolver/fidelity.py`, run by `resolve.daat_phase`) reads the opened view:
  worked-out readings for its retest, self-against-observer and cross checks; `consistency.score.*`
  worked out on Bet from Da'at's session records (`consistency.score.paibor` included: `a_divergence`
  reads every `consistency.score.*` key); and provenance. It sets measure and gates only.
- *Da'at makes no polar position under option B* (TC3-6, C11). If the owner refuses the pooling step and
  chooses option A, Da'at would make them, against the council's advice.

**Tiferet.**

- *Borderline's own readings* come from its own 64 answers only. No other value alters them (statement
  17).
- *The coordinate* reads only what descends to Tiferet: PAS on Yod, QCAE on Lamed, RAADS-R on Nun,
  Jyotish on Chet (the Sade Sati phase and the running periods are recorded, not applied). All of these
  are worked out at M2 from those spheres' answers and first readings. SOI-R and Anima / Animus never
  reach it: their passages are Tzadi and Tav, which run below Tiferet. At M2 it is handed a document of
  Chokhmah, Binah, Chesed, Gevurah and Tiferet only, so a lower sphere's reading is not even in reach
  (TC3-20).
- *Tiferet's polar share* comes from Borderline's own answers, leaves on Resh, and is never added to
  the coordinate (TC3-7).
- *Stored at Tiferet:* the coordinate and the 9 feed switches. The coordinate is "the one mixing point"
  in four records; this design reads that as the one mixing point at Tiferet, which the owner is asked
  to confirm (C1, choice 5a).

**The direction of flow holds**, for four reasons:

1. each `readings.py` function receives one sphere's essence and nothing else;
2. worked-out values move only down their station's route;
3. Da'at's reads are of measure, off the 22 paths, as ruled;
4. nothing below a sphere writes into it; Malkhut still reads only the gather.

---

## 8. The polar positions (as ruled, TC3-6, TC3-7, TC3-8, TC3-23; corrected, C1, C6, C7, C8, C9, C11, C12, C18)

`docs/design/polar-axes.md` scores **21 two-pole lines** straight from the answers. It proposes
(section (g)) that the **15 lines whose questions come from more than one sphere** be made once at
Da'at, on Bet, and stored; and that the **6 one-sphere lines** (MF, DRAW and FACE from Yesod's answers;
SEX from Netzach's; SENSES and MANNER from Gevurah's) not be stored. Its section (h) item 6 records the
Da'at placement as "decided by delegation". The owner's own answer to this very question was "ensure
compliance with that style of kabbalah and sefirot" (statement 20, item 3). The third tree council found
that (h) item 6 deviates; it is **held pending the owner's choice 1**, not superseded (C11).
(`polar-axes.md` is being edited by another workflow; the sections cited are as read on 2026-12-13.)

**Which spheres the lines draw on.** From `polar-spec.json` (`axes[].spheres`), a file another
workflow is editing: 9 of the 15 cross-sphere lines draw only on spheres above Yesod (PEOPLE, EASE,
FEEL, FOCUS, BONDS, SELF, MOOD, STRESS, CARE). 6 also draw on Yesod (OPEN, READ, FITS, MIND, HEART,
CHANGE). Binah is on all 15. None draws on Chokhmah, Netzach or Hod. The 15 lines need 40 shares in all.

**The 6 one-sphere lines (as ruled, TC3-8: complies).** They are readings of one sphere, like any
other. Each is named under its home namespace (for example `anima_animus.polar.mf`, `soir.polar.sex`,
`raadsr.polar.senses`) and worked out by the home `readings.py`, which calls the polar rule and key as
a library. MF, DRAW and FACE are made inside Yesod and leave by Tav; SEX leaves on Tzadi; SENSES and
MANNER on Nun. Not stored. One `polar.*` namespace could not hold lines of three stations: the gather
stamps a route by a key's first name segment (`audit.route_for_key`), so some would get a false route.

**The 15 cross-sphere lines.** A position is the mean of the item scores (−1 to +1) of the answered
questions on its line (`polar-axes.md` (c)). It is new: it is made where several spheres' data meets.
The choices, with the council's verdict on each, as corrected:

| Option | On the tree | In the code | The council's verdict |
| --- | --- | --- | --- |
| **A. Da'at, made once and stored** (`polar-axes.md` (g)) | The positions would descend Bet, Resh, Tav. | A new `polar.*` namespace at Da'at, written at each finish from the stored answers of every sphere. | **Deviates (TC3-6, C6).** (1) A position is a value, and Da'at's ratified work is measure (§0.4): what reached Da'at would be used to make a value there. Rising to Da'at as light, for measure, is allowed (TC3-3); the first reason, that the rise itself is the one the owner removed in statement 17, is withdrawn, since statement 17 removed two rising feeds into the coordinate. A widened Da'at would cure this point only. (2) The route stamp would read "Bet, Resh, Tav" although most of the answers never passed Bet. (3) It rests on the answers being in Keter's record, which TC3-1 rejects, and stores 15 values per person that go stale. |
| **B. Yesod, worked out at the gather, not stored** | Every route meets at Yesod: "Yesod receives them all and bestows into Malkhut" (Pardes 8:26); Yesod is the union, the *shoshvin* (Pardes 8:23). The 6 lines that use Yesod's answers can meet the upper spheres nowhere above Yesod, since no channel rises from it. On the ruled routes, the 9 upper-only lines would first meet at Tiferet, whose mixing is reserved for the coordinate (statement 17, TC3-17) (C7). So one place, Yesod, serves all 15. | Each sphere works out its **share** of each line from its own answers (below); the gather pools the shares of a line: the same mean, each answer counted once (`polar-axes.md` (h) item 10). No answer leaves its sphere; only the shares descend. 40 shares and 15 positions worked out at each descent (C9). | **Complies under a named arrangement (TC3-6):** *the Yesod gather as the union where the routes meet.* The gather contract has no combining step today, and "it never combines two values into one" (`dimensionality.md`) describes the code, not a ruling. Open only if the owner confirms the narrow reading of "the one mixing point" (C1, choice 5a) and ratifies the pooling step (choice 1). Nothing is stored. |
| **C. Worked out in the tool** | The tool (`tools/explorer/`) is the owner's view of many people, some of them generated (313 people, seed 786, `polar-axes.md` (h) item 18). | `modules/polar` computes positions inside the tool. | **Split (C12).** For real people, worked out from the store: not a tree verdict; the explorer would bypass the as-of step and Da'at's gates the gather applies, so it could show a position the person's own scene does not. For generated people: nothing of the tree applies (no store, no descent). The owner chooses (choice 9). |
| **D. Other places** | Tiferet; Keter; each sphere storing its shares. | | **Deviates (TC3-6).** Tiferet: statement 17. Keter: it holds the givens and no module, and every read would rise. Stored shares: a reading stored inside a sphere, against statement 20 item 2. |
| **E. Gevurah, for the four lines that could meet there** (PEOPLE, EASE, FOCUS over 6 Dalet; FEEL over Dalet, 15 Tet and 2 Alef) | Weighed after verification (C7); no seat weighed it. | | **Deviates (C7, the corrections' inference).** Dalet, Tet and Alef carry no ruled route for values (`council/resolution.md` §4.4; Dalet deferred, "no document says how RAADS-R would use it", architecture council §4.2); Gevurah would make a value from Binah's and Chesed's data, against Beriah's "scored alone"; and it serves 4 of 15 lines, so Yesod would still be needed for the other 11. |

**B, if the owner confirms choice 5a and ratifies choice 1.** It is the only option where the positions
are made "upon the descent", at the one place the descent brings every sphere together, and nothing new
is stored ("we do not need to enable excessive corruption"). Against statement 19's "reduce derivatives"
it works out 40 shares (240 numbers) and 15 positions at every descent, where A would store 15 values
(C9). If the owner refuses the pooling step, the choices left are set out in the resolution ("For the
owner", choice 1).

**A merged average? (C18).** The architecture council's Lurianic seat warned: "Holding together is not
merging ... a merged average, loses the faces. So the relay holds each namespace intact"
(`architecture-council/lurianic-scholar.md`, lines 33 to 36). The council's reading, an inference resting
on the third council's Lurianic seat (lines 321 to 324): a pooled position replaces no namespace. Every
namespace still reaches Malkhut intact, the shares are named, and the gather records which shares it
pooled, so the faces stay beside the new value.

**How B works (as ruled, TC3-7; corrected, C8).**

1. **A share is a reading of its home sphere.** It is named in the home namespace and worked out by the
   home `readings.py`, which calls the polar rule and key in `modules/polar` as a library. The rule and
   key keep one home; the reading keeps its sphere. Upper spheres' shares leave on their exit channels
   (Yod, Lamed, Nun, Resh) and pass the relay as whole keys.
2. **What a share carries,** for each line: the sum of the pulls, the number answered, the number of
   items the person could be shown, the sum of the squared pulls, and the number of answered items
   worded toward each pole (six numbers). With them the gather never reads an answer.
3. **Yesod's own share is made inside Yesod,** when its vessel is opened, not on Tav, which runs past
   the gather.
4. **Tiferet's share** comes from Borderline's own answers, leaves on Resh, and is never added to the
   coordinate.
5. **The pool (corrected, C8).** The gather pools only lines listed in the registry (a `pooled` row,
   section 4.2). For each, from the shares that reach it, it computes: the sums across shares; the
   position P = (sum of pulls) / (number answered); the spread of the pulls, from the sums and squared
   sums, and the band h = 1.96 × spread / √n; the placement test (at least half of the items the person
   can be shown answered, and never fewer than 3); the one-sided flag (every answered item worded toward
   the same pole); coverage (answered out of shown) and confidence, coverage × (1 − h) floored at 0; and
   the list of shares it pooled. It does not reweight, fill or change a share.
6. **A place on the tree.** The pooled positions take a namespace of their own whose station is Yesod
   (`ruling.namespace_stations`); otherwise the gather's REFUSE step would turn them away. Their route
   is Tav alone. The name `polar` (from `polar-axes.md` (h) item 6) may stay, now at Yesod. The gather
   contract gains a step, POOL. These changes to `tree.json` and `audit.py` are made only on the
   owner's ratification.
7. **Nothing is stored.** Malkhut reads the positions on Tav, like every other value.
8. **A closed gate** withholds that sphere's share, by the ruled gate step ("a closed vessel
   contributes no key"). A position missing a share is placed when the answers that arrived meet the rule (T5, X30).
9. **Each answer counts once.** A share skips an answer its sphere holds only by pointer (section 1.2).

**The weekly sky print (as ruled, TC3-23).** `polar-axes.md` (h) item 17 plans it "beside the gather
rather than through it". That deviates: it is a read into Malkhut from outside Yesod (Pardes 7:3), and
the surround's values "come from the gather like any other" (`ruling.read_write_rule`, SURROUND). The
person's own positions come from the gather. How other people's positions may enter one person's scene
is the owner's (choice 3).

Either way, the positions need the answers stored with each sphere first (build plan, step 0b).

---

## 9. What the server stores and exports; migrations (as ruled, TC3-10, TC3-11, TC3-12, TC3-22, TC3-25; corrected, C3, C20, C23)

**What a finish writes after the change** (`server/examrunner/pipeline.py`):

- each scorer's take with its answers as answer rows, and only its essence, meeting values and
  bookkeeping as keys; a filled answer as a pointer, not a copy (TC3-11);
- answers given without a take of their sphere (PAS supplements; perspective under arousal), and each
  observer's answers, on observations of role `responses` (C23), through the store's existing
  `responses` path, each linked to its session;
- each chart take with its essence (the period lists included) and a pointer to the `subject.birth`
  observation the engine ran on; `birth_subject` returns that observation's id so the chart runs can
  record it; the side block no longer keeps a copy of the birth input (C3); *as built with group 2
  (2026-12-13):* a chart take that has the pointer keeps no copy of the birth input (X18 of `docs/OPEN-ITEMS.md`,
  decided by delegation); a take without the pointer keeps the copy and the readings fall back to it (Build plan,
  group 2 as built);
- the Jyotish ingest keeps Saturn's transits and the three period lists, and no longer stores the Sade
  Sati cycles or the running periods (`ingest.py` `WINDOW_LISTS`, `split_windows` handle these lists
  today); *as built with group 2 (2026-12-13):* the Sade Sati cycles and the six dated readings (the running
  periods among them) are no longer stored; the export lists a take's own-date values for them no more (X17 of
  `docs/OPEN-ITEMS.md`, decided by delegation), and they are worked out again, equal, when it is read back (Build
  plan, group 2 as built);
- Da'at's session record, without the copy of every answer (TC3-12, C20); the finish, `explain` and the
  follow-up prompts read the profile, not `exam_session.consistency`;
- a Borderline re-score as key observations (coordinate and feed switches), with the feed takes and
  reading versions it used as bookkeeping (TC3-10; the bookkeeping is not built now: it rides with Q4, X25 of `docs/OPEN-ITEMS.md`).

**Guards that test empty values.** Several refuse or skip a take because its `values` are empty. Once a
take holds only answers they would refuse every new take. Each must test whether the function yields its
reading, or whether answers or essence are present: `score_aacs` ("fewer than 5 of the 6 items
answered"), the `if not entries` test in `Pipeline._run`, `clear_chart` (`cur.get("values")`), and any
other `.get("values")` test in `pipeline.py` found in the same pass.

**What the export returns** (`server/examrunner/app.py` `export`):

- `profile` and `profile_loose`: the store's snapshot, now with each take's `answers`, its answer sets
  and its `extra`, for the main take and every earlier one. Today `uprofile/export.py` `build` returns
  answers only inside the main take's side block, and earlier takes with their `values` only.
- a new `readings` block: every reading worked out in the export's descent, each with its value, home,
  passage and route, marked as worked out. The export then still carries every value the person's
  outputs used, as it does today ("The JSON export carries everything", `outputs.py`). It is a copy.
  Whether a path that reads an export back drops it is the owner's (choice 7).
- `insights` and `writeup`: unchanged. `exam_sessions`: whether it keeps the runner's answers is the
  owner's (choice 7).
- Screens are unchanged: no instrument score is shown on screen.

**Reading an export back.** `uprofile/ingest.py` `module_block` stores history takes from `values`
alone. It must store each history take's answers, answer sets and `extra`, so that an export read back
into a new store gives the same outputs for every earlier take.

**Questions asked of the store by key (corrected).** `uprofile/query.py` (`--current`, `--history`,
`--population`, `--pivot`), the views of `uprofile/views.py` (`pivot_<module>`) and of
`migrations/0002_query.sql` (`v_current`, `v_history`, `v_time_window`) read value rows by key. After the
change a store holds no value rows for the 172 worked-out keys, and `v_time_window` loses the lists the
ingest stops writing. The SQL views therefore give essence only. `query.py` answers `--current`,
`--history`, `--population` and `--pivot` for a worked-out key by opening each subject's vessel through
`descent/passage.py` `open_take` (with `--as-of`), and for stored keys as now. The store's tests
(`uprofile/tests/test_durable.py`) move from `qcae.total`, which is removed, to a stored key, and test a
worked-out key (`raadsr.total`) through the query tool.

**The prototype screen.** `ui/prototype/js/app.js` reads values from stored takes (`val()` over
`M[m].values`, the history values in `prevOf`, the Jyotish side block); `ui/prototype/build_data.py`
embeds the samples as stored. For a new-style take `val("qcae.cognitive")` would be undefined. So
`build_data.py` builds its data from the gather (and the export's `readings` block), and `app.js` reads
that.

**Migrations.**

- **Profile store (SQL): none needed.** The `item` and `response` tables and the `responses` role exist;
  axis ids are kept. An extra column such as `item.module` would only help plain-SQL queries; it is
  optional and additive.
- **Exam runner store (SQL): none.** `exam_session.consistency` is no longer written for a new finish (X21, 2026-12-20); it is read only for a session finished before Da'at's records were kept in the profile, and written only when the profile could not keep the session's record.
- **Document formats change.** `modules/visualizer/schema/profile.schema.json` gains `answers`, answer
  sets and `extra` on each take and on each `history` entry. Proposed: snapshot `schema_version` "2" and
  export format `matrixconformity-export/2`, with readers accepting both.

---

## 10. What stays identical for the person, and how it is proven (as ruled, TC3-2, TC3-14, TC3-18; corrected)

**Must not change:** every insight (which fire, their text, rank and timing), the write-up (JSON,
Markdown, HTML) and every scene parameter, for the same answers, birth data and date.

**Allowed differences, listed before any run:** snapshot ids and times; in the gather's key set and in
the export, the 10 removed keys of section 6 and the moving of readings from `values` to `readings`;
the `jyotish.dasha` feed record in a Borderline side block written at M2 (C25).

*Wording, 2026-12-13 (group 1).* "The 10 removed keys of section 6" are the keys that leave `sample_full`'s
gather. Section 6's rule covers every removed key: each group's are listed in the Build plan, and group 1's
include the 13 journal counts that T11 of `docs/OPEN-ITEMS.md` removed. The entries of
`tools/compare/allowed.json` follow that rule and name the group and, for the 13, T11.

**Added to the list (2026-12-13, decided by delegation, X10 and X11 of `docs/OPEN-ITEMS.md`).** Section 9
plans these export changes and the first list did not name them: the export's format 2 and the
snapshot's `schema_version` 2; `answers` and `answer_sets` on every take; each earlier take's `extra`;
the `readings` block; the chart takes' `birth_observation`; `readings_version` on each take; Da'at's
take without `filled_responses`; and the observation fields `carried_over` and `unanswered`. Each is
one entry of `tools/compare/allowed.json`, limited to the export.

**Added to the list (2026-12-13, decided by delegation, X14 of `docs/OPEN-ITEMS.md`).** In the export, an
earlier combined consistency take's counts and scores (`consistency.count`, `consistency.unexplained`,
`consistency.score.*`) no longer appear among that take's values and move nowhere: the `readings` block lists
the current gather's readings only (section 9). They are worked out again, equal, when the export is read
back. One entry of `tools/compare/allowed.json`, limited to the export.

**Added to the list (2026-12-19, decided by delegation, X17 and X18 of `docs/OPEN-ITEMS.md`, in line with statement 20,
item 2, and the precedent of X14).** In the export (X17), the readings of an earlier chart take (Jyotish or
Babylonian) no longer appear among that take's values and move nowhere, and a Jyotish take's six dated readings
(`jyotish.mahadasha`, `antardasha`, `pratyantardasha`, `sade_sati_phase`, `dhaiya`, `pratyantardasha_window`) leave
the take's values for its own date: the `readings` block lists the current gather's readings only (section 9). They
are worked out again, equal, when the export is read back. One entry per chart module for the earlier takes, with
each key named, and one for the six dated readings. In the export (X18), a chart take that points to the birth
observation keeps no copy of the birth input in its side block (`extra`: Jyotish `birth_local`, `birth_utc`, `lat`,
`lon`; Babylonian `birth`), one entry naming exactly those fields. All four are limited to the export and marked
"group 2" in `tools/compare/allowed.json`.

**Added to the list (2026-12-19, for group 3, on the precedents X14 and X17 of `docs/OPEN-ITEMS.md`, in line with
statement 20, item 2; X19 of that file decides the same for groups 3 to 6, by the owner's delegation on 2026-12-19).**
For groups 3 to 6, in the export, the readings of an
earlier take of a module whose group is done no longer appear among that take's values and move nowhere: the
`readings` block lists the current gather's readings only (section 9). They are worked out again, equal, when the
export is read back. One entry per module, with each key named and "group N" and X19 marked, in
`tools/compare/allowed.json`. Group 3's four are the QCAE, RAADS-R, SOI-R and AACS entries marked "group 3, X19"; group 4's is the Anima / Animus entry marked "group 4, X19". Two
more group 3 entry is not about readings. T8 (the SOI-R norm position): the SOI-R take's observation gains
`about_you_from`, the observation each About you answer was given in. Not allowed by group 3, and so not done then: dropping the second
copies of an answer from a new take's side block (RAADS-R's `extra.items`, a QCAE take's `extra.ptarousal_responses`
where the take carried the group over). The owner's statement 28 ("Deduplicate - ssot") then settled it, and X21
(2026-12-20, decided by delegation) allows it: the "dedupe 1" entries of `tools/compare/allowed.json` name the export
paths, and "Second copies, part one" below says what is built.

**Added to the list (2026-12-20, for group 4, under X19 of `docs/OPEN-ITEMS.md`, decided by delegation on 2026-12-19).**
The same rule as group 3's, for Anima / Animus: in the export, the readings of an earlier Anima / Animus take no longer
appear among that take's values, and move nowhere; the `readings` block lists the current gather's readings only. One
`removed` entry of `tools/compare/allowed.json`, each of the module's 34 readings named under the export's history values,
marked "group 4, X19". With it, group 4 adds four entries for what section 6 and section 10 already allow: its 13 removed
keys leave the gather, the opened takes and the export's profile (three entries), and its readings move from the take's
values to the `readings` block (one entry, equal values).

**Added to the list (2026-12-20, for group 5, under X19 and X21 of `docs/OPEN-ITEMS.md`, both decided by delegation).** The same
rules as for groups 3 and 4, for PAS: the 16 removed keys leave the gather (with each key's provenance record), the opened
takes and the export's profile (with the key's key metadata and its entry among the superseded values), three entries; the
two readings a new take no longer stores, `pas.digit_symbol` and `pas.normal_level`, move from the current take's values to
the `readings` block (equal values, one entry each) and leave an earlier take's values (X19, one entry naming both); and,
under X21, the fields of a new take's side block that only repeat a value the take holds leave the export (one entry
naming each path). Seven entries marked "group 5". Nothing else is allowed: the key metadata of a reading kept as a key
observation and the export's superseded values for it were not on the list, so those readings stay stored (see "Group 5,
as built"). Whether "the removed keys of section 6" covers a key's provenance record, key metadata and entry among the superseded values is read as yes (a removed key was stored with them); X22 (i) of `docs/OPEN-ITEMS.md` (decided by delegation, 2026-12-20) confirms it. X22 (ii) let group 5b set aside, by named entries citing X22, the export's key metadata and superseded values of a worked-out reading and the gather's provenance record of it, provided every value shown on screen and every reading in the readings block stays equal; group 5b built it (the next paragraphs).

**Added to the list (2026-12-20, for group 6, under X19 and X22 of `docs/OPEN-ITEMS.md`, both decided by delegation).** The same
rules as for groups 3 to 5, for Borderline: the 31 removed keys leave the gather, the opened takes and the export's profile
(three entries; each of the 31 named, current take and history); the readings a new take no longer stores move from the current
take's values to the `readings` block (equal values; 44 entries, one named for each key, as group 5 did) and leave an earlier take's
values (X19, one entry naming the 44 keys). 48 entries marked "group 6". No entry names key metadata, superseded values or a
provenance record, because a Borderline take has none (X22 (i): they would leave with a removed key; there were none to set aside).
The coordinate and the nine feed switches stay stored (Q4), and the comparison shows them equal.

**Added to the list (2026-12-20, for group 5b, under X22 (ii) and X19 of `docs/OPEN-ITEMS.md`, both decided by delegation).** A new PAS take
stores none of its 19 remaining readings, and none of the key observations a PASQ part or a supplement folded into the take would have
given. 25 entries marked "group 5b", each key named, none of the kind "ignore": (1) in the gather, the 19 readings' provenance records
(`provenance/pas/key_meta/<key>`) leave (X22); (2) in the gather, the retake count of a key observation that remains (the eleven
supplement readings that a supplements-only session stores, the formula excepted) is one lower, 1 to 0, because the key observations a
take would have given are not stored to be counted (X22); (3) in the export, the 19 readings' key metadata leaves, the whole
`key_meta` object when none remains (X22); (4) in the export, the same retake count, 1 to 0 (X22); (5) in the export, the 19 readings'
entries among the superseded values leave, the whole record when none remains (X22); (6) an earlier take's values lose the 19 readings
in the export (X19, as for every group); and (7) the 19 readings move from the current take's values to the `readings` block, one entry
for each, equal values. Nothing on screen differs: the scene, the insights, the write-up, the explain lists and the `readings` block are
equal to the old build's. The comparison used 22 of the 25 entries' keys: the three `compensation_state` moves are named and not
exercised, because no sequence of the comparison gives a PASQB session with the supplements' pasqbs items in the same session (the
runner words the pasqbs items from the pole the profile already holds); the server tests cover them.

**Added to the list (2026-12-20, for group 7, under X4 and T1 of `docs/OPEN-ITEMS.md`, both decided by delegation).** The 6 one-sphere
polar lines and the 40 shares are readings of the opened profile that no take stores. 12 entries marked "group 7", each of the 46 keys named,
none of the kind "ignore", all of the kind "added": in the gather (`keys/<key>` and `history/*/*/<key>`) and in the readings block
(`*/values/<key>` and `*/history/*/values/<key>`), for the outputs `*gather` and `*readings`. The old build has no such key, so an
"added" entry sets the key aside whatever its value is: the comparison shows that nothing else moved and cannot show that a value is
right. The values are held by the tests of modules/polar (`test_home.py`), by `Battery` and `PolarKinds` in the server suite, and by the
proof on the 313-person population. Nothing on screen differs: Da'at's `has_data` leaves the polar keys out, which keeps the clarity map, the
scene, the insights and the write-up equal to the old build's.

**Added to the list (2026-12-26, for group 8, under T1 and T5 of `docs/OPEN-ITEMS.md`, both decided by delegation).** The 15 pooled
polar positions are made at the Yesod gather and no take holds them. One entry marked "group 8", of the kind "added", for the output `*gather`,
names each of the 15 keys (`keys/polar.<line>`). A pooled key has no history entry and no readings output, so no further entry is needed. The old
build has no such key, so the entry sets the key aside whatever its value is; the values are held by the tests (`descent/tests/test_pool.py`,
`Battery`, `PolarKinds`) and by the proof on the 313-person population, not by the comparison.

**M2 (2026-12-20, X24 of `docs/OPEN-ITEMS.md`, decided by delegation).** The one allowed difference the plan listed for M2, the
`jyotish.dasha` feed record in a Borderline side block written at a finish (C25), does not show: the Borderline take stores only the
nine feed switches (statement 16), never the values the feeds read. No entry was added and the comparison passes with none; a
difference at the coordinate or anywhere else would be a fault.

**How it is proven.** The old build is `claude/pre-reduction-build`. Each check runs on both builds
with a fixed clock. On that branch ee50738 is the build before the Babylonian reading moved to Hod;
the commit compared is 747e637, the same build with that move (2026-12-13).

1. **Every reading, key by key.** The full battery of `server/tests/test_pipeline.py` (`Battery`,
   `ALL`) with full birth data, run through the app's test harness. On the old build, list every stored
   key of every take. On the new build, open the same profile and compare every worked-out reading
   with the old stored value: equal, to the stored rounding. Repeat with variants: partial answers and
   skipped items; PAS from PASQ only, from Wechsler only, and PASQ then supplements in a later session;
   Babylonian-only and no birth data.
2. **Outputs over the sample profiles.** `insights_full`, `writeup_doc` and `resolve()` (with its
   explain list) on `modules/visualizer/samples/*.json` (4 files) and the insights fixtures (old-style
   takes: the stored-readings path), and on the battery profiles (new-style takes). The difference must
   be empty, apart from the allowed differences.
3. **End to end through the server.** As `server/tests/test_e2e.py` does: enter birth data, run a full
   session, finish, then `GET /api/me/insights`, `/api/me/writeup` (all three formats), `/api/me/scene`
   and `/api/me/export`. Insights, write-up and scene byte for byte; the export after the allowed
   differences.
4. **Sequences.** Each through the server on both builds, comparing outputs and every reading:
   - a QCAE retake, and a QCAE retake with item 5 skipped (the subscale must be absent, not carried);
   - an AACS session with 5 of 6 answered after one with 6 (the newer must stand);
   - a Wechsler session, then a PASQ-only session (`verify/pas_cross.py`);
   - a Wechsler session, then a pasqc-only session (`verify/pas_nl_drop.py`);
   - a supplement-only PAS session: every `clarity.*` value unchanged (`verify/pas_supp_main.py`);
   - an observer rating: every `clarity.*` value and `a_retest` unchanged;
   - an old PAS take with stored readings followed by a new PASQB-only session (TC3-14);
   - a Borderline re-score after a PAS retake; a Borderline session without the dcs block after one with
     it (carry-over);
   - a consistency explanation, of the latest session and of an earlier one; a new session finished on a
     store whose consistency is an old combined take;
   - as-of dates before a retake and after a period change, and an old Jyotish take read at 2028-06-01
     and 2031-01-01 (`verify/asof_old.py`).
5. **An old store, and an export read back.** A profile store written by the old build, read by the new
   one: identical outputs. An export of a new store read back into an empty store: identical outputs for
   the main take and every earlier take.
6. **Chart readings.** Over the sample charts and the engine fixture, the running periods worked out
   from the stored lists equal today's, on every boundary date of the lists; `sade_sati_cycles` worked
   out from the stored transits equal the engine's cycles.
7. **Purity and versions.** If the owner adds the purity test (choice 7), each `readings.py` passes it.
   A take scored under an earlier version of a reading function gives the same readings after the
   function changes.
8. **Cost.** Measured with `/tmp/claude-0/s/459751242621/scratchpad/reduce/verify/cost.py`: today
   `resolve.gather` on `sample_full` (the largest sample, 12 vessels) takes about 6.3 ms. Opening its 3
   QCAE, 3 RAADS-R, 3 SOI-R, 2 PAS, 2 Anima / Animus, 1 Borderline and 1 consistency takes would add
   about 16.6 ms, from the scorers' median times; this is an estimate, since `sample_full` has no
   answers. So about 23 ms per gather, once one opening per descent is in place (today the snapshot is
   opened twice, which would double it). The export runs one gather; the scene runs its own. RAADS-R's
   function must not rebuild Da'at's registry, which is most of `score_raadsr`'s 2.7 ms (an inference,
   not measured apart).

---

## What the council ruled

This design first ended with fifteen questions for the council. The third tree council answered them
and ruled on the departures its three seats found. The full reasons, the seats' positions, the
corrections after verification and the choices left to the owner are in
[`docs/audit/tree-council-3/resolution.md`](../audit/tree-council-3/resolution.md); the machine copy is
[`rulings.json`](../audit/tree-council-3/rulings.json).

| Question | Ruling | Verdict | Where this design follows it |
| --- | --- | --- | --- |
| 1. Answers kept in each sphere's own vessel | TC3-1, C16 | complies under a named arrangement: each station's answer sheet is its own Atzilut work | §0.2, §1.2 |
| 2. The passage is the home station's exit channel | TC3-2, C5 | complies; the one-place rule is amended by statement 20, item 2 | §0.6, §2.1, §2.3, §3.1 |
| 3. Da'at reads opened vessels | TC3-3 | complies | §2.1, §7 |
| 4. The chart engines' essence is the sky's first readings | TC3-4, C3, C22 | complies; a pointer to the birth observation; the period lists are essence | §1.3, §1.4, §2.3, §4.1 |
| 5. Hod's essence is the counts of the page | TC3-5 | complies under a named arrangement; refused by delegation for the journal on 2026-12-13 (T11): the entries are the essence | §1.5 |
| 6. Where the 15 cross-sphere polar positions are made | TC3-6, TC3-7, C1, C6 to C9, C11, C12, C18 | B complies under a named arrangement, open only on choices 5a and 1; A, D and E deviate; C goes to the owner | §8 |
| 7. The 6 one-sphere polar lines | TC3-8 | complies, named under the home namespace | §3.1, §8 |
| 8. The SOI-R norm position | TC3-9, C4 | complies under a named arrangement; resolved by delegation 2026-12-19 (T8, choice 8): a pointer, worked out on Tzadi | §1.3, §2.2 |
| 9. A Borderline re-score as key observations | TC3-10 | complies, with bookkeeping of feed takes and versions | §5, §9 |
| 10. Answers given once | TC3-11, C24 | deviates as first written; a pointer complies | §1.2, §1.3, §4.3, §9 |
| 11. The consistency take's copy of every answer | TC3-12, C20 | complies; session records in the profile, combined on Bet | §1.2, §5, §9 |
| 12. The relay forwards readings, not answers | TC3-13, C21 | complies; PAI-BOR answers are answer rows | §3.2 |
| 13. Old takes keep their stored readings | TC3-14, C22, C23 | complies; dated Jyotish readings re-read; today's essence rule | §5, §6, §10 |
| 14. The Jyotish as-of reader moves to the station | TC3-15, C19 | complies; the as-of step re-worded | §2.3 |
| 15. The registry as the record of every value read | TC3-16, C3, C14 | complies; its checks offered to the owner | §4 |

Rulings on matters the questions did not ask:

| Ruling | What | Where this design follows it |
| --- | --- | --- |
| TC3-17, C1 | "The only place mixing happens" read as the only mixing at Tiferet: narrows four records, owner to confirm | §0.6, §7, §8 |
| TC3-18 | Worked-out readings do not change after the fact: versioned reading functions | §3.1, §5, §10 |
| TC3-19, C13 | The self-harm flag: worked out on Resh once its answers are stored, always raised | §1.3 |
| TC3-20, C25 | The coordinate is handed a document of the five spheres that descend to Tiferet | §2.2, §3.2, §7 |
| TC3-21, C17 | Binah choosing its own next questions: a named arrangement, an inference | §2.2 |
| TC3-22, C23 | Observer answers as answer rows on answer sets rated by the observer | §1.3, §4.3, §5, §9 |
| TC3-23 | The weekly sky print through the gather | §8 |
| TC3-24, C11 | What `polar-axes.md` must give up; (h) item 6 held pending choice 1 | §1.2, §8 |
| TC3-25, C14, C20 | The export's copies and the runner's stores | §1.2, §4.4, §9 |
| TC3-26 | One item list, by generation | §4.3 |
| TC3-27 | The Alef feed: not built, no change now | §2.1 |
| TC3-28, C2, C5, C15 | Earlier records amended on the owner's statement 20 (item 2) | §0.1, §0.2, §1.2, §2.1 |
| C10 | Whether meeting values stay stored: the owner's | §0.6 |

---

## Appendix A: every worked-out reading, with its passage

172 keys (174 since T11 added `journal.entries_count` and `journal.words`; 173 since X13 held `babylonian.omens`
stored, 2026-12-13; 180 since T8 moved seven SOI-R norm keys here, 2026-12-19; 184 since X21 moved the four Anima / Animus routing answers here, 2026-12-20; 230 since group 7 added the 46 polar readings, which the rows below do not list: the registry's `passages` rows that carry `polar` are their list). The 15 pooled positions of group 8 are held "pooled", not "passage": they are made at the Yesod gather from shares and belong to no sphere's passage, so no row here is theirs (the registry's `pooled` list is). "Read at" names the reading places found by the audit's reader scan: Tiferet (the
coordinate), Da'at (clarity and fidelity), the letters (symbol bindings), the gather (today's as-of
reader and the raised self-harm flag), insights, scene, write-up, the prototype screen, the next PAS take,
and the PAS function itself. Eleven Borderline keys have no producer today; they hold no value now or
after.

The rows below are generated from the corrected table and were not edited by hand, except the
`anima_animus.input.*` rows (2026-12-20, X21) and the `journal.*` rows (2026-12-13, T11 of `docs/OPEN-ITEMS.md`: `journal.entries_count` and `journal.words` added,
`journal.span_days` made from the entries) and the 11 `babylonian.*` rows: on 2026-12-13 their home and passage were changed from "Chokhmah, 14 Chet" to "Hod,
22 Qof", when the Babylonian reading moved to Hod (tree-council-4, TC4-3). The `babylonian.omens` row was taken out the
same day: the key is held stored (X13 of `docs/OPEN-ITEMS.md`; section 1.4). Yesod's "10 Tav"
means made inside Yesod and leaving by Tav. Where a row is made from the latitude
(`jyotish.frame.*`, `babylonian.frame.lat`), it is the latitude of the birth observation the engine ran
on, read through the take's pointer (C3). The routing steps `anima_animus.figure.step.*` also read sex at
birth and gender identity from "About you" by pointer.

| Key | Home | Passage | Made from | Read at |
| --- | --- | --- | --- | --- |
| `jyotish.lagna` | Chokhmah | 14 Chet | jyotish.positions.Asc (30-degree bands; already a field of the position) | Da'at, insights, prototype, scene, write-up |
| `jyotish.moon_sign` | Chokhmah | 14 Chet | jyotish.positions.Moon (30-degree bands; already a field of the position) | Da'at, letters, prototype, scene, write-up |
| `jyotish.janma_nakshatra` | Chokhmah | 14 Chet | jyotish.positions.Moon (13 deg 20 min bands; already a field of the position) | Da'at, prototype, scene, write-up |
| `jyotish.positions.KetuMean` | Chokhmah | 14 Chet | jyotish.positions.RahuMean + 180 degrees | scene |
| `jyotish.mahadasha` | Chokhmah | 14 Chet | the engine's period lists and the as-of date (the period holding the date; outside the stored sub-period lists, laid out as modules/descent/asof.py period_lists does) | Da'at, Tiferet, insights, letters, prototype, scene, write-up |
| `jyotish.antardasha` | Chokhmah | 14 Chet | the engine's period lists and the as-of date (the period holding the date; outside the stored sub-period lists, laid out as modules/descent/asof.py period_lists does) | Tiferet, gather, insights, letters, prototype, scene, write-up |
| `jyotish.pratyantardasha` | Chokhmah | 14 Chet | the engine's period lists and the as-of date (the period holding the date; outside the stored sub-period lists, laid out as modules/descent/asof.py period_lists does) | Tiferet, gather, insights, prototype, scene, write-up |
| `jyotish.sade_sati_phase` | Chokhmah | 14 Chet | jyotish.saturn.transits and the as-of date | Tiferet, gather, insights, letters, prototype, scene, write-up |
| `jyotish.dhaiya` | Chokhmah | 14 Chet | jyotish.saturn.transits and the as-of date | gather, insights, letters, scene, write-up |
| `jyotish.frame.asc_azimuth` | Chokhmah | 14 Chet | jyotish.positions.Asc, jyotish.frame.mc / ramc / obliquity and the latitude of the birth observation the engine ran on, read through the take's pointer (jyotish.py frame()) | scene |
| `jyotish.frame.ecliptic_tilt` | Chokhmah | 14 Chet | jyotish.positions.Asc, jyotish.frame.mc / ramc / obliquity and the latitude of the birth observation the engine ran on, read through the take's pointer (jyotish.py frame()) | scene |
| `jyotish.pratyantardasha_window` | Chokhmah | 14 Chet | jyotish.periods.pratyantardasha and the as-of date | insights, scene |
| `jyotish.saturn.sade_sati_cycles` | Chokhmah | 14 Chet | jyotish.saturn.transits (phases joined, gaps under 400 days closed) | gather, scene |
| `babylonian.sun_sign` | Hod | 22 Qof | babylonian.positions.Sun (its sign field) | scene |
| `babylonian.moon_sign` | Hod | 22 Qof | babylonian.positions.Moon (its sign field) | insights, scene, write-up |
| `babylonian.moon_sign_uncertain` | Hod | 22 Qof | babylonian.positions.Moon (its sign_uncertain field) | scene |
| `babylonian.eclipse.kind` | Hod | 22 Qof | babylonian.eclipses (the birth-month eclipse, lunar first) | insights, write-up |
| `babylonian.eclipse.land` | Hod | 22 Qof | babylonian.eclipses (each entry already carries its land) | insights, write-up |
| `babylonian.eclipse.jupiter_present` | Hod | 22 Qof | babylonian.eclipses (the birth-month eclipse, lunar first) | insights, write-up |
| `babylonian.calendar.day_uncertain` | Hod | 22 Qof | babylonian.calendar.dates (more than one day) | insights |
| `babylonian.moon.waxing` | Hod | 22 Qof | babylonian.positions.Moon less babylonian.positions.Sun (under 180 degrees) | scene |
| `babylonian.frame.known` | Hod | 22 Qof | babylonian.input_level (full / place / date) | scene |
| `babylonian.frame.lat` | Hod | 22 Qof | the latitude of the birth observation the engine ran on, read through the take's pointer to it (none without a place) | scene |
| `pas.ei.primitive` | Binah | 16 Yod | PASQ: 20 answers (share choosing one pole, banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, next PAS take, prototype, scene, write-up |
| `pas.ei.compensation` | Binah | 16 Yod | PASQB: 12 answers for the pole (share compensated, banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, prototype, scene, write-up |
| `pas.ei.modification` | Binah | 16 Yod | pasqc: 4 answers (banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, prototype, scene, write-up |
| `pas.rf.primitive` | Binah | 16 Yod | PASQ: 20 answers (share choosing one pole, banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, next PAS take, prototype, scene, write-up |
| `pas.rf.compensation` | Binah | 16 Yod | PASQB: 12 answers for the pole (share compensated, banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, prototype, scene, write-up |
| `pas.rf.modification` | Binah | 16 Yod | pasqc: 4 answers (banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, prototype, scene, write-up |
| `pas.au.primitive` | Binah | 16 Yod | PASQ: 20 answers (share choosing one pole, banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, next PAS take, prototype, scene, write-up |
| `pas.au.compensation` | Binah | 16 Yod | PASQB: 12 answers for the pole (share compensated, banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, prototype, scene, write-up |
| `pas.au.modification` | Binah | 16 Yod | pasqc: 4 answers (banded); or the Wechsler subtest scores | Da'at, Tiferet, insights, letters, prototype, scene, write-up |
| `pas.digit_symbol` | Binah | 16 Yod | Wechsler: Digit Symbol score against the Normal Level (from the 10 entered scores) | Da'at, Tiferet, insights, prototype, scene, write-up |
| `pas.normal_level` | Binah | 16 Yod | Wechsler: weighted sum of the 10 entered subtest scores | the PAS function |
| `pas.formula` | Binah | 16 Yod | pas.normal_level + the nine readings written as one string | prototype, write-up |
| `pas.ei.compensation_state` | Binah | 16 Yod | pasqbs: 4 answers cut at 0.5, read against pas.ei.compensation | Tiferet, write-up |
| `pas.rf.compensation_state` | Binah | 16 Yod | pasqbs: 4 answers cut at 0.5, read against pas.rf.compensation | Tiferet, write-up |
| `pas.au.compensation_state` | Binah | 16 Yod | pasqbs: 4 answers cut at 0.5, read against pas.au.compensation | Tiferet, write-up |
| `pas.contact_stability` | Binah | 16 Yod | pasqc: mean of 3 answers (items 13-15) | Tiferet, write-up |
| `pas.contact_instability` | Binah | 16 Yod | 1 - pas.contact_stability, else the three modification readings (pas/signals.py) | Tiferet |
| `pas.repression` | Binah | 16 Yod | the compensation states, else primitive strength x compensation level (pas/signals.py) | Tiferet |
| `pas.episodic` | Binah | 16 Yod | pas.digit_symbol at l+ or h+ (pas/signals.py) | Tiferet |
| `pas.regression` | Binah | 16 Yod | primitive strength x (1 - modification level), mean over dimensions (pas/signals.py) | Tiferet, letters, scene |
| `pas.stress` | Binah | 16 Yod | mean of pas.contact_instability, repression, episodic, regression (pas/signals.py) | Tiferet |
| `qcae.perspective_taking` | Chesed | 17 Lamed | 10 answers (items 1-10) | Da'at, Tiferet, insights, prototype, scene, write-up |
| `qcae.online_simulation` | Chesed | 17 Lamed | 9 answers (items 11-19) | Da'at, insights, scene, write-up |
| `qcae.cognitive` | Chesed | 17 Lamed | qcae.perspective_taking + qcae.online_simulation | Da'at, insights, prototype, scene, write-up |
| `qcae.emotion_contagion` | Chesed | 17 Lamed | 4 answers (items 20-23) | Da'at, Tiferet, insights, letters, scene, write-up |
| `qcae.peripheral_responsivity` | Chesed | 17 Lamed | 4 answers (items 24-27) | Da'at, insights, scene, write-up |
| `qcae.proximal_responsivity` | Chesed | 17 Lamed | 4 answers (items 28-31) | Da'at, insights, scene, write-up |
| `qcae.affective` | Chesed | 17 Lamed | the three affective subscales | insights, prototype, scene, write-up |
| `qcae.split` | Chesed | 17 Lamed | qcae.cognitive and qcae.affective, each as share of its range, subtracted | scene, write-up |
| `qcae.perspective_taking_stability` | Chesed | 17 Lamed | 6 perspective-under-arousal answers (borderline_pas exam, ptarousal block) | Tiferet, insights, write-up |
| `qcae.contagion_vs_perspective` | Chesed | 17 Lamed | qcae.emotion_contagion and perspective-taking weakness (qcae/signals.py) | Tiferet |
| `raadsr.social_relatedness` | Gevurah | 18 Nun | 39 answers (normative items reverse-keyed) | Da'at, Tiferet, insights, scene, write-up |
| `raadsr.circumscribed_interests` | Gevurah | 18 Nun | 14 answers (normative items reverse-keyed) | Da'at, insights, scene, write-up |
| `raadsr.language` | Gevurah | 18 Nun | 7 answers (normative items reverse-keyed) | Da'at, insights, scene, write-up |
| `raadsr.sensory_motor` | Gevurah | 18 Nun | 20 answers (normative items reverse-keyed) | Da'at, Tiferet, insights, scene, write-up |
| `raadsr.total` | Gevurah | 18 Nun | the four subscales (all 80 answers) | insights, prototype, scene, write-up |
| `raadsr.autistic_overlap` | Gevurah | 18 Nun | raadsr.social_relatedness and raadsr.sensory_motor against their cut points (raadsr/signals.py) | Tiferet |
| `borderline.dsm.1` | Tiferet | 9 Resh | 2 answers (dcs.1a, dcs.1b) | insights, scene, write-up |
| `borderline.dsm.2` | Tiferet | 9 Resh | 2 answers (dcs.2a, dcs.2b) | insights, letters, scene, write-up |
| `borderline.dsm.3` | Tiferet | 9 Resh | 2 answers (dcs.3a, dcs.3b) | insights, letters, scene, write-up |
| `borderline.dsm.4` | Tiferet | 9 Resh | 2 answers (dcs.4a, dcs.4b) | insights, letters, scene, write-up |
| `borderline.dsm.5` | Tiferet | 9 Resh | 2 answers (dcs.5a, dcs.5b) | insights, letters, scene, write-up |
| `borderline.dsm.6` | Tiferet | 9 Resh | 2 answers (dcs.6a, dcs.6b) | insights, scene, write-up |
| `borderline.dsm.7` | Tiferet | 9 Resh | 2 answers (dcs.7a, dcs.7b) | insights, letters, scene, write-up |
| `borderline.dsm.8` | Tiferet | 9 Resh | 2 answers (dcs.8a, dcs.8b) | insights, letters, scene, write-up |
| `borderline.dsm.9` | Tiferet | 9 Resh | 2 answers (dcs.9a, dcs.9b) | insights, letters, scene, write-up |
| `borderline.dsm.count` | Tiferet | 9 Resh | borderline.dsm.1-9 at or above 0.5 | Da'at, insights, scene |
| `borderline.ampd.negative_affectivity` | Tiferet | 9 Resh | PID-5-BF, which the app does not ask | scene |
| `borderline.ampd.antagonism` | Tiferet | 9 Resh | PID-5-BF, which the app does not ask | insights, scene |
| `borderline.cptsd.affect_dysregulation` | Tiferet | 9 Resh | ITQ, which the app does not ask | insights, scene |
| `borderline.cptsd.negative_self_concept` | Tiferet | 9 Resh | ITQ, which the app does not ask | insights, scene |
| `borderline.cptsd.disturbed_relationships` | Tiferet | 9 Resh | ITQ, which the app does not ask | insights |
| `borderline.bollas.turbulence_as_primary_object` | Tiferet | 9 Resh | 2 answers (bollas block) | insights, scene, write-up |
| `borderline.bollas.borderline_objects` | Tiferet | 9 Resh | 2 answers (bollas block) | write-up |
| `borderline.bollas.widening_gyre` | Tiferet | 9 Resh | 2 answers (bollas block) | insights, scene, write-up |
| `borderline.bollas.merger_through_affliction` | Tiferet | 9 Resh | 2 answers (bollas block) | insights, scene, write-up |
| `borderline.bollas.fullness_and_emptiness` | Tiferet | 9 Resh | 2 answers (bollas block) | insights, scene, write-up |
| `borderline.bollas.screen_objects_and_the_contractual_false_self` | Tiferet | 9 Resh | 2 answers (bollas block) | insights, scene, write-up |
| `borderline.bollas.vertiginous_self` | Tiferet | 9 Resh | 2 answers (bollas block) | insights, scene, write-up |
| `borderline.bollas.catastrophe_affinity` | Tiferet | 9 Resh | 2 answers (bollas block) | insights, scene, write-up |
| `borderline.bollas.retreat_and_return` | Tiferet | 9 Resh | 2 answers (bollas block) | insights, scene, write-up |
| `borderline.features.1` | Tiferet | 9 Resh | PAI-BOR item 1 (answer row, 0-3), reversed where keyed, rescaled to 0-1; without PAI-BOR, the mean of its mapped DSM / Bollas answers (params.json mapped_from_free_items) | insights, scene |
| `borderline.features.2` | Tiferet | 9 Resh | PAI-BOR item 2 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights, scene |
| `borderline.features.3` | Tiferet | 9 Resh | PAI-BOR item 3 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.4` | Tiferet | 9 Resh | PAI-BOR item 4 (answer row, 0-3), reversed where keyed, rescaled to 0-1; without PAI-BOR, the mean of its mapped DSM / Bollas answers (params.json mapped_from_free_items) | insights, scene |
| `borderline.features.5` | Tiferet | 9 Resh | PAI-BOR item 5 (answer row, 0-3), reversed where keyed, rescaled to 0-1; without PAI-BOR, the mean of its mapped DSM / Bollas answers (params.json mapped_from_free_items) | insights, scene |
| `borderline.features.6` | Tiferet | 9 Resh | PAI-BOR item 6 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.7` | Tiferet | 9 Resh | PAI-BOR item 7 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights, scene |
| `borderline.features.8` | Tiferet | 9 Resh | PAI-BOR item 8 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights, scene |
| `borderline.features.9` | Tiferet | 9 Resh | PAI-BOR item 9 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.10` | Tiferet | 9 Resh | PAI-BOR item 10 (answer row, 0-3), reversed where keyed, rescaled to 0-1; without PAI-BOR, the mean of its mapped DSM / Bollas answers (params.json mapped_from_free_items) | insights, scene |
| `borderline.features.11` | Tiferet | 9 Resh | PAI-BOR item 11 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.12` | Tiferet | 9 Resh | PAI-BOR item 12 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights, scene |
| `borderline.features.13` | Tiferet | 9 Resh | PAI-BOR item 13 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.14` | Tiferet | 9 Resh | PAI-BOR item 14 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.15` | Tiferet | 9 Resh | PAI-BOR item 15 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights, scene |
| `borderline.features.16` | Tiferet | 9 Resh | PAI-BOR item 16 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.17` | Tiferet | 9 Resh | PAI-BOR item 17 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.18` | Tiferet | 9 Resh | PAI-BOR item 18 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights, scene |
| `borderline.features.19` | Tiferet | 9 Resh | PAI-BOR item 19 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.20` | Tiferet | 9 Resh | PAI-BOR item 20 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.21` | Tiferet | 9 Resh | PAI-BOR item 21 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.22` | Tiferet | 9 Resh | PAI-BOR item 22 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.23` | Tiferet | 9 Resh | PAI-BOR item 23 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.features.24` | Tiferet | 9 Resh | PAI-BOR item 24 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | insights |
| `borderline.states.anxiety` | Tiferet | 9 Resh | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | insights, scene, write-up |
| `borderline.states.narcissistic` | Tiferet | 9 Resh | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | insights, scene, write-up |
| `borderline.states.ptsd` | Tiferet | 9 Resh | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | insights, scene, write-up |
| `borderline.states.cptsd` | Tiferet | 9 Resh | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | insights, write-up |
| `borderline.states.depressive` | Tiferet | 9 Resh | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | insights, scene, write-up |
| `borderline.states.dissociative` | Tiferet | 9 Resh | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | insights, scene, write-up |
| `borderline.flags.self_harm_positive` | Tiferet | 9 Resh | dcs.5a, dcs.5b: either at 1 (Rarely) or above | gather, insights, write-up |
| `soir.behavior` | Netzach | 21 Tzadi | 3 answers (items 1-3) | Da'at, insights, letters, prototype, scene, write-up |
| `soir.attitude` | Netzach | 21 Tzadi | 3 answers (items 4-6) | Da'at, insights, prototype, scene, write-up |
| `soir.desire` | Netzach | 21 Tzadi | 3 answers (items 7-9) | Da'at, insights, letters, prototype, scene, write-up |
| `soir.global` | Netzach | 21 Tzadi | mean of the 9 answers = mean of the three facets | scene, write-up |
| `soir.desire_behavior_gap` | Netzach | 21 Tzadi | soir.behavior - soir.desire | scene |
| `soir.norm.sex` | Netzach | 21 Tzadi | the birth date and the sex the take points to (T8; `soir.norm.*` below the same) | insights |
| `soir.norm.group` | Netzach | 21 Tzadi | the age at the take and the norm table's age groups | insights |
| `soir.norm.age_outside_table` | Netzach | 21 Tzadi | the age at the take and the norm table's age groups | insights |
| `soir.norm.refused` | Netzach | 21 Tzadi | why no position was made (the birth date after the take) | insights |
| `soir.norm.z.behavior` | Netzach | 21 Tzadi | soir.behavior against the norm row (modules/soir/norms.json) | insights |
| `soir.norm.z.attitude` | Netzach | 21 Tzadi | soir.attitude against the norm row (modules/soir/norms.json) | insights |
| `soir.norm.z.desire` | Netzach | 21 Tzadi | soir.desire against the norm row (modules/soir/norms.json) | insights |
| `soir.norm.mean.behavior` | Netzach | 21 Tzadi | the published mean of the norm row (modules/soir/norms.json) for the birth date and sex the take points to | insights |
| `soir.norm.mean.attitude` | Netzach | 21 Tzadi | the published mean of the norm row (modules/soir/norms.json) for the birth date and sex the take points to | insights |
| `soir.norm.mean.desire` | Netzach | 21 Tzadi | the published mean of the norm row (modules/soir/norms.json) for the birth date and sex the take points to | insights |
| `journal.entries_count` | Hod | 22 Qof | the number of the journal's entries (T11, 2026-12-13; added by hand) | Da'at, insights, prototype |
| `journal.words` | Hod | 22 Qof | own words over the entries, quoted paragraphs left out (T11, 2026-12-13; added by hand) | Da'at, insights, prototype |
| `journal.span_days` | Hod | 22 Qof | (epoch of the last entry - epoch of the first) / 86400, rounded to 2 places (modules/intake/readings.py); in a take stored before its entries, from journal.first and journal.last; not whole days + 1 as intake.span_days | Da'at, insights, prototype, write-up |
| `intake.span_days` | Hod | 22 Qof | intake.last_day - intake.first_day + 1 | insights |
| `anima_animus.input.sex_now` | Yesod | 10 Tav | the sex now answer as its answer row holds it (X21, 2026-12-20; added by hand) | clarity map, forms, symbol dimensions |
| `anima_animus.input.orientation` | Yesod | 10 Tav | the orientation answer as its answer row holds it (X21, 2026-12-20; added by hand) | clarity map, forms, symbol dimensions |
| `anima_animus.input.presentation` | Yesod | 10 Tav | the own presentation answer as its answer row holds it (X21, 2026-12-20; added by hand) | clarity map, forms, symbol dimensions |
| `anima_animus.input.partner_presentation` | Yesod | 10 Tav | the preferred partner presentation answer as its answer row holds it (X21, 2026-12-20; added by hand) | clarity map, forms, symbol dimensions |
| `anima_animus.figure.step.1` | Yesod | 10 Tav | routing rule 1 applied to stored answers | scene |
| `anima_animus.figure.step.2` | Yesod | 10 Tav | routing rule 2 applied to stored answers | scene |
| `anima_animus.figure.step.3` | Yesod | 10 Tav | routing rule 3 applied to stored answers | scene |
| `anima_animus.figure.step.4` | Yesod | 10 Tav | routing rule 4 applied to stored answers | scene |
| `anima_animus.figure.step.5` | Yesod | 10 Tav | routing rule 5 applied to stored answers | scene |
| `anima_animus.figure.step.6` | Yesod | 10 Tav | routing rule 6 applied to stored answers | scene |
| `anima_animus.figure.operative` | Yesod | 10 Tav | figure.step.1-6: the first step that answers | insights, letters, prototype, scene, write-up |
| `anima_animus.figure.basis` | Yesod | 10 Tav | figure.step.1-6: which step answered first | insights, scene, write-up |
| `anima_animus.figure.divergent` | Yesod | 10 Tav | figure.step.1-6 against figure.operative | insights, letters, prototype, scene, write-up |
| `anima_animus.figure.divergent_steps` | Yesod | 10 Tav | figure.step.1-6 against figure.operative | insights, scene |
| `anima_animus.anima.stage.1` | Yesod | 10 Tav | 3 answers of stage 1, divided by the sum over the 4 stages | Da'at, insights, letters, scene |
| `anima_animus.anima.stage.2` | Yesod | 10 Tav | 3 answers of stage 2, divided by the sum over the 4 stages | Da'at, insights, letters, scene |
| `anima_animus.anima.stage.3` | Yesod | 10 Tav | 3 answers of stage 3, divided by the sum over the 4 stages | Da'at, insights, letters, scene |
| `anima_animus.anima.stage.4` | Yesod | 10 Tav | 3 answers of stage 4, divided by the sum over the 4 stages | Da'at, insights, letters, scene |
| `anima_animus.anima.face` | Yesod | 10 Tav | the sign of anima_animus.anima.face_score | insights, letters, prototype, scene, write-up |
| `anima_animus.animus.stage.1` | Yesod | 10 Tav | 3 answers of stage 1, divided by the sum over the 4 stages | Da'at, insights, letters, scene |
| `anima_animus.animus.stage.2` | Yesod | 10 Tav | 3 answers of stage 2, divided by the sum over the 4 stages | Da'at, insights, letters, scene |
| `anima_animus.animus.stage.3` | Yesod | 10 Tav | 3 answers of stage 3, divided by the sum over the 4 stages | Da'at, insights, letters, scene |
| `anima_animus.animus.stage.4` | Yesod | 10 Tav | 3 answers of stage 4, divided by the sum over the 4 stages | Da'at, insights, letters, scene |
| `anima_animus.animus.face` | Yesod | 10 Tav | the sign of anima_animus.animus.face_score | insights, letters, scene, write-up |
| `anima_animus.polarity.self` | Yesod | 10 Tav | 6 answers (TMF self form) | Da'at, insights, prototype, scene |
| `anima_animus.polarity.observer` | Yesod | 10 Tav | 6 answers per observer (observer form, answered by another person), mean over observers | Da'at, insights, prototype, scene |
| `anima_animus.polarity.gap` | Yesod | 10 Tav | polarity.self - polarity.observer | insights, letters, prototype, scene, write-up |
| `anima_animus.type.IS` | Yesod | 10 Tav | 3 answers (type_modes) | Da'at, insights, scene |
| `anima_animus.type.ES` | Yesod | 10 Tav | 3 answers (type_modes) | Da'at, insights, scene |
| `anima_animus.type.IN` | Yesod | 10 Tav | 3 answers (type_modes) | Da'at, insights, scene |
| `anima_animus.type.EN` | Yesod | 10 Tav | 3 answers (type_modes) | Da'at, insights, scene |
| `anima_animus.type.IT` | Yesod | 10 Tav | 3 answers (type_modes) | Da'at, insights, scene |
| `anima_animus.type.ET` | Yesod | 10 Tav | 3 answers (type_modes) | Da'at, insights, scene |
| `anima_animus.type.IF` | Yesod | 10 Tav | 3 answers (type_modes) | Da'at, insights, scene |
| `anima_animus.type.EF` | Yesod | 10 Tav | 3 answers (type_modes) | Da'at, insights, scene |
| `anima_animus.type.dominant` | Yesod | 10 Tav | the eight type.* mode scores, ranked | insights, prototype, scene, write-up |
| `anima_animus.type.auxiliary` | Yesod | 10 Tav | the eight type.* mode scores, ranked | prototype, write-up |
| `anima_animus.type.inferior` | Yesod | 10 Tav | the eight type.* mode scores, ranked | insights, prototype, scene, write-up |
| `aacs.continuum` | Yesod | 10 Tav | mean of the six 0-10 answers / 10 (at least 5 answered) | insights |
| `consistency.count` | Da'at | 4 Bet | the length of consistency.divergences | write-up |
| `consistency.unexplained` | Da'at | 4 Bet | consistency.divergences without an explanation | write-up |
| `consistency.score.total` | Da'at | 4 Bet | consistency.comparisons: 1 - weighted mean magnitude | Da'at, prototype |
| `consistency.score.qcae` | Da'at | 4 Bet | consistency.comparisons that qcae took part in | Da'at |
| `consistency.score.raadsr` | Da'at | 4 Bet | consistency.comparisons that raadsr took part in | Da'at |
| `consistency.score.soir` | Da'at | 4 Bet | consistency.comparisons that soir took part in | Da'at |
| `consistency.score.pasq` | Da'at | 4 Bet | consistency.comparisons that pasq took part in | Da'at |
| `consistency.score.anima_animus` | Da'at | 4 Bet | consistency.comparisons that anima_animus took part in | Da'at |
| `consistency.score.jyotish` | Da'at | 4 Bet | consistency.comparisons that jyotish took part in | Da'at |
| `consistency.score.aacs` | Da'at | 4 Bet | consistency.comparisons that aacs took part in | Da'at |
| `consistency.score.paibor` | Da'at | 4 Bet | consistency.comparisons that paibor took part in | Da'at |

Tables in this document were generated from the audit's table by
`/tmp/claude-0/s/459751242621/scratchpad/reduce/essence_tables.py`.

---

## Build plan

This is what a builder follows. Nothing in it waits for an answer from the owner except where it says
so; those parts are listed at the end. Machine copy:
`/tmp/claude-0/s/459751242621/scratchpad/reduce/plan.json`; group rows:
`/tmp/claude-0/s/459751242621/scratchpad/reduce/groups.json`.

### The mechanism, in exact terms

**Files.**

- `modules/descent/passage.py` (new): the `Essence` object (section 3.1); `open_take(module, take,
  block, as_of)` → the take's values: its stored keys, then every reading `work_out` returns for a key
  the take does not hold, then the removed keys dropped, then (Jyotish) the dated readings re-read for
  `as_of` unless `as_of` is the take's reference date; `open_snapshot(snapshot, as_of, modules=None)` →
  a snapshot-shaped document `{"modules": {m: {"observation", "values", "key_meta", "history",
  "extra"}}}` with every take opened, for M2 and for `query.py`; `resolve_pointer(store_view, pointer)` →
  the first stored answer at the end of a pointer chain.
- `modules/<m>/readings.py` (new) for `qcae`, `raadsr`, `soir`, `aacs`, `pas`, `anima_animus`,
  `borderline`, `consistency`, `jyotish`, `babylonian`, and `modules/intake/readings.py` for `journal`
  and `intake`. Each has `HOME`, `VERSION`, `READINGS` and `work_out(essence, as_of=None) -> dict`, with
  the bodies of section 3.1. Shares and one-sphere polar lines go into the same files after step 0b.
- `modules/descent/gather.py`: `as_of_view` calls `passage.open_take` for the main take and for every
  earlier take it keeps, keeps each take's own `extra`, and picks the current take among observations of
  role `take` only. The `asof_mod.READERS` loop at its end goes; its work is inside
  `jyotish.readings.work_out`.
- `modules/visualizer/resolver/resolve.py`: `gather()` and `resolve()` pass the view `daat_phase()`
  opened into `descend()` (one opening per descent).
- `server/examrunner/pipeline.py`: each `score_*` stores answers, essence, bookkeeping and pointers;
  answer sets through the `responses` path; `score_borderline` is given `passage.open_snapshot(snapshot,
  at, ["jyotish", "pas", "qcae", "raadsr", "borderline"])` (no `babylonian`: it sits at Hod, below
  Tiferet, since tree-council-4, C4-10); `birth_subject` returns the
  observation id; the guards of section 9; `store_consistency` stores the session record, and the
  combined consistency is no longer stored.
  **As built (2026-12-13, decided by delegation, X15 of `docs/OPEN-ITEMS.md`).** The combined take stays
  stored, holding only Da'at's comparisons, disagreement records and ask-once record, and Da'at's session
  records do not go to the gather, until the owner answers Q4 (whether those meeting values are kept or
  worked out).
- `server/examrunner/app.py` and `runner.py`: the finish, `explain` and `follow_ups` read Da'at's session
  records from the profile; `runner.earlier_answers` and its use go.
- `modules/profile/uprofile/export.py` and `ingest.py`: answers, answer sets and `extra` on every take,
  history included, both ways.
- `modules/profile/uprofile/query.py`: worked-out keys through `passage.open_snapshot`.
- `ui/prototype/build_data.py` and `js/app.js`: data from the gather and the `readings` block.

**Function convention.** `work_out` reads only its `Essence` and `as_of`. It returns `{key: value}` for
every reading its essence allows and leaves out a reading whose inputs are missing, as the scorer does
today. It never raises for missing answers. It returns values rounded as the scorer stores them today.

**Registry sections** (`modules/profile/uprofile/registry/axes.json`): `axes[].held` on every entry
(`stored`, `passage`, `removed`; `pooled` only on ratification); `consistency.score.paibor` named; the
pointer bookkeeping entries of `jyotish` and `babylonian`; a new list `passages` (section 4.2); a new
generated file `registry/items.json` with item rows, pointer rows and observer rows (section 4.3).

**What the gather does.** Exactly what it does today (AS-OF, GATES, ROUTE, MEASURE, NO EXTRA, BOTH
CHARTS, LETTERS, REFUSE), on a view whose takes were opened by `passage.open_take`. It raises the
self-harm flag through closed gates as today. It pools nothing unless the owner ratifies choice 1 and
confirms choice 5a; then it gains POOL (section 8, "How B works", item 5).

**What Tiferet reads.** At M2, the document `passage.open_snapshot` builds for Chokhmah, Binah, Chesed,
Gevurah and Tiferet at the finish date; `feeds.py` reads each feed's home key from it; `feeds.computed()`
only for a signal with a feed that is not on (built, X24). The coordinate stores the feed takes' observation ids and the
reading versions it used (not built now: it rides with Q4, X25 of `docs/OPEN-ITEMS.md`).

**What Da'at reads.** The consistency check: the session's answers in memory during the finish, as now;
it stores the session record. The fidelity metric: the opened view of every module, as now, with
`consistency.score.*` worked out from the session records by `consistency.readings.work_out`.

**How old takes are read.** Stored readings as stored, filled where missing; removed keys dropped; the
six dated Jyotish readings re-read for any date other than the take's reference date; RAADS-R's answers
read from `extra.items` when the take has no answer rows (a new take has no `extra.items`, X21); PAS entering the replay as its stored block; an old combined consistency take
entering the combination as one record. Nothing old is rewritten.

### The groundwork (no output changes)

- **Step 0a.** `passage.py` and every `readings.py`, wrapping today's code, versioned; `as_of_view`
  calling `open_take`, keeping each take's `extra`, choosing the current take by role; one opening per
  descent; the registry's `held`, `passages` and generated `items.json`, `consistency.score.paibor` named;
  the chart takes' pointer to the birth observation; Da'at's session records in the profile and the
  runner's copy no longer read (C20); answers, answer sets and `extra` in the export and the ingest; the
  query tool; the before-and-after harness of section 10, with the old build's outputs recorded. At the
  end of 0a every `work_out` still runs only to fill keys old takes lack, so outputs must not move.
  **As built (2026-12-13, decided by delegation, X12 of `docs/OPEN-ITEMS.md`).** For a session finished
  before steps 0a and 0b, `runner.earlier_answers` and the runner's copy of the check are still read:
  section 6 keeps old data as written, and those answers exist nowhere else. Sessions finished from
  step 0b on are read from the profile only, and an explanation no longer writes the runner's copy.
- **Step 0b.** Every observation stores its answers: PAS (146) and its supplements on answer sets,
  Anima / Animus (62) with observers on answer sets, Borderline (64, PAI-BOR's 24 as given), RAADS-R's 80
  as answer rows, perspective under arousal on an answer set when QCAE was not taken; filled answers as
  pointers; the guards of section 9 changed. For a while new takes store both answers and readings, so
  each group can be proven before its readings stop being stored.

### The groups, in order

One group at a time. In each: prove its readings equal the stored values (section 10, checks 1 to 6);
then the scorer stops writing them; the registry marks them `passage` or `removed`; readers that
computed them read the gathered value. The rows of each group are in `groups.json` (keys to remove; keys
to work out with their readers) and in Appendix A.

| Order | Group | Modules | Removed | Worked out | Distinct readers | Needs |
| --- | --- | --- | ---: | ---: | ---: | --- |
| 1 | Da'at and Hod | `consistency`, `journal`, `intake` | 21 (8; 13 more since T11) | 15 (13; 2 more since T11) | 15 | 0a |
| 2 | The chart engines | `jyotish`, `babylonian` | 0 | 23 (24; `babylonian.omens` held stored since X13) | 90 | 0a (the birth pointer) |
| 3 | Questionnaire sums | `qcae`, `raadsr`, `soir`, `aacs` | 3 | 25 (32 since T8) | 95 | 0a; 0b for RAADS-R answer rows and the perspective-under-arousal sets |
| 4 | Anima / Animus | `anima_animus` | 13 | 34 | 62 | 0b |
| 5 | PAS | `pas` | 16 | 21 | 72 | 0b; the replay of section 5, rule 6 |
| 6 | Borderline (Tiferet), on its own | `borderline` | 31 | 55 | 67 | 0b; groups 3 and 5 (its feeds); M2's document |
| 7 | The polar lines | each home module | | 6 one-sphere lines; 40 shares | | 0b; the shares only on ratification of choice 1 (ratified by T1, 2026-12-13; built 2026-12-20, "Group 7, as built") |
| 8 | The pooling | the gather | | 15 positions | | the owner's choices 1 and 5a (T1 and T5, decided by delegation; built 2026-12-26, "Group 8, as built") |

*Note, 2026-12-13 (tree-council-4).* The groups are by module. Since the Babylonian reading moved to
Hod, group 1 ("Da'at and Hod") no longer holds all of Hod, and group 2 ("The chart engines") spans
Chokhmah (`jyotish`) and Hod (`babylonian`). Only the names are affected; the rows and counts stay.

*Note, 2026-12-20 (group 5b and M2).* Two follow-up steps came after group 6, each with its own entry in the changelog. Group 5b
takes PAS's 19 kept readings out of the take (X22 (ii) of `docs/OPEN-ITEMS.md`; "Group 5b, as built" below). M2, the document Tiferet
takes in at a finish, is built (X24; section 2.2, "As built"). The coordinate's record of what it read is not built now: it rides with
Q4 (X25). The table's counts do not change.

The keys each group removes (from `groups.json`):

- **Group 1 (8):** `journal.mean_words`, `journal.first_local`, `journal.last_local`,
  `consistency.severity`, `consistency.compared` (the trace on `check.run` keeps reading it from the
  in-memory result), `intake.reactions`, `intake.subject`, `intake.subject_share`. Since T11 of
  `docs/OPEN-ITEMS.md` (2026-12-13), also the 13 journal counts nothing reads (21 in all):
  `journal.quoted_words`, `median_words`, `max_words`, `first`, `last`, `active_days`, `max_gap_days`, `titled`,
  `time_inferred`, `with_quotes`, `by_year`, `sources`, `conversations`. `journal.first` and `last` are still
  read, in a journal take stored before its entries were kept, to make `journal.span_days` (section 4.1). The
  readers column of the table above was counted before T11.
- **Group 2:** none.
- **Group 3 (3):** `qcae.total` (the store's tests move to a stored key), `soir.norm.z.global`,
  `soir.norm.mean.global`.
- **Group 4 (13):** `anima_animus.input.sex_at_birth`, `anima_animus.input.gender_identity`,
  `anima_animus.anima.stage_mean.1`–`4`, `anima_animus.animus.stage_mean.1`–`4`,
  `anima_animus.anima.face_score`, `anima_animus.animus.face_score`,
  `anima_animus.polarity.observer_scores`.
- **Group 5 (16):** `pas.ei.first_pole_share`, `pas.rf.first_pole_share`, `pas.au.first_pole_share`,
  `pas.hl.first_pole_share`; `pas.ei.compensation_scaled`, `pas.rf.compensation_scaled`,
  `pas.au.compensation_scaled`; `pas.ei.modification_score`, `pas.rf.modification_score`,
  `pas.au.modification_score`; `pas.ei.awareness`, `pas.rf.awareness`, `pas.au.awareness`;
  `pas.ei.defended_tension`, `pas.rf.defended_tension`, `pas.au.defended_tension`.
- **Group 6 (31):** `borderline.ampd.identity`, `self_direction`, `empathy`, `intimacy`,
  `disinhibition`; `borderline.icd11.severity`; `borderline.icd11.pattern.1`–`9`, `.count`, `.score`;
  `borderline.cptsd.ptsd`, `borderline.cptsd.impairment`; `borderline.bollas.total`;
  `borderline.paibor.total`, `affective_instability`, `identity_problems`, `negative_relationships`,
  `self_harm`; `borderline.pid5bf.detachment`, `psychoticism`; `borderline.msi_bpd.count`, `criteria`;
  `borderline.itq.ptsd_met`, `cptsd_met`. The exam definitions name `borderline.icd11.pattern.4` and
  `.9` as the `profile_key` of `icd11bp.1`–`4`; `items.json` files those answers under their own items.

Group 1 is small and sets the pattern; it carries Da'at's session records (C20).

*Group 1, as built (2026-12-13).* A new take of `consistency`, `journal` or `intake` stores no `passage` and no
`removed` key (`descent/passage.py` `stored_part`, which reads both sets from the registry and drops a reading
only when the home function gives it back equal), and the opening drops these modules' `removed` keys from every
take (`DROP_REMOVED`). Da'at: the combined take is still stored, with only `consistency.comparisons`,
`divergences` and `asked_once`; its counts and scores are worked out from it on opening. It is not dropped as
the line "the combined consistency is no longer stored" above says, for two reasons: the owner's question Q4
keeps Da'at's comparisons and disagreement records stored meanwhile, and without the combined take the
export's and the gather's consistency block and its earlier takes would change, which section 10 does not
list. So the session records do not yet reach the gather (they stay out of the snapshot); the combined take
the finish writes from them, in the same transaction, is what the opening reads. Decided by delegation on 2026-12-13 (X15 of `docs/OPEN-ITEMS.md`): so it stays until the owner answers Q4. Hod: the journal keeps its
entries (T11, section 1.5); the chat intake's span is worked out. Journal and chat intake takes record the
version of `modules/intake/readings.py` they were made under (`readings_version`, TC3-18), as the exam runner's
takes do. T11 is applied only in part, and these two departures were put to the owner: the chat messages are not
filed as entries (the manifest the store reads carries no messages, so the 5 chat counts stay stored); and a
journal stats document without its entries (`intake stats --journal` without `--entries`, the command's default)
still stores the three counts that are read, `journal.entries_count`, `words` and `span_days`, as the only
source of them. Both were decided by delegation on 2026-12-13 (X16 of `docs/OPEN-ITEMS.md`): the chat counts stay
its stored answers until an export exists that carries the messages; `--entries` becomes the default for a
journal document meant for the profile, in a later build step. The comparison passes with the group's allowed differences in `tools/compare/allowed.json`
(marked "group 1"); its scenario `journal_and_chat` ingests a journal and a chat manifest on both builds, and its
`kept` outputs list any reading a new take still stores because its function does not give it back equal
(`passage.disagreements`). One of those entries was not on section 10's list and was put to the owner: an earlier
combined consistency take's counts and scores leave its values in the export and move nowhere, because the
`readings` block lists the current gather's readings only (section 9); they are worked out again, equal, when
the export is read back. Section 10's list names it since 2026-12-13 (decided by delegation, X14 of `docs/OPEN-ITEMS.md`).

*Group 2, as built (2026-12-13).* A new chart take records `readings_version` and stores the sky's first readings and
its bookkeeping, and no `passage` key its function gives back equal (`passage.stored_part`, called by the profile
store's chart ingest; `DROP_REMOVED` gains `jyotish` and `babylonian`, which hold no removed key). The ingest follows
the take's pointer to the birth observation in the store, so the frame angles and `babylonian.frame.lat` are tested as
the opening will make them. Worked out on opening and no longer stored: the Jyotish signs, nakshatra, Ketu, frame
angles, Sade Sati cycles and the six dated readings (`jyotish.mahadasha`, `antardasha`, `pratyantardasha`,
`sade_sati_phase`, `dhaiya`, `pratyantardasha_window`); the Babylonian signs, eclipse picks, calendar day flag,
waxing and frame. `babylonian.omens` is held stored (X13). A chart take that points to the birth observation keeps no
copy of the birth input in its side block (the engines' `BIRTH_INPUT`: Jyotish `birth_local`, `birth_utc`, `lat`,
`lon`; Babylonian `birth`); a take without the pointer keeps the copy, and the readings fall back to it (X18 of
`docs/OPEN-ITEMS.md`, decided by delegation). `babylonian.frame.lat` is read at each opening from Keter's latitude
through the pointer; tree-council-4 lists that delivery to Hod as off the paths until decision 4 is applied (TC4-9, as
corrected by C4-6), and decision 4 is decided by delegation (T9 of `docs/OPEN-ITEMS.md`, to apply: Bet 4 then Ayin
20). The two departures that waited for the owner are decided by delegation (X17 and X18, in line with statement 20,
item 2, and the precedent of X14). X17: an earlier chart take's readings, and a Jyotish take's six dated readings for
its own date, leave the export's values and move nowhere, because the `readings` block lists the current gather's
readings only (section 9); they are worked out again, equal, when the export is read back. The `passages` rows no
longer carry `kept_stored`, and the comparison's `e2e` scenario shows the take's own-date value of
`jyotish.pratyantardasha` ("Jupiter", on 2026-12-01) leaving the export while the `readings` block gives "Saturn" (on
2026-12-13). The Borderline feeds read the store's snapshot at a finish until M2 (built after group 6, X24, see section 2.2): `passage.as_scored` gave a
feed module whose new takes store no reading its readings as its scorer made them, for the take's own date. Today the
Jyotish feeds are recorded only and their values are not stored, so the Borderline record cannot move either way; the
call matters once a later group's feed modules lose their stored readings. Two tests cover it
(`GroupTwoStoresTheEssence.test_the_feeds_see_the_running_periods_as_scored` for the function; the server test
`test_the_borderline_scorer_is_given_the_take_dated_readings`, which fails if the pipeline's call is removed). Readers moved: the sky map's rule
51 (the Babylonian Moon's waxing) and the familiar's Babylonian unit, which takes its sign from the gathered
`babylonian.moon_sign` or `sun_sign` (the longitude only when the gather has none). With the group's allowed
differences in `tools/compare/allowed.json` (marked "group 2"; the entries that cite X17 and X18 are the "removed"
ones) and two new scenarios, `babylonian_place` (date and place, no time) and `birth_entered_again` (birth data
entered three times), the comparison passes with no difference outside them.

*Group 3, as built (2026-12-19).* A new QCAE, RAADS-R, SOI-R or AACS take, scored by the exam runner, stores its
answers, its bookkeeping, its pointers and `readings_version`, and no reading its function works out equal from them
(`Pipeline.essence_only`, which calls `passage.stored_part` after `_finish` has recorded the version; `DROP_REMOVED` gains
the four modules). A QCAE take keeps no value, a RAADS-R take none, an AACS take none; `qcae.total`, `soir.norm.z.global`
and `soir.norm.mean.global` are removed (held "removed"; dropped when any take of these modules is opened). The SOI-R
norm position follows T8 of `docs/OPEN-ITEMS.md` (decided by delegation, choice 8): the take's observation records
`about_you_from`, the observation each of the birth date and the answers the norm row's sex is read from was given in
(`about_you_pointer`, the same pointer the answer rows use; none when "About you" was not yet answered), and
`soir.readings.work_out` works out `soir.norm.sex`, `group`, `age_outside_table`, `refused`, `z.behavior`, `z.attitude`,
`z.desire` and `mean.*` from SOI-R's answers, those answers and the published table. `passage.take_answers` follows the
pointers (`FACTS_FROM`) and gives them to the function as the answers of the instrument "About you". A take stored
before keeps the norm keys it stored; a take whose pointers cannot be followed keeps them stored (`stored_part` leaves
out only what comes back equal). Two second copies of an answer were left on a new take by this group, because no
resolution allowed dropping them: RAADS-R's `extra.items` and QCAE's `extra.ptarousal_responses` where the take carried
the group over from an earlier observation. X21 (2026-12-20, decided by delegation under statement 28) allows it and they
are no longer written on a new take (the paragraph "Second copies, part one" below). The QCAE and AACS answers, SOI-R's
codes and a take's own perspective-under-arousal rows stay in the side block, which the store files as answer rows,
because nothing else holds them. `passage.as_scored` now also gives the Borderline scorer at a finish the QCAE and RAADS-R readings as their
scorers made them (the feeds read the raw snapshot until M2, built after group 6), and the server test
`test_the_borderline_scorer_is_given_the_feed_readings_as_scored` fails if the pipeline's call is removed. The readers
of these values (the insights engine, the resolver and the maps) read the gather, which opens each take, so none computes
a value itself; `borderline/feeds.py` `computed()` was the fallback for an old take read raw at a finish, which M2 replaced (narrowed: "Group 5b, as built"), and is still used for a fixed
or switched-off feed. The comparison passes with group 3's allowed differences in `tools/compare/allowed.json` (marked
"group 3"; the X19 entries are the "removed" ones under the export's history values).

*Group 4, as built (2026-12-20).* A new Anima / Animus take stores its answers (the self form, the type modes and the
routing answers, those "About you" holds as pointers), its bookkeeping and `readings_version`, and no reading its
function works out equal from them (`Pipeline.essence_only`; `DROP_REMOVED` gains `anima_animus`). Of the registry's 51
Anima / Animus keys, 34 are worked out (the six figure steps and the figure's four values, both figures' four stages and
face, the three polarity values, the eight type scores and three ranks), 13 are removed and no longer stored (the two
routing answers `sex_at_birth` and `gender_identity`, the eight stage means, the two face scores, and
`polarity.observer_scores`), and 4 stayed stored in this group: the routing answers `sex_now`, `orientation`, `presentation` and
`partner_presentation`, which nothing worked out (since X21 they are worked out from the answer rows and a new take stores none: 38 worked out,
see "Second copies, part one" below). The Build plan's 13 and 34 are the registry's. Opened, a take gives
back every reading the scorer made, equal (34 of 34 proven: for each key the stripped sequences give equal and none
differ or are lost; the server battery's direct check also gives equal for 31 of them; `figure.step.3`,
`polarity.observer` and `polarity.gap` are not exercised by the battery's direct check, because no take of the
battery has a third routing step or an observer, so they rest on the stripped sequences, the observer-rating
sequence and the descent unit tests, `test_anima_animus_with_observers` among them). Old takes keep their stored readings and lose only the 13 removed keys when opened. Anima /
Animus feeds no Borderline signal in the code (`BORDERLINE_SOURCES` does not name it; the feeds from it were removed by
statements 16 and 17), so the Borderline scorer reads none of its values: `passage.as_scored` is not called for it, and a
server test shows the Borderline result is the same whether or not the readings are given back. The observer form is
not built (Q9 of `docs/OPEN-ITEMS.md`): nothing was built for it, and the observer keys that no take can hold yet stay as
the registry has them. Reader moved: the resolver's motion map no longer works out the polarity gap from the self and
observer readings when the gather has no gap (the module makes the gap whenever it holds both, so the line never ran);
it reads the gathered `anima_animus.polarity.gap` only; the fidelity map reads the gap too, and the prototype takes the direction from its sign. No second copy of an answer was dropped in this group; the next paragraph does it.

**Second copies, part one (2026-12-20, X21 of `docs/OPEN-ITEMS.md`, decided by delegation under statement 28, which also settles Q6).**
Only new writes change; every row already stored is kept and read as before, and nothing is deleted.
- *The exam runner's copy of Da'at's comparisons.* `exam_session.consistency` is no longer written at a finish. The
  column stays, and `_session_record` still reads it for a session finished before Da'at's session records were kept in
  the profile. A finish whose session record the profile could not keep (the store refused) still writes the runner's
  copy, because it is then the only one.
- *RAADS-R's side block.* `extra.items` (each answer again, with its points) and `extra.derived` (the items answered
  from other records, each again with its source) are left out of a new take when the answer rows give every item the
  same option and the rows hold no readable item the copy lacks (`raadsr.readings.same_answers`; the module names the
  fields in `SECOND_COPIES`, and `Pipeline._drop_copies` in `server/examrunner/pipeline.py` applies them). `derived` goes
  only with `items`, and only where each item answered from another record is a pointer row, which holds the source. A
  take where the rows do not give the same answers (an item answered through ask-once with no row of its own) keeps both
  copies. `extra.cover`, `missing` and `pending_part_b` stay: the cover answers have no row (`stored: false` in the
  registry's item list), and the other two are lists no reading function makes (see the last bullet). In the cover,
  `gender` and `age` (with `gender_from` and `age_from`) are values worked out from other answers (the gender mapped to
  the cover's answer words, the age counted at the take's date), not copies of an answer; the pointer rows beside them
  hold the sources. They stay until a reading function makes them, which is a later step.
- *QCAE's side block.* `extra.ptarousal_responses` is left out of a take that carried the six answers over from an
  earlier observation, when the opening reads the same six through `carried_over` (`SECOND_COPIES` in
  `qcae.readings`). A take that answered them itself keeps them: they are its only home, filed as answer rows.
- *Anima / Animus.* The four routing answers keep the answer rows (a pointer where "About you" gave the answer); their
  keys are held "passage" and `anima_animus.readings.work_out` makes them from the rows, also for a take that holds no
  self form (`ANSWER_KEYS`). A take stored before holds the values and is read from them when it has no rows.
- *Every other side-block field* the finished groups write on a new take was examined and stays, with its reason:
  `missing_items` (QCAE, SOI-R, AACS) and RAADS-R's `missing` are lists of the items with no answer row, which the
  answer rows already show, and nothing reads them. They stay because they are neither a copy of an answer nor a reading
  `work_out` makes, which is this step's scope; a later step can drop them with a named allowed entry. SOI-R's `norm_source` (the norm row's table, page and
  age) is provenance that no function makes (T8 kept it as bookkeeping). `ranges`, `scale`, `continuum_definition`,
  `split_definition`, `reversed_items`, `item_order`, `proposed` and Anima / Animus `config`, `routing` and
  `item_status` are configuration copied into the take (a separate question, Q5's old-versions choice). Da'at's
  `skipped` and `sources` stay with the comparisons (Q4). The chart takes' side blocks hold the birth input only where
  the take has no pointer (X18) and engine provenance. The journal and the chat intake write no side block on a new take.
  PAS is group 5 (below) and Borderline is group 6, which this step does not touch.
The comparison passes with three allowed entries marked "dedupe 1" (`tools/compare/allowed.json`): RAADS-R's two
fields and QCAE's one leave the export's profile blocks, and an earlier Anima / Animus take's four routing answers leave
its values in the export's history (X19's reason: the readings block lists the current readings only).

*Group 5, as built (2026-12-20; the 19 kept readings left in group 5b, see below).* A new PAS take, scored by the exam runner, stores its answers (the PASQ and PASQB
answers, the Wechsler scores, and the supplements' answers on the last take of the session or on an answer set), its
bookkeeping and `readings_version`. The registry's 37 PAS keys: 16 are removed and are never stored again, on a take or
as a key observation (`first_pole_share` for four dimensions, `compensation_scaled`, `modification_score`, `awareness` and
`defended_tension` for three each); 21 are worked out (all 21 proven equal, the server battery's direct check, the stripped
sequences and the comparison). Of the 21, two stay out of the take for good: `pas.digit_symbol` and `pas.normal_level`,
which only a Wechsler take gives and no key observation can cover. The other 19 **stay stored** on a new take
(each passages row marked `kept_stored` in the registry), although the function gives them back equal. The reason is not their value. The PASQ parts and
the supplements store a reading as a key observation with its own record (confidence, instrument, date), and a later key
observation covers an earlier take's value; the export lists the covered value among the block's `superseded_values`. Leaving
the reading out of the take makes the gather's provenance for the key (its `key_meta`, its observation id) and the export's
`key_meta` and `superseded_values` differ from the old build's, and a profile that holds only supplements (an answer set and no
PAS take) lose its PAS block in the scene, the insights and the write-up. None of that is on section 10's list, so the
readings stay stored until group 5b (X22 (ii) of `docs/OPEN-ITEMS.md`). Section 5, rule 6, which says the replay rebuilds the
supplements' key metadata, does not give the gather that record: `work_out` returns values only.
What the change needed besides the drop. (1) The scorer is handed the profile's PAS block (`prior`), and that block now lacks
the readings a take no longer stores (`pas.normal_level` tells `supplement.apply` that a Wechsler take is current). The
runner makes the block again from the stored takes and answers (`passage.shown_block`, `Pipeline._pas_prior`). (2) A session is
stored with less only when the replay over the stored takes and the session's answers gives the readings the scorer made, for
the profile after the session and for each take of it as an earlier take (`passage.session_exact`, which the module's own
`session_exact` feeds). Where it does not, the session is stored as the scorer made it and the log says so
(`pipeline.not_exact`). (3) The legacy fill (`descent/legacy.py`) does not read a PAS take forward from the readings it
stores (`LEGACY_FILL = False`): it made an earlier take's signals from the stored values alone, and with two Wechsler
readings no longer stored they came out different (`pas.stress` 0.2083 against 0.2778 in the comparison's sequence). It runs
once the function has given the readings back, as before. (4) `passage.disagreements` opens each PAS take with every other
take, as the gather does, and skips an old take that holds its readings and no answers. The side block repeats no symbol the
take holds (X21, statement 28): `extra.primitive.symbols`, `extra.basic.symbols`, the Contact symbols and stability in
`extra.supplement.pasqc`, the compensation state in `extra.supplement.pasqbs` and `extra.basic_primitive_poles` where the
three poles are the three pole answers (`SIDE_BLOCK_COPIES`, `passage.drop_side_copies`; only when equal to the value the
take holds). Left in the side block, with the reasons: `supplement.pasqbs.state.*.compensation` (the reading the state was
read against, which can come from an earlier take, so an equal value in this take cannot be shown), `supplement.pasqbs.primitive_poles`
(the replay reads the poles the items were worded from), `pending_symbols` (the symbol's only home), the counts of answered
items, `proposed` and `key` (configuration copied into the take). The Borderline scorer reads PAS through `passage.as_scored`
as before (every Borderline output is identical; since M2 it reads the opened document instead). Reader not moved: the motion map's own regression figure (its stand-in, not a PAS reading) in
`visualizer/resolver/motion.py` stays (where PAS makes no regression the map builds one from the gathered levels; taking it out changes the scene's
`explain` list for a PASQ-only profile, shown by the comparison). The comparison passes with seven entries marked "group 5".
After the two verifiers' review (2026-12-20). (a) The 19 kept readings are marked in the registry, not in a list in code. (b) The scorer is
handed the profile's stored PAS block, with only the two readings a take no longer stores added from the replay: a session
the replay did not reproduce (stored in full, `pipeline.not_exact`) or an old take followed by a PASQB-only session hands the next
scorer what it was handed before group 5, and a replay that cannot run (a definition missing) leaves the stored block (log
`pipeline.prior_not_replayed`) instead of losing the session. (c) The motion map's own regression figure is not a reading of
PAS: it is a number the map makes from the gathered levels with its own formula, so there is no gathered reading to move it to.
A new registry key would be one, but a new key shows in the gather and the export and is not on section 10's list. It stays,
and is put to the owner as Q27 of `docs/OPEN-ITEMS.md`. (d) `SIDE_BLOCK_COPIES` is a second form of the mechanism beside `SECOND_COPIES`: that one
leaves out a whole side-block field equal to answer rows; this one leaves out nested fields each equal to one value the take
holds. (e) The `passage.disagreements` comparison covers the 19 kept readings (it skips only `not_made` rows), so a wrong
worked-out value for a still-stored PAS reading shows in the comparison's `kept` output.

*Group 5b, as built (2026-12-20; X22 (ii) and X24 of `docs/OPEN-ITEMS.md`).* All 21 PAS readings were proven equal first (the server battery's direct check
and the stripped sequences, per key: equal in every take, none differ, none lost; the comparison). A new PAS take stores its answers, its bookkeeping and
`readings_version`, and none of PAS's 21 readings: the 19 that group 5 kept leave with the key observations a PASQ part or a
supplement folded into the take would have given, and their key metadata. The readings are worked out when the take is opened, equal;
the comparison shows every scene, insight, write-up, explain list and `readings` block equal, and sets aside only the records X22 names
(section 10). What stays stored: a session that gives the supplements and no PAS take (the `borderline_pas` exam on its own) stores
12 of the 19 as key observations, as the scorer made them (the three Contact bands, the three compensation states, the Contact
stability, the formula and the four signals made from them: contact instability, repression, regression, stress). With no take they are
all the profile's PAS block has: the block's observation, from which the clarity reads the PAS confidence, is the latest of them. Without
them the block is lost to the scene, the insights and the write-up and the coordinate moves (the comparison's scenario
`borderline_without_dcs_after_with`, run on the first form of the change, showed it), and no other record can give the block: the
store's snapshot has a block only for a module with a take or a key observation. Their passages rows keep `kept_stored`, with that
reason; the other 7 rows (the primitives, the compensation readings and the Episodic signal) have none and are stored nowhere. Whether the 12 could leave when the profile already holds a PAS take (so that only a profile with no take stores them) was tried in the review of group 5b and does not hold: the server tests then fail, among them the one that compares the block the scorer is handed with the fold of the entries made so far (`pas.stress` shows the take's 0.3958 in place of the supplement's later 0.5833), and the readings table's PasKinds. A key observation made after a take covers the take's value, and the replay of the answer set does not reproduce that cover. So the 12 stay stored for every session that gives the supplements and no PAS take, whether or not a take exists; `test_a_supplement_after_a_wechsler_take_is_scored_against_the_take_it_follows` asserts that they are stored after a take. A session
the check does not reproduce (`pipeline.not_exact`) is still stored as the scorer made it; a take stored before keeps what it stored.
What the change needed besides the drop. (1) A new take that stores no reading cannot show the gather that it covers an older key
observation of the same key: the store's key observation from a supplements-only session, dated before the take, would show through. The
gather asks the module (`passage.dated_readings`, from the module's `work_out_dated`, which is the replay with the time of what gave
each reading) and a later reading stands over the stored key observation, as the take's stored value did; a key observation wins a tie,
as before. This also covers a key observation of an earlier take that is no longer stored. (2) The scorer is handed the PAS block as the
profile shows it: the opened block, with every key of the stored block that the opened one lacks (a removed key of an old take) and the
replay's keys and key metadata where the opened block lacks them (`Pipeline._pas_prior`). The scorer reads which keys outlive a take
(`pas.supplement._after`), so the replay's key metadata is what keeps the formula and the signals equal. The server test
`test_the_scorer_is_handed_what_it_was_handed_before_for_every_kind_of_prior_take` compares the block handed with the fold of the
entries the scorer made so far (what the stored block held before group 5), for new takes, takes stored as group 5 stored them, and old
takes that hold their readings and no answers, and fails with the earlier `_pas_prior`. (3) The exam runner words a PASQB or pasqbs
item from the primitive pole the profile holds: it now reads the pole from the profile as it is opened for the keys an exam item
reads that the registry holds `passage` (`App._exam_profile_values`, the keys read from the exam definitions), only for the homes of
those keys. (4) `essence_only` drops every worked-out reading from a take, key metadata included; `Pipeline._append_keys` stores a
take-less entry's key observations except the removed keys and the readings the registry does not mark `kept_stored`, when the session
is exact. (5) The registry digest changed: a store built before is marked for `rebuild-readings --stale` (the server test
`test_a_store_built_before_group_5b_is_brought_in_line_by_rebuild_stale`). Old takes are not rewritten.
*M2 and the narrowing of `computed()`, as built (2026-12-20; X24).* The scorer at a finish is handed the opened document (section 2.2,
"As built"). `feeds.computed()` is narrowed: it works a signal out from the feed values only when one of the signal's feeds is not on
(fixed to a stated value or off); a signal whose feeds are all on is its home key in the document (`feeds._all_on`). Tried and kept: the
comparison, which reads old stores too (check 5), passes with the narrowing, and every suite passes. Four Borderline scorer tests handed
the scorer `sample_full.json`, a raw snapshot of a take older than its keys, from which no home key could be read; they now hand it the
same sample opened (`TestBlocks.test_coordinate_renormalises_when_ampd_drops_out`, `TestFeatures.test_council_features_component_needs_paibor`,
`TestFeeds.test_switching_a_feed_changes_the_coordinate`, `TestFormula.test_council_ruling_used`), as the app hands it. The stand-alone
`borderline` command given a raw store export therefore sees fewer signals than before; the app is not affected. `passage.as_scored`
is kept and tested, and no longer called by the pipeline.

*Group 6, as built (2026-12-20).* A new Borderline take stores its answers (the 40 draft answers of `dcs`, `icd11bp` and
`bollas`, and PAI-BOR's 24 as given), its bookkeeping (`carried_over`, `unanswered`), `readings_version`, the coordinate and
the nine feed switches (`borderline.feeds.*.state`). Those ten values are the registry's ten Borderline keys held `stored`: the
coordinate and its switches are made where the spheres meet, so they stay stored until the owner answers Q4. A new take stores
no other value. The registry's 86 other Borderline keys: the 31 removed keys are never stored again (`DROP_REMOVED` gains
`borderline`, 11 to 12 modules; the opening drops them from an old take too); of the 55 worked-out keys, 44 are made and leave the
take (`borderline.dsm.1` to `9` and `count`, `features.1` to `24`, the nine `bollas.*` subscales without `total`, and
`flags.self_harm_positive`) and 11 have no producer (`ampd.negative_affectivity`, `ampd.antagonism`, `cptsd.affect_dysregulation`,
`negative_self_concept`, `disturbed_relationships`, and `states.anxiety`, `narcissistic`, `ptsd`, `cptsd`, `depressive`,
`dissociative`: nothing the app asks gives them, so they were never stored and are never exercised). The plan's 31 and 55 hold;
none of the 55 is marked `kept_stored`. The 44 are proven equal: the server battery's direct check (the PAI-BOR features by a
battery that asks `paibor`, `Battery.test_borderline_with_the_pai_bor`), the stripped sequences, the descent unit tests and the
comparison. The pipeline's Borderline step now runs `Pipeline.essence_only` like the others (it stored its take directly before),
given the profile as stored so the pointers of a carried-over group are followed. A take whose carried-over group cannot be
followed (a session finished before step 0b, whose answers only the runner holds: `from` null) keeps the readings made from that
group stored, because `stored_part` leaves out only what comes back equal; the test
`test_a_session_finished_before_step_0b_is_read_from_the_runner` shows it. A take stored before keeps every reading and removed key
it stored, and reads as before (the removed keys are not shown). Key observations: Borderline stores none (one take for each
session, no per-key record), so X22 (i) has no record to take with a removed key (no `key_meta`, no entry among the superseded
values, no provenance entry in the gather) and X22 (ii) has nothing to hold back: no allowed entry for key metadata was needed
and none was added. What this teaches group 5b: Borderline's readings left the take without any difference in the export's
`key_meta` or `superseded_values`, so the follow-up for PAS's 19 depends only on PAS's own key observations (the `readings` block
and the gather's record of them), not on anything Borderline did. Borderline read its feeds, in group 6, through `passage.as_scored` on the stored snapshot, so the feeds saw each feed module's readings
for the take's own date, equal to what they read before groups 3 to 5 (a test showed the resolved feeds, the signals, the coordinate and
the switches equal for a PAS take stored before and after group 5). M2 replaces that call (below). **M2 and the coordinate's record were left open, and are decided (2026-12-20).** Group 6 did not build M2 (the scorer was handed
`passage.as_scored` on the whole stored snapshot) and did not record what the coordinate read, and put both to the owner. Both are
decided by delegation. M2 is built (X24 of `docs/OPEN-ITEMS.md`: section 2.2, "As built", and "Group 5b, as built" below). The coordinate's
record, which is the observation ids of the feed takes it read, the versions of the reading functions and the rulings file's identity
(TC3-18, section 5), is not built now (X25): it rides with Q4. If the coordinate stays stored, the record is added then, as pointers;
if it is worked out on opening, there is nothing to record. Until then nothing is recorded and every output is identical. Meanwhile a
new take's readings are worked out under the rulings file as it stands when the take is opened (`readings._setup` follows the file),
so a change to the file's self-harm items, renames or key members changes what a new take opens to, where the scorer stored what it
made. `feeds.computed()` was not narrowed in group 6 (a trial made four Borderline scorer tests fail); with M2 built it is narrowed (see
"Group 5b, as built"). No reader computed a Borderline reading
itself: every reader groups.json lists for the 55 keys (rules, maps, templates, symbols, `norm.py`, the gather and the motion map)
reads the gathered value (`motion.py` reads it too; its stand-in is Q27, not touched). No second copy of a Borderline value was found: `extra.keys_outside_schema` is always empty (the schema admits every
registry key).
The comparison passes with 48 entries marked "group 6". Check 8, the cost, measured once after group 6 (`resolve.gather` on the profile a full battery with the PAI-BOR makes through the app, median of 15): 8.2 ms on the old build and 26.7 ms now, against the estimate of about 23 ms.

*Group 7, as built (2026-12-20; X4 and T1 of `docs/OPEN-ITEMS.md`, both decided by delegation).* The polar lines are worked out by their home
modules. Nothing a take stores changed: the scorers never made these keys, so there was nothing to stop, and `DROP_REMOVED` stays at 12 modules.
What was built: (1) the 6 one-sphere lines, as keys of their home (`anima_animus.polar.mf`, `.draw`, `.face`, `soir.polar.sex`,
`raadsr.polar.senses`, `.manner`), each the line's record as `modules/polar/score.py` gives it, less the answers behind it; (2) the 40 shares
(`pas` 15, `raadsr` 8, `borderline` 8, `anima_animus` 6, `qcae` 3), each a key `<module>.polar_share.<LINE>` of six numbers (`pull_sum`, `answered`,
`shown`, `pull_square_sum`, `toward_a`, `toward_b`). All 46 are held `passage` in the registry (230 passage keys now, 407 axes), each with a passages row
that carries `polar: {line, as}`, which is how group 8 will list the shares of a line; the channel of each is the first channel of its home's route, read
from tree.json. The home `readings.py` calls `modules/polar/home.py`, a thin library over `score.py` (`score.item_entries` is the one place an answer is read into an
item score, which `score_items` and the shares both call). A sphere that has a take and an answer of its own has them; a block that holds key observations
only (the PAS supplements given alone) has none. MF is made of the AACS answers as well as the Anima / Animus answers (5 of its 11 questions), so
the Anima / Animus essence also holds the latest AACS take's answers (`SIBLING_ANSWERS`), as of the view's date (an earlier Anima / Animus take, as of its own date). PAS makes its shares from the latest answer to
each question over its takes and supplement sets, as its readings are made. Proven: on the 313-person population the 1,496 lines equal `score.py` on the
same answers, the shares of 4,271 lines add to its position and number answered, and, where every sphere that asks on a line has a share (2,664),
to its whole record. What group 8 must know is in the CHANGELOG block "the essence change, group 7". One reader moved: Da'at's `has_data` no longer counts
the polar keys (a take with any answer has them, where no other reading could be made, which would have opened a gate and changed the clarity, the scene, the insights
and the write-up). No polar line or share reaches a person's screen. The comparison passes with 12 entries marked "group 7".

*Group 8, as built (2026-12-26; T1 and T5 of `docs/OPEN-ITEMS.md`, decided by delegation; X26 to X29, decided by delegation on 2026-12-21; the count of `shown` corrected on 2026-12-26 by X30).* The 15
positions that draw on several spheres are pooled at the Yesod gather, at every descent and at every opening, and stored by no take. What was built:
(1) `modules/descent/pool.py`: `pool(values)` adds, for each of the registry's 15 `pooled` rows, the shares of its line that reached the gather
(`home.pooled`, which calls `score.line_numbers`; no formula is written again) and returns `polar.<line>`, the line's record plus `pooled_from` (the
share keys added) and `missing_sphere` (the modules that ask on the line and sent no share; empty when none is missing). `yesod_gather` calls it after
the gates and the lower stations, so a share a closed gate withheld is not added; the key is stamped by `stamp` as any key is: namespace `polar`,
station Yesod, route Tav alone (all read from tree.json). (2) The registry: held `pooled` (15 axes, 422 in all), a `pooled` list of 15 rows with the line
and function, `registry.pooled()` that lists each line's shares, home, station and channel from the `passages` rows and tree.json, and the module `polar` at
Yesod. (3) tree.json: `ruling.namespace_stations.polar`, `ruling.pooled_namespaces`, and the POOL step and its input in `gather_contract`;
`audit.py` knows a pooled namespace (it must sit at the inlet station, whose route is empty, and needs no graph node). (4) The readings table:
`passage.readings_block` lists the 15 in the export's `readings` block; `query.opened` puts `pooled` beside `modules` in the opened view (not inside
`open_snapshot`, so no scorer is handed it); migration 4 adds `w_pooled` (one row per subject and key) and a `pooled` branch of `v_now`. (5) X27: PAS
answers given in a session with no PAS take count in a PAS share; the PAS `polar` reading no longer asks for a take. (6) T5: where a sphere that asks
on a line has no share, the position is placed if the answers that arrived meet the placement rule, and `missing_sphere` names the sphere. As first built,
`shown` was the sum of the arrived shares' `shown`; **X30 (step T7, 2026-12-26, decided by delegation) corrected that**: `shown` counts every item the person
can be shown on the line, whichever sphere asks it and whether or not it sent a share, as `score.py` counts it. A sphere that sent none shows what its items
show with no answers (`home.share` on its items); a share a closed gate withheld keeps its own `shown`, and its answers are not counted. The gather passes
the withheld shares to `pool` for that count only. Nothing reaches a person's screen: Da'at's
`has_data`, the scorers and the scene are untouched, and the comparison shows only the 15 added keys (one entry marked "group 8"). Proven on the
313-person population (a copy, as of 2026-12-26): every pooled position and number answered equals `score.py` on the same answers (4,371 lines). Before X30
the whole record was equal only where every asking sphere had a share (3,117 lines); in the other 1,254 `shown` was smaller in 1,223, which placed 351 lines
that `score.py` does not place. After X30, with every gate open, the whole record equals `score.py`'s in all 4,371 lines (0 differences). The pooled rows
kept in `w_pooled` before X30 hold the old count; the text of the 15 axes in `axes.json` was corrected, which moves the registry digest, so every store is
due for `rebuild-readings --stale` (313 of 313 on the copy). What the next step must know is in the CHANGELOG block "the essence change, group 8".

Borderline comes after groups 3 and 5 because its coordinate reads the PAS, QCAE and RAADS-R readings they stop storing. The
counts include keys nothing produces today (3 removed in group 1; 14 removed and 11 worked out in group
6).

### The before-and-after comparison that must pass

Section 10, in full: checks 1 to 6 for every group, check 8 once after group 6, with the allowed
differences listed there and nothing else. A group is done when the comparison is empty apart from them.

### Left to the owner

From the resolution's "For the owner" (corrected list):

1. Whether the Yesod gather may pool the shares (yes; or no, with A, no positions, or Malkhut). Resolved under statement 21 (T1 of `docs/OPEN-ITEMS.md`, decided by delegation, 2026-12-13): yes; built in group 8 (2026-12-26).
2. A position when a sphere's share is shut out by a closed gate (placed, marked, or not placed). Resolved under statement 21 (T5 of `docs/OPEN-ITEMS.md`, decided by delegation, 2026-12-13): placed if the answers that arrived meet the rule (half of all the items the person can be shown, X30), and marked `missing_sphere`; built in group 8 (2026-12-26); the explorer words the mark "built without X" and the print carries it, in step T7 (2026-12-26).
3. Other people in the weekly sky print (own positions only, other people by a rule you give, or the
   explorer only).
4. Decision 4, the inputs below Keter (labelled on Bet and a channel of Tiferet, or left off the paths). Resolved
   by delegation on 2026-12-13 (T9 of `docs/OPEN-ITEMS.md`, status "to apply": Bet then Samekh, Ayin and Resh; QCAE and
   RAADS-R off the paths).
5. Three readings of your words: (a) the one mixing point at Tiferet; (b) one function per reading, never
   stored; (c) whether the values made where spheres meet stay stored.
6. The named arrangements: TC3-1, TC3-5, TC3-9, TC3-21, C2, C15 (ratify or refuse each). TC3-5 was refused by
   delegation on 2026-12-13 (T11 of `docs/OPEN-ITEMS.md`): the journal entries are Hod's essence (section 1.5).
7. Each check and refusal of section 4.4, the export's copies (`readings` dropped on read-back,
   `exam_sessions` answers), old functions kept callable, and whether the comparison stays in the tests.
   The export's runner answers (`exam_sessions`) are settled by statement 28 (Q6): they leave the export in part two of X21,
   a later step.
8. The SOI-R norm position: stored at the take, a pointer worked out on Tzadi, or worked out at the
   gather. Resolved under statement 21 (T8 of `docs/OPEN-ITEMS.md`, decided by delegation, 2026-12-19): a pointer
   worked out on Tzadi; built with group 3.
9. The explorer's people: generated people with the library function and real people from their
   gather; everyone with the library function; or generated people only. Resolved under statement 21 (T7 of `docs/OPEN-ITEMS.md`, decided by delegation, 2026-12-13): real people from their own gather, generated people with the library function; built in step T7 (2026-12-26): each take of a real person in the explorer's file carries `gathered`.
10. A notice: the self-harm flag is worked out once its answers are stored, and always raised.

Also the owner's: the six doubtful keys, left untouched (`derived-keys.md`, "Where 'possible' is
doubtful"). Resolved under statement 21 (T16 of `docs/OPEN-ITEMS.md`, decided by delegation, 2026-12-13): the six are
kept stored as they are, as Keter's givens; the 118 stored values counted in section 1.1 already include them: `subject.birth.lat`, `lon` and `geonameid` (which of the place forms the person gave is the
answer is not kept); `subject.birth.tz` (a lookup whose result depends on the time-zone provider and its
version); `subject.birth.utc` and `utc_offset` (they fix the birth moment as it was read on the day). And
the 28 registry slots with no producer, which could leave the registry without changing any value.
