# Architecture and project index

A map of what exists in this repository, how input enters, what each stage produces, and where
each stage can be tuned. The detail, with a file and line for every claim, is in the index
documents under [`docs/index/`](index/) and the module documents under [`docs/modules/`](modules/)
and [`docs/visualizer/`](visualizer/). A drawn version of the chart below is in
[`docs/system-map.html`](system-map.html). Open work is collected in [`TODO.md`](../TODO.md).

Stations are those of the ratified Lurianic (Ari) Tree of Life
([`audit/council/resolution.md`](audit/council/resolution.md), `modules/structure/tree.json`).

## Status at a glance

Three statuses: **code** (with or without tests in CI), **data / spec** (JSON, schemas, shaders,
documents), **not yet built**. Every CI step is in `.github/workflows/ci.yml`; all of them pass
locally as of 2026-12-10.

| Part | Station | Location | Status |
| --- | --- | --- | --- |
| Chat and journal intake | Hod | `modules/intake/` | Code, tested: 83 tests in CI. `stats --journal` gives the `journal.*` keys, which the profile store ingests. |
| Consistency checker | Da'at | `modules/consistency/` | Code, tested: 70 tests in CI. Registries are data; the overlap and decisions councils' rulings are applied. |
| "About you" intake | Keter | `server/examrunner/app.py` (`PUT /api/me/birth`, `PUT /api/me/demographics`), `ui/prototype/live.html` | Code, tested end to end: birth data and the two demographic answers (sex at birth, gender identity), asked once and stored as `subject.*` key observations, their only store (no account copy, no write-back from a session); every later stage reads them from there, the chart engines from `subject.birth.*`. The store's migrations are at version 5. |
| Fidelity metric (with the letters) | Da'at | `modules/visualizer/resolver/fidelity.py`, `resolve.py` (`daat_phase`, `gather`), `maps/clarity.json` | Code, tested: one formula, run once per gather by `visualizer.resolver.resolve.gather()` (symbol binding, then Da'at); the scene, the insights and the write-up all read its `clarity.*` and `symbol.active`. Formula proposed. |
| Jyotish engine | Chokhmah | `modules/jyotish/` | Code, tested: 12 tests in CI on the stub driver (recorded output of a real build). A real build uses the AstroFAIT source and ephemeris kept as a system module in `modules/astrofait/`. |
| Babylonian sky backup | Hod | `modules/babylonian/` | Code, tested in CI on a stub driver (recorded output of a real build): the Babylonian nativity reading from date only, date and place, or full data (Britton zodiac, Normal Stars, eclipses with their lands, crescent months, verbatim omens). Runs on every birth and complements Jyotish: both readings are gathered; where only one can be shown (sky, familiar) the one with the higher fidelity leads. Details: [`modules/babylonian.md`](modules/babylonian.md). |
| PAS scorer (Wechsler, PASQ, PASQ supplements) | Binah | `modules/pas/` | Code, tested: 48 tests in CI. PASQ key probed against PASF. |
| QCAE scorer | Chesed | `modules/qcae/` | Code, tested: 24 tests in CI. |
| RAADS-R scorer | Gevurah | `modules/raadsr/` | Code, tested: 35 tests in CI. |
| SOI-R scorer | Netzach | `modules/soir/` | Code, tested: 51 tests in CI. The norm position (row, age group, z) is worked out on Tzadi from Netzach's answers and the About you facts the take points to (`about_you_from`, since 2026-12-19, T8 of docs/OPEN-ITEMS.md; before, stored as the take's `soir.norm.*` keys, and before that `extra.norm`); the insights read the gathered keys. |
| Anima / Animus scorer | Yesod | `modules/anima_animus/` | Code, tested: 57 tests in CI, plus a scored fixture validated against the schema. |
| AACS scorer | Yesod | `modules/aacs/` | Code, tested in CI, plus a scored fixture. Six 0-10 answers give `aacs.continuum`, a separate reading beside the TMF; Da'at gives it a vessel (coverage, consistency, fidelity, gate) with importance weight 0.04, set on 2026-12-12 on the owner's instruction (VISION statement 14). |
| Borderline composite | Tiferet | `modules/borderline/` | Code, tested: 38 tests in CI, plus a scored fixture validated against the schema. Since 2026-12-12 (VISION statements 16, 17) an instrument with its own questions (every reading from its own answers only) and the balancing coordinate, separated: the coordinate is the one mixing point and reads 9 descending feed switches (PAS, RAADS-R, QCAE, Jyotish), each signal its home module's key; no feed value is copied into `borderline.*`; SOI-R and Anima / Animus are no longer feeds. |
| Draft instruments | feed Binah, Tiferet, Yesod | `modules/instruments/`, `docs/instruments/*.md` | Data: drafts without validation. |
| Exam definitions | | `modules/exams/` | Code and data, tested: `exams validate` and 23 tests in CI. |
| Universal Profile store | the vessels | `modules/profile/` | Code, tested: 37 tests in CI, plus ingest, export and insights on the export. |
| Tiferet relay, Yesod gather, provenance | Tiferet, Yesod | `modules/descent/` | Code, tested: 19 tests in CI, plus a gather of the full sample. |
| Tree of Life structure | all | `modules/structure/tree.json`, `audit.py` | `tree.json` is data; `audit.py` is code, run in CI with 20 tests. It checks that every namespace a sefirah holds is drawn in the graph (AACS at Yesod, About you at Keter). |
| Symbol lexicon | the letters | `modules/symbols/` | Data. |
| Visualizer resolver | Malkhut | `modules/visualizer/resolver/` | Code, tested: 52 tests in CI, plus the four samples resolved to a valid `scene.json`. |
| WebGL renderer | Malkhut | `modules/visualizer/renderer/` | Code, not tested in CI: `headless_check.cjs` renders both sample scenes in headless Chromium by hand. |
| Visualizer maps, schemas, samples, shaders | Malkhut | `modules/visualizer/{maps,schema,samples,shaders}/` | Data / spec. CI validates the samples against the profile schema; the renderer compiles the shaders. |
| AstroFAIT armillary (chart sphere per subject) | Malkhut (surround) | `modules/visualizer/astrofait/` | Code, tested: CI builds the headless Astrolog (`build.sh`) and runs 42 tests (the sphere and Astrolog's glyphs) against it; the server computes each subject's sphere, with Astrolog's own sign and graha glyphs (`glyphs.py`, `glyphs.json`), into `scene.armillary`, cached per birth. `render.sh` and `armillary.html` remain the catalogue renders and the first prototype page; `sphere.py` (route (c)) builds the sphere straight from the Babylonian or Jyotish engine JSON for that page, with 14 tests (`test_sphere.py`) in CI. |
| Insights engine | Malkhut | `modules/insights/` | Code, tested: 119 tests and `insights check` in CI (190 rules). Ranks by Da'at's `clarity.<module>` from the gather; score ranges and cut points are read from the scorers (`qcae/scoring.py`, `raadsr/key.py`, `soir/scoring.py`). |
| Write-up engine | Malkhut | `modules/writeup/` | Code, tested: `writeup check`, 12 tests and an HTML run in CI. |
| Exam runner backend | all (runs the pipeline) | `server/` | Code, tested in CI end to end over HTTP: Google and Apple sign-in, dev login, birth data and the local GeoNames geocoder, every exam, the scorers, the store, insights, write-up, export, and the scene with the subject's chart sphere. |
| GeoNames place database | | `server/examrunner/geonames_import.py` | Code, run in CI: the full cities1000 build (cached monthly) and a search smoke test. |
| Frutiger Aero UI prototype | | `ui/prototype/` | Code, not tested in CI. Static; `pages.yml` publishes it with the renderer demo once Pages is switched on. |
| PASF knowledgebase builder | Binah | `tools/pasf_kb.py` | Code, not tested in CI. |
| Open work | | `TODO.md` | Collected from every report and module document. |

## Flow

Solid arrows are data that moves in code today. Dashed arrows are connections the documents
declare. Green boxes are code tested in CI (a dashed green border: code not tested in CI), grey
dashed boxes are data or specification, orange dotted boxes are not yet built.

```mermaid
flowchart TD
  subgraph KETER["Keter: subject.* inputs"]
    direction LR
    X0(["Chat exports"])
    X1(["Journal entries, blog posts"])
    A0(["Answers and test scores"])
    B0(["About you: birth data, sex at birth, gender identity (asked once)"])
  end

  subgraph HOD["Hod: text intake (code, 83 tests)"]
    direction TB
    I1["I1 Find files, detect format"]
    I2["I2 Parse with one of 7 chat adapters"]
    E1["E1 Parse with one of 7 entry adapters: Markdown / text, HTML, Day One, JSON, WordPress, RSS, Atom"]
    I3["I3 Normalise time, build 17-field record"]
    I4[("I4 Store and index")]
    I5["I5 Resolve and apply actors"]
    I6["I6 Flag and pull context"]
    I7["I7 Synthesize one sequence: chats and entries"]
    I8["I8 Export: chunk_NNN.txt + manifest.json"]
    E2["E2 stats --journal: journal.* keys"]
    AT["Hod analyser: intake.content.*, specified, not built"]
    I1 --> I2
    I1 --> E1
    I2 --> I3
    E1 --> I3
    I3 --> I4 --> I5 --> I6 --> I7 --> I8
    I4 --> E2
    I8 -.-> AT
  end

  subgraph RUN["Exam runner backend (server/, code, tested end to end)"]
    direction TB
    XA["XA Google / Apple sign-in"]
    XG["XG About you: local GeoNames, time zone, local time to UTC; sex at birth, gender identity"]
    XR["XR Exams: ask-once, divergence text boxes"]
    XP["XP Pipeline: consistency, scorers, profile store"]
    XA --> XR --> XP
    XA --> XG
  end

  subgraph DAAT["Da'at: consistency and fidelity"]
    direction TB
    REG[("Item and overlap registries")]
    C1["C1 Plan question order, ask_once"]
    C2["C2 Check divergences"]
    C3["C3 Follow-up prompt, explain"]
    C4["C4 consistency.* observation"]
    REG --> C1
    C2 --> C3 --> C4
  end

  subgraph MODS["Scorers (code, tested)"]
    direction TB
    DI["DI Exam definitions and draft instruments"]
    M1["M1 PAS · Binah"]
    M2["M2 QCAE · Chesed"]
    M3["M3 RAADS-R · Gevurah"]
    M4["M4 SOI-R · Netzach (norm position worked out on Tzadi from the pointed-to About you facts)"]
    M5["M5 Anima / Animus · Yesod"]
    M7["M7 AACS · Yesod"]
    M6["M6 Borderline composite (with PAI-BOR) · Tiferet"]
    M1 & M2 & M3 & M4 & M5 --> M6
  end

  subgraph JY["Chokhmah: Jyotish engine (code, tested on the stub driver)"]
    direction TB
    J1["J1 Local time to UTC (tz database or UTC±HH:MM) to Julian Day"]
    J2["J2 Ephemeris driver: positions, latitudes, Asc, MC, RAMC"]
    J3["J3 Point table and frame"]
    J4["J4 Vimshottari dasha"]
    J5["J5 Saturn scan: Sade Sati, Dhaiya"]
    J6["J6 jyotish.* profile"]
    J1 --> J2 --> J3 --> J4 --> J5 --> J6
  end

  X0 --> I1
  X1 --> I1
  A0 --> XR
  B0 --> XG
  DI --> XR
  C1 --> XR
  XP -->|"answers"| C2
  XP --> M1 & M2 & M3 & M4 & M5 & M7
  XG -->|"subject.*"| P
  XG --> J1
  J6 --> M6

  P[("P Universal Profile store: the vessels, one namespace per station (subject.* at Keter)")]
  E2 -->|"CLI ingest"| P
  AT -.->|"intake.*"| P
  C4 --> P
  M1 & M2 & M3 & M4 & M5 & M6 & M7 --> P
  J6 --> P

  LX["L Symbol lexicon: the letters"]
  F["F Letters and Da'at, once per gather: symbol binding, fidelity, gates (resolve.gather)"]
  R["R Tiferet relay"]
  G["G Yesod gather: Malkhut's only inlet"]
  P --> F
  LX --> F
  F -->|"clarity.* (Bet)"| R
  F -->|"symbol.active"| G
  P -->|"Keter, Da'at, Chokhmah, Binah, Chesed, Gevurah"| R
  R -->|"Resh"| G
  P -->|"Hod: Qof"| G
  P -->|"Netzach: Tzadi"| G

  subgraph MALKHUT["Malkhut: outputs"]
    direction TB
    subgraph VIS["O1 Soul-image: resolver to scene.json (code, tested)"]
      direction LR
      V1["clarity (Da'at's, from the gather)"] --> V2["sky"] --> V3["metal"] --> V4["form"] --> V5["motion"] --> V6["familiar"] --> V7["clarity compose"] --> V8["style"]
    end
    RN["Renderer: WebGL, PS1 / Valheim style"]
    SH["Shaders, maps and schemas"]
    A1["A1 AstroFAIT chart sphere: scene.armillary (code, tested)"]
    O3["O3 Insights engine: ranked by Da'at's fidelity"]
    O2["O2 Write-up engine"]
    V8 -->|"scene.json"| RN
    A1 -->|"scene.armillary"| RN
    SH --> RN
    O3 --> O2
  end

  G -->|"Tav"| V1
  G -->|"Tav"| O3
  G -->|"Tav"| O2
  U["U Frutiger Aero UI prototype"]
  O3 --> U
  RN --> U
  O2 --> U
  XP -->|"screens: insights, write-up; export with scores"| U

  classDef io fill:#e8e6f7,stroke:#c9cde0
  classDef code fill:#dff0ea,stroke:#1f7a63
  classDef codent fill:#dff0ea,stroke:#1f7a63,stroke-dasharray:6 3
  classDef spec fill:#ffffff,stroke:#5d6282,stroke-dasharray:6 4
  classDef todo fill:#ffffff,stroke:#b4530f,stroke-dasharray:2 4
  class X0,X1,A0,B0 io
  class I1,I2,E1,I3,I4,I5,I6,I7,I8,E2,C1,C2,C3,C4,XA,XG,XR,XP,M1,M2,M3,M4,M5,M6,M7,J1,J2,J3,J4,J5,J6,P,F,R,G,V1,V2,V3,V4,V5,V6,V7,V8,O3,O2,A1 code
  class RN,U codent
  class REG,DI,LX,SH spec
  class AT todo
```

The Jyotish engine is tested in CI on its stub driver and, in the Codespaces setup step, against a real build from `modules/astrofait/`. The
chart sphere for the armillary is tested in CI against a real headless Astrolog built from the same sources. The
renderer and the UI prototype are checked by hand. The only stage not built is the
Hod analyser.

## How intake works

1. **Find and detect** (I1). Paths are walked in sorted order. A file's adapter is chosen by
   extension first, then by content sniffers; JSON is tried as Facebook, Discord, Telegram, then
   Day One and journal JSON. Text, Markdown and HTML found by a directory walk are taken as
   entries only with a date or article signal; a file named on the command line always is.
   `--adapter` overrides detection.
2. **Parse** (I2, E1). Seven chat adapters (WhatsApp, iMessage, Meta, Telegram, Discord, SMS XML,
   generic CSV/TSV/JSONL/plain text) and seven entry adapters (`journal` for Markdown and text,
   `html`, `dayone`, `journal-json`, `wordpress`, `rss`, `atom`). All of them stream; the large
   tests parse 200,000 messages in about 5 MB, and a 3.4 MB WordPress export at a traced peak of
   0.45 MB.
3. **Normalise** (I3). Every timestamp becomes UTC plus a local ISO time in the source's zone.
   Each adapter emits the same 17-field record; an entry is kind `entry`, with the writer as the
   one speaker and the journal or blog as the conversation.
4. **Store** (I4). Records go into `index.sqlite` and per-speaker `.jsonl` / `.txt` logs under
   `sources/<source>/speakers/`. Ids are hashes of the record's content, so re-ingesting the same
   export replaces it in place.
5. **Actors** (I5). `resolve` proposes which speakers across sources are the same person, with
   its evidence, and changes nothing. `actors apply` loads the map you confirm. Entries give no
   identical-message evidence.
6. **Flags** (I6). Flags are attached by the operator to a message or entry, an id range or a
   time range. There are no automatic flags. `context` and `mine` return the surroundings.
7. **Synthesize** (I7). The chosen actors' messages and entries from every source are merged into
   one chronological `sequence.jsonl`; copies of the same message or post from two exports
   collapse into one record that lists both under `provenance`. `--entries include|only|exclude`.
8. **Export** (I8). The sequence is cut into `chunk_NNN.txt` files of at most the character
   budget, with speakers shown as letters and entries as titled paragraphs, and a
   `manifest.json`.
9. **Journal profile** (E2). `stats --journal` gives 19 `journal.*` keys per writer: entries,
   words, quoted words, span, active days, largest gap, per-year counts.

Details: [`index/intake-ingest.md`](index/intake-ingest.md) (I1 to I3),
[`index/intake-output.md`](index/intake-output.md) (I4 to I8) and
[`index/intake-journal.md`](index/intake-journal.md) (E1, E2 and the entry branches).

## How the consistency check works

The registries hold every question in the repository (243 items, 213 with text) and 98 groups
of overlapping questions, each with its relation, direction and the overlap council's ruling:
2 merged (`ask_once`: gender and date of birth), 92 kept (`ask_both`), 4 dropped.

1. **Plan** (C1). `plan` orders the questions for a list of exams and removes the `ask_once`
   duplicates.
2. **Check** (C2). `check` puts every member of a compared group on a 0–1 footing and flags a
   group whose spread reaches its threshold (0.5; 0.67 for `same construct`).
3. **Prompt and explain** (C3). Each flagged divergence carries a prompt that shows both questions
   and both answers, for a short text box; `explain` stores the answer with the divergence.
4. **Observation** (C4). `consistency.*`: the divergences, severity, total and per-exam scores in
   0–1, and the answers derived under `ask_once`. It is one subject-level take, combined across the
   finished sessions (`consistency.comparisons`, a key since 2026-12-12; `extra.sources`), so a later
   session does not hide an earlier one's checks.
5. **Fidelity** (C5, proposed). F_m = C·(0.30R + 0.30K + 0.40Q) per module, with K read from the
   consistency scores; it sets `clarity.*` and the soul-image's emergence stage. It is computed in
   one place (`visualizer.resolver.resolve.gather`, with the symbol binding) and travels in the
   gather, so the insights rank by the same `clarity.<module>` the scene draws with.

Details: [`modules/consistency.md`](modules/consistency.md),
[`audit/overlap-council/resolution.md`](audit/overlap-council/resolution.md),
[`visualizer/clarity-and-scene.md`](visualizer/clarity-and-scene.md) §2.

## The tree ruling: how values reach the outputs

Each module writes only its own namespace in the Universal Profile (the vessels). The upper
stations (Keter, Da'at, Chokhmah, Binah, Chesed, Gevurah) descend to the **Tiferet relay**, which
forwards every namespace intact beside `borderline.*`, then on Resh to Yesod. Netzach (`soir.*`)
comes down Tzadi and Hod (`babylonian.*`, `intake.*`, `journal.*`) down Qof. The **Yesod gather** collects them
with Anima/Animus and the active symbols, applies the as-of date and the module gates, and records
each key's route. It is Malkhut's only inlet (Tav): every scene namespace, the write-up and
insights read module values only from it. An output may read a vessel directly only for
provenance (station, route, `observed_at`, confidence and the like). Clarity, gates and the sky
pass as surrounding light and set no figure-shaping parameter. `modules/descent` implements the
relay and the gather (`descend()`); the insights engine, the write-up and the resolver read values
only through it, and all three call it the same way: `visualizer.resolver.resolve.gather()` runs the
symbol binding and Da'at once and hands their `symbol.active` and `clarity.*` to `descend()`.

Data moves forward only. Each fact has one place it is computed, at the stage where its inputs are
settled, and later stages read it: `subject.*` is written once by "About you" (Keter); the SOI-R norm
position is worked out on Tzadi from Netzach's answers and the About you facts the take points to (T8), and the gather carries it as keys; score ranges and
cut points are defined by the scorers and read by the insights and the clarity tables; fidelity is
Da'at's. Details: [`audit/data-chain/review.md`](audit/data-chain/review.md).

Details: [`audit/council/resolution.md`](audit/council/resolution.md) §4.4 and §5;
`python3 modules/structure/audit.py`.

## What the output is

**Chat and journal intake.**

| Artefact | Contents |
| --- | --- |
| `chunk_NNN.txt` | Header line, `## YYYY-MM-DD Ddd` day headers, then `HH:MM A: text / [reaction by B]` lines; entries as titled paragraphs. Actor names never appear. |
| `manifest.json` | Options, seed, coverage, reaction and entry counts, per-chunk days and UTC range, and the only letter-to-actor mapping. The profile store ingests it as the `intake.*` observation. |
| `synth/<name>/sequence.jsonl` | Merged, de-duplicated stream of messages and entries with provenance. |
| `synth/<name>/report.json` | Per-source counts, duplicates, gaps and overlaps. |
| `sources/<src>/speakers/<speaker>.jsonl`, `.txt` | One speaker's records per source. |
| `index.sqlite` | Messages, entries, speakers, conversations, flags, actor map. |
| `stats --journal` | 19 `journal.*` keys per writer; the profile store ingests them. |

The Hod analyser that would read the content of the sequence (`intake.content.*`) is specified
(architecture council §5) and not built.

**Consistency.** The `consistency.*` observation (divergences with a follow-up prompt each,
severity, total and per-exam scores in 0-1) and the question plan.

**Scorers.** One `modules.<module>` entry each in the profile format
(`modules/visualizer/schema/profile.schema.json`): `observation`, `values`, `key_meta`,
`history`, `extra`. Details: `docs/modules/*-scorer.md`.

**Universal Profile store.** SQLite (Postgres DDL available): every observation kept, never
merged; `export --as-of` gives a snapshot in the profile format. Details:
[`modules/profile.md`](modules/profile.md).

**Descent.** `descend(snapshot)` gives the gathered view every output reads: values after the
as-of step and the gates, each with its station and route, the `measure` scale fields (with the
SOI-R take's scale fields), earlier takes and provenance. The outputs call it through
`visualizer.resolver.resolve.gather()`, which adds Da'at's `clarity.*` and `symbol.active`. Details: [`audit/architecture-council/resolution.md`](audit/architecture-council/resolution.md) §2.

**Insights.** JSON for the UI and Markdown for the write-up: 190 rules (80 sourced, 110 proposed)
in five groups (now, pattern, relationship, timing, next step), each fired insight with its
inputs, routes, strength, fidelity (Da'at's, from the gather) and rank. The subject's text shows no scores; a threshold is
named only where crossing it matters; dates, periods and dasha lords are exact. A marked
self-harm item is raised in the analysis, with no card. 7 rules wait on values no module
produces (`modules/insights.md` 11.4). It writes `insights.*` back to the profile.

**Write-up.** A narrative per module and for the whole profile, in JSON, Markdown and HTML, with
no scores. Details: [`modules/writeup.md`](modules/writeup.md).

**Soul-image.** The resolver turns a gathered snapshot into `scene.json` by applying the maps in
order (clarity, sky, metal, form, motion, familiar, clarity compose, style); the WebGL renderer
draws it in the PS1 / Valheim style, the figure emerging through six clarity stages from membrane
to manifest. Details: [`visualizer/resolver.md`](visualizer/resolver.md), [`visualizer/`](visualizer/).

**Jyotish engine.** A JSON result with the `jyotish.*` profile keys (lagna, Moon sign, janma
nakshatra, every position, the running maha / antar / pratyantar dasha, Sade Sati phase, Dhaiya),
the dated period lists, the birth sky's frame (MC, RAMC, ecliptic tilt) and the ecliptic
latitudes. Details: [`modules/jyotish.md`](modules/jyotish.md),
[`index/jyotish-and-tools.md`](index/jyotish-and-tools.md).

**Exam runner backend.** HTTP JSON API: sign-in, birth data, exam sessions, the profile screen
(modules and dates, no values), the insights and write-up screens (words only) and the JSON
export (with the scores). Details: [`modules/server.md`](modules/server.md).

**AstroFAIT armillary.** `build.sh` builds a headless Astrolog from AstroFAIT, kept as a system module
(`modules/astrofait/`). For each subject the server runs it on their birth data (`chart_sphere.py`: the chart
sphere, `-XX -X3`, sidereal Lahiri, whole signs), converts the wireframe with `dw2json.py`, caches the
result per birth and serves it as `scene.armillary`, with Astrolog's own sign and graha glyphs read
from its turtle strings (`glyphs.py`, `scene.armillary.glyphs`); the renderer draws it as the dome of
the firmament, the chart sphere seen from inside vaulting over the whole sky, rings red by day and
gold by night and glyphs in Astrolog's colours, beside the Moon and the Eye-moon
(`style.sky_bodies`), under a sky whose hour is the real one (`scene.sky.observer`,
`style.time_of_day`). `render.sh` renders the catalogue of Astrolog's charts; `armillary.html` is the
first prototype page. Details: [`visualizer/astrofait-render.md`](visualizer/astrofait-render.md),
[`visualizer/style.md`](visualizer/style.md) 7.

**UI prototype.** Every screen of the Frutiger Aero design as a static page, with content
generated from the repository by `ui/prototype/build_data.py`. Details:
[`ui/frutiger-aero.md`](ui/frutiger-aero.md).

## Where to tune each stage

The highest-effect points per stage. The full tables are in the index and module documents.

| Stage | What to tune | Where | Now |
| --- | --- | --- | --- |
| I1 | Detection order; forced adapter | `modules/intake/adapters/__init__.py:67-124`; `--adapter` | extension, then sniffers |
| I2 | WhatsApp day-first vs month-first | `modules/intake/adapters/whatsapp.py:45-62`; `--date-order` | inferred from the file |
| I2 | Sender and system-line patterns | `whatsapp.py:20`, `imessage.py:19-25` | English wording, am/pm |
| I2 | Generic column guesses | `generic.py:20-29`; `--col-*`, `--time-format` | header-name lists |
| I3 | Source time zone | `--tz`; `core.py:73-76` | one zone per source |
| I3 | Epoch unit thresholds; loose date formats | `core.py:143-146`, `core.py:161-165` | 1e11 splits s from ms; slash dates month-first |
| I4 | Message id inputs | `store.py:117-118` | source, conversation, UTC time, identity, kind, text, reaction |
| I5 | Evidence window, minimum shared messages, minimum length | `--window`, `--min-shared`, `actors.py:193` | 180 s, 2, 8 characters |
| I6 | Context width | `-n`, `--minutes`, `--scope` | 10 messages, same conversation |
| I7 | Dedup window; preferred source; text normalisation; entries | `--dedup-window`, `--prefer`, `core.py:184-194`, `--entries` | 120 s; none; include |
| I8 | Chunk budget; day boundary; label seed; entry line breaks | `--budget`, `--day-offset`, `--seed`, `--entry-breaks` | 235,000 characters; 5 h; space |
| E1 | Entry split | `--entry-split`; `adapters/journal.py:117-160` | auto |
| E1 | Date-only hour; default writer | `adapters/entries.py:24`, `:28` | 12; `Me` |
| E1 | Written date language and numeric order | `adapters/entries.py:30-38`, `:111-114` | English; >12 rule, `/` month-first, `.` day-first |
| E1 | Walk signals; HTML scope and exclusions | `adapters/journal.py:53-64`, `:304-305`; `entries.py:407-417`, `:609-615` | date / article signals; article, main, body |
| E1 | Drafts, authors, post types | `--include-drafts`, `--only-author`, `--author`, `--post-types` | published only; `post` |
| E2 | Word rule | `adapters/entries.py:322` | `\w+` with internal apostrophes and hyphens |
| C2 | Flag thresholds; relation weights | `modules/consistency/config.py:6-17` | 0.5, same construct 0.67; weights 1.0 / 0.5 |
| C2 | RAADS-R footings | `config.py:25-36` | now, young, both, lifetime, scored |
| C1 | Overlap groups and decisions | `modules/consistency/registry/overlaps.json` | 98 groups: 2 ask_once, 92 ask_both, 4 dropped |
| C5 | Fidelity formula; importance weights | `docs/visualizer/clarity-and-scene.md` §2; `maps/clarity.json` tables | F_m = C·(0.30R + 0.30K + 0.40Q); PAS 0.173 … journal 0.077, AACS 0.04; cross-checks counted once |
| J1 | Zone and DST handling; time resolution | `modules/jyotish/jyotish.py` `parse_tz`, `resolve_local` | IANA zone or UTC±HH:MM; gaps and overlaps refused unless an offset is given; minutes |
| J2 | Ayanamsa; house system; ephemeris range | `drv.cpp:26`, `drv.cpp:38`, `--ephe` | Lahiri; whole sign; 1800-2399 |
| J3 | Node choice | `jyotish.py:50` | Ketu = mean node + 180 |
| J4 | Year length; dasha sequence | `jyotish.py:39-40` | 365.25 days; Vimshottari 120 |
| J5 | Scan length and step; phase map; merge gap | `jyotish.py:81-94` | birth + 90 y; 1 day; 400 days |
| A1 | Chart conventions; cache; glyphs; dome look | `modules/visualizer/astrofait/chart_sphere.py` (`CHART_FLAGS`, `OBJECTS`, `FORMAT`); `MC_SPHERE_CACHE`; `glyphs.py` (`OBJECTS`, the hi-res tables first); `maps/style.json` `style.armillary`, `style.sky_bodies` | sidereal Lahiri, whole signs, grahas, mean nodes, Asc, MC; one file per birth; Astrolog's szDrawSign2 / szDrawObjectDef2 glyphs; red #b3261e by day, gold #e8b44a by night, dome radius 3000, opacity 0.32 by day and 0.6 at night |
| M1 | Normal Level formula; threshold charts; PASQ key | `docs/modules/pas.md`, `modules/pas/`, `modules/instruments/pasq_key.json` | NL29; deviations -6 to +3; PASQ cut n ≥ 8 of 20, Basic u 0-5 / o 6 / c 7-12 (probed) |
| M2 | Reverse-scored items; split definition | `docs/modules/qcae.md` | 17, 24, 25, 27; two definitions |
| M3 | Cut points; normative item list | `modules/raadsr/key.py` (`CUT`, read by the insights thresholds and the clarity tables); `docs/modules/raads-r.md` | total 65; 31 / 15 / 4 / 16 |
| M4 | Sum or average; 9- or 5-point version | `modules/soir/config.py`, `rulings.json` | average, 9-point (council, proposed) |
| M5 | Routing order; polarity scale and neutral band | `modules/anima_animus/config.py`, `rulings.json` | C1 attitude, C2 eros first; TMF 7-point, band 3.5-4.5 (council, proposed) |
| M6 | Feed switches; coordinate formula and weights | `modules/borderline/data/`, `rulings.json` | 9 descending feeds on / fixed / off (13 before VISION statement 17); weighted mean 0-1 (council, proposed; weights unchanged, feeds_mean over the descending feeds) |
| M7 | 0-1 readings the coordinate reads | `modules/pas/signals.py`, `modules/raadsr/signals.py`, `modules/qcae/signals.py` | level and primitive strengths, compensation-state and digit-symbol weights (moved from Borderline's params, unchanged); RAADS-R 0.5 at the cut |
| DI | Item banks | `modules/instruments/*.json` | drafts without validation |
| R, G | Routes per station; gates and as-of date | `modules/structure/tree.json` `ruling.routes`; `audit/council/resolution.md` §4.4 | relay via Bet, Chet, Yod, Lamed, Nun, then Resh; Tzadi; Qof |
| O1 | Resolver order | `docs/visualizer/clarity-and-scene.md` §6.1 | clarity, sky, metal, form, motion, familiar, compose, style |
| O1 | Map parameters and tables; emergence bands | `modules/visualizer/maps/*.json`; `maps/clarity.json` | every number proposed; stages from 0, 0.10, 0.25, 0.45, 0.65, 0.85 |
| O3 | Ranking | `modules/insights/engine.py` `key_fidelity`, `STATUS_WEIGHT` | rank = strength × Da'at's fidelity (geometric mean over the keys read; 0.7 when none is measured) × status; proposed 0.85 |
| O3 | Named thresholds; disclosure | `modules/insights/rules/thresholds.json`; `threshold_disclosure` | documented cuts; 13 proposed cuts (insights.md 11.4); windows 30 / 730 days; 21 rules may name a threshold |
| P | Axes, retest intervals, default confidence per module | `modules/profile/uprofile/registry/axes.json` | 360 axes (288 before 2026-12-12: 91 readings registered from the takes' `extra`, 19 Borderline copies and moved keys removed); narrow typed rows; no tested value outside the registry (VISION statement 15) |
| X | Geocoder; time zone provider | `server/examrunner/config.py`, `MC_GEOCODER`, `MC_TIMEZONE` | local GeoNames cities1000; Nominatim and Google as fallbacks |

## Open points

From [`TODO.md`](../TODO.md), where each line points to its detail.

- **Tree of Life:** decisions 4-9 (inputs below Keter, the 12 empty paths, Rahu / Ketu as the
  Teli, the Sefer Yetzirah lexicon tradition, partzufim, amending `OBJECTIVE.md` §4-5).
- **Rulings to ratify:** the decisions council's (overlaps, polarity, SOI-R, the Borderline
  coordinate weights, the fidelity formula, key names) and the 13 insight thresholds set in the
  review, all proposed.
- **Scorers and store:** the points each scorer document lists for the owner; the observer
  polarity invite; RAADS-R cover fields in `extra` (answers and the copies of `subject.*` the take
  was given; provenance). `qcae.perspective_taking_stability`, the Jyotish frame and every other
  reading that was in a take's `extra` are profile keys since 2026-12-12 (VISION statement 15); the
  derived values inside one module that remain are listed for a separate reduction pass (statement 19).
- **AACS weight:** `aacs` has a Da'at vessel with importance weight 0.04, set on 2026-12-12 on
  the owner's instruction (VISION statement 14).
- **Module values still missing:** PAS indirect assessment, journal and chat content
  analysis (the Hod analyser); instruments the runner does not administer (LPFS-BF, PID-5-BF, ITQ,
  the state screeners).
- **GitHub:** Pages is off until switched on in the repository settings; `pages.yml` runs on
  `workflow_dispatch`. The renderer's headless check is not a CI step.

## Index documents

| Document | Covers |
| --- | --- |
| [`index/intake-ingest.md`](index/intake-ingest.md) | Detection, the seven chat adapters, the normalized record, time handling, streaming |
| [`index/intake-output.md`](index/intake-output.md) | CLI, actors, storage layout, flags, synthesis, export artefacts and schemas |
| [`index/intake-journal.md`](index/intake-journal.md) | The seven entry adapters, the entry record, entry synthesis and export, `journal.*` |
| [`index/jyotish-and-tools.md`](index/jyotish-and-tools.md) | Jyotish build, inputs, computation, output keys; `tools/pasf_kb.py` |
| [`index/dimensions.md`](index/dimensions.md) | Objective, module catalogue, scoring per module, cross-module feeds, open questions |
| [`modules/consistency.md`](modules/consistency.md) | Registries, footing, divergence, prompts, `consistency.*`, council rulings |
| [`modules/insights.md`](modules/insights.md) | Rule format, condition language, ranking, `insights.*`, disclosure, rule catalogue, module values still missing |
| [`modules/profile.md`](modules/profile.md) | The Universal Profile store: registry, ingest, export, CLI |
| [`modules/server.md`](modules/server.md) | The exam runner backend: accounts, birth data and geocoding, exams, pipeline, outputs |
| [`modules/writeup.md`](modules/writeup.md) | The write-up engine and its templates |
| [`modules/exams.md`](modules/exams.md) | Exam definitions built from the registries and instruments |
| [`modules/*-scorer.md`](modules/) | One page per scorer: PAS, QCAE, RAADS-R, SOI-R, Anima / Animus, AACS (`aacs.md`), Borderline |
| [`visualizer/resolver.md`](visualizer/resolver.md) | The resolver and the WebGL renderer |
| [`audit/architecture-council/resolution.md`](audit/architecture-council/resolution.md) | The relay and the gather as software; the Hod analyser |
| [`audit/decisions-council/resolution.md`](audit/decisions-council/resolution.md) | Formulas, polarity, key names; all proposed |
| [`audit/council/resolution.md`](audit/council/resolution.md) | Tree of Life stations, the 22 Ari paths, the read / write rule for outputs |
| [`audit/overlap-council/resolution.md`](audit/overlap-council/resolution.md) | Overlap council reconciliation and open overlap decisions |
| [`visualizer/`](visualizer/) | Clarity and the scene contract; skybox, metals, forms, motion, familiar, style; AstroFAIT render |
| [`instruments/`](instruments/) | Draft Jungian, Borderline and PAS instruments |
| [`ui/frutiger-aero.md`](ui/frutiger-aero.md) | UI design system and the prototype |
