"""Shared helpers for long-form entries (journal entries, blog posts) written by the subject.

An entry is a normalized record of kind "entry" (core.record): the writer is the single speaker
(identity), the journal or blog is the conversation, and the text keeps its paragraph structure
(paragraphs separated by one blank line). Quoted material (HTML <blockquote>, reblogged content,
Markdown "> " lines) stays in the text with every line prefixed "> " per quote level, so it reads
in place but is distinguishable from the subject's own writing. Title, URL, the source's own
author field, where the date came from, status and tags are carried in meta.

This module holds what the entry adapters share: date parsing (ISO, RFC 822, written-out dates,
file names), front matter, HTML-to-text, paragraph accounting and the record builder.
"""
import email.utils
import os
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

from ..core import Clock, fmt_offset, iso_local, parse_iso, record, UTC

# Hour of the local day used for an entry whose source gives a date but no time of day. Noon keeps
# the entry inside its own calendar day under export-analysis --day-offset (default 5 hours).
DATE_ONLY_HOUR = 12

# Identity used for entries when neither --author nor the source names a writer. "Me" matches the
# convention of chat exports for the exporting account.
DEFAULT_IDENTITY = "Me"

MONTHS = {}
for _i, _names in enumerate((("january", "jan"), ("february", "feb"), ("march", "mar"), ("april", "apr"),
                             ("may",), ("june", "jun"), ("july", "jul"), ("august", "aug"),
                             ("september", "sep", "sept"), ("october", "oct"), ("november", "nov"),
                             ("december", "dec")), 1):
    for _n in _names:
        MONTHS[_n] = _i
_MON = "(" + "|".join(sorted(MONTHS, key=len, reverse=True)) + r")\.?"
_WDAY = r"(?:(?:mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)(?:day|nesday|sday|urday|rsday)?\.?,?\s+)?"
_TIME = (r"(?:(?:,?\s*(?:at\s+)?|[T ])(\d{1,2}):(\d{2})(?::(\d{2})(?:[.,]\d+)?)?\s*([AaPp]\.?\s?[Mm]\.?)?"
         r"\s*(Z|[+-]\d{2}:?\d{2})?)?")
_DATE_RES = [
    ("ymd", re.compile(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})" + _TIME, re.I)),
    ("num", re.compile(r"(\d{1,2})[/.](\d{1,2})[/.](\d{2}|\d{4})" + _TIME, re.I)),
    ("mdy", re.compile(_MON + r"\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})" + _TIME, re.I)),
    ("dmy", re.compile(r"(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?" + _MON + r",?\s+(\d{4})" + _TIME, re.I)),
]
# decorations around a date line: Markdown heading marks, emphasis, a "Date:" label
_LINE_PREFIX = re.compile(r"^\s*(?:#{1,6}\s*)?(?:[*_]{1,2})?(?:date\s*:\s*(?:[*_]{1,2})?\s*)?", re.I)
_LINE_SUFFIX = re.compile(r"(?:[*_]{1,2})?\s*[:.]?\s*$")
# a heading line may carry a title after the date: "## 2023-11-04 - A walk"
_TITLE_SEP = re.compile(r"\s+(?:-|–|—|:|\|)\s+|:\s+")
_FILE_DATE = re.compile(r"(?<!\d)(\d{4})[-_.]?(\d{2})[-_.]?(\d{2})(?:[T_ ](\d{2})[-:.h]?(\d{2})(?:[-:.]?(\d{2}))?)?(?!\d)")


# ------------------------------------------------------------------ dates
def _valid(y, mo, d):
    try:
        datetime(y, mo, d)
        return True
    except ValueError:
        return False


def _apply_time(y, mo, d, hh, mm, ss, ampm, off):
    if hh is None:
        return datetime(y, mo, d), True
    h = int(hh)
    if ampm:
        p = ampm.lower().replace(".", "").replace(" ", "")
        if p == "pm" and h < 12:
            h += 12
        elif p == "am" and h == 12:
            h = 0
    if h > 23 or int(mm) > 59:
        return None
    dt = datetime(y, mo, d, h, int(mm), int(ss or 0))
    if off:
        if off.upper() == "Z":
            dt = dt.replace(tzinfo=UTC)
        else:
            sign = 1 if off[0] == "+" else -1
            o = off[1:].replace(":", "")
            dt = dt.replace(tzinfo=timezone(sign * timedelta(hours=int(o[:2]), minutes=int(o[2:]))))
    return dt, False


def parse_date_text(s, date_order="auto"):
    """A written date, alone, with an optional time: returns (datetime, date_only) or None.

    Accepted: 2023-11-04, 2023/11/04, 2023.11.04; 04/11/2023 and 04.11.2023 (order from
    date_order: dmy / mdy; auto = day first if the first field > 12, month first if the second
    > 12, else month first for "/" and day first for "."); November 4, 2023; Nov 4th 2023;
    4 November 2023; 4th of Nov, 2023; each with an optional leading weekday and an optional time
    "21:40", "9:40 pm", "at 9:40 PM", "T21:40:00+01:00". The whole string must be the date.
    """
    s = re.sub(r"\s+", " ", (s or "").replace(" ", " ").replace(" ", " ")).strip()
    m0 = re.match(_WDAY, s, re.I)
    if m0 and m0.end() and not re.match(r"\d", s):
        s = s[m0.end():]
    for kind, rx in _DATE_RES:
        m = rx.fullmatch(s)
        if not m:
            continue
        g = m.groups()
        if kind == "ymd":
            y, mo, d = int(g[0]), int(g[1]), int(g[2])
        elif kind == "num":
            a, b, y = int(g[0]), int(g[1]), int(g[2])
            if y < 100:
                y += 2000
            order = date_order if date_order in ("dmy", "mdy") else None
            if order is None:
                order = "dmy" if a > 12 else "mdy" if b > 12 else ("mdy" if "/" in s[:6] else "dmy")
            d, mo = (a, b) if order == "dmy" else (b, a)
        elif kind == "mdy":
            mo, d, y = MONTHS[g[0].lower()], int(g[1]), int(g[2])
        else:
            d, mo, y = int(g[0]), MONTHS[g[1].lower()], int(g[2])
        if not _valid(y, mo, d):
            return None
        return _apply_time(y, mo, d, *g[3:8])
    return None


def parse_date_line(line, date_order="auto"):
    """A line that is only a date (optionally a Markdown heading, emphasised, or "Date: ..."),
    or a heading "# <date> - <title>". Returns (datetime, date_only, title or None) or None."""
    if not line or len(line) > 120:
        return None
    heading = line.lstrip().startswith("#")
    body = _LINE_SUFFIX.sub("", _LINE_PREFIX.sub("", line))
    r = parse_date_text(body, date_order)
    if r:
        return r[0], r[1], None
    if heading:
        for m in _TITLE_SEP.finditer(body):
            r = parse_date_text(body[:m.start()], date_order)
            if r and body[m.end():].strip():
                return r[0], r[1], body[m.end():].strip()
    return None


def filename_date(path):
    """A date (and optional time after T, _ or space) in the file name: 2023-11-04-title.md,
    20231104.txt, 2023_11_04 2140.md. Returns (naive datetime, date_only) or None."""
    base = os.path.splitext(os.path.basename(path))[0]
    for m in _FILE_DATE.finditer(base):
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if not (1900 <= y <= 2200) or not _valid(y, mo, d):
            continue
        if m.group(4) and int(m.group(4)) < 24 and int(m.group(5)) < 60:
            return datetime(y, mo, d, int(m.group(4)), int(m.group(5)), int(m.group(6) or 0) % 60), False
        return datetime(y, mo, d), True
    return None


def parse_any_date(value, date_order="auto"):
    """Front-matter / feed / JSON date values: ISO (also "2023-11-04 10:00:00 -0500"), date-only
    ISO, RFC 822 (RSS pubDate), or a written date. Returns (datetime, date_only) or None."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value, False
    s = str(value).strip()
    if not s:
        return None
    dt = parse_iso(s)
    if dt is not None:
        return dt, False
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m and _valid(int(m.group(1)), int(m.group(2)), int(m.group(3))):
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))), True
    if re.match(r"^[A-Za-z]{3},?\s+\d|^\d{1,2}\s+[A-Za-z]{3}\s+\d{4}\s+\d", s):
        try:
            dt = email.utils.parsedate_to_datetime(s)
            if dt is not None and dt.year > 1:
                return dt, False
        except (TypeError, ValueError, IndexError):
            pass
    return parse_date_text(s, date_order)


def when(clock, dt, date_only, stream, zone=None):
    """(datetime, date_only) -> (utc, local, tz, meta, time_inferred).

    Aware datetimes keep their own offset; naive ones are read in --tz (or zone, an IANA name the
    source gives for this entry). Date-only values are placed at DATE_ONLY_HOUR local time and
    marked time_inferred with meta.date_only."""
    meta = {}
    if date_only:
        dt = dt.replace(hour=DATE_ONLY_HOUR, minute=0, second=0, microsecond=0)
        meta["date_only"] = True
    if dt.tzinfo is not None:
        u, loc, tz = clock.aware(dt)
    elif zone:
        z = zone_or_none(zone)
        if z is None:
            u, loc, tz, m = clock.naive(dt, stream)
            meta.update(m)
        else:
            u, loc, tz, m = Clock(zone).naive(dt, stream)
            meta.update(m)
    else:
        u, loc, tz, m = clock.naive(dt, stream)
        meta.update(m)
    return u, loc, tz, meta, bool(date_only)


def zone_or_none(name):
    try:
        return ZoneInfo(name) if name else None
    except (KeyError, ValueError, OSError):
        return None


def in_zone(u, zone_name, clock):
    """Render an exact UTC instant in the entry's own IANA zone when the source names one."""
    z = zone_or_none(zone_name)
    if z is None:
        return u, iso_local(u.astimezone(clock.zone)), clock.zone_name
    return u, iso_local(u.astimezone(z)), zone_name


def offset_pair(local_naive, utc_naive):
    """A source that gives both a local and a UTC wall time (WordPress post_date / post_date_gmt):
    exact UTC, local rendered in the fixed offset between them (rounded to minutes)."""
    u = utc_naive.replace(tzinfo=UTC)
    mins = round((local_naive - utc_naive).total_seconds() / 60)
    off = timedelta(minutes=mins)
    loc = u.astimezone(timezone(off))
    return u, iso_local(loc), fmt_offset(off)


def mtime_when(clock, path):
    u, loc, tz = clock.epoch(os.path.getmtime(path))
    return u, loc, tz, {}, True


# ------------------------------------------------------------------ front matter
def split_front_matter(text):
    """YAML (--- ... ---) or TOML (+++ ... +++) front matter at the start of a file.
    Returns (dict, body). Simple keys only: "key: value", "key = value", lists as [a, b] or
    "- item" lines under a key."""
    if not text.startswith(("---", "+++")):
        return {}, text
    fence = text[:3]
    lines = text.split("\n")
    if lines[0].strip() != fence:
        return {}, text
    for i in range(1, min(len(lines), 400)):
        if lines[i].strip() in (fence, "...") and (lines[i].strip() == fence or fence == "---"):
            return _parse_fm(lines[1:i], toml=fence == "+++"), "\n".join(lines[i + 1:])
    return {}, text


def _scalar(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    if s.startswith("[") and s.endswith("]"):
        return [_scalar(x) for x in re.findall(r"\"[^\"]*\"|'[^']*'|[^,\[\]]+", s[1:-1]) if x.strip()]
    low = s.lower()
    if low in ("true", "yes"):
        return True
    if low in ("false", "no"):
        return False
    return s


def _parse_fm(lines, toml=False):
    out, last = {}, None
    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m = re.match(r"^-\s+(.*)$", raw.strip())
        if m and last is not None and raw[:1] in (" ", "-", "\t"):
            if not isinstance(out.get(last), list):
                out[last] = []
            out[last].append(_scalar(m.group(1)))
            continue
        if raw[:1] in (" ", "\t"):
            continue  # nested mapping: not used
        m = re.match(r"^([A-Za-z0-9_.-]+)\s*" + ("=" if toml else ":") + r"\s*(.*)$", raw)
        if m:
            last = m.group(1).lower()
            out[last] = _scalar(m.group(2)) if m.group(2).strip() else None
    return out


def fm_draft(fm):
    """Front matter marks a draft: draft: true, published: false, or status other than publish(ed)."""
    if fm.get("draft") is True or fm.get("published") is False:
        return "draft"
    st = fm.get("status")
    if isinstance(st, str) and st.strip() and st.strip().lower() not in ("publish", "published", "public"):
        return st.strip().lower()
    return None


# ------------------------------------------------------------------ text shape
QUOTE_LINE = re.compile(r"^\s{0,3}>")
MAX_QUOTE_DEPTH = 20    # deeper quote marks are dropped: their words stay, quoted at this level
DEEP_QUOTE = re.compile(r"^(\s{0,3}(?:>\s?){%d})(?:>\s?)+" % MAX_QUOTE_DEPTH)


def normalize_text(text):
    """Line endings to \\n, trailing spaces removed, runs of blank lines collapsed to one,
    leading and trailing blank lines removed, quote marks past MAX_QUOTE_DEPTH removed."""
    t = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    t = "\n".join(DEEP_QUOTE.sub(r"\1", l).rstrip() for l in t.split("\n"))
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip("\n")


def paragraphs(text):
    return [p for p in re.split(r"\n[ \t]*\n", text or "") if p.strip()]


def is_quote(par):
    lines = [l for l in par.split("\n") if l.strip()]
    return bool(lines) and all(QUOTE_LINE.match(l) for l in lines)


WORD_RE = re.compile(r"\w+(?:['’-]\w+)*")


def word_counts(text):
    """(own words, quoted words): words in paragraphs that are not quoted material, and in those that are."""
    own = quoted = 0
    for p in paragraphs(text):
        lines = p.split("\n")
        for l in lines:
            n = len(WORD_RE.findall(re.sub(r"^\s{0,3}(?:>\s?)+", "", l)))
            if QUOTE_LINE.match(l):
                quoted += n
            else:
                own += n
    return own, quoted


def shape_meta(text):
    ps = paragraphs(text)
    return {"paragraphs": len(ps), "quoted_paragraphs": sum(1 for p in ps if is_quote(p))}


# ------------------------------------------------------------------ identity
def author_name(v):
    if isinstance(v, dict):
        v = v.get("name") or v.get("display_name") or v.get("login") or v.get("username")
    if isinstance(v, list):
        v = v[0] if v else None
        return author_name(v)
    return str(v).strip() if v not in (None, "") else None


def identity_for(opts, source_author):
    forced = getattr(opts, "author", None)
    if forced:
        return forced
    return source_author or DEFAULT_IDENTITY


def keep_author(opts, source_author):
    """--only-author: keep entries whose source author equals it (case-insensitive)."""
    want = getattr(opts, "only_author", None)
    if not want:
        return True
    return (source_author or "").strip().casefold() == want.strip().casefold()


def keep_status(opts, status):
    if not status or status in ("publish", "published", "public"):
        return True
    return bool(getattr(opts, "include_drafts", False))


def skipped(opts, why, n=1):
    """Count entries left out (drafts, comments, other post types ...) for source.json."""
    if opts is None:
        return
    d = getattr(opts, "journal_skipped", None)
    if d is None:
        try:
            d = {}
            setattr(opts, "journal_skipped", d)
        except AttributeError:
            return
    d[why] = d.get(why, 0) + n


def entry(conv, identity, w, text, *, title=None, url=None, native_id=None, attachments=None, display=None,
          meta=None):
    """Build an entry record. w = (utc, local, tz, time_meta, time_inferred)."""
    u, loc, tz, tmeta, inferred = w
    text = normalize_text(text)
    m = {}
    if title:
        m["title"] = re.sub(r"\s+", " ", str(title)).strip()
    if url:
        m["url"] = str(url).strip()
    m.update(tmeta or {})
    m.update(meta or {})
    m.update(shape_meta(text))
    return record(conv, identity, u, loc, tz, text, kind="entry", display=display,
                  attachments=attachments, native_id=native_id, meta=m, time_inferred=inferred)


# ------------------------------------------------------------------ HTML to text
BLOCK = {"p", "div", "section", "article", "main", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol",
         "pre", "blockquote", "table", "tr", "dd", "dt", "dl", "figure", "figcaption", "address", "center",
         "details", "summary", "body", "html", "hr", "td", "th", "caption"}
SKIP = {"script", "style", "noscript", "template", "svg", "nav", "aside", "form", "button", "iframe",
        "select", "textarea", "header", "footer", "object", "canvas", "head", "math", "audio", "video"}
VOID = {"br", "hr", "img", "meta", "link", "input", "source", "track", "wbr", "area", "base", "col",
        "embed", "param", "keygen"}
# id / class tokens that mark a comment section (not checked on html, body, article, main)
COMMENT_RE = re.compile(r"(^|[-_])(comments?|commentlist|respond|disqus(_thread)?)($|[-_])", re.I)
# class tokens that mark reblogged / embedded content written by someone else
REBLOG_RE = re.compile(r"reblog|twitter-tweet|instagram-media|embedded-post|quoted-post", re.I)


class _Acc:
    def __init__(self):
        self.pars, self.buf, self.atts = [], [], {}    # atts: a dict kept as an ordered set

    def flush(self, depth, pre):
        raw = "".join(self.buf)
        self.buf = []
        if pre:
            lines = [l.rstrip() for l in raw.strip("\n").split("\n")]
        else:
            lines = [re.sub(r"[ \t\r\f\v ]+", " ", l).strip() for l in raw.split("\n")]
            lines = [l for l in lines if l and l != "-"]
        if not any(l.strip() for l in lines):
            return
        pre_q = "> " * min(depth, MAX_QUOTE_DEPTH)
        self.pars.append("\n".join((pre_q + l).rstrip() for l in lines))


class HtmlText(HTMLParser):
    """Article text from an HTML page or fragment (standard library html.parser).

    page mode: the text of the first <article>, else <main>, else <body>; title from <h1>, then
    og:title, then <title>; date from <time datetime>, then article:published_time / date meta;
    author from meta author / article:author / rel=author; URL from canonical / og:url.
    Comment sections (id/class "comments", "respond", "disqus" ...), scripts, navigation, headers,
    footers, asides and forms are left out. <blockquote> and reblog/embed containers become "> "
    lines. newlines=True treats blank lines in text as paragraph breaks and single newlines as
    line breaks (WordPress content stored without <p> tags).
    """

    def __init__(self, newlines=False):
        super().__init__(convert_charrefs=True)
        self.newlines = newlines
        self.stack = []
        self.open = Counter()    # the stack's tags: an end tag that closes nothing is seen without a walk
        self.skip = self.comments = self.quote = self.pre = 0
        self.article_depth = self.main_depth = 0
        self.articles = 0
        self.acc = {"article": _Acc(), "main": _Acc(), "body": _Acc()}
        self.metas = {}
        self.links = {}
        self.title_parts, self.in_title = [], False
        self.h1, self.h1_parts, self.in_h1 = None, [], 0
        self.time_article = self.time_any = None
        self.author_link = None
        self.in_author_link = False

    # -- which accumulators receive text
    def _active(self):
        out = [self.acc["body"]]
        if self.main_depth:
            out.append(self.acc["main"])
        if self.article_depth and self.articles == 1:
            out.append(self.acc["article"])
        return out

    def _flush(self):
        for a in self.acc.values():
            if a.buf:
                a.flush(self.quote, self.pre)

    def handle_starttag(self, tag, attrs):
        tag = tag.lower().rsplit(":", 1)[-1]
        at = {k.lower(): (v or "") for k, v in attrs}
        if tag == "meta":
            k = (at.get("property") or at.get("name") or at.get("itemprop") or "").lower()
            if k and k not in self.metas:
                self.metas[k] = at.get("content", "")
            return
        if tag == "link":
            for rel in at.get("rel", "").lower().split():
                self.links.setdefault(rel, at.get("href", ""))
            return
        if tag == "title" and not self.comments:
            self.in_title = True
        if tag == "time" and not self.comments and at.get("datetime"):
            if self.article_depth and self.time_article is None:
                self.time_article = at["datetime"]
            if self.time_any is None:
                self.time_any = at["datetime"]
        if tag == "a" and "author" in at.get("rel", "").lower().split() and not self.comments:
            self.in_author_link = self.author_link is None
        if tag in VOID:
            if self.skip or self.comments:
                return
            if tag == "br":
                for a in self._active():
                    a.buf.append("\n")
            elif tag == "hr":
                self._flush()
            elif tag == "img" and at.get("src"):
                for a in self._active():
                    a.atts[at["src"]] = None
            return
        flags = set()
        tokens = (at.get("id", "") + " " + at.get("class", "")).split()
        if tag not in ("html", "body", "article", "main") and any(COMMENT_RE.search(t) for t in tokens):
            flags.add("comments")
            self.comments += 1
        if tag in SKIP:
            flags.add("skip")
            self.skip += 1
        if tag in BLOCK or flags:
            self._flush()
        if tag == "blockquote" or any(REBLOG_RE.search(t) for t in at.get("class", "").split()):
            flags.add("quote")
            self.quote += 1
        if tag == "pre":
            flags.add("pre")
            self.pre += 1
        if tag == "article" and not self.comments:
            flags.add("article")
            if self.article_depth == 0:
                self.articles += 1
            self.article_depth += 1
        if tag == "main" and not self.comments:
            flags.add("main")
            self.main_depth += 1
        if tag == "h1" and not self.comments and self.h1 is None:
            flags.add("h1")
            self.in_h1 += 1
        if tag == "li" and not (self.skip or self.comments):
            for a in self._active():          # items of one list stay together in one paragraph
                a.buf.append("\n- ")
        self.stack.append((tag, flags))
        self.open[tag] += 1

    def handle_endtag(self, tag):
        tag = tag.lower().rsplit(":", 1)[-1]
        if tag == "title":
            self.in_title = False
        if tag == "a":
            self.in_author_link = False
        if tag in VOID:
            return
        if not self.open[tag]:
            return
        while self.stack:
            t, flags = self.stack.pop()
            self.open[t] -= 1
            if t in BLOCK or flags:
                self._flush()
            for f in flags:
                if f == "comments":
                    self.comments -= 1
                elif f == "skip":
                    self.skip -= 1
                elif f == "quote":
                    self.quote -= 1
                elif f == "pre":
                    self.pre -= 1
                elif f == "article":
                    self.article_depth -= 1
                elif f == "main":
                    self.main_depth -= 1
                elif f == "h1":
                    self.in_h1 -= 1
                    if self.h1 is None:
                        self.h1 = re.sub(r"\s+", " ", "".join(self.h1_parts)).strip() or None
            if t == tag:
                break

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        if self.comments:
            return
        if self.in_h1:
            self.h1_parts.append(data)
        if self.in_author_link:
            self.author_link = (self.author_link or "") + data
        if self.skip:
            return
        if self.pre:
            for a in self._active():
                a.buf.append(data)
            return
        if self.newlines and "\n" in data:
            parts = re.split(r"\n[ \t]*\n", data)
            for i, part in enumerate(parts):
                if i:
                    self._flush()
                if part:
                    for a in self._active():
                        a.buf.append(part)          # a single newline stays a line break
            return
        for a in self._active():
            a.buf.append(data.replace("\n", " "))

    def result(self):
        self._flush()
        if self.acc["article"].pars:
            scope = "article"
        elif self.acc["main"].pars:
            scope = "main"
        else:
            scope = "body"
        acc = self.acc[scope]
        m = self.metas
        title = (self.h1 or m.get("og:title") or m.get("twitter:title")
                 or re.sub(r"\s+", " ", "".join(self.title_parts)).strip() or None)
        pars = list(acc.pars)
        if title and pars and re.sub(r"\s+", " ", pars[0]).strip() == title:
            pars = pars[1:]
        date = (self.time_article or m.get("article:published_time") or m.get("datepublished")
                or m.get("date") or m.get("dc.date") or m.get("dcterms.created") or self.time_any)
        author = (m.get("author") or m.get("article:author") or m.get("dc.creator")
                  or (self.author_link or "").strip() or None)
        url = self.links.get("canonical") or m.get("og:url") or None
        return {"text": "\n\n".join(pars), "title": title, "date": date, "author": author, "url": url,
                "attachments": list(acc.atts), "scope": scope, "articles": self.articles}


def html_to_text(html, newlines=False):
    p = HtmlText(newlines=newlines)
    p.feed(html or "")
    p.close()
    return p.result()


DAYONE_ESC = re.compile(r"\\([\\`*_{}\[\]()#+\-.!>|~])")


def post_types(opts):
    """--post-types as a set (default: post), for the WordPress export and REST adapters."""
    v = getattr(opts, "post_types", None) or "post"
    return {x.strip() for x in str(v).split(",") if x.strip()}
