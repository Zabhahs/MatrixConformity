"""Journal and blog entries from files: Markdown / plain text, HTML pages, Day One JSON, and a
generic JSON / JSONL of {date, title, text}. Every reader yields records of kind "entry"
(see entries.py for the record shape).

journal       Markdown or plain text, one entry per file, or several per file when the file is a
              dated log ("2023-11-04" lines, "## 2023-11-04 - Title" headings). Date: front matter
              date, else a date in the file name (2023-11-04-title.md), else a leading date line,
              else the file modification time (time_inferred, meta.date_from = "mtime").
html          one saved article page per file (html.parser): first <article>, else <main>, else
              <body>; comment sections left out; <blockquote> / reblogs as "> " lines.
dayone        Day One JSON export: entries [{uuid, creationDate, timeZone, text, tags, photos}].
journal-json  JSON (top-level array, or an array under entries / posts / items / data / articles)
              or JSONL, one object per entry; keys guessed (date, title, text, url, author, id),
              or set with --col-time / --col-title / --col-text / --col-id / --col-speaker.
              WordPress REST objects ({"rendered": ...} values, date_gmt) are read too.
"""
import json
import os
import re

from ..core import parse_time_value
from ..jsonstream import iter_arrays
from . import entries as E
from .generic import _dig

JSON_ARRAYS = {"entries", "posts", "items", "data", "articles"}


def journal_conv(path, opts):
    """The journal a file belongs to: --conversation, else the name of the directory given on the
    command line (or the file's own directory when a file is given)."""
    c = getattr(opts, "conversation", None)
    if c:
        return c
    root = getattr(opts, "input_root", None) or os.path.dirname(os.path.abspath(path))
    return os.path.basename(os.path.abspath(root).rstrip(os.sep)) or "journal"


def _rel(path, opts):
    root = getattr(opts, "input_root", None) or os.path.dirname(os.path.abspath(path))
    try:
        r = os.path.relpath(os.path.abspath(path), os.path.abspath(root))
    except ValueError:
        r = os.path.basename(path)
    return r.replace(os.sep, "/")


def _order(opts):
    return getattr(opts, "date_order", None) or "auto"


# ------------------------------------------------------------------ detection
def has_date_signal(path, head_lines):
    """Auto-detection of a text file as a journal entry needs front matter, a date in the file
    name, or a date line among its first lines (a dated file can be told from other text)."""
    if head_lines and head_lines[0].strip() in ("---", "+++"):
        return True
    if E.filename_date(path):
        return True
    for l in head_lines[:3]:
        if E.parse_date_line(l):
            return True
    return False


# ------------------------------------------------------------------ Markdown / plain text
def _lines(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            yield line.rstrip("\r\n")


def read_text(path, clock, opts):
    """Streams the file: lines are held only until the current entry is complete. In auto mode
    the file is a dated log when its first content line is a date line and a second date line
    (after a blank line) follows; until that second date line arrives the lines are buffered."""
    conv = journal_conv(path, opts)
    order = _order(opts)
    it = _lines(path)
    head = []
    first = next(it, None)
    fm = {}
    if first is not None and first.strip() in ("---", "+++"):
        fence = first.strip()
        block = [first]
        closed = False
        for l in it:
            block.append(l)
            if l.strip() == fence or (fence == "---" and l.strip() == "..."):
                closed = True
                break
            if len(block) > 400:
                break
        if closed:
            fm, rest = E.split_front_matter("\n".join(block))
            head = rest.split("\n") if rest else []
            if head == [""]:
                head = []
        else:
            head = block
    elif first is not None:
        head = [first]
    src_author = E.author_name(fm.get("author") or fm.get("authors"))
    if not E.keep_author(opts, src_author):
        E.skipped(opts, "other_author")
        return
    status = E.fm_draft(fm)
    if not E.keep_status(opts, status):
        E.skipped(opts, "draft")
        return
    ident = E.identity_for(opts, src_author)
    rel = _rel(path, opts)
    mode = getattr(opts, "entry_split", None) or "auto"
    base_meta = {"file": rel}
    if status:
        base_meta["status"] = status
    tags = fm.get("tags") or fm.get("categories")
    if tags:
        base_meta["tags"] = tags if isinstance(tags, list) else [t.strip() for t in str(tags).split(",") if t.strip()]
    url = fm.get("url") or fm.get("permalink") or fm.get("link")
    if src_author:
        base_meta["source_author"] = src_author

    def all_lines():
        yield from head
        yield from it

    if mode == "file" or (mode == "auto" and fm.get("title")):
        yield _single(path, clock, opts, conv, ident, fm, list(all_lines()), rel, url, base_meta, order)
        return

    # scan for date lines; decide split vs single
    buf, starts = [], []          # starts: (index in buf, parsed)
    first_content = None
    in_fence = False
    src = all_lines()
    decided = mode == "date"
    for l in src:
        idx = len(buf)
        buf.append(l)
        if l.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if not l.strip() or in_fence:
            continue
        if first_content is None:
            first_content = idx
        if idx > 0 and buf[idx - 1].strip():
            continue
        r = E.parse_date_line(l, order)
        if r:
            starts.append((idx, r))
            if mode == "auto" and len(starts) == 1 and idx != first_content:
                break                               # first content is not a date: one entry
            if len(starts) >= 2:
                decided = True
                break
    if not decided or not starts:
        buf.extend(src)
        yield _single(path, clock, opts, conv, ident, fm, buf, rel, url, base_meta, order)
        return
    # split mode, streaming from here
    k = 0
    if starts[0][0] > (first_content or 0) and any(x.strip() for x in buf[:starts[0][0]]):
        yield _single(path, clock, opts, conv, ident, {}, buf[:starts[0][0]], rel + "#0", url, dict(base_meta), order)

    def make(line, parsed, body, k):
        dt, date_only, title = parsed
        if title is None:
            title, body = _take_heading(body)
        w = E.when(clock, dt, date_only, conv)
        meta = dict(base_meta, date_from="date_line", date_line=line.strip())
        return E.entry(conv, ident, w, "\n".join(body), title=title, native_id="%s#%d" % (rel, k), meta=meta)

    cur_line, cur_parsed = buf[starts[0][0]], starts[0][1]
    body = buf[starts[0][0] + 1:starts[1][0]] if len(starts) > 1 else buf[starts[0][0] + 1:]
    pending = starts[1:]
    for nxt_i, nxt_p in pending:
        k += 1
        yield make(cur_line, cur_parsed, body, k)
        cur_line, cur_parsed = buf[nxt_i], nxt_p
        body = buf[nxt_i + 1:]
    del buf
    prev_blank = not body or not body[-1].strip()
    for l in src:
        if l.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        r = E.parse_date_line(l, order) if (l.strip() and prev_blank and not in_fence) else None
        if r:
            k += 1
            yield make(cur_line, cur_parsed, body, k)
            cur_line, cur_parsed, body = l, r, []
        else:
            body.append(l)
        prev_blank = not l.strip()
    k += 1
    yield make(cur_line, cur_parsed, body, k)


def _take_heading(lines):
    """A leading ATX heading (# Title) becomes the title."""
    for i, l in enumerate(lines):
        if not l.strip():
            continue
        m = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", l)
        if m:
            return m.group(1).strip(), lines[i + 1:]
        return None, lines
    return None, lines


def _single(path, clock, opts, conv, ident, fm, lines, nid, url, meta, order):
    title = fm.get("title")
    title = str(title) if title not in (None, "") else None
    date_line = None
    # a leading date line, a leading "# Title" heading, in either order
    for _ in range(2):
        k = next((i for i, l in enumerate(lines) if l.strip()), None)
        if k is None:
            break
        r = E.parse_date_line(lines[k], order) if date_line is None else None
        if r:
            date_line = (lines[k].strip(), r)
            if r[2] and not title:
                title = r[2]
            lines = lines[k + 1:]
            continue
        if title is None:
            t, rest = _take_heading(lines[k:])
            if t is not None and lines[k].lstrip().startswith("# "):
                title, lines = t, rest
                continue
        break
    w = None
    fmd = None
    for key in ("date", "published", "created", "pubdate", "date_created", "created_at"):
        if fm.get(key):
            fmd = E.parse_any_date(fm[key], order)
            if fmd:
                break
    if fmd:
        w = E.when(clock, fmd[0], fmd[1], conv)
        meta["date_from"] = "front_matter"
    if w is None:
        fd = E.filename_date(path)
        if fd:
            dt, date_only = fd
            if date_only and date_line and not date_line[1][1] and date_line[1][0].date() == dt.date():
                dt, date_only = date_line[1][0], False      # the date line adds the time of day
                meta["date_from"] = "filename+date_line"
            else:
                meta["date_from"] = "filename"
            w = E.when(clock, dt, date_only, conv)
    if w is None and date_line:
        w = E.when(clock, date_line[1][0], date_line[1][1], conv)
        meta["date_from"] = "date_line"
    if w is None:
        w = E.mtime_when(clock, path)
        meta["date_from"] = "mtime"
    if date_line:
        meta["date_line"] = date_line[0]
    return E.entry(conv, ident, w, "\n".join(lines), title=title, url=url, native_id=nid, meta=meta)


# ------------------------------------------------------------------ HTML
def read_html(path, clock, opts):
    conv = journal_conv(path, opts)
    p = E.HtmlText()
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        while True:
            data = f.read(1 << 20)
            if not data:
                break
            p.feed(data)
    p.close()
    r = p.result()
    src_author = E.author_name(r["author"])
    if not E.keep_author(opts, src_author):
        E.skipped(opts, "other_author")
        return
    ident = E.identity_for(opts, src_author)
    rel = _rel(path, opts)
    meta = {"file": rel, "html_scope": r["scope"]}
    if r["articles"] > 1:
        meta["articles_on_page"] = r["articles"]
    if src_author:
        meta["source_author"] = src_author
    w = None
    d = E.parse_any_date(r["date"], _order(opts)) if r["date"] else None
    if d:
        w = E.when(clock, d[0], d[1], conv)
        meta["date_from"] = "html"
    else:
        fd = E.filename_date(path)
        if fd:
            w = E.when(clock, fd[0], fd[1], conv)
            meta["date_from"] = "filename"
        else:
            w = E.mtime_when(clock, path)
            meta["date_from"] = "mtime"
    yield E.entry(conv, ident, w, r["text"], title=r["title"], url=r["url"], native_id=rel,
                  attachments=r["attachments"], meta=meta)


HTML_SIGNALS = ("<article", "article:published_time", "<time ", "h-entry", "hentry", "articlebody",
                "og:type\" content=\"article")


def sniff_html(head):
    h = head.lower()
    return any(s in h for s in HTML_SIGNALS)


# ------------------------------------------------------------------ Day One
MOMENT_RE = re.compile(r"!\[[^\]]*\]\(dayone-moment:/*([^)\s]+)\)")


def sniff_dayone(head):
    return '"entries"' in head and '"creationDate"' in head


def read_dayone(path, clock, opts):
    conv = getattr(opts, "conversation", None) or os.path.splitext(os.path.basename(path))[0]
    with open(path, "r", encoding="utf-8-sig") as f:
        for n, (_ctx, e) in enumerate(iter_arrays(f, targets={"entries"}), 1):
            if not isinstance(e, dict) or not e.get("creationDate"):
                E.skipped(opts, "no_date")
                continue
            d = E.parse_any_date(e["creationDate"])
            if not d:
                E.skipped(opts, "no_date")
                continue
            dt = d[0]
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=E.UTC)
            u, loc, tz = E.in_zone(dt.astimezone(E.UTC), e.get("timeZone"), clock)
            text = e.get("text") or ""
            atts = ["dayone-moment:" + m for m in MOMENT_RE.findall(text)]
            text = MOMENT_RE.sub("", text)
            text = E.DAYONE_ESC.sub(r"\1", text)
            lines = text.replace("\r\n", "\n").split("\n")
            title, lines = _take_heading(lines)
            for ph in e.get("photos") or []:
                if isinstance(ph, dict):
                    ident = ph.get("identifier") or ph.get("md5")
                    if ident and ("dayone-moment:" + str(ident)) not in atts:
                        atts.append("photo:%s.%s" % (ph.get("md5") or ident, ph.get("type") or "jpeg"))
            meta = {"date_from": "creationDate"}
            for k in ("tags", "starred", "uuid"):
                if e.get(k) not in (None, [], ""):
                    meta[k] = e[k]
            loc_name = (e.get("location") or {}).get("placeName") if isinstance(e.get("location"), dict) else None
            if loc_name:
                meta["place"] = loc_name
            ident = E.identity_for(opts, None)
            yield E.entry(conv, ident, (u, loc, tz, {}, False), "\n".join(lines), title=title,
                          native_id=e.get("uuid") or "n%d" % n, attachments=atts, meta=meta)


# ------------------------------------------------------------------ generic JSON / JSONL
KEYS = {
    "time": ["date_gmt", "date", "datetime", "created", "created_at", "createdat", "creationdate", "published",
             "published_at", "publishedat", "pubdate", "written", "written_at", "timestamp", "time"],
    "title": ["title", "subject", "headline"],
    "text": ["text", "content", "body", "entry", "markdown", "content_html", "html", "content_text"],
    "url": ["url", "link", "permalink", "href"],
    "author": ["author", "by", "writer", "creator"],
    "id": ["id", "uuid", "guid", "slug"],
}
COL_FLAG = {"time": "col_time", "title": "col_title", "text": "col_text", "id": "col_id", "author": "col_speaker"}
HTML_TAG = re.compile(r"<(p|br|div|blockquote|h[1-6]|ul|ol|li|em|strong|a|img)\b[^>]*>", re.I)
SPEAKER_KEYS = {"speaker", "sender", "author", "from", "name", "user", "sender_name"}


def _get(obj, key, opts):
    flag = getattr(opts, COL_FLAG.get(key, ""), None) if key in COL_FLAG else None
    if flag:
        return _dig(obj, flag), flag
    low = {str(k).lower(): k for k in obj}
    for nm in KEYS[key]:
        if nm in low:
            v = obj[low[nm]]
            if v not in (None, ""):
                return v, nm
    return None, None


def _plain(v):
    if isinstance(v, dict) and "rendered" in v:
        return v["rendered"]
    if isinstance(v, list):
        return "\n\n".join(str(_plain(x)) for x in v if x is not None)
    return v


def sniff_json_obj(obj, opts=None):
    """A JSON object is an entry when it has a date key and a text key, and either a title key or
    no speaker key (a chat record names its speaker), and no chat column flags were given."""
    if not isinstance(obj, dict):
        return False
    if any(getattr(opts, "col_" + k, None) for k in ("speaker", "reply", "react", "reaction", "conversation")):
        return False
    low = {str(k).lower() for k in obj}
    if not (low & set(KEYS["time"])) or not (low & set(KEYS["text"])):
        return False
    return "title" in low or not (low & SPEAKER_KEYS)


def sniff_json_head(head):
    """.json head (first 64 KiB) of a generic entry export."""
    h = head.lower()
    return (bool(re.search(r'"(%s)"\s*:' % "|".join(KEYS["time"]), h))
            and bool(re.search(r'"(%s)"\s*:' % "|".join(KEYS["text"]), h)))


def sniff_jsonl(path, opts=None):
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            for line in f:
                if line.strip():
                    return sniff_json_obj(json.loads(line), opts)
    except ValueError:
        return False
    return False


def _json_items(path):
    if path.lower().endswith((".jsonl", ".ndjson")):
        with open(path, "r", encoding="utf-8-sig") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)
        return
    with open(path, "r", encoding="utf-8-sig") as f:
        for _ctx, e in iter_arrays(f, targets=JSON_ARRAYS):
            yield e


def read_json(path, clock, opts):
    conv = getattr(opts, "conversation", None) or os.path.splitext(os.path.basename(path))[0]
    order = _order(opts)
    for n, obj in enumerate(_json_items(path), 1):
        if not isinstance(obj, dict):
            continue
        tv, tkey = _get(obj, "time", opts)
        text, _ = _get(obj, "text", opts)
        text = _plain(text)
        if tv is None:
            E.skipped(opts, "no_date")
            continue
        status = obj.get("status")
        if obj.get("draft") is True:
            status = "draft"
        status = str(status).lower() if status else None
        ptype = obj.get("type")
        types = _post_types(opts)
        if isinstance(ptype, str) and ptype in ("post", "page", "attachment", "revision", "nav_menu_item") \
                and ptype not in types:
            E.skipped(opts, "post_type:" + ptype)
            continue
        if not E.keep_status(opts, status):
            E.skipped(opts, "draft")
            continue
        av, _ = _get(obj, "author", opts)
        src_author = E.author_name(_plain(av))
        if src_author and src_author.isdigit():
            src_author = None if not getattr(opts, "col_speaker", None) else src_author
        if not E.keep_author(opts, src_author):
            E.skipped(opts, "other_author")
            continue
        meta = {}
        if isinstance(tv, (int, float)) or re.fullmatch(r"-?\d+(\.\d+)?", str(tv).strip()):
            u, loc, tz, m = parse_time_value(tv, clock, conv)
            w = (u, loc, tz, m, False)
        else:
            d = E.parse_any_date(tv, order)
            if not d:
                raise ValueError("%s item %d: unrecognized date %r" % (path, n, tv))
            dt = d[0]
            if dt.tzinfo is None and not d[1] and tkey and tkey.lower().endswith(("_gmt", "_utc")):
                dt = dt.replace(tzinfo=E.UTC)
                u = dt
                _u, loc, tz = E.in_zone(u, None, clock)
                w = (u, loc, tz, {}, False)
            else:
                w = E.when(clock, dt, d[1], conv)
        meta["date_from"] = tkey or "date"
        atts = []
        if isinstance(text, str) and HTML_TAG.search(text):
            r = E.html_to_text(text, newlines=True)
            text = r["text"]
            atts = r["attachments"]
            meta["html"] = True
        title, _ = _get(obj, "title", opts)
        title = _plain(title)
        if isinstance(title, str) and "<" in title:
            title = E.html_to_text(title)["text"]
        url, _ = _get(obj, "url", opts)
        nid, _ = _get(obj, "id", opts)
        if status:
            meta["status"] = status
        if src_author:
            meta["source_author"] = src_author
        tags = obj.get("tags")
        if isinstance(tags, list) and tags:
            meta["tags"] = tags
        yield E.entry(conv, E.identity_for(opts, src_author), w, str(text or ""),
                      title=title if isinstance(title, str) else None,
                      url=url if isinstance(url, str) else None,
                      native_id=str(nid) if nid not in (None, "") else "n%d" % n, attachments=atts, meta=meta)


def _post_types(opts):
    v = getattr(opts, "post_types", None) or "post"
    return {x.strip() for x in str(v).split(",") if x.strip()}
