# MatrixConformity: product requirements

Date: 2026-12-26 (status brought up to pull request #14: pull requests #8 and #10 to #14 are on `main`; see [section 8](#8-phasing-and-current-status))

MatrixConformity is a multi-instrument personal-dimensionality app: psychometric, astrological and
depth-psychological readings are written to one Universal Profile, each kept on its own axis, and
rendered as a "soul" that sharpens as the person returns daily. The owner's direction is a daily
loop (horoscope, a hand of 7 tarot cards, the soul, the Tree of Life, the Homunculus, a journal),
with a garden that grows with each login. The near-term target is a proof-of-concept web app on
Vercel; tiers, payments and phone ports come later.

**[VISION.md](VISION.md) holds the owner's words and remains the source of truth.** This document
cites it and does not amend it. Where this document and VISION.md differ, VISION.md holds.

## 1. How to read this

| Label | Meaning |
|---|---|
| Built | Code exists in the repository |
| Ruled | The owner decided it; not yet built (for an exclusion: decided, nothing to build) |
| Proposed | A council or plan recommendation awaiting the owner |
| Open | The owner's decision is pending |
| Later | The owner deferred it |

A row marked **Ruled** covers the owner's requirement. Design detail added by a council or by the
plan is listed separately as **Proposed**. Source labels are explained in the
[source index](#12-source-index).

---

## 2. Product statement and problem

**Statement.** An astrology app where daily engagement builds the soul render, paid tiers open
deeper analysis, and a personalised character, the "dwarf in the flask", can be talked to
(VISION 2nd).

**Underneath it**, several measurements of personal dimensionality are displayed as a visual shape,
a rhythm and a write-up (README, PROMPT). The original prompt asks that each operation be stored on
its own dimension and that the fidelity of the image evolve, with texture, colour or shifting
colours, rhythm and sounds (PROMPT).

**Problem and intent**, in the owner's words (VISION 2nd):

> "Reasoning is I dislike traditional UI's and believe in user engagement, providing positive
> reinforcement and grounded advice, and I want to make it a truly unique and helpful experience."

## 3. Who it is for

The owner has named no user segments or personas. The sources speak of "the user", of other players
who receive wishes and shrine messages (VISION 4th, 5th), and of the owner, whose own systems these
are (README) and who plans to take the whole test in one sitting (VISION 9th).

## 4. Goals and non-goals

### Goals

| Goal | Source |
|---|---|
| The user logs in daily; a Duolingo-like progression with a few questions a day, plus the Babylonian horoscope and Jyotish breakdown | VISION 1st |
| Daily engagement builds the soul render | VISION 2nd |
| A unique and helpful experience: positive reinforcement and grounded advice, not a traditional UI | VISION 2nd |
| Keep the user engaged after the soul reaches better clarity | VISION 6th |
| Each day visibly raises a garden of the mind, never overwhelming | VISION 4th |

### Order

| Order | What | Source |
|---|---|---|
| First | A proof-of-concept web app hosted on Vercel, "exactly as i like it" | VISION 3rd |
| Then | iOS and Android, after the proof of concept | VISION 3rd |
| Later | Billing ("billing is far away"); the project's own matrix (late stage) | VISION 3rd, 10th |

### Non-goals and exclusions

| Not doing | Source | Status |
|---|---|---|
| Asking the user to fill out an entire instrument at once ("I dont condone asking the user to fill out the entire thing all at once.") | VISION 3rd | Ruled |
| Billing, licensing work and payments now | VISION 3rd | Later |
| Licences: "until we reimagine the dimensionality and axis testing from my own mouthnot a single license is produced or in this project" | VISION 11th | Ruled |
| Attributes: "No attributes because we havent gone commercial" | VISION 11th | Ruled |
| Rules, guardrails, restrictions, disclaimers or policy constraints the owner did not ordain; legal content | CLAUDE.md, TODO §2 | Ruled |
| Showing scores to the subject on screen (the JSON export carries them) | TODO §2 | Built |
| A support card, hotline text or disclaimer for self-harm in the analysis (the Homunculus conversation differs, see HOM-06) | TODO §2 | Built |
| An SOI-R cut-off ("soi-r no cut offs then IDC") | VISION 11th | Built |
| The AstroFAIT widget | TODO §2 | Ruled |
| Further PASF probing | TODO §2 | Ruled |
| Choosing the backend and mobile ports now | VISION 2nd | Later |

## 5. The daily user loop

The order is the owner's (VISION 2nd, amended by 3rd, 4th, 5th and 6th). None of the daily loop is
built as a loop yet; the exams, insights, write-up and soul screens exist separately
([LIVE.md](LIVE.md) §3). Council detail is in [loop council §5](audit/loop-council/resolution.md).

### Steps

| # | Step and requirement | Source | Status |
|---|---|---|---|
| 1 | **Login** every day | VISION 1st, 2nd | Ruled |
| 1a | Sign-in with Google or Apple; guest and owner passphrase access also exist | TODO §2, LIVE §1 | Built |
| 2 | **Daily horoscope** from astrological data plus personality data to date, cross-referenced for relevant synchronicities | VISION 2nd | Ruled |
| 2a | It is computed facts plus synchronicity rules written as data, with an authored Homunculus line; no model-written prose at first | loop council §3, L6 | Proposed |
| 2b | Daily Jyotish content: running periods with dates and Saturn status, with the existing timing texts; transits and panchanga as facts only | plan P4 | Ruled |
| 2c | Babylonian omens are not shown on the daily card; the card shows the day's sky | plan P5 | Ruled |
| 3 | **A hand of 7 questions as tarot cards**, swiped left or right to begin building clarity resolution | VISION 2nd | Ruled |
| 3a | Hands are built from groups of ideas within subscales that can reasonably be grouped to extract insight | VISION 3rd | Ruled |
| 3b | **Up to 2 extra hands of 7 a day**, as the user wishes | VISION 2nd | Ruled |
| 4 | **The soul render** follows | VISION 2nd | Ruled (a renderer is built, see SOUL) |
| 4a | **Clickable anima / animus** opens that information | VISION 2nd | Ruled |
| 4b | It is the familiar beside the soul, and the figure itself when it takes that form | open-points S3 | Proposed |
| 5 | **The UI guides** the user to insights or to converse with the Homunculus | VISION 2nd | Ruled |
| 5a | Conflicting answers may be followed by a prompt to explain the difference and why | VISION 3rd | Built at exam Finish; Ruled for hands |
| 6 | **Tap the soul**: it rises a bit and stretches its arms out, an alchemical circle glows into place around it, and the Tree of Life spheres take prominence | VISION 2nd | Ruled |
| 6a | Each sefirah can be clicked to see what has been revealed there | VISION 2nd | Ruled |
| 6b | Tapping the soul also reveals an insight about the day and the week from the Babylonian and Jyotish charts, once clarity is better | VISION 6th | Ruled (the owner's wording is "maybe we make sure") |
| 6c | Continuity marker: week dots, drawn in the alchemical circle as this week's planetary days (its "no streak counter" part is superseded by VISION 4th) | plan P6 | Ruled |
| 7 | **Journal** in the app, or import daily journals kept in the notes app, to feed the analysis and give the Homunculus context | VISION 2nd | Ruled |
| 7a | Journaling and reflection screens push toward self-administered DBT, CBT, ABA or ACT based on the profile, implied and not disclosed | VISION 6th | Ruled |
| 7b | The journal moment sits at the end of the loop, prompted by the hesitated card or the day's sky | plan L10 | Proposed |

### Around the loop

| # | Feature and requirement | Source | Status |
|---|---|---|---|
| 8 | **Garden of the mind**: each day of login adds one plant to the landscape | VISION 4th | Ruled |
| 8a | 3, 5 and 7 day multiples add specialties, such as a rosebush or one of the "endemic life" animals from MH world; the reference is the player house whose garden grew with engagement | VISION 4th | Ruled |
| 8b | Visible, never overwhelming | VISION 4th | Ruled |
| 9 | **Cultivation score** slowly rising each day, unlocking levels over a 1-year period | VISION 4th | Ruled |
| 9a | **Two meters**, login streak and total login count; streak users get special bonuses | VISION 4th | Ruled |
| 10 | **Maxim of the day** from the owner's 1001 maxims | VISION 4th | Ruled (file not yet supplied) |
| 11 | **Wish** (a streak bonus): seen by one random user whose profile suggests they would benefit | VISION 4th | Ruled |
| 11a | **Comet and wishing-well**: a wish appears in the recipient's sky as a burning comet; tapped, it falls and remains in their wishing-well to be read later | VISION 5th | Ruled |
| 12 | **Shrine** (a streak bonus): a shared prayer or dream; tap an incense stick, smoke swirls and reveals the message; on choosing to exit ("are you sure" prompt) "it's ephemerally gone" | VISION 4th | Ruled |

## 6. Functional requirements

### 6.1 Accounts and "About you"

| ID | Requirement | Source | Status |
|---|---|---|---|
| ACC-01 | Google OAuth and Apple OAuth accounts | TODO §2 | Built |
| ACC-02 | Birth date, time and place; place from a local GeoNames cities1000 geocoder, with Nominatim and Google as fallbacks | OBJECTIVE §2.2, TODO §2 | Built |
| ACC-03 | The user can enter a birth-certificate verified time, and Jyotish is recalculated (time entry, a stated exactness including "Documented", and computation on save exist) | VISION 1st, LIVE §3.2 | Built |
| ACC-04 | Ask only how the time is known; store no scan; 5 minutes default | plan P8 | Ruled (P8 approved) |
| ACC-04a | Keep a history of birth records and show what changed | plan phase 5 | Proposed |
| ACC-05 | Request sex at birth, then "what sex or gender do you identify with"; demographic info is filled once and no instrument asks it again | VISION 11th, TODO §2 | Built |
| ACC-06 | RAADS-R's gender is the gender the subject identifies with | TODO §2 | Built |
| ACC-07 | Offer to link a guest account to Google or Apple | plan P10 | Ruled |

### 6.2 Assessment modules

Each module is an independent engine with its own input form, scoring, versioned output schema and
write-up ([OBJECTIVE](OBJECTIVE.md) §2).

| ID | Requirement | Source | Status |
|---|---|---|---|
| ASM-01 | [PAS](modules/pas.md) at Primitive, Basic and Contact levels; inputs are Wechsler subtest scores and the PASQ inventories; PASF pages as a knowledgebase | PROMPT, OBJECTIVE §2.1 | Built |
| ASM-02 | PASQ and PASQ Basic definitions looked into and rebuilt | VISION 11th | Built |
| ASM-03 | [Jyotish](modules/jyotish.md): mahadasha, antardasha, pratyantardasha and Sade Sati, with AstroFAIT as the visual, professional calculator reference | PROMPT, OBJECTIVE §2.2 | Built |
| ASM-04 | [Babylonian](modules/babylonian.md) reading on every birth; it complements Jyotish and does not replace it; where only one can be shown, the higher fidelity leads | VISION 1st, TODO §6 | Built |
| ASM-05 | [SOI-R](modules/soi-r.md) analysis; published norm tables reproduced in the repository, read as a position with no cut-off | PROMPT, VISION 10th, 11th | Built |
| ASM-06 | [RAADS-R](modules/raads-r.md) analysis | PROMPT | Built |
| ASM-07 | [QCAE](modules/qcae.md): cognitive and affective empathy as separate axes | OBJECTIVE §2.7 | Built |
| ASM-08 | [Anima / Animus](modules/anima-animus.md) stage, polarity and Jungian type | PROMPT, OBJECTIVE §2.6 | Built |
| ASM-09 | [AACS](modules/aacs.md) as its own module beside the TMF form; both are asked, as separate readings ("AACS is direct. they expose different surfaces") | VISION 10th, 11th, 13th | Built |
| ASM-10 | AACS questions are not redundant with the BPD testing questions | VISION 12th | Built |
| ASM-11 | [Borderline composite](modules/borderline.md): uses all other tests to place the user on a dimensionally accurate scale, with potential borderline states (anxiety, narcissism, PTSD and so on); the Bollas essay as source | PROMPT, OBJECTIVE §2.5 | Built (scorer). In the app only the autistic-overlap state is produced; the anxiety, narcissism, PTSD and other state screeners are not runner exams (TODO §5). The AACS does not feed it (task.md) |
| ASM-12 | PAI-BOR pulled from the Pittsburgh source and applied | VISION 10th | Built |
| ASM-13 | Instrument source files kept in the knowledge base | VISION 11th | Built |
| ASM-14 | Consistency check across overlapping questions; shared questions asked once where ruled | ARCHITECTURE | Built |
| ASM-15 | When answers conflict, the user may be prompted to explain the difference and why | VISION 3rd | Built at exam Finish |
| ASM-16 | The same prompts in the hands loop | VISION 3rd, plan R3 | Ruled |
| ASM-16a | Prompts come after a hand and in the Da'at sphere; explanations join the journal and intake side | loop council §1a, plan phase 14 | Proposed |
| ASM-17 | Ratify the decisions council's scoring choices (polarity scale, SOI-R average, Borderline weights) and the insight thresholds | TODO §3 | Open |
| ASM-18 | Symbol lexicon: symbols with meaning, colour, texture, rhythm and sound, read by the visualizer and write-up | OBJECTIVE §2.8 | Built |

### 6.3 Hands of 7 and thematic groups

| ID | Requirement | Source | Status |
|---|---|---|---|
| HND-01 | One hand of 7, up to 2 extra hands a day | VISION 2nd | Ruled |
| HND-02 | Swipe left or right on a card | VISION 2nd | Ruled |
| HND-03 | Subdivide subscales into groups of ideas that can reasonably be grouped to extract insight, creating granularity | VISION 3rd | Ruled |
| HND-04 | The groups are drafted from item wordings and literature, marked sourced or proposed, and approved as a set; a group reading is not a normed score | open-points L1, plan phase 6 | Proposed |
| HND-05 | How cards that are not two-way take an answer (swipe, drag, tap dial) | open-points L2 | Open |
| HND-06 | No path asks for a whole instrument at once. Today's Exams screen still offers whole instruments; whether it stays for the owner only is A1 | VISION 3rd, open-points A1 | Ruled |
| HND-07 | A full cycle is 361 cards, about 52 hands (council estimate) | loop council §4 | Proposed |
| HND-08 | Phone back gesture: one history entry per card | plan P9 | Ruled |
| HND-09 | A Duolingo-like progression, a few questions a day | VISION 1st | Ruled |

### 6.4 Universal Profile and fidelity

| ID | Requirement | Source | Status |
|---|---|---|---|
| PRF-01 | One profile per user; each module keeps its own dimensions, never merged into one flat score | PROMPT, OBJECTIVE §3 | Built |
| PRF-02 | Every write is an immutable, timestamped observation; retakes append | OBJECTIVE §3 | Built |
| PRF-03 | Fidelity grows with coverage, retakes, consistency and confidence | OBJECTIVE §3, ARCHITECTURE | Built (formula awaits ratification) |
| PRF-04 | JSON export carries the scores | TODO §2 | Built |
| PRF-05 | Complete subscales give provisional values, replaced when the instrument is final; PASQ gives none until complete | plan P1 | Ruled |
| PRF-06 | Answers are locked after Finish; answers hidden by a branch change are kept, not scored, and left out of the export | plan P2, P3 | Built (P2, P3 approved) |
| PRF-07 | The weight of AACS in total clarity (currently 0) | ARCHITECTURE | Open |

### 6.5 Soul render, Tree of Life, visual style

| ID | Requirement | Source | Status |
|---|---|---|---|
| SOUL-01 | A soul-image with texture, colour or shifting colours, and a rhythm of the shifting colours | PROMPT, OBJECTIVE §4 | Built |
| SOUL-02 | Sounds with the image | PROMPT, ui/frutiger-aero | Built in the prototype only; not in the live app |
| SOUL-03 | An "explain this" view linking visuals to the dimension that produced them | OBJECTIVE §4 | Built |
| SOUL-04 | A timeline that replays how the image evolved; the API serves no history | OBJECTIVE §4, ui/frutiger-aero | Built in the prototype only; not in the live app |
| SOUL-05 | The soul sharpens as daily engagement builds it | VISION 2nd | Ruled |
| SOUL-06 | "The valheim-PS1 styling should be maintained." | VISION 2nd | Built |
| SOUL-07 | Tap to rise, arms out, alchemical circle, clickable Tree of Life spheres | VISION 2nd | Ruled |
| SOUL-08 | Tree of Life is the Lurianic (Ari) tree; Netzach and Hod keep their shares in Malkhut | TODO §2 | Built |
| SOUL-09 | Five sphere states (dark, kindled, revealed, whole, deepened); Da'at hidden until the first cross-instrument comparison | open-points S1 | Proposed |
| SOUL-10 | Chart sphere (armillary) from the subject's birth data | ARCHITECTURE | Built |
| SOUL-11 | The 7 chakras as a mirror of this view, to explore blockages | VISION 2nd, TODO §7 | Later |
| SOUL-12 | Export a still image and a short loop (the live app's loop is a 4-second video without sound) | OBJECTIVE §4 | Built |

### 6.6 Insights and write-up

| ID | Requirement | Source | Status |
|---|---|---|---|
| INS-01 | A narrative per module and for the whole profile, with changes since the last snapshot | README, OBJECTIVE §5 | Built |
| INS-02 | Insights ranked by fidelity, showing no scores; dates, periods and dashas exact; a threshold named only where crossing it is the point | TODO §2, insights §10.1 | Built |
| INS-03 | A marked self-harm item (`dcs.5a` or `dcs.5b`) is raised in the analysis only, with no card, hotline text or disclaimer | TODO §2 | Built |
| INS-04 | Grounded advice and positive reinforcement | VISION 2nd | Ruled |
| INS-05 | Deeper levels of analysis behind paid tiers | VISION 2nd | Later |

### 6.7 Homunculus, the dwarf in the flask

| ID | Requirement | Source | Status |
|---|---|---|---|
| HOM-01 | A personalised, interactive character inspired by FMAB's "dwarf in the flask" | VISION 2nd | Ruled |
| HOM-02 | A local small language model tuned to push the user's buttons from their replies to stimulate growth, or LLM calls ("Unclear if...") | VISION 2nd | Open |
| HOM-03 | Server-side character service calling a hosted model; no on-device model in the first version | plan H1-H2 | Proposed |
| HOM-04 | Journal content gives him more context to converse with | VISION 2nd | Ruled |
| HOM-05 | Concept: the owner's two reference images. As described in the plan: a glass flask on an iron stand among alchemical bench things; a black soot or smoke being, a small ball at rest, swelling to fill the glass and show a face when roused; the mood is a contained, watchful, mocking presence | VISION 8th, plan H8 | Ruled |
| HOM-05a | Concept art comes to the owner for approval before he is built | plan H8 | Proposed |
| HOM-06 | On self-harm in his conversation: as ruled below | VISION 3rd, TODO §2 | Ruled |
| HOM-07 | He is free as the guide, with about 6 replies a day. VISION 2nd places the personalised chatbot among what paid tiers give access to | plan H3 | Proposed |
| HOM-08 | His stance (ground, press, credit, step); every challenge cites its source; a visible memory shelf | open-points H4-H5, H7 | Proposed |
| HOM-09 | A helpdesk character in a flask at the bottom-right explaining the interface; later, the person's profile distilled into its weights so they can speak to their soul | TODO §7 | Later |
| HOM-10 | No per-user model weights (differs from HOM-09's later step) | open-points H6 | Proposed |

**HOM-06, the owner's ruling, verbatim (VISION 3rd):**

> "Re self harm: the homunculus can laugh at the user, provide them resources, spite them for
> internalizing (he should say word for word "he / she/one who lashes out at the world,
> he/she/they makes something of him/her/themself!" (based on gender: this was my grandfathers
> dying statement!), then terminate the conversation with a referral card to support services.
> That is my liability and thats how i want it"

This applies to the Homunculus's conversation only; the analysis stays as INS-03 (TODO §2). The plan
(phase 16) makes the fixed sentence a scripted response, not model-generated.

### 6.8 Journal, import and reflection

| ID | Requirement | Source | Status |
|---|---|---|---|
| JRN-01 | Journal in the app | VISION 2nd | Ruled |
| JRN-02 | Import daily journals kept in the notes app, consumed by the analysis engine | VISION 2nd | Ruled |
| JRN-03 | Command-line intake of chats and journal or blog files, with `journal.*` statistics; no upload in the server | ARCHITECTURE | Built |
| JRN-04 | Reading what the writing says (the Hod analyser) | TODO §6 | Ruled (VISION 2nd); the analyser's design is Proposed |
| JRN-05 | Reflection is its own module: self-administered DBT, CBT, ABA or ACT chosen from the profile; "it should be implied and not disclosed to them that we are providing that service" | VISION 6th | Ruled |
| JRN-06 | If a person asks what an exercise is: "You would not answer anything, so its ok. its just another data collection point." | VISION 7th | Ruled |
| JRN-06a | What the Homunculus says if asked about the reflection exercises is the owner's to script | open-points §4 | Open |
| JRN-07 | Which exercises go with which profiles, and their texts (research first) | open-points J-R1 | Open |
| JRN-08 | In-app entries and file import first, an Apple Shortcut for Apple Notes, a share extension later | open-points J1 | Proposed |

### 6.9 Garden, wishes, shrine

| ID | Requirement | Source | Status |
|---|---|---|---|
| GDN-01 | One plant per day of login, in the landscape | VISION 4th | Ruled |
| GDN-02 | Specialties on 3, 5 and 7 day multiples | VISION 4th | Ruled |
| GDN-03 | Cultivation score and two meters (streak and total) unlocking levels over a year | VISION 4th | Ruled |
| GDN-04 | Plants and specialties follow the total login count, so the garden never shrinks; the streak meter counts consecutive local days | plan G1 | Proposed |
| GDN-05 | Level thresholds (placeholder 7, 30, 90, 180, 365 days), which streak levels unlock wish and shrine | open-points G1 | Open |
| GDN-06 | A quote of the day from the 1001 maxims | VISION 4th | Ruled |
| GDN-07 | Wish to one random user whose profile suggests benefit; comet; wishing-well keeps it | VISION 4th, 5th | Ruled |
| GDN-08 | Shrine prayers and dreams, "ephemerally gone" after the reader confirms exit | VISION 4th | Ruled |
| GDN-08a | "Gone" means gone for that reader, so others can still meet the message | loop council §1b, plan phase 19 | Proposed |
| GDN-09 | Wishes and offerings are anonymous; matched by screen-safe insight themes | plan G4 | Proposed |

The fourth statement's streak meter supersedes the loop council's earlier "no streak" position
(loop council §1b).

### 6.10 Test experience already asked for

| ID | Requirement | Source | Status |
|---|---|---|---|
| UX-01 | Back and forward (Next) buttons on the test | VISION 1st | Built |
| UX-02 | UI that conforms to mobile use better | VISION 1st | Built (not yet tried on a real phone) |
| UX-03 | Each entry saved as the user goes, so progress is not lost on disconnect | VISION 1st | Built |
| UX-04 | Audit and design of features, screens and accessibility across devices and platforms | VISION 1st | Built (audit and phases 1-2; feature screens follow the later phases) |
| UX-05 | Navigation by the scene's objects, with a plain menu reachable | open-points L8 | Proposed |
| UX-06 | Opt-in reminders by Web Push and .ics (Ruled, P11); one a day, asked for by the Homunculus (Proposed, L13) | plan P11, open-points L13 | Ruled (opt-in, P11); Proposed (cadence, L13) |

### 6.11 Platform and hosting

| ID | Requirement | Source | Status |
|---|---|---|---|
| PLT-01 | A POC web app hosted on Vercel, as the owner likes it, before iOS and Android | VISION 3rd | Ruled |
| PLT-02 | Today's edition runs in GitHub Codespaces; everything is runnable and testable from the repository through GitHub | LIVE, TODO | Built |
| PLT-03 | Vercel serves the UI; the Python server and ephemeris run in a container elsewhere | open-points B1, [DEPLOY.md](DEPLOY.md) | Built, not deployed: `vercel.json` forwards `/api/` to the container (`MC_API_ORIGIN`), `server/Dockerfile` builds the image, both stores run on PostgreSQL. The container host and database account are the owner's to create (B1) |
| PLT-04 | Backend (Supabase?), decided later | VISION 2nd | Later. [DEPLOY.md](DEPLOY.md) uses Supabase for the database only |
| PLT-05 | iOS and Android ports, after the POC; the UI refactor for mobile platforms "is to come" | VISION 1st, 3rd | Later |
| PLT-06 | Speed: calculations come back "NEARLY INSTANTLY ... WITHOUT COMPROMISING QUALITY" | VISION 30th | Ruled. Step 1 built (figures in [section 8](#speed-vision-30th)); step 2 to build |

### 6.12 Tiers and payments

| ID | Requirement | Source | Status |
|---|---|---|---|
| TIER-01 | Pay tiers to access deeper levels of analysis and the Homunculus chatbot | VISION 2nd | Later |
| TIER-02 | Build first; billing is far away | VISION 3rd | Ruled |
| TIER-03 | Daily loop free; paid begins at cross-sphere readings; prices near $9.99 and $19.99 a month (council judgement, untested) | open-points T1-T2 | Proposed, for later |

## 7. System overview

Inputs (chat exports and journals, exam answers, and "About you" birth and demographic data) enter
the exam runner, the text intake and the chart engines. Answers pass the consistency check and the
module scorers, and every result is written to the Universal Profile. Fidelity and symbol binding
are computed once, a relay and a gather bring the values down, and the outputs (soul-image,
insights, write-up) reach the UI. The Hod content analyser is the only pipeline stage not built.
The daily loop, Homunculus, garden and shrine are not built.

![PRD and system workflow](prd-workflow.svg)

The same workflow drawn as the Tree of Life: [prd-workflow-tree.svg](prd-workflow-tree.svg). It shows the data descending through the sefirot, from Keter to Malkhut.

Detail: [ARCHITECTURE.md](ARCHITECTURE.md) and [system-map.html](system-map.html).

## 8. Phasing and current status

The third plan in [implementation_plan.md](../implementation_plan.md) was approved on 2026-12-12
with decisions P1-P11; phases 3-19 were then revised to the later statements. With VISION 32nd the
owner ordered the incomplete features built, so phases 4 to 19 and 13b are approved to build (phase
19 stays the owner's call, below). Phases 1 and 2 were merged to `main` (pull request #7), so the "being built" and "not merged" notes
in the plan and open-points §1-§2 are behind the repository.

| Phase | Scope | Status |
|---|---|---|
| 1 | Changeable answers, saving, resume (server) | Built |
| 2a-2c | Back / Next, phone conformance, renderer on phones | Built |
| 3 | POC hosting: UI on Vercel, API in a container | Built, not deployed ([DEPLOY.md](DEPLOY.md)). The owner is setting up the Vercel project to test live builds and decide the launch from them (2026-12-26) |
| 4 | Today screen, local date, daily sky facts | Approved to build (VISION 32nd); track 1 |
| 5 | Verified birth time: source and history | Approved to build (VISION 32nd); track 1 |
| 6 | Thematic groups and what each yields | Approved to build (VISION 32nd); track 1 |
| 7 | Course and dealer of hands | Approved to build (VISION 32nd); track 1 |
| 8 | Card hand (client) | Approved to build (VISION 32nd); track 2 |
| 9 | Rescoring after a hand; what the soul shows | Approved to build (VISION 32nd); track 1 (server part), track 2 (client and renderer part) |
| 10 | Daily horoscope with cross-references | Approved to build (VISION 32nd); track 1 |
| 11a, 11b | Tree of Life data; soul rise, circle, spheres, anima / animus | Approved to build (VISION 32nd); track 2 |
| 12 | Garden, cultivation meters, maxim | Approved to build (VISION 32nd); track 2 |
| 13 | In-app journal and import | Approved to build (VISION 32nd); track 3 |
| 13b | Reflection module | Approved to build (VISION 32nd); track 3 |
| 14 | Prompts to explain conflicting answers | Approved to build (VISION 32nd); track 1 (server part), track 3 (client part) |
| 15 | Homunculus as guide, no model calls | Approved to build (VISION 32nd); track 3 |
| 16 | Homunculus conversation | Approved to build (VISION 32nd); track 3 |
| 17 | Install and reminders | Approved to build (VISION 32nd); track 3 |
| 18 | Docs and housekeeping (closes the POC) | Approved to build (VISION 32nd); track 4 |
| 19 | Wish, comet, wishing-well, shrine (joins the POC only if the owner wants it there) | Not started; the owner's call |
| Later | Entitlements, tiers, payments; store wrapper | Later |

### How the remaining phases are being built

Each track is a separate working session that orchestrates its own agents, on its own branch. Each
branch is merged first into the development branch `claude/inspiring-babbage-4cqxng` and brought to
`main` at milestones.

| Track | Phases | Scope |
|---|---|---|
| 1 Daily loop, server | 4, 5, 6, 7, 9 (server part), 10, 14 (server part) | Today and the daily sky, verified birth time, thematic groups, the course and dealer of hands, rescoring after a hand, the daily horoscope, conflict prompts |
| 2 Cards, soul, tree, garden | 8, 9 (client and renderer part), 11a, 11b, 12 | The card hand, what the soul shows after a hand, the Tree of Life data and spheres, the soul's rise, the garden and cultivation meters |
| 3 Journal, reflection, Homunculus, install | 13, 13b, 14 (client part), 15, 16, 17 | The in-app journal and import, reflection, the Homunculus as guide and in conversation, install and reminders |
| 4 Engineering | speed step 2, the CI repair, phase 18 | The split test runner, shared test people, the cache review, the failing CI step, docs and housekeeping at the close |

Phase 19 (wish, comet, wishing-well, shrine) stays as the plan has it: it joins the POC only if the
owner wants it there. It is not started; it is the owner's call.

Where a phase depends on an open decision ([section 10](#10-open-decisions-awaiting-the-owner)), the
plan's rule holds: it "is built with the recommended answer, switchable by data or settings". Each
such decision is recorded as decided by delegation (VISION 21st: "Ask the questions and auto resolve
open points in line with my sensibilities") with a word that undoes it, and listed for the owner.
Things only the owner can supply ([section 11](#11-things-only-the-owner-can-supply): the maxims, the
scripted words, level names, concept-art approval) ship as empty data with a schema, as the plan
says. No model calls are made and no money is spent without the owner: the Homunculus conversation
is built and tested against a fake provider.

### Speed (VISION 30th)

The owner asked for a full efficiency audit: calculations must be "NEARLY INSTANTLY ... WITHOUT
COMPROMISING QUALITY" (VISION 30th). The audit, in four parts, found that the time went on the same
work done again, not on the mathematics.

**Step 1, built (pull request #14).** The runner reads a person's profile once for each answer (it
was four times) and parses a session's frozen question list once. Settings files (the registry, the
profile schema, the PAS key files, the insights rules and lexicon, the write-up templates) are read
once per change of the file. The polar table reads everyone's About-you keys in one query. Opened
views are copied with a plain copy. Nothing a person sees or stores changes: the comparison with the
old build ends with 0 differences across 734 outputs. Detail: [CHANGELOG.md](../CHANGELOG.md) and
[modules/profile.md](modules/profile.md) section 3.11.

Measured by the builder on one processor of the build machine:

| What | Before | After |
|---|---|---|
| The server test suite | 41 minutes | 8 to 11 minutes |
| One full battery of 381 answers | 51 to 66 seconds | 8 to 13 seconds (about 21 to 26 ms an answer) |
| Finishing a battery | 1.3 to 1.7 seconds | 0.6 to 0.8 seconds |
| Reading the polar table for 313 people | 22 minutes | 9.7 seconds |
| The comparison with the old build | 445 to 717 seconds | 287 to 319 seconds |

The audit's measurements say the test suite can run in about 2 minutes when split across four
processors (measured at 7 minutes split before the fixes; about 105 seconds estimated after). Under
a minute needs pre-built shared test people, which are not built.

**Step 2, to build (track 4).** A runner that splits the suites across processors; pre-built shared
test people; the remaining cost of one store opening per answer; an independent read of every new
cache for stale values (to follow the merge).

**The explorer.** The explorer (the internal tool under `tools/explorer`) now reads a real person's
21 polar positions from that person's gather at Yesod, with Da'at's gates, instead of scoring them a
second time in the page. Generated people keep the in-page scorer.

### State of `main` on 2026-12-26, with pull request #14

Pull requests #8 and #10 to #14 are merged:

| Pull request | What it brought |
|---|---|
| #8 | The essence changes (groups 5 to 8: what each module stores and what is worked out when a vessel is opened), the polar lines, the hosting work (Vercel layout, container image, PostgreSQL stores, [DEPLOY.md](DEPLOY.md)), VISION statements up to the thirtieth, [CHANGELOG.md](../CHANGELOG.md) |
| #10 | This document and the workflow chart |
| #11 | The single-source audit ([audit/ssot-dry/review.md](audit/ssot-dry/review.md)), dead code removal and the faster answer path ([audit/dead-code-perf/review.md](audit/dead-code-perf/review.md)) |
| #12 | The merge of the essence-change branch with the audit work; this document and the workflow chart brought up to date |
| #13 | This document: VISION statements up to the thirtieth |
| #14 | Speed, step 1 (VISION 30th) and the explorer reading a real person's polar positions from the gather, both described above |

Where #8 and #11 changed the same code, #8's behaviour was kept and #11's single sources, removals
and speed-up were applied on top of it.

What a live build needs that the repository cannot supply: a container host for the server and a
PostgreSQL database (B1 in [section 10](#10-open-decisions-awaiting-the-owner)), and the
`MC_API_ORIGIN` setting in the Vercel project. Without the container, the Vercel build serves the
pages and every `/api/` request fails.

CI has failed at the same step on every commit since 2026-12-10, on `main` and on every branch. The
Astrolog program builds on the CI machine but returns no chart, so three tests of class
`RealAstrolog` in `visualizer/astrofait/tests/test_chart_sphere.py` fail, and every later CI step is
skipped. The server test suite has therefore never run in CI. The repair is in track 4.

A fresh machine lacks two packages the requirements files pin: `timezonefinder` in
`server/requirements.txt` and `psycopg` in `server/requirements-pg.txt`. Without them 5 server tests
fail, 1 errors, and no PostgreSQL run works.

Proposed build order (plan §2): 4, 6, 7, 8, 9, 11a, 11b as the spine. Still to build outside the
plan: the Hod analyser (TODO §6).

## 9. Success metrics

**Not yet set by the owner.** No metric, target or deadline has been stated. The one acceptance
condition on record is the owner's review of the POC: "i want to see a POC webapp hosted on vercel
exactly as i like it before we ship to iOS and android." (VISION 3rd)

The owner has set no numeric target for speed. VISION 30th sets a direction ("NEARLY INSTANTLY ...
WITHOUT COMPROMISING QUALITY") with no number; the measured figures are in
[section 8](#speed-vision-30th).

Measurements the councils proposed (all **Proposed**):

| Measurement | Source |
|---|---|
| Cards against a plain list before launch: means, variances, internal consistency per subscale, skip rate, time | loop council O1, plan L3 |
| Further experiments: retention E2-E7, subscription 1-8, companion 1-6 | loop council §8 |
| Model cost per active user measured from a usage ledger | loop council §4 |

## 10. Open decisions awaiting the owner

Condensed from [open-points.md](design/open-points.md) §2-§5, which holds the reasoning and
recommendations. All are **Open** unless marked.

The PRF-07 row comes from [task.md](../task.md), not from open-points. The E rows (E for efficiency
and engineering) were raised by the speed work on 2026-12-26.

| ID | Question |
|---|---|
| A1 | Keep the full-battery sitting, for the owner only? |
| A2 | Do the thematic groups wait for the owner's own full sitting? |
| - | Approve phases 3-19 and 13b? **Decided 2026-12-26: approved to build (VISION 32nd)** |
| B1 | Where do the Python server and database run for the Vercel POC? |
| L1 | Which ideas are grouped inside each subscale? |
| L2 | How does a card take an answer? |
| L3 | Compare cards against a plain list before launch? |
| L4 | Rescore the profile after every hand? |
| L5 | How are hands packed? |
| L6 | Horoscope: facts and rules, or model-composed prose? |
| L7 | Does entering ten Wechsler scores count as "the whole thing at once"? |
| L8 | Scene objects or a plain menu as main navigation? |
| L9 | Back and Forward in a hand (discard pile, deck edge) |
| L10 | Where the journal moment sits in the day |
| L11 | Record time on card, changes and skips? |
| L12 | Retake intervals and the observer invite |
| L13 | Reminder timing and content |
| G1 | Level thresholds and which streak levels unlock wish and shrine |
| G2 | Garden density cap |
| G3 | Maxims in file order per person, or the same maxim for everyone on a date |
| G4 | How a wish finds its recipient; anonymity |
| S1 | Sphere states |
| S2 | What a sphere opens |
| S3 | What the clickable anima / animus is |
| R9 | What the day-and-week reading shows on a soul tap |
| H1-H2 | Hosted model architecture and model per task |
| H3 | His free allowance |
| H4-H5 | Grounding and stance |
| H6 | Per-user model weights |
| H7 | His memory as a visible shelf |
| H8 | Approval of concept art (direction given, VISION 8th) |
| - | His name; what he says if asked about the reflection exercises |
| J-R1 | Reflection exercises per profile and their texts |
| J1, J2 | Journal import paths and storage |
| B2-B4 | Backend after the POC, phone packaging, streaming (Later) |
| T1-T2 and the rest | Tiers and prices (Later) |
| PRF-07 | The importance weight of the AACS in total clarity (0 for now) |
| E1 | Two sessions of one person that finish in the same second: which counts as later? The clock keeps whole seconds and the tie is broken at random. Recommendation: by the order the sessions were stored. It shows only in tests and scripts |
| E2 | Keep one store connection for the length of a web request? About 20% faster on one processor. It changes the documented one-connection-per-use behaviour. A first version had a locking fault no test caught. Not built |
| E3 | Install the two missing packages (`timezonefinder` and `psycopg`) in the cloud build environment's setup step? The owner approves an environment change |
| TODO §3 | Older items: Tree of Life decisions 4-9, architecture items, council rulings to ratify, insight thresholds, scorer and store questions |

The owner also said thoughts on the subscales and scales will be clearer after taking the entire
test in one sitting and reviewing the results against the last 15 months of journaling (VISION 9th).

## 11. Things only the owner can supply

From [open-points.md](design/open-points.md) §5.

- The maxims (1001).
- The exact scripted words of the Homunculus's self-harm response beyond the grandfather's sentence,
  and the support services the referral card names, per country.
- The level names and rewards of the cultivation ladder.
- Approval of concept art for the dwarf in the flask, the garden's plants and its animals.

Late stage (VISION 10th, **Later**): the project's own "matrix", built from AACS, PAI-BOR and the
SOI-R norms on the owner's own psychometric tuning, "hence "matrix conformity"".

## 12. Source index

| Label | File |
|---|---|
| VISION nth | [VISION.md](VISION.md), the nth dated statement |
| PROMPT | [PROMPT.md](PROMPT.md) |
| README | [../README.md](../README.md) |
| CLAUDE.md | [../CLAUDE.md](../CLAUDE.md) |
| TODO | [../TODO.md](../TODO.md) |
| task.md | [../task.md](../task.md) |
| OBJECTIVE | [OBJECTIVE.md](OBJECTIVE.md) |
| ARCHITECTURE | [ARCHITECTURE.md](ARCHITECTURE.md) |
| LIVE | [LIVE.md](LIVE.md) |
| open-points | [design/open-points.md](design/open-points.md) |
| loop council | [audit/loop-council/resolution.md](audit/loop-council/resolution.md) |
| plan | [../implementation_plan.md](../implementation_plan.md), third plan |
| insights | [modules/insights.md](modules/insights.md) |
| ui/frutiger-aero | [ui/frutiger-aero.md](ui/frutiger-aero.md) |
