**Auditing fictitious narratives against benchmark.**
This module is prefaced this way because synthetic narratives will be generated, specific
factors in them changed, and the analysis tool's output measured to gauge its effectiveness.

# Chat Intake (modules/intake)

**Source of record:** the project owner's specification, quoted verbatim:

> "Ensure that large text files and chat exports can be ingested such that each speaker is first
> cleanly separated into their own timestamped chatlog independent of anyone else, but indexed so
> that metaanalysis can return to flagged interest areas for context mining. We also want to be
> sure we can ingest chat logs from text, social exports, etc and ensure that if the actors are the
> same, a complete sequence can be synthesized & then fed into the analysis tool. preface this
> module with "auditing fictitious narratives against benchmark" for the reason that we will
> generate more synthetic narratives, change specific factors, and measure your output to gauge
> tool effectiveness."

Code: `modules/intake/` (Python 3 standard library only). Tests: `modules/intake/tests/`.

## 1. Pipeline

```
 files / directories
        │  ingest (streaming adapters, auto-detected, --adapter overrides)
        ▼
 normalized records ──► index.sqlite (every record: id, seq, actor, source, conversation,
        │                UTC time, position in its speaker log, reply/reaction target)
        ▼
 per-speaker logs: sources/<source>/speakers/<speaker>.jsonl + .txt
        │  (one log per speaker per source, that speaker's records only)
        ▼
 flags / context / mine      (index: from a flagged spot in one log back to the full exchange)
        ▼
 actor map (actors apply; resolve proposes)  ──► same actor across sources
        ▼
 synthesize ──► synth/<name>/sequence.jsonl + report.json  (merged, de-duplicated, provenance)
        ▼
 export-analysis ──► chunk_NNN.txt + manifest.json  (analysis reader format)
```

1. **Ingest.** Each file is read as a stream (line by line, incrementally parsed JSON, pull-parsed
   XML, csv.reader); nothing loads a whole export. Records are written to the index in batches,
   then ordered there, so exports stored newest-first (Facebook) or out of order still produce
   chronological logs. Re-ingesting under the same `--source` name replaces that source; message
   ids stay the same.
2. **Per-speaker separation first.** For every source, one log per speaker holds only that
   speaker's own records: messages, the reactions/tapbacks that speaker made (as events pointing
   to a target message id), and system actions attributed to that speaker. A log carries no
   other speaker's text, names or reaction content; conversations appear only as opaque ids
   (`c_…`), and replies/reactions only as target message ids.
3. **Index.** One SQLite file for the whole store. It is how analysis returns from a spot in
   one speaker's log to the exchange around it.
4. **Flags / context / mine.** Flags are named, carry a note, and cover one message, an id range
   or a time range in one speaker's log. `context` returns the surrounding conversation from all
   speakers; `mine` writes the context windows of every flag of a name into one file.
5. **Actor map.** Declares which identities in which sources are the same actor. `resolve`
   proposes a map with its evidence for the operator to confirm.
6. **Synthesize.** Merges all sources for a chosen set of actors into one chronological sequence,
   de-duplicating messages present in more than one export, keeping per-message provenance and
   reporting gaps and overlaps per source.
7. **Export.** Writes the sequence (or one actor alone) as chunk files in the analysis reader
   format with a manifest.

## 2. Store layout

```
<store>/index.sqlite
<store>/sources/<source>/source.json                 files, adapters, zone, speakers, conversations
<store>/sources/<source>/speakers/<speaker>.jsonl    one speaker's log (JSONL)
<store>/sources/<source>/speakers/<speaker>.txt      plain-text rendering of the same log
<store>/synth/<name>/sequence.jsonl                  synthesized sequence
<store>/synth/<name>/report.json                     gaps, overlaps, duplicates per source
```

`<speaker>` is the identity made file-safe; when a source gives a display name that differs from
the identity, it is `<display>__<identity>` (e.g. `Sam__+15550100`, `Alex__user1001`).
Pseudo-identities start with `_`: `_system` (WhatsApp system lines), `_unattributed` (Discord
reactions without a user list).

## 3. Data schemas

### 3.1 Per-speaker log record (`speakers/<speaker>.jsonl`, one object per line, ordered by `pos`)

| field | meaning |
|---|---|
| `id` | stable message id, `m_` + 16 hex (SHA-1 of source, conversation, UTC time, identity, kind, text, reaction, target); identical records at the same instant get `-2`, `-3` … in file order |
| `pos` | 1-based position in this log |
| `conversation` | opaque conversation id `c_` + 10 hex (the raw label is in the index and `source.json`) |
| `kind` | `message`, `reaction` or `system` |
| `ts_utc` | UTC time, `2023-11-05T06:10:00Z` (milliseconds kept when the source has them) |
| `local` | original local wall time with its offset, `2023-11-05T01:10:00-05:00` |
| `tz` | IANA zone (`America/New_York`) or, when only an offset is known, `+02:00` |
| `text` | message text, newlines preserved |
| `attachments` | list of attachment paths / names / markers |
| `edited`, `unsent` | booleans |
| `reply_to` | id of the message this one replies to, or null |
| `react_to`, `reaction` | for reactions: target message id and the reaction (`Loved`, `❤`, `👍` …) |
| `time_inferred` | true when the source gives no time for the event (iMessage tapbacks, Facebook/Discord reactions): the target's time is used |
| `meta` | source extras: `receipt` (iMessage read receipt), `edit_markers`, `is_reply`, `ambiguous_local` / `nonexistent_local` (DST), `share_link`, `media_type`, `count` … |

Plain-text rendering (`.txt`), one line per record, continuation lines indented with a tab:

```
2023-11-04T21:17:30-04:00 m_f6d822b6e247973f [c_2dc6d6aef2] Great. Bring the map.
2023-11-04T21:16:01-04:00 m_a555b62ef1c0b909 [c_2dc6d6aef2] (reaction Loved -> m_9acf225ecda99b5c)
2023-11-04T21:18:00-04:00 m_95f42e6e8bded790 [c_2dc6d6aef2] Line one [attachment: IMG_0001.jpeg] (reply to m_…) (edited)
```

### 3.2 Index (`index.sqlite`)

| table | columns |
|---|---|
| `messages` | `id`, `seq` (global sequence number over the whole store, ordered by UTC time, then source, then file order; recomputed when a source is added), `source`, `conversation`, `identity`, `display`, `speaker` (log name), `actor` (from the actor map), `kind`, `ts_utc`, `epoch`, `local`, `tz`, `pos` (position in its speaker log), `src_order`, `native_id`, `reply_native`, `react_native`, `reply_to`, `react_to`, `reaction`, `text`, `attachments` (JSON), `edited`, `unsent`, `time_inferred`, `thash` (hash of normalized text, for de-duplication), `meta` (JSON) |
| `sources` | `source`, `info` (JSON: adapters, files, zone, record count) |
| `conversations` | `conv_id`, `source`, `label` (raw conversation name: file name, thread folder, chat id, channel id, address) |
| `speakers` | `source`, `identity`, `speaker`, `display`, `messages`, `log` |
| `flags` | `flag_id`, `name`, `note`, `source`, `speaker`, `start_id`, `end_id`, `start_utc`, `end_utc` |
| `flag_members` | `flag_id`, `message_id` |
| `actor_map` | `source`, `identity`, `actor` (resolved mapping) |
| `kv` | `actor_map` (the applied map, re-applied after every ingest) |

`seq` lives only in the index (logs carry the stable `id` and `pos`), so adding sources never
makes a log stale.

### 3.3 Actor map (YAML or JSON)

```yaml
actors:
  alex:
    identities:
      - "imsg:Me"          # <source>:<identity> = this identity in this source only
      - sms:Me
      - Alex Doe           # bare = this identity or display name in any source
  sam:
    identities: ["+15550100", "Sam River", "sam@example.com"]
```

A qualified `<source>:<identity>` entry wins. A bare entry matches an identity or display name
whose normalized key is equal: phone numbers by digits, emails lower-cased, names case-folded
with whitespace collapsed. JSON form: `{"actors": {"alex": {"identities": [...]}}}` (or
`{"alex": [...]}`). The YAML reader handles the subset shown (mappings, `- item` lists, `[a, b]`
lists, quotes, `#` comments).

`resolve` proposes a map in this format (YAML with evidence as comments, or JSON with an
`evidence` list). Evidence types: same normalized identity or display name; both are the
exporting account (`Me`) of their export; phone numbers equal on their last ≥7 digits;
N identical messages (normalized text ≥ 8 chars) within `--window` seconds across two sources.

### 3.4 Synthesized sequence (`synth/<name>/sequence.jsonl`)

One object per line, chronological: `seq` (1…n), `id` (primary copy), `actor`, `kind`,
`ts_utc`, `local`, `tz`, `text`, `attachments`, `edited`, `unsent`, `reply_to`, `react_to`
(both remapped to primary ids), `reaction`, `time_inferred`, `source`, `conversation`, and
`provenance`: every copy of this message as `{source, id, conversation, ts_utc}`, primary first.

De-duplication: two records are the same message when they come from different sources, have the
same actor, the same normalized text (case-folded, whitespace collapsed, curly quotes
straightened; attachment-only messages compare by attachment count), and times within
`--dedup-window` seconds (default 120). Reactions compare by actor, reaction and (remapped)
target. A record never merges with another from its own source. The earliest copy is primary
unless `--prefer` ranks another source higher.

`report.json`: `name`, `actors`, `messages`, `dedup_window_seconds`, `gap_days`, `prefer`,
`conversations`, per source `{source, records, kept, duplicates, first_utc, last_utc, gaps:
[{from, to, days}]}`, `overlaps: [{sources: [a, b], from, to, shared_messages}]` and
`sequence_gaps` (silences in the merged sequence longer than `--gap-days`, default 7).

### 3.5 Analysis reader format (`export-analysis`)

```
# Conversation, complete for 2023-11-04 to 2023-11-05. Speakers: A and B. Times are local.
## 2023-11-04 Sat
21:15 A: Hey, are we still on for tomorrow?
21:16 B: Yes! Looking forward to it. / [Loved by A]
21:18 B: Line one of a long note | line three after a blank line [attachment: IMG_0001.jpeg]
01:30 A: first one-thirty, before the clocks go back
## 2023-11-05 Sun
09:00 A: [unsent]
```

- Chunk files `chunk_001.txt …`, each at most `--budget` characters (default 235000), broken at
  day boundaries. A day is the local wall time minus `--day-offset` hours (default 5), so 01:30
  belongs to the previous day. A day larger than one chunk continues in the next chunk under the
  same `## day` header; a single message larger than a chunk continues on further lines with the
  same time and label.
- Line: `HH:MM <label>: <text>` in the message's own local time. Line breaks inside a message
  become ` | `; attachments render as `[attachment: <file name>]`, unsent messages as `[unsent]`.
  Each reaction to the message is appended as ` / [<reaction> by <label>]`.
- Labels: neutral letters `A`, `B`, … (`AA` after `Z`), assigned at random per chunk from
  `--seed` and balanced: chunks take successive shuffled blocks of all label permutations
  (cyclic shifts above five actors), so each actor holds each letter equally often over every
  block. The header lists every exported actor's label.
- `manifest.json`: `format`, `input`, `mode` (`synthesized` or `per-speaker`), `actors`,
  `budget`, `day_offset_hours`, `seed`, `coverage`, `chunks_total`, `messages`,
  `reactions_total`, `reactions_rendered`, `reactions_unrendered` (reactions whose target is not
  in the export), and per chunk `{file, first_day, last_day, first_utc, last_utc, messages,
  messages_by_actor, reactions, chars, labels: {"A": actor, …}}`. The label-to-actor mapping is
  only in the manifest, never in chunk text.
- Coverage: full by default (every message, no sampling). `--sample N` writes N chunks chosen by
  the seed instead.
- Per-speaker-only: `--only-actor <actor>` renders one actor's records from a sequence alone;
  `--log <speaker>.jsonl` renders a per-speaker log alone.

### 3.6 Determinism

The same input, options and seed give byte-identical logs, `source.json`, sequence, report,
chunks and manifest (ids are content hashes; every ordering has a total tie-break; JSON keys are
in fixed order; no wall-clock times are written). The SQLite file itself is not byte-compared.

## 4. Time zones

Every record stores UTC plus the original local time and zone.

- Sources with zone-less local times (iMessage text, WhatsApp, plain text, generic sources
  without an offset): the zone is `--tz` (IANA name, default `UTC`). Fall-back ambiguous times
  take the earlier reading unless that would put the message before the previous one in the same
  conversation, in which case the later reading is used (`meta.ambiguous_local`). Spring-forward
  times that do not exist are read with the pre-transition offset (`meta.nonexistent_local`).
- Sources with UTC only (Facebook/Instagram `timestamp_ms`, SMS XML `date`, epoch columns):
  UTC is exact; `local` is rendered in `--tz`.
- Sources with an offset (Discord ISO timestamps, ISO strings with offsets): `local` keeps the
  source's own offset and `tz` is that offset.
- Telegram: UTC from `date_unixtime`; the exporter's offset from `date − date_unixtime`.

## 5. Adapters

Detected from extension and first lines/bytes; `--adapter <name>` overrides. Directories are
walked recursively in sorted order and every recognized file is ingested into the one source.

| name | accepts |
|---|---|
| `imessage` | imessage-exporter text: timestamp line `Oct 02, 2023  9:15:22 AM`, optionally followed by ` (Read by them after 2 seconds)` (kept as `meta.receipt`); next line the sender (`Me`, phone number, email or contact name); body line(s) (blank lines inside a body are kept); a blank line ends the message once the next timestamp line arrives. In the body: attachment paths (`/…`, `~/…`, `…/Attachments/…`) → `attachments`; `Sticker from …[: path]` → `sticker[:path]` attachment; `Tapbacks:` followed by lines `<Reaction> by <who>` (e.g. `Loved by Me`) → reaction events in `<who>`'s log, pointing at the message; `This message responded to an earlier message.` → `meta.is_reply`; indented reply threads (indented timestamp / sender / text lines) are skipped entirely (never counted, never in a body) and used only to set `reply_to` on the later message they repeat; `This message was unsent.` → `unsent`; `Edited … later: …` / `This message was edited…` → `edited` (`meta.edit_markers`). Conversation: file name. |
| `whatsapp` | `.txt` export. iOS `[DD/MM/YYYY, HH:MM:SS] Name: text` and Android `M/D/YY, H:MM AM - Name: text` (also 24-hour, `.`/`-` date separators, 2- or 4-digit years, narrow no-break space before AM/PM, leading U+200E). Day/month order `--date-order dmy|mdy|ymd`, or `auto`: decided from the file's own dates (a first field > 12 means day first, a second > 12 month first), else day first, or month first for the Android form with AM/PM. Lines without a header continue the previous message. A header without `Name: ` is a system line (`_system`). `<Media omitted>`, `image/video/audio/sticker/GIF/document omitted`, `<attached: …>` → attachment; `This message was deleted` / `You deleted this message` → `unsent`; trailing `<This message was edited>` → `edited`. Conversation: file name. |
| `facebook`, `instagram` | Messenger / Instagram JSON (`message_1.json` …): top-level `messages` array of `{sender_name, timestamp_ms, content, photos/videos/audio_files/files/gifs [{uri}], sticker {uri}, share {link}, reactions [{reaction, actor[, timestamp]}], is_unsent, call_duration, type}`; also the newer `senderName` / `timestamp` / `text` / `media` keys. Mojibake (UTF-8 bytes escaped as latin-1 code points, e.g. `Ã©`) is repaired on every string (`--fix-mojibake off` disables). Reactions → events in the reactor's log. Conversation: thread folder name. `instagram` is chosen when the path contains "instagram". |
| `telegram` | Telegram Desktop `result.json`: a single chat (`name`, `type`, `id`, `messages`) or a full export (`chats.list[]`, `left_chats.list[]`). Messages `{id, type: message|service, date, date_unixtime, from, from_id, text (string or list of strings and {type, text}), reply_to_message_id, edited, photo, file, media_type, sticker_emoji, forwarded_from, reactions [{emoji, count, recent [{from, from_id, date}]}]}`. Identity: `from_id`, display `from`. Service messages → `system` records of their `actor_id`. Conversation: chat id. |
| `discord` | DiscordChatExporter JSON: `{guild, channel {id, name}, messages [{id, type, timestamp, timestampEdited, isPinned, content, author {id, name, nickname}, attachments [{fileName, url}], stickers [{name}], reactions [{emoji {name}, count, users [{id, name, nickname}]}], reference {messageId}}]}`. Identity: author id, display nickname or name. Reactions with users → events per user; the remainder of `count` → one `_unattributed` event with `meta.count`. Conversation: channel id. |
| `discord-csv` | DiscordChatExporter CSV with header `AuthorID,Author,Date,Content,Attachments,Reactions` (multi-line quoted content; comma-separated attachments; the Reactions cell, which names no users, → `_unattributed` event). |
| `sms-xml` | Android "SMS Backup & Restore" XML: `<sms address date type body contact_name/>` (type 1 received from `address`; 2, 4, 5, 6 sent by `Me`) and `<mms date msg_box address contact_name><parts><part ct text name cl/></parts><addrs><addr address type/></addrs></mms>` (msg_box 2 sent by `Me`, else the `addr` of type 137; `text/plain` parts → text, other parts except SMIL → attachments). `date` is epoch milliseconds. Emoji written as UTF-16 surrogate character references (`&#55357;&#56832;`) are recombined. Conversation: address (group MMS: sorted addresses joined by `~`). |
| `csv`, `tsv` | Header row required. Columns by `--col-time --col-speaker --col-text --col-conversation --col-id --col-reply --col-react --col-reaction` (header name or 0-based index); unmapped ones are guessed from common names (`timestamp/time/date…`, `speaker/sender/author/from…`, `text/message/content/body…`). `--delimiter` for other separators. A row with a `react` value is a reaction to that id. |
| `jsonl` | One JSON object per line; the same `--col-*` flags take dotted paths (`user.name`). |
| `text` | Plain text, one message per line: `timestamp<sep>speaker: text`. Timestamp `YYYY-MM-DD HH:MM[:SS[.fff]][Z|±HH:MM]` (or `T` separator) or any `[bracketed]` timestamp. `--sep` sets the separator regex (default tab, ` - `, `|`, `,` or whitespace); `--line-regex` replaces the whole pattern (named groups `ts`, `speaker`, `text`). Non-matching lines continue the previous message. |

Time cells in generic sources: epoch seconds / milliseconds / microseconds, ISO-8601, `--time-format`
(strptime), or common forms (`MM/DD/YYYY h:mm AM`, `DD-Mon-YY h:mm AM`, `Mon DD, YYYY h:mm:ss AM`,
`YYYY/MM/DD HH:MM[:SS]`, `DD.MM.YYYY HH:MM[:SS]`).

## 6. CLI reference

`python3 -m intake [--store DIR] <subcommand>` (run from `modules/`), or
`python3 modules/intake/intake.py …`. The store defaults to `./intake_store` or `$INTAKE_STORE`.

| subcommand | purpose and options |
|---|---|
| `ingest PATH… [--source NAME] [--adapter A] [--tz ZONE] [--date-order auto\|dmy\|mdy\|ymd] [--fix-mojibake auto\|off] [--conversation NAME] [--col-* …] [--delimiter D] [--time-format F] [--sep RX] [--line-regex RX]` | stream files/directories into the index and per-speaker logs; prints the source summary |
| `actors list` / `actors apply MAP` / `actors show` | list identities per source with counts and mapped actor; apply a map (stored and re-applied after later ingests); show the stored map |
| `resolve [-o FILE] [--format yaml\|json] [--window S] [--min-shared N]` | propose an actor map with evidence |
| `synthesize --actors a,b [--map MAP] [--name N] [--dedup-window S] [--gap-days D] [--conversations shared\|all] [--prefer src1,src2] [--sources s1,s2] [-o DIR]` | merged sequence + report. `shared` (default) takes conversations in which at least two of the chosen actors speak (any conversation of the actor when one actor is chosen); `all` takes every conversation of the chosen actors |
| `flag --name N [--note T] (--id ID \| --from-id ID --to-id ID \| --source S --speaker SP --from-time T --to-time T [--tz Z])` | attach a flag; an id range must lie in one speaker log; naive times use `--tz` |
| `flag --list [--name N]` | list flags |
| `context (--flag F \| --id ID) [-n N \| --minutes T] [--scope conversation\|source\|all] [--json]` | the surrounding exchange from all speakers, N messages (default 10) or T minutes either side of the flagged span, in `seq` order; flagged lines are marked `>>` |
| `mine --name N -o FILE [-n N \| --minutes T] [--scope …] [--format text\|jsonl]` | every flag of a name with its context window, one file |
| `export-analysis (--synth NAME\|PATH \| --log SPEAKER.jsonl [--actor-name A]) -o DIR [--only-actor A] [--budget 235000] [--day-offset 5] [--seed 0] [--sample N]` | analysis reader chunks + manifest |
| `stats [--source S]` | records, kinds, conversations, speakers per source; flags; actors |

Examples:

```sh
cd modules
S=../work/store
python3 -m intake --store $S ingest ~/exports/imessage/+15550100.txt --source imsg --tz America/New_York
python3 -m intake --store $S ingest ~/exports/WhatsApp\ Chat\ with\ Sam.txt --source wa --tz Europe/London
python3 -m intake --store $S ingest ~/exports/facebook/messages/inbox/samriver_123 --source fb --tz America/New_York
python3 -m intake --store $S ingest ~/exports/sms-backup.xml --source sms --tz America/New_York
python3 -m intake --store $S ingest chat.csv --source notes --col-time sent --col-speaker who --col-text msg --time-format "%d/%m/%Y %H:%M"

python3 -m intake --store $S resolve -o actors.yaml            # review / edit
python3 -m intake --store $S actors apply actors.yaml
python3 -m intake --store $S synthesize --actors alex,sam --prefer imsg

python3 -m intake --store $S flag --name turbulence --note "escalation" --id m_f6d822b6e247973f
python3 -m intake --store $S flag --name turbulence --source wa --speaker Sam \
        --from-time 2023-10-02T21:00 --to-time 2023-10-02T23:30 --tz Europe/London
python3 -m intake --store $S context --flag 1 -n 15
python3 -m intake --store $S mine --name turbulence -o turbulence.txt --minutes 30

python3 -m intake --store $S export-analysis --synth alex-sam -o export --seed 11
python3 -m intake --store $S export-analysis --synth alex-sam -o export-sam --only-actor sam
```

## 7. Tests

From `modules/`: `python3 -m unittest discover -s intake/tests -t .`

Synthetic fixtures (`tests/fixtures/`, invented names and +1555 numbers) cover every adapter,
reply-thread de-duplication, multi-line messages, DST fall-back and spring-forward, zone and
offset handling, mojibake repair, surrogate-pair emoji, per-speaker separation, flags by id /
id range / time range, context and mine, actor-map parsing and resolve, cross-source
de-duplication with provenance and source preference, gap/overlap reports, the export format
(budget, day offset, balanced labels, oversized messages, per-speaker export, sampling),
byte-identical determinism and both entry points. `test_large.py` generates a 200,000-message
WhatsApp file (ingest throughput) and a 200,000-message Facebook JSON (streaming parse with
bounded traced memory). Scratch output goes to `tests/tmp/` (git-ignored).

## 8. How the specification was read

- "each speaker … into their own timestamped chatlog": one log per speaker per source; the same
  person in two sources has two logs until the actor map joins them in `synthesize`.
- "independent of anyone else": logs reference other records only by id and conversations only
  by opaque id; the speaker's own text is kept verbatim.
- Reactions are events of the reactor; where a source gives no reaction time, the target's time
  is used and `time_inferred` is set.
- "a complete sequence" for a set of actors: by default the conversations the chosen actors
  share (`--conversations all` widens it); records by other people in those conversations are
  not part of the actors' sequence.
- "full coverage (default, no sampling)": every message is exported unless `--sample N` is given.
- Reactions render on their target's line; reactions whose target is outside the export are
  counted in the manifest as `reactions_unrendered`.
