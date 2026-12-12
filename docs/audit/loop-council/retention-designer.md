# Loop council: retention and core-loop designer

Position on the user loop, written on 2026-12-12 for the loop council the owner convened in the
second statement of `docs/VISION.md`. The other two seats (subscription and tiering strategist;
conversational-companion product lead) write in parallel in this directory; a resolution will be
drawn from all three. I have not seen their papers. Section 8 says where I expect us to differ.

Inputs read: `CLAUDE.md`; `docs/VISION.md` (both statements); `TODO.md` §2, §3 (Product), §7;
`docs/OBJECTIVE.md`; `docs/research/daily-practice/progression.md` (all, above all §1.4, §2, §3);
`docs/research/daily-practice/exam-flow.md` §1.2, §3.2, §6; `docs/research/daily-practice/ux-audit.md`
§1, §3, §4, §8; `modules/exams/defs/*.json` (every response format and block); 
`docs/visualizer/clarity-and-scene.md` §1-3; `docs/visualizer/style.md` §1; `docs/visualizer/familiar.md`
§1; `modules/visualizer/resolver/fidelity.py` (coverage); `modules/structure/tree.json` (stations);
`docs/modules/insights.md` (groups, `unlock`); `docs/symbols/dictionary.md` (Homunculus entries);
`docs/audit/architecture-council/*` for the house form.

Two numbers that recur below, both computed from the repository:

- **361 cards.** The subject-facing questionnaire items that can be dealt as cards: QCAE 31, SOI-R 9,
  RAADS-R 80, PASQ 70, PASQ Basic 36 shown, Anima / Animus polarity 6 and stages 32, type modes 24,
  `borderline_pas` 73 (dcs 18, icd11bp 4, bollas 18, pasqbs 12, pasqc 15, ptarousal 6). That is
  about 52 hands of 7. The other items of the "about 382" (routing 6, RAADS-R cover 12, the three
  primitive poles, the 11-field Wechsler form) are inputs, not cards (§2.4).
- **Clarity moves only when a scoring unit closes.** `fidelity.py` returns coverage 0 for a module
  with no values (`coverage()`, `if not self.has_data(m): return 0.0`), and no scorer prorates
  (`progression.md` §1.4). A hand that closes no subscale, facet, criterion pair or block leaves the
  soul exactly as it was. This one fact drives most of the dealing design in §2.

Every number in this paper is a proposal. Estimates of how fast the soul resolves are computed from
the documented fidelity formula with assumed first-take consistency 0.75 and confidence 0.80; they
are marked as estimates.

---

## 0. The position in one paragraph

The owner's loop is a good loop as stated, and I would build it as written: sky, hand, soul, guide,
tree, journal. Its reward is unusually honest: the soul resolves because real data arrived, so the
product never needs points, gems, streak counters or invented scores, and should not have them. My
job is to make that honest reward *visible every time*. Three design moves do it. First, every hand
of 7 is dealt so that it closes at least one scoring unit, so the soul changes after every hand and
the change sits on the part of the body whose station received the data. Second, each sefirah has
plain reveal states tied to real data at its station, so the Tree of Life is the progress map and
the owner's dislike of traditional UI is met by the scene itself. Third, nothing is ever taken away:
no decay, no lost streak, no guilt after a lapse; time away is in fact rewarded, because the
fidelity formula counts a retake fully only after its minimum interval. Revenue lives in *depth*
(the paths between the spheres, the full write-up, longer conversation with the Homunculus), never
in the measurement, the hands or the clarity itself.

---

## 1. The loop, minute by minute

The owner's order is kept: login → daily horoscope with relevant synchronicities → a hand of 7 →
up to 2 extra hands → the soul with clickable anima / animus → guidance to insights or to the
Homunculus → tap the soul: it rises, stretches, the alchemical circle glows, the spheres come
forward → journaling. Day 1 adds what the horoscope needs before it can exist: the birth data.

### 1.1 First day (about 10 minutes with one hand, 15 with three)

| Time | What the person sees and does | What is true underneath |
|---|---|---|
| 0:00 | The app opens on the world, not a form: low-poly hills in mist, a stone plinth, a membrane blob on it, a glass flask on a ledge at the lower right with a small figure inside. Sign-in is three buttons (Google, Apple, guest) on a stone tablet. | Existing sign-in (`app.py:174-227`). Guest tokens need sliding renewal or the account is lost on day 31 (`progression.md` D11). |
| 0:20 | The Homunculus speaks one line and asks for the birth date. A carved "givens" card holds date, place (combobox), and time with "I don't know the time" and "How do you know the time?" (`ux-audit.md` §3.7). | Keter: the subject's input record. |
| 1:30 | The sky over the plinth resolves into the birth sky: stars thicken, the Moon sharpens, the ascendant smears by its real uncertainty. This is the first visible change, and it is caused by something the person just gave. | `clarity.sky_detail`, `star_count`, `sky_jitter_deg` (`clarity-and-scene.md` §3.3). Chokhmah lights. |
| 2:00 | "About you": the six routing questions on an inscription face (tap a sigil per option; §2.4). The familiar creature steps out of the mist beside the plinth. | `anima_animus.routing`, which must come first (`progression.md` §2). The familiar is chosen from the chart and the routing figure (`familiar.md` §1). |
| 3:00 | First horoscope. With no personality data yet, the synchronicity is between today's sky and the birth sky ("Tonight's Moon stands in the sign it held when you were born"; "you are in your Saturn Mahadasha, Mars Antardasha, until …"). 30-45 seconds. | Babylonian and Jyotish daily cards (`progression.md` §4); facts only where no sourced text exists (D5, D6). |
| 3:45 | The deck on the plinth's edge deals seven cards face down. The first card teaches the gesture by itself: a ghost hand drags it, the label at the card's edge changes from "Slightly agree" to "Strongly agree" as it passes each mark. Hand 1 is QCAE 1-7 (§2.5). Two minutes. | Seven QCAE perspective-taking items, 4-point scale. |
| 5:45 | The hand ends. The seven cards turn into motes and drift into the right side of the blob. Nothing visible resolves yet, because perspective taking needs 10 items; the right side of the membrane is marked with seven faint lights at its foot and the Homunculus says "three cards of Chesed are still face down". | Honest: no unit closed, no clarity change. A count is not a score (`ux-audit.md` §3). |
| 6:00 | Two face-down hands wait on the deck. Most people will draw one, because the open unit is named. Hand 2: QCAE 8-10, then PASQ 1-4 (forced-choice face). When it ends, the right arm presses out of the membrane harder, and if the total crosses 0.10 the stage name changes from *membrane* to *struggle* in words under the plinth. | First scoring unit closes: `qcae.perspective_taking`. With birth date, place and time given, the estimate puts the soul at *struggle* already after the givens; with a date only it starts at *membrane* and the first hands carry it across. |
| 8:00 | The soul view. The familiar walks beside the soul and can be tapped (the anima / animus): it shows, in words, which figure the routing gave and by which step. | Yesod. No values exist yet for stage or polarity, so the panel says what will reveal them. |
| 8:30 | The Homunculus offers two things: "Chesed has woken: want to see what it holds?" or "Talk to me". | Insight text from rules that now fire (`insights.md`, groups `now`, `pattern`, `next_step`). |
| 9:00 | Tap the soul: it rises a little, stretches its arms, the alchemical circle draws itself round it, and the ten spheres come forward. Keter and Chokhmah are lit; Chesed glows with a first facet; the rest are dark glass with their names. | §3.3 gives the reveal states. |
| 10:00 | The journal: the flask-side book opens with one question from the Homunculus tied to today ("What did you notice about how other people felt today?"), or "import from Notes". Optional; a few lines add to Hod. | Journal coverage `1 − exp(−words / 20000)` (`clarity-and-scene.md` §2.2). |
| 10:30 | The Homunculus asks, once, whether he may call when something in the sky touches the person ("when the Moon returns to your sign"). Only now is the system permission prompt shown, after a first reveal. | §4.2. |

### 1.2 A typical day (day 9; 5-12 minutes)

| Time | Step |
|---|---|
| 0:00 | The person taps the day's notification or opens the app. The scene is lit by the real time of day over their place; the soul stands as they left it. |
| 0:05 | The horoscope rises from the plinth as a stone tablet: the Babylonian day and Moon, the running Jyotish periods, and one synchronicity that joins today's sky to a station that holds their data. It names the station today's hand will feed. 30-60 seconds. |
| 1:00 | Hand 1, about 2 minutes (7 cards at 12-18 seconds each). It closes at least one unit. |
| 3:00 | The hand ends: the cards fly to their stations, the soul condenses where those stations sit on the body (Chesed the right arm, Gevurah the left, Netzach the right leg, Yesod the loins and tail), and the sound may gain a voice. |
| 3:20 | Hands 2 and 3 are offered by the deck itself, never by a dialog. Each takes about 2 minutes. |
| 5:00-7:00 | The soul. If a unit or an instrument completed today, the matching sphere pulses when the soul is tapped. |
| 8:00 | The Homunculus gives one insight (new today, or the next step) and can talk. |
| 9:00 | Journal: one question, 1-3 minutes, or import. |

### 1.3 The day after a lapse (day 23, after nine days away)

| Time | Step |
|---|---|
| 0:00 | No "you lost your streak", no wilted soul, no sad Homunculus. The soul is exactly as it was, because fidelity does not decay and must never be made to. |
| 0:05 | The Homunculus names what truly happened while the person was away: "Nine days. The Moon has been all the way round; your Antardasha turned on the 14th." Only true, computed events. |
| 0:30 | The horoscope adds a short "while you were away" line: period boundaries crossed, eclipses passed, the Moon's cycle. |
| 1:00 | Hand 1 starts with the carry-over: the unit left open nine days ago is closed first, so a visible reveal arrives within about two minutes of returning. |
| 3:00 | If a module's minimum retake interval has passed (QCAE 14 days, others 30), the Homunculus mentions that a retake now counts in full. Time away has made the next measurement worth more, which is true of the formula (`R_m`, `clarity-and-scene.md` §2.3). |
| later | No offer of any kind in this session (§5.3). |

---

## 2. The card hand

### 2.1 What "without changing what the instrument measures" requires

A card must keep four things exactly: the item wording; the block instructions and time frame; the
full labelled option set, with the chosen option's label visible at the moment of commitment; and
the stored value. What a card changes is the motor act and the fact that options are seen as the
card moves rather than all at once. That is a mode change. Mode effects between list and card
formats are usually small but are not zero, so the card hand needs an equivalence check before it
is the only way in (experiment E1, §7.2). I say this plainly because the instruments are the
product's foundation.

Two rules of the gesture make the card honest:

- **What you see when you let go is what is saved.** The answer is the detent the card is past at
  release, shown as its label at the card's edge. Flick velocity is ignored. Releasing before the
  first detent springs the card back (pointer cancellation, WCAG 2.5.2).
- **Every block opens with its suit card.** When a hand moves into a block, an unnumbered instruction
  card shows the block's instructions and time frame ("Over the past two years, how often has this
  been true of you?"), and every card of that block repeats the time frame in a small line. These
  do not count toward the 7.

### 2.2 Each real format as a card

| Format in the defs | Items dealt | Card | Gesture |
|---|---|---|---|
| `pasq_ab` forced choice (PASQ, PASQ Basic) | 106 | **Two-halved face**: the stem across the top ("I believe I am"), option (a) on one half, (b) on the other, sides seeded by session and item so Back shows the same layout (`exam-flow.md` D8) | Swipe toward the half you choose. A pure binary swipe; the format was made for it. |
| `qcae4` 4-point, no midpoint (QCAE, ptarousal) | 37 | **Pole card**: the statement; "agree" glyph right, "disagree" left | Direction gives the pole; drag past the first mark for "Slightly", the second for "Strongly". A haptic tick at each mark. |
| 5-point with a midpoint: `agree5`, `freq5`, `freq5_2y`, `stage5` (borderline_pas, type modes, anima / animus stages) | 123 | **Pole card with a crown**: same as above, plus the midpoint label above the card | Left two marks, right two marks, swipe **up** for the midpoint ("Neither agree nor disagree", "Sometimes", "moderately true of me"). For frequency and unipolar scales, left is "less" and right is "more"; labels are verbatim. |
| `raadsr4` (true now and when young / only now / only young / never) | 80 | **Turning card**: the statement; after the first swipe it turns over and asks "And when you were younger than 16?" | Swipe 1: true now (right) or not (left). Swipe 2 on the back: true before 16 or not. The four answers are exactly the four cells of these two judgments, so the stored value is the same; the response process differs and E1 must cover it. The same back face carries merged `part_b` items. |
| `polarity7` (TMF, endpoint labels only) | 6 | **Dial face**: the card holds still; under it an arc of seven pips between "very masculine" and "very feminine" | Tap or slide along the arc. Seven positions do not fit as drag detents at 360 px without errors; this is not a swipe and I do not pretend it is. |
| `agree9`, `freq9` (all nine labelled, some labels long), `soir_count9`, `soir_count5` count bands (SOI-R) | 9 | **Ladder face**: nine rungs carved down the card ("never" … "at least once a day"; "0" … "20 or more") | Tap a rung. Not a swipe. SOI-R is the one instrument dealt wholly on ladder faces, as one short spread. |
| `prefill` poles (`pasqb.primd1-3`) | 3 | **Seal card**: "Your primitive E-I factor reads I" | Swipe right to keep; left opens the two options. This is entry of a value the PASQ already produced. |
| Unordered choice: `sex`, `gender_identity`, `orientation`, `presentation7` with `allow_unknown`, RAADS-R cover choices, `test_form` | 6 routing, cover | **Inscription face**: options as labelled sigils | Tap. Not dealt in the hand: these are the givens (§2.4). |
| `text`, `date`, `number` (RAADS-R cover), `integer` 0-19 (Wechsler) | 12 + 11 | Native fields on a carved tablet | Typed. Never cards. |
| Free text journal | — | The book | Typed or imported. |

Count of the 361 dealt items: 346 (96%) are answered by a swipe (106 binary, 37 four-point, 123
five-point, 80 two-step); 15 (4%) use the dial or ladder face. Everything else is an input page.

**Branching.** The hand is the next seven positions on the live path (`exam-flow.md` §3.1). If Back
changes a controlling answer (a primitive pole before PASQ Basic), the remaining cards of the hand
visibly gather and are re-dealt from the new path. Nothing is deleted; flipping back restores the
earlier cards (`exam-flow.md` D2). `fills` cards (pasqbs) are dealt only after PASQ is scored.

**Skip.** A small "set aside" glyph at the foot of each card lays it face down to the side. It is a
tap, never a swipe direction, because an accidental skip is worse than an extra tap. Skipped items
count as handled (`progression.md` §3.2).

### 2.3 Back and Forward inside a hand

The owner asked for both. In the scene:

- **Back** is the discard pile at the lower left. Tapping it returns the last card to the top, face
  up, its answer shown as the lit label. Re-swiping changes the answer (no auto-advance on a revisited
  card, `exam-flow.md` D6). Repeated taps keep going back through the hand, and into the previous
  hand of the same day.
- **Forward** is the deck's edge at the lower right. It moves to the next answered card, then to the
  frontier. It never passes an unanswered card.
- **System Back** moves one card back, with one history entry per card during a hand
  (`ux-audit.md` O1). A swipe must start on the card and at least 24 px from either screen edge, so
  the iOS edge gesture and the card swipe never collide.
- Every answer is saved as it is given (`exam-flow.md` §3.3), so closing mid-hand loses nothing and
  the hand resumes on the same card.

`exam-flow.md` D3 recommended no swipe at all, for navigation. The owner's vision asks for swiping;
the reconciliation is that the swipe is an **answer** made on the card, not a navigation gesture,
and Back and Forward stay taps.

### 2.4 What is not dealt

The routing six, the birth data, the primitive poles' entry and the Wechsler form are the subject's
givens, Keter's record. They belong on input tablets, asked once, not in a hand of tarot cards: an
inscription face for "orientation" inside a swipe hand breaks the rhythm and adds nothing. The
RAADS-R cover (name, address, phone, marital status and the rest) waits for its open owner decision
(`TODO.md` §3, `docs/modules/raadsr-scorer.md` 2.2; `progression.md` D15). Age is derivable from the
birth date and should not be asked twice.

### 2.5 How a hand of 7 is dealt

The scheduling unit stays the lesson of `progression.md` §2 (inside one block, edges on subscale
ends). The hand is a view of seven cards onto the day's lessons. Rules for the dealer:

1. **At most two runs per hand.** Each run is contiguous in one block, in published order; blocks
   follow each other, never interleave (`progression.md` D4). So a hand switches instruction and
   scale at most once.
2. **Every hand closes at least one scoring unit where the path allows it.** Because clarity moves
   only when a unit closes, the dealer pairs a short-track run that closes a unit (2-5 cards) with
   a long-track run that fills the rest. Units: QCAE subscales (10, 9, 4, 4, 4), SOI-R facets
   (3, 3, 3), TMF polarity (6, needs 5), stage subscales (4 each), type modes (3 each), dcs criterion
   pairs (2), bollas feature pairs (2), pasqc dimensions (4), pasqbs subscales (2).
3. **Carry-over first.** A unit left open yesterday is closed in the first hand today.
4. **The long tracks are honest slow work.** RAADS-R subscales are interleaved in published order
   and PASQ is scored only at completion (D3). Those stations kindle (a count of cards laid at the
   sphere's foot) for weeks before they reveal. Reordering RAADS-R to close subscales early would
   change its context; I would not do it.
5. **The sky may break ties.** Among instruments the dependency graph and the two-track focus rule
   (`progression.md` §3.3) allow, the horoscope's station of the day picks which comes next. The
   horoscope then has a real job in the loop: it chooses the suit.
6. **The first hand is QCAE 1-7.** A 4-point scale with no midpoint is the easiest gesture to learn,
   the items are benign, and the second hand closes the first unit. SOI-R (ladder faces, partner
   counts) comes on day 2 and completes Netzach whole, the first whole station.

Indicative station order at about two hands a day (dealer simulation with the rules above; one hand
a day roughly doubles each day number):

| Day | Station event |
|---|---|
| 1 | Keter and Chokhmah lit (givens, birth sky); Chesed's perspective taking revealed |
| 2-3 | Netzach whole (SOI-R, all three facets and global) |
| 4 | Chesed's cognitive empathy (perspective taking + online simulation) |
| 5 | Yesod's polarity |
| 7 | Chesed whole (total, split, stability from ptarousal) |
| 7-10 | Yesod's anima and animus stage spreads |
| 11 | Gevurah whole (RAADS-R); Da'at appears (the first cross-instrument comparisons) |
| 11-14 | Yesod's eight type modes (carrier function) |
| 14-18 | Tiferet kindles and grows (dcs criterion by criterion, icd11bp) |
| 18 | Binah revealed (PASQ primitive poles) |
| 18-22 | Tiferet fills (bollas); Binah deepens (PASQ Basic, pasqbs) |
| 24-26 | Binah whole (pasqc); the first cycle complete |
| any | Hod grows with every journal entry; Malkhut is the soul itself |

The first cycle takes about 26 days at two hands a day, about 18 at three, about 52 at one. The
owner's "first 30 days" holds for someone who draws one extra hand on most days. I would not shrink
the instruments or raise the cap to force 30 days: the sky keeps the day worth opening whatever the
pace.

### 2.6 The two extra hands, and why the cap helps

What they are for: closing a unit the first hand opened (the strongest pull, because the open unit
is named); moving faster through the long instruments for people who want the soul sooner; and the
days when someone simply has more time.

Why a cap of 21 cards a day helps:

- **Answer quality.** Careless responding rises with session length. Twenty-one items is about six to
  eight minutes, well short of fatigue; a binge of 80 RAADS-R items in one evening is not.
- **The arc survives.** Without a cap the whole tree could be revealed in one long night, and the
  reason to return tomorrow would be gone with it. A daily allowance of revelation is what makes the
  soul a story told over weeks.
- **Each hand is worth more.** Scarcity is real here: a hand is a portion of the day's reveal.
- **It removes the temptation to sell speed** (§5.2).

The cap is the same for everyone, free or paid.

### 2.7 How a hand ends

After the seventh card the cards fan face up for a moment as a spread. Each shows its suit glyph
(the station it fed), never an answer or a value. Then they fly into the soul at their stations' body
zones, the resolver runs with `--previous`, and `clarity.delta` plays as condensation
(`clarity-and-scene.md` §3.3) at those zones. If a stage threshold was crossed, the membrane tears
and the new stage name is carved under the plinth. Then the deck shows how many hands are left today
(as face-down stacks), beside the way to the soul. This needs a provisional scoring run after every
hand, not only at instrument completion (`progression.md` §3.2 and D3; §9 decision 5).

---

## 3. Reward and reinforcement that is true to the product

### 3.1 The real reward is clarity, and it is local

Clarity is not one number fading in. It has a body. Each station owns body zones
(`clarity-and-scene.md` §3.7.2): Chesed the right arm, Gevurah the left arm, Netzach the right leg,
Hod the left leg, Yesod the loins and tail, Binah the left side of the head and part of the chest,
Chokhmah the right side of the head, Tiferet the chest and back, Da'at the throat, Keter the crown.
So a hand's reward can be pointed at: "your right arm held for the first time". The design should
always say where the change happened.

### 3.2 What changes, and when

| After | What changes on screen | From |
|---|---|---|
| Each hand that closes a unit | Condensation at the station's zones; the part's `held` and `resolve` rise; a push lands there; sometimes a voice is added (`voice_count`), saturation rises | provisional run, `clarity.delta`, zone fidelity |
| Each hand that closes nothing | Cards laid at the sphere's foot (a count); no clarity change, and none is faked | coverage is 0 until values exist |
| Each day | The day's glyph is etched into the alchemical circle (§3.5); the Today still is regenerated (`ux-audit.md` O8) | activity |
| Each completed instrument | The final take: the sphere fills whole; a new attempted form may appear as `attempt_limit` grows; sheen sharpens; new insight cards unlock and the write-up gains its section | `form.*`, `attempt_limit = 1 + round(6 · total)`, insights `unlock` |
| Each stage crossing | The biggest moment: the membrane tears, the figure holds longer; the stage name in words | `clarity.emergence_name` |
| Each retake | Consistency and retakes rise: melts become shallower; the timeline gains a point | `R_m`, `K_m` |

Estimated arc (first takes; consistency 0.75 and confidence 0.80 assumed; full birth data):

| Clarity stage | Threshold | One hand a day | About two a day | Three a day |
|---|---|---|---|---|
| struggle | 0.10 | day 1 | day 1 | day 1 |
| melt | 0.25 | day 4 | day 3 | day 2 |
| shake_off | 0.45 | day 28 | day 18 | day 10 |
| first cycle complete | ≈0.59 | day 52 | day 31 | day 18 |
| figure | 0.65 | after the first retakes, the observer rating and steady journaling: about months 2-3 |
| manifest | 0.85 | further retakes, a certificate birth time, PAS retaken at 180 days: about months 6-9 |

That arc is the product's long game, and it is honest: the soul cannot reach *figure* on first takes
alone, because the formula wants retakes and agreement. The loop after the instruments (§4.4) is
exactly the work that carries it there.

### 3.3 What a sefirah "revealing" means

Each sphere has five states, each tied to data at its station (`modules/structure/tree.json`):

| State | Condition | Looks like | Tap shows |
|---|---|---|---|
| **dark** | gate closed: no values | dark glass with its name | what will reveal it ("the cards of Gevurah"), and how many cards it holds |
| **kindled** | items answered, no unit scored | glints at its foot; the count of cards laid | which cards are still face down |
| **revealed** | at least one unit scored (provisional) | one engraved facet lit per scored unit | the names of the revealed facets and the insight text that now fires for them; no numbers |
| **whole** | final take of every exam feeding it | the glass full and clear | the station's reading in words: insights for its module, the write-up section heading and first paragraph |
| **deepened** | a retake, the observer rating, or cross-checks agreeing | a second ring of light | what changed between takes, in words |

Per station: **Keter** the givens (birth record, routing); **Chokhmah** the Jyotish and Babylonian
readings (lit on day 1); **Binah** PAS (revealed only when PASQ completes); **Chesed** QCAE;
**Gevurah** RAADS-R; **Tiferet** the Borderline composite (it fills as its feeds arrive; it has no
cards of its own except the borderline_pas blocks); **Netzach** SOI-R; **Hod** the journal and chat
intake; **Yesod** Anima / Animus with type modes (its sphere is the same information as the
clickable familiar); **Malkhut** the soul itself and the whole write-up; **Da'at** stays hidden until
the first cross-instrument comparison exists, then appears below Chokhmah and Binah on the middle pillar, and its tap
shows the divergence follow-ups ("two answers point different ways", `progression.md` §3.2 step 6).
Its hiddenness is its tradition and a small discovery reward.

The paths between spheres are the relationships between stations: the cross-checks and composite
feeds. They are where the paid depth lives (§5).

### 3.4 Positive reinforcement without points

- **The soul's change**, pointed at by place (§3.1). Real, local, earned.
- **The Homunculus's acknowledgement**, specific and grounded: he names the station and what is now
  known ("Chesed has a shape now: how you read other people's minds"), never generic praise, never
  a number.
- **Words at the sphere**: the insight cards that start firing. Content is the reward.
- **Sound**: a new voice, a clearer pitch, as `sound_focus` rises.
- **Your own symbols on the card backs.** The card backs carry the person's active symbols
  (`symbol.active`) as they appear. The art of the deck changes because their data did. This is the
  one source of visual variety I would add, and it is true.

What I would not add: XP, gems, levels, leagues, badges, a resetting streak number, a soul that
wilts. Each of those either invents a score (which `TODO.md` §2 rules out) or turns reinforcement
negative.

### 3.5 Continuity across days

The alchemical circle round the soul is the calendar. Each day a hand is drawn, that day's glyph is
etched into the circle's outer ring, permanently. The inner ring shows the seven planetary days of
this week (Sun through Saturn), lit where practised: the `ux-audit.md` O7 dots, moved into the scene
and given the sky's own names. Nothing resets. A gap is simply a day with no glyph. I recommend no
streak counter and no streak freeze: the streak's power comes from loss aversion, which is the
opposite of the positive reinforcement the owner asked for, and this product does not need it,
because its reward accumulates.

### 3.6 The return after a lapse

Covered minute by minute in §1.3. The principles: the soul is exactly as left; the Homunculus names
real events of the absence; the first hand closes the open unit; retakes made due by the absence are
offered as worth more, which they are; no offer in that session.

---

## 4. Return triggers

### 4.1 What brings a person back tomorrow

1. **The day's sky.** It changes every day by itself and is personal (`progression.md` §4). This is
   the product's equivalent of new content every day, at no authoring cost.
2. **An unrevealed sphere or an open unit**, named with a count ("three cards of Chesed").
3. **Something the Homunculus said he would return to**, tied to a real date ("when Mars leaves your
   Moon's sign on 3 January, tell me how the week went"). This needs the Homunculus to store dated
   callbacks; it is the companion seat's mechanism and my strongest single return trigger after the
   sky.
4. **A stage on the edge.** When the total sits within a hand of the next threshold, the membrane
   strains visibly. True, and very motivating.
5. **Real calendar events**: a period change, a Sade Sati phase change, the Babylonian birth day, a
   new or full Moon.

### 4.2 Notifications

- Asked once, by the Homunculus, after the first reveal, not at install. The system prompt follows
  only if the person says yes.
- At most one a day, at a time the person chose, and only if today's hand is not yet drawn.
- Content from the three sources above: a sky fact, an open unit, a callback. Station names and sky
  facts only; never result content on a lock screen (Apple's guideline 4.5.4 says push notifications
  should not carry sensitive personal information).
- No offers in notifications, ever (§5.3).
- After a lapse the cadence thins, then stops: daily for the first two missed days; every other day to
  day 7; then weekly, only on a real sky or period event; after day 30, monthly on a major personal
  event (period change, Sade Sati phase, birthday); after day 90, nothing unless the person returns.
  Thinning keeps notifications welcome and keeps them from being switched off for good.
- The `.ics` daily reminder and PWA install come first on the web (`progression.md` D12).

### 4.3 The first 30 days

| Days | Phase | What the loop is |
|---|---|---|
| 1 | Givens and first light | Birth sky, routing, first hand, Chesed's first facet; soul at *struggle* |
| 2-7 | Quick reveals | Netzach whole, Chesed whole, Yesod's polarity; a station event most days; *melt* |
| 8-14 | The figures | Yesod's stage spreads and type modes; Gevurah approaching whole; the observer invite (§4.4) |
| 15-21 | The heavier work | Tiferet's criteria; PASQ completing; Da'at's first divergences as reflections in the journal |
| 22-30 | Binah and completion | PASQ Basic, pasqbs, pasqc; Binah whole; *shake_off*; first QCAE retake opens (14 days after QCAE completed) |

Risk points to watch: day 2 (did the first day's reveal land?), days 15-21 (the long tracks with few
visible changes; the dealer's pairing rule matters most here), and cycle completion (the "now what"
cliff).

### 4.4 The loop after the instruments are complete

The deck does not empty; it changes.

- **Retake hands at the sourced intervals.** QCAE every 14 days, RAADS-R, SOI-R and Anima / Animus
  (with type modes) every 30, PAS every 180 (`maps/clarity.json` `tables.retake`). At those
  intervals the steady load is about 2.2 + 2.7 + 0.3 + 1.3 + 0.8 + 0.6 ≈ 7.8 items a day: almost
  exactly one hand. The instruments' own retest intervals sustain the daily hand. Retakes raise
  `R_m` and `K_m`, which is the road from *shake_off* to *figure*. The gain shrinks after four or five
  takes (`R` 0.865 at n_eff 4, 0.918 at 5), so after the first year the hand is drawn less often, and
  that is fine. The `borderline_pas` blocks have no retake interval in the table yet; one is needed.
- **The observer.** Anima / Animus coverage includes 0.15 for an observer's polarity rating, which
  the server cannot collect yet (`TODO.md` §3, Product). An invite link ("ask someone who knows you to
  rate you") is a measurement need, a real reveal (the self-observer gap is a projection signal), and
  the product's one natural sharing moment. I would build it for the loop's sake.
- **The journal**, the only instrument that is never complete (coverage approaches 1 with words).
- **The Homunculus**, with more of the profile to talk from every week.
- **The birth-certificate time**, which raises Jyotish confidence and retakes.
- **The chakra mirror** (`TODO.md` §7), later, as a second view of the same tree.

---

## 5. Where the loop meets revenue

### 5.1 Natural doorways to the paid depths

These moments lead to depth without breaking the loop, in order of strength:

1. **A sealed path after two spheres are revealed.** The tree draws the path between two lit stations
   faintly, with a seal. Tapping it says concretely what it holds ("how your Chesed and Gevurah
   answers relate": the QCAE / RAADS-R cross-check that the consistency checker already runs). The person has just seen
   something true; the next layer is the relation. This is the in-world offer and the best one.
2. **The full reading of a whole station.** Free: the station's insight cards and the first paragraph
   of its write-up section. Paid: the long-form section, and "what changed since your last take".
3. **Longer conversation with the Homunculus.** His guidance lines in the loop are free; open-ended,
   journal-aware conversation beyond a starter allowance is depth.
4. **The whole tree at first-cycle completion.** The integrated reading across all stations, and the
   timeline of the soul's emergence. This is the moment for a longer plan, because the person has
   seen the whole shape of what they would pay for.
5. **More synchronicities.** Free: today's sky and one synchronicity. Paid: every synchronicity across
   the tree, and the Homunculus talking them through.

### 5.2 What is never sold

- **Hands, cards, clarity, or retake speed.** If clarity could be bought, the soul would stop meaning
  "this is what your data shows", and the product's whole reward would become a price list. It would
  also push people to answer faster than they think, which corrupts the data.
- **Streak protection**, because there is no streak to protect.
- **The person's own first-level results**: every station's reveal in words is free.
- **Their own data.** The JSON export exists (`TODO.md` §2). Outside fact: the GDPR's right to data
  portability (Art. 20) and its free-of-charge default (Art. 12(5)) apply to users in the EU.
- **Advertising**, which would break the scene and the trust together.

### 5.3 Moments that must never carry an offer (my recommendation, for the owner to rule)

- Inside a hand, and between the hands of a day before the soul is shown.
- Onboarding and the whole first session, before the first reveal.
- During the soul-rise ceremony itself; the sealed path may be tapped after.
- The first session after a lapse of seven days or more.
- Notifications.
- The journal.
- The reveal of clinical-adjacent stations: Tiferet (the Borderline composite) and Gevurah (RAADS-R).
  Their depth may be paid like any other station's, but the offer should not sit on the moment the
  reading first appears.
- From the Homunculus unprompted. When the person asks for something that is in the paid depth, he
  says so once, plainly, and the store sheet opens on their tap. A guide who sells loses the trust
  that makes the conversation worth paying for.

### 5.4 Outside facts that bear on the offer

- Apple guideline 3.1.1: digital content and features unlocked in the app use in-app purchase, with
  storefront exceptions (link-outs in the US storefront after the 2025 court ruling; alternative terms
  in the EU). Apps must offer a way to restore purchases.
- Apple 3.1.2: auto-renewing subscriptions must give ongoing value, and the price, period and renewal
  terms must be clear before purchase. Google Play's subscription policy is similar.
- Apple 4.3(b) lists fortune telling among saturated categories that are accepted only when they offer
  a unique, high-quality experience. The scene-first loop is, among other things, the product's case
  at review.
- Apple 5.1.1(v): an app that lets people create an account must let them delete it in the app.
- GDPR Art. 9: data on health, sex life and sexual orientation (routing, SOI-R, RAADS-R, the borderline
  blocks) is special-category data; processing it in the EU needs explicit consent or another Art. 9
  basis.

---

## 6. The valheim-PS1 look and no traditional UI

### 6.1 Navigation lives in the scene

The world is `style.md`'s first register: low-poly terrain, the stone plinth, pixel textures in mist
under a modern lighting stack driven by the real sky. The ux audit's five destinations become five
objects in that world:

| Destination (`ux-audit.md` §4) | In the scene |
|---|---|
| Today / practice | The deck on the plinth's edge; its face-down stacks are today's remaining hands |
| Sky | The sky itself; tap it for the day's tablet; the armillary from there |
| Soul | The soul on the plinth; tap it to raise the tree |
| Path and insights | The Tree of Life round the risen soul: the spheres are the progress map, the paths the relationships |
| Homunculus | The flask on the ledge, lower right (as in `TODO.md` §7) |
| Journal | The book beside the flask |
| You (settings, account, birth data, export) | A small carved rune at the upper left |

Progress lives in the scene too: the deck's thickness for what remains of the course, the spheres'
states, the circle's rings of days, the stage name carved under the plinth. The offer lives in the
scene as sealed paths. For the first few days each object carries a pixel-text label; a label fades
once its object has been used three times and returns on a long press.

### 6.2 Minimal conventional chrome that is still needed

From the audit, and not negotiable for accessibility on phones:

- **A plain way in.** A conventional, labelled menu reachable as the first focus stop and by the
  screen reader (multiple ways to reach screens, WCAG 2.4.5), and an optional "plain navigation"
  setting that shows a labelled bar for anyone who wants it.
- **Single-pointer alternatives to every gesture** (WCAG 2.5.1, 2.5.7): each card shows tappable
  answer labels on request, and a "plain cards" setting turns the hand into a radio list with the
  same wording, Back and Forward. Screen readers get the list automatically.
- **Text equivalents for the scene**: the "In words" region of `ux-audit.md` §3.8, extended to the
  spheres and the familiar.
- **Reduced motion**: the rise, stretch and circle become a cross-fade; cards slide without spin;
  auto-advance off (`ux-audit.md` §3.2).
- **Hit areas of at least 44 px** on every scene object, whatever its drawn size; safe-area insets;
  `100dvh`.
- **Legible text**: pixel fonts for display only; body text in a readable face at 16 px or more on
  panels with measured contrast (`ux-audit.md` §2.3, §5.1).
- **System Back** works everywhere (`ux-audit.md` §4).
- **State text** for saving and offline ("Saved on this device").
- **Store purchase surfaces**: the system purchase sheet, the price and renewal terms, Restore
  Purchases, and links required by the stores. These are store requirements (§5.4), not product
  copy.

---

## 7. Metrics and first experiments

### 7.1 What a healthy loop looks like here

Primary:

- **Revealing days per week** per active person (days with at least one hand). Target: 4 or more.
- **Time to first reveal** on day 1 (first scoring unit closed). Target: under 8 minutes for 80%.
- **Stage progress by cohort**: share reaching *melt* by day 7 and *shake_off* by day 30.
- **Retention**: D1, D7, D30, D90, and DAU/MAU. Targets I would set for this product: D1 45%,
  D7 25%, D30 15%, DAU/MAU 0.35. Category averages for consumer apps are well below these; the daily
  sky and the cumulative soul are why the targets can be higher.

Loop mechanics:

- Hands per active day (healthy 1.4-1.8) and the share of days using all three.
- Hand completion rate (started hands finished; target 95% or more).
- Back taps per hand, skip rate by format, seconds per card by format, drop-off at a scale switch
  inside a hand.
- First-cycle completion by day 60.
- Tree opens per week; sphere taps; sealed-path taps.
- Homunculus sessions per week; journal entries and words per week.
- Notification opt-in, open rate, next-day hand rate after a notification, and disable rate.
- Reactivation: share of lapsed people who draw a hand within 7 days of return.

Data quality, read beside every engagement metric (counter-metrics):

- Long strings of the same direction in a hand, cards answered in under a second, `K_m` over time,
  and card-versus-list equivalence per subscale. Engagement that degrades answers is not health.

Revenue beside the loop:

- Conversion within 14 days of the first sealed-path tap; retention of people shown an offer who did
  not buy (an offer must not cost retention); paid users' hands per week (if paying makes people
  practise less, depth has replaced the loop instead of crowning it); churn at cycle completion.

### 7.2 First experiments

- **E1. Card against list, per format** (first, before anything else). Randomise new accounts to the
  card hand or the plain list for their first instruments. Compare means, variances, internal
  consistency per subscale, skip rate and time. It validates the whole hand, and the two-step RAADS-R
  card above all.
- **E2. Detent drag against swipe-then-tap for strength** on 4- and 5-point scales: Back taps, time,
  and the share of extreme answers.
- **E3. The first hand**: QCAE against PASQ (binary) against SOI-R (ladder), on D1 and D7 retention and
  second-hand rate.
- **E4. Soul update after every hand against once a day**: hands per day and D7.
- **E5. The sky choosing the suit against a fixed order**: hands per day and a one-question "did today
  feel meant for you" check.
- **E6. Notification sources** (sky fact, open unit, Homunculus callback) and opt-in timing (after the
  first reveal against at install).
- **E7. Offer placement**: the sealed path alone against the sealed path plus the Homunculus naming the
  depth when asked; read on conversion and on D30 of non-buyers.

---

## 8. Disagreements in advance

**With the subscription and tiering strategist.**

- *An onboarding paywall or a day-1 trial.* Common in horoscope apps, and I expect it proposed. I
  disagree: this product's value accumulates, so a paywall on day 1 sells a promise to someone who
  has not yet seen their soul move. The first offer belongs after the first reveal, in the scene, at a
  pull moment.
- *Selling hands, unlimited hands, faster clarity or streak freezes.* I hold that none are ever sold
  (§5.2). Clarity that can be bought stops being a reading.
- *Gating whole stations by tier* (for example Binah or Tiferet as paid). I would gate depth, not
  stations: every sphere reveals its first level free, and the paid tiers are the paths, the long
  readings, the timeline and longer conversation. The tree's own structure (vessels and channels)
  makes the tiers legible without a pricing table.
- *The annual plan on day 1.* I would put the longer plan at first-cycle completion, when the whole
  tree has been seen.

**With the conversational-companion product lead.**

- *The Homunculus as the centre of the loop*, with a daily chat check-in instead of the hand, or items
  asked conversationally. I disagree: items must stay verbatim on cards or the instruments change; the
  hand is the measurement engine and the soul is the reward. The Homunculus is the guide and
  interpreter, and the best return trigger after the sky, but not the loop's centre.
- *"Pushing buttons" right before a hand.* Provocation primes answers. I would keep provocation for
  conversation and the journal, never in the minute before a hand.
- *Companion guilt notifications* ("I missed you", "I've been waiting"). They are negative
  reinforcement and conflict with the owner's brief. Dated callbacks to real events do the same work
  honestly.
- *The Homunculus making offers.* I would keep commerce out of his mouth except when asked (§5.3).

**With both, probably.** An LLM-written daily horoscope with free interpretation. I would keep the
synchronicities grounded in computed facts and sourced or authored rule text, within the traditions
of record (`progression.md` D5, D6). The "grounded advice" the owner asked for is grounded in exactly
this sense.

---

## 9. Decisions for the owner

Recommendation first in each.

1. **The card gestures.** *Recommend:* direction for the pole, drag marks for strength, swipe up for
   the midpoint; the two-step turning card for RAADS-R; dial and ladder faces for the 7- and 9-point and
   count formats; tap to set aside. *Alternative:* binary swipe only, with strength chosen by a tap
   after.
2. **Card-versus-list equivalence check before launch (E1).** *Recommend:* yes, with the plain list
   kept as a setting for good. *Alternative:* launch with cards only.
3. **Inputs off the hand.** *Recommend:* birth data, routing, primitive poles and the Wechsler form as
   input tablets, not cards; settle the RAADS-R cover first (`progression.md` D15). *Alternative:* deal
   them as inscription cards.
4. **Hand composition.** *Recommend:* seven cards, at most two runs, each contiguous in one block;
   every hand closes a unit where the path allows; carry-over first. *Alternative:* hands that follow
   lesson edges exactly (4 to 10 cards), which departs from the owner's seven.
5. **A provisional scoring run after every hand**, so the soul changes after every hand that closes a
   unit. *Recommend:* yes (needs `progression.md` D3's provisional role). *Alternative:* update at
   instrument completion only, which leaves most hands without a visible reward.
6. **The daily allowance.** *Recommend:* one hand makes the day; two more on offer; the cap of 21 the
   same for free and paid; hands never sold. *Alternative:* no cap.
7. **Continuity.** *Recommend:* day glyphs etched into the alchemical circle and this week's planetary
   days lit; no streak counter, no streak freeze, no decay. *Alternative:* a run-length streak number
   (allowed as a count under `ux-audit.md` O7).
8. **The horoscope's role.** *Recommend:* it names the station of the day and breaks ties in the deal;
   its text before the hand gives sky facts and the station, not claims about the trait that hand
   measures. *Alternative:* a horoscope independent of the deal.
9. **Sphere reveal states** (dark, kindled, revealed, whole, deepened) and Da'at hidden until the
   first cross-check. *Recommend:* as in §3.3. *Alternative:* lit or unlit only.
10. **Where revenue lives.** *Recommend:* depth (sealed paths, long readings, the timeline, longer
    conversation, all synchronicities); every station's first reveal free; no offers in the moments of
    §5.3. *Alternative:* station-gated tiers.
11. **Notifications.** *Recommend:* asked by the Homunculus after the first reveal; at most one a day;
    sky, open unit or callback content only; thinning after a lapse; never offers. *Alternative:*
    asked at install.
12. **The loop after the instruments.** *Recommend:* retake hands at the `tables.retake` intervals,
    the observer invite built, the journal, then the chakra mirror. Set a retake interval for the
    `borderline_pas` blocks. *Alternative:* no retakes in the daily path; retakes only on request.
13. **Navigation.** *Recommend:* in-scene objects with first-days labels, plus the minimal chrome of
    §6.2 (a plain menu, plain cards, In words, reduced motion, store surfaces). *Alternative:* the ux
    audit's five-tab bar, which the owner's brief argues against.
14. **Back and Forward in a hand.** *Recommend:* the discard pile and the deck's edge, plus system Back
    one card at a time during a hand; the swipe is an answer, never navigation. *Alternative:* in-app
    buttons only, system Back leaving the hand (`exam-flow.md` §3.2).
