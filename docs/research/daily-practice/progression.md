# Daily practice: progression, daily sky and verified birth time

Research and design for the owner's direction of 2026-12-12:

- **A.** Users log in daily. The exams progress like Duolingo: a few questions a day, not a whole
  instrument at once. Each day the user can also consult their Babylonian horoscope and their
  Jyotish breakdown.
- **B.** Users can enter a birth time verified from their birth certificate later, and Jyotish is
  recalculated from it.

This document changes no code. Citations are `path:line` as of commit HEAD on 2026-12-12. Project
rules respected here: no unordained rules or disclaimers (`CLAUDE.md`), and scores are never shown
on screen (`TODO.md` §2). Choices that belong to the owner are under §8, each with a recommendation.

---

## 1. Findings

### 1.1 The instruments

Item counts come from `modules/exams/defs/*.json`. Only subject-facing blocks are counted.

| Exam | Blocks (items) | Response scales and time frames | Ordering facts |
|---|---|---|---|
| `qcae` | `qcae` (31) | `qcae4`, present tense | Items are grouped by subscale in EMERGE numbering (`qcae.json:14`). Subscales: PT 1–10, OS 11–19, EC 20–23, PeriR 24–27, ProxR 28–31 (`modules/qcae/scoring.py:14-20`) |
| `soir` | `soir` (9) | one item "past 12 months", the rest none stated | Facets 1–3, 4–6, 7–9 (`modules/soir/scoring.py:16-21`) |
| `raadsr` | `cover` (12), `items` (80) | split response now / before 16 (`part_b`) | Subscales are interleaved through the published order (`modules/raadsr/key.py:20-26`). Instructions: "about an hour" (`raadsr.json:14`) |
| `pasq` | `pasq` (70) | a/b, shown in random order | Dimensions interleaved |
| `pasqb` | `primitive_poles` (3), `basic` (72, 36 shown per subject) | a/b | `requires` the profile's `pas.{ei,rf,au}.primitive` (`pasqb.json:15`); `show_if` on the pole (e.g. `E1`) |
| `pas_wechsler` | `form` (1), `subtests` (10) | weighted scores copied from a report | An entry form for a test given elsewhere, not a timed task in the app. The scorer needs all ten subtests (`modules/pas/wechsler.py:77-79`) |
| `anima_animus` | `routing` (6), `polarity_self` (6), `anima_stage` (16), `animus_stage` (16); `polarity_observer` (6) is observer-only | TMF 7-point and others | `partner_presentation` has a `show_if` on `orientation` (`anima_animus.json:467`). The RAADS-R cover gender is derived from routing `gender_identity` (planner) |
| `type_modes` | `type_modes` (24) | | 8 modes × 3 items |
| `borderline_pas` | `dcs` (18), `icd11bp` (4), `bollas` (18), `pasqbs` (12), `pasqc` (15), `ptarousal` (6) | `freq5_2y` "the past two years"; `agree5` "in general, as an adult"; `qcae4` | `pasqbs` items have `fills` and wait for the primitive PAS reading (`runner.py:114-119`). `ptarousal` uses the QCAE scale "so the block can be given in the same sitting" (`docs/instruments/borderline-and-pas.md:338`) |

**Total:** about 382 subject items in the questionnaires, plus the 11-field Wechsler entry form.
Ask-once saves one item under the default decisions: the planner plans 208 items for
qcae + raadsr + soir + anima_animus + pasq and asks 207.

`modules/exams/sequence.py:13-56` lays items out in exam, block and item order. It marks the items
the planner suppresses (`asked: false`, `derived_from`) and the items it merges (`merged`,
`answers_for`, `part_b`). A suppressed item's source can come later in the sequence
(`docs/modules/exams.md:146-149`). Nothing in the sequence is timed, and nothing requires a
single sitting.

### 1.2 Sessions and completion (`server/examrunner/runner.py`)

- `create` (`runner.py:69-81`) builds one `exam_session` for a list of exams. The whole sequence is
  frozen into the row. There is no expiry: a session stays `open` until it is finished.
- `_pending` (`runner.py:96-121`) recomputes what is still to ask on every call. It skips answered
  items, unasked items, observer items, items whose `show_if` is unmet, and `fills` items while the
  profile has no pole.
- `answer` (`runner.py:227-261`) upserts one answer, plus its `answers_for` copies, in one
  transaction. A skip is final within the session. Sending the same answer again fails with "not a
  question waiting" (`runner.py:235-236`), so a retry is not idempotent.
- `finish` (`app.py:393-424`) works at any point, with no completeness check. It runs consistency
  and the pipeline over the session's answers and sets the status to `scored`.
- Open sessions already survive across days on the server. The UI keeps exactly one session id in
  `localStorage` (`live.js:7,204,210`), and there is no route that lists a user's sessions
  (`app.py:74-102`).

### 1.3 From a finished exam to the outputs (`server/examrunner/pipeline.py`)

1. **Consistency.** `ccheck.run` runs on the session's responses (`pipeline.py:252-259`). Its
   `filled_responses` carry the derived and split answers the scorers read (`pipeline.py:260`).
   It holds 84 cross-instrument comparisons (QCAE–RAADS-R and others) and compares only answers
   inside the same session. Each comparison records `interval_days`, and `long_interval` is set
   above 90 days (`modules/consistency/check.py:322-328`, `config.py:40`). Answers spread over days
   are therefore already handled.
2. **Scorers.** Each module gets one job (`pipeline.py:261-271`). Observation ids are
   `<module>-<sid>` (`pipeline.py:91-97`), and `stored()` treats `oid` and any `oid-<suffix>` as
   already done (`pipeline.py:78-84`). PAS is fed by `pasq`, `pasqb`, `pas_wechsler` and the
   `pasqbs`/`pasqc` supplements in one call (`pipeline.py:138-187`). Borderline runs last, from the
   snapshot (`pipeline.py:293-303`).
3. **Store.** The Universal Profile store is append-only. In an export, the latest take of a module
   is its whole `observation` and `values`, and earlier takes become `history`
   (`modules/profile/uprofile/export.py:3-6,131-160`). A later take with fewer values therefore
   hides the earlier values. Observation roles are `take`, `key` and `responses`
   (`modules/profile/uprofile/migrations/0001_init.sql:63-71`), and export reads only `take` and
   `key` (`export.py:105-106`). `Ingestor.store` already takes a `role` argument (`ingest.py:186`).
4. **Insights, write-up and scene.** These are computed on request from the snapshot
   (`app.py:461-499`). Nothing is cached apart from the armillary sphere, which is keyed by the
   birth record (`app.py:501-509`).
5. **Fidelity.** Coverage is `items_answered / items_total` (`modules/visualizer/resolver/fidelity.py:126-128`).
   Fidelity is `C·(0.30R + 0.30K + 0.40Q)` (`fidelity.py:334-345`). Retakes count takes in history,
   weighted by interval against `tables.retake.min_interval_days`: pas 180, qcae 14, raadsr / soir /
   anima_animus 30 (`fidelity.py:141-163`, `maps/clarity.json`). The soul's emergence stage
   (membrane, struggle, melt, shake_off, figure, manifest) is `bucket(clarity.total, [0.10, 0.25,
   0.45, 0.65, 0.85])` (`maps/clarity.json:1147-1151`).
6. **Unlock data already exists.** Insights return `unlock: [{exam, count}]`, which says how many
   rules each exam would unlock (`server/examrunner/outputs.py:26-38`, `docs/modules/insights.md:221-222`).
   The UI prototype already ranks "next steps" by fidelity gain (`ui/prototype/js/app.js:928-940`).

### 1.4 What the scorers do with partly answered instruments

No scorer prorates. Each one scores only complete units and records the gaps:

| Scorer | Rule for partial answers | Citation |
|---|---|---|
| QCAE | Scores a subscale only when all its items are answered; a scale only when all its subscales are; total and split only when both scales are. `items_answered` is reported out of 31 | `modules/qcae/scoring.py:111-126,195-196` |
| SOI-R | Scores a facet only when all its items are answered; `soir.global` needs all nine | `modules/soir/scoring.py:113-136`, `observe.py:59` |
| RAADS-R | Scores a subscale only when it has no gaps; `total` needs all 80. Reports `missing` per subscale and `pending_part_b` | `modules/raadsr/scorer.py:150-158,182-187` |
| PASQ | Computes a share per dimension from the answered items ("n scaled when items are missing"). A partial PASQ still yields poles. The scaling is an open owner question | `modules/pas/pasq.py:175-195`, `docs/modules/pas-scorer.md:225` |
| pasqc / pasqbs | pasqc needs 3 of 4 items per dimension and 2 of 3 for stability; pasqbs needs 1 of 2 per subscale | `docs/modules/pas-scorer.md:267,290-292` |
| Wechsler | Refuses unless all ten subtests are present | `modules/pas/wechsler.py:77-79` |
| Anima / Animus | Polarity needs 5 of the 6 TMF items | `modules/anima_animus/config.py:43`, `scoring.py:95-110` |
| Borderline | The weighted-mean formula renormalises over missing parts | `modules/borderline/formula.py:5,48,172` |

**Consequence:** a partial instrument already gives honest partial values at subscale granularity,
with coverage below 1. Nothing is estimated. The one exception is PASQ, whose partial poles would
then drive the wording of `pasqb` and `pasqbs`.

### 1.5 Birth data today

- `put_birth` (`app.py:284-358`) validates the input, resolves the place and converts the time to
  UTC. `birthtime.to_utc` handles the tz database with ambiguous and nonexistent times, and returns
  409 with candidates for an ambiguous time (`birthtime.py:85-117`, `app.py:316-324`).
- The `birth` row is **upserted**, overwriting the old one. There is no history and no field for
  where the time came from (`migrations/0001_init.sql:33-50`, `app.py:332-336`).
- Precision is `time_uncertainty_min` (nullable). An unknown time is `time: null`.
- `pipeline.birth` (`pipeline.py:339-381`) appends a `subject` take carrying every
  `subject.birth.*` key, so it replaces the earlier birth data. It always runs the Babylonian
  engine, at level `date`, `date_place` or `full`, and runs Jyotish when both time and place are
  known.
- Jyotish confidence is `1 − 0.6·min(1, u/120)` (`modules/profile/uprofile/ingest.py:311`). Without
  a stated uncertainty the resolver assumes 15 minutes (`maps/clarity.json` `tables.jyotish`).
- `birth_time_sources` ("independent sources that agree on the birth time") is in the schema. It
  is Jyotish's retake count `n_eff` (`fidelity.py:144-145`) and is accepted by ingest
  (`ingest.py:313-314`), but the server never passes it (`pipeline.py:396-399`).
- Babylonian confidence is 0.40 / 0.45 / 0.55 by input level (`modules/babylonian/engine.py:24`).
- **A second submission** appends new `subject`, `jyotish` and `babylonian` takes; the old ones
  become `history`. A chart that could not be computed gets an empty take, so a stale reading is
  not shown (`pipeline.py:436-449`, `app.py:349-351`). Stale `subject.birth.*` key observations
  are nulled (`app.py:360-375`).
- Insights, the write-up and the scene follow automatically because they are computed on request.
  The sphere cache key changes with the birth record.
- The rule JY-BIRTH-TIME already tells the user to "Find a recorded birth time (birth certificate,
  hospital record) and re-run Jyotish" (`modules/insights/rules/jyotish.json:318-330`).

### 1.6 What the engines can compute for an arbitrary date

**Jyotish** (`modules/jyotish/`):

- The driver offers `pos JDUT LAT LON` (nine grahas, Asc, MC, ayanamsa, at any instant) and
  `sat JD0 JD1 STEP` (`drv.cpp:18-55`).
- `chart()` computes the natal chart, every Mahadasha, the Antardashas of the running Mahadasha,
  the Pratyantardashas of the running Antardasha, and Saturn stays from birth to at least five
  years past `--asof` (`jyotish.py:60-132`).
- The server passes `--asof` = the day the birth was entered (`pipeline.py:391`). The profile's
  `jyotish.mahadasha`, `.antardasha` and `.pratyantardasha` are therefore frozen at that day.
- `descent/asof.py:36-61` re-dates them for another as-of date, but only from the stored lists. A
  date past the running Antardasha "is left as it is" (`asof.py:40`), so the Pratyantardasha shown
  goes stale within weeks.
- Today's transit positions are one `pos` call away, but nothing in Python asks for them.
- Panchanga is not in the engine. The tithi and paksha basis is cited only in the visualizer
  (`docs/visualizer/skybox.md:205`, Surya Siddhanta ch. 2). The Jyotish driver has no sunrise
  command, so vara from sunrise cannot be computed with it; `drv_bab rise` has one
  (`drv_bab.cpp:4-20`).
- The tradition of record is the BPHS Vimshottari plus the Sade Sati doctrine
  (`docs/modules/jyotish.md:1-4`). General gochara and panchanga lie outside it.

**Babylonian** (`modules/babylonian/`):

- `chart()` reads the sky of any civil date: date only (read at Babylon), date and place, or a full
  instant (`engine.py:69-205`, `cli.py:27-67`).
- For an arbitrary date it gives: positions by Babylonian sign, the Babylonian month and day
  (day starting at sunset), the Lunar Three, the Moon's elongation, illumination, waxing state and
  age, first and last visibility within 15 days, eclipses within six lunations with land and
  Jupiter present, the nearest solstice or equinox, and the Moon by Normal Star (at `full` level
  only, `engine.py:175`).
- All descriptive text is sourced data: `months.json`, `signs.json`, `gods.json`, `lands.json`,
  `normal_stars.json`. The 32 Normal Stars come from the *Astronomical Diaries* I 17–19
  (`docs/modules/babylonian.md:168-172`).
- The 35 omens in `data/omens.json` are **nativity** omens: "If a child is born when …"
  (`omens.json` `_about`; `reading.py:1-38`). They describe a birth, not a day.
- Verified *Enūma Anu Enlil* omens about a day's sky ("If the moon becomes visible on the 1st day:
  good for Akkad …", SAA 8 373; the Jupiter-in-eclipse omen, SAA 10 90) are quoted in
  `docs/research/babylonian-sky/alexander.md` §4. They are not in any data file, and they concern
  the king and the land, not a person.
- The horoscopes have no transit doctrine, no ascendant and no houses
  (`docs/modules/babylonian.md:4-9`).

### 1.7 Accounts, sessions and "today"

- Sign-in options are Google, Apple, dev, guest and owner (`app.py:174-227`). Bearer tokens are
  stored hashed. **Expiry is fixed at 30 days from sign-in and never extended**
  (`app.py:118-133`, `config.py:56`).
- A guest is a random `sub` (`app.py:196-201`) whose only key is the token in `localStorage`. When
  it expires on day 31, the account cannot be reached again, and a daily guest loses everything.
- `/api/auth/(google|apple)/id-token` (`app.py:84,222-227`) already serves native sign-in, which
  will suit a mobile app.
- Accounts store no time zone. "Today" is UTC midnight throughout (`export.py:73-74`, `runner.now_iso`).
- The static server has no `.webmanifest` type (`app.py:43-45`). There is no manifest and no
  service worker.
- `cryptography` and `PyJWT` are already pinned (`server/requirements.txt`). Web Push (VAPID ES256
  plus aes128gcm) needs no new package.

---

## 2. What can be split and what cannot

**Unit of splitting: the lesson.** A lesson is a contiguous run of items in administration order,
inside **one block**, so it shares one set of instructions, one response scale and one time
frame. Where a block is grouped by subscale, lesson edges fall on subscale ends, so finishing a
lesson can produce a value. Different instruments may follow each other within a day, but items
from different blocks are never interleaved inside a lesson. This keeps the context each item was
normed in.

| Exam | Split? | Lessons (items) | First value appears after | Must stay together |
|---|---|---|---|---|
| `soir` | One lesson | L1 all 9 | L1: the three facets, global and gap | — |
| `qcae` + `ptarousal` | Yes, by subscale | L1 PT 1–10 (10); L2 OS 11–19 (9); L3 EC + PeriR 20–27 (8); L4 ProxR 28–31 + `borderline_pas.ptarousal` (4 + 6, same `qcae4` scale) | L1: `qcae.perspective_taking`; L2: `qcae.cognitive`; L4: total, split and stability | Each subscale |
| `anima_animus` | Yes, by block | L1 `routing` (6); L2 `polarity_self` (6); L3–L4 `anima_stage` 8 + 8; L5–L6 `animus_stage` 8 + 8 | L2: polarity (5 of 6 items needed) | `routing` comes first: it drives `show_if` and the RAADS-R gender derivation |
| `type_modes` | Yes | L1–L3, 8 each | L3: modes scored with anima_animus | — |
| `raadsr` | Yes, by count | L1 `cover` (12); L2–L9 items in published order, 10 each | Subscales are interleaved, so values arrive late; `total` at L9 | Each item's `part_b` is part of the item. Schedule after `anima_animus.routing` so the derived gender exists |
| `pasq` | Yes, by count | L1–L7, 10 each | **Only at completion** (§8, D3) | Must finish and be scored before `pasqb` and `pasqbs` are shown |
| `pasqb` | Yes | L1 poles (3, prefilled) + 7; L2–L4 about 10 each | At completion | Unlocks after `pasq` is scored |
| `borderline_pas` dcs + icd11bp | Yes, by criterion pair | L1 dcs criteria 1–4 (8); L2 criteria 5–9 (10); L3 icd11bp (4, same scale), joined to L2 if the user does more | L1 (the formula renormalises) | Each criterion pair |
| `borderline_pas` bollas | Yes, by feature pair | L1 9; L2 9 | L1 | Each pair |
| `borderline_pas` pasqbs | Yes | L1 6; L2 6 | L1 | Unlocks after `pasq`; record the pole shown with each answer (§7) |
| `borderline_pas` pasqc | Yes | L1 dimensions ei + rf (8); L2 au + stability (7) | L1 | 3 of 4 per dimension |
| `pas_wechsler` | **No.** It is a form, not a lesson | One sitting, outside the daily path ("bring your report") | Immediately | All ten subtests (`wechsler.py:79`) |

There are about 50 lessons. At two lessons a day, the first full cycle takes about 25–30 days.

---

## 3. Daily loop design

### 3.1 One course per cycle

A **course** is one `exam_session` holding every instrument of a cycle
(`administration([all exam ids])`). Keeping everything in one session preserves two things that a
session per instrument would lose:

- ask-once suppression and merged wording across instruments (§1.1)
- the 84 cross-instrument consistency comparisons, which only compare answers inside one session
  (§1.3)

Lessons are views onto that session's sequence. The runner already serves pending items from a
frozen sequence, so serving "the next pending item of lesson U" is a filter on `_pending`.

Between day 0 and day 30, an open course's answers are spread over weeks. Consistency already
records the interval for each comparison and flags anything over 90 days.

### 3.2 When an instrument completes and gets scored

1. **Instrument complete.** An exam is complete when `_pending` holds none of its items. Its show_if,
   `fills` and suppressed items are resolved the same way the runner resolves them today. Skipped
   items count as handled.
2. **What runs at completion.** The server runs `ccheck.run` on all of the course's responses, then
   scores the module(s) the exam feeds. Each module is scored from all of the course's completed
   exams that feed it: PAS from `pasq` (+ `pasqb`) (+ `pasqbs`/`pasqc`), anima_animus from
   `anima_animus` (+ `type_modes`), qcae from `qcae` (+ `ptarousal`). Borderline runs as it does
   today.
3. **Run ids.** Each run gets id `<sid>.<n>`. Session ids use `[A-Za-z0-9_-]` only, so `.` cannot
   collide with `stored()`'s `oid-<suffix>` test (`pipeline.py:78-84`). `Pipeline.run` uses `sid`
   only for ids and logging (`pipeline.py:236-304`), so passing a run id needs no change inside it.
4. **Provisional or final.** A module's take is **final** once every exam feeding it in this course
   is complete, or when the user ends the course. Until then each run writes a **provisional**
   observation (role `provisional`; see §7). Export uses a provisional observation as the module's
   current values only if it is newer than the module's latest `take`. It never counts as a take in
   `history`. This keeps retake counts and the "between takes" insight thresholds honest: QCAE
   instability is 3 points between takes, and a provisional reading is not a take.
5. **Provisional values within an instrument.** These come from step 4 with a partial answer set.
   Because no scorer prorates, a provisional value exists only for complete subscales. Coverage
   (`items_answered / items_total`) rises lesson by lesson, so the soul's clarity rises with it.
   PASQ is held back until complete (§8, D3).
6. **Follow-up prompts.** Divergence follow-ups from consistency (`runner.py:134-143`) are offered
   at the end of the day on which an instrument completed: a short "a moment to reflect" step, the
   existing text box.

### 3.3 Selecting today's practice

Inputs:

- the user's local date (account `tz`, §7)
- the daily goal `G` lessons (default 2; the user can choose 1–3)
- the course's lessons with their state
- the dependency graph:
  - `anima_animus.routing` before the last RAADS-R lesson
  - `pasq` scored before `pasqb` and `pasqbs`
  - each instrument's lessons in order

Algorithm, run once per local day, with the result stored in `daily_plan`:

1. **Carry-over.** A lesson started and not finished comes first.
2. **Two tracks.**
   - Track A (long instruments): `raadsr`, then `pasq` → `pasqb` → `pasqbs` / `pasqc`.
   - Track B (short instruments): `soir`, `qcae` (+ ptarousal), `anima_animus`, `type_modes`,
     `dcs` / `icd11bp`, `bollas`.
   - With `G = 2`, the day gets the next available lesson from each track. With `G = 1`, the tracks
     alternate by day. With `G = 3`, the extra lesson comes from whichever track has the higher
     gain (step 3).
3. **Gain, used to order instruments within a track and to fill extra slots.**
   `gain(u) = W[m] · ΔF_m`, where:
   - `ΔF_m = ΔC · (0.30R + 0.30K + 0.40Q)`, with R, K and Q read from Da'at on the current
     snapshot (`fidelity.py:334-345`)
   - `ΔC` is the lesson's share of the instrument's items
   - the gain is multiplied by 2 when the lesson completes an instrument, because that is when it
     gets scored
   This is the formula the prototype already uses for "next steps" (`app.js:928-934`), now applied
   at lesson granularity. Progression rests on clarity, not on invented points.
4. **Focus.** At most two instruments are in progress at once, one per track. A new instrument
   starts only when its track's current one completes. This keeps each instrument's answers close
   in time, well inside the 90-day long interval.
5. **Day 1 onboarding.** Birth data, then `anima_animus.routing` (6 items) and `soir` (9). Both are
   short, and routing feeds later derivations.

**Going beyond the daily set.** After the day is complete, a "Keep going" button serves the next
lesson by the same rule. Extra lessons are recorded as `extra` and move the path forward.

**After the first cycle.** Retake lessons unlock per module when `min_interval_days` has passed
since the module's last final take: qcae after 14 days, raadsr, soir and anima_animus after 30, pas
after 180 (`maps/clarity.json` `tables.retake`). A retake course is a new course. These intervals
are the ones the fidelity formula already rewards, so the schedule is sourced, not invented.

### 3.4 Home screen on arrival (`#/today`)

From top to bottom, in one request, `GET /api/me/today`:

1. **The soul.**
   - The renderer shows the current scene, as `/api/me/scene` does today.
   - The stage name is shown in words (`clarity.emergence_name`); no number is shown.
   - If yesterday's practice moved it, "It took shape since yesterday" appears. This compares the
     stage, or the `clarity.delta` the resolver supports through `--previous`
     (`resolver/__main__.py:17`).
2. **Today's practice.**
   - Two lesson tiles, each showing the instrument short title, block title and item count.
   - Each tile reads "Start", "Continue (4 left)" or "Done".
   - When both are done: the day-complete state (the streak flame lit, "Keep going" offered).
3. **Today's sky.**
   - Two cards, Babylonian and Jyotish (§4), each one line folded, with a tap to open.
   - Jyotish shows "Add your birth time and place" until it can run.
4. **The path.** A link to `#/path` with the current section.
5. **One nudge at most**, drawn from the existing `unlock` and `next_step` insights: for example
   JY-BIRTH-TIME → "Enter the time from your birth certificate", or the Wechsler "bring your
   report" card.

No scores appear anywhere. Progress is expressed as lessons, items and stage names.

### 3.5 The path (`#/path`)

- A vertical path of lesson nodes in track order. Two lanes (A and B) merge at each instrument's
  completion node.
- An instrument's completion node is where its reading enters the profile: "QCAE joins your
  profile".
- **Section markers are the emergence stages.** Each lesson node shows the stage the soul is
  expected to reach by then, computed by running Da'at's `total()` forward with the expected
  coverage. The map is the soul's emergence, not a level counter.
- Node states: locked (with the reason: "after PASQ"), available, started, done.
- Birth data is the first node. "Verified birth time" is an optional node shown once a Jyotish
  reading exists.
- `pas_wechsler` is a side node ("If you have a Wechsler report").

### 3.6 Streak and day complete

- **Day complete:** the day's planned lessons are done, in the user's local date.
- **Streak:** consecutive local dates that are complete. It is computed from `daily_plan`, so no
  counter can drift.
- When no lesson is available (course done, no retake due), opening the daily sky completes the
  day, so the streak survives the gap between cycles.
- **Unlocks as the profile fills:**
  - insight groups appear as their keys arrive (insights already skip rules with missing keys and
    report which exam unlocks them)
  - the write-up gains sections
  - the soul passes stages
  - the Jyotish card appears with time and place
  - the "changed after verified time" view appears after a certificate time is entered
  No badges or points are invented. Grace days and streak freezes are §8, D10.

---

## 4. Daily sky design

Both cards are computed for the user's **local date** and cached:

- the shared sky part, once per place and date
- the personal part, once per account, date and birth version (§7 `sky_cache`, `daily_card`)

The daily Babylonian sky is read at the user's home place if set, else the birth place, else
Babylon. With no place it uses the engine's date level, `computed_at: Babylon`, the tradition's own
place (§8, D7). The reading moment is the local evening (sunset + 1 h), the time a Babylonian
observer recorded the night's sky; this also makes the `full` level, and with it `moon_star`,
available.

### 4.1 Babylonian card: "Today in the Babylonian sky"

Produced by `modules/babylonian/daily.py` [NEW]: `cli.prepare` + `engine.chart` for today's date,
with omens removed and the comparison with the nativity added.

| Field | Source | Exists today |
|---|---|---|
| Babylonian date: month (display spelling, logogram), day, intercalary flag, S.E. year, "the day began at sunset at …" | `engine.chart` → `calendar` (`engine.py:126-136`), `months.json` | yes |
| The day changes at tonight's sunset (time) | `rise_set.sun_set` (`engine.py:177,232-239`) | yes |
| The Lunar Three of this month | `babcal.lunar_three` (`engine.py:137`) | yes |
| The Moon: sign (Akkadian and translation), waxing or waning, illuminated fraction in words, age in days | `positions.Moon`, `moon` (`engine.py:92-102`), `signs.json` | yes |
| The Moon by a Normal Star: star name and gloss, cubits, direction | `moon_star` (`engine.py:175,208-218`; full level), `normal_stars.json` | yes (at the evening reading) |
| The five planets by sign, with god and Akkadian name; retrograde | `positions`, `gods.json` | yes |
| Visibility: visible or invisible tonight; first or last visibility within 15 days (event and date) | `visibility` (`engine.py:159-170`) | yes |
| Eclipses within six lunations: kind, type, Babylonian date, land, Jupiter present, visible at Babylon or at the place | `eclipses` (`engine.py:146-158`), `lands.json` | yes |
| The nearest solstice or equinox, with its Babylonian date | `solstice_equinox` (`engine.py:142-145`) | yes |
| Beside your birth: the Moon today in its natal sign; planets in their natal signs; "today is your Babylonian birth day" (natal month and day recur) | comparison with the profile's `babylonian.*` | computation: no (simple; to build). Interpretive text: **none exists**; show facts only |
| Omens for today | The data holds nativity omens only ("If a child is born when …") | **no honest daily text.** Not shown (§8, D6) |
| *Enūma Anu Enlil* day omens (e.g. the Moon seen on day 1; Jupiter in an eclipse) | verified quotations in `alexander.md` §4; not in data | no (would need a sourced data file; §8, D6) |

### 4.2 Jyotish card: "Your Jyotish today"

This card needs a Jyotish reading, which means a birth time and place. Produced by
`modules/jyotish/daily.py` [NEW] plus the insights engine run with `as_of = local date`.

| Field | Source | Exists today |
|---|---|---|
| Running Mahadasha, Antardasha, Pratyantardasha lords, each with its exact start and end date and days remaining | the period tree from `extra.mahadashas` (the `subs` arithmetic of `jyotish.py:91-95`) | partly: `descent/asof.py` re-dates only inside the stored lists (`asof.py:40`). A full `periods_at(mahadashas, date)` is to build; it is pure arithmetic and needs no driver |
| Next change: the next Pratyantardasha lord and its start date | the same tree | partly (insights `window().next`, `modules/insights/profile.py:119-140`) |
| Saturn: Sade Sati phase or Dhaiya today, and the date of the next change | `extra.saturn_transits` (`jyotish.py:97-113`), covering up to `asof + 5 y` | yes (refresh when the date passes the coverage) |
| Timing insight cards that hold today: JY-MD, JY-AD, JY-MD-AD-SAME, JY-PD, JY-AD-ENDS-SOON, JY-PD-ENDS-SOON, JY-MD-ENDS, JY-SS-PHASE, JY-SS-NEXT, JY-DHAIYA, JY-SATURN-DOUBLE | `insights.run` with as_of = local date, group `timing`, module jyotish (`rules/jyotish.json`) | yes. This is the existing authored, sourced text. The only gap is as_of: the server uses the UTC date today |
| Today's grahas: sidereal sign, nakshatra and pada of the nine; retrograde | driver `pos` at local noon (`drv.cpp:28-44`); the NAKS / SIGNS tables (`jyotish.py:27-30`) | the driver: yes. A Python call for "today": no |
| Each graha's sign counted from the natal Moon and from the lagna | arithmetic on the above | no (to build; counts only). Gochara interpretive text: **none in the repo**; outside the BPHS-Vimshottari tradition of record (§8, D5) |
| Tithi and paksha; the Moon's nakshatra today and the times it enters and leaves | elongation / 12° (basis `docs/visualizer/skybox.md:205`); bisection over `pos` | no (to build; basis cited) |
| Yoga, karana, vara (from sunrise) | yoga and karana from Sun + Moon; vara needs sunrise (`drv_bab rise`) | no; outside the tradition of record (§8, D5) |
| "Your period dates move about N days with your birth time" (while the time is not verified) | `birth_shift_days()` as in JY-BIRTH-TIME | yes |

### 4.3 Caching

- `sky_cache`: Babylonian sky per (lat and lon rounded to 0.1°, tz, local date, engine version), and
  graha positions per (UTC date). These are shared across users. Cost: about ten driver calls for a
  Babylonian chart, including `hel`.
- `daily_card`: the assembled personal card per (account, local date, kind, birth version). It is
  written on first view, so the day's card stays stable. Opening it is recorded as `activity` and
  counts toward the "nothing to practise" streak rule.
- **Real drivers are required.** The stub drivers replay fixed fixtures (`modules/jyotish/stub/`,
  `modules/babylonian/stub/`), so tests pin "today" to a fixture date.

---

## 5. Verified birth time design

### 5.1 Entry points

- The Jyotish card line "Your period dates move about N days with your birth time"
- The JY-BIRTH-TIME nudge
- The birth screen

### 5.2 The flow (`#/birth/verified`)

1. The screen shows the current record: date, place, the time as entered, and its source if
   known.
2. Form fields:
   - **Time as written on the certificate** (HH:MM, the local clock as recorded)
   - **Source**: birth certificate / hospital record / other record (`birth_certificate`,
     `hospital_record`, `other_record`)
   - **Precision**, with a default by source (§8, D8)
   - an optional note, such as the issuing office
   - no upload (§8, D9)
3. Submit goes to `POST /api/me/birth/time`. If the time is ambiguous, the existing 409 candidates
   flow asks which of the repeated hour (`app.py:319-322`).
4. The server keeps date and place, and records:
   - `time_source`
   - `time_attested_at` (when the subject entered it from the record)
   - `time_uncertainty_min`
   - `time_sources`: 2 when the previous time came from a different source and agrees with the new
     one within the larger of the two uncertainties, else 1
5. The server snapshots the old record into `birth_history`, writes the new `birth` row with
   `version + 1`, and calls `pipeline.birth` with `sources=time_sources`. This is a one-argument
   change to pass through to `store.ingest(..., sources=)`, which ingest already accepts
   (`ingest.py:303-314`). It re-runs Jyotish and the Babylonian reading at `full` level.
6. **What changed.** The diff is built from the module block before and after; the previous one is
   the latest entry in `history`.
   - **Jyotish:** lagna; Moon sign; janma nakshatra and pada; dasha balance at birth; every
     Mahadasha boundary with its shift in days; the running MD / AD / PD and their dates; Sade
     Sati cycle dates; the Asc position.
   - **Babylonian:** Babylonian day (a birth after local sunset moves to the next day,
     `engine.py:108-111`); watch; Moon by Normal Star; the omens selected (added or removed);
     input level.
   - The soul is shown before and after, from the scene at the previous snapshot versus now.
   - Changes are given as chart facts and dates. No confidence or fidelity numbers appear.
7. **Recomputed downstream.**
   - Automatically, because each is computed on request: insights, write-up, scene.
   - Through the cache key, which includes the birth: the armillary sphere.
   - Through the cache key, which includes the birth version: today's `daily_card`. Earlier days'
     cards stay as they were, stamped with their birth version.
   - The JY-BIRTH-TIME nudge stops once the uncertainty is small enough to shift dates by less than
     7 days.
8. **History.**
   - `birth_history` keeps every record with its source and the readings it produced.
   - The profile store keeps the old takes as `history`.
   - `GET /api/me/birth/history` lists the versions.

---

## 6. Data model and API, file by file

### Store: runner database

- **[NEW] `server/examrunner/migrations/0003_daily.sql`**
  - `ALTER TABLE account ADD` `tz TEXT`, `daily_goal INTEGER`, `home_place_name TEXT`, `home_lat`,
    `home_lon` (DOUBLE PRECISION), `home_geonameid INTEGER`, `reminder_time TEXT`.
  - `ALTER TABLE exam_session ADD` `kind TEXT` (`session` | `course`), `course_no INTEGER`,
    `ended_at TEXT`.
  - `ALTER TABLE answer ADD meta TEXT` (JSON: `lesson`, `local_date`, `shown_pole` for `fills`
    items).
  - `CREATE TABLE lesson_state` (`session_id`, `lesson_id`, `exam`, `block`, `track`, `seq`,
    `status` locked | open | started | done, `started_at`, `done_at`; PK (`session_id`, `lesson_id`)).
  - `CREATE TABLE exam_progress` (`session_id`, `exam`, `status` open | complete | provisional | final,
    `completed_at`, `last_run_id`; PK (`session_id`, `exam`)).
  - `CREATE TABLE daily_plan` (`account_id`, `local_date`, `tz`, `lessons` JSON, `goal`,
    `created_at`, `completed_at`; PK (`account_id`, `local_date`)).
  - `CREATE TABLE activity` (`account_id`, `local_date`, `kind` lesson | extra | sky_babylonian |
    sky_jyotish | birth_time, `ref`, `at`).
  - `CREATE TABLE sky_cache` (`scope`, `key`, `local_date`, `engine_version`, `payload`,
    `created_at`; PK (`scope`, `key`, `local_date`)).
  - `CREATE TABLE daily_card` (`account_id`, `local_date`, `kind`, `birth_version`, `payload`,
    `created_at`; PK (`account_id`, `local_date`, `kind`)).
  - `ALTER TABLE birth ADD` `time_source TEXT`, `time_source_note TEXT`, `time_attested_at TEXT`,
    `time_sources INTEGER`, `version INTEGER`.
  - `CREATE TABLE birth_history` (`account_id`, `version`, `record` JSON, `time_source`,
    `charts` JSON, `created_at`, `superseded_at`; PK (`account_id`, `version`)).
  - `CREATE TABLE push_subscription` (`id`, `account_id`, `channel` webpush | apns | fcm,
    `endpoint` UNIQUE, `p256dh`, `auth`, `created_at`, `last_ok_at`, `failures`).
  - Views `v_daily`, `v_streak` for the owner's queries, as in `0002_query.sql`.
- **[MODIFY] `server/examrunner/db.py`**: add the new tables to `TABLES` (the export / import bundle
  order).

### Store: Universal Profile

- **[MODIFY] `modules/profile/uprofile/export.py`**:
  - read role `provisional` alongside `take` and `key`
  - a module's newest provisional observation becomes its `observation` and `values` only when it
    is newer than the module's latest `take`
  - provisional observations never enter `history` and are not counted in `retake_count`
  - mark the block `observation.provisional: true`
- **[MODIFY] `modules/profile/uprofile/store.py`**: `append(..., role="take")` passes the role
  through to `Ingestor.store` (`ingest.py:186`).
- **[MODIFY] `modules/visualizer/schema/profile.schema.json`**: allow `observation.provisional`
  (`$defs/observation` already has `additionalProperties: true`, so this is documentation only).

### Exams

- **[NEW] `modules/exams/lessons.json`**: lesson cuts per exam and block (§2), track, and `after`
  dependencies. Data, not code.
- **[MODIFY] `modules/exams/validate.py`** (+ tests): every subject item is in exactly one lesson,
  lessons stay inside one block, and dependencies are acyclic.
- **[MODIFY] `modules/exams/loader.py`**: `lessons()` loader.

### Engines

- **[NEW] `modules/jyotish/daily.py`**:
  - `periods_at(mahadashas, date)`: MD / AD / PD with dates, plus the next change
  - `grahas_at(run, jd)`
  - `counts_from(natal_moon_sign, lagna, grahas)`
  - `tithi(sun, moon)`, `moon_nakshatra_span(run, date, tz)`
  Tests on the stub driver with a pinned date.
- **[MODIFY] `modules/descent/asof.py`**: use `periods_at` for dates outside the stored lists, so a
  stale lord is never left in place (`asof.py:40`).
- **[NEW] `modules/babylonian/daily.py`**: `sky_of_day(date, tz, lat, lon, run, natal=None)`, which
  wraps `cli.prepare` and `engine.chart`, drops `omens`, and adds the nativity comparisons. Tests on
  the stub.

### Server

- **[NEW] `server/examrunner/course.py`**:
  - create a course
  - lesson state
  - the next item of a lesson (filters `Runner._pending`)
  - exam completion detection
  - completion runs (`Pipeline.run(subject, "<sid>.<n>", subset, full responses)`), provisional or
    final
  - ending a course
  - retake availability from `maps/clarity.json` `tables.retake`
- **[NEW] `server/examrunner/daily.py`**: local date from `account.tz`; the daily plan (§3.3);
  streak; the `today` payload.
- **[NEW] `server/examrunner/sky.py`**: the two cards, `sky_cache` and `daily_card`.
- **[NEW] `server/examrunner/push.py`**: Web Push with VAPID (PyJWT + cryptography, both already
  pinned), sending, and pruning expired subscriptions. Plus `python -m examrunner remind` in
  `__main__.py` [MODIFY], run by cron or a timer: for accounts whose local `reminder_time` has
  passed and whose day is not complete.
- **[MODIFY] `server/examrunner/runner.py`**:
  - `next_question(..., lesson=None)` and `_pending(..., exam=None)`
  - record `shown_pole` in `answer.meta` for `fills` items (closes the open point at
    `docs/modules/pas-scorer.md:297`)
  - an identical repeat of a recorded answer returns 200 (idempotent), for offline queues
- **[MODIFY] `server/examrunner/pipeline.py`**:
  - `birth(..., sources=None)` passed to Jyotish ingest
  - a `role` argument (`take` | `provisional`) for completion runs
  - the PAS supplement reads `shown_pole` when present
- **[MODIFY] `server/examrunner/app.py`**:
  - new routes (below)
  - `put_birth` writes `birth_history` and `version`
  - sliding renewal in `authenticate`: extend `expires_at` by `session_days` when less than half
    remains, at most once a day
  - `.webmanifest` added to `TYPES`
  - the `as_of` default comes from the account's local date for insights, write-up and scene
- **[MODIFY] `server/examrunner/config.py`**: `MC_VAPID_PUBLIC`, `MC_VAPID_PRIVATE`,
  `MC_VAPID_SUBJECT`, `MC_DAILY_GOAL` (default 2).

### API (JSON; all signed in; dates are local `YYYY-MM-DD`)

| Route | Request | Response |
|---|---|---|
| `GET /api/me/today?tz=Area/City` | `tz` updates `account.tz` when it differs | `{local_date, tz, streak: {current, longest, today_done}, plan: {goal, lessons: [{lesson_id, exam, exam_title, block_title, items, answered, status}], done}, soul: {emergence_name, moved_since_yesterday}, sky: {babylonian: {ready}, jyotish: {ready, reason?}}, nudge: {id, text, href}?, course: {session_id, exams_done, exams_total}}` |
| `PUT /api/me/settings` | `{tz?, daily_goal?: 1-3, home_place?: {geonameid} \| {lat, lon, name?} \| null, reminder_time?: "HH:MM" \| null}` | the settings |
| `GET /api/me/path` | — | `{course, tracks: {A: [lesson…], B: [lesson…]}, side: [{id: "pas_wechsler"}, {id: "verified_birth_time"}], stages: [{name, at_lesson}]}` |
| `POST /api/me/course` | `{}` (starts a course or a retake course) | `{session_id, lessons}` |
| `POST /api/me/course/end` | `{}` | runs final scoring for the started modules |
| `GET /api/me/lessons/{lesson_id}/next` | — | `{done, question?, remaining}` (the question shape of `runner.present`) |
| `POST /api/me/lessons/{lesson_id}/answers` | `{exam, item, answer \| skip, before_16?}` | `{next, events: [{type: "lesson_done"} \| {type: "exam_complete", exam, modules, provisional} \| {type: "day_complete", streak} \| {type: "follow_ups", items}]}` |
| `GET /api/me/sky/babylonian?date=` | default today | card (§4.1) |
| `GET /api/me/sky/jyotish?date=` | default today | card (§4.2), or 409 `{reason: "birth time and place needed"}` |
| `POST /api/me/birth/time` | `{time, time_source, time_uncertainty_min?, note?, fold?}` | `{birth, version, charts, jyotish, babylonian, changes: {jyotish: [{field, before, after, shift_days?}], babylonian: [...]}}` |
| `GET /api/me/birth/history` | — | `{versions: [{version, time, time_source, created_at, superseded_at}]}` |
| `POST /api/me/push` / `DELETE /api/me/push` | `{channel: "webpush", endpoint, keys: {p256dh, auth}}` | `{ok}`; `GET /api/push/key` returns the VAPID public key |
| `GET /api/me/reminder.ics` | — | `text/calendar`: a daily VEVENT at `reminder_time` with a VALARM and a link to the app |

The old `/api/exam-sessions*` routes stay. A course is an `exam_session` with `kind = course`, so
the export (`app.py:475-490`) includes it unchanged.

### UI

- **[MODIFY] `ui/prototype/live.html`, `js/live.js`**: screens `today` (becomes the landing after
  sign-in), `path`, `lesson` (reuses `showQuestion`), `sky-babylonian`, `sky-jyotish`,
  `birth-verified`, and settings.
- **[NEW] `ui/prototype/manifest.webmanifest`, `ui/prototype/sw.js`, icons**: install, offline app
  shell, a cached copy of today's plan and cards, and a push handler.

### Docs and tests

- **[NEW] `docs/modules/daily.md`**
- **[MODIFY]** `docs/modules/server.md`, `docs/modules/exams.md`, `docs/modules/jyotish.md`,
  `docs/modules/babylonian.md`
- **[NEW]** `server/tests/test_course.py`, `test_daily.py`, `test_sky.py`, `test_birth_time.py`;
  `modules/jyotish/tests/test_daily.py`; `modules/babylonian/tests/test_daily.py`
- **[MODIFY]** `.github/workflows/ci.yml`: no new step; these tests sit in the existing suites

---

## 7. Phasing (smallest shippable first)

1. **Today and the daily sky, with no exam changes.**
   - `account.tz` and the local-date `as_of`
   - sliding session renewal
   - `jyotish/daily.periods_at` and the `asof.py` fix
   - `babylonian/daily.sky_of_day`
   - `sky.py` with its caches
   - `GET /api/me/today` (plan section empty)
   - the two sky routes
   - a Today screen that resumes the open session the UI already tracks
   This alone gives a reason to return each day and fixes the stale Pratyantardasha.
2. **Verified birth time.** The birth columns, `birth_history`, `POST /api/me/birth/time`, the diff,
   and `sources` passed to ingest. Small and isolated.
3. **Course, lessons, daily plan, streak.** `lessons.json` with validation, `course.py`, `daily.py`,
   and the lesson routes. Instruments score at completion as **final takes only** (no provisional
   role yet), and the path screen is shown without stage markers.
4. **Provisional values and clarity-driven progression.** The `provisional` role in export, the
   gain ordering, stage markers on the path, retake courses, and `shown_pole`.
5. **Return hooks.** The PWA manifest and service worker, `reminder.ics`, then Web Push and the
   `remind` command.
6. **Extensions needing owner rulings.**
   - grahas today with counts from the Moon and lagna, tithi and the Moon's nakshatra (D5)
   - a sourced EAE day-omen file (D6)
   - the journal as a daily writing unit: `modules/intake` exists, journal coverage is
     `1 − exp(−words / scale)` (`fidelity.py:88-92`), and it is not yet wired into the server

**Designed now so that a mobile app is cheap later:**

- Every state lives on the server and every screen is one API call (`/today`, `/path`, cards).
- Bearer tokens and the native `id-token` sign-in already exist.
- Push subscriptions carry a `channel`, so APNs and FCM rows can be added.
- Answers become idempotent, for offline queues.
- Local date logic takes `tz` from the client.
- The service worker's cache contract (today's plan and cards) is the same one a native app would
  keep.

---

## 8. Decisions for the owner

Each item gives the recommendation first.

1. **D1. Daily goal.** Recommended: two lessons a day (about 12–20 items, about 5 minutes); the user
   can choose 1–3. Alternative: a fixed item count.
2. **D2. One course session holding every instrument.** Recommended: yes. It keeps ask-once and the
   84 cross-instrument consistency comparisons. Alternative: a session per instrument, which loses
   both.
3. **D3. Provisional profile values from partly answered instruments.** Recommended: yes, at
   subscale level, through a `provisional` store role that never counts as a take. **Exception:
   PASQ** stays unscored until complete, because its poles drive the wording of `pasqb` and
   `pasqbs`. Alternative: score only complete instruments (phase 3 behaviour).
4. **D4. Never interleave blocks inside a lesson.** Recommended: yes (§2). Alternative: mix single
   items across instruments, as Duolingo mixes exercise types. That raises scale-switching and
   context effects.
5. **D5. Jyotish daily content beyond the tradition of record.** Recommended: show today's grahas
   with sign and nakshatra, their counts from the natal Moon and lagna, tithi and paksha, and the
   Moon's nakshatra. These are facts, and the tithi basis is already cited. Add no gochara
   interpretation until a sourced table (e.g. Phaladeepika ch. 26) is ruled into the tradition of
   record. Yoga, karana, vara and tara bala wait for the same ruling.
6. **D6. Babylonian omens on the daily card.** Recommended: do not show the nativity omens for
   today; they are birth omens. Optionally, commission a sourced data file of verified EAE day
   omens, starting from the `[V]` lines in `alexander.md` §4, with their land and king framing kept
   verbatim. Alternative: show the nativity lines framed as "a child born today".
7. **D7. Where the daily Babylonian sky is read.** Recommended: the home place if set, else the
   birth place, else Babylon (date level).
8. **D8. Precision and source counting for a certificate time.** Recommended: a default
   uncertainty of 5 minutes for `birth_certificate` and `hospital_record`, editable;
   `birth_time_sources = 2` when an earlier time from a different source agrees within the larger
   uncertainty.
9. **D9. Upload of the certificate.** Recommended: no; the time is self-attested and marked
   `time_source` / `time_attested_at`.
10. **D10. Streak mechanics.** Recommended:
    - a day counts when its planned lessons are done
    - opening the daily sky counts only when no lesson is available
    - one automatic grace day per seven, with no currency and nothing to buy
    Alternatives: no grace day; or streak freezes earned by extra lessons.
11. **D11. Guest accounts and daily return.** Recommended: sliding token renewal for everyone, and
    "keep this account": linking a Google or Apple identity to a guest account (the `identity`
    table already allows several providers per account). Without this, a daily guest loses the
    account on day 31.
12. **D12. Reminder channels.** Recommended: the `.ics` daily reminder and PWA install first (no
    server push, works everywhere), then Web Push. Email is optional, for accounts that have one.
13. **D13. Retake cadence.** Recommended: unlock retake courses per module at the fidelity table's
    `min_interval_days` (qcae 14, raadsr / soir / anima_animus 30, pas 180).
14. **D14. An open course that runs long.** Recommended: no expiry; consistency already records the
    interval of every comparison and flags anything over 90 days.
15. **D15. RAADS-R cover name, address and phone in the daily path.** This joins the open TODO
    (`docs/modules/raadsr-scorer.md` 2.2). Recommended: keep the lesson as defined, and settle the
    TODO item first.
16. **D16. Wechsler entry.** Recommended: a side node outside the daily path ("If you have a
    Wechsler report"), entered in one sitting.
