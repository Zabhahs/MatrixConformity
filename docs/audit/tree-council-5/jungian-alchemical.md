# Fifth tree council: Jungian-alchemical seat

**Revised after the evidence paper** ([`interplay-research.md`](interplay-research.md)), and after the owner's statements 38
to 40, on 2026-12-27. The first version was finished before the evidence paper existed. What changed is listed under "What became
of the twenty". This version replaces the first.

Council of 2026-12-27 on the descent of the light. The question is in [`question.md`](question.md).
Six statements of the owner are answered here (`docs/VISION.md`):

> I noticed the data is not traveling along diagonal lines nor vertically sphere to sphere all the way
> down. is this not out of compliance for the filtering of the light of god? how can we expect divine
> results with a system out of step? (statement 35)

> keter needs to be altered then. workshop a truly occult flow of the data we collect through the sefira
> and access resources as needed. (statement 36)

> what are useful transformations to apply at each sphere to help generate the final profile at the end?
> there must be ways these dimensions of data interplay at each interaction point and continue traveling
> downstream. (statement 37)

> tiferet new readings; yes with coordinate untouched (statement 38)

> why didnt it use the evidence paper - can we be smart here - your job is to make sure this model is linking
> these items semantically through platonic space (statement 39)

> the jyotish and babylonian and PAS NEED TO GO THRU. ALL DATA GOES THRU THE TREE (statement 40)

The heart of this paper is **The work of each sphere**, with the whole flow in Q6. This is one seat's position. The
ruling is for the chair and the owner.

**How the sources stand**

- Project papers and code are cited by file and line, as they stood on 2026-12-27.
- "The evidence paper" is `interplay-research.md`. I read it whole. Numbers in square brackets are its sources.
- Books opened for this paper, in machine-scanned text. Quotes are exact, with line-break hyphens removed:
  - **Mathers 1887:** *The Kabbalah Unveiled*, <https://archive.org/stream/b24884443/b24884443_djvu.txt>
  - **Museum I and II:** *The Hermetic Museum*, Waite's 1893 edition of alchemical tracts,
    <https://archive.org/stream/b24927363_0001/b24927363_0001_djvu.txt> and
    <https://archive.org/stream/b24927363_0002/b24927363_0002_djvu.txt>
  - **Jung 1923:** *Psychological Types*, Baynes translation (1933 impression),
    <https://archive.org/stream/psychologicaltyp00jung_1/psychologicaltyp00jung_1_djvu.txt>
  - **Jung 1928:** *Two Essays on Analytical Psychology*,
    <https://archive.org/stream/in.ernet.dli.2015.222135/2015.222135.Two-Essays_djvu.txt>
- Mathers is Hermetic. The project's tree is Lurianic. I use Mathers as a witness, not as the authority.
- Etz Chaim and Fludd are quoted only as the project's councils give them. The Fludd list is marked there as recall.
- Anything else from outside is marked "from general knowledge, not verified against a text".

---

## The seat's short answer

1. **All data goes through the tree.** Every reading goes down its own pillar, through every station on it, and a branch
   of it reaches every other sphere below. Jyotish, PAS and the Babylonian reading take full part.
2. **Keter should be altered.** Everything a person gives should enter there, whole, and be divided there.
3. **Each sphere makes new readings where two things meet.** This paper names **thirty**. Twenty-nine can be built now. One
   waits for the text analysis. Each is a word and a direction, never a score.
4. **Two things meet through an idea they share.** The chart has a planet for each sphere, and the planet names the
   sphere's idea: Jupiter for feeling-with, Mars for the boundary, the Sun for the self, Venus for wanting, Mercury for the
   word, the Moon for the inner figure. That is how the sky joins the instruments.
5. **The readings that meet travel on unchanged, beside the new one.** No sphere alters another's number. The Borderline
   coordinate is untouched, as the owner ruled.
6. **The evidence paper corrected me.** My reading at Tiferet of two roots used scales that cannot tell the roots apart. It is rebuilt.
   One reading is withdrawn, because the evidence runs against it.
7. **Result:** 19 of 22 paths carry something real, against 11 today. All seven verticals are live, and all twelve diagonals. Only the three
   horizontals are still. No stored answer or score changes.

**Vote: course C, completed.** Every reading down its own pillar, with branches to the centre and to each lower sphere, all
giving through Keter, and meetings at every sphere. I still call it course M, "the meetings", for short. My first version voted
against C. The owner's statement 40 settles that, and the first objection is met: the centre still receives everything.

---

## Keter

### What Keter is today

- **On paper, first ruling:** the whole record. "Birth data, Wechsler scores, answer sheets, chat exports,
  journal / blog texts", "the undivided record every station draws on" (`modules/structure/tree.json:80-86`).
- **On paper, as narrowed:** the third council moved the answer sheets to each sphere. Keter keeps "the
  'About you' answers and the birth data" (TC3-1, `docs/audit/tree-council-3/resolution.md:377-380`).
- **On the tree:** the answers for Chesed, Gevurah, Netzach, Hod and Yesod arrive off the paths
  (`python3 modules/structure/audit.py`, "OFF-PATH EDGES").
- **In the code, something better is already true.** Every in-app answer first enters one place, the exam
  session. Then one function files each "under the sphere whose readings use it" (the function "file_answers"
  in `server/examrunner/pipeline.py:95-124`). That is Keter's work. It is done, and the tree does not name it.

### How Keter must be altered

**Keter becomes the one gate of the giving.** Everything a person gives enters there whole. Keter does five
things:

1. **Receives** it: answers, birth data, test scores, chat, journal, an observer's answers.
2. **Dates** it.
3. **Names the giver:** the person, an observer, or a test sheet.
4. **Divides** it. Each part goes to the sphere whose instrument it answers.
5. **Keeps** what belongs to no single sphere: the "About you" answers, the birth data, and the record of the
   giving, with a pointer to where each part went.

**Why this is Keter's true work**

- "In this number are the other nine hidden. It is indivisible" (Mathers 1887, §42, p. 22).
- "[T]here is no Sephira anterior to Kether" (§51, p. 27). So nothing should enter this tree except there.
- Jung: "Differentiation means … the separation of parts from a whole" (Jung 1923, p. 539). The dividing is
  the first act of the work. It belongs at the top.
- This seat's first paper placed the raw record at Keter as the alchemists' prima materia
  (`docs/audit/council/jungian-alchemical.md:76`; its alchemical source is recall).

**Should everything collected enter at Keter and descend? Yes.** That includes chat and journal text, which
come in today through a separate intake tool.

**What must not be done with Keter**

- **No second copy of the answers.** The owner said yes to each sphere storing its own (statement 20, item 2),
  and "Deduplicate" (statement 28). Keter keeps the act of giving, with pointers.
- **No score.** No instrument here measures will. A "Keter number" would be invented.

**What this reopens.** An earlier seat asked that Keter keep "the moment each sheet is handed in". The third
council refused, because each take already carries its time (`docs/audit/tree-council-3/resolution.md:395-397`).
Statement 36 is a fresh ground, and there is now a use: Chokhmah reads that moment (reading 2 below).

### How I read the owner's words

I read "keter needs to be altered then" as: *the flow does not begin rightly, so fix the beginning.* Two
other readings are possible:

- **Keter should hold an instrument of its own.** That needs a new question to the person, for example what
  they wish to know. I do not propose it, because nothing would read the answer yet.
- **Keter's three lines should change.** They are the tree's geometry, from Pardes 7:1
  (`docs/audit/council/resolution.md:154`). I would not change them.

---

## The work of each sphere

### The shape of every new reading

One shape serves them all, so one piece of code can make them.

| Part | Content |
|---|---|
| **Name** | for example "Told apart" |
| **Idea** | the plain idea its inputs share, from the list below |
| **Word** | which case holds. Never a number shown to the person. "No word" is allowed |
| **Kind** | *agreement*, *tension* (two sides differ and both are kept), or *ground* (one tells how to read the other) |
| **Strength** | 0 to 1, by the ramp the insight rules already use. It orders things. It is not shown |
| **Light** | the lower of the two fidelities, set by Da'at |
| **From** | the two readings, the sphere and the path |

- **How it is worked out.** The conditions use the insights engine's own language and its existing thresholds: a QCAE
  item average of 3 or more, or 2 or less; the published RAADS-R cut points
  (`modules/insights/rules/thresholds.json`). Where a new line is needed, I say so.
- **When.** At every descent. Never stored, as the pooled positions are not.
- **Why a tension is kept.** An average of two opposites says "middle", which is false. Jung: "the energy
  created by the tension of the opposites flows into the mediatory expression" (Jung 1923, about p. 609). The
  opposites worked on together make "the living symbol" (about p. 610). Here the mediatory expression is the soul image.

**The evidence line.** One word, then the row of the evidence paper's section 6 where there is one, with that row's strength.

- **Studied:** published research supports the link.
- **Theory:** an instrument or a psychological school claims the link.
- **By the form:** the two are joined by the idea they share. No study was found.
- Three readings only do bookkeeping. They say "none found: design choice".

### The ideas that join them

**The test I now apply first: do the two inputs share an idea?** If they do, there is something to meet over. The same words
are used throughout.

| Idea | What it means | Readings |
|---|---|---|
| **the giving** | what was given, when and by whom | 1 |
| **season** | the time in which something happens | 2, and the planet readings |
| **given and learned** | what one was born with, and what was put over it | 3 |
| **clearness** | how well a thing can be seen | 4, 19 |
| **feeling-with** | another's feeling arises in me | 5, 6, 9, 10 |
| **boundary** | what is let in and what is kept out | 5, 8, 25 |
| **reading others** | working out what another thinks or feels | 9, 24 |
| **fitting in** | taking the role that others expect | 7 |
| **sense load** | how much the senses let through | 8, 11 |
| **sameness** | need of the narrow and the known | 11 |
| **pace** | how quickly mind and hand work | 21 |
| **unstable mood** | feeling that swings | 10, 21 |
| **unstable self** | not knowing steadily who one is | 11, 26, 27 |
| **trouble with others** | closeness that is stormy or hard | 7, 11, 22, 24 |
| **wanting** | desire | 12, 22, 28, 29 |
| **restraint** | what is not allowed, or not reached | 12, 22, 29 |
| **the word** | what is said and written | 30 |
| **distress** | felt suffering | 15 |
| **masculine and feminine** | the line between the two, and the two figures | 12, 16, 23, 32 |
| **two views** | the same thing seen from two places | 15, 23 |
| **missing side** | what is there and does not show | 3, 17, 31 |
| **opposites** | two that pull apart and belong together | 16, 18, 19, 20 |

### The planet of each sphere: how the sky joins every instrument

Chokhmah is the zodiac, and the chart holds all seven planets. Each sphere below has one of them as its own. The first council's papers
give Fludd's list (`docs/audit/council/jungian-alchemical.md:56`), and the project's lexicon says what each planet means
(`modules/symbols/lexicon/alchemy.json`). **The planet's meaning and the instrument's subject are the same idea.** So each sphere takes its
own planet out of the chart, and passes the whole chart on.

| Sphere | Planet | The lexicon's words | The instrument's subject | Shared idea | Reading |
|---|---|---|---|---|---|
| Chesed | Jupiter | "benevolent, expansive" | empathy | feeling-with | 6 |
| Gevurah | Mars | "strife, force, cutting" | what gets through, what is shut out | boundary | 25 |
| Tiferet | Sun | "consciousness and its dominant" | whether the centre holds | unstable self | 26 |
| Netzach | Venus | "love, beauty and union" | sexual desire | wanting | 28 |
| Hod | Mercury, Nabû | "messenger" | the person's own text | the word | 30 |
| Yesod | Moon, Sîn | "the feminine and receptive, night and the changing" | the inner figure | masculine and feminine | 32 |

Two of the paths agree with this by letter: the ratified planet of Gimel is Jupiter, and it enters Chesed. The planet of Dalet is Mars,
and it enters Gevurah (`docs/audit/council/resolution.md:26-27`).

**One operation serves all six.** A planet is **in season** when it rules one of the three running periods
(`jyotish.mahadasha`, `jyotish.antardasha`, `jyotish.pratyantardasha`). Set that against the sphere's own reading:

| | The sphere's reading is strong | It is quiet |
|---|---|---|
| **Planet in season** | *Fed:* the time and the person say the same | *Called:* the time asks, and the person has not answered. A tension |
| **Planet not in season** | *Its own:* it burns without the season | *Asleep:* no word |

The natal place of the planet, such as `jyotish.positions.Venus`, gives the reading its image: the sign and its figure. At Hod and Yesod the Babylonian
reading adds the god's name, and whether the planet was seen at the birth. The word names the time. The person's own answers stay as they are.

### 1. Keter

**Arrives:** everything the person gives. **Holds:** birth date, time and place, `subject.sex_at_birth`,
`subject.gender_identity`.

**Reading 1. The giving.**
- *Idea:* the giving.
- *Operation:* list what was given, when, by whom, and which spheres have received nothing yet.
- *Adds:* the first line of the write-up could say what the portrait rests on and what is still dark (WHOLE-ASOF made fuller).
- *Evidence:* none found: design choice. (Source of the idea: Mathers §42.)

### 2. Chokhmah: Jyotish

**Arrives:** birth data and the record of the giving, by He. **Holds:** the birth positions, the three running periods, and
Saturn's passages (`jyotish.periods.mahadasha`, `jyotish.saturn.transits`). **Sends:** the whole chart, down Gimel, Zayin and Chet.

**Reading 2. Dated window.** *(Was "The sky over the giving". It is the evidence paper's row 20. I take its name.)*
- *Idea:* season.
- *Operation:* for each set of answers, look up the period and the Saturn phase that ran on the day it was given.
- *Output:* a tag on each take: "given in Saturn and Mars, Sade Sati setting". Every take carries it down.
- *Adds:* "what changed" could say under which sky each take was given. X-RETAKE-AFTER-PERIOD-CHANGE could show both sides.
- *Evidence:* by the form. Row 20.

### 3. Binah: PAS

**Arrives:** the Wechsler scores or PASQ answers, by Vav. **Holds:** three dimensions at three levels (born,
learned, adult surface), and Digit Symbol where Wechsler scores were given. **Sends:** the whole PAS profile, down Dalet, Tet and Yod.

**Reading 3. Learned against given.** *(Was "The side held back". It is the PAS half of row 19. I take its name.)*
- *Idea:* given and learned. What it finds is the missing side.
- *Operation:* for each dimension, compare the pole the person was born with
  (`pas.ei.primitive`, `pas.rf.primitive`, `pas.au.primitive`) with the pole they appear to have after
  compensation. The engine already works out "appears". Where the two differ, name the born pole as **the side held back**.
- *Output:* up to three named poles, each "held back" or, with the engine's repression test, "sealed".
  Example: "born outgoing, lives turned inward".
- *Travels:* to every sphere below. It is used at Tiferet, Netzach, Hod and Yesod.
- *Adds:* a line in the PAS part, and the matter for reading 17. In the image, the shell already takes the
  opposite pole's shape over the core (`docs/visualizer/forms.md`, section 2.7). This gives it words.
- *Evidence:* theory. Row 19, theory only. The instrument says it: compensation is "stable adjustments toward the opposite pole", and it
  "carries tension" (`docs/modules/pas.md:28`).

### Da'at: the measure

**Arrives:** overlapping answers, rising, and each module's coverage. **Holds:** the consistency check (98 groups
of overlapping questions) and fidelity.

**Reading 4. The light on a meeting.**
- *Idea:* clearness.
- *Operation:* for any two readings that meet, take the lower of the two fidelities (`clarity.pas`,
  `clarity.qcae` and the like).
- *Output:* clear, veiled or dark. A dark meeting is still made. It is told softly.
- *Adds:* the ranking of cards, the certainty of each sentence, and how sharply the image shows that part. Today's gate
  only checks that a module has any data at all (`modules/visualizer/maps/clarity.json:341-345`). Fidelity is what dims.
- *Care:* insight ranking already uses a kind of average of the fidelities (`modules/insights/engine.py:1100-1102`). The lower one would
  move some cards up or down. Fidelity must count once, not twice.
- **Changed.** Today contradictory answers lower a module's fidelity (`docs/visualizer/clarity-and-scene.md`, section 2). So a person's
  contradictions would dim the very reading that names them. The evidence paper reports that protocols with high
  inconsistency were as valid as the others [52]. So reading 18 takes its light from how much was answered, not from agreement.
- *Evidence:* none found: design choice.

### 4. Chesed: QCAE

**Arrives.** *Of its own:* the QCAE answers, by He and Gimel. *Of the chart:* all of it, by Gimel; Jupiter is taken up. *Of PAS:* all of it, by
Tet; the Regulated-Flexible line is taken up. **Holds:** perspective taking, online simulation, emotion contagion, peripheral and proximal
responsivity, and their two sums: understanding others (`qcae.cognitive`) and feeling with them (`qcae.affective`).

**Reading 5. Insulation or openness** (PAS meets QCAE). *(Was "The ground of feeling". It is row 7. I take its name.)*
- *Idea:* boundary, crossed by feeling-with.
- *Operation:* set `qcae.emotion_contagion` on the born pole of `pas.rf.primitive`.

| | Catches feelings strongly | Hardly catches them |
|---|---|---|
| **Born open** (F) | *Grown from the ground* | *Held down:* the openness is there, under a lid |
| **Born insulated** (R) | *Taken on:* the guard one would expect is not there | *Still ground* |

- *Adds:* two cells exist as rules (X-CONTAGION-PAS-F, X-CONTAGION-LOW-PAS-R), a third in a near form
  (X-SPLIT-COG-PAS-F). "Taken on" is missing today. In the image: whether the figure takes up the viewer's movement from its core or at its surface.
- *Evidence:* theory. Row 7, theory only.

**Reading 6. Jupiter and the open hand** (the chart meets QCAE). *(Was "The season of feeling". Rebuilt.)*
- *Idea:* feeling-with.
- *Operation:* the planet table, with Jupiter against `qcae.affective`.
- *Output:* "the season opens the hand, and it is open"; "the season asks for an open hand"; "it gives without the season".
- **Changed.** I had used Saturn and the balance of two empathies. They shared only the word "cold". Jupiter and empathy share an idea.
- *Adds:* a line joining the timing part to the empathy part. In the image, whether warmth comes from the sky or from the figure.
- *Evidence:* by the form.

### 5. Gevurah: RAADS-R

**Arrives.** *Of its own:* the RAADS-R answers, by Vav and Dalet. *Of the chart:* all of it, by Zayin; Mars is taken up. *Of PAS:* all of it, by Dalet; the
role line, the openness line and Digit Symbol are taken up. **Holds:** social relatedness, circumscribed interests, language, sensory motor.

**Reading 7. Role and cost** (PAS meets RAADS-R). *(Was "The price of fitting in". It is row 8. I take its name.)*
- *Idea:* fitting in, set against trouble with others.
- *Operation:* set the PAS role pole (born, and as it appears) beside `raadsr.social_relatedness` at its published cut.

| Role in PAS | Social scale at or over the cut | Under the cut |
|---|---|---|
| **Adaptive, but learned** | *Fits in by effort:* a mask that costs | *Learned ease* |
| **Adaptive by birth** | *Easy face, hard ground* | *At home among people* |
| **Appears set in a few roles** | *Roles do not come* (exists: X-PAS-U-SOCIAL) | *Few roles, by nature* |

- *Adds:* "Fits in by effort" is new. In the image, PAS already drives a mask worn over the form. This says when it is heavy.
- *Evidence:* theory. Row 8, theory only. The cost of camouflaging is studied in itself: "exhaustion" and "threats to self-perception"
  (Hull 2017). Two studies disagree on whether it tells autistic from borderline women apart [20, 22], so it is not used for that.

**Reading 8. The door of the senses** (PAS meets RAADS-R).
- *Idea:* boundary, and sense load.
- *Operation:* set the born openness of `pas.rf.primitive` beside `raadsr.sensory_motor` at its cut.
- *Output:* "no door" (open and flooded), or "walls, and it still gets in" (insulated and flooded). **Changed:** two other cases are dropped. One said
  nothing. The other exists already as X-CI-PAS-R.
- *Adds:* what kind of quiet the person needs. In the image, whether a startle comes through an open surface or a wall.
- *Evidence:* theory. No row of its own; the paper lists PAS with RAADS-R as theory only.

**Reading 21. Two explanations of pace** (PAS meets RAADS-R). **New, from row 5.**
- *Idea:* pace. The explanations part at unstable mood.
- *Operation:* when `pas.digit_symbol` is low or very low, and `raadsr.social_relatedness` or `raadsr.total` is at its cut, carry
  both explanations: slow processing, and the PAS reading. Choose neither.
- *Output:* "one slowness, two possible reasons".
- *Adds:* it stops one symbol being told one way. It matters most beside X-DS-EXTREME-MOOD. In the image, a slow pace need not look like
  heaviness.
- *Evidence:* studied. Row 5, replicated for slow processing; theory only for the PAS reading.
- *Limit:* it needs Wechsler scores. A very low score also adds at most about 0.02 to the coordinate today (the paper, section 5). That stays,
  since the coordinate is untouched.

**Reading 25. Mars at the wall** (the chart meets RAADS-R). **New, by statement 40.**
- *Idea:* boundary.
- *Operation:* the planet table, with Mars against `raadsr.sensory_motor` at its cut.
- *Output:* "the wall is thin, and this is the season of force"; "a season of force, and the wall holds"; "the wall is thin in any season".
- *Adds:* a line in the timing part about when to guard quiet. In the image, whether what strikes the surface comes from the sky.
- *Evidence:* by the form.

### 6. Tiferet: Borderline, and the crossing of the upper four

**Arrives.** *Of its own:* its answers, by Bet. *Of the chart:* all of it, by Chet; the Sun is taken up. *Of PAS:* all of it, by Yod; the adult surface and the
side held back are taken up. QCAE by Lamed, RAADS-R by Nun, and all the meetings made above. **Holds:** the nine criteria, the PAI-BOR answers,
the Bollas positions, and the coordinate with its nine feeds. *All six readings below stand beside the coordinate. None enters it (statement 38).*

*One thing a builder must know.* Four of the inputs below are the PAI-BOR scales, such as `borderline.paibor.identity_problems`. The scorer still works them
out, but the registry marks them removed from the profile. They would come back as readings made at each opening, never stored. The PAI-BOR has no
published cut-off for a scale in the project (`docs/modules/borderline.md:164`), so "high" means past the half-way mark: a new choice.

**Reading 9. Empathy balance** (QCAE meets RAADS-R). *(Was "The shared word". It is rows 2 and 9 together. I take the name of row 2.)*
- *Idea:* feeling-with, against reading others.
- *Operation:* take `qcae.split`, and read it with or without `raadsr.social_relatedness` at its cut.
- *Output:* "feels more than it understands, and social life has long been hard"; "feels more than it understands, and that is
  not the reason"; "reads others, and it still costs" (row 9, "learned reading"); or none.
- **Changed.** I had called the first case an agreement of two witnesses on the autistic pattern. That claimed too much, twice.
  Borderline patients show **the same shape** [13], and catch feelings far more [12], so the balance names no road. And the two instruments ask 16
  pairs of near-like questions, so some agreement is built into the wording. It is now told beside reading 11.
- *Where:* the paper puts this at Gevurah, for a single-file descent. On this tree no path runs down from Chesed to Gevurah. They first meet here.
- *Adds:* the rules exist and speak after the gather. Made here, Yesod and the image can use it.
- *Evidence:* studied. Row 2, replicated for the parts, some studies for the balance. Row 9, theory only for this pairing.

**Reading 10. Borrowed weather** (QCAE meets Borderline). *(Was "Whose feeling is it?". It is row 3 with one input wrong. I take its name.)*
- *Idea:* feeling-with, meeting unstable mood.
- *Operation:* set `qcae.emotion_contagion` beside `borderline.paibor.affective_instability`.
- *Output:* "moods that swing, and are also caught from others" (both); "swings from within" (mood only); "catches without
  swinging" (contagion only).
- **Changed.** I had used unsteady identity as the second input. The evidence is for unsteady **mood**.
- *Adds:* where a mood may be coming from. In the image, whether a colour rises from the core or washes in from outside.
- *Evidence:* studied. Row 3, replicated.

**Reading 11. Told apart** (RAADS-R meets Borderline). *(Was "Two roots of one trouble". It is row 1, done properly. I take its name.)*
- *Idea:* trouble with others, told apart by sense load and sameness on one side, unstable self on the other.
- *Operation:* set `raadsr.sensory_motor` and `raadsr.circumscribed_interests`, at their cuts, against
  `borderline.paibor.identity_problems` and `borderline.paibor.self_harm`.
- *Output:* first pattern, second pattern, both, or neither. "Both" is carried as a held tension: "this storm has two roots".
- **Changed, and this was my worst fault.** I had used stormy relationships, unstable mood and the RAADS-R social scale
  to name the two roots. Those are the **shared ground**. They are raised in both groups and cannot tell the roots apart.
- *Adds:* it answers the hardest question in the profile, and changes **how** the borderline part is worded, not its numbers.
  X-BORDERLINE-OR-AUTISTIC-SOCIAL and X-BORDERLINE-OR-SENSORY should be told in its light.
- *Evidence:* studied. Row 1, some studies; one direct comparison with large effects [20].
- *Limit:* 102 people, all women or assigned female at birth, on sister scales. Its authors say "screening measures alone may be insufficient" [20].

**Reading 24. Reading or over-reading** (QCAE meets Borderline). **New, from row 4.**
- *Idea:* reading others, meeting trouble with others.
- *Operation:* when `qcae.perspective_taking` and `borderline.paibor.negative_relationships` are both high, ask one question.
- *Output:* a question: "you say you read people well, and closeness is stormy: do you sometimes see more in others than is there?"
- *Adds:* neither scale can raise it alone. It suits a card, not the image.
- *Evidence:* studied. Row 4, replicated on tests; weak for self-report.

**Reading 26. The Sun and the self** (the chart meets Borderline). **New, by statement 40.**
- *Idea:* unstable self.
- *Operation:* the planet table, with the Sun against a **steady** self: `borderline.paibor.identity_problems` below its half-way mark.
- *Output:* "the season of the self, and it stands"; "the season calls the self to stand, and it wavers"; "it stands without the season".
- *Adds:* one line at the centre of the portrait. In the image, how bright the core is, and whether it flickers.
- *Evidence:* by the form.

**Reading 27. What gives way** (PAS meets Borderline). **New, by statement 40.**
- *Idea:* unstable self.
- *Operation:* set `pas.contact_instability` (how easily the adult surface gives) beside `borderline.paibor.identity_problems`. If both are high, add the
  poles held back from reading 3: they are what returns when the surface goes.
- *Output:* "under strain the surface goes, and the side put away comes back", with the pole named; or "the surface gives, and the self holds";
  or "the surface holds, and the self beneath it does not".
- *Adds:* it says **what** breaks through, where X-REPRESSION-CRITERIA says only that something does. In the image, the core pressing out through the shell.
- *Evidence:* theory. The PAS says the adult surface is "the first to break down under stress" (`docs/modules/pas.md:29`).

### 7. Netzach: SOI-R

**Arrives.** *Of its own:* the SOI-R answers, birth date and sex, by Bet and Samekh. *Of the chart:* all of it, by Gimel and Kaf; Venus is taken up. *Of PAS:* all
of it, by Tet and Kaf; the compensations are taken up. RAADS-R by Nun and Samekh. **Holds:** behaviour, attitude, desire, and each one's place in the published group.

**Reading 12. Wanted, allowed, done.** *(Was "The divided wish". I join it to row 10 and take the name.)*
- *Idea:* wanting, against restraint. At Yesod, masculine and feminine.
- *First step, at Netzach:* compare the three by their place in the published group (`soir.norm.z.behavior`,
  `soir.norm.z.attitude`, `soir.norm.z.desire`), and name the one that stands apart.
- *Second step, at Yesod:* set behaviour and attitude beside `aacs.continuum`. **Leave desire out:** it followed sex only [33].
- *Output:* "wants more than it allows itself", "does more than it wants", "permits what it does not seek", or "of
  one mind". Then, whether the acting fits the person's own masculine or feminine position or parts from it.
- *Adds:* today's five rules compare the **raw** facets, which are different kinds of question: how often one acts,
  and how far one agrees. Set against the group, they can be compared fairly. With no place in the table, no word is given.
- *Evidence:* studied. Row 10, some studies, one large, for the second step. For the first, the scale's authors found three distinct parts
  (Penke and Asendorpf 2008). The studies counted masculine and feminine as two amounts; our scale is one line.

**Reading 13. Whose wanting?: WITHDRAWN.**
- *Why:* row 13, "no known relation". SOI-R and empathy correlated at -0.10 in 300 men, too weak to be reliable [28]. The study used general
  empathy, not contagion itself. But I had no evidence on the other side, and the two inputs share no idea.
- *What is left:* the existing rule X-BEHAVIOR-AHEAD-CONTAGION says the same thing. I flag it for the council. I do not change it.

**Reading 22. Two kinds of reserve** (RAADS-R meets SOI-R). **New, from row 11.**
- *Idea:* restraint, meeting trouble with others.
- *Operation:* when `soir.norm.z.behavior` is low, look at attitude, desire and `raadsr.social_relatedness`.
- *Output:* "does not want it" (attitude low too), or "wants it, and finds it hard to reach" (attitude and desire not low, and the social scale at its cut).
- *Adds:* two people with the same low behaviour get two true sentences. In the image, a figure at rest, or one that leans and stops.
- *Evidence:* studied. Row 11, some studies; modest effects.

**Reading 28. Venus and the wish** (the chart meets SOI-R). **New, by statement 40.**
- *Idea:* wanting.
- *Operation:* the planet table, with Venus against `soir.norm.z.desire`. If reading 12 found a wish held back, say so with it.
- *Output:* "the season of Venus, and the wish is awake"; "Venus calls, and the wish is quiet"; "the wish is awake without her season".
- *Adds:* a line joining the timing part to the desire part. In the image, the sway of the body answers the sky or itself.
- *Evidence:* by the form.

**Reading 29. The learned brake** (PAS meets SOI-R). **New, by statement 40.**
- *Idea:* restraint, over wanting.
- *Operation:* when reading 12 says "wants more than it allows itself", or desire stands above behaviour, look at `pas.ei.compensation`,
  `pas.rf.compensation` and `pas.au.compensation`. Name the dimension that was learned against the grain.
- *Output:* "the brake is an old one: it was learned with" the named pole; or "the brake is not from there".
- *Adds:* X-DESIRE-HELD-PAS-COMP says this on raw facets. This names the pole, and gives the case where PAS shows none. In the image, the held joint.
- *Evidence:* theory.

*Not taken:* row 12, "Act ahead of wish". The owner agreed that SOI-R beside Borderline is said after the gather (statement 17), and it already is.

### 8. Hod: Babylonian, chat and journal

**Arrives.** *Of its own:* birth data and text, by Bet and Ayin. *Of the chart:* all of it, by Zayin and Peh; Mercury is taken up. *Of PAS:* all of it, by Dalet and
Peh; the side held back is taken up. **Holds:** the Babylonian sky, with its gods, signs, omens and which planets were seen; and for text, counts and dates.

**Reading 30. The scribe** (both skies meet the text). **New, by statement 40. It takes in reading 14.**
- *Idea:* the word.
- *Operation:* the planet table, with Mercury against the person's writing. "Strong" means the writing is steady: at least one entry a week over the span,
  as the writing rules already count it. Add Nabû, and `babylonian.visibility.Mercury`.
- *Output:* "Nabû was seen at the birth, his season runs, and the pen is moving"; "his season runs, and the page is still"; "the pen moves without his season".
- *Adds:* one line in the writing part, and the first bond between the Babylonian reading and what the person gives. In the image, marks on the
  surface like writing, bright or faint.
- *Evidence:* by the form. Row 21.

**Reading 31. Hidden and shown** (the Babylonian sky meets PAS). **New, by statement 40.**
- *Idea:* missing side.
- *Operation:* take the planets not seen at the birth (`babylonian.visibility.Saturn` and the other four), and the poles held back from reading 3.
  Set them side by side.
- *Output:* "at your birth" the named god "was in the sky and not seen; in you" the named pole "is there and not shown". One of the two alone gives a shorter line. Neither gives none.
- *Travels:* to Yesod, where the hidden god becomes an attribute of the inner figure (reading 17).
- *Adds:* the write-up already lists the hidden planets, joined to nothing. In the image, a planet's glyph behind the figure and not in front.
- *Evidence:* by the form. Row 21.

**Reading 14. The silence in the writing: folded into reading 30.** A gap in a journal had nothing to meet. Now it meets the scribe.

**Reading 15. Said and written.** *Waits for the text analysis. (Was "The tongue beside the scale". It is row 17. I take its name.)*
- *Idea:* distress, in two views.
- *Operation:* set how much distress the person reports beside the feeling words in their own text.
- *Output:* agree, differ, or not enough text.
- **Changed.** I had compared the RAADS-R language scale with how literally the person writes. The evidence is best on distress and feeling
  words, and text cannot recover a RAADS-R score. It is made at Yesod, where the self-report and the text have both arrived.
- *Evidence:* studied. Row 17, replicated but small for mood and broad traits; conflicting for borderline.

### 9. Yesod: the pair

**Arrives.** Everything: the chart by Tzadi, PAS and the Babylonian sky by Qof, the centre by Resh, and every meeting. *Taken up:* the Moon from both skies, and the
side held back. **Holds:** the contrasexual figure, its four stages and its face, eight type modes, the self and observer view of masculine and
feminine, the AACS, and the pooled lines.

**Reading 16. The pair: apart, facing, joined.**
- *Idea:* the opposites, as masculine and feminine.
- *Operation:* read whether the figure is divergent (`anima_animus.figure.divergent`), and the stage and face of the operative figure.
- *Output:* **Apart:** the figure is divergent, or shows its negative face. **Facing:** neither, at the first two
  stages. **Joined:** neither, at the later stages.
- **Changed.** I had taken a large self-observer gap as proof that the pair is apart. People and those who know them commonly
  disagree, and neither judges better on average [55, 56, 57]. The gap now belongs to reading 23 alone.
- *Adds:* one line for the figure part of the closing summary. The image already has forms for the parted pair, the conjunction and the
  Rebis. This picks the one that fits.
- *Evidence:* by the form. Alchemy: "Rebis, or Two-thing: to shew that the union is not
  effected till the operation is complete" (Museum II, pp. 190-191).

**Reading 17. What the figure carries** (PAS and the hidden god meet the anima or animus).
- *Idea:* missing side.
- *Operation:* take the side held back from reading 3, the least developed mode (`anima_animus.type.inferior`), and the hidden god from reading 31.
  Hand them to the operative figure as its content. Where pole and mode point to the same attitude, inward or outward, mark it as strongly said.
- *Output:* the inner figure in the person's **own** missing qualities. Example: "she carries the
  outgoing side you put away, and the feeling you use least; the planet unseen at your birth stands behind her".
- *Adds:* today the write-up gives the figure's name and stage, which are the same for many people. This makes the
  figure **theirs**. In the image, the figure could take the shape of the held-back pole and the sign of the hidden god.
- *Evidence:* by the form. Jung: the soul holds "all those general human qualities the conscious attitude lacks" (Jung 1923, p. 594).
  "A compensatory relation exists between the persona and the anima" (Jung 1928, p. 207).

**Reading 18. Held tension.** *(Was "Where the spheres pull apart". It is row 18. I join the two and take its name.)*
- *Idea:* the opposites.
- *Operation:* (a) For each of the 15 pooled lines, compare the shares each sphere sent (for example
  `pas.polar_share.PEOPLE` and `raadsr.polar_share.PEOPLE`). (b) Take Da'at's unexplained differences
  (`consistency.unexplained`). Where two point to opposite poles, carry them as a pair, with the person's explanation if they gave one.
- *Output:* "on being with people, two parts of your answers pull opposite ways".
- *Why it matters:* I tried the pooling code with made-up shares. Two spheres pulling fully opposite ways give position
  **0**. Two spheres both in the middle also give **0**. The record is less certain in the first case, but nothing
  says that the spheres disagree. A torn person and an even one get the same place on the line.
- *Adds:* a sentence per torn line. In the image, a point drawn as two that strain apart. How far apart counts is a new choice.
- *Evidence:* theory. Row 18, theory only, for the link from contradiction to an unsettled identity. **I do not take that link.** I
  take only the keeping of the pair. A contradiction is told as a contradiction [52].

**Reading 23. Seen by self, seen by other.** **New, from row 16.**
- *Idea:* two views, of masculine and feminine.
- *Operation:* carry `anima_animus.polarity.self` and the observer's view as two views, with
  `anima_animus.polarity.gap` naming the direction. Neither corrects the other.
- *Output:* "you see yourself as more feminine than someone close to you does", or "you see the same".
- *Adds:* the only outside view in the whole profile. The image already shows the self view in front and the observer's behind.
- *Evidence:* studied. Row 16, some studies that self and others differ; none on this trait.

**Reading 32. The Moon and the figure** (both skies meet the anima or animus). **New, by statement 40.**
- *Idea:* masculine and feminine.
- *Operation:* the lexicon gives the Moon to the anima and the White Queen, and the Sun to the Red King. If `anima_animus.figure.operative` is the
  anima, take the Moon from both skies; if the animus, the Sun; if both, both. Take the Vedic sign (`jyotish.moon_sign`), the Babylonian sign
  (`babylonian.moon_sign`) and how full the Moon was (`babylonian.moon.illuminated`). Then use the planet table, with the figure's higher stages as "strong".
  A Sade Sati phase means Saturn is on the birth Moon: name it as a weight on the figure.
- *Output:* "she wears" the two signs, "and her season runs"; "Saturn lies on her now".
- *Adds:* the figure's dress and light in the image, from the person's own two skies. One line in the figure part. The two skies speak here as two names for one sky, not as two witnesses.
- *Evidence:* by the form.

*Not taken:* row 14, "Inner image and warmth". One study, in men, with scales unlike ours. The paper leaves it just outside its ten.

### 10. Malkhut: the portrait

**Arrives:** everything by Tav. **Holds:** the scene, the write-up, the insights. Its work is to order.

**Reading 19. The colour of each tension.** *This is where the stages of the opus belong.*
- *Idea:* the opposites, by their clearness.
- *Operation:* give a colour to each **tension**, not to the person. **Black:** the two sides have met, and the
  light on them is low. **White:** both sides are clear, and they are still apart. **Red:** an earlier take showed
  the tension, and now, with both clear, the two agree. *Yellow is not assigned.* Nothing we collect would tell it from white or red.
- *Adds:* the write-up can say what is still dark, what is seen, and what has come together. The image can mark the seam between two
  forms in that colour. The existing colouring of the whole surface by Saturn's phases stays.
- *Evidence:* by the form. Alchemy: "Combine two things, decompose them, let them become black. … change
  them to white … at last let the compound change to a deep red" (Museum I, about p. 85). It is "one successive
  disposition to black, white, and red" (Museum II, about p. 257).

**Reading 20. The thread.**
- *Idea:* the opposites.
- *Operation:* order all meetings and tensions by strength, times light, times standing. **Changed:** standing is new. The insight rules already
  weigh "sourced" a little above "proposed" (1.0 and 0.85). The same weights serve here: studied at 1.0, theory and by the form at 0.85. A strong meeting from the
  sky can still lead.
- *Adds:* an opening for the closing summary, which today reads one instrument per paragraph (`modules/writeup/templates/synthesis.json`). In
  the image, the thread sets which two forms the soul is pulled between.
- *Evidence:* none found: design choice.

### What became of the twenty

| | Readings | Count |
|---|---|---|
| Kept, unchanged in substance | 1, 2, 3, 5, 7, 19 | 6 |
| Kept, and corrected or added to | 4, 6, 8, 9, 10, 11, 12, 15, 16, 17, 18, 20 | 12 |
| Withdrawn | 13 | 1 |
| Folded into another | 14, into 30 | 1 |
| Added from the evidence paper | 21, 22, 23, 24 | 4 |
| Added by statement 40 | 25, 26, 27, 28, 29, 30, 31, 32 | 8 |

**So 30 stand. 29 can be built now. Reading 15 waits.** By evidence line: 9 studied, 7 theory, 11 by the form, 3 design choices.

**The evidence paper's eight that I lacked:** all eight are adopted. Told apart (11), Borrowed weather (10), Wanted, allowed, done (12) and Held tension (18)
replace my own versions. Two explanations of pace (21), Two kinds of reserve (22), Seen by self, seen by other (23) and Reading or over-reading (24) are new.

### Which to build first

The first list was ranked only by what a reading adds. This one weighs that **and** its evidence, and puts all of the person's sources through the tree in the
first step, as statement 40 rules.

| Rank | Reading | Evidence | What it adds | On the first list? |
|---|---|---|---|---|
| 1 | **11. Told apart** | studied, large effects | answers the hardest question | no |
| 2 | **9. Empathy balance** | studied | the shape of the person's empathy | yes |
| 3 | **10. Borrowed weather** | studied | where a mood comes from | no |
| 4 | **6, 25, 26, 28, 30, 32. The planet of each sphere** | by the form | one operation, six meetings: both skies at work in every sphere from Chesed to Yesod | new |
| 5 | **3 and 17. Learned against given; What the figure carries** | theory; by the form | PAS through to the soul image: a figure of one's own | yes |
| 6 | **21. Two explanations of pace** | studied on one side | stops a one-sided reading in use now; needs Wechsler scores | new |
| 7 | **23. Seen by self, seen by other** | studied in part | the only outside view; the data exists | new |
| 8 | **22. Two kinds of reserve** | studied, modest | tells apart two people who look the same | new |
| 9 | **12. Wanted, allowed, done** | studied | a fairer comparison than today's | no |
| 10 | **18. Held tension** | theory | keeps the torn from being told as the even | yes |

- **Before them:** the roads (Q6). **With them:** reading 4, the light, since all need it. **After them:** reading 20, the thread, so that the portrait has an opening.
- **Next:** 5, 7, 27, 29, 31. **Then:** 24, 16, 19, 8, 2, 1.
- **Left the first group:** 5 and 7. They are theory, and I had ranked them only by their charm. 20 moves to the end of the first group, since it orders the others.
- **If only a small step is wanted:** ranks 1 to 5. That is three studied readings at Tiferet, both skies, and PAS down to the figure.

### Should any value itself change on the way down?

**No.** I looked for one case and found none. The evidence paper reached the same answer: "None of them needs to alter an
instrument's value."

- **What changing would do.** Suppose a person scores 30 for social relatedness, and passing PAS lifted it to 31. The app
  would say the score "has reached the instrument's 31-point threshold" (`modules/insights/rules/cross.json:18`).
  It had not. The published cut points were tested on unaltered answers.
- **Jung's word for it.** A function "so merged with one or more of the other functions" that it cannot "appear
  alone" is "in an archaic state" (Jung 1923, p. 539). Blended scores would be a step back.
- **What the owner asks for is met.** What comes from above changes how the reading below is **told**.

---

## Q1. Must a sphere's readings come down its own pillar?

**Yes, whole, through every station on it.** The owner has ruled that all data goes through the tree (statement 40). This replaces the seat's first answer.

- **Right pillar:** Jyotish passes Chesed, then Netzach. QCAE passes Netzach.
- **Left pillar:** PAS passes Gevurah, then Hod. RAADS-R passes Hod.
- **What it means for the person.** At each station the passing reading meets the instrument over a shared idea. The chart gives Jupiter to feeling and Venus to
  desire. PAS gives its learned roles to the boundary, and its hidden side to the word. The passage is not a stamp. Something is made at every stop.
- **What becomes of the centre.** This seat first argued that a content must not reach the image without "passing
  through the centre" (`docs/audit/council/jungian-alchemical.md:405-409`). It still does not. A branch of each upper reading enters Tiferet, meets the
  others there, and goes on by Resh. The tradition has both: "Thus by the union of justice and mercy we obtain beauty" (Mathers §47, p. 26), and each sphere is
  "receptive" to the one before and "transmissive" to the one after (§51, p. 27).

The first audit's finding that no side-pillar path has a feed (`modules/structure/tree.json:2520-2522`) is answered by all four.

---

## Q2. Must the descent follow the order of emanation?

**As an order of work, yes. As a single-file road, no.**

- **Order of work.** Each sphere opens only when those above it have finished, because its meetings need them. Taken in the traditional
  order, every need is met. No other order had to be invented.
- **Not single file.** The horizontals would have to carry readings sideways, and Resh and Tzadi would go idle (`question.md`, course B). The pillars and
  diagonals already bring everything to every sphere, always downward.
- **A correction to this seat.** The first council paper said the opus "cannot skip its stages". The alchemists say the operations are "one operation, one thing" (Museum
  II, about p. 257). No stage is skipped now: each reading passes each station of its pillar.

---

## Q3. What may "filtering the light" mean in this build?

**The filter is the idea.** The whole reading passes. Out of it, each sphere takes up what shares its own idea, makes the new reading, and sends all of it on.

| Meaning | Ruling |
|---|---|
| **(a)** Nothing beyond Da'at's gate | Too little. The gate shuts out only what is absent |
| **(b)** Order and provenance only | True, but it is a record, not a filter |
| **(c)** Each sphere receives according to its need | **Yes.** "Influence according to their need only" (Etz Chaim 1:2, as quoted in `docs/audit/council/resolution.md:219-222`). It is what the sphere **takes up**. Nothing is held back from the person |
| **(d)** Each sphere alters the values | **No** |

**For each pair on a pillar or crossing**

| Path | What passes whole | (c) What the sphere takes up | (d) What altering would be | What (d) would do to the person |
|---|---|---|---|---|
| 5 Gimel | Jyotish to Chesed | Jupiter | empathy raised or lowered by a period | an empathy score that moves with the calendar |
| 6 Dalet | PAS to Gevurah | role, openness, Digit Symbol | rigidity raising autism scores | false threshold crossings |
| 7 Kaf | Jyotish, PAS and QCAE to Netzach | Venus; the learned brake | desire adjusted | a false place in the published group |
| 8 Peh | PAS, Jyotish and RAADS-R to Hod | the side held back; Mercury | word counts reweighted | the person's own words miscounted |
| 13 Zayin | Jyotish to Gevurah | Mars | a cut point moved by a period | a threshold that comes and goes |
| 15 Tet | PAS to Chesed | openness | empathy corrected for temperament | empathy no longer the person's own answers |
| 14, 16, 17, 18 | the upper four to Tiferet | the Sun; the surface; contagion; sense load | the criteria altered | undone once already, on the owner's word (statements 16 and 17) |
| 9, 21, 22 | all to Yesod | the Moon; the missing side | the anima score altered | the figure would stop being the person's own |

**The contact with other data that already exists:** the birth with the sky tables (Chokhmah, Hod); SOI-R with
the published group (Netzach); overlapping questions compared (Da'at); the Borderline coordinate and its feeds (Tiferet;
`modules/borderline/feeds.py:11-22`); 15 pooled lines (Yesod; `modules/descent/pool.py`); 38 of the 190 insight
rules (Malkhut; counted for this paper). Each makes a new thing beside the originals. The thirty readings extend that pattern.

---

## Q4. How should answers enter the lower spheres?

**From Keter, by the shortest road down. Where two roads tie, by the sphere's own pillar.** Checked by script
against `tree.json`, this gives one road for each sphere:

| To | Paths | Letters | Same as T9? |
|---|---|---|---|
| Chokhmah | 11 | He | already ruled |
| Binah | 12 | Vav | already ruled |
| Chesed | 11, 5 | He, Gimel | **new**; T9 noted it and did not adopt it |
| Gevurah | 12, 6 | Vav, Dalet | **new**; as above |
| Tiferet | 4 | Bet | not in T9 |
| Netzach | 4, 19 | Bet, Samekh | yes |
| Hod | 4, 20 | Bet, Ayin | yes |
| Yesod | 4, 9 | Bet, Resh | yes |

(T9 is in `docs/OPEN-ITEMS.md:219-223`.)

The answers travel **sealed**: a sphere on the way does not open answers that are not its own, and the record says so. An earlier Lurianic seat refused
the side roads because they pass stations that "do not see the answers" (`docs/audit/architecture-council/lurianic-scholar.md:98-100`).
But it defended the road through Tiferet, because passing its circle "is not the composite reading the answers" (lines 94-96). The
same defence covers both.

---

## Q5. The idle horizontals and diagonals

**The horizontals stay still, and that is right. All four idle diagonals go live.**

- **The horizontals are the tension itself.** In each triad there "is a duad of opposite sexes, and a uniting
  intelligence which is the result" (Mathers §52, p. 27). The two scales do not pour into each other. They meet in the
  sphere below: Jyotish and PAS at Chesed and at every sphere after, QCAE and RAADS-R at Tiferet (reading 9), SOI-R and Hod at Yesod. "Nothing
  moves up or sideways to make a count come out" (`docs/audit/tree-council-4/resolution.md:244-245`) stands. I do not argue against it.
- **Zayin 13: live.** It brings the chart to Gevurah, where Mars meets the boundary (reading 25).
- **Tet 15: live.** It brings PAS to Chesed (reading 5). It was put off for want of a "computation defined in qcae.md" (`tree.json:4222-4226`).
  This paper offers one.
- **Samekh 19: live,** for SOI-R's answers, the birth date and sex, and RAADS-R on its way to Netzach (reading 22).
- **Ayin 20: live,** for birth data and text. No feed into Borderline (T18).

---

## Q6. The whole flow

### Four movements

The names of the operations in the last column are from general knowledge, not verified against a text, except where quoted above.

| Movement | What happens | In the opus |
|---|---|---|
| **1. The giving** | All enters Keter whole, is divided, and goes down sealed to each sphere | the one matter divided |
| **2. The rising** | Overlapping answers rise to Da'at and are measured, already ruled lawful (`docs/audit/tree-council-3/resolution.md:440-450`) | the parts weighed |
| **3. The reading** | Each sphere opens in the order of emanation, reads its answers, receives all from above, holds its meetings, passes all on | combined, blackened, whitened |
| **4. The return** | Malkhut shows the portrait. Retakes and new pages come back **to Keter** as a new giving | the work begun again |

### The one rule of the roads

- **The main road.** A reading goes to Yesod down its own pillar, through every station on it.
- **The branches.** It also goes to every other sphere below it by the shortest road down. Where two tie, by the pillar of the sphere that receives.
- **At Yesod** the branches rejoin the main road. Each reading is counted **once**, with the list of stations it passed.
- **Meetings** leave their sphere by that sphere's own main road.

### Everything collected, station by station

Every main road ends with Tav (10), Yesod to Malkhut.

| What is given | Sphere | Down to the sphere | Main road to Yesod, and stations passed | Branches |
|---|---|---|---|---|
| "About you" | Keter | stays | 4, 9: Tiferet | with the answers |
| Birth date, time, place | Chokhmah: **Jyotish** | 11 | **5, 7, 21: Chesed, Netzach** | Gevurah 13; Tiferet 14; Hod 13, 8 |
| Wechsler, PASQ | Binah: **PAS** | 12 | **6, 8, 22: Gevurah, Hod** | Chesed 15; Tiferet 16; Netzach 15, 7 |
| Measures, made not given | Da'at | read by rising | 4, 9: Tiferet | none |
| QCAE, arousal block | Chesed | 11, 5 | 7, 21: Netzach | Tiferet 17; Hod 17, 20 |
| RAADS-R, cover page | Gevurah | 12, 6 | 8, 22: Hod | Tiferet 18; Netzach 18, 19 |
| Borderline, PAI-BOR | Tiferet | 4 | 9 | none: see below |
| SOI-R; birth date and sex | Netzach | 4, 19 | 21 | none |
| Birth data, second sky: **Babylonian** | Hod | 4, 20 | 22 | none; it meets the chart, PAS and the text at Hod, and the figure at Yesod |
| Chat and journal | Hod | 4, 20 | 22 | none |
| Anima / Animus, observers; AACS | Yesod | 4, 9 | already there | none |

- **Borderline has no branch to Netzach or Hod.** The owner agreed that it speaks with SOI-R after the gather (statement 17). If "all data" is meant to reach there too, Samekh and
  Ayin are open.
- **What this changes from today.** Jyotish, PAS, QCAE and RAADS-R all run through Tiferet now. Their main roads move to the pillars, and today's roads become branches.

### Where each source meets

| Sphere | From the chart | From PAS | From the Babylonian sky | Between instruments |
|---|---|---|---|---|
| Chesed | 6 | 5 | | |
| Gevurah | 25 | 7, 8, 21 | | |
| Tiferet | 26 | 27 | | 9, 10, 11, 24 |
| Netzach | 28 | 29 | | 12, 22 |
| Hod | 30 | 31 | 30, 31 | |
| Yesod | 32 | 17 | 17, 32 | 15, 16, 18, 23 |

### Da'at's place

It stands between the rising and the reading. Its gate stays at the gather, applied once, with the one exception
the owner ruled for the self-harm answer (`modules/descent/gather.py:35-40`). I do not propose a stricter gate. Closing on low fidelity would take
readings away from people. Dimming tells the truth and withholds nothing.

### The paths, counted

| | Paths | Count |
|---|---|---|
| Carry today | 4, 9, 10, 11, 12, 14, 16, 17, 18, 21, 22 | 11 |
| Added by the main roads | 5, 6, 7, 8 | 15 |
| Added by the branches and the giving | 13, 15, 19, 20 | **19** |
| Rightly still | 1 Shin, 2 Alef, 3 Mem | |

### The vote

**Course C, completed (course M).**

| Course | View |
|---|---|
| A. Keep and record | closed by statement 36 |
| B1. Single file, stamp only | against; its order of work is taken in |
| B2. Single file, values altered | **strongly against** |
| C. Whole readings down the side pillars | **for**, with the branches, the giving through Keter, and the meetings |

**Cost.** Large if all is built, medium for ranks 1 to 5. I have not built or timed it.

- **The roads.** Changing the routes alone is unsafe: the reader found that 47 of 220 readings silently vanish. With the gather's list of stations widened as well, all 220
  values were identical (`question.md`, course C). The gather must also count each reading once, though it arrives by several roads. The design's rule "one passage per reading"
  (`docs/design/essence.md`, section 2) would become "one main road per reading".
- **The meetings.** A meeting step in the descent, the four PAI-BOR scales brought back, the write-up, the image maps, the tests and the chart.
- **Existing rules** that say the same as a meeting must read the meeting, or the person is told the same thing twice.

**Undo.** Each reading is made fresh and never stored. Removing one removes its sentence and its image detail. The routes go back by reverting one file and the gather's list. Keter's record of
the giving can stay or be dropped.

**If the owner does not answer the questions below:** the rulings already given stand. Nothing is built from this paper until the council has ruled.

**What would change my vote**

- **On the crossings:** a primary text, read in full, that forbids a sphere to send to one not on its own pillar.
- **On single readings:** later evidence against a pair.
- **To B2, for one pair only:** a published, tested formula joining those two instruments.

### Questions for the owner

*Settled:* new readings at Tiferet are allowed, with the coordinate untouched (statement 38). All sources go through (statement 40).

1. **Is this the alteration of Keter you meant?** *Recommendation:* the one gate of the giving. *Cost:* small, since the
   code nearly does it. *Until answered:* Keter stays as it is. *Undo:* drop the record of the giving.
2. **All, or the first ranks?** *Choices:* all 29 now; the ten ranks; or ranks 1 to 5. *Recommendation:* the roads and ranks 1 to 5, then judge the portrait they make. *Until answered:*
   none is built.
3. **Should Borderline also go down to Netzach and Hod?** In statement 17 you agreed that it speaks with SOI-R after the gather. *Choices:* leave it so, or open Samekh and Ayin to it. *Recommendation:*
   leave it, because the pair is already told. *Until answered:* it stays after the gather.

---

## What a person using the app would see differently

- **The write-up** would open its closing summary with the strongest tension in the person. Then it would say how the parts
  bear on each other: what feeds a mood, what the season asks, what is held back, what the inner figure carries.
- **The two skies** would stop being a separate chapter. Each sphere's part would name its planet and season.
- **New insight cards,** or fuller ones, where two things meet. Some existing cards would be told more exactly.
- **The image** would show tensions as tensions, and an inner figure dressed from the person's own two skies and own missing side.
- **The routes** behind the expander would show the pillars, station by station.
- **Softer words** where the light is low. **No scores on screen,** as now (`TODO.md:51-52`).

Not everyone gets every reading. I worked readings 3, 5 and 7 by hand on the project's full sample. Reading 3 spoke, with two held-back poles. Readings 5 and 7
gave no word of note, because the scores were in the middle or under the cut.

## What would not change

- Stored answers, and where they are kept.
- Every score, scale, cut point and norm position.
- The Borderline coordinate and its nine feeds.
- The pooled positions.
- The rule that no reading alters another station's value.

---

## The studies

The studies are listed in section 9 of the evidence paper, with addresses and how much of each was read. I rely on its reading, except for two that it does not
list. I read those as abstracts, through Europe PMC (<https://europepmc.org>):

| Short name | Study | Address |
|---|---|---|
| Hull 2017 | "Putting on My Best Normal": Social Camouflaging in Adults with Autism Spectrum Conditions | <https://doi.org/10.1007/s10803-017-3166-5> |
| Penke and Asendorpf 2008 | Beyond global sociosexual orientations | <https://doi.org/10.1037/0022-3514.95.5.1113> |

**On the QCAE's two sums.** Its authors found the split into understanding and feeling fitted best [1]. A Turkish study did not support it [3]. Readings 6 and 9
use the sums, so the five parts should stay visible beside them.

## What I did not check

- **None of the readings has been built.** The only code I ran on them is the pooling trial in reading 18. The roads were checked by script against the tree file, not in the
  descent. No reading was tried on real people.
- **How often each planet is in season** was not counted. Three periods run at once, so a person has at most three planets in season. Rahu and Ketu have no sphere here, so a person can also have none.
- **The evidence paper's own studies** were not re-read by me, except the abstracts of [1], [3], [7], [12] and [17], which I had read for the first version.
- **Fludd's list of planets** was not opened at its source. It is recall in the first council's paper. A different list exists for the seven letters, and it agrees only at Chesed and Gevurah.
- **The outside books were read at the passages quoted,** not whole. "About p." marks a page placed from nearby headings.
- **Etz Chaim, Pardes, and Jung's alchemical books were not opened.**
- **I did not read every earlier council paper end to end.**
- **Whether every chat or journal upload can carry a Keter record** was not traced through the intake tool.
- **The other seats' papers were not read.**
