# Open points and gaps: what awaits the owner

As of 2026-12-12. This document gathers every point that waits on the owner, and every gap found
so far, in one place. It decides nothing. The reasoning behind each point is in the source named
beside it; the owner's own words are in `docs/VISION.md`; the phases are in the third plan of
`implementation_plan.md`.

Each decision is written as a question, then the recommendation on file, then what it holds up.

---

## 1. Where things stand

**Built, tested and pushed (draft PR #7):**

- Back and Next in the test, and answers that can be changed while a session is open.
- Every answer saved as the person goes: a queue on the device, sent with retries. Answering
  offline, closing the tab or an expired sign-in loses nothing, and the test reopens where it was.
- The phone layout of the live app: a bottom tab bar, no sideways scrolling at 320 px, 44 px tap
  targets, scales in one line or one column.
- The soul renderer pauses when off-screen and recovers from a lost graphics context; the
  armillary page works by touch.

**Being built:** phase 2c (the static prototype brought in line; the UI document updated).

**Waiting for approval:** phases 3 to 19 and 13b. Nothing past phase 2c is started.

---

## 2. Before anything else: your own sitting

You said your thoughts on the subscales and scales will be clearer once you can take the entire
test in one sitting and review the results against your last 15 months of journaling.

**What works today.** The live app's Exams screen lets you tick every instrument and take them as
one session, now with Back / Next and saving. The results reach the insights, the write-up, the
soul and the JSON export (which carries the scores). `docs/LIVE.md` describes the one-click
Codespaces launch.

**Gaps for this sitting:**

| Gap | Effect | What would close it |
|---|---|---|
| The branch is not merged | The Codespace from `main` does not have Back / Next and saving | Merge PR #7, or open the Codespace on this branch |
| No journal upload in the server | Your journals cannot be loaded through the app | Run the intake command line on your export, or build phase 13 first |
| Nothing reads what the writing says | The intake gives statistics about the writing (volume, timing), not its content. The comparison against your journals is yours to make by reading | The Hod analyser (`TODO.md` §6), unbuilt |
| The AACS has no wordings in the repository | The AACS cannot be taken (the PAI-BOR can: exam `paibor`, wordings from the Pittsburgh codebooks, `docs/research/pai-bor/source.md`) | The item texts (`TODO.md` §6). The article describes the six items but does not print them; project wordings are drafted for your approval (§4, Instruments) |
| SOI-R norm tables are missing | Four SOI-R insights cannot fire | The norm tables (`TODO.md` §5) |

**Decision A1. Should the full-battery sitting stay in the product, for you only?** You ruled that
no user is asked to fill out the whole thing at once. *Recommendation: keep the Exams screen behind
the owner access that already exists, and give everyone else hands of 7.* Holds up: phase 8.

**Decision A2. Do the thematic groups (L1 below) wait for your sitting?** *Recommendation: yes.
Phases 3, 4, 5, 10, 11, 12 and 13 do not depend on the groups and can go ahead; phases 6 to 9
wait.*

---

## 3. Decisions that hold up the next phases

| # | Question | Recommendation on file | Holds up | Source |
|---|---|---|---|---|
| — | Do you approve phases 3 to 19 and 13b as revised? | — | Everything after 2c | plan §2 |
| B1 | Where does the Python server run for the Vercel proof of concept, and on which database? Vercel can host the web UI, not the Python engines or the ephemeris. | The existing container on a host of your choosing; SQLite on a volume, or managed PostgreSQL | Phase 3 | architecture §6 |
| L1 | Which ideas are grouped together inside each subscale to make a hand? | Draft the groups from the item wordings and each instrument's literature, each with the insight it can yield; you approve them as a set | Phases 6–9 | resolution §7 |
| L2 | How does a card take an answer? | Swipe direction for the side of the scale, drag distance for strength, swipe up for the midpoint; a tap dial for the 15 cards a swipe cannot carry | Phase 8 | retention paper |
| L4 | Is the profile rescored after every hand? | Yes, so the soul changes after each hand. Today it changes only when a whole instrument is finished | Phase 9 | resolution §7 |
| L7 | Does entering ten Wechsler scores from a printed report in one form count as "the whole thing at once"? | No: treat it as entry of report scores | Phase 7 | plan §4 |
| H8 | Concept art for the dwarf in the flask, from your reference direction | Art comes to you before he is built; the face and flask are our own design | Phase 15 | plan §4 |
| J-R1 | Which reflection exercises go with which profiles, and their texts | Research first, then you approve the table | Phase 13b | plan §4 |

---

## 4. Other decisions, by subject

All have a recommendation in the plan (§4) and can be taken as recommended unless you say
otherwise.

### Loop and cards
- **L3** Compare cards against a plain list before launch, since a change of format can shift
  answers. Recommended: yes, and keep the plain list as a setting.
- **L5** How hands are packed: whole groups, at most two runs per hand.
- **L6** The horoscope's text: computed facts plus synchronicity rules written as data, or prose
  composed nightly by a model from the same facts.
- **L8** Navigation: the scene's objects (deck, sky, soul, flask, book) as the main navigation once
  they exist, with a plain menu always reachable.
- **L9** In a hand, Back is the discard pile and Forward the deck's edge; a swipe is always an
  answer.
- **L10** Where the journal moment sits in the day: at the end of the loop.
- **L11** Record time on each card, changes and skips, for the Homunculus's reaction.
- **L12** Retakes at the existing intervals; whether the observer invite is built (`TODO.md` §3).
- **L13** Reminders: one a day, opt-in.

### Garden, wishes and shrine
- **G1** The level thresholds of the two meters across the year. A placeholder ladder at 7, 30, 90,
  180 and 365 days stands until you set them. Which streak levels unlock the wish and the shrine.
- **G2** How dense the garden may get before older plants grow instead of new ones being added.
- **G3** The maxims: in your file's order from each person's first day, or the same maxim for
  everyone on a date.
- **G4** How a wish finds its one recipient; whether wishes and offerings are anonymous.

### Soul and tree
- **S1** Five states for each sphere (dark, kindled, revealed, whole, deepened); Da'at hidden until
  the first comparison across instruments.
- **S2** What a sphere opens.
- **S3** What the clickable anima / animus is: the familiar beside the soul, and the figure itself
  when its form is the anima or animus.
- **R9 detail** What the day-and-week reading shows on a soul tap. Sourced text exists for the
  Jyotish periods and the Babylonian sky; none exists for transits or panchanga, which appear as
  facts only.

### Homunculus
- **H1–H2** Hosted model calls behind a character service; the model chosen per task on an
  evaluation set.
- **H3** His free allowance, shown as the liquid in his flask.
- **H4–H5** Every challenge cites its source; his stance (ground, press, credit, step).
- **H6** No per-user model weights.
- **H7** His memory as a shelf the person can open.
- **His name.**
- **What he says if asked about the reflection exercises** (seventh statement): yours to script.

### Journal
- **J1** Import paths: files first, an Apple Shortcut for Apple Notes, a share extension later.
- **J2** Where entries are stored.

### Backend and ports (you said: later)
- **B2** The backend after the proof of concept. **B3** Phones: installed web app, then a wrapper.
  **B4** Streaming.

### Tiers and payments (you said: far away)
- **T1–T2** and the rest of the council's proposal: the daily loop free for good; paid begins at
  the readings that cross between spheres. Prices near $9.99 and $19.99 a month are the council's
  judgement, untested.

### Instruments
- **AACS** What fills the six AACS slots? Recommended: C, both. A: keep the TMF there, with its
  CC BY attribution (it is openly licensed and validated; the AACS comparison switches on, no
  added length). B: an AACS-form block in slots of its own, 11 points numbered 0 extremely
  masculine, 5 equally masculine and feminine, 10 extremely feminine (feminine high, as the
  polarity convention in `docs/OBJECTIVE.md`), the six contents the article describes, in the
  project's own wordings marked proposed, as a self form and/or an observer form. C: A, and B
  beside it, the self form first and the observer form when the observer invite is built (L12).
  The article (now in hand) describes the AACS items but does not print them. Drafts of both
  forms for you to approve or change: `docs/research/aacs/proposed-form.md`; the options side by
  side: `docs/instruments/jungian.md` 1.6; `TODO.md` §3.

### Older open decisions, still open
`TODO.md` §3 lists them: Tree of Life decisions 4–9, the architecture council's items, the
decisions council's rulings to ratify, the thresholds set in the insights review, and the scorer
and store questions. None blocks the phases above, but L1 and L4 touch the scorers.

---

## 5. Things only you can supply

- **The maxims** (you have 1001). The plan ships an empty file with a schema.
- **The exact scripted words of the Homunculus's self-harm response** beyond your grandfather's
  sentence, and the support services the referral card names, per country.
- **The level names and rewards** of the cultivation ladder.
- **Approval of the concept art** for the dwarf in the flask, the garden's plants and its animals.
- **Item wordings** for AACS, and the SOI-R norm tables, if they are to be used. For
  the AACS: approval or change of the project's drafted wordings (§4, Instruments).

---

## 6. Gaps

### In what is built
- Not run against PostgreSQL (there was none in the build environment). SQLite passes.
- Not tried on a real phone or with a real screen reader; checked in headless Chromium and by
  reading the markup.
- If a phone's browser never gives back a lost graphics context, the Redraw button cannot revive
  the soul; the app would have to remount it. Not built.
- The app does not notice changes made on another device until it is reopened or brought back to
  the front.
- The Docker image builds neither ephemeris driver (`TODO.md` §6). Phase 3 must fix this for the
  proof of concept.
- Sign-in tokens last 30 days and are never renewed, and no time zone is stored for a user, so
  "today" is UTC. Both are in phase 4.
- The birth record keeps no history and no source for the time. Phase 5.
- The Jyotish running period shown goes stale within weeks of entering birth data. Phase 4.

### In the design
- **Scoring by idea group does not exist.** The scorers credit only complete subscales, so a hand's
  group reading (R1) is new work, and it is not a normed score.
- **Grouping by idea reorders RAADS-R** against its published order.
- **No sourced text for daily transits or panchanga**, and the 35 Babylonian omens are birth omens.
  The daily and weekly readings rest on the running periods, the Babylonian sky and the
  synchronicity rules, which are still to be written.
- **The synchronicity rules** (sky against personality data) do not exist yet. Phase 10.
- **Reflection:** ABA is a method a practitioner applies to someone else, so what of it can be done
  alone in writing is unknown until the research. The profile includes an autism measure.
- **The Homunculus's stance is untested** against a hosted model: whether it will "press" as you
  want, and whether the scripted self-harm response can sit beside generated replies, needs an
  early trial.
- **Matching a wish to a recipient by profile** uses one person's profile to route another's
  message; the matching themes are undefined (G4).
- **After the instruments are complete** the loop rests on retakes (about one hand a day), the day
  and week reading, the garden, the journal and reflection, and the Homunculus. The chakra mirror
  is a to-do.
- **Notes import:** Apple Notes has no interface for other apps; the routes are an Apple Shortcut or
  a share extension in a wrapped app.

### Outside facts reported by the agents, not verified
- Apple's rule on permission before personal data goes to a third-party AI; the GDPR's Article 9;
  AI-disclosure and companion-chatbot laws in California, New York and the EU (X1).
- The Swiss Ephemeris licence (AGPL or paid) and Astrolog's (GPL v2) in a paid product (X2). You
  ruled: build first.
- Store requirements for apps that show one user's writing to another, which the wish and the
  shrine do (X4). To check when the store ports are planned.
- Store commissions and link-out terms, which have been changing (X3).

### In the process
- The earlier councils' rulings are all marked proposed until you ratify them.
- Phases 3 to 19 have file lists but no tests written yet; each phase lands with its own.
