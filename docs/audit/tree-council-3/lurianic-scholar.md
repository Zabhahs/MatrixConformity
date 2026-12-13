# Third tree council: Lurianic scholar

Council of 2026-12-13 on [`docs/design/essence.md`](../../design/essence.md), with
[`docs/design/derived-keys.md`](../../design/derived-keys.md) behind it and section (g) of
[`docs/design/polar-axes.md`](../../design/polar-axes.md) (where the polar positions are made). The
owner asks one thing of this council: "ensure compliance with that style of kabbalah and sefirot"
(`docs/VISION.md`, twentieth statement, item 3). This seat sat in
[`../tree-council-2/lurianic-scholar.md`](../tree-council-2/lurianic-scholar.md) and
[`../architecture-council/lurianic-scholar.md`](../architecture-council/lurianic-scholar.md), and holds
to what it ruled there. The reconciled ruling of this council is for the chair to write; this paper is
one seat's position.

**How the sources stand.** No text of the tradition was re-read in this session. Every citation below
is one that an earlier council read, and it is marked with where it was read:

| Mark | Meaning |
|---|---|
| **confirmed (C1)** | read on Sefaria by the first council and recorded in `docs/audit/council/resolution.md` §1 |
| **read (C2)** | read by this seat in the second tree council (`tree-council-2/lurianic-scholar.md`) |
| **re-read (AC)** | read by this seat in the architecture council (`architecture-council/lurianic-scholar.md`, table at the top) |

Where I reason beyond the project's rulings and these texts, I say "inference" and say what it rests on.
The design's page as read is `essence.md` as it stands in the working tree (not yet committed);
`polar-axes.md` is being edited by another workflow, and its sections are cited as read on 2026-12-13.

---

## 0. The project's tree, stated first

This section quotes the rulings. Nothing in it is new.

### 0.1 Tradition and arrangement

- **The Lurianic (Ari) tree.** "The tree is the Lurianic (Ari) tree. Kircher's *Systema
  Sephirothicum* was chosen first and has been replaced" (`council/resolution.md` §0, decision 1;
  `tree-of-life.md`, "Ratified decisions" 1; `tree.json` `meta.arrangement` = `"ari"`).
- **The 22 channels** follow Cordovero's figure: "Pardes 7:1, editor's figure after *Or Ne'erav*
  VI:2", and there is "No line from Netzach or Hod to Malkhut" (Pardes 7:3) (`council/resolution.md`
  §3, table "What is sourced, and what is derived").
- **Letters.** Mothers on the 3 horizontals, doubles on the 7 verticals, simples on the 12 diagonals;
  the letter of each line is "derived by rule" (`council/resolution.md` §3). The second council kept
  them "as derived, and the `letter_derived` flag stays" (`tree-council-2/resolution.md`, ruling 2).
  Doubles take the Short / Long planets: "Bet Saturn, Gimel Jupiter, Dalet Mars, Kaf Sun, Peh Venus,
  Resh Mercury, Tav Moon" (`council/resolution.md` §0, decision 2).
- **The four worlds are pipeline stages, each a whole tree.** "Each world is a stage of the pipeline
  and a whole tree: every station has work in every world (EC 1:2 seg. 5, read)". Atzilut is input
  and "Writes: `subject.*` observations, append-only"; Beriah is scoring and writes "each station's own
  namespace, scored alone"; Yetzirah is composition (Da'at, letters, relay, gather); Assiah is output.
  "Atzilut to Beriah is a stored observation, Beriah to Yetzirah is `snapshot(as_of)`, and Yetzirah to
  Assiah is the gathered set on Tav" (`tree-council-2/resolution.md`, ruling 3; `tree.json`
  `ruling.worlds`).

### 0.2 Which sefira holds which module

Ratified "as is" by the second council (`tree-council-2/resolution.md`, ruling 1; `tree.json`
`meta.ratified_decisions` 4 and `ruling.namespace_stations`):

| Sefira | Holds |
|---|---|
| Keter | `subject.*`. The placement table names it the "`subject.*` input record: birth data, Wechsler scores, answer sheets, chat and journal exports" (`council/resolution.md` §2.1) |
| Chokhmah | Jyotish, and the Babylonian reading beside it |
| Binah | PAS |
| Da'at (uncounted) | the consistency check and the fidelity metric |
| Chesed | QCAE |
| Gevurah | RAADS-R |
| Tiferet | Borderline and the Tiferet relay |
| Netzach | SOI-R |
| Hod | chat and journal intake |
| Yesod | Anima / Animus, AACS and the Yesod gather |
| Malkhut | the scene, the write-up, the insights |
| the vessels | the Universal Profile: "one namespace per station, never merged", "not a station" |
| the letters | the symbol lexicon, on the paths |

### 0.3 Paths and the direction of flow

- Data moves **down**. "Malkhut receives shefa only through Yesod" (Pardes 7:3, confirmed C1;
  `tree.json` `ruling.malkhut_inlet`: Yesod, path 10, Tav).
- Each station descends a fixed route (`council/resolution.md` §4.4; `tree.json` `ruling.routes`):
  Keter and Da'at by 4 Bet then 9 Resh; Chokhmah 14 Chet, Binah 16 Yod, Chesed 17 Lamed, Gevurah 18
  Nun, each then 9 Resh; Tiferet 9 Resh; Netzach 21 Tzadi; Hod 22 Qof; Yesod none ("it is at the
  gather"); then 10 Tav to Malkhut.
- "The **Tiferet relay** forwards every upper namespace intact, never merged, beside
  `borderline.*`." "The **Yesod gather** collects the relay, Netzach, Hod, Yesod's own namespace and
  the active symbols. It applies the as-of date and the module gates ... It records each key's route"
  (`council/resolution.md` §4.4). The relay does "No gate, no merge, no arithmetic"
  (`architecture-council/resolution.md` §2.3).
- "A module writes only its own namespace, its vessel. Malkhut writes only its own record ... Nothing
  Malkhut writes is read by a station as a source" (`council/resolution.md` §4.4, "Writes").
- The two rising feeds (SOI-R on Samekh, Anima / Animus on Resh) are removed; "Resh keeps the descent
  from the relay to the gather" (`tree-of-life.md`, second "Added 2026-12-12" note; seventeenth
  statement).
- **Inputs below Keter** (answer sheets to QCAE, RAADS-R, SOI-R, Anima / Animus and the intake) have
  no channel of their own. Routing them "via Bet, as a label only" is recommended, not decided
  (`architecture-council/resolution.md` §4.1; `tree-decisions-explained.md`, decision 4, "No pick").
  `audit.py` today lists `about_you (keter) -> soir (netzach)`, `-> raadsr (gevurah)` and
  `-> anima_animus (yesod)` among the off-path edges.

### 0.4 How Da'at is treated

- Uncounted: "ten and not nine, ten and not eleven" (SY 1:4, confirmed C1). It sits "on the
  Keter-Tiferet line (Ari Bet)" (`council/resolution.md` §2.1).
- Its basis: "Da'at is the first king, through which mayin nukvin rise (EC 9:1, full text)"
  (`tree.json` `daat.ratified.basis`).
- It is the screen: "The masach is the consistency check at Da'at ... Clarity is the screen's
  output" (`council/resolution.md` §4.2), and in the descent table, "how much light each vessel may
  show" (§4.3).
- It changes measure, never values: "Text evidence changes the *measure* of a vessel (fidelity,
  consistency), never another station's value" (`architecture-council/resolution.md` §5.6).
- Its edges are "off-tree (Da'at is not one of the 22 channels; it sits on the Keter-Tiferet line)"
  (`audit.py` output, "not station-to-station").

### 0.5 The audit's verdict words

No file defines them. My reading is an **inference** from how `tree-of-life.md` §6 and `audit.py` use
them, and it agrees with `essence.md` §0.5:

- **complies**: fits the ratified tree as it stands ("Ethical triad: complies").
- **complies under a named arrangement**: fits only if a stated reading is adopted, and the reading is
  named so the owner can ratify or refuse it ("Ten stations occupied: complies under a named
  arrangement (inputs counted as Keter)"; "9 grahas ...: complies under a named arrangement (nodes =
  Teli)").
- **deviates**: does not fit, and the evidence says what is missing ("Feeds off the paths: deviates").

---

## 1. My ground: the descent, the vessels, and Da'at

The owner's nineteenth statement speaks in this seat's terms. What the tradition, as the earlier
councils read it, gives for each of its phrases:

- **"Adam Kadmon emanates to man."** The line descends "from circle to circle until the end of all
  of them, and through this line extends the light ... needed for each and every one of them" (EC 1:2
  seg. 5, re-read AC). It gives "influence according to their need only" (EC 1:2 seg. 5, confirmed C1).
  The light does not skip a circle, and it does not give more than the circle below can hold.
- **"The original essence."** "The vessel gives division, boundary and measure to the lights" (EC
  4:3, confirmed C1). Light poured into a vessel takes the vessel's colour (Pardes 4:4, confirmed C1).
  What a sphere received and holds in its own vessel is its own; nothing in the sources read lets a
  lower level reshape what an upper vessel holds.
- **"Transformation sphere to sphere ... upon the descent."** Light changes form as it passes from one
  level to the next: the river "must be drawn a course" through the sefirot before it waters the garden
  (Pardes 7:3, as quoted by the first council's classical seat in `council/classical-lurianic.md` §3;
  this sentence is not in the resolution's table of confirmed readings). A channel flows when "specific faces
  turn toward specific faces" (Pardes 7:1, re-read AC).
- **"There will be corruption in the world."** The vessels that were "each divided by itself" broke
  (EC 9:8, confirmed C1). The Nekudim "sought many calculations, which are the circles" (EC 8:1,
  confirmed C1, reading Ecclesiastes 7:29). *Inference:* in this system the "many calculations" are the
  same reading worked out in many places and stored in many forms. The data-chain review found exactly
  that kind of breakage: a re-score that wiped stored readings (finding 1), running periods frozen at
  the day they were stored (finding 3), a norm position computed twice from different inputs
  (finding 6). Fewer stored derivatives means fewer vessels that can break.
- **Da'at.** The first king, through which mayin nukvin rise (EC 9:1, confirmed C1). The screen and
  the partition limit the light "so that Beriah too can receive its light" (EC 8:2, confirmed C1). A
  screen limits and measures light. It does not originate light. Da'at is also the first of the seven
  kings that broke (EC 8:4, confirmed C1), which is reason enough not to load it with more than its
  ruled work.
- **What each sefira holds of its own, and what it passes on.** Tiferet holds Borderline and passes
  the upper namespaces on (the relay). Yesod holds Anima / Animus and AACS and passes every line on to
  Malkhut (the gather): "Yesod receives them all and bestows into Malkhut" (Pardes 8:26, confirmed C1);
  in the second council this seat ruled that "the station that unites every line before Malkhut" and
  the partner-image station "are one station" (Pardes 8:23, read C2). Malkhut "has nothing of her own"
  (EC 8:4, confirmed C1): she holds only her own record.

---

## 2. The fifteen questions

### Question 1. Answers kept in each sphere's own vessel

**Verdict: complies under a named arrangement.** The arrangement: *the answer sheet is Atzilut's light
in each station's own vessel; Keter's input record keeps the givens that belong to no station (About
you, birth data) and the moment each sheet is handed in, not the keeping of the sheets.*

**Reason.**

- For it, from the rulings: "every station has work in every world" (`tree-council-2/resolution.md`,
  ruling 3, on EC 1:2 seg. 5). An answer is given in Atzilut, and Atzilut holds all ten stations, so
  Chesed has an Atzilut aspect of its own. Its answers are that aspect.
- For it, from the owner: statement 16, "those values need to go with the correct module to comply
  with the sefira"; statement 20, item 2, "yes do this", to "whether each sphere should store only its
  answers". The owner's words govern.
- For it, from the tradition: light received into a vessel is that vessel's light (Pardes 4:4); the
  vessel gives it measure (EC 4:3). An answer filed under its item, with its scale, is light with its
  measure. Kept in Keter, the same answer would have to cross from Keter to Chesed at every descent,
  over a channel that does not exist. Kept in Chesed, it crosses once, when it is handed in.
- Against it, plainly: the placement table names "answer sheets" among Keter's occupants
  (`council/resolution.md` §2.1), and `ruling.worlds` has Atzilut write only "`subject.*`
  observations". In the second council this seat itself described Atzilut as "the `subject.*` record
  as given: birth data, Wechsler scores, answer sheets, exports". The first council's classical seat
  mapped "the single undivided input record" to the Akudim, "ten lights bound in one vessel". So the
  wording of two rulings stands against option A as written.
- *Inference* (on EC 10:1 and 10:3, confirmed C1): the Akudim are a stage before the vessels are
  separated; the tikkun is the state in which "each clothes the next" and each vessel bears its own
  light. The system's stored state should be the tikkun, not the Akudim. That is why I read the
  conflict as one of wording, and why it needs a named arrangement, not a plain "complies".

**What would make it plain compliance.** The owner ratifies the arrangement, and the wording of the
two rulings follows: the placement row for Keter reads "birth data and the About you answers; the
moment each answer sheet is handed in", and `ruling.worlds` Atzilut "Writes" adds "each station's
answer rows, filed under the station whose readings use them". The delivery of the sheets to Chesed,
Gevurah, Netzach, Hod and Yesod is still off-path until decision 4 is taken. Option A does not settle
that; it only stops making it worse at every descent.

### Question 2. The passage is the home station's exit channel

**Verdict: complies.**

**Reason.** The first path of a station's route is where its light leaves its own vessel: Lamed for
Chesed, Nun for Gevurah, Tzadi for Netzach, and so on. That is "transformation sphere to sphere" in the
owner's words, and it is "upon the descent", because every one of these first paths runs downward
(Chet, Yod, Lamed and Nun into Tiferet; Resh, Tzadi and Qof into Yesod; Tav into Malkhut; Bet, the line
Da'at sits on, into Tiferet). Each reading then has one place it is made, which is the opposite of the
"many calculations" of EC 8:1. The rejected alternative, "at each reader", is the breakage the
data-chain review found (findings 3 and 6). The letters need the reading on that route, because a
binding "travels with the route of the station whose key it reads" (`council/resolution.md` §4.4).
`docs/ARCHITECTURE.md`, "The tree ruling", already says: "Each fact has one place it is computed, at
the stage where its inputs are settled".

**Conditions that keep it compliant.** The reading is attributed to that path in the registry
(section 4.2 of the design), the check in section 4.4 holds the path to the first channel of the
station's route, and no reader below imports a scorer to work it out again.

### Question 3. Da'at reads opened vessels

**Verdict: complies.**

**Reason.** Readings worked out from Netzach, Hod and Yesod essence are below Da'at. Da'at reading them
is light rising to it, which is what the rulings make Da'at for: "the first king, through which mayin
nukvin rise" (`tree.json` `daat.ratified.basis`, EC 9:1). In the architecture council this seat ruled
that evidence from below may reach other stations' measures by "rising as *mayin nukvin* to Da'at",
where it "changes *fidelity and consistency*, the measure of the vessels ... It never changes an
instrument's value". The architecture council's own diagram draws Da'at reading the snapshot directly
(`architecture-council/resolution.md` §2.1). Da'at's reads are off the 22 paths by ruling, so they need
no channel.

**Conditions.** Da'at reads the same opened view the descent uses (one opening, one value; design
§2.2); it stores none of those readings; and it sends none of them down as a value. What it sends down
is measure: gates and fidelity. The design says all three.

### Question 4. The chart engines' essence is the sky's first readings

**Verdict: complies.** The essence need not be the birth data alone.

**Reason.** The birth data is Keter's. It reaches Chokhmah on He (path 11, Keter-Chokhmah), the feed
"birth data → Jyotish", which the ruling keeps (`council/resolution.md` §3, row 11, "(keep)"). There,
the birth moment meets other data, the ephemeris, and becomes positions, angles, eclipses, rise and set,
the calendar date. That meeting is a transformation from one sphere to the next, on a ruled channel,
so its product is rightly stored in Chokhmah's vessel. It is what Chokhmah received, and it is
Chokhmah's own. If the essence were the birth data alone (option a), Chokhmah would hold nothing of its
own, against Beriah's "each station's own namespace, scored alone" (`ruling.worlds`). What can be
rebuilt from the positions without the ephemeris (signs, Ketu, the period lists, the running periods)
is made inside Chokhmah from its own essence. It is a derivative, worked out on Chet. A newer ephemeris
must not move an old stored reading; option (b) keeps that, and it fits "retakes append and never
overwrite" (`tree.json` `ruling.descent`, the kav row).

### Question 5. Hod's essence is the counts of the page

**Verdict: complies under a named arrangement.** The arrangement: *the written page is a given of
Atzilut, held in the intake capture store, and Hod's essence is its first articulation, the counts made
as the page enters Hod.*

**Reason.** `ruling.worlds` lists "modules/intake (capture)" under Atzilut, so the entries already sit
in the input world by ruling. In the architecture council this seat ruled: "Hod is acknowledgement and
articulation. The analyser should count and describe what the text says". So the counts are Hod's own
work on what it received, in the same shape as the chart readings of Question 4: a given meets the
sphere and becomes that sphere's light. The two spans are rebuilt from counts and are worked out on Qof.
The six restating counts go. *Inference:* the entries are texts, not measured values, so keeping them
outside the registry does not break "no values outside" (fifteenth statement). This rests on the
statement speaking of "tested data" and "values".

**Why only under an arrangement.** The page reaches Hod with no channel today. It is on-path only if
decision 4 is taken with the route Bet, then Ayin (`tree.json` `ruling.proposals.input_routes`:
`intake 4 20`, `journal 4 20`). Unlike the chart engines, which have He, this passage is still a
proposal.

### Question 6. Where the 15 cross-sphere polar positions are made (the main question)

**Verdict.**

- **Option B complies under a named arrangement:** *Yesod as the union of the lines.* The gather may
  pool, for each registered cross-sphere line, the shares that reach it down their own routes, and it
  stores nothing. It alters no share and no namespace.
- **Option A deviates** as the rulings stand. It could comply only under "Da'at widened to make
  values", and I advise the owner not to name that arrangement.
- **Option C deviates** for anything that reaches an output (the weekly sky print). For the owner's
  explorer alone it is outside the tree, not inside it; it complies only under the arrangement "the
  explorer stands outside any one person's descent, like the store's own query views".
- **Option D deviates** in all three forms: Tiferet, Keter and stored shares.

**Reason for B.**

- *Where the lines meet on the descent.* A line that uses answers from Netzach, Hod or Yesod cannot
  meet answers from Chesed, Gevurah or Binah anywhere above Yesod while going down. The upper lights
  reach Yesod on Resh; Netzach's on Tzadi; Hod's on Qof. Tiferet is the one earlier meeting point, and
  the owner reserved it for the coordinate (seventeenth statement: "the coordinate is the only place
  mixing happens"). Yesod is therefore the first place on the descent where all the lines meet.
- *What the tradition says Yesod is.* "Yesod receives them all and bestows into Malkhut" (Pardes 8:26,
  confirmed C1). Gikatilla draws "all the conduits ... until they all reach El Chai and thereby pour
  into Adonai" (Sha'arei Orah 2:66, confirmed C1). Yesod is the *shoshvin* that binds (Pardes 8:23,
  read C2). This seat ruled in the second council that the station "that unites every line before
  Malkhut" is Yesod.
- *The essence stays whole.* Under B no answer leaves its sphere. Each sphere's exit channel works out
  its share of a line from its own answers alone. That share is a reading of one sphere, made "upon
  transformation sphere to sphere", like any other. The contact with other spheres' data happens only
  where the lines meet, which is exactly the contact the owner allows: "except where it necessitates
  contact with other data for transformations upon the descent".
- *Nothing new is stored.* The positions are worked out at each descent. That is the least new vessel
  the descent can carry: "we do not need to enable excessive corruption".
- *Malkhut has nothing of her own* (EC 8:4). The explorer and the sky print then read the positions
  from the gather on Tav, as every output must (`council/resolution.md` §4.4). This also brings the sky
  print inside the inlet rule; `polar-axes.md` plans it "beside the gather rather than through it"
  ((h) item 17), which deviates as written.
- *Why it needs a name.* No ruling forbids arithmetic at the gather in so many words: the relay has
  "no arithmetic" (`architecture-council/resolution.md` §2.3), while the gather contract lists its steps
  (as-of, gates, route, measure, no extra, both charts, letters, refuse) and pooling is not among them
  (`tree.json` `ruling.gather_contract`, status "proposed"). `docs/design/dimensionality.md` describes
  the gather as one that "never combines two values into one"; that is a description of the code, not a
  ruling. So pooling widens the gather's work, and the owner must ratify it. *Inference* on why it is a
  widening in keeping with Yesod and not against it: union is Yesod's own work in the sources above.
  The ruled gather already raises the self-harm answer through closed gates on the owner's word, so
  the gather is not a pure pass-through today either.
- *Holding together, not merging.* In the architecture council this seat warned that "a merged average
  loses the faces" (EC 9:8). That warning was about the relay merging namespaces. Under B every
  namespace still reaches Malkhut intact. The position is a new value beside them, with its shares
  named, so Malkhut can still see whence each light came (Pardes 8:23, Malkhut's aspect toward all six).

**Reason A deviates.**

- A position is a value. Da'at's ratified work is measure: it "changes the measure of a vessel ...
  never another station's value" (`architecture-council/resolution.md` §5.6); clarity is "how much light
  each vessel may show" (`council/resolution.md` §4.3). A screen limits light that comes to it; it does
  not make light (EC 8:2). `polar-axes.md` (g) says the same of itself: it "widens its ratified
  assignment".
- A's first reason, "The answers enter at Keter, before any sphere scores them", rests on the answers
  being kept in Keter's record (`polar-axes.md` (f) step 2, (h) item 3). The design rejects that, and the
  owner's statement 20 item 2 answers the other way (Question 1).
- To make a position at Da'at, the answers of Netzach, Hod and Yesod must rise to Da'at as material,
  and a stored value made from them must then descend again through Tiferet and Yesod. Mayin nukvin
  rise as arousal and as measure (EC 9:1; Question 3); in the rulings they never come back down as light.
  Da'at's consistency comparisons are the nearest precedent. They too are made from many spheres'
  answers and stored. But they are comparisons, measures of agreement, which is the screen's work; a
  polar position shapes what Malkhut shows.
- A also stores 15 values per person that the descent can work out.

**Reason C and D deviate.**

- C: an output that reads the vessels directly "is reading around Yesod" (`council/resolution.md` §2.2,
  "The Universal Profile"). Every reader making the positions for itself is the "many calculations" of
  Question 2.
- Tiferet: the seventeenth statement keeps the coordinate as Tiferet's only mixing. SOI-R and
  Anima / Animus no longer rise to it, so a line using their answers could not be made there without
  restoring a removed rising feed.
- Keter: it holds the givens and no module (`polar-axes.md` (g) says so too). The positions would need
  the spheres' answers to rise above every station.
- Stored shares: a reading stored inside a sphere, against statement 19 and statement 20 item 2.

**What the arrangement must say, if the owner ratifies it.** (1) The gather pools only lines listed in
the registry. (2) Each share is made by one sphere's exit channel from that sphere's essence alone.
(3) The gather adds and divides; it does not reweight, fill or alter a share. (4) Nothing is stored.
(5) A closed gate on a sphere withholds that sphere's share, and the line is then placed or not by the
usual coverage rule. Point 5 is my inference from the ruled gate step ("a closed vessel contributes no
key"); the owner may prefer another treatment.

### Question 7. The 6 one-sphere polar lines as readings of their sphere

**Verdict: complies under a named arrangement.** The arrangement: *each one-sphere line is registered
under its home sphere's namespace and worked out by that sphere's `readings.py`, which calls the polar
rule as a library.*

**Reason.** MF, DRAW and FACE use only Yesod's answers; SEX only Netzach's; SENSES and MANNER only
Gevurah's (`polar-axes.md` (g)). Each meets no other data, so each is a reading of one sphere: worked out
on its exit channel (Tav, Tzadi, Nun) and not stored, as in Question 2. The arrangement is needed because
of where the code and the name would live. The design puts "one function in `modules/polar` (the home of
the rule and key)" (§8), while its own convention says `modules/<module>/readings.py` "is the only place
a reading of that namespace is computed" (§3.1), and the earlier ruling is that every reading lives under
the module whose data it comes from. A line named `polar.MF` would also sit in a namespace with no
station, which the gather refuses ("a namespace with no station ... is a load error",
`ruling.gather_contract`, REFUSE).

**What would comply plainly.** Name the six under their home namespaces (for example a `polar` group
inside `anima_animus.*`, `soir.*` and `raadsr.*`). The home `readings.py` calls the shared rule and key in
`modules/polar`, so the rule and key keep one home and the reading keeps its sphere.

### Question 8. The SOI-R norm position

**Verdict: complies under a named arrangement:** the input route Bet, then Samekh (decision 4,
option A).

**Reason.** The meeting itself is ruled. Netzach's answers meet Keter's birth date and sex and a
published table. The data-chain review fixed the position "computed once, at the take" (finding 6), and
`docs/ARCHITECTURE.md` says "the SOI-R norm position is computed at the take (Netzach)". What is not
ruled is how Keter's facts reach Netzach. Keter has no channel to Netzach, and `audit.py` lists the edge
as off-path. In the architecture council this seat recommended the route "SOI-R answers: Bet 4,
Samekh 19", on EC 1:2 seg. 5: the line passes from circle to circle and skips none. The same route carries
the birth date and sex. Samekh joins Tiferet to Netzach, and Tiferet is above Netzach, so this delivery
runs downward. It does not restore the removed rising feed on Samekh, which ran the other way. It is a
label on the delivery; the answers and the birth facts never pass through the coordinate
(`architecture-council/resolution.md` §4.1).

**Without the arrangement** the meeting stays where it is and the edge stays off-path, as today. The
verdict on this edge is the owner's decision 4, not something the design can settle.

### Question 9. A Borderline re-score as key observations

**Verdict: complies.**

**Reason.** `borderline.coordinate` and `borderline.feeds.*.state` are Tiferet's own namespace. Tiferet
writes them into its own vessel, which is "a module writes only its own namespace, its vessel"
(`council/resolution.md` §4.4). The re-score is caused by what descends to Tiferet on Yod, Lamed, Nun and
Chet, so it follows the direction of flow. Appending key observations, instead of writing a new take,
leaves Borderline's answers and its own readings untouched. Borderline's own readings come only from its
own questions (seventeenth statement), and a later stage no longer overwrites an earlier one with less
data (data-chain finding 1). Appending and never overwriting is the kav "spreading slowly" in the project's
own reading (`tree.json` `ruling.descent`).

**Condition.** Each coordinate observation should name the upstream takes it was made from (their
observation ids). An as-of view then picks the coordinate that belongs to that date. This is bookkeeping
and adds no value.

### Question 10. Answers given once

**Verdict: deviates as written.**

**Reason.** The fact is one answer the person gave once. Storing it again in the receiving sphere, even
marked with its source, makes two stored copies of one fact. The data-chain review ruled against exactly
this. Finding 7 found sex at birth and gender identity "copied into `anima_animus.input.*`", and its fix is
to "Keep `subject.*` as the only store" and to "have the Anima/Animus take keep references to the
`subject.*` key observations it used (their `observation_id`) instead of copying the values". The reduction
removes those two copies (`derived-keys.md`, the 13 Anima / Animus removals). A filled answer row would
bring the copy back under another name. A later edit to the source would not reach it, which is the
staleness finding 7 describes. In this seat's terms, the light belongs to the vessel that received it from
the person. The receiving sphere did not receive it; it borrows it.

**What would comply.** The receiving take stores a **reference**: the source take's observation id, the
source item and `via`, not the value. When the vessel is opened, the passage step resolves the reference
from the source vessel and hands the value to `work_out` inside the `Essence`, so the function stays
pure. Da'at keeps recording the fill in `consistency.asked_once`. The read across spheres is the input
delivery, labelled on the input route of decision 4 (for example, the RAADS-R age from About you: Bet, Nun).
*Inference:* this is a contact with other data that the reading truly needs, the case the nineteenth
statement allows. It rests on the item never having been asked of the receiving sphere.

### Question 11. The consistency take's copy of every answer

**Verdict: complies.**

**Reason.** Once each sphere keeps its own answers, `extra.filled_responses` is a second copy. Da'at
"holds none" of the spheres' answers (design §1.3). It reads them as the screen and keeps only what its own
meeting made: the comparisons, the divergences and the ask-once record. That is "one source per fact", and
it is Da'at as the rulings describe it: it measures the light; it is not a vessel for it. Old takes keep
their copies, because the store is append-only.

**Condition.** Combining sessions and appending an explanation must work from the stored comparisons alone,
as the design says (§5). Whether the code meets that is for the engineering seat to confirm.

### Question 12. The relay forwards readings, not answers

**Verdict: complies.**

**Reason.** "Intact, never merged" means each upper namespace reaches Yesod whole and beside the others,
not mixed. In the architecture council this seat ruled: "Holding together is not merging ... the relay
holds each namespace intact beside `borderline.*`" (EC 9:8; Sha'arei Orah 5:2, confirmed C1). The relay
receives each namespace's readings, already worked out on its channel, and forwards them as they come. It
adds no arithmetic. The answers stay in their vessels, which keeps the essence whole. What descends is
light already given measure by its vessel (EC 4:3). That is what a channel carries.

**One precision.** Essence that is stored as keys still descends as it is: Keter's About you answers, the
24 PAI-BOR answers, the chart positions and Hod's counts. "Readings, not answers" holds for the answer
rows of the questionnaire spheres.

### Question 13. Old takes keep their stored readings

**Verdict: complies.**

**Reason.** "Nothing stored is rewritten": a stored reading of an old take is read as stored and never
replaced. The project maps the tzimtzum and its *reshimu* to "the empty profile schema with its limits;
the append-only store" (`tree.json` `ruling.descent`). *Inference:* what an old vessel was given stays as
its impression, and later light does not recast it. "One source per fact": for an old take, the stored
reading is the one source. The runner's answers are not copied in beside it, because a copy written now
would be a second source made at another time. For old RAADS-R takes, which hold both answers (in the side
block) and stored readings, the stored reading still wins and the passage fills only what is missing, so
each reading still has one source.

### Question 14. The Jyotish as-of reader moves to the station

**Verdict: complies.**

**Reason.** The architecture council ruled "a Jyotish as-of reader called by the gather" and placed its
interface on the station side: "`modules/jyotish` (station side): as-of reader the gather calls"
(`architecture-council/resolution.md` §1 and §2.2). Its purpose was that "values descend already dated"
(§2.3, gather step 1). The design puts the reader in `modules/jyotish/readings.py`, on Chet, and it is
still called from the gather's as-of view (`descent.gather.as_of_view()` → `passage.open_take()`, design
§2.2). The station holds the code, the gather calls it, and the values leave Chokhmah already dated. That
is the ruling, and it meets its purpose more closely than `descent/asof.py` did. In this seat's terms, a
snapshot is "a measure of the line at one moment" (`architecture-council/lurianic-scholar.md` §1.2, on EC
1:2 seg. 5).

### Question 15. The registry as the record of every value read

**Verdict: complies**, with two gaps to close (below).

**Reason.** The fifteenth statement asks for "no values outside" the registry. Listing every stored key
(`held`), every worked-out reading with its home, passage, sources and function (`passages`), and every
stored answer (`items.json`), and checking them against `tree.json`, does that. In this seat's terms, the
registry is the schema whose "limits [are] fixed in advance" (`tree.json` `ruling.descent`, tzimtzum row):
every light has a place made for it before it arrives, and every place carries its measure (EC 4:3).

**Gaps.** (1) The `passages` row has one `home` and one path (§4.2). Under Question 6, option B, a pooled
position has several homes and is made at the gather, so the registry needs a row kind for "pooled at the
gather", listing the shares and their channels. (2) Under Question 10, a filled answer needs a reference
row, not an answer row.

---

## 3. Departures the design did not ask about

1. **The positions have no namespace with a station.** `essence.md` §8, option B, says what is computed
   and where, but not what the positions are called. `polar-axes.md` (h) item 6 names a `polar` record at
   Da'at. Under B, a `polar.*` namespace would need a station in `ruling.namespace_stations` (Yesod),
   because the gather refuses "a namespace with no station" (`ruling.gather_contract`, REFUSE), and
   `audit.py` would need to know it. The design should name it.
2. **A filled answer would be counted twice in a pooled position.** `essence.md` §1.2 (answers given once)
   stores the filled answer in the receiving sphere. `polar-axes.md` (h) item 10, as the design cites it,
   counts "each answer ... once". If a polar line lists both the source item and the filled item, the
   two shares would each count it. With the reference of Question 10, the share must count a referenced
   answer only in its source sphere.
3. **A share is more than a sum and a count.** `essence.md` §8, option B, sends "the sum and the count".
   `polar-axes.md` (c) also needs, for each line, the spread of the pulls (for the band ± h), the number of
   items the person could be shown (for "at least half ... and never fewer than 3"), and whether every
   answered item leans to one pole (the one-sided flag). *Inference* from (c): each sphere's share must
   also carry the sum of squared pulls, the number shown and the count per pole of wording. Each is still
   a reading of one sphere, so this does not change the verdict on Question 6. It changes what the share
   holds.
4. **The four-worlds ruling and the placement table say otherwise in words.** `essence.md` §1.2 (option A)
   files answers in station vessels. `ruling.worlds` has Atzilut write "`subject.*` observations" and the
   placement table names "answer sheets" at Keter (`council/resolution.md` §2.1). The design notes the
   tension but leaves the records as they are. Question 1 names the arrangement; the two records then need
   the owner's word to follow.
5. **`polar-axes.md` keeps decisions that the owner's twentieth statement answers otherwise.** Section (f),
   step 2, and (h) item 3 keep the answers "registered once, in Keter's input record", "decided by
   delegation". Item 2 of statement 20 answers "yes" to each sphere storing only its answers. (h) item 6
   records the Da'at placement as "decided by delegation", while the owner's own answer to that very
   question was "ensure compliance with that style of kabbalah and sefirot". `essence.md` §8 rightly treats
   it as open. `polar-axes.md` should say so too.
6. **`polar-axes.md` (g) treats Da'at as a station that composes.** It calls Da'at "the one station directly
   beneath Keter on the middle line" and "the first place on the descent where answers from several spheres
   meet". Da'at is uncounted and sits on the Bet line (`council/resolution.md` §2.1). Answers from Netzach,
   Hod and Yesod cannot meet at Da'at "on the descent": they must rise to it. Its quoted basis ("reads every
   station and judges how they agree") is the sentence beginning "Proposed:" in `tree.json` `daat.basis`,
   written before ratification. The ratified basis is `daat.ratified.basis`: "the first king, through which
   mayin nukvin rise".
7. **The sky print beside the gather.** `polar-axes.md` (e) and (h) item 17 plan the weekly print "beside
   the gather rather than through it". That is a read into Malkhut from outside Yesod, against Pardes 7:3
   and `council/resolution.md` §4.4. Under option B it reads from the gather, and the departure goes away.
8. **A Chokhmah reading made from a copy of Keter's latitude.** `essence.md` §2.3 has `babylonian.frame.lat`
   read "the latitude the engine ran on, kept in the Babylonian take's own side block". The data-chain
   review lists those engine-input copies under "One source per fact" (birth data "also in ... engine
   `--asof`-stamped copies in the Jyotish / Babylonian takes"). *Inference:* it is acceptable if that side
   block is held as bookkeeping, the record of what the engine ran on (EC 4:3, the vessel's own measure),
   and not as a second home for the latitude. The design should say which it is.
9. **Observer answers stored as keys.** `essence.md` §1.3 (Yesod) stores "each observer's 6 answers as key
   observations rated by the observer", while §1.2 rejects option B (each answer a registry key). Keeping
   another person's words apart from the subject's is right (`architecture-council/lurianic-scholar.md`,
   Question 2, point 2: "different lights"). But the design should either file observer answers as answer
   rows with the rater kept, or say why they alone are keys.

I found no place where the design stores in a sphere something that its own rulings make another sphere's,
apart from items 4 and 8 and Question 10. I found no reading worked out on a channel that runs upward. Every
first path in design §2.3 runs downward.

---

## 4. Where I am unsure, and what would settle it

- **Whether the gather may pool.** The gather contract is marked "proposed" in `tree.json`, and no ruling
  says either "the gather may combine" or "it may not". My verdict on Question 6 rests on union being
  Yesod's work in the sources. *Settled by:* the owner ratifying or refusing the named arrangement "Yesod as
  the union of the lines".
- **What a share must carry.** My list in §3 item 3 is an inference from `polar-axes.md` (c), which another
  workflow is editing. *Settled by:* that document's final section (c), read against the share's contents.
- **Answers given once.** I have not read which fills exist (`modules/exams/build.py` `PROFILE_FILL`, the
  runner's `via`, `consistency.asked_once`). If every fill comes from Keter's About you, the reference of
  Question 10 is the data-chain review's own fix. If some fills run between two questionnaire spheres with
  no channel between them, each needs an input route. *Settled by:* the list of fills, and the owner's
  decision 4.
- **"Where they are read" against "on the exit channel".** The owner's twentieth statement, item 2, says
  sums of answers are "worked out where they are read". The design works them out on the first channel out
  of the sphere, which is not always where they are read (a QCAE reading read only at Malkhut is made on
  Lamed). I read the nineteenth statement ("upon transformation sphere to sphere") as the governing words,
  and the exit channel as the first place a reading is read outside its sphere. *Settled by:* the owner
  confirming that reading.
- **The explorer.** Whether the owner's explorer is one person's output (then option C deviates) or a view
  across many people, outside any descent (then C is outside the tree). *Settled by:* the owner saying which.
- **The Akudim reading of Keter's record.** Question 1 rests on my inference that the stored state should be
  the tikkun (each vessel its own light) and not the Akudim (lights bound in one vessel). The first council's
  classical seat mapped the single input record to the Akudim. *Settled by:* the owner ratifying the
  arrangement of Question 1, or a council reading of EC gate 6 and EC 10:3 on this point (neither was re-read
  in this session).
- **The texts.** No text was re-read in this session. Every citation rests on an earlier council's reading,
  as marked. The verdict words are defined by inference (§0.5).

---

## 5. Summary for the owner

| # | Question | Verdict |
|---|---|---|
| 1 | Answers in each sphere's own vessel | complies under a named arrangement (the answer sheet is Atzilut's light in each station's vessel) |
| 2 | The passage is the exit channel | complies |
| 3 | Da'at reads opened vessels, for measure | complies |
| 4 | Chart essence is the sky's first readings | complies |
| 5 | Hod's essence is the counts of the page | complies under a named arrangement (the page is an Atzilut given; on-path only with Bet, Ayin) |
| 6 | The 15 cross-sphere positions | **B complies under a named arrangement (Yesod as the union of the lines; nothing stored).** A deviates; C deviates for any output; D deviates |
| 7 | The 6 one-sphere lines | complies under a named arrangement (named and worked out under the home sphere) |
| 8 | The SOI-R norm position | complies under a named arrangement (input route Bet, Samekh) |
| 9 | Borderline re-score as key observations | complies |
| 10 | Answers given once | deviates as written; store a reference, not a copy |
| 11 | No copy of every answer in the consistency take | complies |
| 12 | The relay forwards readings, not answers | complies |
| 13 | Old takes keep their stored readings | complies |
| 14 | The Jyotish as-of reader at the station | complies |
| 15 | The registry as the record of every value | complies, with two gaps (pooled positions, filled-answer references) |

In one sentence: the design keeps each sphere's essence whole in its own vessel and lets change happen
only where light passes from one sphere to the next. The cross-sphere polar positions belong where the
lines meet on the way down, at Yesod, worked out and not stored, and not at Da'at, which measures light
and does not make it.
