# Fifth tree council: Jungian-alchemical seat

Council of 2026-12-27 on the descent of the light. The question is in [`question.md`](question.md).
Three statements of the owner are answered here (`docs/VISION.md`):

> I noticed the data is not traveling along diagonal lines nor vertically sphere to sphere all the way
> down. is this not out of compliance for the filtering of the light of god? how can we expect divine
> results with a system out of step? (statement 35)

> keter needs to be altered then. workshop a truly occult flow of the data we collect through the sefira
> and access resources as needed. (statement 36)

> what are useful transformations to apply at each sphere to help generate the final profile at the end?
> there must be ways these dimensions of data interplay at each interaction point and continue traveling
> downstream. (statement 37)

Statement 36 closes the course "keep the build and record the question". Statement 37 asks for real work at
each sphere. So the heart of this paper is **The work of each sphere**, with the whole flow in Q6. This is
one seat's position. The ruling is for the chair and the owner.

**How the sources stand**

- Project papers and code are cited by file and line, as they stood on 2026-12-27.
- Books opened for this paper, in machine-scanned text. Quotes are exact, with line-break hyphens removed:
  - **Mathers 1887:** *The Kabbalah Unveiled*, <https://archive.org/stream/b24884443/b24884443_djvu.txt>
  - **Museum I and II:** *The Hermetic Museum*, Waite's 1893 edition of alchemical tracts,
    <https://archive.org/stream/b24927363_0001/b24927363_0001_djvu.txt> and
    <https://archive.org/stream/b24927363_0002/b24927363_0002_djvu.txt>
  - **Jung 1923:** *Psychological Types*, Baynes translation (1933 impression),
    <https://archive.org/stream/psychologicaltyp00jung_1/psychologicaltyp00jung_1_djvu.txt>
  - **Jung 1928:** *Two Essays on Analytical Psychology*,
    <https://archive.org/stream/in.ernet.dli.2015.222135/2015.222135.Two-Essays_djvu.txt>
- Psychological studies were read as **abstracts only**, through Europe PMC. Their addresses are at the end.
- Mathers is Hermetic. The project's tree is Lurianic. I use Mathers as a witness, not as the authority.
- Etz Chaim is quoted only as the project's councils quoted it.
- Anything else from outside is marked "from general knowledge, not verified against a text". No ruling here
  rests on such a line alone.

---

## The seat's short answer

1. **The owner is right on both counts.** The tree draws the readings coming down, but not the person's
   answers going to the spheres. And very little happens between instruments on the way. The closing part of
   the write-up shows it: apart from the opening date line, each of its paragraphs reads **one** instrument
   (`modules/writeup/templates/synthesis.json`).
2. **Keter should be altered.** Everything a person gives should enter there, whole, and be divided there.
3. **Each sphere should make new readings where two things meet.** This paper names **twenty**. Nineteen can be
   built now. One waits for the text analysis. Each is a word and a direction, never a score.
4. **The two readings that meet travel on unchanged, beside the new one.** No sphere should alter another's
   number. That would be invented, and it would make published thresholds false.
5. **The whole readings keep coming through the centre, Tiferet.** The side pillars and diagonals carry what
   the lower sphere needs for its meeting.
6. **The seat's own thread** runs Binah, Yesod, Malkhut. Binah names the side of the person that is held back.
   Yesod gives that side to the anima or animus. Malkhut makes the image from it.
7. **Result:** 17 of 22 paths carry something real, against 11 today. The portrait gains sentences and image
   details about how the parts of the person pull on each other. No stored answer or score changes.

**Vote: a course of this seat's own, called here course M ("the centre carries the light, the pillars carry the
meetings").** Not B1, B2 or C as put.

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

One shape serves all twenty, so one piece of code can make them.

| Part | Content |
|---|---|
| **Name** | for example "The ground of feeling" |
| **Word** | which case holds. Never a number shown to the person. "No word" is allowed |
| **Kind** | *agreement*, *tension* (two sides differ and both are kept), or *ground* (one tells how to read the other) |
| **Strength** | 0 to 1, by the ramp the insight rules already use. It orders things. It is not shown |
| **Light** | the lower of the two fidelities, set by Da'at |
| **From** | the two readings, the sphere and the path |

- **How it is worked out.** The conditions use the insights engine's own language and its existing thresholds:
  a QCAE item average of 3 or more, or 2 or less; the published RAADS-R cut points
  (`modules/insights/rules/thresholds.json`). Where I needed a new line, I say so.
- **When.** At every descent. Never stored, as the pooled positions are not.
- **Why a tension is kept.** An average of two opposites says "middle", which is false. Jung: "the energy
  created by the tension of the opposites flows into the mediatory expression" (Jung 1923, about p. 609). The
  opposites worked on together make "the living symbol" (about p. 610). In this system the mediatory
  expression is the soul image. It needs the tension itself to feed on.

**The grounding labels**

- **Instrument:** the instrument's own literature, as the project holds it, says this.
- **Study:** a published study supports the link. I read its abstract.
- **Jung / alchemy:** a passage opened for this paper.
- **Symbolic:** it stands on the project's occult frame.
- **Design:** a sensible choice of ours, with no source.

### 1. Keter

**Arrives:** everything the person gives. **Holds:** birth date, time and place, `subject.sex_at_birth`,
`subject.gender_identity`.

**Reading 1. The giving.**
- *Operation:* list what was given, when, by whom, and which spheres have received nothing yet.
- *Adds:* the first line of the write-up could say what the portrait rests on and what is still dark. It is
  the date line (WHOLE-ASOF) made fuller.
- *Grounding:* Mathers §42; design.

### 2. Chokhmah: Jyotish

**Arrives:** birth data and the record of the giving, by He. **Holds:** the birth positions, the major,
sub- and sub-sub-periods, and Saturn's passages (`jyotish.periods.mahadasha`, `jyotish.saturn.transits`).

**Reading 2. The sky over the giving.**
- *Operation:* for each set of answers, look up the period and the Saturn phase that ran on the day it was given.
  The dates are already computed for the whole life. This is a lookup.
- *Output:* a tag that travels with each take: "given in Saturn and Mars, Sade Sati setting".
- *Adds:* the write-up's "what changed" part could say under which sky each take was given. The rule that asks
  for a retake after a period change (X-RETAKE-AFTER-PERIOD-CHANGE) could then show both sides.
- *Grounding:* the dates are exact. That the period matters is symbolic.
- *Note:* the colour stages tied to Saturn are already made here by the lexicon. I do not repeat them.

### 3. Binah: PAS

**Arrives:** the Wechsler scores or PASQ answers, by Vav. **Holds:** three dimensions at three levels (born,
learned, adult surface), and Digit Symbol.

**Reading 3. The side held back.** *This is the seat's most important reading.*
- *Operation:* for each of the three dimensions, compare the pole the person was born with
  (`pas.ei.primitive`, `pas.rf.primitive`, `pas.au.primitive`) with the pole they appear to have after
  compensation. The engine already works out "appears". Where the two differ, name the born pole as held back.
- *Output:* up to three named poles, each marked "held back" or, with the engine's repression test, "sealed".
  Example: "born outgoing, lives turned inward".
- *Travels:* to Chesed by Tet, Gevurah by Dalet, and Yesod by Yod and Resh.
- *Adds:* a line in the PAS part, and the matter for reading 17. In the image, the shell already takes the
  opposite pole's shape over the core (`docs/visualizer/forms.md`, section 2.7). This gives it words.
- *Grounding:* **instrument.** Compensation is "stable adjustments toward the opposite pole", and it "carries
  tension" (`docs/modules/pas.md:28`).

### Da'at: the measure

**Arrives:** overlapping answers, rising, and each module's coverage. **Holds:** the consistency check (98 groups
of overlapping questions) and fidelity.

**Reading 4. The light on a meeting.**
- *Operation:* for any two readings that meet, take the lower of the two fidelities (`clarity.pas`,
  `clarity.qcae` and the like).
- *Output:* clear, veiled or dark. A dark meeting is still made. It is told softly, as "may be".
- *Adds:* the ranking of cards, the certainty of each sentence, and how sharply the image shows that part.
- *Grounding:* the seat's reading of Da'at's masach. The number is the project's own. Today's gate only checks
  that a module has any data at all (`modules/visualizer/maps/clarity.json:341-345`). It never dims
  anything. Fidelity does.
- *Care:* insight ranking already uses a kind of average of the fidelities (`modules/insights/engine.py:1100-1102`). I
  propose the lower one for meetings, because a meeting is only as sure as its weaker side. That would move some
  cards up or down. Fidelity must count once, not twice.

### 4. Chesed: QCAE

**Arrives:** the QCAE answers and Chokhmah's running period, by Gimel. Binah's poles, by Tet. **Holds:**
perspective taking, online simulation, emotion contagion, peripheral and proximal responsivity, and their two sums:
understanding others (`qcae.cognitive`) and feeling with them (`qcae.affective`).

**Reading 5. The ground of feeling** (Tet: Binah meets Chesed).
- *Operation:* set `qcae.emotion_contagion` on the born pole of `pas.rf.primitive`.

| | Catches feelings strongly | Hardly catches them |
|---|---|---|
| **Born open** (F) | *Grown from the ground:* it was always so | *Held down:* the openness is there, under a lid |
| **Born insulated** (R) | *Taken on:* learned, or unguarded where a guard is expected | *Still ground:* steady by nature |

- *Adds:* two cells exist as rules today (X-CONTAGION-PAS-F and X-CONTAGION-LOW-PAS-R). A third exists in a
  near form (X-SPLIT-COG-PAS-F). **"Taken on" is missing today.** The same empathy score is told four ways.
- *Image:* how much of the viewer's movement the figure takes up is already set by QCAE. The ground could set
  whether it does so from its core or only at its surface.
- *Grounding:* **design,** on the project's reading of the PAS poles as "wide, sensitive" and "narrow, focused,
  insulated" (`docs/modules/pas.md:22`). No published test joins the two instruments that I know of.

**Reading 6. The season of feeling** (Gimel: Chokhmah meets Chesed).
- *Operation:* set `jyotish.mahadasha` being Saturn, or any Sade Sati phase, beside the balance of
  understanding and feeling (`qcae.split`).
- *Output:* "cold sky, cool heart" (they agree), or "warm heart under a cold sky" (a tension). In other
  periods, no word.
- *Adds:* the first exists as X-SATURN-SPLIT-COG. The second is new. It could join sky colour and figure warmth.
- *Grounding:* **symbolic** only: Saturn as the cold old man, in the project's lexicon.

### 5. Gevurah: RAADS-R

**Arrives:** the RAADS-R answers and Binah's poles, by Dalet. **Holds:** social relatedness, circumscribed interests, language,
sensory motor.

**Reading 7. The price of fitting in** (Dalet: Binah meets Gevurah).
- *Operation:* set the role pole of PAS (born, and as it appears) beside `raadsr.social_relatedness` at its
  published cut.

| Role in PAS | Social scale at or over the cut | Under the cut |
|---|---|---|
| **Adaptive, but learned** | *Fits in by effort:* a mask that costs | *Learned ease* |
| **Adaptive by birth** | *Easy face, hard ground* | *At home among people* |
| **Appears set in a few roles** | *Roles do not come* (exists: X-PAS-U-SOCIAL) | *Few roles, by nature* |

- *Adds:* "Fits in by effort" is new, and it is one of the most useful sentences the profile could gain. In the
  image, PAS already drives a mask worn over the form. This says when the mask is heavy.
- *Grounding:* **study,** in part. In a qualitative study, autistic adults described camouflaging as "masking and
  compensation techniques", with "exhaustion" and "threats to self-perception" (Hull 2017, 92 adults). That the
  PAS pole measures the same thing is **design**.

**Reading 8. The door of the senses** (Dalet).
- *Operation:* set the born openness of `pas.rf.primitive` beside `raadsr.sensory_motor` and
  `raadsr.circumscribed_interests` at their cuts.
- *Output:* "no door" (open and flooded), "walls, and it still gets in" (insulated and flooded), "one lit room"
  (insulated and deeply focused; exists as X-CI-PAS-R), "wide and unhurt" (open and not flooded).
- *Adds:* a sentence on what kind of quiet the person needs. In the image, whether a startle comes through an
  open surface or a wall.
- *Grounding:* **design,** from the PAS wording above.

### 6. Tiferet: Borderline, and the crossing of the upper four

**Arrives:** its own answers by Bet. All upper readings and meetings, by Chet, Yod, Lamed and Nun. **Holds:** the
nine criteria, the Bollas positions, and the coordinate with its nine feeds. *All three readings below are new
things beside the coordinate. None enters it.*

**Reading 9. The shared word** (Lamed and Nun meet).
- *Operation:* set understanding others (`qcae.cognitive`) and feeling with them (`qcae.affective`) beside
  `raadsr.social_relatedness`.
- *Output:* "feels but cannot read" (agreement), "reads well and it costs" (tension), "unconfirmed" (the two
  instruments disagree), or none.
- *Adds:* the QCAE and RAADS-R rules exist and speak after the gather. This makes the finding **at** the heart, so
  Yesod and the image can use it.
- *Grounding:* **study,** and it is the best supported pair here. Autistic adults scored lower on perspective
  taking and online simulation, and on none of the feeling scales but peripheral responsivity (Shirayama
  2022; 28 autistic adults, 24 others). It is small, and it used another autism scale.

**Reading 10. Whose feeling is it?**
- *Operation:* set `qcae.contagion_vs_perspective` (others' feelings come in while their point of view is lost)
  beside `borderline.dsm.3` (unsteady self).
- *Output:* "no wall between self and other" (both high), "floods in, but knows itself" (first only), "unsteady
  from within" (second only).
- *Adds:* extends the rule X-BORDERLINE-EMPATHY-SIGNATURE, which counts criteria. This names **which** one. In the
  image, it could decide whether the shapes that come close pass through the outline or stop at it.
- *Grounding:* **study** for the first half. A pooled review found "significantly higher emotion contagion" in
  borderline personality (Blunden 2024, 22 studies). The link to identity is **design**. The line between high
  and low would be the half-way mark, a new choice.

**Reading 11. Two roots of one trouble.**
- *Operation:* when relationships or moods are marked in the borderline criteria (`borderline.dsm.2`,
  `borderline.dsm.6`) and `raadsr.autistic_overlap` is also past its cut, name both roots and choose neither.
- *Output:* a held tension: "this storm has two possible roots".
- *Adds:* two rules exist for the insights (X-BORDERLINE-OR-AUTISTIC-SOCIAL and X-BORDERLINE-OR-SENSORY). Here it
  travels on and changes **how** the borderline part is worded, not its numbers.
- *Grounding:* **study.** People with a borderline diagnosis "have elevated autistic traits", "suggesting an
  overlap" (Dudas 2017; only 23 borderline patients).

### 7. Netzach: SOI-R

**Arrives:** its answers, and the birth date and sex from Keter, by Samekh. Emotion contagion and reading 5 from Chesed, by Kaf.
**Holds:** behaviour, attitude, desire, and each one's place in the published group.

**Reading 12. The divided wish.**
- *Operation:* compare the three by their place in the published group (`soir.norm.z.behavior`,
  `soir.norm.z.attitude`, `soir.norm.z.desire`), and name the one that stands apart.
- *Output:* "wants more than it allows itself", "does more than it wants", "permits what it does not seek", or "of
  one mind".
- *Adds:* today's five rules compare the **raw** facets. Those are different kinds of question: how often one acts,
  and how far one agrees. Set against the group, they can be compared fairly. This is a correction as much as an addition.
  When the person has no place in the table, no word is given.
- *Grounding:* **study.** The scale's authors found three "theoretically meaningful components" with distinct effects
  (Penke and Asendorpf 2008). How far apart counts as "apart" is a new choice.

**Reading 13. Whose wanting?** (Kaf: Chesed meets Netzach).
- *Operation:* when behaviour stands above desire in reading 12, look at `qcae.emotion_contagion`.
- *Output:* "another's wanting becomes one's own" (contagion high; exists as X-BEHAVIOR-AHEAD-CONTAGION, but on raw
  facets), or "not from another's mood" (contagion low).
- *Adds:* one sentence. In the image, whether the figure's advance starts in itself or answers someone.
- *Grounding:* **design.** I searched for a study joining the two and found none. It is the weakest of the
  psychological readings.

### 8. Hod: Babylonian, chat and journal

**Arrives:** birth data and text, by Ayin. RAADS-R language, by Peh, once text is analysed. **Holds:** the
Babylonian sky; and for text only counts and dates. *No meaning is read from the words today.*

**Reading 14. The silence in the writing.**
- *Operation:* set the longest gap (`journal.max_gap_days`) against the whole span (`journal.span_days`). Name the
  writing "steady" or "broken by a silence". The line could be a quarter of the span, a new choice. The gap's own dates are
  not kept now. If they were, Yesod could add which sky ran over it, from reading 2.
- *Adds:* a line in the writing part. In the image, a still place in the rhythm.
- *Grounding:* **design.** It says that there was a silence, never why.

**Reading 15. The tongue beside the scale** (Peh: Gevurah meets Hod). *Waits for the text analysis.*
- *Operation:* set `raadsr.language` beside how literally the person in fact writes.
- *Output:* "says so and writes so", or "says so, but does not write so".
- *Grounding:* the tree already adopts this path for when the analysis exists
  (`modules/structure/tree.json:4201-4206`). It places the comparison at Da'at. I would make the meeting at Hod, where the words
  are, and leave the measure to Da'at. Doing it today would be invention.

**Refused here:** comparing the Babylonian sky with the Jyotish one as two witnesses. Both start from the same birth
moment. Their agreement proves nothing about the person.

### 9. Yesod: the pair

**Arrives:** everything. **Holds:** the contrasexual figure, its four stages and its face, eight type modes, the
self and observer view of masculine and feminine, the AACS, and the pooled lines.

**Reading 16. The pair: apart, facing, joined.**
- *Operation:* read three things together: the gap between self and observer (`anima_animus.polarity.gap`),
  whether the figure is divergent (`anima_animus.figure.divergent`), and the stage and face of the operative figure.
- *Output:* **Apart:** the gap is large, or the figure divergent. **Facing:** the gap is small, but the figure is at its first two
  stages or shows its negative face. **Joined:** the gap is small, the figure is at its later stages, and its face is positive.
- *Adds:* one line for the figure part of the closing summary. The image already has forms for each: the parted pair, the conjunction, the
  Rebis. The lexicon lights them singly. This picks the one that fits.
- *Grounding:* **alchemy and Jung.** The substance is called "Rebis, or Two-thing: to shew that the union is not
  effected till the operation is complete" (Museum II, pp. 190-191). So "joined" must be earned by all
  three signs. Projection is where "a subjective content is estranged from the subject" (Jung 1923, about p. 582). The
  thresholds are the project's own.

**Reading 17. What the figure carries.** *The seat's second key reading.*
- *Operation:* take the held-back poles from reading 3, and the least developed mode (`anima_animus.type.inferior`).
  Hand them to the operative figure as its content. Where both point to the same attitude, inward or outward, mark
  it as strongly said.
- *Output:* a short description of the inner figure in the person's **own** missing qualities. Example: "she carries the
  outgoing side you put away, and the feeling you use least".
- *Adds:* today the write-up gives the figure's name and stage, which are the same for many people. This makes the
  figure **theirs**. In the image, the figure's form could take the shape of the held-back pole.
- *Grounding:* **Jung.** The soul holds "all those general human qualities the conscious attitude lacks" (Jung 1923,
  p. 594). "A compensatory relation exists between the persona and the anima" (Jung 1928, p. 207). That the PAS held-back pole
  is such a quality is **the seat's inference**. The anima score itself is not touched.

**Reading 18. Where the spheres pull apart.**
- *Operation:* for each of the 15 pooled lines, compare the shares each sphere sent (for example
  `pas.polar_share.PEOPLE` and `raadsr.polar_share.PEOPLE`). Where their averages point to opposite poles, name it.
- *Output:* "on being with people, two parts of your answers pull opposite ways".
- *Why it matters:* I tried the pooling code with made-up shares. Two spheres pulling fully opposite ways give position
  **0**. Two spheres both in the middle also give **0**. The record is less certain in the first case, but nothing
  says that the spheres disagree. A torn person and an even one get the same place on the line.
- *Adds:* a sentence per torn line. In the image, a point on the line drawn as two that strain apart.
- *Grounding:* **Jung** for keeping the tension; **design** for the method. How far apart counts is a new choice. This is the
  most clearly missing thing in the present build.

### 10. Malkhut: the portrait

**Arrives:** everything by Tav. **Holds:** the scene, the write-up, the insights. Malkhut has no matter of its
own, so its work is to order.

**Reading 19. The colour of each tension.** *This is where the stages of the opus belong.*
- *Operation:* give a colour to each **tension**, not to the person. **Black:** the two sides have met, and the
  light on them is low. **White:** both sides are clear, and they are still apart. **Red:** an earlier take showed
  the tension, and now, with both clear, the two agree.
- *Yellow is not assigned.* Nothing we collect would tell it from white or red.
- *Adds:* the write-up can say what is still dark, what is seen, and what has come together. The image can mark the seam between two
  forms in that colour. The existing colouring of the whole surface by Saturn's phases stays.
- *Grounding:* **alchemy** for the order: "Combine two things, decompose them, let them become black. … change
  them to white … at last let the compound change to a deep red" (Museum I, about p. 85). It is "one successive
  disposition to black, white, and red" (Museum II, about p. 257). The match of colours to clarity is **symbolic**.

**Reading 20. The thread.**
- *Operation:* order all meetings and tensions by strength times light. The first is the thread.
- *Adds:* an opening for the closing summary, which today has none. The other paragraphs follow it. In
  the image, the thread sets which two forms the soul is pulled between.
- *Grounding:* **design**, on this seat's rule that the image grows from the held tension.

### Which to build first

If the owner wants a first step, I would build seven: **3** (the side held back), **5** (the ground of
feeling), **7** (the price of fitting in), **9** (the shared word), **17** (what the figure carries), **18** (where the spheres
pull apart) and **20** (the thread). Reading 4, the light, comes with them because all need it. They carry most of the gain.
The weakest are 6, 13 and 14. They could be left out with little loss.

### Should any value itself change on the way down?

**No.** I looked for one case and found none.

- **What changing would do.** Suppose a person scores 30 for social relatedness, and passing PAS lifted it to 31. The app
  would say the score "has reached the instrument's 31-point threshold" (`modules/insights/rules/cross.json:18`).
  It had not. The published cut points were tested on unaltered answers.
- **Jung's word for it.** A function "so merged with one or more of the other functions" that it cannot "appear
  alone" is "in an archaic state" (Jung 1923, p. 539). Blended scores would be a step back.
- **What the owner asks for is still met.** The lower instrument changes how the upper reading is **told**.
  Readings 5, 7, 11 and 17 do exactly that.

---

## Q1. Must a sphere's readings come down its own pillar?

**The whole readings, no. The part the sphere below needs, yes.**

- **What passing through a station would mean.** Jyotish sent whole through Chesed and Netzach would pass two answer
  sheets that have no use for most of it. PAS sent whole through Gevurah and Hod would pass fixed cut points and a
  word counter. The person would be shown a route on which nothing met.
- **Why the centre matters.** This seat's first paper called a content that reaches the image without "passing
  through the centre" an "unintegrated autonomous complex" (`docs/audit/council/jungian-alchemical.md:405-409`). Jung:
  such a complex is "only conditionally associated with the ego" (Jung 1923, about p. 307). Mathers: from Chesed and Gevurah
  "issued the uniting Sephira", Tiferet (§47, p. 25). Course C sends the four upper instruments past it.
- **What can be said on the other side.** Each sphere is "receptive" to the one before and "transmissive" to the
  one after (Mathers §51, p. 27). The first audit found no feed on any side-pillar path (`tree.json:2520-2522`). The
  Kircher seat supports QCAE down Kaf, and RAADS-R down Peh (`docs/audit/council/kircher-hermetic.md:227-229`).
- **So the finding is answered by content.** Gimel, Dalet and Kaf get real work. Peh waits for the text.

---

## Q2. Must the descent follow the order of emanation?

**The work must. The route need not.**

- **As a route,** the single file would make every reading pass every sphere, mostly unread.
- **As an order of work,** it is right. Readings 5 and 6 need Binah and Chokhmah done before Chesed. Readings 7 and
  8 need Binah before Gevurah. Tiferet needs all four. Netzach needs Chesed. Yesod needs everything. Taken in the
  traditional order, every need is met. No other order had to be invented.
- **A correction to this seat.** The first paper said the opus "cannot skip its stages". That was from recall. I
  now read it as a rule for the whole work. The alchemists say it so: the operations are "one operation, one thing"
  (Museum II, about p. 257). It does not say each value must visit each station.

---

## Q3. What may "filtering the light" mean in this build?

**The contact with other data that already exists:** the birth with the sky tables (Chokhmah, Hod); SOI-R with
the published group (Netzach); overlapping questions compared (Da'at); the Borderline coordinate and its feeds (Tiferet;
`modules/borderline/feeds.py:11-22`); 15 pooled lines (Yesod; `modules/descent/pool.py`); 38 of the 190 insight
rules, which read more than one module (Malkhut; counted for this paper). **Each makes a new thing beside the
originals.** That is the only kind of transformation this project has found rather than invented.

| Meaning | Ruling |
|---|---|
| **(a)** Nothing beyond Da'at's gate | Too little. The gate shuts out only what is absent |
| **(b)** Order and provenance only | True, but it is a record, not a filter |
| **(c)** Each sphere passes what the next can receive | **Yes, on the side paths and diagonals.** "Influence according to their need only" (Etz Chaim 1:2, as quoted in `docs/audit/council/resolution.md:219-222`). Nothing is lost, because the whole also comes by the centre |
| **(d)** Each sphere alters the values | **No** |

**For each pair on a route**

| Path | Pair | (c) What passes | (d) What altering would be | What (d) would do to the person |
|---|---|---|---|---|
| 5 Gimel | Jyotish to QCAE | the running period | empathy lowered under Saturn | an empathy score that moves with the calendar |
| 6 Dalet | PAS to RAADS-R | the poles, born and shown | rigidity raising autism scores | false threshold crossings |
| 7 Kaf | QCAE to SOI-R | emotion contagion, reading 5 | sexual behaviour discounted | a false place in the published group |
| 8 Peh | RAADS-R to Hod | the language scale, later | word counts reweighted | the person's own words miscounted |
| 15 Tet | PAS to QCAE | the poles, born and shown | empathy corrected for temperament | empathy no longer the person's own answers |
| 14, 16, 17, 18 | upper four to Tiferet | whole readings and meetings | the criteria altered | undone once already, on the owner's word (statements 16 and 17) |
| 9, 21, 22 | all to Yesod | whole readings and meetings | the anima score altered | the figure would stop being the person's own |

I found no support in the project's papers for (d) on any pair. Changing the values would change the readings, the insights
and the image, with no new answer from the person.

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

**The objection.** An earlier Lurianic seat refused the side roads. They pass stations whose "computations … do not
see the answers" (`docs/audit/architecture-council/lurianic-scholar.md:98-100`). But the same seat defended the road through Tiferet
because passing its circle "is not the composite reading the answers" (lines 94-96). The same defence covers
both. The answers travel **sealed**, and the record says so.

**Is that consistent with Q1?** The readings already have a road, and it passes the centre. The answers have none
at all today. A sealed passage is the honest description of how they arrive.

---

## Q5. The idle horizontals and diagonals

**The horizontals stay idle, and that is right. Three of the four idle diagonals go live.**

- **The horizontals are the tension itself.** In each triad there "is a duad of opposite sexes, and a uniting
  intelligence which is the result" (Mathers §52, p. 27). The two scales do not pour into each other. They meet in the
  sphere below: Jyotish and PAS at Tiferet, QCAE and RAADS-R at Tiferet (reading 9), SOI-R and Hod at Yesod. "Nothing
  moves up or sideways to make a count come out" (`docs/audit/tree-council-4/resolution.md:244-245`) stands. I do not argue against it.
- **Tet 15: live.** Reading 5. It was put off for want of a "computation defined in qcae.md" (`tree.json:4222-4226`).
  This paper offers one.
- **Samekh 19: live** for SOI-R's answers, and the birth date and sex.
- **Ayin 20: live** for birth data and text. No feed into Borderline (T18).
- **Zayin 13: idle.** No rule or question joins Jyotish and RAADS-R. To light it would be invention.

---

## Q6. The whole flow

### Four movements

The names of the operations in the last column are from general knowledge, not verified against a text, except where
quoted above.

| Movement | What happens | In the opus |
|---|---|---|
| **1. The giving** | All enters Keter whole, is divided, and goes down sealed to each sphere | the one matter divided |
| **2. The rising** | Overlapping answers rise to Da'at and are measured, already ruled lawful (`docs/audit/tree-council-3/resolution.md:440-450`) | the parts weighed |
| **3. The reading** | Each sphere opens in the order of emanation, reads its answers, holds its meetings, passes all on | combined, blackened, whitened |
| **4. The return** | Malkhut shows the portrait. Retakes and new pages come back **to Keter** as a new giving | the work begun again |

The code already runs movement 3 in this order: letters, Da'at, relay, gather, outputs (`tree.json:4089-4099`).

### Everything collected, station by station

Every line ends with Tav (10), Yesod to Malkhut. Da'at sits on Bet, and its measures go down 4 and 9.

| What is given | Sphere | Down to the sphere | Meetings made there | Whole readings to Yesod |
|---|---|---|---|---|
| "About you" | Keter | stays | 1 | 4 Bet, 9 Resh |
| Birth date, time, place | Chokhmah | 11 He | 2 | 14 Chet, 9 Resh |
| Wechsler, PASQ and supplements | Binah | 12 Vav | 3 | 16 Yod, 9 Resh |
| QCAE and the arousal block | Chesed | 11 He, 5 Gimel | 5 by Tet, 6 by Gimel | 17 Lamed, 9 Resh |
| RAADS-R and its cover page | Gevurah | 12 Vav, 6 Dalet | 7 and 8 by Dalet | 18 Nun, 9 Resh |
| Borderline, PAI-BOR | Tiferet | 4 Bet | 9, 10, 11 | 9 Resh |
| SOI-R; birth date and sex | Netzach | 4 Bet, 19 Samekh | 12, 13 by Kaf | 21 Tzadi |
| Birth data, for the second sky | Hod | 4 Bet, 20 Ayin | none | 22 Qof |
| Chat and journal | Hod | 4 Bet, 20 Ayin | 14, later 15 by Peh | 22 Qof |
| Anima / Animus, and observers | Yesod | 4 Bet, 9 Resh | 16, 17, 18 | already there |
| AACS | Yesod | 4 Bet, 9 Resh | none | already there |
| nothing given | Malkhut | | 19, 20 | |

**The whole readings keep exactly today's routes.** A meeting leaves its sphere by the same road as that sphere's
readings.

### Da'at's place

It stands between the rising and the reading. Its gate stays at the gather, applied once, with the one exception
the owner ruled for the self-harm answer (`modules/descent/gather.py:35-40`). I do not propose a stricter gate. Closing on low fidelity would take
readings away from people. Dimming tells the truth and withholds nothing.

### The paths, counted

| | Paths | Count |
|---|---|---|
| Carry today | 4, 9, 10, 11, 12, 14, 16, 17, 18, 21, 22 | 11 |
| Added by the giving | 5, 6, 19, 20 | 15 |
| Added by the meetings | 7, 15 (and a second use of 5 and 6) | **17** |
| Joins with the text analysis | 8 Peh | 18 |
| Rightly idle | 1 Shin, 2 Alef, 3 Mem, 13 Zayin | |

If reading 13 is dropped, Kaf goes idle and the count is 16. The count was not the aim.

### The vote

**Course M, as above.**

| Course | View |
|---|---|
| A. Keep and record | closed by statement 36 |
| B1. Single file, stamp only | against; its order of work is taken into M |
| B2. Single file, values altered | **strongly against** |
| C. Whole readings down the side pillars | against, but my second choice |

**Cost.** Large if all is built, medium for the first seven. I have not built or timed it. It touches the descent
(a meeting step beside the pooling step), the insights engine, the write-up, the image maps, the tree file and its audit, the exam
session's end, the tests and the chart. Existing rules that say the same as a meeting must read the meeting, or the person is told
the same thing twice.

**Undo.** Each reading is made fresh and never stored. Removing one removes its sentence and its image detail. Nothing
needs recomputing. Keter's record of the giving can stay or be dropped.

**If the owner does not answer:** the build stays as it is, no result changes, and the objection stays open.

**What would change my vote**

- **To C:** the owner says whole readings must travel the pillars, whatever the centre does. Or a primary text, read in full,
  shows that Chokhmah's light reaches Yesod by the right line without Tiferet.
- **To fewer meetings:** the council's research finds evidence against a pair.
- **To B2, for one pair only:** a published, tested formula joining those two instruments.

### Questions for the owner

1. **May instruments meet at Tiferet, beside the coordinate?** In statement 17 you agreed that the coordinate
   is "the only place mixing happens" there. Statement 37 asks for interplay "at each interaction point". *Choices:* yes, as
   separate readings that never enter the coordinate; or no, and readings 9 to 11 are made after the gather. *Cost of no:* the
   words are kept, but Yesod cannot use them. *Recommendation:* yes. *Until answered:* no, as now. *Undo:* move them after the gather.
2. **Is this the alteration of Keter you meant?** *Recommendation:* the one gate of the giving. *Cost:* small, since the
   code nearly does it. *Until answered:* Keter stays as it is.
3. **All, or the first seven?** *Recommendation:* the first seven, then judge the portrait they make. *Until answered:* none is
   built.

---

## What a person using the app would see differently

- **The write-up** would open its closing summary with the strongest tension in the person. Then it would say how the parts
  bear on each other: what is held back, what fitting in costs, what the inner figure carries.
- **New insight cards,** or fuller ones, where two instruments meet. Some existing cards would be told more exactly.
- **The image** would show tensions as tensions: a heavier mask, a seam between two forms, a figure shaped by the side held back.
- **"What changed"** could name the sky under which each take was given.
- **Softer words** where the light is low.
- **No scores on screen,** as now (`TODO.md:51-52`).

Not everyone gets every reading. I worked reading 3 and some others by hand on the project's full sample. Reading 3
spoke, with two held-back poles. Readings 5 and 7 gave no word of note, because the scores were in the middle or under the cut.

## What would not change

- Stored answers, and where they are kept.
- Every score, scale, cut point and norm position.
- The Borderline coordinate and its nine feeds.
- The pooled positions, and the road of every whole reading.
- The rule that no reading alters another station's value.

---

## The studies

All are abstracts read through Europe PMC (<https://europepmc.org>). The full papers were not read.

| Short name | Study | Address |
|---|---|---|
| Hull 2017 | "Putting on My Best Normal": Social Camouflaging in Adults with Autism Spectrum Conditions | <https://doi.org/10.1007/s10803-017-3166-5> |
| Shirayama 2022 | Associations among autistic traits, cognitive and affective empathy, and personality traits in adults with autism spectrum disorder | <https://doi.org/10.1038/s41598-022-07101-x> |
| Blunden 2024 | Early affective empathy, emotion contagion, and empathic concern in borderline personality disorder | <https://doi.org/10.1016/j.jad.2024.08.215> |
| Dudas 2017 | The overlap between autistic spectrum conditions and borderline personality disorder | <https://doi.org/10.1371/journal.pone.0184447> |
| Penke and Asendorpf 2008 | Beyond global sociosexual orientations | <https://doi.org/10.1037/0022-3514.95.5.1113> |

**One finding against us.** Two later studies question the QCAE's split into understanding and feeling. A Turkish sample found
the distinction "was not supported by the pattern of correlations" (Gica 2021, 412 people,
<https://doi.org/10.29399/npa.27248>). A community sample of 203 favoured five separate factors (Gomez 2022,
<https://doi.org/10.1371/journal.pone.0261914>). The original authors found the split fitted best (Reniers 2011,
<https://doi.org/10.1080/00223891.2010.528484>). This weakens readings 6 and 9, which use the two sums. It is a reason that readings
5, 10 and 13 use emotion contagion alone.

## What I did not check

- **None of the twenty readings has been built.** The only code I ran on them is the pooling trial in reading 18. The rest is
  design. No reading was tested on real people.
- **No study joins PAS, Jyotish or the Anima / Animus form to the other instruments** that I found. My search was short. The council's
  separate research paper (`interplay-research.md`) did not exist when I finished, so I have not used it.
- **The instruments' original articles were not opened,** beyond the abstracts above.
- **The outside books were read at the passages quoted,** not whole. "About p." marks a page placed from nearby headings.
- **Etz Chaim, Pardes, and Jung's alchemical books were not opened.** Sefaria refused the automated request. The project's
  own lexicon entries on the colour stages are marked as recall.
- **I did not read every earlier council paper end to end.** I read this seat's own two, and the relevant parts of the
  others.
- **Whether every chat or journal upload can carry a Keter record** was not traced through the intake tool.
- **The other seats' papers were not read.**
