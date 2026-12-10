# Intake, journal entries and blog posts: adapters, entry records, synthesis and export of entries

Scope: `modules/intake/adapters/entries.py` (shared entry helpers), `modules/intake/adapters/journal.py`
(Markdown / text, HTML, Day One, generic JSON), `modules/intake/adapters/feeds.py` (WordPress WXR, RSS,
Atom), and the entry-specific parts of `modules/intake/adapters/__init__.py`, `store.py`, `synth.py`,
`export.py`, `flags.py` and `cli.py`. The chat adapters and the rest of the back half are indexed in
`docs/index/intake-ingest.md` and `docs/index/intake-output.md`; the user-facing description is
`docs/modules/intake.md` §9.

Paths below are relative to `modules/intake/` unless they start with `docs/` or `modules/`. `file:line`
references were taken from the code as it is at the time of writing. Labels used:

- **[code]**: implemented in code (the line reference shows where).
- **[docs]**: stated in `docs/modules/intake.md` §9 or `modules/intake/README.md`.
- **[inferred]**: a consequence read from the code, or seen in a scratch probe run against the code
  (not covered by a repository test).

---

## 1. What this stage does

Journal entries and blog posts written by the subject are read by seven adapters registered beside
the chat adapters (`adapters/__init__.py:26-33`). Each adapter yields normalized records
(`core.record`, `core.py:13-32`) of kind `entry`, built by `entries.entry` (`adapters/entries.py:389-404`).
The record model is not duplicated: an entry is an ordinary row in `index.sqlite`, the writer is the
single speaker (`identity`), the journal or blog is the `conversation`, and the text keeps its
paragraph structure. Title, URL, where the date came from and the source's own author field travel
in `meta`. Because of this, the store's per-speaker logs, the actor map, flags, `context`, `mine`,
`synthesize` and `export-analysis` take entries without a parallel path; the code changes outside the
adapters are confined to entry-specific branches (listed in §4).

**Why one record kind in the same store** [code reading]: the downstream stages key everything on
`(source, conversation, identity, kind, ts_utc, text)` (`store.py:117-118`); an entry has all of these.
A separate store would have needed its own actor resolution, flags and export, and a combined
chat + journal sequence would have had to be merged outside `synthesize`. The cost is that code which
filters on `kind='message'` ignores entries unless taught otherwise; the places that were taught are
listed in §4.4.

---

## 2. Accepted inputs

### 2.1 Registry and detection

Registry additions (`adapters/__init__.py:26-33`) [code]; `ENTRY_ADAPTERS` names them (`:36`).

| `--adapter` | reader | source |
|---|---|---|
| `journal` | `journal.read_text` (`journal.py:73-196`) | Markdown / plain-text files and dated logs |
| `html` | `journal.read_html` (`journal.py:265-301`) | saved article pages |
| `dayone` | `journal.read_dayone` (`journal.py:321-356`) | Day One JSON export |
| `journal-json` | `journal.read_json` (`journal.py:438-510`) | generic JSON / JSONL `{date, title, text}`, WordPress REST objects |
| `wordpress` | `feeds.read_wordpress` (`feeds.py:131-182`) | WordPress export (WXR) |
| `rss` | `feeds.read_rss` (`feeds.py:185-220`) | RSS 2.0 / RSS 1.0 (RDF) |
| `atom` | `feeds.read_atom` (`feeds.py:240-297`) | Atom |

**File discovery** [code]: `DATA_EXT` now also lists `.md .markdown .mdown .mkd .html .htm .xhtml .text
.rss .atom` (`adapters/__init__.py:38-41`). `iter_files_rooted` (`:133-145`) yields `(path, from_dir,
root)`; `root` is the directory named on the command line, or the file's own directory for a named
file. `iter_files` (`:127-130`) keeps its old signature. `store.ingest` uses the rooted form, passes
`from_dir` to `detect` and, for an entry adapter, sets `opts.input_root = root` (`store.py:99-110`).

**Detection** `detect(path, opts, from_dir)` (`adapters/__init__.py:67-124`) [code]. Additions, in the
order they run:

1. `.xml`, `.rss`, `.atom` (`:74-84`): first 8192 characters. `.xml` only: `smsxml.sniff` first, as
   before (`:76-77`). Then `feeds.sniff_wordpress` = `<rss` and `wordpress.org/export` (`feeds.py:38-39`)
   -> `wordpress`; `feeds.sniff_atom` = `<feed` and the Atom namespace (`feeds.py:46-47`) -> `atom`;
   `feeds.sniff_rss` = `<rss`, or `<rdf:RDF` with `purl.org/rss`, and not WordPress (`feeds.py:42-43`)
   -> `rss`; else None.
2. `.json` (`:85-96`): the three chat sniffers run first, unchanged. Then `journal.sniff_dayone` =
   `"entries"` and `"creationDate"` in the first 64 KiB (`journal.py:317-318`) -> `dayone`; then
   `journal.sniff_json_head` = a `"<date key>":` and a `"<text key>":` (key lists `journal.py:360-367`)
   in the first 64 KiB (`journal.py:408-412`) -> `journal-json`.
3. `.jsonl`, `.ndjson` (`:98-99`): `journal.sniff_jsonl` (`journal.py:415-423`) parses the first
   non-blank line; `sniff_json_obj` (`journal.py:395-405`) returns True when no chat column flag
   (`--col-speaker/-reply/-react/-reaction/-conversation`) is set, the object has a date key and a
   text key, and it has a `title` key or none of the speaker keys `speaker sender author from name user
   sender_name` (`journal.py:371`) -> `journal-json`; otherwise `jsonl` as before.
4. `.html`, `.htm`, `.xhtml` (`:106-110`): named on the command line and containing `<` -> `html`; found
   by a directory walk only with an article signal (`journal.sniff_html`, `HTML_SIGNALS`,
   `journal.py:304-310`: `<article`, `article:published_time`, `<time `, `h-entry`, `hentry`,
   `articlebody`, `og:type" content="article`).
5. `.md`, `.markdown`, `.mdown`, `.mkd` (`:111-114`): named on the command line -> `journal`; found by a
   directory walk only with a date signal (`journal.has_date_signal`, `journal.py:53-64`): the first
   line is `---` or `+++`, or the file name holds a date (`entries.filename_date`), or one of the first
   three non-blank lines of the first eight lines is a date line (`entries.parse_date_line`).
6. Any other extension: the chat sniffers WhatsApp, iMessage, text run first, unchanged (`:115-121`);
   then, for `.txt`, `.text` and extension-less files only, the same date signal -> `journal` (`:122-123`).

### 2.2 Per-adapter tables

Common [code]: identity = `--author`, else the source's own author, else `Me` (`entries.identity_for`,
`entries.py:354-358`; `DEFAULT_IDENTITY`, `:28`). `--only-author` keeps entries whose source author
equals it, case-folded (`entries.keep_author`, `:361-366`). Non-published entries are kept only with
`--include-drafts` (`entries.keep_status`, `:369-372`). Entries left out are counted by reason in
`opts.journal_skipped` (`entries.skipped`, `:375-386`), which `store.ingest` copies to the source
summary as `skipped` (`store.py:138-140`).

#### `journal` (`journal.py:67-262`)

| aspect | behaviour |
|---|---|
| Reading | Line by line (`_lines`, `:67-70`; `utf-8-sig`, `errors="replace"`). Front matter is collected up to its closing fence (at most 400 lines, `:85-99`) and parsed by `entries.split_front_matter` (`entries.py:240-253`): YAML `key: value` or TOML `key = value`, `[a, b]` lists and `- item` lines (`_parse_fm`, `:270-287`). |
| Skips | `--only-author` mismatch (`:104-106`); draft by `entries.fm_draft` (`draft: true`, `published: false`, or `status` not publish/published/public, `entries.py:290-298`) without `--include-drafts` (`:107-110`). |
| One entry or several | `--entry-split file`, or `auto` with a front-matter `title` -> one entry (`:128-130`). Otherwise lines are buffered while date lines are looked for (`:132-156`): a date line counts only after a blank line and outside a code fence. `auto`: if the first date line is not the first content line -> one entry (`:152-153`); at the second date line -> split mode (`:154-156`). `date`: split mode with any date line. EOF without a decision -> one entry (`:157-160`). |
| Split mode | Text before the first date line -> its own entry dated as a single file (`#0`, `:162-164`). Each date line starts an entry; later lines stream without buffering the file (`:182-196`). Title: from a heading date line `## <date> - <title>`, else a leading `# ` heading of the entry (`_take_heading`, `:199-208`). `native_id` `<file>#<k>`. `meta.date_from = "date_line"`, `meta.date_line` = the raw line (`:166-171`). |
| Single entry (`_single`, `:211-262`) | Strips a leading date line and a leading `# Title` (either order, `:216-232`). Date: front matter `date`/`published`/`created`/`pubdate`/`date_created`/`created_at` (`:234-241`); else file-name date, and when that is date-only and the leading date line has the same date with a time, that time (`:242-252`, `date_from = "filename+date_line"`); else the leading date line (`:253-255`); else `mtime_when` (`:256-258`, `entries.py:234-236`). |
| Fields | title (front matter, heading, heading date line); `url` from front matter `url`/`permalink`/`link`; `meta.tags` from `tags`/`categories`; `meta.file` (path relative to the input directory); `meta.source_author`; `meta.status`. |
| Conversation | `--conversation`, else the base name of `opts.input_root` (`journal_conv`, `:29-36`). |

#### `html` (`journal.py:265-310`, `entries.HtmlText` `entries.py:438-629`)

| aspect | behaviour |
|---|---|
| Reading | `html.parser.HTMLParser` fed 1 MiB at a time (`:267-274`); `utf-8`, `errors="replace"`. |
| Scope | Text is accumulated three ways at once: inside the first `<article>`, inside `<main>`, in `<body>` (`_active`, `entries.py:467-473`); the first non-empty wins in that order (`:609-615`). `meta.html_scope`; `meta.articles_on_page` when more than one `<article>`. |
| Left out | Subtrees of `SKIP` tags (`script style noscript template svg nav aside form button iframe select textarea header footer object canvas head math audio video`, `entries.py:410-411`); subtrees whose id/class token matches `COMMENT_RE` (`:415`) on any tag except `html body article main` (`:515-518`). |
| Structure | `BLOCK` tags end a paragraph (`:407-409`); `<br>` = line break; `<hr>` = paragraph end; `<li>` items of one list stay in one paragraph as `- item` lines (`:541-543`); `<pre>` keeps whitespace. Whitespace elsewhere collapses to one space. |
| Quoted material | `<blockquote>` and elements whose class matches `REBLOG_RE` (`reblog`, `twitter-tweet`, `instagram-media`, `embedded-post`, `quoted-post`, `:417`) raise the quote level (`:524-526`); each line of a paragraph at level n is prefixed `"> " * n` (`_Acc.flush`, `:424-435`). |
| Metadata | title = first `<h1>`, else `og:title`, `twitter:title`, `<title>`; a first paragraph equal to the title is dropped (`:617-621`). date = `<time datetime>` inside the article, `article:published_time`, `datePublished`, `date`, `dc.date`, `dcterms.created`, any `<time datetime>` (`:622-623`). author = meta `author`, `article:author`, `dc.creator`, text of `a rel=author` (`:624-625`). url = `link rel=canonical`, `og:url` (`:626`). `<img src>` -> attachments. |
| Date fallback | HTML date (`date_from = "html"`), else file-name date, else mtime (`journal.py:287-299`). |

#### `wordpress` (`feeds.py:131-182`)

| aspect | behaviour |
|---|---|
| Reading | `ET.XMLPullParser` fed `READ_CHUNK` = 64 KiB of bytes at a time (`feeds.py:27`, `:50-88`); the XML declaration's encoding applies. Each `<item>` is yielded on its end event, then cleared and removed from its parent (`:83-86`). `wp:author` elements give a login -> display name map (`:76-82`). |
| Filters | `wp:post_type` must be in `--post-types` (default `post`, `:136-140`); `wp:status` must be `publish` unless `--include-drafts` (`:141-143`); `--only-author` against login or display name (`:146-148`). |
| Comments | `wp:comment` children are never read; their number is counted as `skipped.comments` (`:149-151`). |
| Time | `post_date_gmt` + `post_date` -> exact UTC, local in the fixed offset between them, `tz` = `±HH:MM` (`entries.offset_pair`, `entries.py:224-231`; `:156-159`); else `post_date` in `--tz` (drafts have `0000-00-00` GMT, `:160-162`); else `pubDate` (`:163-169`). |
| Text | `content:encoded` through `HtmlText(newlines=True)`: blank lines in text are paragraph breaks and single newlines line breaks, for content saved without `<p>` (`_body`, `:116-118`; `entries.py:595-603`). |
| Fields | identity = `dc:creator` login (or `--author`); `display` = the author display name when it differs (`:178-179`); title, link; `meta.tags` = `category` texts; `meta.status`, `meta.post_type`; `native_id` = `wp:post_id`. |
| Conversation | `--conversation`, else channel `<title>`, else file stem (`_conv`, `:107-108`). |

#### `rss` and `atom` (`feeds.py:185-297`)

| aspect | `rss` | `atom` |
|---|---|---|
| Items | `<item>` anywhere (RSS 1.0 items are siblings of `<channel>`) | `<entry>` |
| Left out | link containing `#comment-` (`:189-191`) | `thr:in-reply-to` child or `#comment-` link (`:244-253`); `app:control/app:draft` = `yes` unless `--include-drafts` (`:261-265`) |
| Author | `dc:creator`, else `author` | `author/name` |
| Time | `pubDate` (RFC 822, `email.utils`), else `dc:date` (`:197-202`) | `published`, else `updated` (`:267-276`) |
| Text | `content:encoded`, else `description` (`meta.content_from`, `:204-211`), HTML converted | `content`, else `summary`; `type` `html` (escaped), `xhtml` (child elements serialized with namespaces stripped), or text (`_atom_content`, `:223-237`) |
| Id | `guid`, else `rdf:about`, else link (`:211`) | `id`, else link |
| Conversation | channel title | feed title |

#### `dayone` (`journal.py:314-356`)

| aspect | behaviour |
|---|---|
| Reading | `jsonstream.iter_arrays(targets={"entries"})` (`:324`), `utf-8-sig`. |
| Time | `creationDate` (UTC) rendered in the entry's `timeZone` when it is a valid IANA name, else in `--tz` (`entries.in_zone`, `entries.py:216-221`; `:335`). Entries without a parseable `creationDate` are counted `skipped.no_date`. |
| Text | Day One Markdown: `![](dayone-moment://<id>)` -> attachment `dayone-moment:<id>` and removed (`MOMENT_RE`, `:314`); backslash escapes removed (`DAYONE_ESC`, `entries.py:638`); a leading `# ` heading is the title. `photos[]` not already referenced -> `photo:<md5>.<type>`. |
| Meta | `tags`, `starred`, `uuid`, `place` (`location.placeName`); `date_from = "creationDate"`. |
| Identity | `--author`, else `Me` (the export names no writer). Conversation: file stem. |

#### `journal-json` (`journal.py:359-514`)

| aspect | behaviour |
|---|---|
| Reading | `.jsonl`/`.ndjson` line by line; `.json` through `iter_arrays` over `entries posts items data articles` or a bare top-level array (`_json_items`, `:426-435`; `JSON_ARRAYS`, `:26`). |
| Keys | First present, case-insensitive, from `KEYS` (`:360-367`), or the dotted path given by `--col-time --col-title --col-text --col-id --col-speaker` (`COL_FLAG`, `:369`; `_get`, `:374-384`). `{"rendered": ...}` values are unwrapped (`_plain`, `:387-392`). |
| Time | numbers -> `parse_time_value` (epoch s/ms/µs, `:471-473`); strings -> `entries.parse_any_date`; a naive value under a key ending `_gmt`/`_utc` is UTC (`:479-483`); date-only -> `DATE_ONLY_HOUR`. Unparseable -> `ValueError` (stops the ingest). Missing -> `skipped.no_date`. |
| Filters | `type` of `post page attachment revision nav_menu_item` not in `--post-types` (`:455-459`); `status`/`draft` (`:450-462`); `--only-author`. A purely numeric author (WordPress REST user id) is not used as identity unless `--col-speaker` names it (`:465-466`). |
| Text | HTML (any of the tags in `HTML_TAG`, `:370`) through `HtmlText(newlines=True)` (`:488-492`). |

### 2.3 Dates written in text (`entries.py:30-180`)

`parse_date_text` (`:87-122`) matches the whole string against four patterns (`_DATE_RES`, `:41-46`):
`YYYY-MM-DD` / `YYYY/MM/DD` / `YYYY.MM.DD`; `D/M/Y` or `D.M.Y` (2- or 4-digit year; order from
`--date-order dmy|mdy`, else `auto`: first field > 12 -> day first, second > 12 -> month first, else
month first for `/` and day first for `.`, `:111-114`); `Month D[st|nd|rd|th][,] YYYY`; `D[th] [of]
Month[,] YYYY`. English month names and abbreviations (`MONTHS`, `:30-36`); an optional leading weekday
(`_WDAY`, `:38`); an optional time `_TIME` (`:39-40`): `HH:MM[:SS]`, `am/pm`, `at`, `T`, `Z` or `±hh:mm`.
`parse_date_line` (`:125-140`) removes heading marks, emphasis and a `Date:` label (`_LINE_PREFIX`,
`_LINE_SUFFIX`, `:48-49`), rejects lines over 120 characters, and for a heading line accepts
`<date> - <title>` (separators `_TITLE_SEP`, `:51`). `filename_date` (`:143-154`, `_FILE_DATE` `:52`)
searches the file stem for `YYYY[-_.]MM[-_.]DD` (years 1900-2200) with an optional time after `T`,
`_` or a space. `parse_any_date` (`:157-180`) tries `core.parse_iso`, date-only ISO, RFC 822 (via
`email.utils.parsedate_to_datetime`), then `parse_date_text`.

`when` (`:183-206`) turns `(datetime, date_only)` into `(utc, local, tz, meta, time_inferred)`: aware
values keep their offset (`Clock.aware`); naive ones go through `Clock.naive` with `--tz` (DST rules
of `core.py:78-100` apply); date-only values are set to `DATE_ONLY_HOUR` = 12 local (`:24`) with
`meta.date_only` and `time_inferred`.

---

## 3. The entry record

Built by `entries.entry` (`entries.py:389-404`) on `core.record` [code]:

| field | entry value |
|---|---|
| `kind` | `"entry"` |
| `conversation` | journal or blog label (§2.2) |
| `identity` | writer (§2.2); `display` only for WordPress |
| `utc`, `local`, `tz` | §2.3; mtime dates: `Clock.epoch` of the file's modification time, `local` in `--tz` |
| `text` | `normalize_text` (`entries.py:304-310`): `\n` line ends, trailing spaces removed, runs of blank lines collapsed to one, outer blank lines removed. Paragraphs = blocks separated by a blank line (`paragraphs`, `:313-314`). Quoted lines start with `>` (`QUOTE_LINE`, `:301`) |
| `attachments` | HTML `<img src>`; Day One moments and photos |
| `native_id` | §2.2 |
| `time_inferred` | `True` for date-only values and mtime dates |
| `meta` | `title`, `url`, the time meta (`date_only`, `ambiguous_local`, `nonexistent_local`), adapter meta (§2.2), and `paragraphs`, `quoted_paragraphs` (`shape_meta`, `:339-342`) |
| `edited`, `unsent`, `reply_native`, `react_native`, `reaction` | defaults (false / null) |

In the store [code]: `thash` is computed for `entry` as for `message` (`store.py:125`), so synthesis can
de-duplicate entries; the message id hash is unchanged (`store.py:117-118`), so a re-ingest gives the
same ids (test `MarkdownText.test_reingest_keeps_ids`).

Example (fixture `md/2023-11-04-a-walk-in-the-rain.md`, `--tz America/New_York`, from the index):

```
identity  Alex Doe          kind entry      ts_utc 2023-11-04T22:40:00Z
local     2023-11-04T18:40:00-04:00         tz -04:00          time_inferred 0
meta      {"date_from": "front_matter", "file": "2023-11-04-a-walk-in-the-rain.md", "paragraphs": 4,
           "quoted_paragraphs": 1, "source_author": "Alex Doe", "tags": ["walks", "weather"],
           "title": "A walk in the rain"}
text      The rain started just as I reached the river path. I kept going anyway,
          because turning back felt like giving up on the whole afternoon.

          > The best thing one can do when it is raining is to let it rain.
          > (a line I copied from a calendar years ago)

          By the time I got home my shoes were soaked, and I was oddly happy about it.

          - dry socks
          - hot tea
```

---

## 4. Control flow

### 4.1 Ingest

1. `cli.build_parser` adds the entry options to `ingest` (`cli.py:44-55`): `--author`, `--only-author`,
   `--include-drafts`, `--post-types` (default `post`), `--entry-split` (default `auto`), `--col-title`;
   `--date-order` also applies to numeric journal dates (`cli.py:34-35`).
2. `store.ingest` (`store.py:84-147`): `iter_files_rooted` -> `detect(path, opts, from_dir)` (`:99-100`);
   for an entry adapter `opts.input_root = root` (`:109-110`); the reader generator is consumed as for
   chats (`:111-131`).
3. Reader -> `entries.entry` -> `core.record`.
4. After the files: `info["skipped"]` from `opts.journal_skipped`, which is then reset (`store.py:138-140`);
   `_finalize`, actor re-application and logs as for chats.

### 4.2 Synthesis (`synth.py:27-172`)

`synthesize(..., entries="include")` (`:27-28`); CLI `--entries include|exclude|only` (`cli.py:77-79`,
passed at `cli.py:182`). The row filter (`:43-49`): `include` = the chat rows of the shared
conversations OR any `entry` row of the chosen actors; `only` = entry rows; `exclude` = the previous
filter. De-duplication key for an entry: `(actor, "e", thash)` (`:75-76`), so an entry never merges with
a message. Emitted entry records get `entry` = the meta keys in `ENTRY_KEYS` (`:21-24`, `:96-99`).
`report.json` gets `entries` and `entries_mode` when entries were emitted or the mode is not `include`
(`:166-168`).

### 4.3 Export (`export.py`)

- Pass 1 notes whether messages and/or entries are exported (`:126-133`) and picks the chunk header from
  `HEADERS` (`:41-45`, `:143-144`).
- Pass 2: an entry row (`:199`) becomes the lines of `entry_lines` (`:51-76`), each a pseudo-message
  with `entry` = the record id and `cont` true after the header line (`:200-211`). These lines go through
  the same day packing (`add_day`, `:166-190`) and splitting (`_split`, `:306-321`) as messages; for
  entry lines `_split` cuts with `_word_pieces` (`:324-337`) and keeps `cont` set.
- Per chunk: entries counted on their header line, chunks per entry tracked (`:262-269`); manifest
  fields added only when entries are present (`:284-286`, `:296-299`).

### 4.4 Other entry branches

| place | file:line | what it does for `kind='entry'` |
|---|---|---|
| speaker log `.txt` | `store.py:213-215` | head gets `(entry: <title>)` |
| context rows | `flags.py:135-139` | adds `title`, `url` |
| context text | `flags.py:151-152` | `<who>: [entry: <title>]` then the indented text |
| `stats --journal` | `cli.py:125-130`, `:204`, `:227-279` | the `journal.*` profile (§6) |
| `resolve` evidence | `actors.py:238` | still `kind='message'` only: entries give no identical-message evidence [code] |

---

## 5. Tuning points

| name | file:line | current value | effect of changing |
|---|---|---|---|
| `DATE_ONLY_HOUR` | `adapters/entries.py:24` | 12 | Local hour given to date-only entries; must stay above export `--day-offset` (default 5) or date-only entries render under the previous day; also decides their place among the same day's chats. |
| `DEFAULT_IDENTITY` | `adapters/entries.py:28` | `Me` | Identity when neither `--author` nor the source names a writer; `Me` links to chat exports' `Me` under `resolve`'s exporting-account rule (`actors.py:226-227`). |
| `MONTHS`, `_WDAY` | `adapters/entries.py:30-38` | English names | Other languages' written dates are not recognized. |
| `_TIME` | `adapters/entries.py:39-40` | `HH:MM[:SS]`, am/pm, `at`, `T`, `Z`/offset | Which times a date line can carry. |
| numeric date order (`auto`) | `adapters/entries.py:111-114` | >12 rule, else `/` month first, `.` day first | Ambiguous `04/11/2023` -> 11 April under `auto`; `--date-order dmy` reverses. |
| `_LINE_PREFIX` / `_LINE_SUFFIX` | `adapters/entries.py:48-49` | heading marks, `*`/`_` emphasis, `Date:` | What decorations a date line may have. |
| date line length cap | `adapters/entries.py:128` | 120 characters | Longer lines are never date lines. |
| `_TITLE_SEP` | `adapters/entries.py:51` | ` - `, en/em dash, `:`, `|` | Separators of `## <date> - <title>` headings. |
| `_FILE_DATE` and year range | `adapters/entries.py:52`, `:149` | `YYYY[-_.]MM[-_.]DD`, time after `T`/`_`/space, 1900-2200 | Which file names give dates. |
| date-signal window | `adapters/journal.py:53-64`, `adapters/__init__.py:56-64` | first line fence; file name; date line among the first 3 non-blank of the first 8 lines | Which text/Markdown files a directory walk takes as entries in auto mode. |
| `--entry-split` | `cli.py:52-54`, `adapters/journal.py:117-160` | `auto` | `file`: never split; `date`: split at every date line after a blank line. |
| split rule (`auto`) | `adapters/journal.py:150-156` | first content line is a date line and a second date line follows a blank line | A single-entry file that quotes a bare date on its own line after a blank line would be split [inferred]. |
| front matter scan | `adapters/journal.py:91-99` | 400 lines | Longer front matter is treated as body. |
| `BLOCK`, `SKIP`, `VOID` | `adapters/entries.py:407-413` | see §2.2 | Which tags end paragraphs and which subtrees are dropped (e.g. `header`, `footer`, `aside`, `nav`). |
| `COMMENT_RE` | `adapters/entries.py:415` | `comment(s)`, `commentlist`, `respond`, `disqus(_thread)` as a token part | Which HTML containers count as comment sections. |
| `REBLOG_RE` | `adapters/entries.py:417` | `reblog`, `twitter-tweet`, `instagram-media`, `embedded-post`, `quoted-post` | Which containers are marked as quoted material besides `<blockquote>`. |
| `HTML_SIGNALS` | `adapters/journal.py:304-305` | 7 substrings | Which HTML files a directory walk takes as articles. |
| HTML scope order | `adapters/entries.py:609-615` | article -> main -> body | Where article text is taken from. |
| `READ_CHUNK` | `adapters/feeds.py:27` | 64 KiB | XML bytes per parser feed; the parsed elements of one piece are held until read (peak memory) [measured: 0.45-1.3 MB]. |
| `--post-types` | `cli.py:51`, `adapters/feeds.py:111-113`, `adapters/journal.py:513-514` | `post` | Adds pages, or other custom post types. |
| `--include-drafts` | `cli.py:49-50`, `adapters/entries.py:369-372` | off | Takes every non-published status (WordPress), front-matter drafts, `app:draft`, JSON `status`/`draft`. |
| `KEYS` | `adapters/journal.py:360-367` | ordered key names | First present key wins; `date_gmt` before `date`. |
| `SPEAKER_KEYS` + title rule | `adapters/journal.py:371`, `:395-405` | `title` or no speaker key | Which JSONL files leave the chat `jsonl` reader. |
| `HTML_TAG` | `adapters/journal.py:370` | common tags | When a JSON text value is treated as HTML. |
| `ENTRY_KEYS` | `synth.py:21-24` | 12 meta keys | What of `meta` is carried into `sequence.jsonl`. |
| `--entries` | `cli.py:77-79`, `synth.py:43-49` | `include` | `only` / `exclude`. |
| `HEADERS` | `export.py:41-45` | chat / entries / mixed | Chunk header wording. |
| `--entry-breaks` / `ENTRY_BREAKS` | `cli.py:122-123`, `export.py:46` | `space` | How a line break inside a paragraph is written (` `, ` / `, ` | `). |
| `LIST_LINE` | `export.py:47` | `-`, `*`, `+`, `1.`, `1)` | List paragraphs rendered one item per line. |
| entry header suffixes | `export.py:56-59` | `(time not given)`, `(date from file modification time)` | Text shown for inferred times. |
| word-boundary cut | `export.py:324-337` | last space before the limit; hard cut if none in the second half | Where over-long paragraphs break. |
| `WORD_RE` | `adapters/entries.py:322` | `\w+` with internal `'`, `’`, `-` | What counts as a word in `journal.words`. |

---

## 6. The `journal.*` profile (`cli.py:227-279`)

`stats --journal [--source S] [--actor A]` groups entry rows by actor when mapped, else by
`<source>:<identity>`, and prints `{"profiles": [...], "namespace": "journal", "source", "actor"}`.
Keys per profile: `subject`, `subject_kind` (`actor` / `identity`), `journal.entries_count`,
`journal.words`, `journal.quoted_words`, `journal.mean_words`, `journal.median_words`,
`journal.max_words`, `journal.first`, `journal.last` (UTC), `journal.first_local`,
`journal.last_local`, `journal.span_days` (from `epoch`, 2 decimals), `journal.active_days`
(distinct local dates), `journal.max_gap_days` (largest day difference between consecutive active
dates), `journal.titled`, `journal.time_inferred`, `journal.with_quotes`, `journal.by_year`,
`journal.sources`, `journal.conversations`. Word counts come from `entries.word_counts`
(`adapters/entries.py:325-336`): per line, `>` markers removed, quoted lines to `quoted_words`.

Fixture run (test `CombinedSynthesis.test_journal_stats`): `md` + `text` fixtures as `--author "Alex Doe"`
-> actor `alex`: 6 entries, first `2023-11-01T16:00:00Z`, last `2023-11-07T01:15:00Z`, span 5.39 days,
5 active days, 3 with inferred time, 129 own words, 24 quoted words [run].

No module outside `modules/intake/` reads this profile yet [code: no reference].

---

## 7. Known gaps and edge cases

1. **English only** for month names, weekdays and `am/pm` in written dates (§5) [code].
2. **Undated text found by a directory walk is skipped silently** in auto mode (no date signal); with
   `--adapter journal` it is taken with the mtime date. An undated `.txt` named on the command line
   stops the run with "format not recognized" in auto mode [code, `adapters/__init__.py:122-124`,
   `store.py:101-104`].
3. **Directory walks of chat exports now see `.md` and `.html` files.** Files without a date or article
   signal are still skipped; a dated `README.md`, or a chat HTML page containing `<time datetime>` or
   `<article>`, would be ingested as an entry [inferred from `adapters/__init__.py:106-114`].
4. **A `.jsonl` chat file with a `title` key, or without any known speaker key and no `--col-*` chat
   flag, is read as `journal-json`**; `--adapter jsonl` restores the chat reader (`journal.py:395-405`)
   [code]. Before this change such a file without a speaker key stopped with "no speaker field".
5. **Markdown is kept as written**: emphasis marks, links `[text](url)`, images and code fences stay in
   the text; soft line breaks stay as `\n` (rendered per `--entry-breaks` in the export) [code].
6. **HTML**: only the first `<article>` of a page is an entry; inline `<q>` is not marked as quoted;
   `<cite>` inside a blockquote becomes a separate quoted paragraph (fixture `Block editor post`);
   a "pull quote" styled as `<blockquote>` is the writer's own text but is marked as quoted [code; run].
   Pages whose article text is built by scripts yield little or no text [inferred].
7. **Feeds** often carry excerpts: `meta.content_from = "description"`/`"summary"` marks them, but they
   are not flagged in the export [code]. Entity references not defined in XML (e.g. `&nbsp;` outside
   CDATA) stop the XML parser [inferred from `xml.etree`].
8. **WordPress**: custom post types need `--post-types`; `--include-drafts` takes every status,
   including `trash` and `private` [code, `feeds.py:141-143`]. Comment counts appear in `skipped`, but
   comments are not stored anywhere.
9. **Comment detection in HTML is by id/class names**; comment sections with other names (e.g. a
   plugin's own class) are kept as article text [inferred from `entries.py:415`].
10. **One identity per entry**: co-authored posts take the first author (`author_name`,
    `entries.py:345-351`) [code].
11. **Date-only entries** sit at 12:00 local: in a combined sequence they come after that day's
    morning chats and before its afternoon chats, whatever the real time was; the export says
    `(time not given)` [code].
12. **`resolve` gives no evidence from entries** (it compares `kind='message'` only, `actors.py:238`);
    an entry writer is joined to chat identities by name/`Me` rules or by the operator's map [code].
13. **Entries of other actors in a shared conversation**: a multi-author blog ingested without
    `--only-author` gives one speaker per author; `synthesize --actors` takes only the chosen actors'
    entries [code].
14. **Export header for mixed sequences** says "Conversation and entries" while chats and journals
    interleave without a source marker (as for chats, `docs/index/intake-output.md` §9 item 10) [code].
15. **`journal.*` keys are computed on demand** (`stats --journal`) and are not stored in the index [code].
16. **Day One**: rich text (`richText`) is not read; audio/video/PDF attachments other than photos are
    not listed [code].

---

## 8. Tests

File: `modules/intake/tests/test_journal.py` (35 tests). Fixtures (synthetic, invented names and
`example.org` domains) in `modules/intake/tests/fixtures/journal/`: `md/` (front matter with offset,
file-name date + date line, draft, undated `README.md`), `text/` (dated log `log.txt`, `handwritten.txt`
with a leading written date), `loose/thought.md` (no date), `html/rainy-day.html` (article, blockquote,
comment section, nav/header/footer/aside/script), `wordpress.xml` (classic and block-editor posts, a
comment, a draft, a page, an attachment), `feed.rss` (full content, description only, a comment item),
`feed.atom` (html, xhtml, summary only, a reply, a draft), `dayone/Journal.json`, `entries.json`
(plain, WordPress REST object, draft), `entries.jsonl` (ISO and epoch dates).

| class | what is asserted |
|---|---|
| `DateParsing` | written date lines (ISO, slashes, `**Date:**`, month names, weekday, ordinal, am/pm, offset, heading with title, `--date-order`), non-dates, file-name dates, RFC 822 and offset ISO, own/quoted word counts |
| `MarkdownText` | detection; undated `README.md` skipped in a walk; draft skipped and counted; front-matter date/offset, author, tags, quote kept, line breaks kept; file-name date + date-line time; dated log split into 3 entries with date-only noon, title from heading, native ids; conversation = input directory; leading written date; `--entry-split file`; `--include-drafts`; `--author`; `--only-author`; mtime fallback with `time_inferred`; walk vs named detection; numeric `--date-order`; per-speaker `.txt` rendering; ids stable on re-ingest |
| `Html` | article text exactly (paragraphs, `<br>`, list, blockquote marked), title, canonical URL, author, offset time, image attachment; comments, nav, header, footer, aside, script excluded; directory walk takes only pages with an article signal |
| `WordPress` | published posts only; skipped counts (comment, draft, page, attachment); comment text absent; classic content paragraphs and blockquote; GMT + local offset; login identity with display name; block-editor quote; `--include-drafts --post-types post,page --author` |
| `Feeds` | RSS comment item skipped, description fallback, same text as the WXR copy; Atom html/xhtml/summary, `updated` fallback, reply and draft skipped, `--include-drafts` |
| `DayOne` | zone rendering, title, escapes removed, moment attachment, tags/place/uuid, `--author` |
| `JournalJson` | JSON array under `posts` with date-only, REST `rendered` + `date_gmt`, draft skipped; JSONL ISO and epoch; detection table for every journal fixture plus chat fixtures unchanged; chat-flag guard |
| `LongEntry` | a 12-paragraph entry with a ~3200-character paragraph at `--budget 1500`: every chunk within budget and in line grammar, `# Entries … Writers:` header, one header line, paragraphs reassemble exactly, cuts at word boundaries, quote line kept, manifest `entries`/`entries_split_across_chunks`; `--entry-breaks` space/slash/pipe, list items one per line, attachment on the last line |
| `CombinedSynthesis` | standard chat store + journal mapped to `alex`: one chronological sequence with messages, reactions and entries, `entry` object, provenance from all four sources; two-actor shared synthesis keeps entries; `--entries exclude` equals the chat-only sequence of a store without the journal; `--entries only`; entries-only and mixed exports; per-speaker log export of entries; flag and `context` on an entry; `stats --journal` values; `stats --source` kinds |
| `FeedDedup` | the same post from WXR and RSS kept once with both sources in provenance |
| `LargeStreaming` | generated 5000-entry dated log (3.4 MB) and 3000-post WXR (3.4 MB): entry counts, traced peak below a quarter of the file size |

**How to run** (from `modules/`):

```sh
cd modules
python3 -m unittest intake.tests.test_journal -v             # this stage
python3 -m unittest discover -s intake/tests -t .           # whole module
```

**Result of this run** (Python 3.13.18, SQLite 3.53.1, 2026-12-10):
- `test_journal`: `Ran 35 tests in 3.414s — OK`. Printed: dated log 5000 entries from 3.4 MB, traced
  peak 0.05 MB; WordPress 3000 entries from 3.4 MB, traced peak 0.45 MB.
- Full discover: `Ran 83 tests in 31.423s — OK` (48 existing + 35 new).
