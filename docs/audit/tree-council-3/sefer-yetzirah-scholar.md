# Position of the Sefer Yetzirah textual scholar

Third Tree of Life council, 2026-12-13. The matter is `docs/design/essence.md`, with
`docs/design/derived-keys.md` behind it and section (g) of `docs/design/polar-axes.md` (where the
polar positions are made). `polar-axes.md` is being edited by another workflow; it is cited as read on
2026-12-13.

This seat holds to what it ruled at the second council
([`../tree-council-2/sefer-yetzirah-scholar.md`](../tree-council-2/sefer-yetzirah-scholar.md)): the
station table stands, the count stays ten with Da'at uncounted (SY 1:4), and the letters on the Ari
lines are derived and stay flagged `letter_derived`. My ground is the paths: which channel joins which
two spheres, and which way data travels on it.

**Texts.** **Read** means read in this session on Sefaria (API v3, Sefaria Community Translation of
the Warsaw text): SY 1:3, 1:5, 1:7, 2:2, 4:1, 4:2, 4:3. **Confirmed** means confirmed by an earlier
council and not re-read here: SY 1:4, 3:1, 3:3, 5:1, 6:1 (`council/resolution.md` §1,
`tree-council-2/resolution.md`); Pardes Rimonim 7:1, 7:3, 8:23, 8:26; Etz Chaim 1:2 seg. 5, 4:3, 8:2,
9:1, 9:8 (`council/resolution.md` §1; `architecture-council/lurianic-scholar.md`). Nothing else is
cited from the tradition.

---

## 0. The project's tree, stated first

**Tradition and arrangement.** The Lurianic (Ari) tree: "The tree is the Lurianic (Ari) tree.
Kircher's tree, chosen first, has been replaced" (`tree-of-life.md`, "Ratified decisions" 1;
`council/resolution.md` §0, decision 1; `tree.json` `meta.arrangement` = `"ari"`). Its 22 lines follow
the editor's figure in Pardes 7:1, with "No line from Netzach or Hod to Malkhut" (Pardes 7:3;
`council/resolution.md` §3, table "What is sourced, and what is derived"). The doubles carry the
Short / Long planets (decision 2).

**Which sefira holds which module.** Ratified as is (`tree-council-2/resolution.md` ruling 1;
`tree.json` `meta.ratified_decisions` 4; `ruling.namespace_stations`): Keter `subject.*`; Chokhmah
Jyotish and the Babylonian reading; Binah PAS; Da'at (uncounted) the consistency check and the
fidelity metric; Chesed QCAE; Gevurah RAADS-R; Tiferet Borderline and the relay; Netzach SOI-R; Hod
chat and journal intake; Yesod Anima / Animus, AACS and the gather; Malkhut the scene, write-up and
insights. The profile store is the vessels, not a station; the lexicon is the letters, on the paths
(`council/resolution.md` §2.1).

**The paths and their letters.** Class follows the line: the 3 horizontals carry the mothers, the 7
verticals the doubles, the 12 diagonals the simples (`council/resolution.md` §3). The letter on each
line is derived from the Sefer Yetzirah classes and order, not read from a source
(`tree-council-2/resolution.md` ruling 2). `tree.json` `paths[]`:

| n | Letter | Joins | n | Letter | Joins |
|---|---|---|---|---|---|
| 1 | Shin | Chokhmah–Binah | 12 | Vav | Keter–Binah |
| 2 | Alef | Chesed–Gevurah | 13 | Zayin | Chokhmah–Gevurah |
| 3 | Mem | Netzach–Hod | 14 | Chet | Chokhmah–Tiferet |
| 4 | Bet | Keter–Tiferet (Da'at sits on it) | 15 | Tet | Binah–Chesed |
| 5 | Gimel | Chokhmah–Chesed | 16 | Yod | Binah–Tiferet |
| 6 | Dalet | Binah–Gevurah | 17 | Lamed | Chesed–Tiferet |
| 7 | Kaf | Chesed–Netzach | 18 | Nun | Gevurah–Tiferet |
| 8 | Peh | Gevurah–Hod | 19 | Samekh | Tiferet–Netzach |
| 9 | Resh | Tiferet–Yesod | 20 | Ayin | Tiferet–Hod |
| 10 | Tav | Yesod–Malkhut | 21 | Tzadi | Netzach–Yesod |
| 11 | He | Keter–Chokhmah | 22 | Qof | Hod–Yesod |

**Direction.** `tree.json` stores no direction on a path. The direction comes from the rulings: every
value descends its station's route to Yesod and reaches Malkhut only on Tav ("Malkhut receives shefa
only through Yesod", Pardes 7:3; `council/resolution.md` §4.4; `tree.json` `ruling.routes` and
`ruling.malkhut_inlet`). The routes are: Keter and Da'at Bet then Resh; Chokhmah Chet then Resh;
Binah Yod then Resh; Chesed Lamed then Resh; Gevurah Nun then Resh; Tiferet Resh; Netzach Tzadi; Hod
Qof; Yesod none (it is the gather); then Tav. Each is travelled from the upper end to the lower. The
owner removed the two feeds that rose against this (SOI-R on Samekh, Anima / Animus on Resh), and
"Resh keeps the descent from the relay to the gather" (`tree-of-life.md`, second "Added 2026-12-12";
statement 17). `audit.py` adds one rule I rely on below: "a station's value enters the descent on the
first channel of its route", with Tiferet's and Yesod's own values entering the relay and the gather
inside their own sphere ("internal"). Running `audit.py` today prints "INTEGRITY: OK" and "DESIGN ...:
OK", 8 of 22 channels occupied, and 19 off-path feeds in tracked documents.

**Da'at.** Uncounted, "ten and not nine, ten and not eleven" (SY 1:4). It sits on Bet, the
Keter–Tiferet line (`council/resolution.md` §2.1, §2.2; `tree.json` `daat.ratified`). It holds the
consistency check and the fidelity metric, on the basis "Da'at is the first king, through which mayin
nukvin rise (EC 9:1)". "The masach is the consistency check at Da'at ... Clarity is the screen's
output" (`council/resolution.md` §4.2). What rises to it changes "the *measure* of a vessel (fidelity,
consistency), never another station's value" (`architecture-council/resolution.md` §5.6). Its edges
are "off-tree" in the audit: Da'at is not one of the 22 channels.

**The verdict words.** No file defines them; I read them from their use in `tree-of-life.md` §6, as
`essence.md` §0.5 also does. **Complies**: fits the ratified tree as it stands ("Ethical triad:
complies"). **Complies under a named arrangement**: fits only if a stated reading is adopted, and the
reading is named for the owner to ratify or refuse ("Ten stations occupied: complies under a named
arrangement (inputs counted as Keter)"). **Deviates**: does not fit, and the evidence says what is
missing ("Feeds off the paths: deviates").

---

## 1. The design's questions

### 1. Answers kept in each sphere's own vessel: complies under a named arrangement

**Reason.** On the paths, option A is the only placement in which every reading is made on a channel
whose upper end holds the answers it is made from: QCAE's answers sit at Chesed and their readings
travel Lamed, which starts at Chesed. Under option C (all answers in Keter's record), a reading on
Lamed, Nun, Tzadi or Tav would be made from data held at Keter, which is at neither end of those
channels. The only way to avoid that would be for the answers to descend to each station first, by the
input routes the owner has not decided (decision 4), and the architecture council recommended those
routes as "a label only ... no runtime hop" (`architecture-council/resolution.md` §4.1).

**The arrangement to name.** "An answer is given in Atzilut and kept in the vessel of the station it
belongs to: the answer sheet is Keter's aspect inside each station" (`essence.md` §1.2). It rests on
"every station has work in every world" (EC 1:2 seg. 5, `tree-council-2/resolution.md` ruling 3). Two
records then need amending, because they say otherwise in words: the Atzilut row of `tree.json`
`ruling.worlds` ("writes: `subject.*` observations") and the Keter row of the placement table ("answer
sheets", `council/resolution.md` §2.1). The delivery of each answer from the person to Chesed,
Gevurah, Netzach, Hod or Yesod stays off-path until decision 4 is taken; this design does not change
that.

### 2. The passage is the home station's exit channel: complies

**Reason.** Each exit channel in the design is a real line of the Ari tree, travelled downward, with
the home sphere at its upper end:

| Home | Exit channel | Upper end → lower end | On the ruled route? |
|---|---|---|---|
| Chokhmah | 14 Chet | Chokhmah → Tiferet | yes, first channel |
| Binah | 16 Yod | Binah → Tiferet | yes, first channel |
| Chesed | 17 Lamed | Chesed → Tiferet | yes, first channel |
| Gevurah | 18 Nun | Gevurah → Tiferet | yes, first channel |
| Tiferet | 9 Resh | Tiferet → Yesod | yes, its only channel |
| Netzach | 21 Tzadi | Netzach → Yesod | yes, its only channel |
| Hod | 22 Qof | Hod → Yesod | yes, its only channel |
| Da'at | 4 Bet, from Da'at's place on it | Da'at → Tiferet | yes, first channel |
| Yesod | 10 Tav | Yesod → Malkhut | the inlet, after the gather |

This matches `audit.py`'s rule that a station's value enters the descent on the first channel of its
route, and the owner's "transformation sphere to sphere ... upon the descent": the first channel is
where the essence leaves its sphere. Each reading has one channel, so it is never made twice.

Two points of wording, not of substance. For Da'at, the registry should name the channel as Bet with
Da'at standing at the Keter end, as `audit.py` already does ("Da'at sits on Bet, the Keter-Tiferet
line"). For Yesod, the route in `tree.json` is empty, so "the first channel of the route" has to read
"the first channel of the route followed by Tav" (see departure 2.2).

### 3. Da'at reads opened vessels: complies

**Reason.** Da'at's reads are off the 22 channels by ruling and set measure only
(`architecture-council/resolution.md` §5.6; `council/resolution.md` §4.2). Today it already reads
these same values for its retest, self-against-observer and cross checks; after the change it reads
them as worked out by the home sphere's own function. Nothing it reads is altered, and it returns no
value to Netzach, Hod or Yesod.

One point needs saying so the record does not mislead. A Yesod reading is labelled "worked out on
Tav", but Da'at runs before the relay and the gather (`tree.json` `ruling.gather_contract` order). If
the label were read literally, Da'at would be reading from Malkhut's inlet. The right reading is that
Da'at, as the screen, reads each vessel at the moment it is opened (as it reads every vessel's
measure), not the channel the reading will later travel. The same holds for its reads of Netzach and
Hod readings. I would write this sentence into §2.1 of the design.

### 4. The chart engines' essence is the sky's first readings: complies

**Reason.** On the paths both options (a) and (b) are clean. The birth data reaches Chokhmah on He
(11, Keter → Chokhmah), a channel the audit shows occupied. What the engine returns is Chokhmah taking
in that light. Signs, Ketu, period lists and running periods then travel Chet, Chokhmah's exit. Under
(b) the vessel keeps the sky as Chokhmah received it, and nothing on Chet has to reach back to Keter.
The Babylonian `frame.lat` reading draws on the latitude recorded in the Babylonian take itself, not
Keter's key, so it too stays within its own channel (`essence.md` §2.3). The choice between (a) and
(b) is otherwise a matter of what can be rebuilt without the ephemeris, which is not my ground.

### 5. Hod's essence is the counts of the page: complies

**Reason.** The readings travel Qof (Hod → Yesod), Hod's only downward channel. Where the essence ends
(the counts, or the entries) does not change any channel. The page itself still enters Hod with no
channel of its own ("input (keter) -> intake (hod)" is off-path in `audit.py`); that is decision 4 and
is unchanged by this design.

### 6. Where the 15 cross-sphere polar positions are made: option B complies under a named arrangement; option A deviates; C and D deviate

**Which spheres meet on the 15 lines.** By my own scan of the instrument names in each line's entry in
`polar-axes.md` (b) (an inference; the file is mid-edit): 9 lines draw only on spheres above Yesod
(PEOPLE, EASE, FEEL, FOCUS on Binah, Gevurah and sometimes Chesed; BONDS, SELF, MOOD, STRESS, CARE on
Binah and Tiferet), and 6 draw on Yesod's type-mode or other answers as well (OPEN, READ, FITS, MIND,
HEART, CHANGE). None draws on Netzach or Hod.

**On the paths.** The upper lines first meet at Tiferet, where Yod, Lamed and Nun end. Tiferet is
closed to them: the coordinate is "the only place mixing happens" there (statement 17). The lines that
use Yesod's answers can meet the upper spheres nowhere above Yesod, because no channel runs up from
Yesod and the owner removed the one that did. So the only single place on the descent where all 15 can
be made is Yesod, where every route ends. This agrees with the tradition the project has read: "Yesod
receives them all and bestows into Malkhut" (Pardes 8:26). Sefer Yetzirah gives an image of the same
shape: the six directions are three two-pole lines, "with the Holy Palace established in the center,
bearing them all" (SY 4:3, read), and the ten depths are five opposed pairs governed by one king "from
His Holy Abode" (SY 1:5, read). Applying that to Yesod is my inference; the text names no sefira. The
owner's own statement 17 points the same way: what the lower spheres say beside Borderline "is
expressed after the gather".

**Option B: complies under the named arrangement "the Yesod gather as the union where the routes
meet".** It needs these five things written down:

1. Each sphere's share of a line is that sphere's reading, made by one function from that sphere's
   essence alone, and travels that sphere's exit channel (Yod, Lamed, Nun, Resh).
2. Yesod's own share is made inside Yesod, at the gather, not on Tav. Tav runs past the gather, so a
   share "on Tav" would arrive after the pooling (see departure 2.3).
3. Tiferet's share comes from Borderline's own answers, travels Resh, and is never added to the
   coordinate.
4. The gather contract (`tree.json` `ruling.gather_contract`, status proposed) gains a named pooling
   step, and the line keys get a station in `ruling.namespace_stations` (Yesod), or the gather's
   REFUSE rule will refuse them. Their route is Tav alone.
5. Nothing is stored. Malkhut reads the positions on Tav.

**Option A: deviates.** Da'at sits on Bet, above Tiferet. To make the positions there, answers from
Binah and Chesed would reach Da'at where no channel runs (there is no Binah–Da'at or Chesed–Da'at line
in `tree.json`). Answers from Gevurah and Tiferet would rise on Bet or on no channel at all. Answers
from Yesod would rise the whole height of the tree. This is the rising the owner removed in statement
17. It is also more than Da'at's ruled work: what rises to Da'at changes measure, never values
(`architecture-council/resolution.md` §5.6), and a position is a value. "A widened Da'at" would cure
the second fault but not the first: the direction would still be upward. Its main ground in
`polar-axes.md` (g), "the answers enter at Keter", rests on the Keter answer register that question 1
sets aside. Its objection to Yesod, "it never combines two values into one", quotes
`docs/design/dimensionality.md` §"The answer in short", which describes today's code, not a ruling.

**Option C: deviates for the weekly sky print; complies under a named arrangement for the tool alone.**
If the explorer is ruled the owner's own view across many people, outside any one person's descent,
it sits off the tree like the store's query views. The sky print enters each person's scene, which is
Malkhut. The ruling says the surround's values "come from the gather like any other"
(`tree.json` `ruling.read_write_rule`, SURROUND). A print read "beside the gather rather than through
it" (`polar-axes.md` (h) item 17) breaks that.

**Option D: deviates.** Tiferet: statement 17. Keter: a value made at Keter would be made above every
sphere it draws on, so every read would rise. Stored shares: a reading stored inside a sphere, against
statement 19 and statement 20 item 2.

### 7. The 6 one-sphere polar lines as readings of their sphere: complies

**Reason.** MF, DRAW and FACE on Tav (Yesod → Malkhut), SEX on Tzadi (Netzach → Yesod), SENSES and
MANNER on Nun (Gevurah → Tiferet). Each is the home sphere's exit channel, travelled downward, and
each line meets no other sphere's data. If SEX replaces SOI-R global for its readers (`polar-axes.md`
(h) item 19), both are Netzach readings on Tzadi, so nothing on the paths changes.

### 8. The SOI-R norm position: complies only under the input route (Bet, then Samekh)

**Reason.** Keter has three channels: He, Vav and Bet. None reaches Netzach. As things stand, the
birth date and sex reach the SOI-R take where no channel runs, and `audit.py` lists "about_you (keter)
-> soir (netzach)" as off-path. Under decision 4 option A, they descend Bet (Keter → Tiferet) and then
Samekh (Tiferet → Netzach). Samekh is then travelled downward, the opposite way from the SOI-R feed the
owner removed, so it raises no conflict with statement 17. The verdict depends on that undecided
route.

**What would comply without decision 4.** Keter's route (Bet, Resh) and Netzach's (Tzadi) first meet at
Yesod. The norm position could be made at the gather, like the polar positions, and not stored. That
would reopen the data-chain review's choice ("computed once, at the take", finding 6), so I only name
it.

### 9. A Borderline re-score as key observations: complies

**Reason.** The coordinate and its feed switches are written into `borderline.*`, Tiferet's own
namespace. What they read arrives on Chet, Yod, Lamed and Nun, all of which end at Tiferet. Whether the
write is a key observation or a new take is a matter of storage shape, not of the paths.

### 10. Answers given once: complies under a named arrangement

**Reason, on the paths.** The alternative, storing the answer only where it was asked and looking it
up at the passage, is worse on my ground. A reading on Nun would then draw on Keter's vessel, which is
at neither end of Nun. The design's choice keeps each reading on a channel whose upper end holds
everything it is made from.

**The arrangement to name.** "A fill is a second delivery of one given at the input stage (Atzilut),
marked with its source, and recorded at Da'at." The fills from "About you" into RAADS-R and
Anima / Animus cross from Keter where no channel runs (`audit.py`: "about_you (keter) -> raadsr
(gevurah)", "-> anima_animus (yesod)"), so they are off-path until decision 4 is taken, as they are
today. A fill between exams can lie on a real channel: the RAADS-R tests fill RAADS-R item 68 from
QCAE item 7 (`modules/raadsr/tests/test_scorer.py`), which is Chesed to Gevurah, the Alef line. Alef
is a horizontal, so it has no up or down; a fill of a given across it is not a reading passed
sideways, and I see no fault in it (my inference). Whether a marked second copy meets "one source per fact" is the data-chain review's question,
not mine. That review already warned that a copy of `subject.*` "creates a second copy that later edits
to `subject.*` do not reach" (`data-chain/review.md`, "Direction of flow"). The design should say what
happens to a fill when the original answer is changed.

### 11. The consistency take's copy of every answer: complies

**Reason.** Da'at holds no essence of its own (`essence.md` §1.3). A copy of every other sphere's
answers in Da'at's vessel would hold in Da'at what belongs to the stations below it. Dropping it
removes that. Da'at still reads the answers in memory at the finish, as the screen, off the channels.

### 12. The relay forwards readings, not answers: complies

**Reason.** The relay receives readings already made on Bet, Chet, Yod, Lamed and Nun, and passes
them on Resh with "No gate, no merge, no arithmetic" (`architecture-council/resolution.md` §2.3).
Keeping the answers in their vessels keeps Resh a pure passage, which is what the Lurianic seat asked
for at the architecture council (§1.1: "Keep the step and record the letter").

### 13. Old takes keep their stored readings: complies

**Reason.** A reading filled in for an old take is made by the same function on the same exit
channel, so it adds no channel. Nothing is rewritten: change comes back only as a new observation
(the four-worlds ruling: "Feedback ... comes back in as new Atzilut observations"). Whether two
sources of one answer arise is not my ground; the design's refusal to copy the runner's answers into
old takes avoids it.

### 14. The Jyotish as-of reader moves to the station: complies, with one amendment

**Reason.** The architecture council put the reader on the station side (`modules/jyotish`, "as-of
reader the gather calls", §2.2). The design keeps it there and calls it when Chokhmah's vessel is
opened, on Chet, instead of from the gather at Yesod. On the paths this is better: a Chokhmah reading
is made on Chokhmah's channel, not at the end of the route. The as-of date is not another sphere's
data; it is the moment the line is measured at. **Amendment:** the gather contract's as-of step
("call each station's registered as-of reader", `architecture-council/resolution.md` §2.3 step 1) has
to be rewritten, or the reading would have two places.

### 15. The registry as the record of every value read: complies, with two checks added

**Reason.** Each `passages` row names its path, letter and two ends, so the record of where each
reading is made can be checked against `tree.json`. The check in `essence.md` §4.4 should also:

- assert that `from` is the home station and `to` is the other end of the path, so that every
  passage is recorded travelling downward;
- handle Yesod (empty route: the passage is Tav) and Da'at (Bet, with Da'at at the Keter end).

---

## 2. Departures the design did not ask about

**2.1 The 9 upper-only lines.** `essence.md` §8, option B, argues for Yesod only from the lines that
use answers below Tiferet. By my scan, 9 of the 15 lines use no such answers. For them, Yesod is
right only because Tiferet is closed by statement 17. The design should say so; otherwise a reader may
think those 9 could be made at Tiferet.

**2.2 The registry check fails for Yesod.** `essence.md` §4.4 checks that "its path is the first
channel of the home station's route in `tree.json`". Yesod's route is empty, yet Appendix A gives
35 Yesod readings (34 Anima / Animus, 1 AACS) the passage Tav.

**2.3 Option B's wording for Yesod's share.** §8 says "each sphere's exit channel works out its
share". Yesod's exit is Tav, after the gather. Its share has to be made inside Yesod (question 6,
condition 2).

**2.4 Option A's description.** §8 says option A "reads Netzach's and Yesod's answers from above". By my
scan, no cross-sphere line uses Netzach's answers (SEX, the only SOI-R line, is one-sphere). The
fault in A is the rising from Yesod, Tiferet and Gevurah, and the lack of any channel from Binah and
Chesed to Da'at.

**2.5 The self-harm flag.** If it is worked out from the two Borderline answers (`essence.md` §11.3;
`polar-axes.md` (f) says "worked out at the gather"), the answers would have to reach the gather.
Under this design only readings descend. It should be worked out on Resh as a Borderline reading, and
the gather goes on raising it through closed gates as the owner ruled.

**2.6 M3 has no channel.** §2.2 M3 works out three PAS readings inside Binah to choose the next PAS
questions. The design says this is not a passage, which is right. But the data-chain review lists this
same read ("Vessels (9) → exam path (2)") among the edges that run backward. On the tree it uses no
channel. My reading (an inference) is that it is Binah's own aspect at the input stage, under the
four-worlds ruling. The council should name it, so it is not taken for a breach later.

**2.7 The Alef feed.** `tree.json` keeps a declared feed on Alef (2, Chesed–Gevurah): "cross-check of
the autistic signature", from `docs/OBJECTIVE.md:229-230`. No code file in `modules/raadsr/` names
`qcae`; only its tests do, for the ask-once fill of a QCAE answer into a RAADS-R item (question 10).
So the feed of a QCAE reading is not built. If it is built, a QCAE reading would cross a second
channel, sideways, not downward. The design's rule ("each reading has one passage") has no place for it. Sefer Yetzirah calls
the mothers "a scale of merit, a scale of guilt, and the tongue of decree deciding between them" (SY
3:1). That suggests a weighing, which is Da'at's kind of work (measure), rather than a value passed
across. This is my inference.

**2.8 The sky print.** `polar-axes.md` (h) item 17 has the print read "beside the gather rather than
through it". This contradicts `ruling.read_write_rule` (SURROUND). Option B would cure it.

**2.9 Two designs disagree on where answers live.** `polar-axes.md` (f) step 2 and (h) item 3 record
"Register the answers in Keter's input record" as decided by delegation. `essence.md` §1.2 recommends
the opposite. Only one can stand. On my ground, `essence.md` is right (question 1).

---

## 3. Where I am unsure, and what would settle it

- **"The only place mixing happens."** I read statement 17 as speaking of Tiferet. The project
  already has other meeting places (Da'at's comparisons, the SOI-R norm position, the letters,
  Malkhut's insights), so a whole-tree reading would breach them too. If the owner meant the whole
  tree, both A and B fall, and the positions could only be made in Malkhut or in the tool. The owner's
  word would settle it.
- **Which spheres each line draws on.** My count (9 upper-only, 6 with Yesod, none with Netzach or Hod)
  comes from a keyword scan of a file being edited. A count from the line definitions themselves would
  settle it. The verdicts above do not depend on the exact split, only on Yesod appearing on some
  lines and Tiferet on others.
- **Yesod as the place of union.** Pardes 8:23 makes Yesod the *shoshvin* of Tiferet and Malkhut, and
  Pardes 8:26 has it receive all. Neither says in words that Yesod combines what it receives into a new
  value. Option B's arrangement therefore needs the owner's ratification, not only the council's. A
  traditional text saying that Yesod joins the lights it receives, which I have not read, would make
  it plain compliance.
- **The norm position's place.** `docs/ARCHITECTURE.md`, "The tree ruling", says the norm position is
  "carried in the gather's `measure`". `essence.md` stores it as `soir.norm.z.*` values. Both put it at
  Netzach; they differ on whether it is measure or value. The data-chain review's own owner would
  settle it.
- **People other than the subject.** The weekly print holds many people's positions. No ruling of the
  tree speaks of light from other people entering one person's Malkhut. That needs an owner ruling
  before any verdict.
- **The letters.** The letter on each line is still derived. A traditional per-line source (for
  example Kaplan's Ari diagram, still unread) would change the letters named in this paper, but not a
  single verdict, because routes are stored by path number.
