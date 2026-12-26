# Position of the systems designer

Third Tree of Life council, 2026-12-13. The matter is `docs/design/essence.md` ("Each sphere keeps
its essence; what is made from it is worked out at the passage"), with `docs/design/derived-keys.md`
behind it and section (g) of `docs/design/polar-axes.md`. The other seats are
[`lurianic-scholar.md`](lurianic-scholar.md) and [`sefer-yetzirah-scholar.md`](sefer-yetzirah-scholar.md).
I did not read them before writing this, so that this seat stays its own. The chair's reconciled
ruling will be `resolution.md` in this folder.

This is the seat that sat as the systems designer in
[`../tree-council-2/systems-designer.md`](../tree-council-2/systems-designer.md) and as the data /
systems architect in [`../architecture-council/data-systems-architect.md`](../architecture-council/data-systems-architect.md).
I hold to what it ruled there:

- "World" is a property of a stage, not of a module: "Jyotish has work in all four: the birth data
  (Atzilut), the chart computation (Beriah) ..." (tree-council-2 seat, §3).
- The boundaries between worlds are the existing contracts: a stored observation, then
  `snapshot(as_of)`, then the gathered set on Tav (same, §3).
- Inputs below Keter: "An answer sheet is handed to its scorer; it is not a value that descends."
  If drawn at all, "a label with its own kind (`input`), never as a hop through the relay"
  (architecture seat, Question 1b).
- The as-of re-read of Jyotish "belong[s] to Chokhmah": "an as-of reader registered by the Jyotish
  station ... that the gather's as-of step calls" (architecture seat, §1.4 item 2).

My ground is the data: one source per fact; no later stage writes into an earlier one; nothing
measured sits outside the registry; every reading lives under the module whose data it comes from;
old stored data stays readable.

**What I read.** `docs/design/essence.md` (all of it); `docs/design/derived-keys.md` (the sections on
what a take stores, where each key is made, what can be reduced, the doubtful keys and the judgement
calls); `docs/design/polar-axes.md` sections (c), (f), (g) and (h) as they stand today (another
workflow is editing that file); `docs/audit/tree-of-life.md` (ratified decisions, §6, the two notes
added 2026-12-12); `docs/audit/tree-decisions-explained.md`; `docs/audit/council/resolution.md`
§2 to §4; `docs/audit/tree-council-2/` (resolution and my seat); `docs/audit/architecture-council/`
(resolution and my seat); `docs/audit/data-chain/review.md`; `docs/ARCHITECTURE.md` (the tree
ruling section); `docs/VISION.md` statements 15 to 20; `modules/structure/tree.json` (`meta`,
`daat`, `ruling`); `modules/structure/audit.py` (`route_for_key`, `verify_design`); and, to check the
design's claims about the code, `modules/descent/gather.py`, `legacy.py` and `asof.py`,
`modules/profile/uprofile/ingest.py` and `store.py`, `modules/consistency/check.py`,
`modules/raadsr/scorer.py` and `server/examrunner/pipeline.py`. I did not read or run
`modules/polar`.

**What I ran.** `python3 modules/structure/audit.py`. Today it prints "INTEGRITY: OK" and
"DESIGN (ruling.design_edges, routes, namespaces, proposals): OK"; 8 of the 22 channels carry a
feed; 46 edges are off the paths (19 in tracked documents); `ruling.design_edges` has 36 edges.

---

## 0. The tree the project follows, as ruled

Nothing in this section is mine. It is what the project's files rule.

**Tradition and arrangement.** "The tree is the Lurianic (Ari) tree. Kircher's tree, chosen first, has
been replaced" (`tree-of-life.md`, "Ratified decisions" 1; `council/resolution.md` §0;
`tree.json` `meta.arrangement` = `"ari"`). Its 22 channels follow Pardes Rimonim 7:1 (the editor's
figure), with "No line from Netzach or Hod to Malkhut" (Pardes 7:3) and the two crossing diagonals
Chokhmah–Gevurah and Binah–Chesed (`council/resolution.md` §3, "What is sourced, and what is
derived"). The mothers are on the 3 horizontals, the doubles on the 7 verticals, the simples on the
12 diagonals (same table). The letter on each line is derived by rule from the order of Sefer
Yetzirah, not read from a source, and every path keeps `letter_derived: true`
(`tree-council-2/resolution.md`, ruling 2). The doubles take the Short / Long planets: Bet Saturn,
Gimel Jupiter, Dalet Mars, Kaf Sun, Peh Venus, Resh Mercury, Tav Moon (`council/resolution.md` §0,
decision 2).

**Which sefira holds which module** (`council/resolution.md` §2.1, ratified as is by
`tree-council-2/resolution.md` ruling 1; `tree.json` `ruling.namespace_stations`):

| Sefira | Holds |
| --- | --- |
| Keter | the `subject.*` input record ("birth data, Wechsler scores, answer sheets, chat and journal exports", §2.1) |
| Chokhmah | Jyotish, with the Babylonian reading beside it |
| Binah | PAS |
| Da'at (uncounted, "ten and not eleven", SY 1:4) | the consistency check and the fidelity metric |
| Chesed | QCAE |
| Gevurah | RAADS-R |
| Tiferet | Borderline, and the Tiferet relay |
| Netzach | SOI-R |
| Hod | chat and journal intake |
| Yesod | Anima / Animus, AACS, and the Yesod gather |
| Malkhut | the scene, the write-up, the insights |
| the vessels | the Universal Profile store: "one namespace per station, never merged" (not a station) |
| the letters | the symbol lexicon, on the paths |

**Paths and the direction of data.** Data moves down. "Malkhut receives shefa only through Yesod"
(Pardes 7:3), so Malkhut's one inlet is the Yesod gather on path 10, Tav (`council/resolution.md`
§4.4; `tree.json` `ruling.malkhut_inlet`). Each station's values descend a fixed route
(`ruling.routes`): Keter and Da'at by 4 Bet then 9 Resh; Chokhmah by 14 Chet then Resh; Binah by
16 Yod then Resh; Chesed by 17 Lamed then Resh; Gevurah by 18 Nun then Resh; Tiferet by Resh;
Netzach by 21 Tzadi; Hod by 22 Qof; Yesod is at the gather; then all by Tav. The relay "forwards
every upper namespace intact, never merged" (§4.4) and does "No gate, no merge, no arithmetic"
(`architecture-council/resolution.md` §2.3). The gather "applies the as-of date and the module gates
... It records each key's route" (§4.4). "A module writes only its own namespace, its vessel"
(§4.4, "Writes"). The owner removed the two feeds that rose against the descent (SOI-R on Samekh,
Anima / Animus on Resh), and "Resh keeps the descent from the relay to the gather"
(`tree-of-life.md`, second note added 2026-12-12; VISION statement 17).

**The four worlds.** "Each world is a stage of the pipeline and a whole tree: every station has work
in every world (EC 1:2 seg. 5, read)": Atzilut the input, Beriah the scoring, Yetzirah the
composition (Da'at, letters, relay, gather), Assiah the output (`tree-council-2/resolution.md`,
ruling 3; `tree.json` `ruling.worlds`).

**Da'at.** It sits on the Keter–Tiferet line, Bet (`council/resolution.md` §2.1, §2.2). Its basis:
"Da'at is the first king, through which mayin nukvin rise (EC 9:1)" (`tree.json`
`daat.ratified.basis`). It is the screen: "The masach is the consistency check at Da'at ... Clarity
is the screen's output" (§4.2). It changes measure, not values: "Text evidence changes the *measure*
of a vessel (fidelity, consistency), never another station's value"
(`architecture-council/resolution.md` §5.6). Its reads are off the 22 paths; `audit.py` reports
them as "off-tree (Da'at is not one of the 22 channels; it sits on the Keter-Tiferet line)".

**The verdict words.** No file defines them. From how `tree-of-life.md` §6 uses them (my inference,
the same as `essence.md` §0.5): **complies** means it fits the ratified tree as it stands;
**complies under a named arrangement** means it fits only if a stated reading is adopted, and the
reading is named so the owner can accept or refuse it (example: "Ten stations occupied: complies
under a named arrangement (inputs counted as Keter)"); **deviates** means it does not fit, and the
evidence says what is missing (example: "Feeds off the paths: deviates, 26 edges").

---

## 1. The fifteen questions

### Q1. Answers kept in each sphere's own vessel

**Verdict: complies under a named arrangement:** *the answer sheet is each station's Atzilut work.*
It is delivered to its scorer as an input and kept in that station's vessel. Keter's `subject.*`
record keeps the givens that no single station scores (birth data, the "About you" answers).

**Reason.** The four-worlds ruling makes "world" a stage that every station has, and my seat's own
example puts "the birth data (Atzilut)" inside Jyotish's work (tree-council-2 seat, §3). The
boundary from Atzilut to Beriah is "a stored observation" (`tree-council-2/resolution.md`, ruling 3).
An answer row on the station's own take is exactly that. On the data, option A gives each answer
one stored home, filed under the sphere whose readings use it. That keeps "every reading under the
module whose data it comes from": the reading and the answers it is made from sit in one vessel, and
the reading function needs nothing from another vessel. Option C (all answers in Keter's record)
would make every reading below Keter depend on another vessel, over the input deliveries that the
tree draws off the paths today (decision 4 is open). It would also leave Binah, Chesed, Gevurah,
Netzach and Yesod with nothing of their own. The owner's statement 16 ("those values need to go with
the correct module to comply with the sefira") points the same way.

**Why it needs a name.** The placement table names "answer sheets" among Keter's occupants
(`council/resolution.md` §2.1). Option A changes how that row is read. That is the owner's to
accept. Two further things then follow for the tree to tell the truth:

- the five input edges `audit.py` lists off the paths (input to QCAE, RAADS-R, SOI-R, Anima /
  Animus and the intake) stay listed until decision 4 is taken. If they are drawn, it is as `input`
  labels and never as a hop through the relay, as my architecture seat ruled;
- `polar-axes.md` (f) step 2 and (h) item 3 record the opposite choice (answers in Keter's record)
  as "decided by delegation". If both designs are built, each answer has two homes. One of them has
  to give way (see departure 5).

### Q2. The passage is the home station's exit channel

**Verdict: complies**, with two conditions.

**Reason.** The first path of a station's route is where its data leaves its sphere, so that is the
plainest reading of "transformation sphere to sphere ... upon the descent". On the data it gives one
function and one place per reading. That ends the two duplicate computations the data-chain review
found (running periods, finding 3; the SOI-R norm position, finding 6). The relay stays free of
arithmetic, because it receives values already worked out.

**Condition 1: purity is tested, not only labelled.** The registry row will say "passage: path 17",
and the check in §4.4 ("its path is the first channel of the home station's route") will pass by
construction. That check does not show that the function reads only its own sphere. What would show
it is a test that `work_out` is handed an `Essence` for its own module and nothing else, and that a
`readings.py` imports no other station's module or the store. Shared tables such as
`modules/soir/norms.json` or the polar key are allowed, as reference data.

**Condition 2: a reading does not change after the fact.** See departure 4. A worked-out reading of a
new take is computed again at every descent. If the formula in `readings.py` changes, past readings
change with it. §1.4(a) of the design rejects re-running the chart engine for exactly this reason
("an old reading would change after the fact"). The same care is needed for questionnaire readings.

### Q3. Da'at reads opened vessels

**Verdict: complies.**

**Reason.** Da'at's direct reads of the vessels are already ruled lawful: in my architecture seat's
table, Da'at "reads vessel metadata, `consistency.*`, values for retest and cross-checks ... a
station step, so its direct vessel reads are lawful". The council ruled it the masach (§4.2) and the
place "through which mayin nukvin rise" (EC 9:1, `tree.json` `daat`). A value worked out from
Netzach's, Hod's or Yesod's essence is the same value whether it is read by Da'at for measure or
carried down Tzadi, Qof or Tav. It is computed once, at the opening, so Da'at reading it creates no
second source. What Da'at writes from it is measure only (`clarity.*`, gates), as
`architecture-council/resolution.md` §5.6 requires.

**One point of wording** (departure 9): for Yesod's readings the design names the passage "Tav", the
channel into Malkhut. Da'at then reads a value labelled as being on Malkhut's inlet. The label should
mean "the channel the reading leaves by". The time it is worked out is the opening of the vessel,
before Da'at runs. That is what §2.2 describes, but §2.3 does not say so.

### Q4. The chart engines' essence is the sky's first readings

**Verdict: complies**, with one condition.

**Reason.** The test in §1.4(b) is a data test, and a good one: a value is essence when it cannot be
rebuilt without the ephemeris, so nothing stored can change when a newer ephemeris arrives. Option
(a), the birth data alone, would make every chart reading depend on a driver and files that Malkhut
does not have, and old readings could move. It would also, in my inference, take from Chokhmah the
work the four-worlds ruling gives it: the chart computation is Chokhmah's Beriah work (my
tree-council-2 seat, §3). What that computation yields is what Chokhmah received.

**Condition: the input the engine ran on must be registered.** Three of the worked-out readings need
the birth instant or latitude: the period lists (`jyotish.periods.mahadasha` is made from the Moon
"+ birth instant"), the frame angles, and `babylonian.frame.lat`. The design reads them from the
take's side block (§2.3). That is a value read but not registered (against statement 15). It is
also a copy of Keter's birth data used as a source: the data-chain review lists "engine
`--asof`-stamped copies in the Jyotish / Babylonian takes" beside `subject.birth.*` as a second home
for the birth facts ("One source per fact" table). What would comply: register the engine's input as
Chokhmah bookkeeping, named as what it is ("the moment and place this chart was computed for"),
read only by Chokhmah's own functions. Then it is a record of the take, not a second birth record.
If the person later corrects the birth time, the old take still says what it was computed for.

### Q5. Hod's essence is the counts of the page

**Verdict: complies under a named arrangement:** *the page's first readings are Hod's essence.* The
entries stay in Hod's working store, which nothing downstream reads, as the runner's answer table
will be for the questionnaires.

**Reason.** Statement 15 asks that nothing measured sit outside the registry. Making the entries the
essence would put the essence itself outside the registry (§1.5(a)). The 20 counts that cannot be
rebuilt from other counts are registered and stay. The two spans worked out on Qof and the six
restating counts removed follow the same rule as every other sphere. It needs a name because the
counts are themselves made from the entries. The design is choosing where the essence begins, and
the owner should know that.

**For later.** The planned text analysis (`intake.evidence.*`, `architecture-council/resolution.md`
§5.4) is made by a language model. It cannot be rebuilt exactly, so by the same test as the charts
its outputs would be essence and stored, never worked out.

### Q6. Where the 15 cross-sphere polar positions are made

**Verdict.**

- **Option B** (shares worked out on each exit channel, pooled at the Yesod gather, nothing stored):
  **complies under a named arrangement:** *the gather pools the shares, as the union where all
  routes meet.* This is a widened gather, and it is my recommendation.
- **Option A** (made once at Da'at and stored): **deviates.** A widened Da'at would mend only half
  of the fault.
- **Option C** (tool only) **deviates** as a home for the positions. As a reader of B's positions,
  the tool is fine.
- **Option D** (Tiferet, Keter, stored shares): **deviates**, all three.

**Why A deviates, on the data.**

1. *It is a rising edge.* The positions on lines that use SOI-R, the intake or Anima / Animus
   answers would carry Netzach's, Hod's and Yesod's data up to Da'at and then down Bet, Resh and Tav.
   The owner removed two feeds for exactly this, a feed "rising from Netzach to Tiferet against the
   descent" and one "rising from Yesod to Tiferet" (`tree.json` `removed_feed` notes; statement 17).
   Da'at sits above Tiferet, so this edge rises further.
2. *The route stamp would be false.* `audit.route_for_key` assigns a route by the key's first name
   segment (`ns = key.split(".", 1)[0]`). A `polar.*` key filed at Da'at would be stamped
   "Bet, Resh, Tav" although half its answers never passed Bet. The audit would then report a
   lineage that is not true.
3. *It stores a value whose inputs live in other vessels.* That is a cache. It goes stale whenever
   an answer arrives other than through a finish that rewrites it. `polar-axes.md` (c) says "the
   daily cards move positions as they arrive", and the design does not say where daily-card answers
   are stored. Every stale stored position would be a second source beside the answers.
4. *It is a value, and Da'at's ruled work is measure* (§5.6). `polar-axes.md` (g) says so itself
   ("widens its ratified assignment"). The owner could widen Da'at. That would cure point 4 only.
   Points 1 to 3 would remain.

**Why B complies, and what it needs.**

- *On the tree:* every route meets at Yesod, and only there. Netzach's Tzadi, Hod's Qof and the
  relay's Resh first meet at the gather (`ruling.routes`). The project's own reading of the texts
  puts the union there: "Yesod receives them all and bestows into Malkhut" (Pardes 8:26) and Yesod
  the *shoshvin* (Pardes 8:23), both confirmed in `council/resolution.md` §1 and §4.1. A line that
  uses only upper spheres could first meet at Tiferet. But Tiferet's mixing is the coordinate's
  alone (statement 17), and the relay merges nothing, so those lines pool at Yesod too. One rule
  serves all 15.
- *On the data:* nothing is stored, so nothing goes stale. Each answer stays in its vessel and is
  counted once. Each share is a reading of one sphere and descends on that sphere's route. The pooled
  position is made in one place per descent. The audit stays truthful: a pooled key filed at Yesod
  is stamped Tav, which is where it is made, and each share keeps its own route, which is where its
  data came from.
- *The arrangement to name:* the gather contract does no arithmetic today (`tree.json`
  `ruling.gather_contract` has steps AS-OF, GATES, ROUTE, MEASURE, NO EXTRA, BOTH CHARTS, LETTERS,
  REFUSE, and no combining step). B adds one step, POOL. "It never combines two values into one"
  (`docs/design/dimensionality.md`) describes today's code; it is not a ruling, so it does not stand
  against B.
- *Conditions B must meet* (departures 2, 3 and 12):
  1. each share is named in its home's namespace and computed by its home's `readings.py`, which
     may call the polar rule and key as a library. The design's own §3.1 says `readings.py` is "the
     only place a reading of that namespace is computed", and §8 has the shares computed "by one
     function in `modules/polar`". Those two statements must be reconciled;
  2. a share carries what the pooling and the per-line rules need: the sum of pulls, the count
     answered, the count shown (for "half the items the person can be shown, at least 3") and the
     sum of squared pulls (for the band). Otherwise the gather cannot apply the rules of
     `polar-axes.md` (c) without reading answers;
  3. a closed gate removes a share. Then a position silently rests on fewer spheres. The gather
     should record which shares it pooled, and the owner should rule whether a position with a share
     withheld is shown;
  4. an answer filled under ask-once must not count in two shares (see Q10);
  5. the registry needs a place for a value made at the gather. Its `held` values are only
     `stored`, `passage` and `removed`, and a `passages` row has one home (§4.1, §4.2).
     `tree.json` needs the pooled namespace in `ruling.namespace_stations` at Yesod. There is no
     `polar` entry there today.

**C.** If the tool reads each sphere's answers straight from the store and computes positions itself,
that is a second way of making the same value, beside whatever the descent does. Readers would drift
apart, which is the fault the design rejects in §2.1. If the tool calls the descent per person and
reads the pooled value, it is a reader of B and needs no ruling of its own.

**D.** *Tiferet:* statement 17 keeps the coordinate as the only mixing at Tiferet, and SOI-R and Anima
/ Animus no longer rise to it. *Keter:* it holds givens and no module, and reaching down to Netzach
or Yesod from Keter would rise against the descent. *Stored shares:* a reading stored inside a
sphere, against statement 20 item 2, with the same staleness as A.

### Q7. The 6 one-sphere polar lines as readings of their sphere

**Verdict: complies**, with one condition.

**Reason.** MF, DRAW and FACE use Yesod's answers only, SEX Netzach's, and SENSES and MANNER
Gevurah's (`polar-axes.md` (g)). They meet no other data, so they are readings like any sum.

**Condition: their keys must carry their home's namespace.** A single `polar.*` namespace cannot be
held truthfully by one station. MF would sit at Yesod and SENSES at Gevurah. `route_for_key` stamps
by the first name segment, so one of them would be given a false route. What complies: the 6 are
named under their home (for example `raadsr.polar.senses`, `soir.polar.sex`, `anima_animus.polar.mf`)
and computed by the home's `readings.py`. Only the 15 pooled positions take a namespace of their own,
at Yesod.

### Q8. The SOI-R norm position

**Verdict: complies under a named arrangement:** *inputs below Keter recorded as `input` labels
(decision 4, option A), SOI-R's being Bet then Samekh.* Both hops run downward: Keter to Tiferet,
then Tiferet to Netzach. Without that arrangement it stays an off-path input delivery, which
`audit.py` reports truthfully ("about_you (keter) -> soir (netzach)").

**Reason.** On the data it already complies. The data-chain review ruled the position made once, at
the take (finding 6), and `docs/ARCHITECTURE.md` records it so: "the SOI-R norm position is computed
at the take (Netzach)". The row it was read from (sex, age group, outside the table, refused) is
kept as bookkeeping, so the stored value says what it was made from. The one open matter is the
drawing of Keter's read. My architecture seat would leave it off-path and accepts a label only of
kind `input`, never a hop through the relay. Samekh used downward, as a label, does not bring back
the rising SOI-R feed the owner removed. Decision 4 is still open (`tree-decisions-explained.md`).

### Q9. A Borderline re-score as key observations

**Verdict: complies**, with one condition.

**Reason.** `Store.append_keys` (`modules/profile/uprofile/store.py`) writes into the Borderline
namespace only. The writer is Borderline's own scorer, acting because what descends to Tiferet
changed. That is a descending trigger and a write into Tiferet's own vessel, so it fits "a module
writes only its own namespace". It keeps the fix for data-chain finding 1, and it is the pattern that
review recommended for consistency (finding 2). The take holding the answers stays current, so no
answer is copied.

**Condition.** The stored coordinate must record which take of each feed sphere it read, and the
version of each reading function it used. Otherwise, once those readings stop being stored, the
coordinate cannot be traced back to its inputs (departure 4). This is bookkeeping, not a copied feed
value, so it does not undo statement 16 ("drop copied feeds").

### Q10. Answers given once

**Verdict: deviates as proposed.** It complies if the receiving sphere stores a *reference* to the
source answer, not a copy of it.

**Reason.** A filled answer stored again in the receiving sphere is a second stored value of one fact.
It is the pattern the data-chain review condemned in finding 7. Sex at birth and gender identity
copied into `anima_animus.input.*` were a copy "that later edits to `subject.*` do not reach", and the
fix proposed was to "keep references to the `subject.*` key observations it used (their
`observation_id`) instead of copying the values". The reduction itself removes those two copied
inputs as keys (`derived-keys.md`, "What the 55 removals are"). Storing the same values back as
answer rows marked `via` would reintroduce them in another shape.

**What would comply.** The receiving sphere stores the source observation id and item of the answer
that filled its item. The store is append-only, so that observation never changes. When
`open_take` builds the receiving sphere's `Essence`, it resolves the reference to that fixed value.
The reading function stays pure: it sees one sphere's essence, and the filled value in it is the one
the take was scored with. A later edit to "About you" does not silently move the old take. There is
one stored value, plus a pointer.

**Two consequences.** Under Q6 option B, a share must skip a referenced answer, so that it is counted
once, in the sphere that asked it. And `consistency.asked_once` then records the same fill a second
time. One of the two should be the source and the other checked against it (see §3, U6).

### Q11. The consistency take's copy of every answer

**Verdict: complies.**

**Reason.** `extra.filled_responses` (`modules/consistency/check.py`, line 448) is a copy of other
spheres' answers. `derived-keys.md` says so ("these are copies of other spheres' answers"). Once each
sphere stores its own, it is a second copy. The scorers still receive the filled set in memory
during the finish (`server/examrunner/pipeline.py` reads `check["extra"]["filled_responses"]` from
the in-memory result, and `raadsr/scorer.py` reads it from the dict it is handed). Old consistency
takes keep it, because nothing stored is rewritten. Nothing downstream should read it from the store.

### Q12. The relay forwards readings, not answers

**Verdict: complies.**

**Reason.** "Intact, never merged" (§4.4) and "no gate, no merge, no arithmetic"
(`architecture-council/resolution.md` §2.3) are about what the relay does to values. It forwards
whole keys of each upper namespace, each with its station and route. Readings worked out at the
opening, and each upper sphere's polar shares under Q6, are such keys. The answers never leave their
vessels, so the gathered set holds no raw answers. That keeps the gather "NO EXTRA" and every
gathered value registered.

### Q13. Old takes keep their stored readings

**Verdict: complies**, with one gap to close.

**Reason.** The store is append-only (`ingest.py`). `descent/legacy.py` already follows "a key the
take already holds is never replaced". A stored reading of an old take is that take's one source.
Where an old take holds both answers and readings (RAADS-R's answers in `extra.items`; the
transitional takes of step 0b), the rule "the stored reading wins" is fixed and has no exceptions,
so there are never two live sources. Not copying the runner's answers into old takes is right: a copy
written now would sit beside readings made earlier, perhaps by another scorer version.

**The gap** (departure 8). §5 makes a sphere's essence "per instrument, the latest complete set of
answers on or before that date, across the sphere's takes". It does not say what happens when an
earlier instrument's latest set exists only as stored readings, for example an old PAS take (readings,
no answers) followed by a new PASQB-only session. The compensation readings need the primitive pole,
and only the old stored reading has it. The design should rule that such a stored reading counts as
that instrument's contribution, and add this case to the checks of §10.

### Q14. The Jyotish as-of reader moves to the station

**Verdict: complies.**

**Reason.** The architecture council ruled "a Jyotish as-of reader called by the gather", sited
"station side" in `modules/jyotish` (`architecture-council/resolution.md` §1 table and §2.2). My
seat wrote "Chokhmah's job, not insights'". Today the reader still lives in the descent package
(`modules/descent/asof.py`, `READERS = {"jyotish": jyotish_at}`). Moving it into
`modules/jyotish/readings.py`, called when the vessel is opened, carries out that ruling. It also
completes data-chain finding 3 ("so the re-dating lives in one place"), provided the insights'
`window()` reads the gathered value, as §3.1 lists.

### Q15. The registry as the record of every value read

**Verdict: complies**, with four additions.

**Reason.** Listing stored keys, worked-out readings (with home, passage, what each is made from,
and function) and every stored answer, and refusing an answer row whose item is not listed, brings
everything a reader uses into one list. That is what statement 15 asked. Keeping removed entries so
that old values decode keeps old data readable.

**Additions.**

1. The engine's input read by Chokhmah's functions must be registered (Q4).
2. A `held` value and a row type for values made at the gather, if B is chosen (Q6, condition 5).
3. One item list, not two kept in agreement by a check. `registry/items.json` (from the 465
   definitions) and `modules/consistency/registry/items.json` (243 items) would both hold item ids and
   scales. One should be generated from the other (departure 11).
4. A check that tests what the tree claims, not only the labels (Q2, condition 1). One way, for the
   owner to accept or refuse: for every registered value, every sphere it is made from must lie on or
   above the value's own station along the descent. Under that check option A fails (Netzach's
   answers feeding Da'at), option B passes (Yesod lies below every station), and the SOI-R norm
   position passes (Keter lies above Netzach). This checks an existing ruling (statement 17's
   direction of flow). It adds none of its own.

---

## 2. Departures the design did not ask about

1. **Birth facts read from the chart take's side block** (`essence.md` §2.3, the
   `babylonian.frame.lat` note; Appendix A rows for `jyotish.periods.mahadasha`,
   `jyotish.frame.*`). This is an unregistered read input and a second home for Keter's birth data.
   Fix as in Q4.
2. **Shares and one-sphere lines computed outside their home's `readings.py`** (`essence.md` §8,
   against §3.1). This breaks "every reading lives under the module whose data it comes from" and
   the design's own one-file-per-home convention. One `polar.*` namespace would give some keys a
   false route (Q6 condition 1, Q7).
3. **No place in the registry or the tree for a value made at the gather** (`essence.md` §4.1,
   §4.2; `tree.json` `ruling.gather_contract`, `ruling.namespace_stations`). Option B, which the
   design recommends, cannot be recorded with the structures §4 defines.
4. **Readings that change after the fact** (`essence.md` §2.2, §3.1, §10). For new-style takes, a
   change to a `readings.py` formula changes every past reading, and the stored coordinate (made at
   M2) then disagrees with the readings shown beside it. §1.4(a) rejects the same effect for the
   ephemeris. What would mend it: each reading function carries a version, each take records the
   version it was scored under (`instrument_version` exists), `work_out` keeps old versions callable,
   and the coordinate records the versions it read (Q9).
5. **Two designs give the answers two homes** (`essence.md` §1.2 option A, against `polar-axes.md`
   (f) step 2, (g) item 1 and (h) item 3). If `modules/polar`, now being built, reads answers from
   Keter's record while the spheres store them in their own takes, there are two sources. I have not
   read `modules/polar`, so this is a risk, not a finding.
6. **Anima / Animus routing without its two copied inputs** (`essence.md` §1.3, Yesod row; Appendix
   A `anima_animus.figure.step.*`). The reduction removes `anima_animus.input.sex_at_birth` and
   `gender_identity` as copies (the six input keys in `axes.json` become four). But the routing rules
   read sex at birth and gender identity. The design does not say how a pure Yesod function gets
   them. They come either from Keter, which is off the paths ("about_you (keter) -> anima_animus
   (yesod)"), or from a filled copy (Q10). The reference of Q10 answers it.
7. **The self-harm flag and "only if something below reads it"** (`essence.md` §2.1 and §1.3). If
   the flag becomes a worked-out reading, the opening must work it out whatever Da'at's gates later
   decide. Otherwise a closed Borderline gate could leave `RAISED_THROUGH_GATES` nothing to raise.
   The owner ruled the self-harm answer always raised, and the design should say the opening honours
   it.
8. **Mixed old and new takes across instruments of one sphere** (`essence.md` §5, §6). Not ruled.
   See Q13.
9. **The passage label for Yesod's and Da'at's readings** (`essence.md` §2.3). "Tav" and "Bet" name
   the exit channel, but Da'at reads 18 Yesod readings "before the relay runs". The label should be
   defined as the channel the reading leaves by. And `tree.json` `ruling.design_edges` has no kind
   for Da'at's masach reads (its kinds are `line`, `surround`, `provenance`, `write`), so the audit
   cannot show them. Today it reports them only in prose, as "off-tree". A named kind would let the
   graph tell the whole truth.
10. **A check that proves nothing** (`essence.md` §4.4, second bullet). "Its path is the first
    channel of the home station's route" passes whenever the label is generated from the rule.
    Replace or join it with the purity test of Q2.
11. **Two item lists** (`essence.md` §4.3). Q15 addition 3.
12. **A filled answer counted twice on a polar line** (`essence.md` §1.2 with §8 option B). If filled
    copies are stored (as proposed), the asking sphere's share and the receiving sphere's share would
    both count the one answer. That breaks `polar-axes.md` (h) item 10 ("every answered question
    counts once").
13. **The coordinate's opened view holds more than descends to Tiferet** (`essence.md` §2.2, M2).
    `score_borderline` receives "the opened view of the store's snapshot", which would include SOI-R's
    and Anima / Animus's readings. `feeds.py` reads only its `HOME` table today. But statement 17 says
    the coordinate "reads only what descends to Tiferet". The safer build opens only Chokhmah, Binah,
    Chesed, Gevurah and Tiferet for M2, so a lower sphere's reading is not even in reach.
14. **The export's new `readings` block** (`essence.md` §9). It is a copy of worked-out values, marked
    as worked out. That is fine for a download. But any path that reads an export back into a store
    must drop it, or it becomes stored readings with no answers behind them. §4.4 forbids passage keys
    only in takes "written by the pipeline".
15. **The runner's answer table after a finish** (`essence.md` §1.2, "One source per fact"). It stays
    a full stored copy of every answer. That is acceptable only while nothing reads it after the
    finish. The `birth` table shows the danger: it was described as read by nothing, yet the
    data-chain review found it read by `_sphere` (finding 8). `runner.earlier_answers` must go, as
    the design says, and nothing new should take its place.

I found no place where the design stores in a sphere something that is not that sphere's own, beyond
items 1 and 6 and Q10. I found no write by a later stage into an earlier one. I found no reading
worked out against the direction of descent, except under option A, which the design does not
recommend.

---

## 3. Where I am unsure, and what would settle it

- **U1. How far "the only place mixing happens" reaches.** In statement 17 the recommendation the
  owner accepted says "the coordinate is the only place mixing happens". Read within Tiferet (my
  reading), it bars mixing at Tiferet only. Read across the whole tree, it would bar the polar
  positions anywhere in a person's descent, and also the consistency comparisons, the SOI-R norm
  position, the active symbols and the insights, which earlier rulings already allow and the code
  already makes. That conflict is why I read it as Tiferet only. This is an inference from context.
  *Settled by:* the owner saying which.
- **U2. Whether a share can carry everything the polar rules need.** The rules of `polar-axes.md` (c)
  need, per line, the items the person "can be shown". I could not confirm that a sphere's stored
  answer rows include shown-but-skipped items, or that the PASQB variant shown is kept with each
  answer (§1.3 says "36 shown and up to 3 pole choices"). *Settled by:* confirming that skipped items
  are stored as answer rows with a skipped mark, and reading the polar rule in `modules/polar` once
  it is finished.
- **U3. Where daily-card answers go.** `polar-axes.md` (c) says the daily cards move positions. If
  their answers are stored outside a sphere's take, both A (staleness) and B (what the essence is) are
  affected. *Settled by:* the design of the daily cards.
- **U4. The opening order in code.** That every vessel is opened once, before Da'at and the relay,
  depends on the change to `resolver/resolve.py` described in §2.2. It is not written yet. *Settled
  by:* the first test of the groundwork (step 0a).
- **U5. `polar-axes.md` is being edited.** My reading of its (c), (f), (g) and (h) is of today's
  text. *Settled by:* re-reading those sections when that workflow finishes.
- **U6. Which record of an ask-once fill is the source.** Under Q10's reference, the fill is recorded
  in the receiving sphere and again in `consistency.asked_once`. I am not sure which the project
  would rather keep as the source. Da'at's record is measure-side, the reference is value-side. *Settled
  by:* a ruling that one is worked out from, or checked against, the other.
- **U7. The tradition beyond the rulings.** I have cited only texts the earlier councils confirmed
  (Pardes 7:3, 8:23, 8:26; EC 1:2 seg. 5; EC 9:1; SY 1:4), and only for what those councils read
  them for. Whether the Lurianic texts say anything about values made from risen waters (mayin
  nukvin) being sent back down is outside this seat. I make no claim on it. *Settled by:* the
  Lurianic scholar's seat.
