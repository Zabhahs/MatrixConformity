# Intake, back half: actors, store, flags, synthesis, export

Scope: `modules/intake/{actors,flags,store,synth,export,cli}.py`, `modules/intake/tests/test_pipeline.py`,
`tests/helpers.py`, `tests/fixtures/actors.yaml`, `modules/intake/.gitignore`, and the matching parts
of `docs/modules/intake.md` and `modules/intake/README.md`. Adapters, `core.py` record construction
and `jsonstream.py` are covered elsewhere. They appear here only as the input contract.

Labels used below:
- **[code]**: implemented, with a `file:line` reference.
- **[docs]**: stated in `docs/modules/intake.md` or the README only.
- **[run]**: observed by running the pipeline on the test fixtures (output in
  `/tmp/claude-0/s/067666732709/scratchpad/run1/`).
- **[inferred]**: reasoned from the code but not exercised by a test.

All paths are relative to `modules/intake/` unless they start with `docs/`.

---

## 1. What this stage does

The adapters produce normalized records. `store.py` writes them into one SQLite index for the
whole store and into one JSONL+TXT log per speaker per source. An optional actor map, written by
hand or proposed by `resolve`, says which `(source, identity)` pairs belong to the same named
actor. `flags.py` lets an operator attach named flags to messages and pull the surrounding
exchange out of the index. `synth.py` merges every source for a chosen set of actors into one
de-duplicated chronological sequence with per-message provenance and a gap/overlap report.
`export.py` renders that sequence, or a single speaker's log, as character-budgeted text chunks
with neutral speaker letters and a `manifest.json` that maps the letters back to actors.

### Input contract (what the back half receives)

Each adapter yields dicts built by `core.record()` (`core.py:13-32`). The keys are:

| key | type | consumed at |
|---|---|---|
| `conversation` | str, the raw label (file name, thread folder, chat id, channel id, address) | hashed to `c_…` id, `store.py:110-113` |
| `identity` | str (phone, email, `Me`, name, platform id, or `_system` / `_unattributed`) | `store.py:115,117` |
| `display` | str or None | `store.py:117`; the most frequent display per identity is chosen at `store.py:172-175` |
| `kind` | `message` / `reaction` / `system` | `store.py:115,117,122` |
| `utc` | aware `datetime` in UTC | converted with `iso_utc`/`epoch_seconds`, `store.py:114,118` |
| `local` | ISO string with offset | `store.py:118` |
| `tz` | IANA name or `+HH:MM` | `store.py:118` |
| `text` | str (default `""`) | `store.py:115,119` |
| `attachments` | list | stored as JSON, `store.py:120` |
| `edited`, `unsent`, `time_inferred` | bool | stored as int, `store.py:121` |
| `native_id`, `reply_native`, `react_native` | str or None, scoped to (source, conversation) | resolved to ids at `store.py:154-158` |
| `reaction` | str or None | `store.py:116,119` |
| `meta` | dict | stored as sorted-key JSON, `store.py:123` |

---

## 2. CLI surface

Entry points: `python3 -m intake` (`__main__.py:1-4`, run from `modules/`) and
`python3 modules/intake/intake.py` (`intake.py:1-13`). The parser is in `cli.py:21-109` and
dispatch is in `cli.py:112-181`. Every command prints JSON with `indent=1, sort_keys=True`
(`cli.py:17-18`) unless noted otherwise.

Global option:

| option | default | effect |
|---|---|---|
| `--store DIR` | `$INTAKE_STORE`, else `intake_store` (relative to cwd) (`cli.py:24-25`) | store directory. It is created on open (`store.py:52-59`) for every command except `export-analysis`, which never opens the store (`cli.py:114-122`) |

### `ingest PATH… ` (`cli.py:28-42`, dispatch `cli.py:124-130`, logic `store.py:83-141`)

| option | default | meaning |
|---|---|---|
| `paths` (1 or more) | required | files or directories. Directories are walked recursively in sorted order, keeping extensions `.txt .json .jsonl .ndjson .csv .tsv .xml .log` and none, and skipping dotfiles (`adapters/__init__.py:26,73-83`) |
| `--source` | slug of the first path's base name without extension (`store.py:85-88`) | source name, always slugged (`store.py:88`). Re-ingesting under the same name replaces that source |
| `--adapter` | `auto` (`cli.py:31`) | one of `auto` or the `ADAPTERS` keys (`adapters/__init__.py:11-24`) |
| `--tz` | `UTC` (`cli.py:32`) | `Clock` zone (`store.py:89`) |
| `--date-order` | `auto` (`cli.py:34`) | WhatsApp only (adapter scope) |
| `--fix-mojibake` | `auto` (`cli.py:35`) | Facebook/Instagram only (adapter scope) |
| `--conversation` | none (`cli.py:36`) | forces one conversation label (adapter scope) |
| `--col-time/-speaker/-text/-conversation/-id/-reply/-react/-reaction` | none (`cli.py:37-38`) | generic CSV/TSV/JSONL column mapping (adapter scope) |
| `--delimiter`, `--time-format`, `--sep`, `--line-regex` | none (`cli.py:39-42`) | generic/plain text (adapter scope) |

- Reads: the files. Writes: `index.sqlite` tables `messages`, `conversations`, `speakers`, `sources`, `actor_map`, and the
  files `sources/<source>/source.json` and `sources/<source>/speakers/*.{jsonl,txt}` (`store.py:131-141,220-249`).
- Prints: `{source, adapters, files[{path, adapter}], tz, records, seconds, store}` (`store.py:134`, `cli.py:128-130`).
- The whole argparse namespace is passed to adapters as `opts` (`cli.py:127`).

### `actors list|apply|show [MAP]` (`cli.py:44-46`, dispatch `cli.py:131-141`)

- `apply MAP`: loads YAML or JSON (`actors.py:110-114`), stores it in `kv.actor_map`, recomputes
  the `actor_map` table and `messages.actor` (`actors.py:156-176`). It then also prints the identity
  list, because the `else` branch at `cli.py:138` runs for every action except `show` [code, run].
- `show`: prints the stored map JSON (`cli.py:136-137`).
- `list`: one line per `(source, identity)`, printed with `"%-20s %-28s %-24s %7d  %s"`: source,
  identity, display, message count, and actor or `-` (`cli.py:139-141`, `actors.py:179-185`). This is plain text, not JSON.

### `resolve` (`cli.py:48-52`, dispatch `cli.py:142-149`, logic `actors.py:193-260`)

| option | default | meaning |
|---|---|---|
| `-o/--out` | stdout | proposal file |
| `--format` | `yaml` | `yaml` (`actors.py:263-274`, evidence as `#` comments) or `json` (`{"actors":…, "evidence":[{a,b,why[]}]}`) |
| `--window` | `180` s | time tolerance for identical-message evidence |
| `--min-shared` | `2` | minimum identical messages for that evidence |
| (`min_len`) | `8` | minimum `length(text)` for identical-message evidence. Not exposed on the CLI (`actors.py:193`) |

- Reads: `speakers` and `messages`. Writes: only the output file. It does not change the store.

### `synthesize` (`cli.py:54-64`, dispatch `cli.py:150-158`, logic `synth.py:17-146`)

| option | default | meaning |
|---|---|---|
| `--actors a,b` | required | actor names that must already exist in `messages.actor` (`synth.py:21-25`) |
| `--map MAP` | none | apply this map first (`cli.py:151-152`) |
| `--name` | actors sorted and joined by `-`, slugged (`synth.py:26`) | sequence name |
| `--dedup-window` | `120.0` s | merge tolerance |
| `--gap-days` | `7.0` | gap reporting threshold |
| `--conversations` | `shared` | `shared`: conversations in which at least `min(2, len(actors))` distinct chosen actors appear; `all`: at least 1 (`synth.py:30-32`) |
| `--prefer s1,s2` | none | source rank for picking the primary copy (`synth.py:38,113`) |
| `--sources s1,s2` | all | source filter (`synth.py:35-37`) |
| `-o/--out` | `<store>/synth/<name>` (`synth.py:39`) | output directory |

- Writes `sequence.jsonl` and `report.json`. Prints the report plus `out` (`cli.py:157-158`).

### `flag` (`cli.py:66-77`, dispatch `cli.py:159-166`, logic `flags.py:31-77`)

Options: `--name` (required unless `--list`, `cli.py:163-164`), `--note` (default `""`), `--id`,
`--from-id`, `--to-id`, `--source`, `--speaker` (log file stem or identity, `flags.py:14-19`),
`--from-time`, `--to-time`, `--tz` (default `UTC`, used for naive times), and `--list` (with an optional `--name` filter).
Writes the `flags` and `flag_members` tables. Prints the new flag, or the list.

### `context` (`cli.py:79-93`, dispatch `cli.py:167-173`, logic `flags.py:94-150`)

Options: exactly one of `--flag INT` or `--id`, plus `--json`, `-n` (default `10`), `--minutes` (float, default none, which means use `-n`),
and `--scope conversation|source|all` (default `conversation`). Reads the index. Prints text, or JSONL with `--json`.

### `mine` (`cli.py:79-93`, dispatch `cli.py:174-176`, logic `flags.py:153-167`)

Options: `--name` (required), `-o/--out` (required), `--format text|jsonl` (default `text`), `-n` (`10`), `--minutes`,
and `--scope` (`conversation`). Writes one file. Prints `{flags, out}`.

### `export-analysis` (`cli.py:95-105`, dispatch `cli.py:114-122`, logic `export.py:68-224`)

| option | default | meaning |
|---|---|---|
| `--synth NAME\|PATH` | one of `--synth`/`--log` is required | a value ending in `.jsonl` is used as a path. Anything else resolves to `<store>/synth/NAME/sequence.jsonl` (`cli.py:116`) |
| `--log FILE.jsonl` | | per-speaker log. Every record's `actor` is set to `--actor-name` (`export.py:54-61`) |
| `--actor-name` | log file stem (`cli.py:119`) | |
| `--only-actor` | none | keep one actor's records from a sequence (`export.py:73,141`). The CLI does not pass it in `--log` mode (`cli.py:120`) |
| `-o/--out` | required | output directory |
| `--budget` | `235000` chars | maximum characters per chunk |
| `--day-offset` | `5.0` h | day boundary shift |
| `--seed` | `"0"` (a **string**, `cli.py:104`. The function default is int `0`, `export.py:68`) | label permutation seed and sample seed |
| `--sample` | `0` (full) | N = write only N chunks |

- Reads only the JSONL file, twice (`export.py:72,140`). Writes `chunk_NNN.txt` and `manifest.json`, and first deletes any
  existing `chunk_*.txt` in the output directory (`export.py:178-180`). Prints `{chunks_total, messages, coverage,
  reactions_rendered, reactions_unrendered}` (`cli.py:121`).

### `stats [--source S]` (`cli.py:107-108`, `cli.py:184-198`)

Per source: records, first/last UTC, conversation count, `kinds`, and speakers. Also `total_records`,
the `flags` count, and `actors` (message count per non-null actor).

---

## 3. Actor resolution

### 3.1 Speakers before actors [code]

During `ingest`, one **speaker** is created per distinct `identity` within a source (`store.py:166-189`):
- `display` is the most frequent non-null display for that identity, with ties broken alphabetically (`store.py:172-175`).
- Log name: `_`+slug(identity) if the identity starts with `_`. Otherwise `slug(display)+"__"+slug(identity)` if a display exists
  and differs from the identity. Otherwise `slug(identity)` (`store.py:176-181`).
- Case-insensitive collisions get the suffix `_2`, `_3`, … (`store.py:182-185`). `slug` keeps `[A-Za-z0-9+@._-]`, replaces other runs with `_`,
  strips diacritics, and truncates to 60 characters (`core.py:208-212`). An empty result becomes `speaker`.
- Example [run]: `sms` identity `+15550100` with display `Sam` gives `Sam__+15550100`. `imsg` `Me` gives `Me`.

### 3.2 Actor map schema (`actors.py:1-16,110-128`)

YAML subset or JSON. JSON is detected when the text starts with `{` (`actors.py:113`):

```yaml
actors:                      # optional wrapper; without it the top-level mapping is the actor table (actors.py:118)
  alex:
    identities:              # or the actor's value can be the list itself (actors.py:121-124)
      - "imsg:Me"            # qualified: <source>:<identity>
      - sms:Me
      - Alex Doe             # bare
  sam:
    identities: ["+15550100", "Sam River"]
```
(This is the test fixture `tests/fixtures/actors.yaml:1-9`.) A single string is accepted as a one-item list
(`actors.py:125-126`). `None` items are dropped and everything is converted with `str()` (`actors.py:127`). Normalized form:
`{"actors": {name: [identity strings]}}`.

YAML reader (`actors.py:25-107`): mappings, `- item` block lists, `[a, b]` inline lists, `'…'`/`"…"`
quotes (double-quoted values parsed as JSON), `null`/`~`, `true`/`false`, and `#` comments when preceded by whitespace
or at column 0 (`actors.py:65`). `---` lines are skipped. It raises `ValueError` on an unparseable line (`actors.py:88-90`).
Numbers stay strings.

### 3.3 Matching rules and order (`actors.py:132-153`)

1. Build tables. An entry `X:Y` is **qualified** only if `X` is one of the store's source names
   (`actors.py:136-138`; the source set comes from `sources` ∪ `speakers.source`, `actors.py:169`). Every other entry,
   including `X:Y` where `X` is not a known source, is **bare** and keyed by `identity_key(entry)`.
2. For each speaker row `(source, identity, display)`:
   - (a) a qualified hit on `(source, identity)`, then `(source, display)` (`actors.py:146-148`);
   - (b) otherwise a bare hit on `identity_key(identity)`, then `identity_key(display)` (`actors.py:149-151`);
   - (c) otherwise `None`.
3. `identity_key` (`core.py:197-205`), checked in this order:
   - `email:`+lower if the string matches `[^@\s]+@[^@\s]+\.[^@\s]+`;
   - `tel:`+digits if the string matches `[+\d][\d\s().\-]{5,}` **and** has at least 6 digits;
   - otherwise `name:`+casefold with whitespace collapsed (after NFC and strip).
   - Phones compare by the **full** digit string: `+1 (555) 010-0100` gives `tel:15550100100`, and `5550100` gives `tel:5550100` [run].
4. Conflicts:
   - The same bare key under two actors raises `SystemExit` (`actors.py:141-142`).
   - The same qualified key under two actors silently resolves to the actor that sorts **last**, because actors are iterated sorted
     and the dict entry is overwritten (`actors.py:134,138`) [run: `{'a':['imsg:Me'],'b':['imsg:Me']}` gives `b`].
5. Resolution is per `(source, identity)`. Every message of that identity gets the actor (`actors.py:175-176`).

Application timing [code]: `apply_map` stores the map in `kv` and calls `apply_stored`
(`actors.py:156-159`). `apply_stored` clears `actor_map` and sets `messages.actor = NULL` before
recomputing (`actors.py:165-166`). `ingest` calls `apply_stored` after every ingest
(`store.py:136-137`), so a stored map is re-applied to new sources automatically. A qualified entry
for a source that has not been ingested yet acts as a bare entry until that source exists. Each
re-apply recomputes everything from scratch.

### 3.4 Unmatched speakers [code]

- `messages.actor` stays NULL and there is no `actor_map` row. `actors list` shows `-` (`cli.py:141`).
- They are excluded from `synthesize`, because of the `actor IN (…)` filter (`synth.py:33`), and from `export-analysis`, because of
  `r["actor"] is None` (`export.py:80,141`).
- `context`/`mine` still show them, with `who` = actor, else display, else identity (`flags.py:131`).
- `stats.actors` counts only non-null actors (`cli.py:197`).

### 3.5 `resolve`: proposal heuristics (`actors.py:193-260`)

Nodes are all speakers whose identity does not start with `_` (`actors.py:196-198`). Pairs are only
compared **across different sources** (`actors.py:221-222`). Each node's key set is
`{identity_key(identity), identity_key(display)}`. Link rules are evaluated per pair in this order:

| # | rule | evidence text | ref |
|---|---|---|---|
| 1 | the shared keys are exactly `["name:me"]` | `both are the exporting account ('Me') of their export` | `actors.py:226-227` |
| 2 | any other shared key | `same identity: <keys>` | `actors.py:228-229` |
| 3 | else, both identities are `tel:` and one digit string ends with the other, with min length ≥ 7 | `phone numbers match on the last N digits` | `actors.py:231-234` |
| 4 | (independent of 1-3) `count(*) ≥ min_shared` message pairs across sources with equal `thash`, both `kind='message'`, `length(a.text) ≥ min_len`, and `abs(epoch diff) ≤ window` | `N identical messages within Ws of each other` | `actors.py:236-243` |

Links are merged with union-find (`actors.py:200-217`). Each group gets a name:
- Members are sorted by (`name:`-keyed first, most messages, then string), excluding the literal `"Me"`. The first member, slugged and lower-cased, gives the name.
  A group with only `Me` members is named `me`. Duplicate names get `_2`, `_3`, … (`actors.py:248-258`).
- [run] On the fixtures with default options the proposal was `alex_doe`, `sam_river`, `sam` (imsg+sms `+15550100`) and
  `me` (imsg:Me + sms:Me). The fb identities were **not** linked to the others because no rule connects
  `Alex Doe` to `Me`, so the operator's map joins them.
- [docs vs code] `docs/modules/intake.md:147` says "normalized text ≥ 8 chars". The code tests raw `length(a.text)`
  (`actors.py:238`).

---

## 4. Storage

### 4.1 Directory tree [code `store.py:1-9`, run]

```
<store>/
  index.sqlite                                   SQLite, WAL mode (store.py:57-58)
  sources/<source>/source.json                   JSON, indent=1, sorted keys
  sources/<source>/speakers/<speaker>.jsonl      one JSON object per line, ordered by pos
  sources/<source>/speakers/<speaker>.txt        plain-text rendering of the same records
  synth/<name>/sequence.jsonl                    (synthesize; or -o DIR)
  synth/<name>/report.json
```
`export-analysis -o DIR` and `mine -o FILE` write wherever they are told. They do not write into the store by default.
Run on the fixtures [run]:
```
index.sqlite
sources/fb/{source.json, speakers/Alex_Doe.{jsonl,txt}, speakers/Sam_River.{jsonl,txt}}
sources/imsg/{source.json, speakers/+15550100.{jsonl,txt}, speakers/Me.{jsonl,txt}}
sources/sms/{source.json, speakers/Me.{jsonl,txt}, speakers/Sam__+15550100.{jsonl,txt}}
synth/alex-sam/{sequence.jsonl, report.json}
```

### 4.2 Index tables (`store.py:17-41`)

| table | columns / notes |
|---|---|
| `messages` | `id, seq, source, conversation, identity, display, speaker, actor, kind, ts_utc, epoch, local, tz, pos, src_order, native_id, reply_native, react_native, reply_to, react_to, reaction, text, attachments(JSON), edited, unsent, time_inferred, thash, meta(JSON)`. Unique on `(source, src_order)`. Indexed on id, (source, conversation, native_id), seq, (source, identity, pos), (conversation, seq), and thash |
| `sources` | `source` PK, `info` JSON `{source, adapters, files, tz, records}` |
| `conversations` | `conv_id` PK, `source`, `label` (raw label) |
| `speakers` | PK `(source, identity)`, `speaker` (log stem), `display`, `messages` (count), `log` (relative path) |
| `flags` | `flag_id` INTEGER PK, `name, note, source, speaker, start_id, end_id, start_utc, end_utc` |
| `flag_members` | `flag_id, message_id` |
| `actor_map` | PK `(source, identity)`, `actor` |
| `kv` | `key` PK, `value` JSON. The only key used is `actor_map` |

Derived values [code]:
- `conversation` = `"c_" + sha1(source ␟ raw_label)[:10]` (`store.py:113`, `core.py:179-181`).
- `id` = `"m_" + sha1(source ␟ conv_id ␟ ts_utc ␟ identity ␟ kind ␟ text ␟ reaction ␟ react_native)[:16]` (`store.py:115-116`).
  Within a source, identical ids get `-2`, `-3`, … in file order (`store.py:147-153`).
- `thash` = `sha1(norm_text(text))[:16]` for `kind='message'` only. `norm_text` applies NFC, casefold, straightens curly quotes and
  collapses whitespace. Empty text hashes `"\x00att:<n attachments>"` instead (`store.py:122`, `core.py:184-194`).
- `reply_to` / `react_to`: the id of the non-reaction message in the same source and conversation whose `native_id`
  equals `reply_native` / `react_native` (`store.py:154-158`).
- `pos`: 1-based rank per identity by `(epoch, src_order)` (`store.py:159-161`). The partition is by identity, within the source being finalized.
- `seq`: global rank by `(epoch, source, src_order)` over **all** messages in the store, recomputed on every ingest
  (`store.py:162-164`).
- `ts_utc`: `YYYY-MM-DDTHH:MM:SSZ`, with `.mmm` only when non-zero (`core.py:36-41`).
- Requirement: `UPDATE … FROM` needs SQLite ≥ 3.33 [inferred]. The runtime here has 3.53.1.

### 4.3 Per-speaker log record (`store.py:192-200`)

`{id, pos, conversation, kind, ts_utc, local, tz, text, attachments[], edited, unsent, reply_to,
react_to, reaction, time_inferred, meta{}}`. It carries no `identity`, `display`, `seq` or `actor`.
Example [run, `sources/imsg/speakers/Me.jsonl`]:
```json
{"id": "m_a555b62ef1c0b909", "pos": 2, "conversation": "c_2dc6d6aef2", "kind": "reaction", "ts_utc": "2023-11-05T01:16:01Z", "local": "2023-11-04T21:16:01-04:00", "tz": "America/New_York", "text": "", "attachments": [], "edited": false, "unsent": false, "reply_to": null, "react_to": "m_9acf225ecda99b5c", "reaction": "Loved", "time_inferred": true, "meta": {}}
```
`.txt` line (`store.py:203-217`): `<local> <id> [<conv>] <text with \n→\n\t>[ [attachment: x]…][ (reply to id)][ (edited)][ (unsent)]`.
A reaction line is `<local> <id> [<conv>] (reaction R -> target|?)`. System records get ` (system)` after the head.
Example [run]: `2023-11-04T21:16:02-04:00 m_bb54057d431f1ef9 [c_4d510a1f03] Yes! Looking forward to it.`

`source.json` (`store.py:243-249`) is the `sources.info` object plus:
- `speakers[{speaker, identity, display, records, first_utc, last_utc, log, text}]`;
- `conversations[{conv_id, label}]`.
`files[].path` is the path **as given on the command line** (relative or absolute) [run].

### 4.4 Idempotency, re-ingest, dedupe [code]

- Re-ingesting a source name first deletes that source's `messages`, `conversations` and `speakers` rows
  (`store.py:90-92`) and every file in its `speakers/` directory (`store.py:224-225`). Ids are content hashes, so
  identical input with an identical `--tz` and source name reproduces identical ids. This is tested in `test_pipeline.py:48-53`.
- The `flags` and `flag_members` rows are **not** deleted on re-ingest. If ids change (different `--tz`, edited export, or renamed source),
  old flags point at missing ids and `context --flag` fails with "no flag N (or its messages are no longer in the index)"
  (`flags.py:83-86`). Re-ingesting with the original settings restores them [run].
- Ingesting the same files under **another** source name creates a second copy. The store does not de-duplicate across sources.
  Cross-source de-duplication happens only in `synthesize` (§6).
- Within one source, exact duplicates (same id) are kept as separate rows with suffixed ids (`store.py:147-153`).
- Inserts are batched in groups of 5000 (`store.py:124`). One commit after `_finalize`/actor apply and one after writing the logs
  (`store.py:138-140`).

---

## 5. Index and flags

### 5.1 Named flags [code]

There are **no automatically triggered flags**. A flag is an operator annotation created with `flag`
(`flags.py:31-68`). Nothing in the module computes flags from content: no regex, word list or
threshold.

| how a flag is created | membership rule | ref |
|---|---|---|
| `--id ID` | that one message (any kind) | `flags.py:34-38` |
| `--from-id A --to-id B` (or just one of them) | all records of A's `(source, identity)` with `pos` between the two positions. A and B must belong to the same speaker log, otherwise `SystemExit` | `flags.py:39-48` |
| `--from-time/--to-time` + `--source` + `--speaker` | records of that speaker log with `epoch` in [from, to]. A missing bound becomes ∓1e18. Naive times are read in `--tz` through `Clock.naive`. Times must match the ISO pattern in `core.py:114` | `flags.py:22-28,49-56` |

- An empty range raises `SystemExit` (`flags.py:59-60`).
- Stored rows: `flags(name, note, source, speaker, start_id, end_id, start_utc, end_utc)` for the first and last member, and one
  `flag_members(flag_id, message_id)` row per member (`flags.py:62-65`).
- Several flags can share a name. That shared name is how `mine` groups them.

Consumers:
- `flag --list` (`flags.py:71-77`).
- `context --flag` (`flags.py:80-87,94-126`).
- `mine` (`flags.py:153-167`).
- `stats.flags` (count only, `cli.py:196`).
- `synthesize` and `export-analysis` **do not read flags** [code: no reference in `synth.py`/`export.py`].

### 5.2 Context retrieval (`flags.py:94-126`)

- Anchors are the flag members ordered by `seq`, or the single `--id`.
- Anchors are grouped by `conversation` (default), by `source`, or not at all (`all`) (`flags.py:100-103`).
- `-n N` mode: N rows before the lowest anchor `seq` and N after the highest, plus every row between them, inside the scope (`flags.py:112-120`).
- `--minutes T` mode: every row with `epoch` in [min anchor − 60T, max anchor + 60T] inside the scope (`flags.py:107-111`).
- Rows from all speakers are de-duplicated and sorted by `seq` (`flags.py:121-126`).
- JSON row (`flags.py:129-134`): `{seq, id, source, conversation, speaker, actor, who, kind, ts_utc, local, text,
  attachments, reply_to, react_to, reaction, unsent, flagged}`.
- Text rendering (`flags.py:137-150`):
  - `>>` marks anchors;
  - message lines: `<local> #<seq> <id> <who>: <text>`;
  - reaction lines: `[<who> <reaction> -> <target>]`.
- [run] `context --flag 1 -n 2` returned `#6`, `#7`, `>> #11`, `#12`, `#13`. Seqs 8-10 belong to other conversations and were skipped.

### 5.3 Mine (`flags.py:153-167`)

- Text format: `# Flag <name>: <n> flagged areas with their context`, then per flag
  `## flag <id> [<name>] <note> | <source>/<speaker> <start_utc> .. <end_utc> (<n> flagged)` and the rendered context.
- JSONL format: one `{"flag": {...list_flags row}, "context": [rows]}` per flag.

### 5.4 Per-record indicator fields (set upstream, carried here)

`edited`, `unsent`, `time_inferred`, `kind='system'`, and `meta` keys (`receipt`, `edit_markers`, `is_reply`,
`ambiguous_local`, `nonexistent_local`, `share_link`, `media_type`, `count`, …) are set by the adapters and by
`core.Clock` (`core.py:85-94`). The rules that trigger them are in adapter scope (`docs/modules/intake.md:98-99,232-241`).
How the back half uses them:
- the store saves them unchanged;
- synth carries `edited`, `unsent` and `time_inferred` but drops `meta` (`synth.py:69-76`);
- export renders only `unsent` (as `[unsent]`, and only when the text is empty, `export.py:147-148`);
- export drops `edited`, `reply_to`, `time_inferred`, `meta` and `system` records (`export.py:141`).

---

## 6. Same-actor synthesis (`synth.py:17-146`)

**Inputs:**
- `messages` rows where `actor IN (chosen)`, `kind IN ('message','reaction')` (system records are excluded), and the conversation is in the
  selected set (`synth.py:28-34`). With `--sources`, only those sources (`synth.py:35-37`).
- Conversation selection:
  - `shared` keeps conversation ids in which at least `min(2, len(actors))` distinct chosen actors have any record;
  - `all` keeps any conversation of a chosen actor.
  - Conversation ids are per source, so a conversation in one export qualifies only if both actors appear in **that** export.
  - Rows of non-chosen people in those conversations are not included (`synth.py:33`).

**Ordering:** rows are streamed `ORDER BY epoch, source, src_order` (`synth.py:81`).

**Merging (de-duplication):**
- Merge key (`synth.py:54-58`):
  - for messages, `(actor, "m", thash)`;
  - for reactions, `(actor, "r", reaction, remap(react_to))`.
- A new row merges into an earlier pending entry with the same key if that entry does not already contain the row's source and
  `|Δepoch| ≤ window`. If several candidates match, the closest in time wins (`synth.py:101-107`).
- A row never merges with a record from its own source.
- Merged rows:
  - the source is added to the entry, and the row's `{source, id, conversation, ts_utc}` is appended to `provenance` (`synth.py:107-109`);
  - counters: `duplicates` is incremented on the row's source, and the source pair count is incremented (`synth.py:110-112`).
- Primary copy: the earliest one, unless the new row's source ranks higher in `--prefer`. In that case the new row becomes the primary,
  its provenance entry moves first, `remap[old_id] = new_id`, and the duplicate count shifts to the old source
  (`synth.py:113-120`). Otherwise `remap[new_id] = primary_id` (`synth.py:122`).
- Emission: entries stay in a pending deque until they are older than `window` relative to the current row, then they are written
  (`synth.py:96-97,126-127`). `reply_to`/`react_to` are rewritten through `remap` at emit time (`synth.py:73-74`).

**Gaps:**
- Per source: consecutive kept-or-merged rows of that source more than `gap_days·86400` s apart give
  `{from, to, days}` (`synth.py:88-91`).
- `sequence_gaps`: the same rule over the merged stream (`synth.py:92-95`).

**Overlaps:** for each pair of sources whose `[first_utc, last_utc]` intersect, `{sources[a,b], from, to,
shared_messages}`, where `shared_messages` is the merge count for that pair (`synth.py:129-136`).

**Outputs:**
- `sequence.jsonl`, one record per line (`synth.py:69-76`):
  `{seq, id, actor, kind, ts_utc, local, tz, text, attachments, edited, unsent, reply_to, react_to, reaction,
  time_inferred, source, conversation, provenance[{source, id, conversation, ts_utc}]}`.
  - `seq` is 1…n in emit order.
  - `source`/`conversation`/`id`/`ts_utc` are the primary copy's.
- `report.json` (`synth.py:137-146`):
  `{name, actors, conversations, dedup_window_seconds, gap_days, prefer, messages, sources[{source, records,
  kept, duplicates, first_utc, last_utc, gaps}], overlaps, sequence_gaps, sequence:"sequence.jsonl"}`.

[run] Fixtures, defaults:
- 20 records were emitted.
- `sms` contributed 5 records, of which 2 were duplicates of imsg copies. `imsg`/`sms` overlap has `shared_messages: 2`.
- `"Yes! Looking forward to it."` has provenance `imsg` (01:16:01Z) then `sms` (01:16:02Z).

---

## 7. THE OUTPUT (export-analysis)

### 7.1 Artefacts

Written to `-o DIR` (`export.py:178-223`):

| file | format | content |
|---|---|---|
| `chunk_001.txt` … `chunk_NNN.txt` | UTF-8 text, `\n` line endings | the conversation rendered in the analysis reader format. The number width is `max(3, digits(total chunks))` (`export.py:182,203`). With `--sample`, only the sampled chunk numbers exist, so numbering has holes |
| `manifest.json` | JSON, indent=1, sorted keys | metadata and the only label→actor mapping |

Upstream artefacts a consumer may also read: `synth/<name>/sequence.jsonl` and `report.json` (§6), the per-speaker
logs and `source.json` (§4), and `mine` output (§5.3).

### 7.2 Chunk text format [code `export.py:139-205`]

```
# Conversation, complete for <first_day> to <last_day>. Speakers: <A>[, <B> … and <Z>]. Times are local.
## <YYYY-MM-DD> <Mon..Sun>
<HH:MM> <label>: <text>[ / [<reaction> by <label>]]…
```

**Which records appear:**
- Only `kind == "message"` records with a non-null actor (and matching `--only-actor`, if given) are lines (`export.py:141`).
- Reactions are not lines. They are appended to their target's line when the target is in the export (`export.py:72-79,150,198-200`).
  A reaction with a null reaction text renders as `Reacted` (`export.py:79`).

**Time and day:**
- `HH:MM` is the record's own `local` wall clock with the offset stripped (`export.py:45-51,152`).
- Day = date of (`local` wall time − `day_offset` hours) (`export.py:143-144`).

**Text:**
- Lines are split on `\n` (after `\r\n`→`\n`), blank lines are dropped, and the rest is joined with ` | ` (`export.py:145`).
- Attachments render as `[attachment: <basename>]` (`export.py:64-65,146`).
- `[unsent]` is added only when unsent and the text is empty (`export.py:147-148`).

**Labels:**
- Labels are `A…Z, AA, AB…` (`export.py:26-36`). The header lists all labels, not only those present in the chunk.
- Assignment: a permutation per chunk, taken from successive shuffled blocks of all permutations (actors ≤ 5) or of
  cyclic shifts (> 5 actors), with `random.Random(seed)` (`export.py:164-171,186`).

**Chunking:**
- Each chunk is ≤ `budget` characters (`len()` of the Python string, not bytes).
- Days are packed whole when they fit (`export.py:108-119`).
- A day bigger than one chunk continues in the next chunk under a repeated `## day` header (`export.py:120-137`).
- A message bigger than a chunk is cut into fixed-width character pieces on further lines with the same time and label. Only the first piece
  counts as a message, and the reactions go on the last piece (`export.py:227-238,195-196`).

### 7.3 `manifest.json` schema (`export.py:206-220`)

| field | meaning |
|---|---|
| `format` | always `"analysis-reader"` |
| `input` | base name of the input file. The CLI never passes `source_name`, so a synth export always says `"sequence.jsonl"` (`export.py:213`, `cli.py:117`) |
| `mode` | `"synthesized"`, or `"per-speaker"` when `--log` or `--only-actor` was used |
| `actors` | sorted actor names exported |
| `budget`, `day_offset_hours`, `seed` | the options as given (`seed` is a string from the CLI) |
| `coverage` | `"full"` or `"sample"` |
| `chunks_total` | number of chunks before sampling |
| `chunks[]` | per written chunk: `file`, `first_day`, `last_day` (export days, after the offset), `first_utc`, `last_utc` (of first and last rendered line), `messages`, `messages_by_actor{actor:n}`, `reactions` (rendered in this chunk), `chars`, `labels{"A": actor, …}` |
| `messages` | sum over written chunks |
| `reactions_total` | reactions in the input that pass the actor filter |
| `reactions_rendered` | reactions attached to an exported message. Counted during pass 2 over all chunks, before sampling (`export.py:150-151`) |
| `reactions_unrendered` | total − rendered (targets outside the export) |

### 7.4 Real example (fixtures, trimmed) [run]

Commands, from `modules/`:
```sh
S=/tmp/claude-0/s/067666732709/scratchpad/run1/store; F=intake/tests/fixtures
python3 -m intake --store $S ingest $F/imessage --source imsg --tz America/New_York
python3 -m intake --store $S ingest $F/sms.xml  --source sms  --tz America/New_York
python3 -m intake --store $S ingest $F/facebook --source fb   --tz America/New_York
python3 -m intake --store $S actors apply $F/actors.yaml
python3 -m intake --store $S synthesize --actors alex,sam
python3 -m intake --store $S export-analysis --synth alex-sam -o /tmp/claude-0/s/067666732709/scratchpad/run1/export
```
`chunk_001.txt` (825 chars, full file trimmed in the middle):
```
# Conversation, complete for 2023-11-01 to 2023-11-06. Speakers: A and B. Times are local.
## 2023-11-01 Wed
09:00 B: Earlier SMS only
## 2023-11-04 Sat
21:09 A: Zoë says hi – see you
21:10 A: [attachment: p1.jpg]
21:15 A: Hey, are we still on for tomorrow?
21:16 B: Yes! Looking forward to it. / [Loved by A]
21:16 B: Café at 9? 😀 / [❤ by A]
21:18 B: Line one of a long note | line three after a blank line [attachment: IMG_0001.jpeg]
01:30 A: first one-thirty, before the clocks go back
01:10 B: one-ten, after the clocks went back
## 2023-11-05 Sun
09:00 A: [unsent]
…
## 2023-11-06 Mon
08:00 A: never mind
```
`manifest.json`:
```json
{
 "actors": ["alex", "sam"], "budget": 235000, "chunks_total": 1, "coverage": "full",
 "day_offset_hours": 5.0, "format": "analysis-reader", "input": "sequence.jsonl", "mode": "synthesized",
 "messages": 17, "reactions_rendered": 3, "reactions_total": 3, "reactions_unrendered": 0, "seed": "0",
 "chunks": [{"file": "chunk_001.txt", "first_day": "2023-11-01", "last_day": "2023-11-06",
   "first_utc": "2023-11-01T13:00:00Z", "last_utc": "2023-11-06T13:00:00Z", "chars": 825,
   "messages": 17, "messages_by_actor": {"alex": 8, "sam": 9}, "reactions": 3,
   "labels": {"A": "alex", "B": "sam"}}]
}
```
The matching `sequence.jsonl` record:
```json
{"seq": 5, "id": "m_9acf225ecda99b5c", "actor": "sam", "kind": "message", "ts_utc": "2023-11-05T01:16:01Z", "local": "2023-11-04T21:16:01-04:00", "tz": "America/New_York", "text": "Yes! Looking forward to it.", "attachments": [], "edited": false, "unsent": false, "reply_to": null, "react_to": null, "reaction": null, "time_inferred": false, "source": "imsg", "conversation": "c_2dc6d6aef2", "provenance": [{"source": "imsg", "id": "m_9acf225ecda99b5c", "conversation": "c_2dc6d6aef2", "ts_utc": "2023-11-05T01:16:01Z"}, {"source": "sms", "id": "m_bb54057d431f1ef9", "conversation": "c_4d510a1f03", "ts_utc": "2023-11-05T01:16:02Z"}]}
```
Other runs:
- With `--budget 260 --seed 3` the export produced 6 chunks, and the labels differ per chunk (e.g. chunk 2 has `A`=sam).
- `--log sources/imsg/speakers/Me.jsonl --actor-name alex` gave `mode: per-speaker`, 5 messages, and
  `reactions_unrendered: 2`. The log's reactions target other speakers' messages, which are not in a single log.

### 7.5 Hand-off to other modules

**Implemented in code:** none.
- The export writes files and a manifest with `"format": "analysis-reader"` (`export.py:213`). It names no consumer.
- No code in the repository reads `chunk_*.txt`, `manifest.json`, `sequence.jsonl` or `report.json` outside `modules/intake/`.
  The only other code module is `modules/jyotish/` (plus `tools/pasf_kb.py`), and a search for intake output names found nothing.
- Nothing maps intake output to PAS, Borderline, QCAE, RAADS-R, SOI-R, anima/animus or Jyotish profile dimensions.

**Specified in docs only:**
- The owner's specification quoted at `docs/modules/intake.md:9-16` says the synthesized sequence is to be
  "fed into the analysis tool".
- `docs/OBJECTIVE.md:29` lists Chat Intake as a module next to the others.
- No document defines which measurement module consumes the analysis reader format, or how.

---

## 8. Tuning points for accuracy

| name | file:line | current value | what changing it does | failure mode it guards against |
|---|---|---|---|---|
| `identity_key` email regex | `core.py:200` | `[^@\s]+@[^@\s]+\.[^@\s]+` → `email:`+lower | decides which strings compare as emails | case differences in emails splitting one person |
| `identity_key` phone regex + digit floor | `core.py:203` | `[+\d][\d\s().\-]{5,}` and ≥ 6 digits → `tel:`+all digits | broader: more strings treated as phones. Full-digit comparison means a country-code prefix breaks bare matches | formatting differences (`(555) 010-0100` vs `5550100100`) splitting a phone. Short codes or numbers counted as names |
| `identity_key` name fallback | `core.py:205` | casefold + whitespace collapse | how display names compare | case/spacing differences splitting one name |
| qualified-entry detection | `actors.py:136-138` | prefix must be a known source | prefix not yet ingested → entry treated as bare | `Me` in one export being mapped to everyone's `Me` |
| bare-key conflict | `actors.py:141-142` | `SystemExit` | — | one identity silently assigned to two actors (qualified conflicts are not guarded) |
| resolve `window` | `actors.py:193`, `cli.py:51` | 180 s | wider: more identical-message links, including false ones | missing links when source clocks differ |
| resolve `min_shared` | `actors.py:193`, `cli.py:52` | 2 | lower: links from one coincidental message (the tests use 1) | stock phrases ("ok see you") linking strangers |
| resolve `min_len` | `actors.py:193,238` | 8 (raw `length(text)`, not on the CLI) | lower: short texts count as evidence | short identical texts ("lol", "ok") creating false links |
| resolve phone suffix | `actors.py:232-234` | both `tel:`, min length ≥ 7, suffix match | lower: more aggressive country-code-agnostic linking | `+1 555…` vs `555…` not linking |
| resolve `Me` rule | `actors.py:226-227` | only `name:me` shared → link | — | each export's owner account not being joined |
| resolve excludes `_` identities | `actors.py:197` | `_system`, `_unattributed` skipped | — | pseudo-speakers being proposed as people |
| proposal naming | `actors.py:250-258` | prefer `name:` keys, then most messages. `Me` excluded | — | cosmetic only |
| speaker display choice | `store.py:172-175` | most frequent display, ties alphabetical | which display is used for log names and bare matching | renamed contacts (display used for matching is the majority one only) |
| speaker log name | `store.py:176-185`, `core.py:208-212` | `display__identity`, slug ≤ 60, `_N` suffix | file naming | collisions after slugging or case folding |
| message id inputs | `store.py:115-116` | source, conv, ts_utc, identity, kind, text, reaction, react_native | ids change when any input changes (`--tz`, source name) | unstable ids on re-ingest |
| duplicate-id suffixing | `store.py:147-153` | `-2`, `-3` in file order | — | genuine repeated identical messages being collapsed |
| batch size | `store.py:124` | 5000 | memory vs commit granularity | — (performance) |
| `thash` normalization | `core.py:184-194` | NFC, casefold, curly quotes straightened, whitespace collapsed. Empty → attachment count | looser normalization = more merges in synth and resolve | the same message differing in case, quotes or spacing across exports not being merged |
| attachment-only hash | `core.py:186-187` | `\x00att:<count>` | any two attachment-only messages with the same count match | — (also a false-merge risk within the window) [inferred] |
| synth `--dedup-window` | `synth.py:17`, `cli.py:58` | 120 s | wider: merges copies with clock skew, and also distinct repeated messages | the same message logged at slightly different times by two exports appearing twice |
| synth same-source exclusion | `synth.py:103` | a record never merges within its own source | — | a person's genuine repeated messages being merged |
| synth closest-candidate pick | `synth.py:104-106` | smallest `|Δt|` | — | wrong pairing when several identical texts are close |
| synth `--prefer` | `synth.py:38,113` | none → earliest copy is primary. Unranked = 1e9 | which source's id/time/text/conversation is kept | a lossy export (e.g. SMS without reactions) being primary |
| synth `--conversations` | `synth.py:30-32`, `cli.py:60` | `shared` (≥ min(2, n) actors per conversation id) | `all` adds one-sided threads | other threads (group chats, other contacts) leaking into a pair's sequence. Conversely, one-sided threads being dropped |
| synth `--gap-days` | `synth.py:52`, `cli.py:59` | 7.0 | reporting only. Does not change the sequence | missing-coverage stretches going unnoticed |
| synth kinds | `synth.py:33` | `message`, `reaction` | — | system lines entering the sequence |
| context `-n` | `flags.py:94`, `cli.py:91` | 10 | window size in messages | — |
| context `--minutes` | `cli.py:92` | none | time window instead of a count | — |
| context `--scope` | `flags.py:100-103`, `cli.py:93` | `conversation` | `source`/`all` pull in other threads by `seq` | unrelated threads interleaving into context |
| flag time-bound sentinel | `flags.py:53-54` | ∓1e18 | — | open-ended ranges |
| export `--budget` | `export.py:68`, `cli.py:102` | 235000 chars | chunk size for the reader | over-long inputs to the analysis reader |
| export minimum room | `export.py:88-90` | header + day header + 40 | — | budgets too small to hold a line |
| export split margin | `export.py:122` | 40 chars | when to flush before continuing an oversized day | a chunk holding only a day header |
| export `--day-offset` | `export.py:144`, `cli.py:103` | 5.0 h | moves late-night messages to the previous day | after-midnight messages splitting one evening's conversation |
| export line join | `export.py:145` | blank lines dropped, ` | ` separator | text layout fidelity | multi-line messages breaking the one-line-per-message format |
| export `--seed` | `export.py:166,175`, `cli.py:104` | `"0"` (string) | label assignment and sample choice | position/letter bias. Balanced over permutation blocks |
| permutation strategy | `export.py:164-165` | all permutations ≤ 5 actors, cyclic shifts > 5 | balance quality vs block length | per-letter bias across chunks |
| export `--sample` | `export.py:174-176`, `cli.py:105` | 0 (full) | subset of chunks | — |
| export kinds rendered | `export.py:141` | `message` only. Reactions inline | — | system lines and reactions as separate lines |
| reaction fallback text | `export.py:79` | `Reacted` | — | null reaction text |
| `--tz` (ingest) | `cli.py:32`, `store.py:89` | `UTC` | every naive time, all `local` renderings for UTC-only sources, and therefore ids and export days | wrong-zone local times |
| `--store` | `cli.py:24` | `$INTAKE_STORE` or `./intake_store` | — | — |

---

## 9. Known gaps and edge cases

From the code and runs:

1. **Flags are orphaned on id change.** Re-ingesting with a different `--tz` or edited files changes ids. `flags`/`flag_members` rows remain
   and point at missing ids (`store.py:90-92` does not touch them; `flags.py:83-86`) [run].
2. **`--prefer` can break time order in `sequence.jsonl`.** The preferred copy replaces the primary in place, keeping the
   earlier copy's position but its own `ts_utc`. [run] With `--prefer sms`: seq 5 = `01:16:02Z`, seq 6 = `01:16:01Z`. The test
   that asserts sorted `ts_utc` (`test_pipeline.py:132`) runs without `--prefer`.
3. **Remap applies only at emit time** (`synth.py:73-74`). A remap created after a record was emitted (the duplicate arrives after the
   pending window) is not applied to earlier `reply_to`. Under the current merge rule a duplicate must be within the window, so
   this is bounded by `window` [inferred].
4. **Qualified actor-map conflicts are silent.** The alphabetically last actor wins (`actors.py:134,138`) [run]. Bare conflicts abort.
5. **Bare phone entries compare full digits.** `+15550100` does not match `5550100` (`core.py:202-204`). Only `resolve` has a suffix
   rule (`actors.py:231-234`).
6. **`resolve` cannot link a named account to `Me`.** Example: fb `Alex Doe` ↔ imsg `Me`. No rule covers it, so the operator map is needed [run].
7. **Doc/code divergence in `resolve`.** The docs say "normalized text ≥ 8 chars" (`docs/modules/intake.md:147`). The code uses raw `length(text)`
   (`actors.py:238`).
8. **`min_len` is not on the CLI** (`cli.py:143` passes only window and min_shared).
9. **The `actors apply` output also prints the identity list** (`cli.py:136-141`). The docs describe apply and list as separate actions.
10. **Export header says "Conversation, complete"** while the synthesized stream interleaves several conversation ids and sources
    with no marker. Conversation and source are dropped from chunk text (`export.py:188-201`) [run: fb, imsg and sms lines
    interleaved].
11. **DST fall-back shows non-monotonic clock times within one day.** [run] `01:30 A` then `01:10 B`, because
    `HH:MM` is wall time with the offset stripped (`export.py:45-51`).
12. **Edits, replies, `time_inferred` and `meta` are not rendered** in chunks (`export.py:141-153`). `[unsent]` shows only when
    the text is empty.
13. **Per-speaker `--log` export renders no reactions.** The targets belong to other speakers, so they appear only as
    `reactions_unrendered` [run]. `--only-actor` is ignored in `--log` mode, because the CLI does not pass it (`cli.py:120`).
14. **`manifest.input` is always the base name.** It reads `"sequence.jsonl"` for every synth export, because `source_name` is never set by the CLI
    (`export.py:213`, `cli.py:117`).
15. **`--seed` type differs between CLI and library.** The CLI passes a string (`cli.py:104`) and the function default is the int `0` (`export.py:68`). `Random("0")` and
    `Random(0)` give different sequences, so direct library calls and CLI calls with "the same" seed differ [inferred].
16. **`--sample` leaves holes in chunk numbering**, and `chunks_total` counts unsampled chunks. `reactions_rendered` counts all
    chunks, including unsampled ones (`export.py:150-151,174-176`) [inferred from code].
17. **Oversized messages are cut by character count** with no word boundary (`export.py:227-238`).
18. **`seq` is recomputed globally on every ingest** (`store.py:162-164`), so `seq` values in old `context --json` / `mine` output
    are not stable across ingests. Ids are stable. The docs state this (`docs/modules/intake.md:113,122-123`).
19. **Re-ingesting the same files under a new source name** duplicates them in the index. They are merged only by synth, and only
    across different sources (§4.4).
20. **`source.json` `files[].path`** stores the path as typed, so byte-identity of `source.json` depends on the invocation
    path [run].
21. **`conversations=shared` uses per-source conversation ids.** A thread exported from one side only (where only one actor appears in that
    export) is dropped from a two-actor sequence [inferred from `synth.py:31-32`].
22. **Unmatched speakers disappear** from synth and export without a warning (§3.4).
23. **The default store `./intake_store` is relative to the cwd.** `.gitignore` covers only `tests/tmp/`, `__pycache__/` and `*.pyc`
    (`.gitignore:1-3`), so a store created inside `modules/` is not ignored [inferred].
24. **SQLite `UPDATE … FROM`** requires version ≥ 3.33 (`store.py:155,159,162`) [inferred].

---

## 10. Tests

How to run (README `README.md:26`, `docs/modules/intake.md:292`), from `modules/`:
```sh
python3 -m unittest discover -s intake/tests -t .          # all intake tests
python3 -m unittest intake.tests.test_pipeline -v          # this scope only
```
Scratch output goes to `modules/intake/tests/tmp/`, which is git-ignored (`.gitignore:1`, `helpers.py:8,15-19`).

**Actual result (2026-12-10, Python 3, SQLite 3.53.1):**
- The full suite ran 48 tests in 23.5 s: **OK**.
  - `test_large.py`: stream-parse of 200,000 messages (28.4 MB JSON) took 11.5 s traced, peak 5.3 MB.
  - Ingest of 200,000 WhatsApp messages took 9.4 s, about 21,230 msg/s.
- `test_pipeline` alone ran 22 tests in 0.46 s: **OK**.
- `git status` was clean afterwards.

Fixture: `helpers.standard_store` (`helpers.py:73-80`) ingests `imessage/` (imsg), `sms.xml` (sms) and `facebook/` (fb),
all with `--tz America/New_York`, then applies `fixtures/actors.yaml`.

Coverage of `test_pipeline.py`:

| test | covers |
|---|---|
| `Separation.test_each_log_holds_only_its_speaker` (`:17-36`) | no other speaker's identity/display in a log; ids belong to the owner; no `identity` key; `c_` conversation ids |
| `Separation.test_index_columns` (`:38-46`) | required columns populated; `seq` is 1…n and time-ordered |
| `Separation.test_reingest_keeps_ids` (`:48-53`) | identical ids after re-ingest |
| `FlagsContext.test_flag_id_and_context_all_speakers` (`:62-71`) | single-id flag; context `-n 2` has both actors, 2 before, seq-ordered |
| `FlagsContext.test_id_range_and_time_range` (`:73-82`) | id range size = pos span; time range with `--tz`; `--minutes` context |
| `FlagsContext.test_range_across_speakers_refused` (`:84-87`) | cross-speaker id range → SystemExit |
| `FlagsContext.test_mine` (`:89-102`) | text format headers and `>>`; jsonl with `--scope all` |
| `ActorsSynth.test_yaml_subset` (`:106-110`) | fixture map parsing; quoted `#`, inline lists |
| `ActorsSynth.test_resolve_proposals` (`:112-120`) | `Me` grouping, phone grouping, identical-message evidence (`--min-shared 1`) |
| `ActorsSynth.test_synthesize_dedup_provenance_report` (`:122-142`) | dedup counts, provenance, seq/time order, single-source messages kept, per-source and sequence gaps (`--gap-days 1`), overlaps |
| `ActorsSynth.test_prefer_source_and_reaction_remap` (`:144-151`) | `--prefer sms` primary; reaction `react_to` remapped |
| `ActorsSynth.test_unknown_actor` (`:153-156`) | unknown actor → SystemExit |
| `Export.test_format` (`:171-185`) | header/day/line regexes, inline reaction, no actor names in text, labels in manifest, full coverage |
| `Export.test_day_offset` (`:187-195`) | 01:30 belongs to the previous day with offset 5, not with 0 |
| `Export.test_budget_and_balance` (`:197-207`) | every chunk ≤ budget and starts with a day header; label balance; message totals |
| `Export.test_oversized_message_is_split` (`:209-220`) | 1000-char message across chunks ≤ 300, reassembles exactly |
| `Export.test_per_speaker_only` (`:222-233`) | `--only-actor`; `--log` mode = per-speaker, 5 messages |
| `Export.test_sample` (`:235-238`) | `--sample 2` writes 2 files, coverage `sample` |
| `Determinism.test_byte_identical` (`:250-256`) | two builds (5 sources + synth + export) byte-identical except SQLite |
| `Determinism.test_seed_changes_labels_only` (`:258-265`) | seed changes labels, not day ranges |
| `EntryPoints.test_script_and_module` (`:269-276`) | both entry points `--help`, preface string, all subcommands listed |
| `EntryPoints.test_stats` (`:278-282`) | sources and actors in `stats` |

Not covered by any test in scope [code reading]:
- `--conversations all` and `--sources`;
- `context --scope source`, and `context --id`;
- qualified-vs-bare precedence and conflicts;
- JSON actor maps;
- the resolve phone-suffix rule;
- flag survival or orphaning after re-ingest;
- `--prefer` time order;
- more than 5 actors (cyclic-shift labels);
- `stats --source`;
- `actors show`/`list` output;
- automatic re-application of a stored map on a later ingest.
