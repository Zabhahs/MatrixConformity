# Intake, front half: file detection, adapters, normalized records

Scope: `modules/intake/adapters/*.py`, `modules/intake/core.py`, `modules/intake/jsonstream.py`,
`modules/intake/intake.py`, `modules/intake/__init__.py`, `modules/intake/__main__.py`, and the
hand-over point into `modules/intake/store.py` (`ingest`). Downstream stages (store finalization,
actors, flags, synth, export) are documented elsewhere.

Paths below are relative to the repository root. `file:line` references were taken from the code as
it is at the time of writing. Labels used:

- **[code]**: implemented in code (the line reference shows where).
- **[docs]**: stated in `docs/modules/intake.md` or `modules/intake/README.md`.
- **[inferred]**: a consequence read from the code, or seen in a scratch probe run against the code
  (not covered by a repository test).

---

## 1. What this stage does

The ingest front half takes files or directories named on the `ingest` command line, decides per
file which source adapter reads it (from the extension and the first bytes or lines, or from
`--adapter`), and streams each file through that adapter. Every adapter turns its export format into
a stream of plain Python dicts of one shape (the "normalized record", `modules/intake/core.py:13-32`),
with times converted to an aware UTC datetime plus the original local wall time and zone by a shared
`Clock` (`modules/intake/core.py:64-111`). Nothing loads a whole export: text formats are read line by
line, JSON through a structural streaming reader (`modules/intake/jsonstream.py`), XML through a pull
parser, CSV through `csv.reader`. The stream is consumed by `store.ingest`
(`modules/intake/store.py:108-128`), which hashes each record into a message id and writes it to the
SQLite index in batches.

---

## 2. Accepted inputs

### 2.1 Registry and detection (all adapters)

Registry `ADAPTERS` (`modules/intake/adapters/__init__.py:11-24`) [code]:

| `--adapter` name | reader function |
|---|---|
| `imessage` | `imessage.read` |
| `whatsapp` | `whatsapp.read` |
| `facebook` | `meta.read` |
| `instagram` | `meta.read` (same reader; only the label differs) |
| `telegram` | `telegram.read` |
| `discord` | `discord.read` |
| `discord-csv` | `discord.read_csv` |
| `sms-xml` | `smsxml.read` |
| `csv` | `generic.read_csv` |
| `tsv` | `generic.read_tsv` |
| `jsonl` | `generic.read_jsonl` |
| `text` | `generic.read_text` |

**File discovery** `iter_files` (`modules/intake/adapters/__init__.py:73-83`) [code]:
- A directory is walked recursively with `os.walk`; subdirectories and file names are sorted
  (`:78-79`). Only files whose lowercase extension is in `DATA_EXT` = `.txt .json .jsonl .ndjson .csv
  .tsv .xml .log` or no extension (`:26`), and whose name does not start with `.`, are yielded (`:80`).
- A path given explicitly as a file is always yielded, whatever its extension (`:82-83`).
- Files found inside a directory that no adapter recognizes are skipped silently; an explicitly named
  unrecognized file stops the run with `SystemExit` naming the adapters (`modules/intake/store.py:100-104`).

**Detection** `detect(path, opts)` (`modules/intake/adapters/__init__.py:41-70`) [code], applied
only when `--adapter` is `auto` (`modules/intake/store.py:99`). Exact order:

1. Extension `.xml` (`:44-45`): read the first 8192 characters (`sniff_head(path, 8192)`); if
   `smsxml.sniff` finds `<smses` or `<sms ` (`modules/intake/adapters/smsxml.py:43-44`) -> `sms-xml`,
   else **None** (no other XML format is tried).
2. Extension `.json` (`:46-54`): read the first 65536 characters (`modules/intake/jsonstream.py:135-137`,
   UTF-8, `errors="replace"`), then in this order:
   1. `meta.sniff`: text contains (`"sender_name"` or `"senderName"`) and (`timestamp_ms` or
      `"timestamp"`) (`modules/intake/adapters/meta.py:20-21`) -> `instagram` if the full path,
      lowercased, contains `instagram`, else `facebook` (`:49`).
   2. `discord.sniff`: text contains `"guild"` and `"channel"` (`modules/intake/adapters/discord.py:24-25`)
      -> `discord`.
   3. `telegram.sniff`: text contains `"date_unixtime"` or `"from_id"` or `"chats"`, or (`"messages"`
      and `"type": "personal_chat"`) (`modules/intake/adapters/telegram.py:17-19`) -> `telegram`.
   4. otherwise **None**.
3. Extension `.jsonl` or `.ndjson` (`:55-56`) -> `jsonl` unconditionally (no content check).
4. Extension `.csv` or `.tsv` (`:57-62`): read the header row with `csv.reader` (tab delimiter for
   `.tsv`, comma otherwise; encoding `utf-8-sig`, strict). If the lowercased, stripped header contains
   `authorid`, `content` and `date` (`modules/intake/adapters/discord.py:28-30`) -> `discord-csv`, else
   `tsv` / `csv` by extension.
5. Any other extension (`.txt`, `.log`, none, or anything given explicitly) (`:63-70`): read the first
   200 non-blank lines (`_first_lines`, `:29-38`, `utf-8-sig`, `errors="replace"`), then:
   1. `whatsapp.sniff`: any line matches the iOS or Android header regex (`modules/intake/adapters/whatsapp.py:41-42`)
      -> `whatsapp`.
   2. `imessage.sniff`: any line matches `TS_RE` (`modules/intake/adapters/imessage.py:33-34`) -> `imessage`.
   3. `generic.sniff_text`: any line matches the plain-text line regex, built from `--sep` /
      `--line-regex` if given (`modules/intake/adapters/generic.py:136-138`) -> `text`.
   4. otherwise **None**.

Detection is per file; one `ingest` run can use several adapters, all written into the same source
(`modules/intake/store.py:105-107`).

### 2.2 Per-adapter tables

Common to all adapters [code]: conversation defaults can be overridden for every record with
`--conversation` (each reader checks `opts.conversation` first). Every reader is a generator.

#### `whatsapp` (`modules/intake/adapters/whatsapp.py`)

| aspect | behaviour |
|---|---|
| Source export | WhatsApp "Export chat" `.txt` (iOS and Android forms) (`:1-10`). |
| File shapes | Text file. iOS header: `[DD/MM/YYYY, HH:MM:SS] Name: text` (`IOS_RE`, `:18`). Android header: `M/D/YY, H:MM AM - Name: text` or 24-hour `DD/MM/YYYY, HH:MM - Name: text` (`AND_RE`, `:19`). Date part `_D` (`:17`): 1-4 digits, separator `.` `/` or `-`, 1-2 digits, separator, 1-4 digits, optional comma, one whitespace, `H:MM` with optional `:SS`, optional AM/PM marker `[AaPp]\.?\s?[Mm]\.?`. Optional leading U+200E / U+200F. Android separator `-` or en dash U+2013. |
| Detection | Extension other than `.xml/.json/.jsonl/.ndjson/.csv/.tsv`; any of the first 200 non-blank lines matches either header (`adapters/__init__.py:64-65`). Checked before iMessage and plain text. |
| Normalisation before matching | `_norm` replaces U+202F (narrow no-break space) and U+00A0 with a space (`:26-27`). |
| Message assembly | A header line starts a message; any non-header line is appended with `\n` to the current one (`:125-136`). Lines before the first header are dropped (`:135`, `cur is None`). |
| Sender split | `SENDER_RE` `^([^:]{1,100}?):\s?(.*)$` (DOTALL) on the text after the header (`:20`, `:106`): sender = up to the first colon (1-100 chars, leading U+200E stripped, `:110`). No colon -> `system` record with identity `_system` and the whole rest as text (`:108-109`). |
| Fields extracted | identity = sender name as printed (no separate display) (`:110`, `:122`); text; attachments; edited; unsent; native_id `n<k>` where k counts headers in the file (`:107`, `:133`). No reply, reaction or receipt data (the format has none). |
| Edited | Text ending in `<This message was edited>` -> `edited=True`, suffix removed (`:23`, `:113-115`). |
| Media | Only the **first line** of the message is tested against `MEDIA_RE` (`:21`, `:116-119`): `<Media omitted>`, `image/video/audio/sticker/GIF/document/Contact card omitted`, `<attached: ...>` (case-insensitive). A match moves that line to `attachments` and the remaining lines stay as text. |
| Deleted | Whole text equal to `This message was deleted[.]` or `You deleted this message[.]` -> `unsent=True`, text emptied (`:22`, `:120-121`). |
| Timestamp | Naive wall time -> `Clock.naive(ts, conv)` with `--tz` (`:105`). Date order: see §5 (`decide_order`, `:45-62`; default rule `:96`). 2-digit years get +2000 (`:74-75`). `pm` and hour<12 -> +12; `am` and hour 12 -> 0 (`:77-81`). Seconds default 0. |
| Encoding | `utf-8-sig` with `errors="replace"` (BOM dropped; invalid bytes become U+FFFD) (`:90`, `:125`, `:143`, `:47`). |
| Conversation | `--conversation` or the file name without extension (`:86`). |
| Passes over the file | Up to four: first-header form (`:90-95`), `_has_ampm` (`:142-150`, up to ~1000 lines), `decide_order` (`:45-62`, up to 50000 headers), then the parse (`:125-136`). Skipped when `--date-order` is not `auto`. |

#### `imessage` (`modules/intake/adapters/imessage.py`)

| aspect | behaviour |
|---|---|
| Source export | imessage-exporter "txt" output, one file per conversation (`:1-12`). |
| File shapes | Text. Message block: timestamp line, sender line, body lines, optional `Tapbacks:` block, optional indented reply-thread block, blank line (`:3-7`). |
| Detection | Extension other than the JSON/CSV/XML ones; any of the first 200 non-blank lines matches `TS_RE` and none matched WhatsApp first (`adapters/__init__.py:66-67`). |
| Timestamp line | `TS_RE` `^([A-Z][a-z]{2} \d{1,2}, \d{4})\s+(\d{1,2}:\d{2}:\d{2}\s?[AP]M)(?:\s+\((.*)\))?\s*$` (`:19`): English 3-letter month, 12-hour clock with seconds and AM/PM, optional parenthesised suffix kept as the read receipt. Only matched on **non-indented** lines for new messages (`:80-87`). Parsed with `strptime("%b %d, %Y %I:%M:%S %p")` after replacing U+202F with a space and collapsing a double space (`:28-30`). |
| Sender | The first non-blank line after the timestamp (`:90-94`), verbatim (`Me`, phone, email or contact name). A block with no sender line is dropped (`:50-51`). |
| Body | Remaining lines, with blank lines inside the body kept; leading and trailing blank lines trimmed (`:53-56`, `:135`). |
| Lines removed from the body | Exact `Tapbacks:` -> tapback state (`:116-118`); lines `<Reaction> by <who>` in that state -> reactions (`TAPBACK_RE`, `:21`, `:108-115`); exact `This message responded to an earlier message.` -> `meta.is_reply` (`:20`, `:119-121`, `:63-64`); any line matching `UNSENT_RE` (`This message was unsent...` or any line containing `unsent this message`, case-insensitive) -> `unsent=True` (`:22`, `:122-124`); any line matching `EDITED_RE` (`This message was edited...`, `Edited N unit later/after...`, `Edited on ...`, `Edited at ...`) -> `edited=True` and the line kept in `meta.edit_markers` (`:23`, `:125-127`, `:60-61`); `Sticker from <x>[: <path>]` -> attachment `sticker[:<path>]` (`:24`, `:128-131`); a line matching `PATH_RE` (starts with `/`, `~/`, a drive letter, or `attachments/` and ends with a 2-5 char extension, or contains `/Attachments/`) -> attachment (`:25`, `:132-134`). |
| Reply threads | An **indented** line matching `TS_RE` starts the thread state (`:95-99`); the first non-blank indented line after it is taken as the quoted sender, and `(timestamp, sender)` is recorded as a child of the current message (`:100-105`, `:65-66`). Thread lines never enter a body and never become records. A later top-level message with the same naive timestamp and sender gets `reply_native` = the parent's native id (`:62`). |
| Fields extracted | identity, text, attachments, edited, unsent, native_id `n<k>` (`:47`), reply_native, `meta.receipt`, `meta.edit_markers`, `meta.is_reply`; plus one `reaction` record per tapback with identity `<who>`, `reaction=<Reaction>` (e.g. `Loved`), `react_native` = the message's native id, native id `n<k>:t<j>`, the message's own time, `time_inferred=True` (`:70-73`). |
| Timestamp / zone | Naive -> `Clock.naive(ts, conv)` with `--tz` (`:57`). |
| Encoding | `utf-8-sig`, `errors="replace"` (`:77`). |
| Conversation | `--conversation` or the file name without extension (`:38`). |
| Dropped | Lines before the first timestamp (`:88-89`); thread blocks; the marker lines listed above; blocks without a sender. |

#### `facebook` / `instagram` (`modules/intake/adapters/meta.py`)

| aspect | behaviour |
|---|---|
| Source export | Facebook Messenger and Instagram "Download your information" JSON, `message_1.json`, `message_2.json`, ... per thread folder (`:1-11`). JSON only; no HTML reader exists in the code. |
| File shapes | One JSON object with a top-level `messages` array; only that top-level array is read (`iter_arrays(f, targets={"messages"})`, no descend, `:30`). A bare top-level array is also read as the message list (`jsonstream.py:74-77`). Keys per message: `sender_name`/`senderName`, `timestamp_ms`/`timestamp`, `content`/`text`, media lists, `sticker`, `share`, `call_duration`, `type`, `reactions`, `is_unsent`/`isUnsent` (`:33-58`). |
| Detection | `.json` and `meta.sniff` within the first 65536 chars; checked before Discord and Telegram. `instagram` iff the path contains `instagram` (case-insensitive) (`adapters/__init__.py:48-49`). |
| Fields extracted | identity = sender name (`:33`); text = `content` or `text` (`:40`); attachments = `uri` (or `str(item)`) of every item in `photos, videos, audio_files, files, gifs, media` (`MEDIA_KEYS`, `:17`, `:41-44`), plus `sticker:<uri>` (`:45-46`); `meta.share_link` (`:48-50`), `meta.call_duration` (`:51-52`), `meta.type` when not `Generic` (`:53-54`); `unsent` (`:57`); native_id `<file stem>:<index in file>` (`:55`). Reactions: one `reaction` record per entry with an `actor`, identity = actor, `reaction` value, native id `<nid>:r<j>`, `react_native` = message nid (`:58-70`). |
| Timestamp / zone | Epoch: value > 1e11 is treated as milliseconds, else seconds (`:37-38`, `:65`). `Clock.epoch`: exact UTC, `local` rendered in `--tz` (`core.py:102-104`). Reaction with its own `timestamp` uses it (`time_inferred=False`), else the message's time with `time_inferred=True` (`:62-68`). |
| Encoding | Opened `encoding="utf-8"`, strict (`:29`). Mojibake repair on by default: every string and dict key in the message is re-encoded latin-1 -> decoded UTF-8 when it is non-ASCII and that round-trip succeeds (`core.py:215-232`, `:31-32`); `--fix-mojibake off` disables (`:28`). |
| Conversation | `--conversation`, else the parent folder name if the file stem starts with `message_`, else the file stem (`:25-27`). |
| Dropped | Messages lacking a sender or a timestamp are skipped (`:35-36`); reactions without `actor` (`:59-61`); participants, title, thread_path and all other keys are not used. |
| Order | Files list newest first; records are emitted in file order and ordered later by the store (`:9`; ordering at `store.py:159-164`). |

#### `telegram` (`modules/intake/adapters/telegram.py`)

| aspect | behaviour |
|---|---|
| Source export | Telegram Desktop "Export chat history" JSON (`result.json`): a single chat, or a full account export (`:1-9`). JSON only. |
| File shapes | Single chat object with `messages`, or full export with `chats: {list: [...]}` and `left_chats: {list: [...]}`; read with `iter_arrays(targets={"messages"}, descend={"chats","left_chats","list"})` (`:56`). |
| Detection | `.json`, `telegram.sniff` (`:17-19`) within the first 65536 chars, only after the Facebook and Discord sniffers failed. |
| Fields extracted | identity = `from_id`, else `from`, else `_unknown` (`:69`); display = `from` (`:81`); text = `text` flattened (string, or list of strings and `{text}` objects concatenated) (`:22-27`); attachments `photo:<path>`, `file:<path>` (`:70-73`), `sticker:<emoji>` when `media_type` and `sticker_emoji` (`:74-77`); `meta.media_type` (`:75`); `meta.forwarded=True` when `forwarded_from` (`:78-79`); `edited` = truthiness of `edited` (`:82`); native_id = message `id` (`:62`); reply_native = `reply_to_message_id` (`:80`, `:83`). |
| Service messages | `type == "service"` -> `system` record, identity `actor_id`, else `actor`, else `_system`, display `actor`, text `action` plus `": " + text` if any (`:63-68`). |
| Reactions | For each reaction (`emoji`, else `document_id`, else `type`) and each entry of its `recent` list with `from_id`/`from`, one `reaction` record (identity `from_id` or `from`, display `from`, native id `<id>:r<j>.<i>`) (`:84-103`). Reactions counted in `count` but not listed in `recent` produce no record. |
| Timestamp / zone | `_time` (`:30-45`): when `date_unixtime` is present, UTC = that epoch; if `date` is a naive ISO string, the offset = `date - utc` rounded to whole minutes, `tz` = `+HH:MM`, `local` rendered in that fixed offset (`:31-38`). Without `date`, `Clock.epoch` with `--tz` (`:39-40`). Without `date_unixtime`: `date` parsed as ISO; aware -> `Clock.aware`, naive -> `Clock.naive` with `--tz` (`:41-45`). Reaction dates: with `date_unixtime`, aware, unparseable, or when the message `tz` is not an offset -> `_time` with stream `<conv>:r`; else a naive reaction date is read in the message's offset (`:90-97`); no date -> message time, `time_inferred=True` (`:99-100`). |
| Encoding | `encoding="utf-8"`, strict (`:55`). |
| Conversation | `--conversation`, else the enclosing chat's `id`, else its `name`, else the file stem (`:57-58`). Uses `ctx[-1]`, i.e. keys of the chat object **seen before** its `messages` key (`jsonstream.py:10-11`). |
| Dropped | Non-dict elements of `messages` (`:59-60`); `text_entities`, `edited` time, width/height, and other keys. |

#### `discord` (JSON) and `discord-csv` (`modules/intake/adapters/discord.py`)

| aspect | `discord` (JSON) | `discord-csv` |
|---|---|---|
| Source export | DiscordChatExporter JSON (`:1-7`) | DiscordChatExporter CSV, header `AuthorID,Author,Date,Content,Attachments,Reactions` (`:9`) |
| Detection | `.json`, `"guild"` and `"channel"` in first 65536 chars, after the Facebook sniffer failed (`adapters/__init__.py:50-51`) | `.csv`/`.tsv` whose header contains `authorid`, `content`, `date` (case-insensitive) (`:28-30`) |
| Reading | `iter_arrays(targets={"messages"})`, top-level only (`:36`) | `csv.reader` (comma), `field_size_limit(sys.maxsize)`, columns by lowercased header name (`:69-78`) |
| identity / display | `author.id`, else `author.name`, else `_unknown`; display `nickname` or `name` (`:40-42`) | `authorid`, else `author`; display `author` (`:82-83`) |
| text | `content` (`:51`) | `content` (multi-line quoted cells kept) (`:82`) |
| attachments | `fileName` or `url` of each attachment, plus `sticker:<name>` (`:44-45`) | `Attachments` cell split on `,` (`:80`) |
| kind | `system` if `type` in `SYSTEM_TYPES` (RecipientAdd, RecipientRemove, Call, ChannelNameChange, ChannelIconChange, ChannelPinnedMessage, GuildMemberJoin, ThreadCreated) else `message` (`:20-21`, `:49`) | always `message` |
| edited | truthiness of `timestampEdited` (`:52`) | not available |
| reply | `reference.messageId` -> reply_native (`:50`, `:53`) | not available |
| meta | `pinned=True` when `isPinned` (`:47-48`) | none |
| native_id | message `id` (`:46`) | `n<row>` (`:81`) |
| reactions | per user in `users`: `reaction` record (identity user id or name, display nickname/name), time = message time, `time_inferred=True`; `count - len(users)` > 0 -> one `_unattributed` record with `meta.count` (`:54-65`) | non-empty `Reactions` cell -> one `_unattributed` reaction record whose `reaction` is the whole cell text (e.g. `❤️ (1)`) (`:84-86`) |
| time | `parse_time_value(m["timestamp"])` (`:43`): ISO with offset -> `Clock.aware`, `tz` = the offset (`core.py:106-111`) | `parse_time_value(date, --time-format)` (`:79`) |
| encoding | `utf-8-sig`, strict (`:35`) | `utf-8-sig`, strict (`:71`) |
| conversation | `--conversation`, else top-level `channel.id`, else `channel.name`, else file stem; taken from `ctx[0]`, i.e. only if `channel` precedes `messages` in the file (`:37-39`) | `--conversation` or file stem (`:70`) |
| dropped | embeds, mentions, guild, other message types' details | rows that are empty lists (`:76-77`) |

#### `sms-xml` (`modules/intake/adapters/smsxml.py`)

| aspect | behaviour |
|---|---|
| Source export | Android "SMS Backup & Restore" XML (`:1-16`). |
| File shapes | `<smses>` root with `<sms .../>` and `<mms>...<parts><part/></parts><addrs><addr/></addrs></mms>` elements (`:3-9`). |
| Detection | `.xml` and `<smses` or `<sms ` in the first 8192 chars (`:43-44`; `adapters/__init__.py:44-45`). |
| SMS fields | identity: `Me` if `type` in `2,4,5,6`, else the `address` (stripped) (`:100-101`); display = `contact_name` for received only, with `(Unknown)`, `null`, empty treated as none (`:93-95`); text = `body` (`:102`); `meta.box` = `type` (`:103`); native_id `n<k>` (counter of sms+mms elements, `:74`, `:96`). |
| MMS fields | Sent iff `msg_box == "2"` -> `Me`; else the `addr` with `type="137"`, else the first sorted address, else `_unknown` (`:117-121`). Text = all `text/plain` parts' `text` (excluding the literal `null`) joined with `\n` (`:111-114`, `:123`); every other part except `application/smil` -> attachment named by `name`, else `cl`, else the content type (`:108-116`); display only when the MMS has at most one address (`:122`); `meta.box`, `meta.mms=True` (`:124`). |
| Timestamp / zone | `date` as float; > 1e11 -> milliseconds, else seconds; `Clock.epoch` (UTC exact, `local` in `--tz`) (`:88-92`). Missing `date` defaults to `"0"` (`:89`). A non-numeric `date` drops the element (`:90-91`). |
| Encoding | Opened `utf-8`, `errors="replace"` (`:52`). Before feeding the parser, decimal character references are rewritten: a UTF-16 surrogate pair `&#hi;&#lo;` becomes one code point; a lone surrogate becomes `&#65533;` (U+FFFD) (`:23-40`). |
| Conversation | `--conversation`, else SMS `address` as written; MMS: distinct stripped addresses sorted and joined by `~` (`:99`, `:105-106`). No phone-number normalisation at this stage. |
| Dropped | SMIL parts; `subject`, `readable_date`, `date_sent`, `read`, `status` and other attributes; elements other than `sms`/`mms`. |

#### `csv` / `tsv` (`modules/intake/adapters/generic.py:42-95`)

| aspect | behaviour |
|---|---|
| Source | Any delimited table with a header row. |
| Detection | `.csv` / `.tsv` not matching the Discord header test (`adapters/__init__.py:57-62`). |
| Delimiter | `read_tsv` forces tab (`:94-95`); `read_csv`: `--delimiter`, else tab if the path ends in `.tsv`, else comma (`:79`). `csv.field_size_limit(sys.maxsize)` (`:77`). |
| Column mapping | `_mapping` (`:42-54`): for each of time, speaker, text, conversation, id, reply, react, reaction: a `--col-<key>` value is a 0-based index if it is all digits and is not itself a header name, else a case-insensitive header name (missing name -> `ValueError` from `list.index`); without a flag, the **first** name in `GUESS[key]` (`:20-29`) present in the lowercased header wins. time, speaker and text are required, else `SystemExit` (`:57-60`). |
| Fields | conversation = column value or file stem (`:66`, `:78`); identity = speaker cell; text; native_id = id cell or `n<row>` (`:68`); reply_native = reply cell; a row with a non-empty react cell becomes `kind="reaction"`, text empty, `reaction` = reaction cell or, failing that, the text cell (`:69-73`). No attachments, display, edited or unsent. |
| Time | `parse_time_value(cell, clock, conv, --time-format)` (`:67`); rules in §5. |
| Encoding | `utf-8-sig`, strict (`:80`). |
| Dropped | Empty rows (`:88-89`); unmapped columns. Short rows give empty strings for missing cells (`:90`). |

#### `jsonl` (`modules/intake/adapters/generic.py:98-133`)

| aspect | behaviour |
|---|---|
| Source | One JSON object per line (`.jsonl`, `.ndjson`). |
| Detection | By extension only (`adapters/__init__.py:55-56`). |
| Mapping | Per key, the `--col-<key>` value as a dotted path, else the `GUESS` names tried in order; the first non-null value wins; dicts/lists are JSON-encoded, other scalars `str()`-ed (`:109-127`, `_dig` `:98-104`). |
| Required | On line 1, and on any line whose time is empty, time and speaker must be present, else `SystemExit` (`:128-131`). |
| Fields, time | As for CSV (`_rows_to_records`, `:63-73`). |
| Encoding | `utf-8-sig`, strict; `json.loads` per line without error handling (`:115-120`). |
| Dropped | Blank lines (`:117-119`). |

#### `text` (`modules/intake/adapters/generic.py:31-39`, `:136-164`)

| aspect | behaviour |
|---|---|
| Source | Plain text, one message per line: `timestamp<sep>speaker: text`. |
| Detection | Not WhatsApp, not iMessage, and a line among the first 200 non-blank lines matches the line regex (`adapters/__init__.py:68-69`). |
| Line regex | Default `^` + `TS` + `DEFAULT_SEP` + `(?P<speaker>[^:\t\n]{1,80}?):\s?(?P<text>.*)$` (`:39`). `TS` (`:31`): a bracketed token of 6-40 chars, or ISO `YYYY-MM-DD[T ]HH:MM[:SS[.,frac]][Z|±HH[:]MM]`. `DEFAULT_SEP` (`:32`): tab, ` - `, `|`, `,` or whitespace. `--sep` replaces the separator; `--line-regex` replaces the whole pattern and must define groups `ts`, `speaker`, `text` (`:35-37`). |
| Assembly | Matching line starts a message; non-matching lines are appended with `\n` (`:152-162`). Lines before the first match are dropped. |
| Fields | identity = speaker stripped; text; native_id `n<k>` (`:150`, `:160`). |
| Time | `ts` with `[`, `]` and spaces stripped -> `parse_time_value(..., --time-format)` (`:149`). |
| Encoding | `utf-8-sig`, `errors="replace"` (`:152`). |

---

## 3. The normalized record

Every adapter yields dicts built by `core.record` (`modules/intake/core.py:13-32`) [code]:

| field | type | always present | value / default | set at |
|---|---|---|---|---|
| `conversation` | `str` | yes | `str(conversation)` | `core.py:24` |
| `identity` | `str` | yes | `str(identity)`; pseudo-identities `_system`, `_unknown`, `_unattributed` start with `_` | `core.py:24` |
| `display` | `str` or `None` | yes | `None` unless the adapter passes one (Telegram, Discord, SMS) | `core.py:25` |
| `kind` | `str` | yes | `"message"` (default), `"reaction"` or `"system"` | `core.py:13`, `:25` |
| `utc` | aware `datetime` in UTC | yes | from `Clock` / adapter | `core.py:26` |
| `local` | `str` | yes | ISO-8601 local wall time with offset, ms only when non-zero, e.g. `2023-10-02T09:15:22+01:00` (`iso_local`, `core.py:44-50`) | `core.py:26` |
| `tz` | `str` | yes | IANA name (the `--tz` zone, or the source's `ZoneInfo` key) or a `+HH:MM` offset | `core.py:26` |
| `text` | `str` | yes | `text or ""` | `core.py:26` |
| `attachments` | `list[str]` | yes | `[]` default | `core.py:27` |
| `edited` | `bool` | yes | `False` | `core.py:27` |
| `unsent` | `bool` | yes | `False` | `core.py:27` |
| `native_id` | `str` or `None` | yes | adapter-scoped key, unique within (source, conversation) by design (`core.py:20-21`) | `core.py:28` |
| `reply_native` | `str` or `None` | yes | native id of the replied-to message | `core.py:29` |
| `react_native` | `str` or `None` | yes | native id of the reacted-to message (reactions only) | `core.py:30` |
| `reaction` | any (`str` in practice) or `None` | yes | not coerced | `core.py:31` |
| `meta` | `dict` | yes | `{}` default; keys used by adapters: `nonexistent_local`, `ambiguous_local` (`core.py:89`, `:94`), `receipt`, `edit_markers`, `is_reply` (iMessage), `share_link`, `call_duration`, `type` (Facebook), `media_type`, `forwarded` (Telegram), `pinned`, `count` (Discord), `box`, `mms` (SMS) | `core.py:31` |
| `time_inferred` | `bool` | yes | `False`; `True` when a reaction has no own time and the target's time is used | `core.py:31` |

**Native id schemes** [code]: WhatsApp `n<k>` (`whatsapp.py:107`); iMessage `n<k>`, tapbacks `n<k>:t<j>` (`imessage.py:47`, `:72`); Facebook `<stem>:<index>`, reactions `<nid>:r<j>` (`meta.py:55`, `:70`); Telegram message `id`, reactions `<id>:r<j>.<i>` (`telegram.py:62`, `:102`); Discord message `id`, reactions `<id>:r<j>.<i>` / `<id>:r<j>.u` (`discord.py:46`, `:60`, `:64`); Discord CSV `n<row>`, `n<row>:r` (`discord.py:81`, `:86`); SMS `n<k>` (`smsxml.py:96`); CSV/TSV/JSONL id column or `n<row>` (`generic.py:68`); text `n<k>` (`generic.py:160`).

**What the stage hands over.** `store.ingest` consumes each dict (`modules/intake/store.py:108-123`) [code]:
- conversation label -> `c_` + `short_hash(source, label, n=10)` (`store.py:110-113`; `short_hash` = first n hex chars of SHA-1 of the parts joined by U+001F, `core.py:179-181`).
- `utc` -> `iso_utc` string `YYYY-MM-DDTHH:MM:SS[.mmm]Z` (`core.py:36-41`, `store.py:114`) and `epoch` seconds (`store.py:118`).
- message id `m_` + `short_hash(source, cid, ts_utc, identity, kind, text, reaction, react_native)` (16 hex) (`store.py:115-116`). Attachments, `edited`, `unsent`, `meta` and `native_id` are not part of the id.
- `src_order` = running count of records across all files of the ingest call (`store.py:109`, `:118`).
- `thash` = `text_hash(text, attachments)` for `kind == "message"` only (`store.py:122`; `core.py:184-194`: NFC, casefold, curly quotes straightened, whitespace collapsed; empty text hashes as `\x00att:<attachment count>`).
- `attachments` and `meta` stored as JSON text (`store.py:120`, `:123`).
- After all files: duplicate ids within the source get `-2`, `-3` ... in file order (`store.py:146-153`); `reply_native`/`react_native` are resolved to ids of non-reaction records with the same source, conversation id and `native_id` (`store.py:154-158`); `pos` and `seq` assigned by `(epoch, src_order)` (`store.py:159-164`). These belong to the store stage.

---

## 4. Control flow: file path to normalized records

Entry points [code]:
- `python3 -m intake ...` (from `modules/`) -> `modules/intake/__main__.py:1-4` -> `cli.main`.
- `python3 modules/intake/intake.py ...` -> removes its own directory from `sys.path`, inserts the
  parent, re-imports the package as `intake`, calls `intake.cli.main` (`modules/intake/intake.py:6-13`).
- `modules/intake/__init__.py:1-21` holds only the module docstring and `__version__ = "1.0.0"`.

Order of calls for `ingest PATH... [options]`:

1. `cli.build_parser` defines the ingest options (`cli.py:28-42`): `--source`, `--adapter`
   (`auto` + registry names), `--tz` (default `UTC`), `--date-order` (default `auto`),
   `--fix-mojibake` (default `auto`), `--conversation`, `--col-*`, `--delimiter`, `--time-format`,
   `--sep`, `--line-regex`. The whole `argparse` namespace is passed down as `opts`.
2. `cli.main` -> `Store(a.store)` -> `store.ingest(st, a.paths, a.source, a.adapter, a.tz, a)` (`cli.py:123-127`).
3. `store.ingest` (`store.py:83-141`): source name = `slug(--source)` or the slug of the first path's
   base name (`:85-88`); one `Clock(tz)` for the whole call (`:89`; `ZoneInfo(tz)`, `core.py:73-76`);
   existing rows of that source are deleted (`:90-92`).
4. `adapters.iter_files(paths)` (`adapters/__init__.py:73-83`) yields `(path, from_dir)`.
5. Per file: `adapters.detect(path, opts)` unless `--adapter` was given (`store.py:99`;
   `adapters/__init__.py:41-70`). None -> skip (directory) or `SystemExit` (explicit file) (`store.py:100-104`).
6. `adapters.ADAPTERS[name](path, clock, opts)` (`store.py:108`) -> the reader generator, which:
   - opens the file (encoding per adapter, §2.2), streams lines / JSON elements / XML events / CSV rows;
   - converts each time with `Clock.naive` (`core.py:78-100`), `Clock.epoch` (`core.py:102-104`),
     `Clock.aware` (`core.py:106-111`) or `parse_time_value` (`core.py:135-158`, which may call
     `parse_iso` `core.py:117-132` and `parse_loose` `core.py:168-175`);
   - builds each output with `core.record` (`core.py:13-32`) and yields it.
7. `store.ingest` hashes and batches each record, executing `executemany` every 5000 records
   (`store.py:117-128`), then hands over to `_finalize`, actor re-application and log writing
   (`store.py:129-141`, other stage).

### Streaming and memory [code unless marked]

| reader | mechanism | what is held in memory |
|---|---|---|
| WhatsApp, iMessage, text | iterate the file object line by line (`whatsapp.py:125`, `imessage.py:77`, `generic.py:153`) | the current message being assembled; iMessage also `thread_parent`, a dict of pending reply-thread children (`imessage.py:39`), which grows with unresolved quoted replies [inferred] |
| WhatsApp auto order | extra full or partial passes before parsing (`whatsapp.py:90-97`, `:45-62`, `:142-150`) | nothing beyond one line |
| CSV/TSV, Discord CSV | `csv.reader` over the file (`generic.py:81`, `discord.py:72`) | one row; `field_size_limit(sys.maxsize)` means a single cell has no size cap (`generic.py:77`, `discord.py:69`) |
| JSONL | one `json.loads` per line (`generic.py:116-120`) | one object |
| Facebook/Instagram, Telegram, Discord JSON | `jsonstream.iter_arrays` (`jsonstream.py:71-132`) reading 1 MiB chunks (`chunk=1 << 20`, `:20`, `:71`); refills when fewer than 64 KiB remain unread before decoding an element (`:55-56`); consumed text is dropped from the buffer on each refill (`:31-33`) | the buffer, one decoded array element, and the sibling values of every enclosing object seen so far (`mine[key] = r.decode()`, `:126`), each decoded whole. For a Telegram full export, every top-level key other than `chats`/`left_chats` is decoded whole into `ctx` [inferred from `:126`]. An element longer than the buffer is re-parsed from its start after each 1 MiB refill (`:57-62`), so cost grows with element size squared over chunk size [inferred]. |
| SMS XML | `ET.XMLPullParser`, 1 MiB reads (`smsxml.py:48`, `:54`); processed `sms`/`mms` elements removed from the root with `del root[:]` (`:76-77`); a trailing `&...` within the last 24 chars is held back so a character reference is not split (`:58-62`) | one element and the parser state |
| store batch | list of up to 5000 tuples (`store.py:124-128`) | 5000 rows |

Measured (this run, `test_large.py`): 200,000-message Facebook JSON (28.4 MB) stream-parsed with a
traced peak of 5.3 MB; the test asserts the peak is below a quarter of the file size
(`modules/intake/tests/test_large.py:83`). 200,000-message WhatsApp text (13.7 MB) ingested end to
end in 9.1-9.5 s (about 21,000-22,000 messages/s; the test asserts > 5000/s,
`modules/intake/tests/test_large.py:59`).

---

## 5. Tuning points for accuracy

All entries are [code]. "Effect" describes what a change to the value does to parsing.

### 5.1 Detection

| name | file:line | current value | effect of changing | failure mode it guards against |
|---|---|---|---|---|
| `DATA_EXT` | `adapters/__init__.py:26` | `.txt .json .jsonl .ndjson .csv .tsv .xml .log` and no extension | Adding extensions makes directory walks consider more files; removing skips them. Explicit file paths ignore it. | Picking up non-data files (images, HTML) when a directory is walked. |
| hidden-file skip | `adapters/__init__.py:80` | names starting with `.` skipped | — | `.DS_Store` and similar. |
| `_first_lines` n | `adapters/__init__.py:29` | 200 non-blank lines | Raising lets a format whose first header appears later (long preamble) be detected; also raises the chance that an incidental matching line misclassifies a file. | Reading whole files for detection. |
| JSON sniff window | `jsonstream.py:135` (default `n=65536`), used at `adapters/__init__.py:47` | 65536 chars | A Facebook/Discord/Telegram file whose identifying keys occur only after this window returns None [inferred]. | Reading whole multi-GB JSON for detection. |
| XML sniff window | `adapters/__init__.py:45` | 8192 chars | Same, for `<smses`/`<sms `. | — |
| JSON sniffer order | `adapters/__init__.py:48-53` | Facebook -> Discord -> Telegram | The first true sniffer wins. `meta.sniff` only needs `"sender_name"` + `"timestamp"` anywhere in the head; `telegram.sniff` accepts `"from_id"` or `"chats"` alone. | Discord JSON (has `"timestamp"` but no `sender_name`) being taken as Facebook. |
| `meta.sniff` | `meta.py:20-21` | key substrings | — | — |
| `discord.sniff` | `discord.py:24-25` | `"guild"` and `"channel"` | — | — |
| `telegram.sniff` | `telegram.py:17-19` | `"date_unixtime"` or `"from_id"` or `"chats"` or (`"messages"` + `"type": "personal_chat"` with exactly one space) | Broad: any JSON containing `"from_id"` that failed the two earlier sniffers is read as Telegram. | — |
| Instagram label | `adapters/__init__.py:49` | `"instagram" in path.lower()` | Only changes the adapter label in `source.json`; same reader. | — |
| `discord.sniff_csv` | `discord.py:28-30` | header has `authorid`, `content`, `date` | A generic CSV with those three column names is read as Discord CSV. | — |
| text sniffer order | `adapters/__init__.py:64-69` | WhatsApp -> iMessage -> text | A plain-text log using ` - ` as separator with ISO dates (`2023-10-02 09:15 - Alex: hi`) matches `AND_RE` and is detected as `whatsapp` (probe run: `detect` returned `whatsapp`) [inferred]. `--adapter text` overrides. | — |
| `--adapter` | `cli.py:31`, `store.py:99` | `auto` | Forces one reader for every file of the call. | Any misdetection. |

### 5.2 Time and date interpretation

| name | file:line | current value | effect of changing | failure mode it guards against |
|---|---|---|---|---|
| `--tz` | `cli.py:32-33`, `store.py:89`, `core.py:73-76` | `UTC` | Zone for every naive time (WhatsApp, iMessage, text, generic without offset, Telegram without `date_unixtime`) and for rendering `local` of epoch-only sources (Facebook, SMS, epoch cells). A wrong zone shifts all naive-time UTC values by the zone difference; one zone applies to all files of the call. | — |
| DST fall-back choice | `core.py:85-94` | earlier reading (`fold=0`) unless it would precede the last UTC of the same stream, then `fold=1`; `meta.ambiguous_local` set | Stream key is the conversation (adapters pass `conv`), so ordering is enforced per conversation, across speakers. | Non-monotonic order at the repeated hour. |
| DST spring-forward | `core.py:87-90`, `:99` | pre-transition offset; `local` keeps the non-existent wall time with that offset (probe: `2023-03-12T02:30:00-05:00`); `meta.nonexistent_local` | — | Crash or silent shift on non-existent local times. |
| WhatsApp `--date-order` | `cli.py:34`, `whatsapp.py:87-97` | `auto` | `dmy`/`mdy`/`ymd` forces the field order and skips detection passes. | DD/MM vs MM/DD ambiguity. |
| WhatsApp auto rule | `whatsapp.py:45-62` | first header whose first field has 4 digits -> `ymd`; first field > 12 -> `dmy`; second field > 12 -> `mdy`; first decisive line wins | A file whose every date has both fields ≤ 12 falls to the default below. | — |
| WhatsApp auto limit | `whatsapp.py:45` | 50000 headers inspected | Lowering speeds up auto mode but makes an all-ambiguous prefix fall to the default more often. | Scanning huge files. |
| WhatsApp default order | `whatsapp.py:96` | `mdy` if the first header is Android form **and** has AM/PM; else `dmy` | iOS form and 24-hour Android default to day-first (probe: `03/04/2023, 10:00 - ...` -> 3 April; `3/4/23, 10:00 AM - ...` -> 4 March). | Locale-dependent order when the file is entirely ambiguous. |
| `_has_ampm` scan | `whatsapp.py:142-150` | first header within ~1000 lines | — | — |
| 2-digit year | `whatsapp.py:74-75` | `+2000` | Dates before 2000 with 2-digit years land in 20xx. | — |
| AM/PM marker | `whatsapp.py:17`, `:77-81` | `[AaPp]\.?\s?[Mm]\.?` | Only Latin `am/pm` forms (`AM`, `a.m.`, `p. m.`) are recognised; any other marker makes the header regex fail, so the line becomes a continuation of the previous message [inferred]. | — |
| `_norm` spaces | `whatsapp.py:26-27` | U+202F, U+00A0 -> space | — | iOS 17+ narrow no-break space before AM/PM. |
| iMessage timestamp | `imessage.py:19`, `:28-30` | English `%b`, 12-hour with seconds and AM/PM | A 24-hour or localized-month timestamp is not a header; the block is merged into the previous message's body (probe confirmed) [inferred for locales]. | — |
| epoch magnitude (generic) | `core.py:141-148` | `abs(x) > 1e14` -> µs; `> 1e11` -> ms; else seconds | Values of exactly 1e11 or below are seconds (probe: `100000000000` -> year 5138); millisecond values before 1973-03-03 would be read as seconds [inferred]. Numbers in exponent form (`1e3`) are not numeric here and fail. | Mixed epoch units in generic columns. |
| epoch magnitude (Facebook, SMS) | `meta.py:38`, `:65`; `smsxml.py:92` | `> 1e11` -> ms, else s | Same threshold, no µs branch. | — |
| `_ISO_RE` | `core.py:114` | `YYYY-MM-DD[T ]HH:MM[:SS[.,frac 1-9]]` + optional `Z` / `±HH[:]MM` | Fraction truncated to microseconds (`core.py:124`). Week dates, ordinal dates, `±HH` without minutes, and date-only values are not accepted. | — |
| `_LOOSE_FORMATS` | `core.py:161-165` | `%m/%d/%Y` (4 variants: 12h/24h, with/without seconds), `%d-%b-%y`/`%d-%b-%Y` 12h, `%b %d, %Y` 12h, `%Y/%m/%d`, `%d.%m.%Y`; tried in order | Slash dates are **month-first only**: `03/04/2023 10:00` -> 2023-03-04 (probe); `13/10/2023 18:00` raises `ValueError` (probe). Dotted dates are day-first only. `%b` uses English month abbreviations (C locale). Order matters: the first format that parses wins. | Common non-ISO exports without `--time-format`. |
| `parse_loose` cleanup | `core.py:168-169` | U+202F -> space, U+200E removed, whitespace collapsed | — | Invisible characters in copied timestamps. |
| `--time-format` | `cli.py:40`, `core.py:139-140` | none | A strptime format applied to every time cell of CSV/TSV/JSONL/text/Discord CSV; replaces epoch/ISO/loose guessing entirely; a mismatch raises `ValueError`. | DD/MM vs MM/DD and locale formats. |
| Telegram offset rounding | `telegram.py:36` | offset rounded to whole minutes | — | Second-level drift between `date` and `date_unixtime`. |
| Aware zone label | `core.py:106-111` | `tz` = ZoneInfo key, else `±HH:MM` | ISO `Z` gives `tz` `+00:00` [inferred from code]. | — |

### 5.3 Parsing structure, markers and fields

| name | file:line | current value | effect of changing | failure mode it guards against |
|---|---|---|---|---|
| `IOS_RE` / `AND_RE` / `_D` | `whatsapp.py:17-19` | see §2.2 | Loosening admits more locales but risks body lines that start with a date being taken as headers. | Multi-line message bodies split wrongly. |
| `SENDER_RE` | `whatsapp.py:20` | `^([^:]{1,100}?):` | A system line containing a colon (e.g. `Alex changed the subject to: Trip`) becomes a `message` from identity `Alex changed the subject to` (probe confirmed). A sender name containing `:` is split at the first colon. Names over 100 chars are system lines. | Treating colon-less system lines as messages. |
| `MEDIA_RE` | `whatsapp.py:21` | English placeholders, first line only | Non-English placeholders (probe: `<Medien ausgeschlossen>`) stay as message text. | Media placeholders counted as text. |
| `DELETED_RE` | `whatsapp.py:22` | English, whole text | Non-English deletion notices stay as text [inferred]. | — |
| `EDITED_SUFFIX` | `whatsapp.py:23` | `<This message was edited>` | English only. | — |
| `TAPBACK_RE` | `imessage.py:21` | `^(.+?) by (.+?)\s*$`, only after `Tapbacks:` | Any line with ` by ` following a tapback block is consumed as a tapback until a non-matching line. | — |
| `UNSENT_RE` | `imessage.py:22` | `This message was unsent...` or any line containing `unsent this message` | A body line written by a person that contains `unsent this message` marks the message unsent and is removed from the text (probe confirmed). | — |
| `EDITED_RE` | `imessage.py:23` | `This message was edited...`, `Edited <n> <unit> later/after ...`, `Edited on/at ...` | Matching body lines are removed from text; the body keeps the final edited text only (fixture `imessage/+15550100.txt`). | Edit history lines mixed into the body. |
| `STICKER_RE` | `imessage.py:24` | `^Sticker from [^:]*(?::\s*(.*))?$` | — | — |
| `PATH_RE` | `imessage.py:25` | absolute/home/drive/`attachments/` path ending in a 2-5 char extension, or containing `/Attachments/` | A body line that is itself such a path is moved to attachments; a path preceded by other words stays in the text (probe). | Attachment paths counted as text. |
| reply-thread keying | `imessage.py:62`, `:65-66`, `:103` | `(naive timestamp, sender string)` | Two messages by the same sender with the same second resolve to the first parent recorded (`setdefault`) [inferred]. | Quoted thread copies counted twice. |
| Facebook `MEDIA_KEYS` | `meta.py:17` | `photos, videos, audio_files, files, gifs, media` | Adding keys captures more attachment types. | — |
| mojibake repair | `core.py:215-232`, `meta.py:28-32`, `cli.py:35` | on (`auto`) | Applies to every non-ASCII string; a string is changed only when it encodes to latin-1 and decodes as UTF-8. `off` leaves the raw export text. | Facebook/Instagram UTF-8-as-latin-1 escaping. |
| Telegram identity choice | `telegram.py:69` | `from_id` before `from` | Stable ids rather than renameable display names. | Same person split by a rename. |
| Discord `SYSTEM_TYPES` | `discord.py:20-21` | 8 type names | Types outside the set (e.g. `Default`, `Reply`, and any other) are `message`. | System events counted as speech. |
| Discord `_unattributed` | `discord.py:61-65`, `:84-86` | remainder of `count` / whole CSV cell | — | Losing reaction counts that name no user. |
| SMS sent types | `smsxml.py:100` | `type` in `2,4,5,6` -> `Me` | Any other value, including `3`, is attributed to the address. (Android `type 3` is a draft by convention [inferred, not stated in code].) | — |
| MMS sender | `smsxml.py:117-121` | `msg_box == "2"` -> `Me`; else `addr type 137` | Only `msg_box` 2 counts as sent; other outgoing boxes are attributed to the `137` address [inferred for boxes 4/5/6]. | — |
| SMS contact placeholders | `smsxml.py:93-95` | `(Unknown)`, `null`, empty -> no display | — | Placeholder names becoming display names. |
| surrogate repair | `smsxml.py:23-40` | pair -> code point; lone -> U+FFFD | — | XML parser errors on surrogate references. |
| split-reference guard | `smsxml.py:58-62` | last `&` within 24 chars held back | — | A character reference split at a 1 MiB boundary. |
| `GUESS` | `generic.py:20-29` | ordered header names per field | First match wins: e.g. a table with both `time` and `date` columns uses `time`; `name`/`user`/`from` can capture the wrong column as speaker; `id` is guessed for native id. | Requiring flags for common headers. |
| `--col-*` index rule | `generic.py:46-49` | digits = index unless the digits are also a header name | — | Numeric header names. |
| `TS` (text) | `generic.py:31` | bracketed 6-40 chars or ISO | A bracketed timestamp still has to parse via ISO / `_LOOSE_FORMATS` / `--time-format`, else `ValueError` stops the ingest. | — |
| `DEFAULT_SEP` | `generic.py:32` | tab, ` - `, `|`, `,`, whitespace | — | — |
| speaker pattern (text) | `generic.py:39` | `[^:\t\n]{1,80}?` then `:` | Speaker ends at the first colon; a line whose text before the first colon is > 80 chars does not match and is appended to the previous message. | — |
| `--line-regex`, `--sep` | `cli.py:41-42`, `generic.py:35-39` | none | Replace the default plain-text grammar; also used during detection (`generic.py:136-138`). | Non-standard log layouts. |
| `--conversation` | `cli.py:36` | none | Forces one conversation label on every record of the call. With several files, `n<k>`-style native ids from different files then share a conversation, so reply/reaction resolution in the store can match the wrong record [inferred from `store.py:154-158`]. | — |

### 5.4 Dedupe and identity at this stage

| name | file:line | current value | effect | notes |
|---|---|---|---|---|
| message id hash inputs | `store.py:115-116` | source, conversation id, UTC string, identity, kind, text, reaction, react_native | Records identical in all these fields collapse to one base id and are disambiguated `-2`, `-3` (`store.py:146-153`); none are dropped at ingest. Attachment-only messages with the same time and sender share a base id. | No content dedupe happens in the front half. |
| iMessage reply-thread exclusion | `imessage.py:95-106` | thread blocks never emitted | Prevents quoted replies from appearing twice. | Tested (`test_adapters.py:22-30`). |
| `text_hash` / `norm_text` | `core.py:184-194` | NFC, casefold, quote straightening, whitespace collapse | Feeds cross-source dedupe in `synth` (other stage). | — |
| `identity_key` | `core.py:197-205` | email -> lowercase; ≥6 digits and phone-shaped -> digits; else casefolded name | Used by the actor map (other stage); adapters keep identities verbatim. | — |
| `slug` | `core.py:208-212` | NFKD, combining marks removed, `[^A-Za-z0-9+@._-]` -> `_`, max 60 chars | Used for source names and log file names (store). | — |

---

## 6. Known gaps and edge cases

Visible in code [code], or confirmed by a scratch probe against the code [inferred, probe]:

1. **Formats not read.** No adapter handles ZIP archives, HTML exports (Facebook/Instagram HTML,
   Telegram HTML), iMessage `chat.db`, or WhatsApp databases; the registry is the 12 names in
   `adapters/__init__.py:11-24` [code].
2. **BOM in Facebook/Telegram JSON.** `meta.read` and `telegram.read` open with `encoding="utf-8"`
   (`meta.py:29`, `telegram.py:55`); a UTF-8 BOM reaches the JSON reader as U+FEFF, which is not
   whitespace (`jsonstream.py:15`), and the read fails with `ValueError: JSON: expected '{'`.
   Detection still succeeds because the sniff uses `errors="replace"` text search [inferred, probe].
   Discord JSON uses `utf-8-sig` (`discord.py:35`) and is not affected.
3. **Strict decoding.** Facebook, Telegram, Discord JSON, Discord CSV, CSV/TSV and JSONL open with
   strict decoding; a single invalid byte raises `UnicodeDecodeError` and stops the ingest. WhatsApp,
   iMessage, text and SMS use `errors="replace"` (§2.2) [code].
4. **Unparseable times stop the run.** `parse_time_value` raises `ValueError` on an unrecognised
   value (`core.py:153-154`); there is no per-record skip in CSV/TSV/JSONL/text/Discord readers.
   Telegram messages with neither `date` nor `date_unixtime` raise `AttributeError` in `parse_iso`
   (`telegram.py:41`, `core.py:119`) [inferred, probe]. Discord JSON messages without `timestamp`
   raise `KeyError` (`discord.py:43`) [inferred].
5. **Silent skips.** Facebook messages lacking sender or timestamp (`meta.py:35-36`); SMS/MMS elements
   with a non-numeric `date` (`smsxml.py:88-91`); SMS/MMS without `date` are dated 1970-01-01
   (`smsxml.py:89`) [code]. Lines before the first header in WhatsApp/iMessage/text are dropped [code].
6. **Date-order ambiguity.** WhatsApp auto mode decides once per file from the first decisive date;
   generic slash dates are always month-first and day-first slash dates with day > 12 fail (§5.2) [code; probe].
7. **English-only markers.** WhatsApp media/deleted/edited markers, iMessage timestamps, tapback,
   unsent, edited and sticker lines, and the `%b` loose formats are English (§5.3) [code]. Other
   locales' markers stay in the text or break header detection [inferred].
8. **WhatsApp system lines with a colon** become messages from a made-up identity (§5.3, probe).
   WhatsApp media detection checks only the first line of a message (`whatsapp.py:116`) [code].
9. **iMessage body heuristics** can remove human-written lines that look like markers or paths
   (`UNSENT_RE`, `EDITED_RE`, `PATH_RE`) (§5.3, probe).
10. **Reaction coverage.** Telegram reactions not listed in `recent` produce no record
    (`telegram.py:86`); Discord CSV reactions are one unparsed `_unattributed` cell
    (`discord.py:84-86`); WhatsApp text exports carry no reactions; iMessage tapbacks, Discord
    reactions and timestamp-less Facebook/Telegram reactions use the message time with
    `time_inferred=True` [code].
11. **Conversation labels depend on key order** in Telegram and Discord JSON: chat `id`/`name` and
    the top-level `channel` are seen only if they precede `messages` in the file
    (`telegram.py:57-58`, `discord.py:37-39`, `jsonstream.py:96-126`); otherwise the file stem is
    used [code].
12. **SMS conversation keys are raw addresses**; `+15550100` and `5550100` are separate
    conversations at this stage (`smsxml.py:99`) [code].
13. **One `--tz` per ingest call** for all files, including files from different devices [code,
    `store.py:89`].
14. **Large single JSON elements** are re-parsed after each refill (`jsonstream.py:57-62`) [inferred].

**Docs vs code differences (specified in docs, behaviour differs in code):**
- `docs/modules/intake.md:98` says `time_inferred` is set for Facebook reactions because the source
  gives no time; the code uses a reaction's own `timestamp` when present and sets
  `time_inferred=False` then (`meta.py:62-66`). Telegram reactions without `date` are also inferred
  (`telegram.py:99-100`), which the doc line does not list.
- `docs/modules/intake.md:241` describes `[bracketed]` text timestamps as accepted; the code accepts
  them in the line regex but they must still parse as ISO, a `_LOOSE_FORMATS` form or
  `--time-format`, else the ingest stops (`generic.py:149`, `core.py:149-154`).
- `docs/modules/intake.md:233` lists WhatsApp media placeholders without `Contact card omitted`,
  which the code also recognises (`whatsapp.py:21`).
- `docs/modules/intake.md:237` gives the full Discord CSV header; detection needs only `AuthorID`,
  `Content`, `Date` (`discord.py:28-30`).
- Everything else in `docs/modules/intake.md` §4-§5 and `modules/intake/README.md` that concerns
  this stage matches the code as read.

---

## 7. Tests

Files: `modules/intake/tests/test_adapters.py` (24 tests), `modules/intake/tests/test_large.py`
(2 tests); helpers `modules/intake/tests/helpers.py` run the real CLI in-process
(`helpers.py:22-27`) against stores under `modules/intake/tests/tmp/` (git-ignored). All fixtures
are synthetic (`helpers.py:1`).

| test class (file:line) | fixture | what is asserted |
|---|---|---|
| `IMessage` (`test_adapters.py:11-63`) | `fixtures/imessage/+15550100.txt` | detection; 10 messages; reply-thread copy excluded and `reply_to` set; `meta.is_reply`; multi-line body with internal blank line; path attachment; tapbacks as reactions in the reactor's log with `time_inferred`; DST fall-back (earlier/later reading) in `America/New_York`; sticker attachment with empty text; unsent; edit marker removed; read receipt in `meta`; log order and `pos`. |
| `WhatsApp` (`test_adapters.py:66-103`) | `whatsapp_ios.txt`, `whatsapp_android.txt`, generated file | iOS form with BST; multi-line; `image omitted` (with U+200E) attachment; deleted -> unsent; edited suffix; `13/10` decides day-first; `_system` line; Android 12-hour form; spring-forward `nonexistent_local`; `<Media omitted>`; `--date-order mdy` vs auto default dmy for an all-ambiguous date. |
| `FacebookInstagram` (`test_adapters.py:106-131`) | `facebook/inbox/samriver_123/message_1.json` | detection; mojibake repair incl. emoji; newest-first file yields chronological logs; reaction target; unsent; photo attachment; conversation = folder name; Instagram label from path; `--fix-mojibake off`. |
| `Telegram` (`test_adapters.py:134-164`) | `telegram_result.json`, generated full export | detection; `display__identity` speakers; offset `+02:00` from `date - date_unixtime`; text list flattening; reply; reaction with naive date in message offset (`time_inferred=False`); edited; photo; service message as `system`; full-export `chats.list` nesting gives 2 conversations. |
| `Discord` (`test_adapters.py:167-189`) | `discord.json`, `discord.csv` | detection of both; ms-precision UTC and offset `tz`; reply; edited; attachment; per-user reaction; `_unattributed` remainder count; CSV multi-line content. |
| `SmsXml` (`test_adapters.py:192-202`) | `sms.xml` | detection; sent vs received; surrogate-pair emoji and `&amp;`; MMS text and image part, SMIL skipped; `local` in `--tz`. |
| `Generic` (`test_adapters.py:205-245`) | `generic.csv`, `generic.tsv`, `generic.jsonl`, `plain.txt`, generated log | header guessing, multi-line quoted cell, epoch-seconds cell, conversation column; TSV with `--col-*` and `--time-format` in `Europe/Berlin`; JSONL dotted paths, reply and reaction rows; plain text detection, colon inside text, continuation line, `America/Chicago`; `--line-regex`. |
| `Streaming` (`test_adapters.py:248-266`) | Telegram and Discord JSON | `iter_arrays` with chunk sizes 1, 7, 64 equals `json.load`; detection table for every fixture. |
| `Large` (`test_large.py:51-84`) | generated 200,000-message WhatsApp text and Facebook JSON | record count, multi-line, global `seq`, `context` lookup < 5 s, ingest rate > 5000 msg/s; streaming parse with traced peak < 1/4 of file size. |

Not covered by tests [code: no test references]: `.ndjson`, `.log` and extension-less detection,
`--sep`, `--delimiter`, `--conversation`, Telegram `left_chats`, Discord `SYSTEM_TYPES`, SMS
`type` 4/5/6 and MMS group display rule, Facebook newer keys (`senderName`, `timestamp`, `text`,
`media`), `share`/`call_duration`/`type` meta, ISO/loose formats other than those in fixtures,
epoch ms/µs cells, BOM and invalid-byte input, the `intake.py` script entry point in this file set
(the pipeline tests cover it, per `docs/modules/intake.md:300`).

**How to run** (from `modules/`):

```sh
cd modules
python3 -m unittest intake.tests.test_adapters intake.tests.test_large -v   # this stage
python3 -m unittest discover -s intake/tests -t .                          # whole module (README)
```

**Result of this run** (Python 3.13.18, 2026-12-10):
- `test_adapters` + `test_large`: `Ran 26 tests in 22.939s — OK`. Printed: stream-parse 200,000
  messages (28.4 MB JSON) 11.6 s traced, peak 5.3 MB; ingest 200,000 messages (13.7 MB WhatsApp text)
  9.5 s, 21,098 messages/s.
- Full discover (includes `test_pipeline.py`, other stage): `Ran 48 tests in 22.973s — OK`; WhatsApp
  ingest 9.1 s, 21,921 messages/s.
