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
documents), **not yet built**.

| Part | Station | Location | Status |
| --- | --- | --- | --- |
| Chat intake | Hod | `modules/intake/` | Code, tested: 48 tests in CI. |
| Journal and blog intake | Hod | `modules/intake/adapters/{entries,journal,feeds}.py` | Code, tested: 35 tests in CI. The `journal.*` keys from `stats --journal` have no reader yet. |
| Consistency checker | Da'at | `modules/consistency/` | Code, tested: 68 tests in CI. Registries are data; the overlap council's rulings are applied. |
| Fidelity metric | Da'at | `docs/visualizer/clarity-and-scene.md` §2, `maps/clarity.json` | Data / spec: proposed formula; computed by the resolver, which is not built. |
| Jyotish engine | Chokhmah | `modules/jyotish/` | Code, not tested in CI. Builds and runs once the AstroFAIT source and ephemeris files are supplied; the repo neither includes nor fetches them. |
| PASF knowledgebase builder | Binah | `tools/pasf_kb.py` | Code, not tested in CI. Run here only on a synthetic mirror. |
| PAS, QCAE, RAADS-R, SOI-R, Anima/Animus, Borderline | Binah, Chesed, Gevurah, Netzach, Yesod, Tiferet | `docs/modules/*.md` | Spec. Scorers not yet built. |
| Draft instruments | feed Binah, Tiferet, Yesod | `modules/instruments/`, `docs/instruments/*.md` | Data: 68 Jungian and 73 Borderline / PAS items, drafts without validation. |
| Exam runner backend | | prototype exam screens | Not yet built. |
| Universal Profile | the vessels | `modules/visualizer/schema/profile.schema.json` | Schema is data; the assembler is not yet built. |
| Tree of Life structure | all | `modules/structure/tree.json`, `audit.py` | `tree.json` is data; `audit.py` is code, run in CI (no unit tests). |
| Tiferet relay, Yesod gather | Tiferet, Yesod | `docs/audit/council/resolution.md` §4.4 | Not yet built. |
| Symbol lexicon | the letters | `modules/symbols/` | Data. |
| Visualizer maps, schemas, samples | Malkhut | `modules/visualizer/{maps,schema,samples}/` | Data / spec. CI validates the samples against the profile schema. |
| Shaders | Malkhut | `modules/visualizer/shaders/` | Data (GLSL). Compiled in headless Chromium by hand, not in CI. |
| Visualizer resolver, renderer | Malkhut | `docs/visualizer/clarity-and-scene.md` §6, `docs/visualizer/style.md` | Not yet built. |
| AstroFAIT armillary render | Malkhut (surround) | `modules/visualizer/astrofait/` | Code, not tested in CI. Prototype; needs a local Astrolog build. |
| Insights engine | Malkhut | `modules/insights/` | Code, tested: 64 tests and `insights check` in CI. |
| Write-up engine | Malkhut | | Not yet built. |
| Frutiger Aero UI prototype | | `ui/prototype/` | Code, not tested in CI. Static, opens from disk. |
| CI | | `.github/workflows/ci.yml` | On push, pull request and manual run: intake, consistency and insights tests; insights rule check; tree audit; samples against the profile schema; every JSON file parses. |

## Flow

Solid arrows are data that moves in code today. Dashed arrows are connections the documents
declare. Green boxes are code (a dashed green border: not tested in CI), grey dashed boxes are
data or specification, orange dotted boxes are not yet built.

```mermaid
flowchart TD
  subgraph KETER["Keter: subject.* inputs"]
    direction LR
    X0(["Chat exports"])
    X1(["Journal entries, blog posts"])
    A0(["Answers and test scores"])
    B0(["Birth data"])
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
    AT["Analysis tool: named, not specified"]
    I1 --> I2
    I1 --> E1
    I2 --> I3
    E1 --> I3
    I3 --> I4 --> I5 --> I6 --> I7 --> I8
    I4 --> E2
    I8 -.-> AT
  end

  subgraph DAAT["Da'at: consistency and fidelity"]
    direction TB
    REG[("Item and overlap registries: 243 items, 98 groups")]
    C1["C1 Plan question order, ask_once"]
    C2["C2 Check divergences"]
    C3["C3 Follow-up prompt, explain"]
    C4["C4 consistency.* observation"]
    C5["C5 Fidelity F_m, proposed formula"]
    REG --> C1
    C2 --> C3 --> C4
    C4 -.-> C5
  end

  subgraph MODS["Measurement modules (spec; scorers not built)"]
    direction TB
    DI["DI Draft instruments: 68 Jungian, 73 Borderline / PAS items"]
    XR["XR Exam runner backend"]
    M1["M1 PAS · Binah"]
    M2["M2 QCAE · Chesed"]
    M3["M3 RAADS-R · Gevurah"]
    M4["M4 SOI-R · Netzach"]
    M5["M5 Anima / Animus · Yesod"]
    M6["M6 Borderline composite · Tiferet"]
    DI -.-> XR
    XR -.-> M1 & M2 & M3 & M4 & M5
    M1 & M2 & M3 & M4 & M5 -.-> M6
  end

  subgraph JY["Chokhmah: Jyotish engine (code, no tests in CI)"]
    direction TB
    J1["J1 Local time to UTC to Julian Day"]
    J2["J2 Ephemeris driver, Lahiri sidereal"]
    J3["J3 Point table"]
    J4["J4 Vimshottari dasha"]
    J5["J5 Saturn scan: Sade Sati, Dhaiya"]
    J6["J6 jyotish.* profile, 19 keys"]
    J1 --> J2 --> J3 --> J4 --> J5 --> J6
  end

  X0 --> I1
  X1 --> I1
  A0 -.-> XR
  B0 --> J1
  C1 -.-> XR
  XR -.->|"answers"| C2
  J6 -.->|"dasha, Sade Sati phase"| M6

  P[("P Universal Profile: the vessels, one namespace per station")]
  E2 -.->|"no reader yet"| P
  AT -.->|"no intake.* namespace"| P
  C5 -.-> P
  M6 -.-> P
  J6 -.-> P

  LX["L Symbol lexicon: the letters"]
  R["R Tiferet relay"]
  G["G Yesod gather: Malkhut's only inlet"]
  P -.->|"Keter, Da'at, Chokhmah, Binah, Chesed, Gevurah"| R
  R -.->|"Resh"| G
  P -.->|"Hod: Qof"| G
  P -.->|"Netzach: Tzadi"| G
  LX -.->|"active symbols"| G

  subgraph MALKHUT["Malkhut: outputs"]
    direction TB
    subgraph VIS["O1 Soul-image: resolver to scene.json"]
      direction LR
      V1["clarity"] -.-> V2["sky"] -.-> V3["metal"] -.-> V4["form"] -.-> V5["motion"] -.-> V6["familiar"] -.-> V7["clarity compose"] -.-> V8["style"]
    end
    RN["Renderer: WebGL, PS1 / Valheim style"]
    SH["Shaders and schemas"]
    A1["A1 AstroFAIT armillary prototype"]
    O3["O3 Insights engine: 174 rules (code, 64 tests)"]
    O2["O2 Write-up engine"]
    V8 -.->|"scene.json"| RN
    SH -.-> RN
    O3 -.->|"Markdown"| O2
  end

  G -.->|"Tav"| V1
  G -.->|"Tav"| O3
  U["U Frutiger Aero UI prototype"]
  O3 -->|"build_data.py"| U
  RN -.-> U
  O2 -.-> U

  classDef io fill:#e8e6f7,stroke:#c9cde0
  classDef code fill:#dff0ea,stroke:#1f7a63
  classDef codent fill:#dff0ea,stroke:#1f7a63,stroke-dasharray:6 3
  classDef spec fill:#ffffff,stroke:#5d6282,stroke-dasharray:6 4
  classDef todo fill:#ffffff,stroke:#b4530f,stroke-dasharray:2 4
  class X0,X1,A0,B0 io
  class I1,I2,E1,I3,I4,I5,I6,I7,I8,E2,C1,C2,C3,C4,O3 code
  class J1,J2,J3,J4,J5,J6,A1,U codent
  class REG,C5,DI,M1,M2,M3,M4,M5,M6,LX,V1,V2,V3,V4,V5,V6,V7,V8,SH spec
  class AT,XR,P,R,G,RN,O2 todo
```

The resolver is not built, so the eight map steps are drawn dashed; the maps themselves
(`modules/visualizer/maps/*.json`) are data. Insights and the UI prototype read profile snapshots
directly today, because the gather is not built.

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
   0–1, and the answers derived under `ask_once`.
5. **Fidelity** (C5, proposed). F_m = C·(0.30R + 0.30K + 0.40Q) per module, with K read from the
   consistency scores; it sets `clarity.*` and the soul-image's emergence stage.

Details: [`modules/consistency.md`](modules/consistency.md),
[`audit/overlap-council/resolution.md`](audit/overlap-council/resolution.md),
[`visualizer/clarity-and-scene.md`](visualizer/clarity-and-scene.md) §2.

## The tree ruling: how values reach the outputs

Each module writes only its own namespace in the Universal Profile (the vessels). The upper
stations (Keter, Da'at, Chokhmah, Binah, Chesed, Gevurah) descend to the **Tiferet relay**, which
forwards every namespace intact beside `borderline.*`, then on Resh to Yesod. Netzach (`soir.*`)
comes down Tzadi and Hod (`intake.*`, `journal.*`) down Qof. The **Yesod gather** collects them
with Anima/Animus and the active symbols, applies the as-of date and the module gates, and records
each key's route. It is Malkhut's only inlet (Tav): every scene namespace, the write-up and
insights read module values only from it. An output may read a vessel directly only for
provenance (station, route, `observed_at`, confidence and the like). Clarity, gates and the sky
pass as surrounding light and set no figure-shaping parameter. The tree audit counts 51 reads into
Malkhut that bypass Yesod today.

Details: [`audit/council/resolution.md`](audit/council/resolution.md) §4.4 and §5;
`python3 modules/structure/audit.py`.

## What the output is

**Chat and journal intake, today**

| Artefact | Contents |
| --- | --- |
| `chunk_NNN.txt` | Header line, `## YYYY-MM-DD Ddd` day headers, then `HH:MM A: text / [reaction by B]` lines; entries as titled paragraphs. Actor names never appear. |
| `manifest.json` | Options, seed, coverage, reaction and entry counts, per-chunk days and UTC range, and the only letter-to-actor mapping. |
| `synth/<name>/sequence.jsonl` | Merged, de-duplicated stream of messages and entries with provenance. |
| `synth/<name>/report.json` | Per-source counts, duplicates, gaps and overlaps. |
| `sources/<src>/speakers/<speaker>.jsonl`, `.txt` | One speaker's records per source. |
| `index.sqlite` | Messages, entries, speakers, conversations, flags, actor map. |
| `stats --journal` | 19 `journal.*` keys per writer. |

Nothing outside `modules/intake/` reads these. The documents say the sequence is "fed into the
analysis tool", which is not specified, and the profile has no `intake.*` namespace.

**Consistency, today.** The `consistency.*` observation above, plus the question plan.

**Insights, today.** JSON for the UI and Markdown for the write-up: 174 rules (76 sourced,
98 proposed) in five groups (now, pattern, relationship, timing, next step), each fired insight
with its inputs, strength, fidelity and rank. The subject's text shows no scores; a threshold is
named only where crossing it matters; dates, periods and dasha lords are exact. 39 rules wait on
module values that do not exist yet. It writes `insights.*` back to the profile. Details:
[`modules/insights.md`](modules/insights.md).

**Jyotish engine, today.** A JSON result and printed summary carrying 19 `jyotish.*` profile
keys: ayanamsa, lagna, Moon sign, janma nakshatra, the running maha / antar / pratyantar dasha,
Sade Sati cycles and Saturn's status now. Details:
[`index/jyotish-and-tools.md`](index/jyotish-and-tools.md).

**AstroFAIT armillary, today.** `render.sh` builds a headless Astrolog from an external AstroFAIT
checkout and renders its charts; `dw2json.py` converts the chart sphere to JSON;
`armillary.html` draws it as a WebGL2 line armillary around a placeholder soul. Details:
[`visualizer/astrofait-render.md`](visualizer/astrofait-render.md).

**UI prototype, today.** Every screen of the Frutiger Aero design as a static page, with content
generated from the repository by `ui/prototype/build_data.py` (exam items, overlaps, the sample
profiles, the insights engine's output). Details: [`ui/frutiger-aero.md`](ui/frutiger-aero.md).

**The finished system, as specified.** The resolver turns a profile snapshot into `scene.json`
by applying the maps in order (clarity, sky, metal, form, motion, familiar, clarity compose,
style); a WebGL renderer draws it in the PS1 / Valheim style with the shaders, the familiar and
the Jyotish skybox, the figure emerging through six clarity stages from membrane to manifest. A
write-up gives a narrative per module and for the whole profile. Details:
[`visualizer/`](visualizer/), [`index/dimensions.md`](index/dimensions.md).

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
| C5 | Fidelity formula; importance weights | `docs/visualizer/clarity-and-scene.md` §2; `maps/clarity.json` tables | F_m = C·(0.30R + 0.30K + 0.40Q); PAS 0.18 … journal 0.08 |
| J1 | Zone and DST handling; time resolution | `modules/jyotish/jyotish.py:110-126` | minutes; gaps and overlaps rejected |
| J2 | Ayanamsa; house system; ephemeris range | `drv.cpp:22`, `drv.cpp:34`, `--ephe` | Lahiri; whole sign; 1800-2399 |
| J3 | Node choice | `jyotish.py:50` | Ketu = mean node + 180 |
| J4 | Year length; dasha sequence | `jyotish.py:39-40` | 365.25 days; Vimshottari 120 |
| J5 | Scan length and step; phase map; merge gap | `jyotish.py:81-94` | birth + 90 y; 1 day; 400 days |
| A1 | Chart and view | `modules/visualizer/astrofait/render.sh`, `armillary.html` | example chart; `?src=` loads another |
| M1 | Normal Level formula; threshold charts | `docs/modules/pas.md` | NL29; deviations -6 to +3 |
| M2 | Reverse-scored items; split definition | `docs/modules/qcae.md` | 17, 24, 25, 27; two definitions |
| M3 | Cut points; normative item list | `docs/modules/raads-r.md` | total 65; 31 / 15 / 4 / 16 |
| M4 | Sum or average; 9- or 5-point version | `docs/modules/soi-r.md` | not chosen |
| M5 | Routing rules; neutral band; attraction threshold | `docs/modules/anima-animus.md` | C1, C2 pending; band and threshold unset |
| M6 | Feed switches; coordinate formula and weights | `docs/modules/borderline.md:164-176` | 13 feeds; formula not defined |
| DI | Item banks | `modules/instruments/*.json` | drafts without validation |
| R, G | Routes per station; gates and as-of date | `modules/structure/tree.json` `ruling.routes`; `audit/council/resolution.md` §4.4 | relay via Bet, Chet, Yod, Lamed, Nun, then Resh; Tzadi; Qof |
| O1 | Resolver order | `docs/visualizer/clarity-and-scene.md` §6.1 | clarity, sky, metal, form, motion, familiar, compose, style |
| O1 | Map parameters and tables; emergence bands | `modules/visualizer/maps/*.json`; `maps/clarity.json` | every number proposed; stages from 0, 0.10, 0.25, 0.45, 0.65, 0.85 |
| O3 | Ranking | `modules/insights/engine.py:19-22` | confidence 0.7 when unrecorded; retakes 0.8 + 0.1 each; proposed 0.85 |
| O3 | Named thresholds; disclosure | `modules/insights/rules/thresholds.json`; `threshold_disclosure` | documented cuts; windows 30 / 730 days; 21 rules may name a threshold |

## Open points

From [`TODO.md`](../TODO.md), where each line points to its detail.

**Licensing and access**

- Swiss Ephemeris licence (AGPL or the paid professional licence); Astrolog is GPL v2+. The repo
  has no LICENSE file.
- PASQ scoring keys and item-text permission from PASF; a PAI-BOR licence or the free
  alternatives drafted; an SL-TDI licence or replacement.

**Structure (Tree of Life)**

- Ratify the Ari station table, the derived path letters and the four worlds as pipeline stages.
- Route the inputs below Keter via Bet to Tiferet, or leave them off-path; adopt or reject feeds
  for the 12 empty paths.
- Rahu / Ketu as the Teli; the proposed Sefer Yetzirah lexicon tradition; Partzufim mapping;
  amend `OBJECTIVE.md` §4–5 and `docs/modules/symbols.md`.

**Exams and overlaps**

- Overlap decisions left open: three split-response merges, four merges only the psychometric
  member proposed, five contested keeps, one drop, five relation corrections, PASQ 57's time frame.
- TMF 11-point to 7-point; AACS wordings, norms and sign convention; anima routing rules C1 and
  C2; self- or observer-rated polarity.
- SOI-R sum or average; the borderline coordinate formula, weights and range; the fidelity
  formula; how the app responds to positive answers on self-harm items.
- `OBJECTIVE.md` and the module documents disagree on the anima axes, the QCAE split, a RAADS-R
  "structure" subscale and the number of Bollas constructs (7 vs 9).
- Key names: the proposed keys, and journal keys that disagree (`journal.word_count` against
  `journal.words` / `entries_count`).

**Display and product**

- Whether profile JSON exports follow the no-scores rule; the prototype's word and pearl bands.
- Consent and retention terms, accounts, the observer flow; a geocoding service for birth place.
- The chat intake consumer (the analysis tool) and an `intake.*` namespace.
- `docs/modules/intake.md` against the code: minimum length, Facebook reaction time, bracketed
  timestamps.

**Modules to code**

- Module scorers: PAS, QCAE, RAADS-R, SOI-R, Anima / Animus, Borderline.
- Universal Profile assembler; the Tiferet relay and Yesod gather (51 reads into Malkhut bypass
  Yesod today).
- Visualizer resolver and renderer; write-up engine; exam runner backend.
- Jyotish driver outputs (RAMC/MC, planetary latitudes); the AstroFAIT widget; instrument item
  banks into exams.
- 39 insight rules wait on module values that do not exist yet.

## Index documents

| Document | Covers |
| --- | --- |
| [`index/intake-ingest.md`](index/intake-ingest.md) | Detection, the seven chat adapters, the normalized record, time handling, streaming |
| [`index/intake-output.md`](index/intake-output.md) | CLI, actors, storage layout, flags, synthesis, export artefacts and schemas |
| [`index/intake-journal.md`](index/intake-journal.md) | The seven entry adapters, the entry record, entry synthesis and export, `journal.*` |
| [`index/jyotish-and-tools.md`](index/jyotish-and-tools.md) | Jyotish build, inputs, computation, output keys; `tools/pasf_kb.py` |
| [`index/dimensions.md`](index/dimensions.md) | Objective, module catalogue, scoring per module, cross-module feeds, open questions |
| [`modules/consistency.md`](modules/consistency.md) | Registries, footing, divergence, prompts, `consistency.*`, council rulings |
| [`modules/insights.md`](modules/insights.md) | Rule format, condition language, ranking, `insights.*`, disclosure, rule catalogue |
| [`audit/council/resolution.md`](audit/council/resolution.md) | Tree of Life stations, the 22 Ari paths, the read / write rule for outputs |
| [`audit/overlap-council/resolution.md`](audit/overlap-council/resolution.md) | Overlap council reconciliation and open overlap decisions |
| [`visualizer/`](visualizer/) | Clarity and the scene contract; skybox, metals, forms, motion, familiar, style; AstroFAIT render |
| [`instruments/`](instruments/) | Draft Jungian, Borderline and PAS instruments |
| [`ui/frutiger-aero.md`](ui/frutiger-aero.md) | UI design system and the prototype |
