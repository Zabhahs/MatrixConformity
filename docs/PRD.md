# MatrixConformity: product requirements

A product requirements document extracted from the owner's vision (`docs/VISION.md`, twenty
statements, all dated 2026-12-12). The vision is the authority. Every requirement below traces to
the owner's words or to a project document, and every status was taken from the code, the tests and
`task.md` as they stood on 2026-12-12 (branch `claude/inspiring-babbage-4cqxng`, commit `9aea7ce`);
work not yet committed is named as such in section 7.

Contents: [1. The product](#1-the-product) · [2. Why it exists](#2-why-it-exists-and-who-it-is-for) ·
[3. Principles](#3-the-owners-principles) · [4. The experience](#4-the-experience) ·
[5. How it works](#5-how-it-works) · [6. Requirements](#6-requirements) ·
[7. In progress](#7-what-is-being-worked-on-now) · [8. Open decisions](#8-open-decisions) ·
[9. Glossary](#9-glossary) · [10. Traceability](#10-traceability-every-vision-statement)

---

## 1. The product

MatrixConformity is an astrology and personality app that draws a person's "soul". A person enters
their birth data and answers psychological questionnaires, most of them published instruments. The
app computes their Vedic (Jyotish) and Babylonian birth charts, scores every questionnaire into its
own dimension, and keeps each result as a dated record in one profile. The system's data
architecture is the Kabbalistic Tree of Life: each questionnaire or engine sits at one sphere
(sefira), and values descend the tree's paths to the bottom sphere, where the outputs are made.
Those outputs are a living 3-D figure in a low-poly PS1 / Valheim style, which grows clearer as more
is known; insights and a written reading, in words with no scores shown; and a JSON export that does
carry the scores. The direction is a daily practice: a person logs in each day, gets a horoscope,
answers seven questions dealt as tarot cards, and watches the soul, a garden and a companion
character, the Homunculus, respond. The measurement, the profile, the tree, the outputs and the
mobile-ready test are built and tested, with three limits: three of the eleven question sets are
still draft wordings (section 5.2); the two chart engines are tested on recorded output, not yet
against the real ephemeris drivers; and the phone layout has been checked in a headless browser,
not yet on a real phone. The daily loop is planned and awaits the owner's approval.

## 2. Why it exists and who it is for

The README states the purpose in one line: "a dimensional personality system to delineate
skyburning matrix conformists. in other words, multiple effective measurements of personal
dimensionality that displays a visual shape, rhythm, and write-up based on the inputs. these systems
have worked for me: now they work for you." The phrase "skyburning matrix conformists" is the
owner's own; the README's "in other words" is its only gloss.

The vision gives the product goal and the reason:

- The goal: "The goal is to have an astrology app where daily engagement builds the "soul" render,
  and you can pay tiers to access deeper levels of analysis, a personalized "chatbot" through the
  FMAB-inspired "dwarf in the flask" character who can be interacted with." (statement 2)
- The reason: "Reasoning is I dislike traditional UI's and believe in user engagement, providing
  positive reinforcement and grounded advice, and I want to make it a truly unique and helpful
  experience." (statement 2)

Who it is for, as the vision says it: the user who logs in daily (statements 1 and 2), and the owner,
who wants to "take the entire test in one sitting & review the results against my last 15
months of intense journaling and introspection" (statement 9) and who asked for internal tools and
documents "for my consumption" (statement 14).

The owner explains the name through the plan for the instruments: "all three we will resolve by developing
them into our own "matrix " - hence "matrix conformity" - based on my own psychometric tuning - mark
that as an open item late-stage" (statement 10).

## 3. The owner's principles

Each principle is the owner's own words, quoted exactly from `docs/VISION.md` (line breaks joined),
with its statement number. Where a quote needs it, one line of context follows.

**The product**

1. The goal, quoted in full in section 2 (2).
2. "I dislike traditional UI's and believe in user engagement, providing positive reinforcement and
   grounded advice" (2)
3. "The valheim-PS1 styling should be maintained." (2)
4. "build first, billing is far away and i want to see a POC webapp hosted on vercel exactly as i
   like it before we ship to iOS and android." (3)
5. "I do believe in the garden of the mind and I want it to be visualized for the user, never
   overwhelming, but visible that each day is slowly raising a cultivation score" (4)

**The person answering**

6. "ensure that each entry is saved as the user goes so on dc progress is not lost." (1)
7. "I dont condone asking the user to fill out the entire thing all at once." (3)
8. "if they answer conflicting, they may still be prompted to explain the difference and why." (3)
9. "demographic info should be filled once" (11)
10. "it should be implied and not disclosed to them that we are providing that service, just
    structure the "journaling and reflection" screens as such." (6)

**The measurement**

11. "hands of 7 - the idea here is to subdivide subscales along the lines of "what ideas can we
    reasonably group together to extract insight?" and then do that to subscales to create
    granularity." (3)
12. "i wanted the AACS new module q's to not be redundant with extant BPD testing  modules / q's -
    thats is all" (12)
13. "AACS is direct. they expose different surfaces" (13)
14. "the axes are things that matter to people, not to you." (15)
15. "these axes need to be polar scales; you again have grouped types of questions." (18)

**The data architecture**

16. "should be no values outside." (15), on tested data outside the registry; and "Use those values
    to inform the engine." (15)
17. "those values need to go with the correct module to comply with the sefira" (16)
18. "l agree with your three recommendations on tiferet." (17): Borderline's own readings come from
    its own answers only, and its coordinate, the one mixing point, reads only what descends to
    Tiferet.
19. "we should maintain the original essence except where it necessitates contact with other data
    for transformations upon the descent. Adam Kadmon emanates to man and there will be corruption
    in the world, but we do not need to enable excessive corruption" (19)
20. "ensure compliance with that style of kabbalah and sefirot" (20)
21. "ensure operations generally optimize to sufi/shia numerology eg 12 13 313 786 ; make a register
    of these and their meanings so we can apply meaningful numerological optimizations down the
    line." (20)

**The way of working**

22. "Put this all on file as I wrote it so we can have a source of truth" (2)
23. "I need to fully understand the dimensionality." (14)
24. "yes do this but make sure the old build is recoverable on other branch for testing" (20)
25. "document all version changes." (20)

## 4. The experience

### 4.1 As built today

The live edition runs in a GitHub Codespace, or on a computer with `./server/run.sh`
(`docs/LIVE.md`). The screens use the Frutiger Aero design system (glossy glass, sky and water);
the soul keeps the valheim-PS1 style, set into the glass like a porthole (`docs/ui/frutiger-aero.md`).
Its screens, in order:

1. **Sign in.** Continue as a guest (a fresh private account), sign in with owner access, or, where
   the server is configured for them, continue with Google or Apple.
2. **About you.** Birth date and local clock time, with how exact the time is (documented, ± 5, 15
   or 30 minutes, ± 2 hours) or "I don't know the time"; the birth place, picked from a local
   database of about 172,000 places, which supplies the time zone. Then sex at birth and "What sex
   or gender do you identify with?", asked once. Saving computes the Jyotish chart and the
   Babylonian reading.
3. **Exams.** The person ticks one or more of the 11 exams (465 questions in all) and starts. Questions that several exams share are asked once.
4. **The test.** One question at a time, with Back and Next. Every answer is saved as it is given,
   through a queue on the device that retries; answering offline, closing the tab or an expired
   sign-in loses nothing, and the test reopens where it was. On a phone the app shows a bottom tab
   bar, never scrolls sideways at 320 px, and gives 44 px tap targets.
5. **Finish.** The session is scored into the profile. Where answers point different ways, the next
   page shows both questions and both answers with a box to explain how they fit together
   (optional; both answers are kept).
6. **Insights.** Things to act on, ranked, in words. No score appears.
7. **Write-up.** The full written reading, per module and for the whole profile, downloadable as
   Markdown or HTML. It compares with the last take.
8. **Soul.** The profile as a living figure in the PS1 / Valheim style, under the sky of the
   person's chart at the real hour, inside the dome of their chart sphere.
9. **Profile & export.** Which parts of the profile hold something, and since when; a JSON export of
   everything, with every score.

### 4.2 As intended

The owner's loop, in the owner's words: "login, get a daily horoscope based on astrological data+ your
personality data to date (cross referenced for relevant synchronicities), answer 7 questions
presented as "tarot cards" where you can swipe left or right to begin building clarity resolution
... and you can pull extra hands of 7 cards as you wish, up 2 extra hands a day. After that, youll
see the soul render, with clickable anima/animus to access that information, with the UI available
to guide you to your insights or to converse with the Homunculus, the dwarf in the flask. If you tap
the soul it should rise a bit and stretch its arms out as an alchemical circle glows into place
around it, and the tree of life spheres take prominence - you can click them and see what has been
revealed at each sefirot." (statement 2)

Where each part sits in the third plan of `implementation_plan.md` (phases 3 to 19 and 13b, awaiting
the owner's approval as a set; the requirements are in section 6):

| Part | Plan phases |
|---|---|
| Today, the landing screen: the day's sky and running periods, and the horoscope | 4, 10 |
| The hand of seven cards, from thematic groups | 6 to 8 |
| The soul changing after every hand | 9 |
| The soul's rise, the spheres and the clickable anima / animus | 11a, 11b |
| The garden of the mind | 12 |
| The journal, reflection, and prompts after each hand | 13, 13b, 14 |
| The Homunculus as guide, then in conversation | 15, 16 |
| Install and reminders | 17 |
| The wish, the comet, the wishing-well and the shrine | 19 |
| Paid tiers | after the proof of concept |
| The seven chakras mirroring the tree view | a to-do (`TODO.md` §7) |

## 5. How it works

### 5.1 The Tree of Life as the data architecture

Every module sits at one station of the Tree of Life in the form taught by Isaac Luria (the Ari),
ratified by the first tree council (`docs/audit/council/resolution.md`; `modules/structure/tree.json`).
The second council (`docs/audit/tree-council-2/resolution.md`) ruled the station table, the Hebrew
letters that name the paths, and the four worlds of Kabbalah as the four stages of the pipeline:
input (Atzilut), scoring (Beriah), composition (Yetzirah) and output (Assiah). Each module writes
only its own namespace, the part of the profile whose keys start with its name (`pas.*`, `qcae.*`;
`subject.*` is the person's givens). Values move down the tree's paths only, forward, and each fact
is computed in one place (`docs/audit/data-chain/review.md`). `modules/structure/audit.py` checks
the wiring in CI. Two steps carry values down (section 5.4): the **relay** at Tiferet forwards what
comes from above, unchanged; the **gather** at Yesod collects everything for the outputs.

| Sefira | What sits there | Takes in | Passes down |
|---|---|---|---|
| **Keter** (crown) | "About you": the person's givens | Birth date, time, place; sex at birth; gender identity | `subject.*`, written once |
| **Chokhmah** | Jyotish engine | `subject.birth.*` | `jyotish.*`: the Vedic chart and its time periods |
| **Binah** | PAS (Personality Assessment System) | Wechsler subtest scores, PASQ and PASQB answers | `pas.*`: three dimensions (E-I, R-F, A-U) at three levels |
| **Da'at** | Consistency check; fidelity | Every answer from every exam; the profile | `consistency.*` (divergences and prompts); `clarity.*` (fidelity per module and in total) |
| **The letters** | The symbol lexicon (its station is "the letters", not a sefira) | The profile; the lexicon | `symbol.active` |
| **Chesed** | QCAE (empathy) | 31 answers | `qcae.*`: perspective taking, online simulation, emotion contagion, proximal and peripheral responsivity |
| **Gevurah** | RAADS-R (autistic traits) | 80 answers, each now and before 16 | `raadsr.*`: four subscales and the total |
| **Tiferet** | Borderline instrument with PAI-BOR; the relay | Its own answers; the PAS, QCAE, RAADS-R and Jyotish signals that descend to it | `borderline.*` from its own answers; the borderline coordinate, the one mixing point |
| **Netzach** | SOI-R (sociosexuality) | 9 answers; `subject.*` for the norm row | `soir.*`: behaviour, attitude, desire, global, and the norm position |
| **Hod** | Babylonian engine; chat and journal intake | `subject.birth.*`; chat exports, journal entries, blog posts | `babylonian.*`: the ancient Babylonian birth reading; `journal.*` writing statistics, `intake.*` manifest |
| **Yesod** | Anima / Animus and AACS; the gather | Their answers; everything descending | `anima_animus.*`, `aacs.continuum`; the gathered set to Malkhut |
| **Malkhut** (kingdom) | The outputs | Only the Yesod gather | The soul scene, the insights, the write-up |

### 5.2 The instruments

Eleven exam definitions hold 465 questions (`python -m exams list`).

The status column is the exam definitions' own: an **adopted** item is from a published instrument
(or a field the module documents), a **draft** item was written for this project and has no
validation evidence, and **mixed** means the exam holds both (`docs/modules/exams.md`).

| Exam | Questions | Status in the definitions |
|---|---:|---|
| Anima / Animus: routing form, TMF polarity, stage blocks | 50 | mixed |
| Borderline and PAS draft blocks | 73 | draft |
| PAI-BOR (Borderline Features Scale) | 24 | adopted |
| AACS (Anima-Animus Continuum Scale), self-rated | 6 | adopted |
| PAS: Wechsler subtest scores (entry form) | 11 | adopted |
| PASQ, Primitive level | 70 | adopted |
| PASQB, Basic level | 75 | adopted |
| QCAE | 31 | adopted |
| RAADS-R | 92 | adopted |
| SOI-R | 9 | adopted |
| Jungian type modes | 24 | draft |

Each instrument is an independent engine with its own scorer and output, and keeps its own
dimension in the profile: nothing is merged into one flat score (`docs/OBJECTIVE.md` §1). Each has a
module document in `docs/modules/`.

### 5.3 The registry

The Universal Profile keeps every result as an immutable, dated observation: retakes append and
never overwrite (`docs/OBJECTIVE.md` §3; `modules/profile/`). The registry
(`modules/profile/uprofile/registry/axes.json`) holds 360 axes, each with its type, range, meaning
and station. Since statement 15, every reading a scorer or engine keeps is a registered key in its
home module's namespace. The raw answers are not yet registered; that is next (section 7). The
store runs on SQLite and has PostgreSQL definitions.

### 5.4 The descent

`modules/descent` implements the descent, in this order (`modules/descent/gather.py`): a snapshot of
the profile as of a date; the letters, which bind the active symbols; Da'at, run once, which
computes fidelity (how clear each module's reading is, from coverage, retakes, consistency and
confidence) and opens or closes each module's gate (open when the module has data); the Tiferet
relay; and the Yesod gather. The relay forwards, intact, down the path Resh, the namespaces of Keter,
Chokhmah, Binah, Da'at, Chesed, Gevurah and Tiferet itself. Netzach comes down Tzadi and Hod down Qof. The gather collects
all of it with the anima / animus readings and the active symbols, drops modules whose gate is
closed, records each key's route, and passes the set down Tav as Malkhut's only inlet. The scene,
the insights and the write-up all read the same gather.

### 5.5 The insights and the write-up

The insights engine (`modules/insights/`) holds 190 rules in five groups (now, pattern, relationship,
timing, next step). Each fired insight carries its inputs, routes, strength and Da'at's fidelity,
and is ranked by them. The write-up engine (`modules/writeup/`) writes a narrative per module and for
the whole profile, in JSON, Markdown and HTML. Neither shows a score on screen; dates, periods and
dasha lords are exact; a threshold is named only where crossing it matters. A marked self-harm item
is raised in the analysis, with no card.

### 5.6 The soul visual

The resolver (`modules/visualizer/resolver/`) turns the gathered profile into a `scene.json` by
applying maps in a fixed order: clarity, sky, metal, form, motion, familiar, clarity compose, style.
Every visual parameter records the values that produced it. The WebGL renderer
(`modules/visualizer/renderer/`, plain WebGL2, no libraries) draws it in the PS1 / Valheim style: the
figure emerges through six clarity stages, from **membrane** (a blob with someone inside pushing to
get out) through struggle, melt, shake-off and figure to **manifest**. Beside the soul stands the
familiar, the anima or animus as a creature. Overhead is the sky of the person's chart at the real
hour of day, and the person's chart sphere, computed with AstroFAIT (Astrolog 7.80 with the Swiss
Ephemeris, kept in `modules/astrofait/`), drawn as the dome of the firmament.

### 5.7 The internal explorer and the polar axes

For the owner's own use (statements 14 and 18), `docs/design/polar-axes.md` designs **21 two-pole
lines**, each between two opposite ways of being that a person would say about themself ("happy on
my own ↔ wants people around me"). Each line is built from the questions whose wording speaks to it,
from whichever questionnaire. A position is the average pull of those answers, from −1 to +1, with
no subscale or total in between. The lines fall into seven groups of three at right angles, so each
group is an ordinary 3-axis scatterplot; a "sphere view" places a person by all 21 at once. The
explorer adds hue, size, shape, opacity, trails over time, click-through to every answer behind a
line, filters and sorting by birth date and any About-you field, and one or many people. A weekly
print of the sphere view is designed as the star map of the app's sky. The polar lines are being
built; the explorer has only sample data so far (section 7).

## 6. Requirements

How to read the status column:

- **Built and tested**: in the code, with the test named. All suites named here passed on
  2026-12-12 in this repository: 1,039 tests ran; 14 were skipped because something they need is
  not installed here (a PostgreSQL server, a local Astrolog build or the real ephemeris drivers).
- **Built, not checked on** (or against) a named thing.
- **Partly built**: the part built is named with its test; the rest is named with its status.
- **Designed**: in a design document, not built.
- **Planned**: in a plan section, not built. Phases 3 to 19 and 13b of the third plan in
  `implementation_plan.md` await the owner's approval as a set; the decision each phase also
  depends on is named.
- **Awaiting the owner**: blocked on a named decision.
- **In progress**: being worked on now (section 7).
- **Delivered**: a document, file or branch the owner asked for, in the repository.
- **Not started**: asked for in statement 20, with no file or plan section yet.

Test paths: server tests are in `server/tests/`; module tests in `modules/<module>/tests/`.

### 6.1 Intake (About you)

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-INTAKE-1 | A person signs in as a guest, with owner access, or with Google or Apple. | `TODO.md` §2; `docs/LIVE.md` §1 | Built and tested for guest and owner: `test_e2e.py` (`test_guest_and_owner`). Google and Apple built, not checked against the real providers: `test_oidc.py` (`test_code_flow_over_http`) uses a fake provider |
| PRD-INTAKE-2 | Birth date, local clock time with its exactness, and a place from a local place database give the time zone and the UTC instant. | 1; `docs/OBJECTIVE.md` §2.2 | Built and tested: `test_data_chain.py` (`test_birth_data_one_store_written_first`), `test_babylonian.py` (`test_full_birth_runs_both`) |
| PRD-INTAKE-3 | Changing the birth time or place recalculates the Jyotish chart, or clears it when it can no longer be computed. | 1 | Built and tested: `test_review_fixes.py` (`test_cleared_time_and_changed_place`), `test_babylonian.py` (`test_full_birth_after_date_only_complements`) |
| PRD-INTAKE-4 | The app asks how the birth time is known (for example a birth certificate), keeps each submission's history, and shows what changed in the chart. | 1; decision P8 (approved) | Planned: plan phase 5 |
| PRD-INTAKE-5 | Sex at birth, then "What sex or gender do you identify with?", are asked once and never again by any instrument. | 11 | Built and tested: `test_demographics.py` (`test_asked_once`, `test_one_store_so_me_and_runner_agree`) |

### 6.2 The test

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-TEST-1 | The test has Back and Forward, and an earlier answer can be changed while the session is open. | 1 | Built and tested: `test_exam_flow.py` (`test_change_earlier_answer`); `test_exam_flow_browser.py` (check `back_next`, headless Chromium) |
| PRD-TEST-2 | Every answer is saved as it is given, so going offline, closing the tab or an expired sign-in loses nothing and the test resumes where it was. | 1 | Built and tested: `test_exam_flow.py` (`test_replay_same_op_id`, `test_expired_token_then_resume`); `test_exam_flow_browser.py` (checks `offline`, `killed_tab`, `auth_expiry`) |
| PRD-TEST-3 | A question that several exams share is asked once. | `docs/audit/overlap-council/resolution.md` | Built and tested: consistency `test_plan.py` (`test_ask_once_removes_derived_item`) |
| PRD-TEST-4 | Where answers conflict, the person is prompted, with both questions and both answers, to explain the difference and why; explaining is optional. | 3 | Built and tested (at the end of a session): `test_pipeline.py` (`test_divergence_follow_up_and_explanation`); consistency `test_check.py` (`test_prompt_shows_both_items_and_answers`) |
| PRD-TEST-5 | The answer store runs on SQLite and on PostgreSQL. | Plan §3 (the backend stays open); 2 ("supabase?") | Built and tested on both (2026-12-13): on a local PostgreSQL 16.15 server (`tools/local_pg.sh`), `EndToEndPostgres.test_flow`, `test_pg_hosting.py` (dropped connections, `sslmode=require`, no server-side prepared statements) and the profile store's PostgreSQL tests pass, and the whole server and profile suites pass with every test's stores on PostgreSQL (`UPROFILE_TEST_PG_ALL=1`) and on SQLite. Not run against Supabase itself |
| PRD-TEST-6 | The owner can take the entire battery in one sitting and see the results. | 9 | Built and tested: `test_pipeline.py` (`test_all_exams_scored`) |

### 6.3 Mobile and accessibility

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-MOBILE-1 | The UI conforms to phone use: a bottom tab bar under 600 px, no sideways scrolling at 320 px, 44 px tap targets, layouts for landscape and the soft keyboard. | 1 | Built, not checked on a real phone: `test_exam_flow_browser.py` (checks `phone_layout`, `landscape`, `soft_keyboard`) in headless Chromium |
| PRD-MOBILE-2 | Screens are accessible across devices: keyboard use, reduced motion, named controls and focus. | 1 | Built, not checked with a real screen reader: `test_exam_flow_browser.py` (checks `keyboard`, `reduced_motion`) |
| PRD-MOBILE-3 | The soul renderer pauses when off-screen, shows a still under reduced motion and recovers from a lost graphics context when the browser restores it (Redraw); the armillary page works by touch. | 1; plan phase 2b | Built, not checked on a real phone: checked by hand with `modules/visualizer/renderer/headless_check.cjs`; not a CI step. A context the browser never restores is not handled yet (`docs/design/open-points.md` §6) |
| PRD-MOBILE-4 | The web app can be installed, with one opt-in daily reminder. | 1 ("log in to the app daily"); decision P11 (approved) | Planned: plan phase 17; decision L13 |
| PRD-MOBILE-5 | iOS and Android versions follow the proof of concept. | 1, 3 | Awaiting the owner: decision B3 (plan §4) |

### 6.4 Hosting

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-HOST-1 | A proof-of-concept web app is hosted on Vercel, exactly as the owner likes it, before any phone port. | 3 | Built, not deployed (2026-12-13): `vercel.json` (the static site from `tools/build_site.sh`, `/api/*` forwarded to `MC_API_ORIGIN`), the container (`server/Dockerfile`, `PORT`, PostgreSQL) and the owner's guide `docs/DEPLOY.md`. Checked locally: the image built and run on a local PostgreSQL over TLS, and a headless browser through a stand-in for Vercel (`test_vercel_layout.py`: guest sign-in, birth data, one exam, insights, write-up, soul, export). Nothing is on Vercel yet; the host is the owner's choice (decision B1; Google Cloud Run recommended in `docs/DEPLOY.md`) |
| PRD-HOST-2 | The hosted server computes the Jyotish chart and the Babylonian sky (the container builds both ephemeris drivers). | Plan phase 3; `TODO.md` §6 | Built and checked in a local image build (2026-12-13): `server/Dockerfile` compiles both drivers and the headless Astrolog, smoke-runs each on the real ephemeris, and the running image computed a Jyotish chart, a Babylonian reading and the chart sphere. Not run on a host yet |
| PRD-HOST-3 | The backend, the web view and the mobile ports are decided later, and nothing is built that only one host can serve. | 2; `docs/VISION.md` preface; plan §3 | Awaiting the owner: decisions B1 to B4 |

### 6.5 The daily loop

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-LOOP-1 | The user logs in daily and progresses Duolingo-style, a few questions a day. | 1 | Planned: plan phases 4 and 7 |
| PRD-LOOP-2 | No user is asked to fill out a whole questionnaire at once; the whole-battery runner stays reachable to the owner only. | 3 | Planned: plan phase 8; decision A1 |
| PRD-LOOP-3 | The day is one hand of 7 cards, with up to 2 extra hands. | 2 | Planned: plan phase 7 |
| PRD-LOOP-4 | Hands are made by subdividing subscales into groups of ideas that together yield an insight. | 3 | Planned: plan phase 6; decisions L1 and A2 |
| PRD-LOOP-5 | Questions are presented as tarot cards swiped left or right. | 2 | Planned: plan phase 8; decision L2 |
| PRD-LOOP-6 | Daily engagement builds the soul render: the soul changes after every hand. | 2 | Planned: plan phase 9; decision L4 |
| PRD-LOOP-7 | After each hand, newly conflicting answers become optional prompts to explain. | 3 | Planned: plan phase 14 |
| PRD-LOOP-8 | Each day opens with a horoscope built from the sky and the personality data to date, cross-referenced for synchronicities. | 2 | Planned: plan phase 10; decision L6 |

### 6.6 The sky

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-SKY-1 | The Jyotish engine computes the sidereal chart, the Vimshottari dasha periods to three levels, and Sade Sati and Dhaiya. | 1; `docs/OBJECTIVE.md` §2.2 | Built, not checked against the real ephemeris driver: jyotish `test_jyotish.py` (`test_documented_example`) passes on the recorded stub driver; `RealDriver.test_fixtures_match_the_build` is skipped because the driver is not built here, and the Docker image does not build it (`TODO.md` §6) |
| PRD-SKY-2 | A Babylonian reading runs on every birth, from date only, date and place, or full data, and complements Jyotish rather than replacing it. | 1; `TODO.md` §6 (owner, 2026-12-10, D7) | Built, not checked against the real ephemeris driver: `test_babylonian.py` (`test_date_only`, `test_full_birth_runs_both`) and babylonian `test_babylonian.py` pass on the recorded stub driver; the three `RealDriver` tests (including `test_charts_match_the_stub` and `test_visibility_beyond_60_degrees`) are skipped because the driver is not built here, and the Docker image does not build it (`TODO.md` §6) |
| PRD-SKY-3 | The person can consult the day's Babylonian sky and Jyotish running periods each day. | 1; decisions P4, P5 (approved) | Planned: plan phase 4 |
| PRD-SKY-4 | Once the soul reaches better clarity, tapping it reveals an insight about the day and week from the Babylonian and Jyotish charts. | 6 | Planned: plan phases 10 and 11b (ruling R9) |

### 6.7 The soul and the tree view

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-SOUL-1 | The profile is drawn as a living figure that emerges through six clarity stages as fidelity grows. | 2; `docs/OBJECTIVE.md` §4 | Built and tested: resolver `test_resolver.py` (`test_six_stages`); the renderer is checked by hand |
| PRD-SOUL-2 | The valheim-PS1 styling is maintained. | 2 | Built, not checked by an automated test: the renderer and shaders are checked by hand with `headless_check.cjs` |
| PRD-SOUL-3 | The soul stands under the sky of the person's chart at the real hour, inside their chart sphere drawn as a dome. | `task.md` (real-time sky and armillary) | Built and tested: `test_scene.py` (`test_sphere_and_observer_in_the_scene`); resolver `test_resolver.py` (`test_observer_from_subject_birth`) |
| PRD-SOUL-4 | Every visual parameter links back to the values that produced it. | `docs/OBJECTIVE.md` §4 | Built and tested: resolver `test_resolver.py` (`test_explain_routes`) |
| PRD-SOUL-5 | The anima / animus can be clicked to open that reading. | 2 | Planned: plan phase 11b; decision S3 |
| PRD-SOUL-6 | Tapping the soul makes it rise and stretch its arms out as an alchemical circle glows around it; the Tree of Life spheres come forward and each shows what has been revealed there. | 2 | Planned: plan phases 11a and 11b; decisions S1, S2 |
| PRD-SOUL-7 | The tree view is mirrored with the 7 chakras to explore blockages. | 2 ("mark as todo") | Planned: `TODO.md` §7 (to do only) |

### 6.8 The garden

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-GARDEN-1 | Each day of login adds one plant to the landscape, with specialties on 3-, 5- and 7-day multiples. | 4 | Planned: plan phase 12; decision G1 |
| PRD-GARDEN-2 | A cultivation score on two meters, login streak and total logins, unlocks levels over a year. | 4 | Planned: plan phase 12; decision G1 (the levels are the owner's) |
| PRD-GARDEN-3 | A quote of the day comes from the owner's 1001 maxims. | 4 | Planned: plan phase 12; decision G3; the maxims are the owner's to supply |
| PRD-GARDEN-4 | The garden is never overwhelming, but it visibly shows each day slowly raising the cultivation score. | 4 | Planned: plan phase 12; decision G2 |

### 6.9 Wishes and the shrine

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-SHRINE-1 | A streak bonus lets a person send a wish seen by one random user whose profile suggests they would benefit. | 4 | Planned: plan phase 19; decision G4 |
| PRD-SHRINE-2 | A wish appears in the recipient's sky as a burning comet that, tapped, falls and stays in the wishing-well to be read later. | 5 | Planned: plan phase 19 |
| PRD-SHRINE-3 | At the shrine, a person taps an incense stick, the smoke reveals another player's prayer or dream, and after an "are you sure" on exit it is gone for that reader. | 4 | Planned: plan phase 19 |

### 6.10 Journal and reflection

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-JOURNAL-1 | Journals kept elsewhere can be imported for the analysis engine: Markdown, text, HTML, Day One, JSON, WordPress, RSS and Atom, giving writing statistics. | 2 | Built and tested (from the command line): intake `test_journal.py` (`test_dayone`, `test_journal_stats`) |
| PRD-JOURNAL-2 | The person can journal in the app or import notes through it. | 2 | Planned: plan phase 13; decision J1 |
| PRD-JOURNAL-3 | The analysis reads what the writing says, to give the Homunculus more context. | 2 | Designed: the Hod analyser, `docs/audit/architecture-council/resolution.md` §5 |
| PRD-REFLECT-1 | The journaling and reflection screens are structured as self-administered DBT, CBT, ABA or ACT exercises chosen from the profile, implied and not disclosed. | 6 | Planned: plan phase 13b; decision J-R1 |
| PRD-REFLECT-2 | A completed exercise is another data collection point; the app does not explain the exercise. | 7 | Planned: plan phase 13b; what the Homunculus says if asked is the owner's to script (`docs/design/open-points.md` §4) |

### 6.11 The Homunculus

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-HOMUN-1 | The Homunculus, the dwarf in the flask, guides the person to their insights. | 2 | Planned: plan phase 15; decision H8 |
| PRD-HOMUN-2 | The person can converse with him, and he pushes the user's buttons, based on their replies, to stimulate growth; whether he is a local small language model or makes model calls is open. | 2 | Awaiting the owner: decisions H1, H2 (analysis in `docs/research/product/architecture.md`); conversation planned in plan phase 16 |
| PRD-HOMUN-3 | Journals give him more context to converse with. | 2 | Planned: plan phase 16 |
| PRD-HOMUN-4 | On self-harm the Homunculus may laugh at the user, give them resources and spite them for internalizing; he says the owner's sentence word for word by gender, then ends the conversation with a referral card to support services. | 3 | Planned: plan phase 16 (ruling R6); the further words and the services per country are the owner's to supply |
| PRD-HOMUN-5 | His figure follows the owner's concept: a being of soot in a round glass flask, drawn originally for the project. | 8 | Planned: concept art to be drawn in the owner's direction and brought for approval (decision H8, before plan phase 15) |

### 6.12 Tiers

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-TIERS-1 | Paid tiers open deeper levels of analysis and the personalised chatbot; billing comes after the proof of concept. | 2, 3 | Awaiting the owner: decisions T1 to T7; recorded as later work after the plan's phase 19 |

### 6.13 Instruments

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-INSTR-1 | Every instrument keeps its own dimension in one profile and is never merged into a single score. | `docs/OBJECTIVE.md` §1 | Built and tested: descent `test_descent.py` (`test_every_namespace_arrives_with_its_route`, `test_relay_forwards_intact_and_only_its_namespaces`) |
| PRD-INSTR-2 | PAS scores Wechsler subtests, PASQ and the PASQ supplements into three dimensions at three levels. | `docs/OBJECTIVE.md` §2.1 | Built and tested: pas `test_wechsler.py`, `test_pasq.py`, `test_supplement.py` |
| PRD-INSTR-3 | QCAE keeps cognitive and affective empathy apart. | `docs/OBJECTIVE.md` §2.7 | Built and tested: qcae `test_scoring.py` |
| PRD-INSTR-4 | RAADS-R gives four subscales and a total against the published cut points. | `docs/OBJECTIVE.md` §2.4 | Built and tested: raadsr `test_key.py`, `test_scorer.py` |
| PRD-INSTR-5 | SOI-R norms are read as a position, with no cut-off. | 11 | Built and tested: soir `test_observe.py` (`test_norm_keys_on_the_take`); insights `test_soir_norms.py` |
| PRD-INSTR-6 | Anima / Animus reads stage, polarity and type, with the routing that decides the operative figure. | `docs/OBJECTIVE.md` §2.6 | Built and tested: anima_animus `test_routing.py`, `test_scoring.py` |
| PRD-INSTR-7 | The AACS is a new module whose questions are not redundant with the existing BPD questions. | 10, 12 | Built and tested: aacs `test_non_redundancy.py` (`test_no_wording_repeats_a_bpd_item`, `test_aacs_does_not_feed_the_borderline_composite`) |
| PRD-INSTR-8 | The AACS and the TMF are separate readings, both asked; neither stands in for the other. | 13 | Built and tested: aacs `test_non_redundancy.py` (`test_no_aacs_answer_stands_in_for_another`) |
| PRD-INSTR-9 | The AACS carries an importance weight fair to what it reveals: 0.04. | 14 | Built and tested: resolver `test_resolver.py` (`test_importance_weights_sum_to_one_and_aacs_counts`, `test_aacs_has_a_vessel_in_daat`) |
| PRD-INSTR-10 | The PAI-BOR is taken in the app, from the owner's codebooks, and gives all 24 borderline features. | 10 | Built and tested: borderline `test_scorer.py` (`test_paibor_exam_answers_give_all_24_features`); `test_pipeline.py` (`test_paibor_taken_scored_into_profile`) |
| PRD-INSTR-11 | The published SOI-R norm tables are reproduced in the repository. | 10 | Built and tested: soir `test_norms.py` (`test_nine_point_all_subjects_equal_the_paper`) |
| PRD-INSTR-12 | The source files of the three instruments are kept in the knowledge base. | 11 | Delivered: `knowledgebase/aacs/`, `knowledgebase/pai-bor/`, `knowledgebase/soi-r/` |
| PRD-INSTR-13 | The PASQ and PASQB definitions are looked into and rebuilt. | 11 | Built and tested: commit `655ac47`; exams `test_exams.py` (`test_pasq_basic_variants`) |
| PRD-INSTR-14 | Borderline at Tiferet reads its own answers only; its coordinate is the one mixing point and reads only what descends to Tiferet (PAS, QCAE, RAADS-R, Jyotish), with no copied feed values. | 15, 16, 17 | Built and tested: borderline `test_scorer.py` (`test_rising_modules_do_not_alter_any_reading`, `test_every_feed_switch_recorded_and_no_value_copied`) |
| PRD-INSTR-15 | The AACS, the PAI-BOR and the SOI-R norms are developed into the project's own "matrix" from the owner's psychometric tuning. | 10 | Planned: `TODO.md` §7 (late stage) |

### 6.14 Data architecture

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-DATA-1 | Every result is an immutable dated observation; a retake appends. | `docs/OBJECTIVE.md` §3 | Built and tested: `test_pipeline.py` (`test_retake_is_a_new_take`); profile `test_store.py` |
| PRD-DATA-2 | Modules sit on the stations of the Lurianic tree; values reach the outputs only down its paths, through the Yesod gather. | `docs/audit/council/resolution.md`; `docs/audit/tree-council-2/resolution.md` | Built and tested: structure `test_audit.py` (`test_direct_read_into_malkhut_fails`); writeup `test_writeup.py` (`test_reads_only_through_the_gather`) |
| PRD-DATA-3 | Each fact has one source, and data moves forward only. | `docs/audit/data-chain/review.md` | Built and tested: `test_data_chain.py` |
| PRD-DATA-4 | No tested value sits outside the registry. | 15 | Partly built: every scorer and engine reading is a registered key, tested in profile `test_registry.py` (`test_every_schema_key_registered_with_matching_levels`) and descent `test_descent.py` (`test_engine_readings_are_keys_and_nothing_is_named_extra`). The raw answers still sit in the runner's answer table, outside the registry: in progress with PRD-DATA-7 |
| PRD-DATA-5 | Each value belongs to the module of its sefira. | 16 | Built and tested: borderline `test_scorer.py` (`test_moved_readings_are_not_borderline_keys`); profile `test_registry.py` (`test_every_axis_has_its_modules_station`) |
| PRD-DATA-6 | Values derived inside a module and read by nothing are not stored (first reduction pass). | 19 | Built and tested: descent `test_descent.py` (`test_copied_feed_values_and_moved_keys_are_ignored`); soir `test_observe.py` (`test_the_take_stores_no_gap_restatement`) |
| PRD-DATA-7 | Each sphere keeps only its answers as its essence; sums of answers are worked out where they are read; new values are made only where spheres meet. | 19, 20 | In progress (section 7) |
| PRD-DATA-8 | The build before that reduction stays recoverable on another branch for testing. | 20 | Delivered: branch `claude/pre-reduction-build`, at commit `9aea7ce` |
| PRD-DATA-9 | Where the polar positions are made complies with Lurianic Kabbalah and its sefirot. | 20 | In progress (section 7) |
| PRD-DATA-10 | Fidelity grows with coverage, retakes, consistency and confidence, and is computed once for every output. | `docs/OBJECTIVE.md` §3 | Built and tested: resolver `test_resolver.py` (`test_one_daat_step_for_every_output`); the formula awaits the owner's ratification (`TODO.md` §3) |
| PRD-DATA-11 | The JSON export carries the scores. | `TODO.md` §2 | Built and tested: `test_e2e.py` (`test_flow`) |
| PRD-DATA-12 | The registered values inform the engine. | 15 | Built and tested: insights `test_registry_readings.py` (`test_each_core_deficit_fires_when_it_weighs_most`) |

### 6.15 Outputs

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-OUT-1 | No score is shown to the person on screen; dates and periods are exact. | `TODO.md` §2 | Built and tested: insights `test_disclosure.py` (`test_rendered_text_has_no_score`); writeup `test_writeup.py` (`test_words_not_numbers`) |
| PRD-OUT-2 | The insights engine ranks fired insights by strength and Da'at's fidelity. | `docs/ARCHITECTURE.md`; `docs/modules/insights.md` | Built and tested: `python -m insights check` (190 rules, 0 problems); insights `test_engine.py` |
| PRD-OUT-3 | The write-up gives a narrative per module and for the whole profile, with changes since the last snapshot. | `docs/OBJECTIVE.md` §5 | Built and tested: writeup `test_writeup.py` (`test_sections`, `test_html`) |
| PRD-OUT-4 | A marked self-harm item is raised in the analysis only, with no card. | `TODO.md` §2 | Built and tested: `test_pipeline.py` (`test_self_harm_items_no_card_raised_in_writeup`) |

### 6.16 Axes and the explorer

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-AXES-1 | Every axis is listed in simple, clear English, grouped by what matters to people. | 14, 15, 18 | Delivered for statement 15: `docs/design/axes.md`. Statement 18 found the list grouped by type of question rather than polar; the answer is PRD-AXES-3 (in progress). `axes.md` counts 275 registered keys and predates the registry's growth to 360 |
| PRD-AXES-2 | Each stage of data transformation is documented: its structure, its transformation and its output, especially at Yesod. | 14 | Delivered: `docs/design/dimensionality.md` |
| PRD-AXES-3 | The axes are polar scales, each a two-pole line placed straight from the answers. | 18 | In progress (section 7); designed in `docs/design/polar-axes.md` |
| PRD-AXES-4 | An internal 3-D scatterplot with keys for hue, marker size and marker shape lets the owner click any data, plot trends, sort and filter by birth date or any demographic, and see one or many people. | 14, 18 | In progress (section 7): designed in `docs/design/polar-axes.md` §(d) and the plan "Internal explorer"; `tools/explorer/` holds only sample data so far; the plan section still reads "awaiting the owner's approval" |
| PRD-AXES-5 | A weekly print of the 3-D scatterplot becomes the star map of the app's skybox, once there are enough users. | 14 | Designed: `docs/design/polar-axes.md` §(e); plan "Internal explorer", phase E5 (later) |
| PRD-AXES-6 | The owner learns why there are so many derived keys when at least 250 questions are asked directly. | 18 | Delivered: `docs/design/derived-keys.md` |

### 6.17 Numerology

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-NUM-1 | A register lists the Sufi / Shia numbers (for example 12, 13, 313, 786) and their meanings. | 20 | In progress (section 7) |
| PRD-NUM-2 | Operations generally optimize to those numbers, applied from the register down the line. | 20 | Not started: follows PRD-NUM-1 |

### 6.18 Owner documents

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRD-DOCS-1 | The owner's words are on file as written, as the source of truth. | 2 | Delivered: `docs/VISION.md` |
| PRD-DOCS-2 | The open points and gaps awaiting the owner are gathered in one design document. | 9 | Delivered: `docs/design/open-points.md` |
| PRD-DOCS-3 | All version changes are documented. | 20 | In progress: `CHANGELOG.md` is in the working tree, not yet committed (section 7) |
| PRD-DOCS-4 | Every item the owner did not respond to is packaged in a readable document with the updated workflow. | 20 | Not started |
| PRD-DOCS-5 | A PRD is extracted from the vision for the owner's portfolio. | 20 | Delivered: this document |

## 7. What is being worked on now

All four items below are **in progress**. They follow the owner's twentieth statement.

**The essence reduction** (PRD-DATA-7). Statement 19 asked to reduce derived values except where one
sphere passes to another. In statement 20 the owner answered "yes do this" to the second step
designed in `docs/design/polar-axes.md` §(f): each sphere stores only its answers, and sums of
answers are worked out where they are read. The design registers the answers once, in Keter's input
record, which would also end the last values outside the registry. The build before this change is
kept on the branch `claude/pre-reduction-build`. The audit of derived keys
(`docs/design/derived-keys.md`) is being updated and a new design document,
`docs/design/essence.md`, is being written.

**The polar axes and the explorer** (PRD-AXES-3, PRD-AXES-4, PRD-DATA-9). The 21 lines, their key and
the 3-D view are designed in `docs/design/polar-axes.md`. The polar lines are being built in
`modules/polar/`; `tools/explorer/` so far holds only sample data. The plan section "Internal
explorer" in `implementation_plan.md` still reads "awaiting the owner's approval", while the build
goes ahead under statement 20 ("Continue tasks left open"). A review of which question sits on which
line is recorded in `docs/design/polar-key-review.md`. `modules/polar/`, `tools/explorer/` and the
review are in the working tree, not yet committed. On the three questions put to the owner, the answers were: the lines, "do what is
best given my instructions"; storage, "yes do this"; where the positions are made, "ensure
compliance with that style of kabbalah and sefirot". The design proposes Da'at for the 15 lines that
draw on more than one sphere; a third tree council (`docs/audit/tree-council-3/`) is being written
on that question.

**The number register** (PRD-NUM-1). A register of the numbers named in statement 20 and their
meanings, so that numerological optimizations can be applied later. It is being written:
`docs/symbols/numbers.md`, its machine copy `modules/symbols/numbers.json` and an abjad calculator,
`modules/symbols/abjad.py`, are in the working tree and not yet committed.

**The record of version changes** (PRD-DOCS-3). Statement 20 asks to "document all version
changes." `CHANGELOG.md`, read from git from the first commit to the branch tip, is in the working
tree and not yet committed.

## 8. Open decisions

Each line is a decision that waits on the owner. Recommendations and reasoning are in the source
named.

**The plan and the near term** (`docs/design/open-points.md`; `implementation_plan.md` §4)

- Approval of phases 3 to 19 and 13b of the third plan, as revised.
- A1: whether the full-battery sitting stays in the product, for the owner only.
- A2: whether the thematic groups wait for the owner's own sitting.
- B1: where the proof of concept's Python server runs, and on which database.
- B2: the backend after the proof of concept.
- B3: phones: the installed web app first, then a wrapper.
- B4: streaming for the conversation.

**Loop and cards**

- L1: which ideas are grouped inside each subscale to make a hand.
- L2: how a card takes an answer.
- L3: comparing cards against a plain list before launch.
- L4: rescoring after every hand.
- L5: how hands are packed.
- L6: the horoscope's text: facts with synchronicity rules, or prose from a model.
- L7: whether entering ten Wechsler scores in one form counts as "the whole thing at once".
- L8: the scene's objects as the main navigation.
- L9: Back and Forward inside a hand.
- L10: where the journal moment sits in the day.
- L11: recording time on card, changes and skips.
- L12: retake intervals and the observer invite.
- L13: reminders.

**Soul and tree**

- S1: the five states of a sphere.
- S2: what a sphere opens.
- S3: what the clickable anima / animus is.
- R9 detail: what the day-and-week reading shows on a soul tap.

**Garden, wishes and shrine**

- G1: the level thresholds of the two meters, and which streak levels unlock the wish and the shrine.
- G2: how dense the garden may get.
- G3: the order in which maxims are shown.
- G4: how a wish finds its one recipient, and whether offerings are anonymous.

**Homunculus**

- H1, H2: hosted model calls behind a character service; the model per task.
- H3: his free allowance, shown as the liquid in his flask.
- H4, H5: grounding every challenge in a source; his stance.
- H6: no per-user model weights.
- H7: his memory as a shelf the person can open.
- H8: concept art for his look, and his name.
- What he says if asked about the reflection exercises.

**Journal and reflection**

- J1: import paths.
- J2: where entries are stored.
- J-R1: which reflection exercises go with which profiles, and their texts.

**Tiers** (later work)

- T1 to T7: the council's proposal for tiers and payments.

**Polar axes** (`docs/design/polar-axes.md` §(h))

- Statement 20 answered three questions: the lines, storage, and where positions are made. The
  other choices remain open as written in the design: one-sided statements, DRAW and FACE by
  endorsement, the ideal-self items, weights, one question per line, when a line is placed,
  RAADS-R spacing, the centre, a "made myself over" line, new questions, the sky print, colours and
  defaults, SOI-R global against SEX. Which of them the build in progress settles under "do what is
  best given my instructions" is not yet recorded.

**Internal explorer** (`implementation_plan.md`, "Internal explorer" §3)

- E-D1: where it runs: a static page on the owner's machine, or an operator page on the server.
- E-D2: what a point is by default: one person now, or takes with trails.
- E-D3: the presets.
- E-D4: the data until there are people: a generated population, kept apart from the real store.
- E-D5: star magnitude and colour for the weekly print.
- E-D6: the build order of the explorer's phases.

**Older open decisions** (`TODO.md` §3)

- Tree of Life decisions 4 to 9: inputs below Keter, the 12 empty paths, Rahu and Ketu as the Teli,
  the Sefer Yetzirah lexicon tradition, partzufim, amending `docs/OBJECTIVE.md` §4-5.
- The architecture council's items: the `hod` row, the Hod analyser's model.
- The decisions council's rulings to ratify: overlaps, polarity, SOI-R averaging, the Borderline
  coordinate, the fidelity formula, key names.
- The 13 insight thresholds set in the insights review.
- The scorer and store questions listed per module.

**Things only the owner can supply** (`docs/design/open-points.md` §5): the 1001 maxims; the further
words of the self-harm response and the support services per country; the level names and rewards;
approval of concept art for the dwarf, the plants and the animals.

## 9. Glossary

| Word | Meaning in this project |
|---|---|
| **About you** | The intake screen for birth data, sex at birth and gender identity, asked once and stored as `subject.*` at Keter. |
| **Adam Kadmon** | The owner's image, in statement 19, for the emanation that descends the tree "to man". |
| **AstroFAIT** | The astrology engine the project keeps in `modules/astrofait/`: Astrolog 7.80 with the Swiss Ephemeris. A real build of the Jyotish engine and the armillary use it. |
| **Armillary** | The person's chart sphere, computed with Astrolog from AstroFAIT, drawn as the dome of the firmament. |
| **Ask once** | A question shared by several exams, asked a single time. |
| **Bollas constructs** | Borderline items drawn from Christopher Bollas's essay *Borderline Desire* (1996), the conceptual frame of the Borderline instrument (`docs/OBJECTIVE.md` §2.5). |
| **Card** | One question shown as a tarot card. |
| **Clarity, fidelity** | How clear a module's reading is, from coverage, retakes, consistency and confidence; computed at Da'at. It drives how far the soul has emerged. |
| **Coordinate** | Borderline's continuous position, the one place where Tiferet mixes signals from other spheres. |
| **Cultivation meters** | The two counts of login days: the streak and the total. |
| **Descent** | The movement of values down the tree, from the stations through the Tiferet relay and the Yesod gather to Malkhut. |
| **Dasha** | In Jyotish, a planetary period of life; the Vimshottari system nests them in three levels (Mahadasha, Antardasha, Pratyantardasha), each with start and end dates. |
| **Derived key** | A stored value computed from other values rather than given by the person. |
| **Dhaiya** | In Jyotish, Saturn in the 4th or the 8th sign from the natal Moon (Small Panoti; also called Kantaka Shani), reported beside Sade Sati (`docs/modules/jyotish.md`). |
| **Divergence** | Two answers that point different ways; the person may explain it. |
| **Emergence stage** | One of six stages of the soul, from membrane to manifest. |
| **Essence** | A sphere's own answers, kept as given (statement 19). |
| **Familiar** | The smaller figure beside the soul: the anima or animus as a creature. |
| **Four worlds** | Kabbalah's four worlds, used here as the four pipeline stages: Atzilut (input), Beriah (scoring), Yetzirah (composition) and Assiah (output) (`docs/audit/tree-council-2/resolution.md` §3). |
| **FMAB** | *Fullmetal Alchemist: Brotherhood*, the inspiration the owner names for the dwarf in the flask. |
| **Frutiger Aero** | The design system of the app's screens (`docs/ui/frutiger-aero.md`). |
| **Garden of the mind** | The plants and small animals that grow in the soul's landscape, one plant per day of login. |
| **Gather** | Yesod's collection of every value, with its route and the as-of date: Malkhut's only inlet. |
| **Gate** | Da'at's yes or no for each module (`clarity.gate.<module>`): open when the module has data. The gather drops a module whose gate is closed. |
| **Hand** | Seven cards; one a day, and up to two more. |
| **Hod analyser** | The designed, unbuilt reader of what journal and chat text says. |
| **Homunculus** | The "dwarf in the flask": guide and conversation partner. |
| **Letters** | The symbol lexicon's role on the tree; also the Hebrew letters that name the 22 paths (Bet, Resh, Tzadi, Qof, Tav and the rest). |
| **Lurianic (Ari) tree** | The Tree of Life as taught by Isaac Luria, called the Ari; the form of the tree the project uses (`docs/audit/council/resolution.md`). |
| **Malkhut** | The bottom sphere, where the outputs are made. |
| **Matrix** | The project's own future instrument, from the owner's psychometric tuning (statement 10). |
| **Namespace** | The part of the profile a module owns: the keys that start with its name, such as `pas.*` or `qcae.*`. `subject.*` is Keter's namespace, the person's givens. |
| **Normal Stars** | The 32 reference stars of the Babylonian astronomical diaries; the birth horoscopes of 410 to 69 BCE give the Moon's distance from one in cubits (`docs/modules/babylonian.md`). |
| **Number register** | The list of Sufi / Shia numbers and their meanings asked for in statement 20. |
| **Observation, take** | One dated result of one instrument for one person; retakes append. |
| **Path** | A link between two stations, named by a Hebrew letter. Resh carries the relay from Tiferet to Yesod; Tzadi and Qof bring Netzach and Hod to Yesod; Tav joins Yesod to Malkhut. |
| **PASQ, PASQB** | The PAS questionnaires at the Primitive and the Basic level; their answers feed the PAS scorer beside the Wechsler scores. |
| **Polar line, position** | A two-pole axis built from answers; a person's place on it from −1 to +1. |
| **Pole Sphere** | The designed 3-D view of the 21 polar lines. |
| **POC** | The proof-of-concept web app on Vercel. |
| **Registry** | `axes.json`: every key the profile may hold, with type, range, meaning and station. |
| **Relay** | Tiferet's forwarding of the upper stations' values, intact, down to Yesod. |
| **Sefira, sefirot; station** | A sphere of the Tree of Life; the sphere a module sits at. |
| **Sade Sati** | In Jyotish, Saturn's transit through the 12th, 1st and 2nd signs from the natal Moon, in rising, peak and setting phases. |
| **Shrine** | Where players read another's prayer or dream once, through incense smoke. |
| **Skyburning matrix conformists** | The README's phrase for the people the product delineates; the owner's own coinage, glossed in the README only by the sentence that follows it. |
| **Soul** | The living figure drawn from the profile. |
| **Thematic group** | Questions inside one subscale that share an idea and can yield an insight together. |
| **TMF** | The 7-point masculine to feminine self-rating (1 very masculine, 7 very feminine) that gives the anima / animus polarity; also rated by an observer. A separate reading from the AACS. |
| **Universal Profile** | The one store of every person's observations, one namespace per module. |
| **Wechsler** | The Wechsler (WAIS) intelligence subtests; the PAS reads personality structure from the pattern of their scores, entered in the app as ten weighted subtest scores. |
| **Weekly print** | A dated freeze of the sphere view, designed as the sky's star map. |
| **Wishing-well** | Where a fallen comet's wish is kept to be read again. |
| **Words layer** | The text the person sees: insights and write-up with no scores. |

## 10. Traceability: every vision statement

| Statement | What it asks | Requirements |
|---|---|---|
| 1 | Back and Forward; mobile UI; saving as you go; daily login with a few questions; Babylonian and Jyotish to consult; certificate-verified birth time and recalculation; UX / UI audit across devices | PRD-TEST-1, PRD-TEST-2, PRD-MOBILE-1 to 5, PRD-LOOP-1, PRD-SKY-1 to 3, PRD-INTAKE-2 to 4. The audit is `docs/research/daily-practice/ux-audit.md`. "use opus5.5 agents" is a way of working, not a product requirement |
| 2 | The astrology app; paid tiers; the Homunculus; the loop; hands; the soul's rise; the tree spheres; chakras; valheim-PS1; journal and import; the vision on file; the backend later | PRD-LOOP-3, 5, 6, 8; PRD-SOUL-1, 2, 5, 6, 7; PRD-HOMUN-1 to 3; PRD-TIERS-1; PRD-JOURNAL-1 to 3; PRD-HOST-3; PRD-TEST-5; PRD-DOCS-1. The architecture analysis is `docs/research/product/architecture.md`; the loop council is `docs/audit/loop-council/`. "use opus 5.5 and sonnet 5 agents where needed as per their station" is a way of working |
| 3 | Hands from thematic groups; never the whole thing at once; explaining conflicting answers; build first, a POC on Vercel; the self-harm ruling | PRD-LOOP-2, 4, 7; PRD-TEST-4; PRD-HOST-1; PRD-MOBILE-5; PRD-TIERS-1; PRD-HOMUN-4 |
| 4 | One plant per login day; specialties; two meters over a year; maxims; wishes; the shrine | PRD-GARDEN-1 to 4; PRD-SHRINE-1, 3 |
| 5 | Wishes as burning comets that fall into the wishing-well | PRD-SHRINE-2 |
| 6 | A day-and-week insight on a soul tap; reflection as implied self-administered therapy exercises | PRD-SKY-4; PRD-REFLECT-1 |
| 7 | Nothing answered about an exercise; a data collection point | PRD-REFLECT-2 |
| 8 | The concept for the dwarf in the flask | PRD-HOMUN-5 |
| 9 | A design document of open points; the owner's own sitting | PRD-DOCS-2; PRD-TEST-6. The email: not done by the project; the document is in the repository |
| 10 | AACS, PAI-BOR, SOI-R norm tables; the project's own matrix, late stage | PRD-INSTR-7, 10, 11, 15 |
| 11 | Files in the knowledge base; demographics once; SOI-R with no cut-off; PASQ and PASQB looked into | PRD-INSTR-12, 5, 13; PRD-INTAKE-5 |
| 12 | AACS questions not redundant with the BPD questions | PRD-INSTR-7 |
| 13 | AACS and TMF expose different surfaces | PRD-INSTR-8. "push to main" is a way of working |
| 14 | A fair AACS weight; dimensionality at every stage; every axis and dimension listed; the internal 3-D tool; the weekly print; docs for the owner | PRD-INSTR-9; PRD-AXES-1, 2, 4, 5 |
| 15 | Borderline reading other modules; axes in plain English for people; no values outside the registry; values informing the engine | PRD-INSTR-14; PRD-AXES-1 (delivered, then corrected by statement 18); PRD-DATA-4 (partly built), 12 |
| 16 | Copied feeds dropped; values with the module of their sefira | PRD-INSTR-14; PRD-DATA-5 |
| 17 | Borderline at Tiferet reads only what descends to it | PRD-INSTR-14 |
| 18 | Why so many derived keys; polar scales; a 3-D view of higher dimensionality | PRD-AXES-6, 3, 4; PRD-AXES-1 (statement 18 found its list grouped by type of question; PRD-AXES-3 answers it) |
| 19 | Keep the original essence; derive only where spheres meet | PRD-DATA-6, 7 |
| 20 | Continue the open work; the old build recoverable; compliance with the sefirot; the numerology register; version changes; the unanswered items packaged; this PRD | PRD-DATA-7, 8, 9; PRD-AXES-3, 4; PRD-NUM-1, 2; PRD-DOCS-3, 4, 5. "assign agents where needed" is a way of working |
