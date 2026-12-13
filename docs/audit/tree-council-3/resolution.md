# Resolution of the third Tree of Life council

Council of 2026-12-13 on [`docs/design/essence.md`](../../design/essence.md) ("Each sphere keeps its
essence; what is made from it is worked out at the passage"), with
[`docs/design/derived-keys.md`](../../design/derived-keys.md) behind it and section (g) of
[`docs/design/polar-axes.md`](../../design/polar-axes.md) (where the polar positions are made).

The owner asked one thing of this council: "ensure compliance with that style of kabbalah and sefirot"
(`docs/VISION.md`, twentieth statement, item 3). The owner's other words that govern the matter:

> If it is possible to reduce derivatives except upon transformation sphere to sphere, do so. we
> should maintain the original essence except where it necessitates contact with other data for
> transformations upon the descent. Adam Kadmon emanates to man and there will be corruption in the
> world, but we do not need to enable excessive corruption (nineteenth statement)

> 1) do what is best given my instructions 2) yes do this but make sure the old build is recoverable
> on other branch for testing 3) ensure compliance with that style of kabbalah and sefirot (twentieth
> statement)

The old build is recoverable: the branch `claude/pre-reduction-build` is on the remote and points at
commit `9aea7ce`.

The machine copy of the rulings is [`rulings.json`](rulings.json).

---

## 0. The tree the project follows

This section quotes the project's rulings. Nothing in it is new.

### 0.1 Tradition and arrangement

- **The Lurianic (Ari) tree.** "The tree is the Lurianic (Ari) tree. Kircher's tree, chosen first, has
  been replaced" (`docs/audit/tree-of-life.md`, "Ratified decisions" 1; `docs/audit/council/resolution.md`
  §0, decision 1; `modules/structure/tree.json` `meta.arrangement` = `"ari"`).
- **Its 22 channels** follow "Pardes 7:1, editor's figure after *Or Ne'erav* VI:2". There is "No line
  from Netzach or Hod to Malkhut" (Pardes 7:3). The two crossing diagonals, Chokhmah–Gevurah and
  Binah–Chesed, are present (`council/resolution.md` §3, table "What is sourced, and what is derived").
- **The letters.** The mothers sit on the 3 horizontals, the doubles on the 7 verticals, the simples on
  the 12 diagonals (`council/resolution.md` §3). The letter on each line is derived by rule, not read
  from a source: "kept as derived, and the `letter_derived` flag stays" (`tree-council-2/resolution.md`,
  ruling 2).
- **The doubles take the Short / Long planets:** "Bet Saturn, Gimel Jupiter, Dalet Mars, Kaf Sun, Peh
  Venus, Resh Mercury, Tav Moon" (`council/resolution.md` §0, decision 2).
- **The four worlds are pipeline stages, each a whole tree.** "Each world is a stage of the pipeline and
  a whole tree: every station has work in every world (EC 1:2 seg. 5, read)". Atzilut is the input,
  Beriah the scoring, Yetzirah the composition (Da'at, letters, relay, gather), Assiah the output.
  "'World' is a property of a processing stage, not of a module" (`tree-council-2/resolution.md`,
  ruling 3; `tree.json` `ruling.worlds`).

### 0.2 Which sefira holds which module

Ratified "as is" (`tree-council-2/resolution.md`, ruling 1; `tree.json` `meta.ratified_decisions` 4
and `ruling.namespace_stations`):

| Sefira | Holds | Namespaces |
| --- | --- | --- |
| Keter | the subject's input record | `subject.*` |
| Chokhmah | Jyotish, and the Babylonian reading beside it | `jyotish.*`, `babylonian.*` |
| Binah | PAS | `pas.*` |
| Da'at (uncounted) | the consistency check and the fidelity metric | `consistency.*`, `clarity.*` |
| Chesed | QCAE | `qcae.*` |
| Gevurah | RAADS-R | `raadsr.*` |
| Tiferet | Borderline, and the Tiferet relay | `borderline.*` |
| Netzach | SOI-R | `soir.*` |
| Hod | chat and journal intake | `intake.*`, `journal.*` |
| Yesod | Anima / Animus, AACS, and the Yesod gather | `anima_animus.*`, `aacs.*` |
| Malkhut | the scene, the write-up, the insights | `insights.*` and the scene namespaces |
| the vessels | the Universal Profile store, "one namespace per station, never merged"; not a station | |
| the letters | the symbol lexicon, on the paths | `symbol.*` |

*Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7): the Babylonian reading sits at Hod; its channel is Qof 22; its bookkeeping is Hod's; its birth data reaches Hod off the paths until decision 4 is applied.*

The placement table names Keter's occupant as the "`subject.*` input record: birth data, Wechsler
scores, answer sheets, chat and journal exports" (`council/resolution.md` §2.1). Ruling TC3-1 deals
with the words "answer sheets".

### 0.3 The paths, their letters, and the direction data moves

`tree.json` stores no direction on a path. The direction comes from the rulings: data moves **down**.
"Malkhut receives shefa only through Yesod" (Pardes 7:3, confirmed in `council/resolution.md` §1;
`tree.json` `ruling.malkhut_inlet`: Yesod, path 10, Tav). Each station's values descend a fixed route
(`council/resolution.md` §4.4; `tree.json` `ruling.routes`), from the upper end of each channel to the
lower:

| n | Letter | Joins | Use in the ruled design |
| --- | --- | --- | --- |
| 1 | Shin | Chokhmah–Binah | none |
| 2 | Alef | Chesed–Gevurah | a declared feed, QCAE to RAADS-R cross-check (horizontal, no up or down); see TC3-27 |
| 3 | Mem | Netzach–Hod | none |
| 4 | Bet | Keter–Tiferet | descent of Keter and Da'at to the relay; Da'at sits on this line |
| 5 | Gimel | Chokhmah–Chesed | none |
| 6 | Dalet | Binah–Gevurah | none |
| 7 | Kaf | Chesed–Netzach | none |
| 8 | Peh | Gevurah–Hod | none |
| 9 | Resh | Tiferet–Yesod | descent from the relay to the gather |
| 10 | Tav | Yesod–Malkhut | Malkhut's only inlet |
| 11 | He | Keter–Chokhmah | birth data to the chart engines |
| 12 | Vav | Keter–Binah | Wechsler scores to PAS |
| 13 | Zayin | Chokhmah–Gevurah | none |
| 14 | Chet | Chokhmah–Tiferet | descent of `jyotish.*`, `babylonian.*` |
| 15 | Tet | Binah–Chesed | none |
| 16 | Yod | Binah–Tiferet | descent of `pas.*` |
| 17 | Lamed | Chesed–Tiferet | descent of `qcae.*` |
| 18 | Nun | Gevurah–Tiferet | descent of `raadsr.*` |
| 19 | Samekh | Tiferet–Netzach | none since the rising SOI-R feed was removed; proposed input label (decision 4) |
| 20 | Ayin | Tiferet–Hod | none; proposed input label (decision 4) |
| 21 | Tzadi | Netzach–Yesod | descent of `soir.*` |
| 22 | Qof | Hod–Yesod | descent of `intake.*`, `journal.*` |

*Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7): the Babylonian reading sits at Hod; its channel is Qof 22; its bookkeeping is Hod's; its birth data reaches Hod off the paths until decision 4 is applied.*

- **The routes.** Keter and Da'at: Bet, then Resh. Chokhmah: Chet, then Resh. Binah: Yod, then Resh.
  Chesed: Lamed, then Resh. Gevurah: Nun, then Resh. Tiferet: Resh. Netzach: Tzadi. Hod: Qof. Yesod:
  none, "it is at the gather". Then every value takes Tav (`council/resolution.md` §4.4).
- **The relay** "forwards every upper namespace intact, never merged, beside `borderline.*`"
  (`council/resolution.md` §4.4). It does "No gate, no merge, no arithmetic"
  (`architecture-council/resolution.md` §2.3).
- **The gather** "collects the relay, Netzach, Hod, Yesod's own namespace and the active symbols. It
  applies the as-of date and the module gates: a closed vessel contributes no key. It records each key's
  route" (`council/resolution.md` §4.4). Its software contract (`tree.json` `ruling.gather_contract`)
  is marked "proposed". Its steps are AS-OF, GATES, ROUTE, MEASURE, NO EXTRA, BOTH CHARTS, LETTERS and
  REFUSE. REFUSE reads: "a namespace with no station ... is a load error".
- **Writes.** "A module writes only its own namespace, its vessel. Malkhut writes only its own record
  ... Nothing Malkhut writes is read by a station as a source" (`council/resolution.md` §4.4, "Writes").
- **The two rising feeds are removed** (SOI-R on Samekh, Anima / Animus on Resh), and "Resh keeps the
  descent from the relay to the gather" (`tree-of-life.md`, second note "Added 2026-12-12";
  seventeenth statement).
- **Inputs below Keter** (answer sheets and text exports into QCAE, RAADS-R, SOI-R, Anima / Animus and
  the intake) have no channel of their own. Recording them "via Bet, as a label only" is recommended,
  not decided (`architecture-council/resolution.md` §4.1; `tree.json` `ruling.proposals.input_routes`;
  `tree-decisions-explained.md`, decision 4, "No pick"). The decisions page adds: "Two of A's hops
  (Lamed, Nun) run upward."
- **Today's audit.** `python3 modules/structure/audit.py`, run for this resolution, prints
  "INTEGRITY: OK" and "DESIGN (ruling.design_edges, routes, namespaces, proposals): OK". 8 of the 22
  channels carry a feed (2, 10, 11, 12, 14, 16, 17, 18). 46 edges are off the paths, 19 of them in
  tracked documents.

### 0.4 How Da'at is treated

- **Uncounted.** "Ten and not nine, ten and not eleven" (SY 1:4). It sits "on the Keter-Tiferet line
  (Ari Bet)" (`council/resolution.md` §2.1).
- **Its basis.** "Da'at is the first king, through which mayin nukvin rise (EC 9:1, full text)"
  (`tree.json` `daat.ratified.basis`). The older sentence in `daat.basis`, "reads every station and
  judges how they agree", begins with "Proposed:" and predates ratification.
- **The screen.** "The masach is the consistency check at Da'at ... Clarity is the screen's output"
  (`council/resolution.md` §4.2): "how much light each vessel may show" (§4.3).
- **Measure, never values.** "Text evidence changes the *measure* of a vessel (fidelity, consistency),
  never another station's value" (`architecture-council/resolution.md` §5.6).
- **Off the paths.** Its edges are "off-tree (Da'at is not one of the 22 channels; it sits on the
  Keter-Tiferet line)" (`audit.py` output).

### 0.5 What the audit's verdict words mean

No file defines them. All three seats, and `essence.md` §0.5, read them the same way from how
`tree-of-life.md` §6 uses them. That reading is an inference, and this council adopts it:

- **complies**: the item fits the ratified tree as it stands ("Ethical triad: complies").
- **complies under a named arrangement**: the item fits only if a stated reading is adopted. The
  reading is named so the owner can ratify or refuse it ("Ten stations occupied: complies under a named
  arrangement (inputs counted as Keter)").
- **deviates**: the item does not fit, and the evidence says what is missing ("Feeds off the paths:
  deviates").

---

## For the owner

**What the council ruled, in short.**

- **The design keeps the project's tree.** Each sphere stores its own answers. A reading made from one
  sphere's answers is not stored. It is worked out on that sphere's first channel down, once per
  descent (TC3-1, TC3-2).
- **What counts as a sphere's essence.** The person's answers, filed with the sphere whose readings use
  them (TC3-1). For the chart engines, the sky's first readings: what cannot be rebuilt without the
  ephemeris, and, after verification, the engine's three period lists, which cannot be rebuilt exactly
  (TC3-4, C22). For the journal and chat, the counts made from the page (TC3-5). The six "About you"
  answers stay Keter's.
- **The 15 polar positions that draw on several spheres** belong at Yesod. Each sphere works out its own
  share on its own channel. The Yesod gather adds the shares up. Nothing is stored (TC3-6, TC3-7). This
  needs your word, because the gather does no arithmetic today (choice 1 below), and it is open only if
  you confirm that the coordinate is the one mixing point at Tiferet, not on the whole tree (choice 5a,
  C1). Making them at Da'at deviates: Da'at measures, it does not make values, and the answers would have to rise to it.
- **The 6 polar lines that draw on one sphere** are readings of that sphere. They are named under it
  and worked out on its channel (TC3-8).
- **An answer given once and used twice** is stored once, where it was asked. The other sphere stores
  a pointer to it, not a copy (TC3-11). This overrules one seat.
- **Earlier records amended** on your statement 20 (item 2): the Keter row of the first council's
  placement table and the Atzilut row of the four-worlds ruling (TC3-28); after verification also the
  Beriah row and its boundary (C2), the rule "each fact has one place it is computed" (C5) and the name
  of Keter's arrangement in the audit (C15). The narrowing of "the coordinate is the one mixing point"
  to Tiferet waits for your confirmation (C1).

**Updated 2026-12-13, after verification.** Two verifiers tested this resolution against the records
and the code. Their 40 findings were all confirmed; the corrections are C1 to C25 below the rulings.
The choices here are the corrected list.

**Your choices.** These are matters of your intent. The council did not decide them.

1. **May the Yesod gather pool the shares?** (TC3-6, TC3-7, C8, C9.) No ruling says the gather may
   combine values, and none says it may not. This choice is open only if you confirm choice 5, item a.
   - *Yes:* the 15 positions are worked out at each descent, at Yesod, and never stored. The gather
     gains one step, POOL. For each line it adds up the shares; works out the position, the spread of
     the pulls and the band (1.96 × spread / √n); tests whether the line is placed (half the items the
     person can be shown, at least 3); sets the one-sided flag; works out coverage and confidence; and records
     which shares it pooled. That is 40 shares of six numbers each and 15 positions worked out at every
     descent, and nothing stored. The first council's description of the gather (`council/resolution.md`
     §4.4) gains that step on your word.
   - *No:* no place on the ruled tree makes these 15 positions in a way that complies. What is left:
     (a) make them at Da'at and store them (option A); this still deviates, and the council advises
     against it; (b) do not make the 15 at all, and show only the 6 one-sphere lines and each sphere's
     own share; (c) make them once in Malkhut from the gathered shares, the way the insights already
     combine gathered values. Option (c) is the chair's own inference, not something any seat weighed.
     It rests on the seventeenth statement, which puts what SOI-R and Anima / Animus say beside
     Borderline "after the gather, in the insights". It would need its own verdict.
2. **A position when one sphere's share is shut out.** When Da'at closes a sphere's gate, that sphere's
   share does not reach the gather (the ruled gate step). Choose: (a) the position is placed only if
   the remaining answers still meet the usual rule (half the items the person can be shown, at least
   3), with nothing marked; (b) it is placed the same way and marked as missing a sphere; (c) it is not
   placed until every sphere with answers on the line is open.
3. **Other people in the weekly sky print.** (TC3-23.) The print holds many people's positions. No
   ruling of the tree speaks of other people's light entering one person's scene. Choose: (a) the print
   in a person's scene shows only that person's own positions, read from the gather (this complies);
   (b) it also shows other people, and you rule how their positions may enter (the council then gives a
   verdict on that rule); (c) the population print stays out of any person's scene, in the explorer
   only.
4. **Decision 4, inputs below Keter** (open since the first council). TC3-1, TC3-5, TC3-9 and TC3-11
   are on the paths only if it is taken. Under option A the deliveries are labelled down Bet and then
   out along one of Tiferet's channels: SOI-R on Samekh, the intake and journal on Ayin, Anima / Animus
   on Resh, which all run downward. QCAE on Lamed and RAADS-R on Nun run upward on their second hop
   (`tree-decisions-explained.md`). Under option B they stay listed as off the paths. Scoring is the same
   either way.
5. **Three readings of your words, to confirm.**
   - **(a)** The seventeenth statement's "the coordinate is the only place mixing happens" is read as
     "the only mixing at Tiferet" (TC3-17). Four records say it without that limit (C1). If you
     confirm, those records gain "at Tiferet" and option B stays open. If you meant the whole tree, both
     A and B fall, and so do Da'at's comparisons, the SOI-R norm position, the active symbols and the
     insights; you would then be asked how those stand.
   - **(b)** The twentieth statement's "sums of answers worked out where they are read" is read as
     "worked out by one function, each time the vessel is opened, and never stored"; it replaces the
     earlier rule that each fact has one place it is computed (C5). If you meant that each output works
     out its own, the same function would run in each output; nothing would be stored either way, but
     Da'at and the letters, which read before the outputs, and the relay, which would have to carry raw
     answers, make that harder.
   - **(c)** May the values made where spheres meet stay stored under your "yes" to "each sphere should
     store only its answers"? They are the Borderline coordinate and its 9 feed switches; Da'at's
     comparisons, divergences and ask-once record; the SOI-R norm position (see choice 8); the active
     symbols; and the fired insights (C10). *Yes:* they stay stored, as the design has it. *No:* each
     would be worked out where it is read, and you would say where the meeting then happens.
6. **Named arrangements to ratify or refuse.** TC3-1 (answered in substance by your statement 20, item
   2; the council has only named it); TC3-5 (where Hod's essence begins); TC3-9 (the SOI-R norm
   position's delivery, which hangs on decision 4); TC3-21 (Binah choosing its own next questions; the
   council's inference, C17); C2 (Beriah's work done when a vessel is opened: each station's
   `readings.py` is its scoring code, called from the composition stage); C15 (Keter's arrangement in
   the audit renamed "the subject's givens counted as Keter").
7. **Checks and refusals** (C14). None is added without your word. For each: yes or no.
   - *The purity test* (TC3-2): each reading function gets one sphere's essence and imports no other
     station's module. Would enforce "every reading lives under the module whose data it comes from"
     and Borderline's own readings coming only from its own questions.
   - *The downward check* (TC3-16 item 4): each worked-out reading's channel runs down from its home.
     Would enforce the ruled routes (`council/resolution.md` §4.4).
   - *The registry check*: every key a reader names is registered. Would enforce "nothing measured sits
     outside the registry" (statement 15).
   - *The ingest refusal*: an answer row whose item is not registered is refused. Same rule.
   - *Keys registered only through a family* (such as `consistency.score.paibor`) refused until named.
     Same rule.
   - *The passages check*: every worked-out row names an existing function and registered items. New.
   - *The pointer check*: every pointer points to a stored answer. Would enforce one source per fact.
   - *The ask-once check* (TC3-11, C24): pointers and `consistency.asked_once` agree for ask-once fills.
     New.
   - *No new take stores a worked-out or removed key.* Would enforce your statement 20, item 2.
   - *The export's `readings` block dropped when an export is read back in* (TC3-25). Would enforce one
     source per fact.
   - *The export's `exam_sessions` answers* (C20): keep the runner's copy of every answer in the export,
     or leave it out now that the profile holds the answers. A copy, so one source per fact speaks for
     leaving it out; it is your record, so it is yours to decide.
   - *Old reading functions stay callable* (TC3-18): a take is always read by the version it was scored
     under, so old readings never move. New; without it an old reading can change when a function
     changes.
   - *Inputs on or above* (TC3-16): every value's input spheres lie on or above its own station; it
     would need Da'at's measure records left out, as reads off the paths. New.
   - *The before-and-after comparison* (`essence.md` §10) kept in the test suite after the build. It
     rests on your "make sure the old build is recoverable on other branch for testing". The build runs
     it either way; whether it stays is yours.
8. **The SOI-R norm position** (C4). (a) Stored at the take, as today; (b) the take stores a pointer to
   the birth date and sex it used, and the position is worked out on Tzadi: seven fewer stored values,
   same outputs; (c) worked out at the gather: on ruled routes, but a value made at the gather and
   different outputs where "About you" changed after the take. The design keeps (a) until you choose.
9. **The explorer's people** (C12). (a) Real people's positions come from their own gather, and
   generated people's are worked out in the explorer with the same library function; (b) the explorer
   works out everyone's with the library function from stored answers (a real person's position can
   then differ from their scene where Da'at has closed a gate); (c) generated people only, and real
   people not shown in the explorer.
10. **A notice, not a choice: the self-harm flag** (C13). Once its two answers are stored, it is worked
   out from them at every opening, whatever the gates decide, and the gather keeps raising it, as you
   ruled. Until then it is stored as now.

---

## How the council ran

Three seats each wrote a paper. The systems designer's paper says it did not read the other two before
writing. The two scholars' papers do not say either way. The chair wrote this resolution from the three
papers and checked their claims against the files named below.

| Seat | Paper |
| --- | --- |
| Classical Lurianic scholar (Etz Chaim, Pardes Rimonim, Sha'arei Orah) | [`lurianic-scholar.md`](lurianic-scholar.md) |
| Sefer Yetzirah textual scholar (the paths and their letters) | [`sefer-yetzirah-scholar.md`](sefer-yetzirah-scholar.md) |
| Systems designer (one source per fact, the registry) | [`systems-designer.md`](systems-designer.md) |

Each seat answered the fifteen questions at the end of `essence.md` and listed departures the design
did not ask about. Each seat holds to what it ruled before: all three sat in the second tree council,
and the Lurianic and systems seats also sat in the architecture council.

## What was read

- **The tradition.** No text was re-read for this resolution. The Sefer Yetzirah seat read SY 1:3,
  1:5, 1:7, 2:2, 4:1, 4:2 and 4:3 on Sefaria in its own session. Every other citation of the tradition
  rests on a reading an earlier council recorded (`council/resolution.md` §1;
  `tree-council-2/resolution.md`, "What was read"; `architecture-council/lurianic-scholar.md`).
- **The project's files**, read or run by the chair: the three seat papers in full; `essence.md` in
  full; `polar-axes.md` sections (c), (f), (g) and (h), as they stand on 2026-12-13 (another workflow is
  editing that file); the line list in `docs/design/polar-spec.json`; `council/resolution.md`;
  `tree-council-2/resolution.md`; `architecture-council/resolution.md` §1, §2, §4 to §6;
  `tree-of-life.md` ("Ratified decisions", §6, the two notes of 2026-12-12);
  `tree-decisions-explained.md`; `docs/ARCHITECTURE.md`, "The tree ruling"; `docs/VISION.md`,
  statements 15 to 20; `tree.json` (`meta`, `daat`, `ruling`); `audit.py` (`route_for_key`, and a run);
  `modules/exams/build.py` (`PROFILE_FILL`, `REGISTRY`); the store's schema
  (`modules/profile/uprofile/migrations/0001_init.sql`); `data-chain/review.md`, finding 7.
- **Which spheres each polar line draws on**, from `polar-spec.json` (`axes[].spheres`), a file being
  edited by another workflow. 9 of the 15 cross-sphere lines draw only on spheres above Yesod: PEOPLE,
  EASE, FEEL, FOCUS (Binah, Gevurah, and Chesed for FEEL), BONDS, SELF, MOOD, CARE (Binah, Tiferet) and
  STRESS (Binah, Chesed, Tiferet). 6 also draw on Yesod: OPEN, READ, FITS, MIND, HEART and CHANGE.
  Binah is on all 15. None draws on Chokhmah, Netzach or Hod. This confirms the Sefer Yetzirah seat's
  keyword count.
- **Not read:** `modules/polar` (another workflow is building it).

---

## Rulings at a glance

L = Lurianic scholar, S = Sefer Yetzirah scholar, D = systems designer. "named" = complies under a
named arrangement.

| Ruling | Question | L | S | D | Ruling |
| --- | --- | --- | --- | --- | --- |
| TC3-1 | Answers in each sphere's own vessel | named | named | named | **named**: each station's answer sheet is its own Atzilut work |
| TC3-2 | The passage is the exit channel | complies | complies | complies | **complies**, with conditions |
| TC3-3 | Da'at reads opened vessels | complies | complies | complies | **complies** |
| TC3-4 | Chart essence is the sky's first readings | complies | complies | complies | **complies**, engine input registered |
| TC3-5 | Hod's essence is the counts | named | complies | named | **named** (S overruled) |
| TC3-6 | The 15 cross-sphere positions | B named; A, C, D deviate | B named; A, D deviate; C named for the tool alone | B named; A, C, D deviate | **B named; A, C, D deviate** (L and S overruled on C) |
| TC3-7 | What a share is, and the pool | conditions | conditions | conditions | conditions joined |
| TC3-8 | The 6 one-sphere lines | named | complies | complies | **complies**, named under the home (L overruled on the word) |
| TC3-9 | The SOI-R norm position | named | named | named | **named**: decision 4A, Bet then Samekh |
| TC3-10 | Borderline re-score as key observations | complies | complies | complies | **complies**, with bookkeeping |
| TC3-11 | Answers given once | deviates | named | deviates | **deviates as written; a pointer complies** (S overruled) |
| TC3-12 | The consistency take's copy | complies | complies | complies | **complies** |
| TC3-13 | The relay forwards readings | complies | complies | complies | **complies** |
| TC3-14 | Old takes keep their readings | complies | complies | complies | **complies**, mixed takes ruled |
| TC3-15 | The Jyotish as-of reader | complies | complies, amend the as-of step | complies | **complies**; the as-of step re-worded |
| TC3-16 | The registry | complies, 2 gaps | complies, 2 checks | complies, 4 additions | **complies**, with the additions joined |
| TC3-17 to TC3-27 | Departures the seats raised | | | | see below |
| TC3-28 | Earlier resolutions amended | | | | two records, on statements 16 and 20 |

Corrected after verification (see "Corrections after verification", C1 to C25): TC3-1, TC3-2, TC3-4,
TC3-6, TC3-7, TC3-9, TC3-11, TC3-12, TC3-13, TC3-14, TC3-15, TC3-16, TC3-17, TC3-18, TC3-19, TC3-20,
TC3-21, TC3-22, TC3-24, TC3-25 and TC3-28. The rulings below are left as first written.

---

## Rulings

### TC3-1. Answers are kept in each sphere's own vessel

**Ruling: complies under a named arrangement.** The arrangement: *each station's answer sheet is its
own Atzilut work. It is handed to that station's scorer and kept in that station's vessel, filed under
the sphere whose readings use it. Keter's input record keeps the givens that belong to no single
station: the "About you" answers and the birth data.*

**Where the seats stand.** All three find option A of `essence.md` §1.2 compliant only under a named
arrangement, for the same reasons. For it: "every station has work in every world"
(`tree-council-2/resolution.md`, ruling 3, on EC 1:2 seg. 5); the owner's "those values need to go with
the correct module to comply with the sefira" (statement 16); and "yes do this" to "whether each sphere
should store only its answers" (statement 20, item 2). Against it, in words only: the placement table
puts "answer sheets" at Keter (`council/resolution.md` §2.1), and `ruling.worlds` has Atzilut write
"`subject.*` observations".

**The wording.** The seats name the arrangement in three ways. The Sefer Yetzirah seat keeps the
design's "the answer sheet is Keter's aspect inside each station". The other two speak of each
station's Atzilut work. The council takes the Atzilut wording and overrules the Sefer Yetzirah seat on
wording only. The reason: the four-worlds ruling makes a world a stage that every station has, not a
station ("'World' is a property of a processing stage, not of a module", `tree-council-2/resolution.md`,
ruling 3). "Keter's aspect" confuses the station Keter with the input world. The Lurianic seat also
wanted Keter to keep "the moment each sheet is handed in". The council does not take this: that moment
is already the take's own provenance (`observed_at`), kept with the answers.

**Amendment.** The arrangement changes the wording of two earlier records, on the owner's statements 16
and 20 (item 2). See TC3-28.

**Still off the paths.** Handing an answer sheet to Chesed, Gevurah, Netzach, Hod or Yesod uses no
channel until decision 4 is taken. All three seats say so. This ruling does not settle that, and it no
longer makes it worse at every descent.

**Rejected.** Option C (every answer in Keter's record), and with it `polar-axes.md` (f) step 2 and
(h) item 3. The owner's statement 20, item 2, answers the other way.

### TC3-2. A reading is worked out on its home sphere's first channel down

**Ruling: complies.** A reading of one sphere is worked out on the first path of its station's route
(Chet, Yod, Lamed, Nun, Resh, Tzadi, Qof; Bet from Da'at's place on it), when a descent opens the
vessel, and only if something below reads it. It then travels the rest of the route as a value. No
reader works it out again.

**Reason.** All three seats agree. Every such first path runs downward, with the home sphere at its
upper end (the Sefer Yetzirah seat's table). It gives each reading one place. That is the project's own
rule: "Each fact has one place it is computed, at the stage where its inputs are settled"
(`docs/ARCHITECTURE.md`, "The tree ruling"). It ends the double computations of the data-chain review
(findings 3 and 6). A letter binding "travels with the route of the station whose key it reads"
(`council/resolution.md` §4.4), so the letters need the reading on that route.

**Conditions** (joined from the seats):

1. **Yesod and Da'at.** Yesod's route is empty. Its own readings are worked out inside Yesod when its
   vessel is opened, and leave by Tav. Da'at's own readings leave by Bet, from Da'at's place on it.
   The registry's label means "the channel the reading leaves by", not the moment it is worked out
   (Sefer Yetzirah seat; systems seat).
2. **Purity is tested, not only labelled.** A test checks that each `work_out` receives one sphere's
   essence and nothing else, and that a `readings.py` imports no other station's module and not the
   store. Shared reference tables (the SOI-R norms, the polar key) are allowed (systems seat). The
   label check alone passes by construction.
3. **Past readings do not move.** See TC3-18.

**"Where they are read".** The Lurianic seat asks whether the owner's "worked out where they are read"
means the exit channel. The council reads it as "worked out only when something reads it, once, on the
exit channel". It rests on the one-place rule above. The owner is asked to confirm (For the owner,
choice 5).

### TC3-3. Da'at reads the opened vessels, for measure only

**Ruling: complies.** Da'at's reads are off the paths by ruling (`audit.py`: "off-tree"). Readings from
spheres below it reach it as rising light, which is what the ratified basis makes Da'at for ("the
first king, through which mayin nukvin rise"). It sets measure only: gates and fidelity
(`architecture-council/resolution.md` §5.6).

**Conditions.** Da'at reads the same single opening the descent uses, so each reading has one value.
It stores none of those readings and sends none of them down as a value. It reads each vessel at the
moment it is opened, not "on Tzadi, Qof or Tav": Da'at runs before the relay and the gather
(`ruling.gather_contract`, order), so it never reads from Malkhut's inlet.

### TC3-4. The chart engines' essence is the sky's first readings

**Ruling: complies,** on one condition. The essence need not be the birth data alone.

**Reason.** All three seats agree. The birth data reaches Chokhmah on He, a ruled feed
(`council/resolution.md` §3, row 11, "(keep)"). There it meets the ephemeris, and what that meeting
yields is Chokhmah's own. With birth data alone, Chokhmah would hold nothing of its own, against
Beriah's "each station's own namespace, scored alone". A newer ephemeris must not move an old reading.
What can be rebuilt without the ephemeris (signs, Ketu, the period lists, the running periods) is worked
out on Chet.

**Condition.** The birth instant and latitude that the chart engine ran on are read by some readings
(the period lists, the frame angles, `babylonian.frame.lat`). They are registered as Chokhmah
bookkeeping, named as what they are: "the moment and place this chart was computed for". They are read
only by Chokhmah's own functions. Then they are a record of the take, not a second home for Keter's
birth data (systems seat, Q4; Lurianic seat, departure 8). The Sefer Yetzirah seat's reading, that
`frame.lat` stays within its own channel because it reads the take's own record, agrees.

*Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7): the Babylonian reading sits at Hod; its channel is Qof 22; its bookkeeping is Hod's; its birth data reaches Hod off the paths until decision 4 is applied.*

### TC3-5. Hod's essence is the counts of the page

**Ruling: complies under a named arrangement.** The arrangement: *the written page is a given of the
input world, held in the intake store and read by nothing downstream. Hod's essence is the page's first
readings: the counts.*

**Where the seats stand.** The Lurianic and systems seats call it a named arrangement. The Sefer
Yetzirah seat says it complies outright, because no channel changes. The council overrules the Sefer
Yetzirah seat on the verdict, not on the paths. Where the essence begins is itself a choice: the counts
are made from the entries. The entries are not registered. The owner should see that choice and be able
to refuse it (systems seat). The Sefer Yetzirah seat is right that the channel (Qof) is the same either
way.

**Still off the paths.** The page reaches Hod with no channel until decision 4 is taken (under option A,
Bet then Ayin). All three seats agree.

**For later.** The planned text analysis is made by a language model and cannot be rebuilt exactly. By
the same test as the charts, its outputs would be essence and stored (systems seat).

*Amended 2026-12-13 by tree-council-4 (C4-7 item 5): at Hod, the Babylonian reading's essence is the sky's first readings.*

### TC3-6. Where the 15 cross-sphere polar positions are made

**Ruling.**

- **Option B complies under a named arrangement:** *the Yesod gather as the union where the routes
  meet.* Each sphere's share is worked out from its own answers. The gather adds the shares of a line
  and divides. Nothing is stored. This needs the owner's ratification (For the owner, choice 1).
- **Option A deviates.** A widened Da'at would mend only part of the fault.
- **Option C deviates.** The explorer reads the positions that B makes; it does not make its own.
- **Option D deviates** in all three forms (Tiferet, Keter, stored shares).

**Why B.** All three seats agree.

- *Where the lines meet on the way down.* Six of the lines use Yesod's answers. No channel rises from
  Yesod, and the owner removed the one that did. So those six can meet the upper spheres nowhere above
  Yesod. The other nine use only spheres above Yesod. Their first meeting point is Tiferet, and the
  owner reserved Tiferet's mixing for the coordinate (statement 17). So Yesod is the one place on the
  descent where all 15 can be made, and one rule serves all 15 (counts from `polar-spec.json`, above).
- *What the tradition says Yesod is.* "Yesod receives them all and bestows into Malkhut" (Pardes 8:26,
  confirmed C1). Yesod is the *shoshvin* that binds (Pardes 8:23, confirmed C1). Gikatilla draws "all
  the conduits ... until they all reach El Chai" (Sha'arei Orah 2:66, confirmed C1).
- *The owner's words.* No answer leaves its sphere. The contact with other data happens only where the
  lines meet, "upon the descent". Nothing new is stored: "we do not need to enable excessive corruption".
- *Why it needs a name.* The gather contract has no combining step, and the relay has "no arithmetic".
  No ruling says the gather may combine values, and none says it may not. "It never combines two values
  into one" (`docs/design/dimensionality.md`) describes today's code. It is not a ruling, so it does not
  stand against B (all three seats). The Sefer Yetzirah seat notes that no text read says in words that
  Yesod joins what it receives into a new value. That is why the owner must ratify.

**Why A deviates.** All three seats agree, for four reasons:

1. *It rises.* The answers on these lines would have to reach Da'at on Bet. Binah and Chesed have no
   channel to Da'at. Gevurah's, Tiferet's and Yesod's answers would rise. This is the rising the owner
   removed in statement 17. The Lurianic seat's paper says Netzach's and Hod's answers would rise too;
   no cross-sphere line uses them (`polar-spec.json`), so that part of its reason is set aside. The
   conclusion stands.
2. *It is a value, and Da'at's ruled work is measure* ("never another station's value",
   `architecture-council/resolution.md` §5.6). `polar-axes.md` (g) says so itself ("widens its ratified
   assignment"). A widened Da'at cures this point only.
3. *Its route stamp would be false.* `audit.route_for_key` stamps a key by its first name segment, so a
   `polar.*` key at Da'at would read "Bet, Resh, Tav" although most of its answers never passed Bet
   (systems seat).
4. *It rests on the answers being kept in Keter* (`polar-axes.md` (g) item 1), which TC3-1 rejects. It
   also stores a value whose inputs live in other vessels, which goes stale.

**Why C deviates.** The Lurianic and Sefer Yetzirah seats would let the explorer compute positions
itself if the owner rules it outside any one person's descent. The systems seat says that computing
them in the tool is a second way of making the same value. The council takes the systems seat's view
and overrules the other two. The reason is the one-place rule (`docs/ARCHITECTURE.md`, "The tree
ruling"), which is a rule about data and holds inside or outside the tree. It is also the reason
`essence.md` §2.1 rejects "at each reader". The explorer gets each person's positions from that
person's descent, through the gather. Read that way, it needs no ruling of its own.

**Why D deviates.** Tiferet: statement 17. Keter: it holds the givens and no module, and every read
would rise. Stored shares: a reading stored inside a sphere, against statements 19 and 20 (item 2).

### TC3-7. What a share is, and how the gather pools

These conditions make up the arrangement of TC3-6. They are joined from the three seats, and no seat
contradicts another on any of them.

1. **A share is a reading of its home sphere.** It is named in the home namespace and worked out by
   the home `readings.py`, which calls the polar rule and key in `modules/polar` as a library. The rule
   and key keep one home; the reading keeps its sphere (Lurianic seat, Q7; systems seat, condition 1).
2. **What a share carries.** For each line: the sum of the pulls, the number answered, the number the
   person could be shown, the sum of the squared pulls, and the number of answered items worded toward
   each pole. These are what `polar-axes.md` (c) needs for the position, the placement rule ("at least
   half of the items this person can be shown ... never fewer than 3"), the band and the one-sided flag.
   Without them the gather would have to read answers (Lurianic seat, departure 3; systems seat,
   condition 2).
3. **Yesod's own share is made inside Yesod,** when its vessel is opened, not on Tav. Tav runs past the
   gather (Sefer Yetzirah seat, condition 2).
4. **Tiferet's share** comes from Borderline's own answers. It leaves on Resh and is never added to the
   coordinate (Sefer Yetzirah seat, condition 3).
5. **The pool.** The gather pools only lines listed in the registry. It adds the shares and divides. It
   does not reweight, fill or change a share (Lurianic seat).
6. **A place on the tree.** The pooled positions take a namespace of their own whose station is Yesod
   (`ruling.namespace_stations`). Otherwise REFUSE would turn them away. Their route is Tav alone. The
   name `polar` from `polar-axes.md` (h) item 6 may stay, now at Yesod. The gather contract gains a
   step, POOL (all three seats).
7. **Nothing is stored.** Malkhut reads the positions on Tav, like every other value.
8. **A closed gate** withholds that sphere's share, by the ruled gate step ("a closed vessel contributes
   no key"). The gather records which shares it pooled for each position. Whether a position missing a
   share is shown is the owner's (For the owner, choice 2).
9. **Each answer counts once.** A share skips an answer it holds only by pointer (TC3-11).

### TC3-8. The 6 one-sphere polar lines

**Ruling: complies,** on the condition that each line is named under its home namespace (for example
`anima_animus.polar.mf`, `soir.polar.sex`, `raadsr.polar.senses`) and worked out by the home
`readings.py` on the home's exit channel: Tav for MF, DRAW and FACE (made inside Yesod, as TC3-2 says);
Tzadi for SEX; Nun for SENSES and MANNER. Not stored.

**Where the seats stand.** All agree on the substance. The Lurianic seat calls it a named arrangement;
the other two say it complies with this condition. The council takes "complies". The condition follows
from structures already ruled: `ruling.namespace_stations`, the REFUSE step, and the rule that every
reading lives under the module whose data it comes from. It does not ask the owner to adopt a new
reading of the tradition. One `polar.*` namespace could not hold lines of three stations without giving
some a false route (systems seat).

### TC3-9. The SOI-R norm position

**Ruling: complies under a named arrangement:** *the delivery of Keter's birth date and sex to Netzach
is labelled on the input route of decision 4, option A: Bet, then Samekh.*

**Reason.** All three seats agree. The meeting itself is ruled: made once, at the take (data-chain
finding 6). How Keter's facts reach Netzach is not ruled. Keter's channels are He, Vav and Bet, and none
reaches Netzach. Bet and then Samekh both run downward, so the label does not bring back the removed
rising feed on Samekh. Without decision 4 the edge stays listed as off the paths, as `audit.py` lists
it, and no code changes. The Sefer Yetzirah seat names another way (make it at the gather, not stored).
That would reopen finding 6, and no seat recommends it.

**A record to bring into line.** `docs/ARCHITECTURE.md` describes the norm position in two ways: its
module table says it is "stored as the take's `soir.norm.*` keys (since 2026-12-12)", and "The tree
ruling" says it is "carried in the gather's `measure`". The council reads it as a stored value of
Netzach, as `essence.md` §1.3 does. That the "measure" sentence predates the 2026-12-12 change is an
inference from the module table's date.

### TC3-10. A Borderline re-score is stored as key observations

**Ruling: complies.** The coordinate and its feed switches are Tiferet's own namespace. The re-score is
caused by what descends to Tiferet on Chet, Yod, Lamed and Nun. Appending keeps the answers and
Borderline's own readings untouched, and keeps the fix for data-chain finding 1.

**Condition** (Lurianic and systems seats). Each stored coordinate also records, as bookkeeping, which
take of each feed sphere it read (their observation ids) and the version of each reading function it
used (TC3-18). Then it stays traceable once those readings are no longer stored. This copies no feed
value.

### TC3-11. An answer given once is stored once

**Ruling: deviates as written. A pointer complies.** The receiving sphere stores a pointer: the source
observation id, the source item and `via`. It does not store the value. When the vessel is opened, the
opening step looks the pointer up and puts the value into that sphere's essence, so the reading
function stays pure. Da'at keeps recording the fill in `consistency.asked_once`.

**Where the seats stand.** The Lurianic and systems seats find the design's filled copy a second stored
value of one fact. The data-chain review condemned that pattern (finding 7: "keep references to the
`subject.*` key observations it used (their `observation_id`) instead of copying the values"), and the
reduction itself removes the two copied Anima / Animus inputs. The Sefer Yetzirah seat would keep the
copy, marked, because looking the answer up at the passage would make a reading on Nun draw on Keter,
which is at neither end of Nun.

**Decision.** The council overrules the Sefer Yetzirah seat. The reason is "one source per fact" and
finding 7. The seat's concern about the path is met: the pointer is looked up when the vessel is
opened, as part of building that sphere's essence, not on the exit channel. The delivery is the same
input-world delivery the seat itself names, labelled on decision 4 when it is taken. The seat also asked
what happens when the original answer is changed. With a pointer: the store is append-only, so the
pointed-to observation never changes. An old take keeps the value it was scored with. A correction is a
new observation, and a later take of the receiving sphere points to it.

**What it covers.** The fills found in this session: "About you" into the Anima / Animus routing (sex at
birth, gender identity, and sex now when it is not asked) and into the RAADS-R cover (gender, age)
(`modules/exams/build.py`, `PROFILE_FILL`). Also the consistency check's filled answers between exams,
which the RAADS-R tests show filling RAADS-R item 68 from QCAE item 7. This answers the systems seat's
departure 6: the Anima / Animus routing gets sex at birth and gender identity by pointer.

**Which record is the source.** The pointer is the source of the value a reading used. Da'at's ask-once
record is its record of the meeting. A check at the finish asserts that the two agree (systems seat,
U6).

**Correction to a seat paper.** The Lurianic seat gives "Bet, Nun" as the input route for the RAADS-R
age. Nun runs upward from Tiferet to Gevurah (`tree-decisions-explained.md`, decision 4). This changes
none of its verdicts. It is part of For the owner, choice 4.

### TC3-12. The consistency take stops keeping a copy of every answer

**Ruling: complies.** Once each sphere keeps its own answers, `extra.filled_responses` is a second copy.
Da'at measures the answers and holds none of them. Old takes keep their copies, because the store is
append-only. **Conditions:** combining sessions and appending an explanation work from the stored
comparisons alone. Nothing downstream reads the copy in old takes as a source.

### TC3-13. The relay forwards readings, not answers

**Ruling: complies.** "Intact, never merged" and "no gate, no merge, no arithmetic" are about what the
relay does to values. It forwards whole keys of each upper namespace, readings and shares included,
each with its station and route. The answer rows stay in their vessels. **Precision** (Lurianic seat):
essence that is stored as keys still descends as it is: the About you answers, the 24 PAI-BOR answers,
the chart positions, Hod's counts.

### TC3-14. Old takes keep their stored readings

**Ruling: complies.** A stored reading of an old take is that take's one source and is never replaced.
The runner's answers are not copied into old takes. **The gap closed** (systems seat): when an earlier
instrument of a sphere exists only as stored readings, and a later session adds answers to another of
its instruments (an old PAS take, then a new PASQB-only session), the stored reading counts as that
earlier instrument's part of the essence. `essence.md` §10 adds this case to its checks.

### TC3-15. The Jyotish as-of reader moves to the station

**Ruling: complies.** The architecture council placed the reader on the station side, "called by the
gather" (`architecture-council/resolution.md` §1, §2.2). The design puts it in
`modules/jyotish/readings.py`. It is still called from the gather's as-of view, through the opening of
Chokhmah's vessel, so values leave Chokhmah already dated.

**The as-of step re-worded** (Sefer Yetzirah seat). Step 1 of the gather ("call each station's
registered as-of reader", §2.3) becomes: open each take dated on or before the as-of date through its
station's opening, which works out its readings, the dated ones included. There is no second re-read.
The gather contract is still marked "proposed" in `tree.json`, so this changes a proposal, not a ratified
ruling. The insights' period windows read the gathered value (systems seat).

### TC3-16. The registry is the record of every value read

**Ruling: complies,** with these additions joined from the seats:

1. A `held` value and a row kind for values pooled at the gather, listing the shares and their channels
   (all three).
2. Pointer rows for filled answers (TC3-11).
3. The chart engine's input registered as Chokhmah bookkeeping (TC3-4).
4. The check that each passage runs downward: `from` is the home station and `to` is the lower end of
   the path. Yesod is handled as "inside Yesod, then Tav" and Da'at as "Bet, from Da'at's place"
   (Sefer Yetzirah seat).
5. The purity test of TC3-2, beside or instead of the label check, which proves nothing alone (systems
   seat).
6. One item list, generated, not two kept in agreement by a check (TC3-26).

The systems seat's further check (every value's input spheres on or above its own station) is put to the
owner, with the exception for Da'at it would need (For the owner, choice 7).

### TC3-17. "The only place mixing happens" is read as Tiferet's

**Ruling.** The seventeenth statement accepts "the coordinate is the only place mixing happens and reads
only what descends to Tiferet". The Sefer Yetzirah and systems seats read it as the only mixing at
Tiferet. The council agrees. The same recommendation, which the owner accepted, puts what SOI-R and
Anima / Animus say beside Borderline "after the gather, in the insights": mixing elsewhere. A tree-wide
reading would also bar Da'at's comparisons, the SOI-R norm position, the active symbols and the
insights, which earlier rulings allow. The owner is asked to confirm (For the owner, choice 5).

### TC3-18. A worked-out reading does not change after the fact

**Ruling** (systems seat, departure 4; no seat against). `essence.md` §1.4(a) rejects re-running the
chart engine because "an old reading would change after the fact". The same holds for a `readings.py`
formula. Each reading function carries a version. Each take records the version it was scored under
(`instrument_version` exists). Old versions stay callable. The coordinate records the versions it read
(TC3-10).

### TC3-19. The self-harm flag

**Ruling.** Whether the flag is stored or worked out stays with the owner (`essence.md` §11.3). If it is
worked out, it is a Borderline reading made from Borderline's own two answers, worked out on Resh
(Sefer Yetzirah seat, departure 2.5), not at the gather as `polar-axes.md` (f) says. It is worked out at
every opening whatever the gates later decide, so that the gather always has it to raise
(systems seat, departure 7). The gather keeps raising it through closed gates, as the owner ruled.

### TC3-20. The coordinate opens only what descends to Tiferet

**Ruling** (systems seat, departure 13; no seat against). At M2 (`essence.md` §2.2) `score_borderline`
receives an opened view of Chokhmah, Binah, Chesed, Gevurah and Tiferet only. SOI-R's and
Anima / Animus's readings are then not in reach. The seventeenth statement says the coordinate "reads
only what descends to Tiferet".

### TC3-21. Binah choosing its own next questions

**Ruling: complies under a named arrangement:** *Binah's own work in the input world: choosing which of
its own questions to ask from its own earlier answers. Nothing leaves Binah and nothing is stored.*
(Sefer Yetzirah seat, departure 2.6; no seat against.) The data-chain review lists this read as a
backward edge ("Vessels (9) → exam path (2)"). The arrangement rests on the four-worlds ruling (every
station has work in the input world). Naming it keeps it from being taken for a breach later.

### TC3-22. Observer answers are answer rows

**Ruling** (Lurianic seat, departure 9; no seat against). `essence.md` §1.3 stored each observer's six
answers as key observations, while §1.2 rejects answers as registry keys. The council takes one rule
for all answers: observer answers are answer rows, on an observation whose `rater` is the observer. The
store's `observation` table already has `rater` ("self | observer | computed"). Keeping another
person's words apart from the subject's is kept by the rater.

### TC3-23. The weekly sky print

**Ruling: deviates as planned.** `polar-axes.md` (h) item 17 has the print enter "beside the gather
rather than through it". That is a read into Malkhut from outside Yesod (Pardes 7:3;
`council/resolution.md` §4.4). It also breaks the surround rule: the surround's values "come from the
gather like any other" (`ruling.read_write_rule`, SURROUND). All three seats agree. Under TC3-6 the
person's own positions come from the gather. How other people's positions may enter one person's scene
is the owner's (For the owner, choice 3).

### TC3-24. What `polar-axes.md` must give up

**Ruling.** (f) step 2 and (h) item 3 (answers registered in Keter's record) are superseded by the
owner's statement 20, item 2 (TC3-1). (h) item 6 (the positions at Da'at) is superseded by this council:
the owner put that question to compliance in statement 20, item 3. (g) treats Da'at as a station that
composes, "the first place on the descent where answers ... meet". Answers from below Da'at cannot meet
there on the descent; they must rise. And (g) quotes the pre-ratification sentence of `daat.basis`
("reads every station and judges how they agree"); the ratified basis is "the first king, through which
mayin nukvin rise". The sentence of `dimensionality.md` that (g) quotes against Yesod is not a ruling.
(f) step 1 also places "the SOI-R behaviour–desire gap, the self–observer polarity gap and the operative
figure" at Tiferet. SOI-R and Anima / Animus no longer reach Tiferet (statement 17). Under TC3-2 they are
worked out on Tzadi and inside Yesod. The list of changes is in "Changes listed for others" below.

### TC3-25. Copies that must stay unread

**Ruling** (systems seat, departures 14 and 15; no seat against). The export's new `readings` block is
a copy of worked-out values. Any path that reads an export back into a store drops it. The runner's
answer table stays the session's own working record, read by nothing downstream after the finish.
`runner.earlier_answers` goes, as the design says, and nothing takes its place.

### TC3-26. One item list

**Ruling** (systems seat, departure 11; no seat against). `registry/items.json` is generated, not kept
beside `modules/consistency/registry/items.json` with a check. `modules/exams/build.py` already makes
the exam definitions from the consistency registry for the exams it covers (`REGISTRY =
"modules/consistency/registry/items.json"`), and `registry/items.json` is generated from the
definitions. So the chain has one source per item. The design says so.

### TC3-27. The Alef feed

**Ruling: no change now.** `tree.json` keeps a declared feed on Alef, QCAE to RAADS-R cross-check, marked
"(keep)" by the first council. The Sefer Yetzirah seat found that no code in `modules/raadsr/` outside its
tests names `qcae`, so the feed of a QCAE reading is not built. The design gives every reading one
passage. If the feed is built, its place is ruled then. The seat's suggestion that it would be a
weighing, which is Da'at's kind of work, is recorded as that seat's inference.

### TC3-28. Earlier resolutions: what this one amends, and what it does not

**Amended, on the owner's statements 16 and 20 (item 2):**

- `docs/audit/council/resolution.md` §2.1, the Keter row: "answer sheets" are no longer read as kept in
  Keter's record. They are kept in each station's vessel (TC3-1). Keter's record keeps the givens that
  belong to no single station: the "About you" answers and the birth data.
- `docs/audit/tree-council-2/resolution.md`, ruling 3 (`tree.json` `ruling.worlds`, the Atzilut
  "Writes"): adds "each station's answer rows, filed under the station whose readings use them".

**Not amended:**

- `council/resolution.md` §4.4 (the gather "applies the as-of date and the module gates ... records
  each key's route"). Pooling would add a step. That happens only if the owner ratifies TC3-6 (For the
  owner, choice 1). Until then the ruled gather does no arithmetic.
- `architecture-council/resolution.md` §5.6 (Da'at changes measure, never values). Upheld. It is the
  main reason option A deviates.
- `architecture-council/resolution.md` §2.3 and `tree.json` `ruling.gather_contract`. They are marked
  "proposed". TC3-7 (POOL) and TC3-15 (the as-of step) are proposals to that contract, not amendments
  of a ratified ruling.
- The data-chain review's finding 6 (the SOI-R norm position made once, at the take). Kept.
- The station table, the letters and the four worlds as stages (`tree-council-2/resolution.md`,
  rulings 1 to 3), apart from the Atzilut wording above.
- The earlier rulings that still hold: one source per fact; no later stage writes into an earlier one;
  nothing measured sits outside the registry; every reading lives under the module whose data it comes
  from; Borderline's own readings come only from its own questions, and its coordinate is the only
  mixing at Tiferet; the self-harm answer is always raised; instrument scores are never shown to the
  subject on screen.

---

## The departures the seats raised, and where each is ruled

| Departure | Raised by | Ruled in |
| --- | --- | --- |
| The positions have no namespace with a station | L 1; S, Q6 condition 4; D 3 | TC3-7 item 6 |
| A filled answer counted twice on a polar line | L 2; D 12 | TC3-7 item 9, TC3-11 |
| A share needs more than a sum and a count | L 3; D, Q6 condition 2 | TC3-7 item 2 |
| The four-worlds and placement wording against answers in each vessel | L 4 | TC3-1, TC3-28 |
| `polar-axes.md` keeps answers in Keter and the positions at Da'at as decided | L 5; S 2.9; D 5 | TC3-24 |
| `polar-axes.md` (g) treats Da'at as composing; old basis quoted | L 6; S 2.10 | TC3-24 |
| The sky print beside the gather | L 7; S 2.8 | TC3-23 |
| Birth instant and latitude read from the chart take's side block | L 8; D 1 | TC3-4 |
| Observer answers stored as keys | L 9 | TC3-22 |
| Option B argued only from lines below Tiferet; 9 lines use none | S 2.1 | TC3-6 ("Why B") |
| The registry check fails for Yesod | S 2.2 | TC3-2 condition 1, TC3-16 item 4 |
| Yesod's share made on Tav | S 2.3 | TC3-7 item 3 |
| Option A's description names Netzach | S 2.4 | TC3-6 ("Why A", point 1) |
| The self-harm flag | S 2.5; D 7 | TC3-19 |
| M3 has no channel | S 2.6 | TC3-21 |
| The Alef feed | S 2.7 | TC3-27 |
| Shares and one-sphere lines computed outside the home | D 2 | TC3-7 item 1, TC3-8 |
| Readings that change after the fact | D 4 | TC3-18 |
| Anima / Animus routing without its copied inputs | D 6 | TC3-11 |
| Mixed old and new takes in one sphere | D 8 | TC3-14 |
| The passage label for Yesod and Da'at; no edge kind for Da'at's reads | D 9 | TC3-2 condition 1; changes listed below |
| A check that proves nothing | D 10 | TC3-2 condition 2, TC3-16 item 5 |
| Two item lists | D 11 | TC3-26 |
| The coordinate's view is wider than what descends to Tiferet | D 13 | TC3-20 |
| The export's readings block | D 14 | TC3-25 |
| The runner's answer table after a finish | D 15 | TC3-25 |

---

## Corrections after verification (2026-12-13)

Two verifiers then tried to refute this resolution and to break the amended design against the code.
They raised 40 findings. Each was checked again for this section: the ruling was read, with the record
it was said to contradict, and the code path was read or the verifier's script was run (scripts in
`/tmp/claude-0/s/459751242621/scratchpad/reduce/verify/`). All 40 were confirmed. The rulings above are
left as they were written. Where one was wrong or unsupported, the correction is here, numbered C1 to
C25, and [`rulings.json`](rulings.json) marks the ruling with `corrected_by`. Findings that change only
the design are corrected in [`essence.md`](../../design/essence.md), and in
[`derived-keys.md`](../../design/derived-keys.md) where a table row was wrong; they are listed at the
end of this section. "For the owner" above has been updated to match.

### C1. "The coordinate is the one mixing point" is narrowed by TC3-17 (corrects TC3-17, TC3-28, TC3-6)

TC3-17 reads the seventeenth statement as "the only mixing at Tiferet". TC3-28 then lists "its
coordinate is the only mixing at Tiferet" as not amended. That was wrong. Four records state the rule
with no limit to Tiferet:

- `docs/ARCHITECTURE.md`, line 32: "the coordinate is the one mixing point";
- `docs/system-map.html`, line 488: "the coordinate is the one mixing point";
- `docs/audit/tree-of-life.md`, note "Added 2026-12-12" (line 243): "the coordinate is the one place
  where other spheres' readings meet";
- `docs/modules/borderline.md`, line 231: "The coordinate is the one mixing point."

The recommendation the owner accepted (statement 17) says "the coordinate is the only place mixing
happens". TC3-17 quoted only that, and none of the four records. **Corrected:** TC3-17 narrows a
recorded ruling. It moves from "Not amended" to **"Amended, subject to the owner's confirmation"**. Until
the owner confirms, it is a reading, not a ruling. Option B of TC3-6 adds a second place where several
spheres' values meet, at Yesod. So **B is open only if the owner confirms the narrow reading** (For the
owner, choice 5, item a). If the owner means the whole tree, B falls, and so do Da'at's comparisons, the
SOI-R norm position, the active symbols and the insights, which earlier rulings allow; the owner would
then be asked how those stand.

### C2. The four-worlds ruling changes in its Beriah row too (corrects TC3-28 and TC3-1; new named arrangement)

TC3-28 amended only the Atzilut "Writes" of the four-worlds ruling and said "Nothing else ratified is
amended". That was wrong. `tree.json` `ruling.worlds` gives Beriah: reads "subject.*", writes "each
station's own namespace, scored alone", and the boundaries "atzilut -> beriah: a stored observation",
"beriah -> yetzirah: snapshot(as_of)". In the amended design a station's readings are no longer written
at scoring. They are worked out when a vessel is opened: inside the gather's as-of step
(`descent/passage.py` `open_take`, called from `descent.gather.as_of_view`), which is the Yetzirah stage
(`modules/descent`), and in the exam runner at M2 and M3. `polar-axes.md` (f) had already said "Step 2
changes what the scoring stage of the tree does ... That is part of the decision."

**Corrected.** On the owner's statement 20, item 2, TC3-28 also amends:

- the **Beriah row**: reads "subject.* and the station's own answers"; writes "the station's own
  essence, its meeting values and its bookkeeping, in its own namespace; its readings are worked out by
  the station's own `readings.py`, scored alone, each time its vessel is opened, and stored nowhere";
- the **Beriah-to-Yetzirah boundary**: "snapshot(as_of) of the stored essence, opened through each
  station's `readings.py`".

**Where readings are now worked out.** In code, inside Yetzirah (the gather's as-of step) and inside the
runner (M2, M3). The council's reading, which is an inference: the work is still Beriah's, done at read
time. Each station's `readings.py` is that station's Beriah code. Yetzirah calls it when it opens the
vessel, and adds nothing to it. It rests on ruling 3's own words, "'World' is a property of a processing
stage, not of a module", so a stage can run when it is called. **Verdict: complies under a named
arrangement:** *Beriah's work is done when a vessel is opened; each station's `readings.py` is its Beriah
code, called from Yetzirah.* It goes to the owner with the other named arrangements (choice 6).

Two changes follow for others: `tree.json` `ruling.worlds` lists each station's `readings.py` under
Beriah's "where", and `audit.py`'s path table, which prints 4 Bet, 9 Resh, 21 Tzadi and 22 Qof as
"unoccupied", learns that the descent's routes carry worked-out readings on them (it counts feeds only
today). `audit.py` run today prints "INTEGRITY: OK" and "DESIGN ...: OK"; nothing in it checks these
points, so it would pass either way. Binah's assigned list in `tree.json` names `pas.normal_level`;
after C23 that key is kept as a reading, so that list stays right.

`essence.md` §0.1 is corrected to say the boundary contract changes.

### C3. Chokhmah keeps a pointer to the birth data, not a copy (corrects TC3-4 and TC3-16 item 3)

TC3-4 registered "the birth instant and latitude ... as Chokhmah bookkeeping", because "if the person
later corrects the birth time, the old take still says what it was computed for". The data-chain review
lists exactly those copies as duplicates ("Birth date, time, place, zone, UTC | `subject.birth.*`
(profile) | ... engine `--asof`-stamped copies in the Jyotish / Babylonian takes", "One source per
fact"). And TC3-11 rejects the same pattern for filled answers: "the store is append-only, so the
pointed-to observation never changes. An old take keeps the value it was scored with." That argument
holds for the birth data too. TC3-4 did not say so.

**Corrected.** Each chart take stores a **pointer to the `subject.birth` observation the engine ran on**
(its `observation_id`), as TC3-11 does for answers. When Chokhmah's vessel is opened, `open_take` looks
it up and puts the latitude into Chokhmah's essence, so the functions stay pure. The birth data reaches
Chokhmah on He, a ruled feed, so this delivery is on the paths. What the engine was given that is not a
Keter fact stays Chokhmah bookkeeping: the zone argument it ran with when that differs from the stored
zone (`engine_tz`), the ayanamsa, the Babylonian input level. With C22 (the period lists kept as
essence), no reading needs the birth instant any more; the frame angles and `babylonian.frame.lat` need
only the latitude. TC3-16 item 3 becomes "a pointer row for the birth observation each chart take ran
on".

### C4. The SOI-R norm position: data-chain finding 6 left the choice open (corrects TC3-9 and TC3-28)

TC3-9 said "The meeting itself is ruled: made once, at the take (data-chain finding 6)", and TC3-28
kept "finding 6 (the SOI-R norm position made once, at the take)". Finding 6 says: "**Smallest fix.**
Pick one: either insights reads `extra.norm` through the gather (the norm becomes a take-time fact, like
the scores), or `observe` stops computing it and norms are a read-time derivation only." Its "One source
per fact" row agrees: "the SOI-R take (`extra.norm`) or a read-time function, not both". The code took
the take-time option (`docs/ARCHITECTURE.md`, line 29: "since 2026-12-12"). That is an implementation,
not a ruling. The council used the claimed ruling to set aside the Sefer Yetzirah seat's read-time
option.

**Corrected.** Finding 6 is not a ruling, and TC3-28 no longer lists it. The options, weighed under
statements 19 and 20 (item 2):

- **(a) Stored at the take (today).** Three z values and four bookkeeping keys stored. Keter's birth date
  and sex reach Netzach off the paths until decision 4 (TC3-9's label: Bet, then Samekh). Outputs
  unchanged.
- **(b) A pointer, worked out on Tzadi.** The SOI-R take stores a pointer to the `subject.*`
  observations of birth date and sex it was scored with (none, if "About you" was not yet answered).
  The norm row, the z values and their bookkeeping are worked out on Tzadi from Netzach's answers and
  the looked-up facts, like C3 and TC3-11. Seven fewer stored values. Outputs unchanged, because the
  pointer fixes which observation was used, as the take-time copy does today. The delivery is the same
  as (a), off the paths until decision 4.
- **(c) Worked out at the gather.** Keter's facts and Netzach's answers already meet at Yesod on ruled
  routes (Bet and Resh; Tzadi), so no label is needed. But it is a value made at the gather from two
  namespaces, the same widening as POOL (choice 1). And outputs change where "About you" was entered or
  corrected after the SOI-R take: today the take keeps the row it was given (finding 6's own scenario).

Statement 19 lets a value be made where data "necessitates contact with other data". Whether a norm
position is that kind of contact, or a reading of Netzach with a looked-up fact, the owner's words do not
settle. **This goes to the owner** (choice 8). The design keeps (a), as the code does, until the owner
chooses. The corrections' own weighing, which is an inference: (b) fits statements 19 and 20 best and
changes no output.

### C5. The one-place rule is amended by statement 20, item 2 (corrects TC3-2, TC3-6 and choice 5)

TC3-2 rested on "Each fact has one place it is computed, at the stage where its inputs are settled, and
later stages read it" (`docs/ARCHITECTURE.md`, "The tree ruling"). The design does not do that. It works a
reading out again at every opening ("M1 and M2 are separate descents: each calls the same function on the
same stored essence, and neither stores the reading", `essence.md` §2.2). So the reading is computed at
each read, not once and then read. The owner's statement 20, item 2 ("sums of answers worked out where
they are read") is what changes this, not the old rule.

**Corrected.** Statement 20, item 2 amends the ARCHITECTURE.md rule. Old wording: "Each fact has one
place it is computed, at the stage where its inputs are settled, and later stages read it." It becomes:
**one function per reading, kept in the reading's home module, run whenever the vessel is opened, and
never stored.** TC3-28 lists the rule among the amended records. TC3-2's ruling stands on the new
wording: the function is called when a descent opens the vessel, once per descent, and the value leaves
by the home sphere's first channel.

Choice 5's second item is re-worded. If the owner meant that each output works out its own, the same
function would run in each output. Nothing would be stored either way. What speaks against it is no
longer the one-place rule. It is that Da'at and the letters read many readings before any output runs,
and that the relay and the gather would then have to carry raw answers down to Yesod.

TC3-6's reason against option C also cited the one-place rule. See C12.

### C6. Option A: the reason "it rises" is withdrawn (corrects TC3-6, "Why A deviates", point 1)

Point 1 said the answers "would rise. This is the rising the owner removed in statement 17." Statement 17
removed two rising feeds into the coordinate ("The two rising feeds are removed: SOI-R ... and Anima /
Animus", `tree-of-life.md`). It did not remove every rise to Da'at. TC3-3 allows readings to reach Da'at
as rising light, for measure. **Corrected:** point 1 is withdrawn. The objection is point 2: what would
rise to Da'at would be used to make a value, and Da'at's ruled work is measure. Points 2 to 4 are enough
for A to deviate. `essence.md` §8, option A row, is changed the same way.

### C7. The nine upper lines first meet at Tiferet only on the ruled routes; a meeting at Gevurah, weighed (corrects TC3-6, "Why B")

"The other nine use only spheres above Yesod. Their first meeting point is Tiferet" is true of
`tree.json` `ruling.routes`, not of the tree. From `polar-spec.json`: PEOPLE, EASE and FOCUS draw on Binah
and Gevurah, and FEEL on Binah, Chesed and Gevurah. The Ari tree has 6 Dalet (Binah–Gevurah), 15 Tet
(Binah–Chesed) and 2 Alef (Chesed–Gevurah) (`council/resolution.md` §3). On the tree, these four lines
could meet at Gevurah. **Corrected:** read "on the ruled routes". The corrections weigh the Gevurah
meeting here, as option E. No seat weighed it; this weighing is the corrections' inference:

- Dalet, Tet and Alef carry no ruled route for values. Each station's route is fixed
  (`council/resolution.md` §4.4). The first council proposed Dalet for "`pas.rf.primitive` → RAADS-R", and
  the architecture council deferred it: "no document says how RAADS-R would use it" (§4.2).
- Beriah's "each station's own namespace, scored alone" would be broken at Gevurah, and no ruling gives
  Gevurah a mixing role as the coordinate has at Tiferet.
- It serves 4 of the 15 lines. The other 11 still need Yesod: two places and two rules where one serves.

**Option E deviates.**

### C8. What the pool computes (corrects TC3-7 item 5 and choice 1)

TC3-7 item 5 said the pool "adds the shares and divides. It does not reweight, fill or change a share."
Choice 1 said "The gather gains one step (pool)." But item 2 makes each share carry what the placement
rule, the band and the one-sided flag need, so the gather must compute them. **Corrected.** For each
listed line, from the shares that reach it, the pool computes:

1. the sums across shares: the pulls, the number answered, the number the person could be shown, the
   squared pulls, and the answered items worded toward each pole;
2. the position P = (sum of pulls) / (number answered);
3. the spread of the pulls, from the sums and the squared sums, and the band h = 1.96 × spread / √n
   (`polar-axes.md` (c));
4. the placement test: placed only if at least half of the items the person can be shown are answered,
   and never fewer than 3;
5. the one-sided flag: every answered item worded toward the same pole;
6. coverage (answered out of shown) and the confidence figure coverage × (1 − h), floored at 0;
7. which shares were pooled (TC3-7 item 8).

It still does not reweight, fill or change a share. The owner ratifies this whole step.

### C9. What option B adds in worked-out values (corrects TC3-6)

The resolution answered "reduce derivatives" only on storage. From `polar-spec.json` (`axes[].spheres`),
the 15 cross-sphere lines need 2+2+3+4+3+2+4+2+2+3+2+3+2+4+2 = **40 shares**, each of six numbers (TC3-7
item 2): **240 numbers** worked out at every descent. On top come the **15 pooled positions**, each with
its band, flag, coverage and confidence. The **6 one-sphere lines** are worked out under both options.
Option A instead stores 15 positions per person and works out no shares. So: B stores nothing new and
works out 40 shares and 15 positions per descent; A stores 15 values and works out none of them. The owner
judges this against statement 19 (choice 1). `essence.md` §1.1 and §2.3 now count these in rows of their
own; they are not registry keys.

### C10. Stored meeting values go to the owner (corrects `essence.md` §0.6)

`essence.md` §0.6 read statement 20, item 2 as allowing a new stored value wherever data from different
spheres meets: the Borderline coordinate, Da'at's comparisons, divergences and ask-once record, the SOI-R
norm position, `symbol.active` and `insights.active`. It added "The council found this reading
compliant." No ruling weighed that reading against the owner's words. TC3-2 covers the passage, and TC3-17
only the word "mixing". **Corrected:** the sentence is removed from §0.6, and the question goes to the
owner as choice 5, item c.

### C11. Option A is held, not superseded (corrects TC3-24 and "Changes listed for others")

TC3-24 said `polar-axes.md` (h) item 6 "is superseded by this council". But choice 1 keeps A open to the
owner. **Corrected:** (h) item 6 is **found to deviate and held pending choice 1**. The changes asked of
`polar-axes.md` (g) and `polar-spec.json` `made_at` are made **only on ratification of TC3-6**. `essence.md`
§7 now reads "Da'at makes no polar position under option B".

### C12. Option C and the explorer's generated population (corrects TC3-6, "Why C deviates")

TC3-6 overruled two seats on a rule "about data [that] holds inside or outside the tree". Under §0.5,
"deviates" means the item does not fit the ratified tree, so that word was wrong for that reason. And with
C5 the one-place rule itself is amended to "one function, run wherever needed, never stored". The
explorer also has people with no descent: "The generated population for the explorer defaults to 313
people with seed 786" (`polar-axes.md` (h) item 18). They have no stored takes and no gather.

**Corrected.** Option C is split:

- **Real people, worked out in the explorer from the store.** Not a tree verdict. What stands against it:
  the explorer would bypass the as-of step and Da'at's gates that the gather applies, so it could show a
  position the person's own scene does not. If the explorer counts as an output of the tree, reading a
  person's answers into it from outside Yesod is also TC3-23's fault; no ruling says whether it does.
- **Generated people.** Nothing of the tree applies: there is no person, store or descent.

The question goes to the owner (choice 9), with the two seats' proposal (the same library function, used
by the explorer itself) as one of its options.

### C13. The self-harm flag is settled by statement 20, item 2 (corrects TC3-19 and choice 8)

The audit's only reason to call the flag doubtful was that its two answers are not stored with the take.
Statement 20, item 2 says sums of answers are worked out where they are read. **Corrected:** once step 0b
stores the two answers, the flag is worked out on Resh from Borderline's own two answers, at every
opening, whatever the gates decide, and the gather keeps raising it through closed gates, as the owner
ruled. Until then it is stored as now, and old takes keep theirs. Choice 8 becomes a notice to the owner.

### C14. Checks and refusals added without the owner's word (corrects TC3-2, TC3-11, TC3-16, TC3-18, TC3-25)

`CLAUDE.md`: "Never add rules, guardrails, restrictions ... to this project's documents or code unless the
project owner explicitly ordained them." The resolution sent one check (choice 7) to the owner but added
others itself. **Corrected:** every check and refusal is now listed under "For the owner", choice 7. Each
names the ordained rule it would enforce, or says it is new. Saying that a check enforces an ordained rule
is the corrections' reading of that rule, not something the owner said. None of them is added until the
owner says so. TC3-2 condition 2 (the purity test), TC3-11 (the check at the finish), TC3-16 items 4 and
5, TC3-18 ("Old versions stay callable") and TC3-25 (the export's block dropped on read-back) are held
until then.

### C15. "Ten stations occupied": Keter's arrangement re-worded (corrects TC3-28)

`tree-of-life.md` §6, verdict 1: "Ten stations occupied | complies under a named arrangement (inputs
counted as Keter)"; §3.2: "Only if the inputs are counted as Keter." TC3-1 moves the answer sheets out of
Keter's record. Keter keeps the givens: the "About you" answers and the birth data. They are still
inputs, so the verdict still holds. Its name becomes **"the subject's givens counted as Keter"**. The
re-wording is added to TC3-28's amended records; the change to `tree-of-life.md` is listed for others.

### C16. TC3-1 rests on statement 20, item 2 (corrects TC3-1 and TC3-28)

TC3-1 and TC3-28 cite "the owner's statements 16 and 20 (item 2)". Statement 16 was said "on point 3 of
the reply (registering the values held outside the registry)" (`docs/VISION.md`). It is not about where
answer sheets are kept, and `polar-axes.md` (f) step 2 used the same thought to argue the opposite.
**Corrected:** the amendment rests on statement 20, item 2 alone. Statement 16 is cited only as support,
with what it was said about.

### C17. TC3-21 marked as an inference (corrects TC3-21)

TC3-21 said "The arrangement rests on the four-worlds ruling (every station has work in the input
world)". Ruling 3 rests on EC 1:2 seg. 5 ("every world has in it ten specific sefirot"). On feedback it
says: "retakes, explanations and journal entries re-enter as new atzilut observations" (`tree.json`
`ruling.worlds.feedback`). **Corrected:** the step from "a station has work in every world" to "Binah may
choose its own next questions from its own stored answers" is the council's inference. Why M3 is not a
later stage writing into an earlier one, also an inference: it writes nothing. It reads Binah's own
reading of Binah's own stored answers, made inside Binah, and it chooses which of Binah's questions are
shown. The new answers then re-enter as a new Atzilut observation, as the feedback clause says. The
data-chain review still lists the read as a backward edge ("Vessels (9) → exam path (2)"). The owner's
rule "no later stage writes into an earlier one" may cover a read like this; the owner decides (choice 6).

### C18. The earlier warning against a merged average (corrects TC3-6, "Why B")

The architecture council's Lurianic seat wrote: "Holding together is not merging. EC 9:8 ... The
opposite error, a merged average, loses the faces. So the relay holds each namespace intact"
(`architecture-council/lurianic-scholar.md`, lines 33 to 36). Option B is an average across namespaces.
The resolution did not mention it. **Corrected, with the council's reading (an inference that rests on
the third council's Lurianic seat, lines 321 to 324):** a pooled position does not replace or merge any
namespace. Every namespace still reaches Malkhut intact, the shares are named, and the gather records
which shares it pooled, so Malkhut can still see where each part came from. The faces are kept beside the
new value.

### C19. Quotation and change-list errors (corrects "Changes listed for others" and `essence.md` §0.4)

`essence.md` §0.4 quoted the audit as "off-tree (Da'at is not on the 22 paths)". `audit.py` prints
"off-tree (Da'at is not one of the 22 channels; it sits on the Keter-Tiferet line)". Corrected there. The
change list asked for "the as-of step re-worded (TC3-15)" in `tree.json`. The words "call each station's
registered as-of reader" are in `architecture-council/resolution.md` §2.3 (line 123), not in `tree.json`.
**Corrected:** §2.3 needs the re-wording; `tree.json`'s AS-OF step needs a sentence added ("each take is
opened through its station's `readings.py`, which works out the dated readings for the as-of date").

### C20. Da'at's session results are kept twice today (corrects TC3-12 and TC3-25)

TC3-12 required that combining sessions and appending an explanation "work from the stored comparisons
alone", and TC3-25 said the runner's answer table is "read by nothing downstream after the finish". Both
are untrue of the code. Each finished session's whole check result is kept in the runner's
`exam_session.consistency` (`server/examrunner/app.py`, finish): comparisons, divergences, scores and
`extra.filled_responses`, a copy of every answer. Every later finish combines these runner copies
(`_checks_around`), every explanation edits and re-combines them (`explain`), the runner's follow-up
prompts read them (`runner.follow_ups`), and the export copies every runner answer into `exam_sessions`.
`combine()` also copies the latest check's `extra`, `filled_responses` included
(`modules/consistency/check.py`).

**Corrected.** The profile is the one source. Each session's own check result (its comparisons,
divergences and ask-once record) is stored as that session's Da'at record in the profile, without
`filled_responses`. An explanation appends a new record for that session. The combined consistency is
worked out on Bet, by today's `combine()`, from the latest record of each session in finish order. The
runner's copy is no longer read: the finish, `explain` and the follow-up prompts read the profile. Whether
the export's `exam_sessions` keeps the runner's answers is listed for the owner as a copy (choice 7).

### C21. The PAI-BOR answers are answer rows (corrects TC3-13)

TC3-13's precision listed "the 24 PAI-BOR answers" among essence stored as keys. `borderline.features.*`
are not plain answers: they are reversed where keyed and rescaled, and when PAI-BOR was not taken
features 1, 4, 5 and 10 are means of DSM and Bollas answers (`modules/borderline/scorer.py`
`score_features`). One key cannot be both. And `essence.md` §1.2 rejects answers kept as registry keys.
**Corrected:** the raw PAI-BOR answers are answer rows, like every other questionnaire's, and the 24
features are readings worked out on Resh. An old take's stored feature is read as stored.

### C22. Old takes, dated readings and the period lists (corrects TC3-14, TC3-15 and TC3-4)

TC3-14 said "A stored reading of an old take is that take's one source and is never replaced." For the
Jyotish running periods that freezes a date: today an old take is re-read for the as-of date
(`descent/asof.py` `jyotish_at`); at 2028-06-01 an old sample take gives `jyotish.sade_sati_phase` "none",
while the frozen rule would keep "setting (2nd)" (`verify/asof_old.py`). And the period lists cannot be
rebuilt exactly: rebuilt from the Moon and the birth instant they differ from the engine's by 1 or 2 days
(`verify/jy_asof.py`, `jy_md.py`), and on 2026-07-16 and 2026-07-17 that changes the running period
(`jy_boundary.py`).

**Corrected.** (1) A stored reading that depends on the date (`jyotish.mahadasha`, `antardasha`,
`pratyantardasha`, `sade_sati_phase`, `dhaiya`, `pratyantardasha_window`) is the take's value on its own
reference date only. For any other as-of date it is re-read from the lists, as `asof.jyotish_at` does
today. (2) The engine's three period lists are Chokhmah's essence: they come from the engine run, which
TC3-4's own test allows. The running periods are still worked out on Chet from them.

### C23. Takes, answer sets and raters; the essence across sessions (corrects TC3-14 and TC3-22)

Four findings against the code (`verify/pas_cross.py`, `pas_nl_drop.py`, `pas_supp_main.py`, and the
completeness cases) show that "the latest complete set of answers per instrument" would change outputs:

- today a later PAS take replaces the earlier one; Wechsler outranks PASQ only inside one session.
  Under the design's rule a Wechsler session followed by a PASQ-only session gives `pas.formula`
  "8.9(I+u+cFccAuu+)" and `pas.stress` 0.2361 where today gives "(E+o?Ru?U+c?)" and 0.4445;
- `pas.normal_level` is read by `pas/supplement.py`; dropped, a later pasqc session writes the
  modification readings over a Wechsler take;
- a supplement-only PAS observation, or an observer's observation, filed as a take becomes the module's
  current take: `clarity.pas` falls from 0.7612 to 0.6026 on the sample;
- "complete" changes AACS (today 5 of 6 suffice), a QCAE retake with a skipped item (today the subscale
  is simply absent), and observers (today the mean over every rater of the take's session).

**Corrected.** The essence rule is today's rule, read from the profile (`essence.md` §5 states it in full):
the current take is the latest observation of role `take`; answers given in a session with no take of
their sphere (PAS supplements, perspective under arousal) and observer answers are kept on observations
of role `responses`, which the store already has, and never become the current take; carry-over across
sessions happens only where today's pipeline does it; PAS is replayed through today's scorer in order.
`pas.normal_level` is kept as a reading. TC3-22 is amended to "answer rows on an observation of role
`responses` whose `rater` is the observer, linked to the take of its session".

### C24. The ask-once record covers only ask-once overlaps (corrects TC3-11)

TC3-11 planned a check that the pointer and `consistency.asked_once` agree for every fill. With "About
you" giving sex at birth and gender identity, `asked_once` holds one record (RAADS-R `cover.gender`
derived from Anima / Animus `gender_identity`) and none for the two Anima / Animus routing fills
(`verify/askonce.py`). **Corrected:** `asked_once` covers only fills made through the consistency
registry's ask-once overlaps; "About you" fills are not in it. If the owner wants the check (choice 7),
it compares only those fills and follows a pointer chain (`cover.gender`, then Anima / Animus, then
"About you") to its first stored answer.

### C25. What the coordinate is handed, and the scorer bodies (corrects TC3-20 and TC3-2)

TC3-20 hands `score_borderline` "an opened view". `borderline/feeds.py` `flatten` expects
`{"modules": ...}` and reads anything else as flat keys; `as_of_view` returns `{"blocks": ...}`. Handed
as it is, every feed would be empty (an inference from the code, not run). **Corrected:** M2 hands a
snapshot-shaped document, `{"modules": {m: {"observation", "values"}}}` for the five spheres, with the
worked-out readings in `values`. The `jyotish.dasha` feed then records the running periods of the finish
date, not of the day the chart was entered; that feed is recorded only, so the coordinate does not change,
but its feed record can. That difference is listed before the comparison runs.

TC3-2 said the bodies of the reading functions already exist. Two do not pass the purity it asks for:
`raadsr.scorer.score` imports Da'at's consistency check and registry to fill item 68 from QCAE 7, and
`borderline.scorer` imports `feeds`, whose `computed()` works out `pas_stress`, `autistic_overlap` and
`qcae_signature` from feed values, a second place each is made. **Corrected:** `raadsr/readings.py` calls
the subscale code (`raadsr/key.py`, `signals.py`) on an essence whose pointers are already resolved;
`borderline/readings.py` does not import `feeds`; `feeds.computed()` is used only for a feed whose state is
"fixed" (a stated value, not a home module's reading), at the coordinate.

### Findings that change only the design

These are corrected in `essence.md` and, where a row was wrong, in `derived-keys.md` and its tables:
`consistency.score.paibor` was made and read but outside the audit (now a row, worked out on Bet); the
store's SQL views and query tool name readings that stop being stored; the prototype screen reads raw
takes; earlier takes lose their side blocks and answers through an export and back; AACS takes would be
refused once they store only answers; nine table rows had wrong "made from" or readers; the descent's test
file holds 10 keys the design drops at opening; the cost of working readings out at each gather.

---

## Changes made in this resolution

- `docs/audit/tree-council-3/resolution.md` (this file) and [`rulings.json`](rulings.json).
- [`docs/design/essence.md`](../../design/essence.md) is amended to comply with every ruling. Each
  changed section is marked "as ruled, TC3-n". "Questions for the council" is replaced by "What the
  council ruled", which points here.

- After verification (2026-12-13): the section "Corrections after verification" here, the
  `corrected_by` marks and corrections C1 to C25 in `rulings.json`; `essence.md` corrected and ending in
  a build plan; the audit's table and `derived-keys.md` corrected where rows were wrong.

## Changes listed for others (not made here)

These files were outside this task. Corrected after verification (C1, C2, C5, C11, C15, C19).

- **`docs/design/polar-axes.md`:** (f) step 1, the three readings placed at Tiferet (TC3-24); (f) step 2
  and its table: the answers in Keter's record (TC3-1), the self-harm flag worked out on Resh from
  Borderline's own two answers, not at the gather (TC3-19, C13), and Da'at holding the 15 positions
  marked "found to deviate, held pending choice 1" (C11); (h) item 3 marked superseded (TC3-24); (h)
  item 6 marked "found to deviate, held pending choice 1", not superseded (C11); (g) and (h) item 6, the
  6 one-sphere lines named under their home namespaces (TC3-8); (h) item 17, the print through the
  gather (TC3-23); (h) item 18, the generated population as the owner's choice 9 (C12). **Only on
  ratification of TC3-6:** (g) rewritten for option B at Yesod, with the share contents, everything the
  pool computes (C8), the count of 40 shares (C9) and the reasons of TC3-6 as corrected (C6, C7, C18);
  (h) item 6, the record `polar` at Yesod and the closed-gate question passed to the owner (TC3-7,
  choice 2); `polar-spec.json` `axes[].made_at`, which reads "Da'at (cross-sphere)".
- **`modules/structure/tree.json`:** `ruling.worlds`: the Atzilut "writes" (TC3-28), the Beriah "reads"
  and "writes", the Beriah-to-Yetzirah boundary, and each station's `readings.py` under Beriah's "where"
  (C2); the Keter placement note (TC3-28); the AS-OF step of `ruling.gather_contract` gains a sentence
  (C19); a named edge kind for Da'at's reads (systems seat, departure 9); a pointer edge for the birth
  observation on He (C3). Only if the owner ratifies TC3-6 and confirms choice 5a: a POOL step in
  `ruling.gather_contract` and the pooled namespace at Yesod in `ruling.namespace_stations`.
  **`modules/structure/audit.py`**: the path table shows the descent's worked-out readings on 4 Bet,
  9 Resh, 21 Tzadi and 22 Qof (C2); the pooled namespace, only on ratification; the checks of choice 7,
  only on the owner's word.
- **`docs/audit/architecture-council/resolution.md` §2.3**, step 1: "call each station's registered as-of
  reader" re-worded to "open each take dated on or before the as-of date through its station's
  `readings.py`" (TC3-15, C19).
- **`docs/ARCHITECTURE.md`**, "The tree ruling": the one-place sentence replaced by the amended rule
  (C5); the SOI-R norm position as a stored value (TC3-9), pending choice 8; line 32, "the one mixing
  point", gains "at Tiferet" only if the owner confirms choice 5a (C1). The same for
  `docs/system-map.html` line 488, `docs/modules/borderline.md` line 231 and `docs/audit/tree-of-life.md`
  line 243 (C1).
- **`docs/audit/tree-of-life.md`** §6 verdict 1 and §3.2: "inputs counted as Keter" becomes "the
  subject's givens counted as Keter" (C15).
