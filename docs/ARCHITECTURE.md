# Architecture and project index

A map of what exists in this repository, how input enters, what each stage produces, and where
each stage can be tuned. The detail, with a file and line for every claim, is in the four index
documents under [`docs/index/`](index/). A drawn version of the chart below is in
[`docs/system-map.html`](system-map.html).

## Status at a glance

| Part | Location | Status |
| --- | --- | --- |
| Chat intake | `modules/intake/` | Code. 48 tests pass. |
| Jyotish engine | `modules/jyotish/` | Code. Builds and runs once the AstroFAIT source and ephemeris files are supplied; the repo neither includes nor fetches them. |
| PASF knowledgebase builder | `tools/pasf_kb.py` | Code. Run here only on a synthetic mirror. |
| PAS, QCAE, RAADS-R, SOI-R, Anima/Animus, Borderline | `docs/modules/*.md` | Specification only. |
| Universal Profile, soul-image visualizer, write-up engine | `docs/OBJECTIVE.md` | Specification only. |

## Flow

Solid arrows are data that moves in code today. Dashed arrows are connections the documents
declare.

```mermaid
flowchart TD
  subgraph INTAKE["Chat intake (code)"]
    direction TB
    X0([Chat exports]) --> I1[I1 Find files, detect format]
    I1 --> I2[I2 Parse with one of 7 adapters]
    I2 --> I3[I3 Normalise time, build 17-field record]
    I3 --> I4[(I4 Store and index)]
    I4 --> I5[I5 Resolve and apply actors]
    I5 --> I6[I6 Flag and pull context]
    I6 --> I7[I7 Synthesize one sequence]
    I7 --> I8[I8 Export: chunk_NNN.txt + manifest.json]
  end

  subgraph MODS["Measurement modules (spec only)"]
    direction TB
    A0([Answers and test scores]) -.-> M1[M1 PAS]
    A0 -.-> M2[M2 QCAE]
    A0 -.-> M3[M3 RAADS-R]
    A0 -.-> M4[M4 SOI-R]
    A0 -.-> M5[M5 Anima / Animus]
    M1 -.-> M6[M6 Borderline composite]
    M2 -.-> M6
    M3 -.-> M6
    M4 -.-> M6
    M5 -.-> M6
  end

  subgraph JY["Jyotish engine (code)"]
    direction TB
    B0([Birth data]) --> J1[J1 Local time to UTC to Julian Day]
    J1 --> J2[J2 Ephemeris driver, Lahiri sidereal]
    J2 --> J3[J3 Point table]
    J3 --> J4[J4 Vimshottari dasha]
    J4 --> J5[J5 Saturn scan: Sade Sati, Dhaiya]
    J5 --> J6[J6 jyotish.* profile, 19 keys]
  end

  I8 -.-> AT[Analysis tool: named, not specified]
  AT -. no consumer defined .-> P
  J6 -. dasha, Sade Sati phase .-> M6
  J6 -.-> P[(Universal Profile)]
  M6 -.-> P
  P -.-> O1[O1 Soul-image: texture, base colour, colour shift, rhythm, sound, clarity]
  P -.-> O2[O2 Write-up]
```

## How intake works

1. **Find and detect** (I1). Paths are walked in sorted order. A file's adapter is chosen by
   extension first, then by content sniffers; JSON is tried as Facebook, then Discord, then
   Telegram. `--adapter` overrides detection.
2. **Parse** (I2). Seven adapters: WhatsApp, iMessage, Meta (Facebook/Instagram), Telegram,
   Discord, SMS XML and a generic CSV/TSV/JSONL/plain-text reader. All of them stream; the large
   test parses 200,000 messages in about 5 MB of memory.
3. **Normalise** (I3). Every timestamp becomes UTC plus a local ISO time in the source's zone.
   Each adapter emits the same 17-field record.
4. **Store** (I4). Records go into `index.sqlite` and per-speaker `.jsonl` / `.txt` logs under
   `sources/<source>/speakers/`. Message ids are hashes of the record's content, so re-ingesting
   the same export replaces it in place.
5. **Actors** (I5). `resolve` proposes which speakers across sources are the same person, with
   its evidence, and changes nothing. `actors apply` loads the map you confirm.
6. **Flags** (I6). Flags are attached by the operator to a message, an id range or a time range.
   There are no automatic flags. `context` and `mine` return the surrounding conversation.
7. **Synthesize** (I7). The chosen actors' messages from every source are merged into one
   chronological `sequence.jsonl`; copies of the same message from two exports collapse into one
   record that lists both under `provenance`.
8. **Export** (I8). The sequence is cut into `chunk_NNN.txt` files of at most the character
   budget, with speakers shown as letters, and a `manifest.json`.

Details: [`index/intake-ingest.md`](index/intake-ingest.md) (stages I1 to I3) and
[`index/intake-output.md`](index/intake-output.md) (stages I4 to I8).

## What the output is

**Chat intake, today**

| Artefact | Contents |
| --- | --- |
| `chunk_NNN.txt` | Header line, `## YYYY-MM-DD Ddd` day headers, then `HH:MM A: text / [reaction by B]` lines. Actor names never appear. |
| `manifest.json` | Options, seed, coverage, reaction counts, per-chunk days and UTC range, and the only letter-to-actor mapping. |
| `synth/<name>/sequence.jsonl` | Merged, de-duplicated record stream with provenance. |
| `synth/<name>/report.json` | Per-source counts, duplicates, gaps and overlaps. |
| `sources/<src>/speakers/<speaker>.jsonl`, `.txt` | One speaker's records per source. |
| `index.sqlite` | Messages, speakers, conversations, flags, actor map. |

Nothing in the repository reads these. The documents say the sequence is "fed into the analysis
tool", which is not specified, and the Universal Profile has no `intake.*` namespace.

**Jyotish engine, today.** A JSON result and printed summary carrying 19 `jyotish.*` profile
keys: ayanamsa, lagna, Moon sign, janma nakshatra, the running maha / antar / pratyantar dasha,
Sade Sati cycles and Saturn's status now. Details:
[`index/jyotish-and-tools.md`](index/jyotish-and-tools.md).

**The finished system, as specified.** A Universal Profile of immutable, timestamped observations
per module drives two outputs: the soul-image (six channels: texture, base colour, colour shift,
rhythm, sound, clarity) and a narrative write-up. Details:
[`index/dimensions.md`](index/dimensions.md).

## Where to tune each stage

The highest-effect points per stage. The full tables are in the index documents.

| Stage | What to tune | Where | Now |
| --- | --- | --- | --- |
| I1 | Detection order; forced adapter | `modules/intake/adapters/__init__.py:41-70`; `--adapter` | extension, then sniffers |
| I2 | WhatsApp day-first vs month-first | `modules/intake/adapters/whatsapp.py:45-62`; `--date-order` | inferred from the file |
| I2 | Sender and system-line patterns | `whatsapp.py:20`, `imessage.py:19-25` | English wording, am/pm |
| I2 | Generic column guesses | `generic.py:20-29`; `--col-*`, `--time-format` | header-name lists |
| I3 | Source time zone | `--tz`; `core.py:73-76` | one zone per source |
| I3 | Epoch unit thresholds; loose date formats | `core.py:143-146`, `core.py:161-165` | 1e11 splits s from ms; slash dates month-first |
| I4 | Message id inputs | `store.py:115-116` | source, conversation, UTC time, identity, kind, text, reaction |
| I5 | Evidence window, minimum shared messages, minimum length | `--window`, `--min-shared`, `actors.py:193` | 180 s, 2, 8 characters |
| I6 | Context width | `-n`, `--minutes`, `--scope` | 10 messages, same conversation |
| I7 | Dedup window; preferred source; text normalisation | `--dedup-window`, `--prefer`, `core.py:184-194` | 120 s; none |
| I8 | Chunk budget; day boundary; label seed | `--budget`, `--day-offset`, `--seed` | 235,000 characters; 5 h |
| J1 | Zone and DST handling; time resolution | `modules/jyotish/jyotish.py:110-126` | minutes; gaps and overlaps rejected |
| J2 | Ayanamsa; house system; ephemeris range | `drv.cpp:22`, `drv.cpp:34`, `--ephe` | Lahiri; whole sign; 1800-2399 |
| J3 | Node choice | `jyotish.py:50` | Ketu = mean node + 180 |
| J4 | Year length; dasha sequence | `jyotish.py:39-40` | 365.25 days; Vimshottari 120 |
| J5 | Scan length and step; phase map; merge gap | `jyotish.py:81-94` | birth + 90 y; 1 day; 400 days |
| M1 | Normal Level formula; threshold charts | `docs/modules/pas.md` | NL29; deviations -6 to +3 |
| M2 | Reverse-scored items; split definition | `docs/modules/qcae.md` | 17, 24, 25, 27; two definitions |
| M3 | Cut points; normative item list | `docs/modules/raads-r.md` | total 65; 31 / 15 / 4 / 16 |
| M4 | Sum or average; 9- or 5-point version | `docs/modules/soi-r.md` | not chosen |
| M5 | Routing rules; neutral band; attraction threshold | `docs/modules/anima-animus.md` | C1, C2 pending; band and threshold unset |
| M6 | Feed switches; coordinate formula and weights | `docs/modules/borderline.md:164-176` | 13 feeds; formula not defined |
| O1 | Channel mapping; fidelity metric | `docs/OBJECTIVE.md:249-261` | "initial mapping, to be tuned"; no formula |

## Open points a UI will meet

- Chat intake has no consumer and no profile namespace.
- The borderline coordinate has no formula, weights or range.
- The fidelity metric and every value-to-channel mapping are undefined.
- SOI-R scoring (sum or average) is not chosen, so its ranges are unknown.
- Anima/Animus has no stage item bank; routing rules C1 and C2 await ratification.
- `OBJECTIVE.md` and the module documents differ on the anima axes, the QCAE split, a RAADS-R
  "structure" subscale, and the number of Bollas constructs (7 vs 9).
- `docs/modules/intake.md` differs from the code in three places (resolve minimum length,
  Facebook reaction time, bracketed timestamps); see the index documents.

## Index documents

| Document | Covers |
| --- | --- |
| [`index/intake-ingest.md`](index/intake-ingest.md) | Detection, the seven adapters, the normalized record, time handling, streaming |
| [`index/intake-output.md`](index/intake-output.md) | CLI, actors, storage layout, flags, synthesis, export artefacts and schemas |
| [`index/jyotish-and-tools.md`](index/jyotish-and-tools.md) | Jyotish build, inputs, computation, output keys; `tools/pasf_kb.py` |
| [`index/dimensions.md`](index/dimensions.md) | Objective, module catalogue, scoring per module, cross-module feeds, open questions |
