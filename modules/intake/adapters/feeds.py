"""Blog exports and feeds saved to disk: WordPress export (WXR), RSS 2.0 / RSS 1.0 (RDF), Atom.
Each post becomes one record of kind "entry" (see entries.py).

wordpress  WXR (WordPress "Tools > Export"): <rss><channel><item> with title, link, pubDate,
           dc:creator, content:encoded, wp:post_id, wp:post_date, wp:post_date_gmt, wp:status,
           wp:post_type, category. Default: post type "post" (--post-types to widen) with status
           "publish" (--include-drafts to take every status). wp:comment elements inside an item
           (the blog's comments) are never read. Time: post_date_gmt (exact UTC) with the local
           offset from post_date; else post_date in --tz (drafts); else pubDate.
rss        <item>: title, link, guid, pubDate / dc:date, author / dc:creator, content:encoded
           (else description, marked meta.content_from = "description").
atom       <entry>: title, link rel=alternate, id, published (else updated), author/name, content
           (else summary), category term; app:draft yes = draft.
Feeds of comments are not entries: RSS/Atom items whose link carries "#comment-" and Atom entries
with thr:in-reply-to are left out. The files are read with an XML pull parser in 64 KiB pieces; each
item is cleared once read.
"""
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime

from . import entries as E

WP_NS_HINT = "wordpress.org/export"
# bytes fed to the XML pull parser at a time; the parsed elements of one piece are held until read
READ_CHUNK = 1 << 16


def _local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _ns(tag):
    return tag[1:].split("}", 1)[0] if isinstance(tag, str) and tag.startswith("{") else ""


def sniff_wordpress(head):
    return "<rss" in head and WP_NS_HINT in head


def sniff_rss(head):
    return ("<rss" in head or ("<rdf:RDF" in head and "purl.org/rss" in head)) and WP_NS_HINT not in head


def sniff_atom(head):
    return "<feed" in head and "http://www.w3.org/2005/Atom" in head


def _items(path, item_tag, top_title_parent):
    """Stream (channel_title, element, extra) for every item_tag element; extra holds WXR
    author display names. The element is cleared after the caller is done with it."""
    parser = ET.XMLPullParser(events=("start", "end"))
    path_stack = []
    elems = []
    channel_title = [None]
    authors = {}
    with open(path, "rb") as f:
        while True:
            data = f.read(READ_CHUNK)
            if data:
                parser.feed(data)
            else:
                parser.close()
            for ev, el in parser.read_events():
                name = _local(el.tag)
                if ev == "start":
                    path_stack.append(name)
                    elems.append(el)
                    continue
                path_stack.pop()
                elems.pop()
                parent = path_stack[-1] if path_stack else ""
                if name == "title" and parent == top_title_parent and channel_title[0] is None:
                    channel_title[0] = (el.text or "").strip() or None
                elif name == "author" and parent == "channel" and WP_NS_HINT in _ns(el.tag):
                    login = _child_text(el, "author_login")
                    disp = _child_text(el, "author_display_name")
                    if login:
                        authors[login] = disp or login
                    el.clear()
                elif name == item_tag and item_tag not in path_stack:
                    yield channel_title[0], el, authors
                    el.clear()
                    if elems:
                        elems[-1].remove(el)      # read items are dropped from the tree
            if not data:
                break


def _child(el, name, ns_hint=None):
    for c in el:
        if _local(c.tag) == name and (ns_hint is None or ns_hint in _ns(c.tag)):
            return c
    return None


def _child_text(el, name, ns_hint=None):
    c = _child(el, name, ns_hint)
    return (c.text or "").strip() if c is not None and c.text else None


def _children(el, name, ns_hint=None):
    return [c for c in el if _local(c.tag) == name and (ns_hint is None or ns_hint in _ns(c.tag))]


def _conv(path, opts, title):
    return getattr(opts, "conversation", None) or title or os.path.splitext(os.path.basename(path))[0]


def _post_types(opts):
    v = getattr(opts, "post_types", None) or "post"
    return {x.strip() for x in str(v).split(",") if x.strip()}


def _body(html, meta):
    r = E.html_to_text(html or "", newlines=True)
    return r["text"], r["attachments"]


def _naive(s):
    if not s or s.startswith("0000"):
        return None
    try:
        return datetime.strptime(s.strip(), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


# ------------------------------------------------------------------ WordPress WXR
def read_wordpress(path, clock, opts):
    order = getattr(opts, "date_order", None) or "auto"
    types = _post_types(opts)
    for k, (ctitle, it, authors) in enumerate(_items(path, "item", "channel"), 1):
        conv = _conv(path, opts, ctitle)
        ptype = _child_text(it, "post_type", WP_NS_HINT) or "post"
        status = (_child_text(it, "status", WP_NS_HINT) or "publish").lower()
        if ptype not in types:
            E.skipped(opts, "post_type:" + ptype)
            continue
        if not E.keep_status(opts, status):
            E.skipped(opts, "status:" + status)
            continue
        login = _child_text(it, "creator", "purl.org/dc")
        src_author = authors.get(login, login) if login else None
        if not (E.keep_author(opts, login) or E.keep_author(opts, src_author)):
            E.skipped(opts, "other_author")
            continue
        n_comments = len(_children(it, "comment", WP_NS_HINT))
        if n_comments:
            E.skipped(opts, "comments", n_comments)
        meta = {"status": status, "post_type": ptype}
        gmt = _naive(_child_text(it, "post_date_gmt", WP_NS_HINT))
        loc = _naive(_child_text(it, "post_date", WP_NS_HINT))
        pub = _child_text(it, "pubDate")
        if gmt and loc:
            u, l, tz = E.offset_pair(loc, gmt)
            w = (u, l, tz, {}, False)
            meta["date_from"] = "post_date_gmt"
        elif loc:                         # drafts: post_date_gmt is 0000-00-00 and pubDate is a placeholder
            w = E.when(clock, loc, False, conv)
            meta["date_from"] = "post_date"
        else:
            d = E.parse_any_date(pub, order) if pub else None
            if not d:
                E.skipped(opts, "no_date")
                continue
            w = E.when(clock, d[0], d[1], conv)
            meta["date_from"] = "pubDate"
        content = _child_text(it, "encoded", "purl.org/rss/1.0/modules/content") or ""
        text, atts = _body(content, meta)
        cats = [(c.text or "").strip() for c in _children(it, "category") if (c.text or "").strip()]
        if cats:
            meta["tags"] = cats
        if login:
            meta["source_author"] = login
        pid = _child_text(it, "post_id", WP_NS_HINT)
        ident = E.identity_for(opts, login)
        display = src_author if (src_author and src_author != ident and not getattr(opts, "author", None)) else None
        yield E.entry(conv, ident, w, text, title=_child_text(it, "title"), url=_child_text(it, "link"),
                      native_id=pid or "n%d" % k, attachments=atts, display=display, meta=meta)


# ------------------------------------------------------------------ RSS
def read_rss(path, clock, opts):
    order = getattr(opts, "date_order", None) or "auto"
    for k, (ctitle, it, _a) in enumerate(_items(path, "item", "channel"), 1):
        conv = _conv(path, opts, ctitle)
        link = _child_text(it, "link")
        if link and "#comment-" in link:
            E.skipped(opts, "comments")
            continue
        src_author = _child_text(it, "creator", "purl.org/dc") or _child_text(it, "author")
        if not E.keep_author(opts, src_author):
            E.skipped(opts, "other_author")
            continue
        meta = {}
        pub = _child_text(it, "pubDate") or _child_text(it, "date", "purl.org/dc")
        d = E.parse_any_date(pub, order) if pub else None
        if not d:
            E.skipped(opts, "no_date")
            continue
        w = E.when(clock, d[0], d[1], conv)
        meta["date_from"] = "pubDate" if _child_text(it, "pubDate") else "dc:date"
        content = _child_text(it, "encoded", "purl.org/rss/1.0/modules/content")
        if content:
            meta["content_from"] = "content:encoded"
        else:
            content = _child_text(it, "description") or ""
            meta["content_from"] = "description"
        text, atts = _body(content, meta)
        cats = [(c.text or "").strip() for c in _children(it, "category") if (c.text or "").strip()]
        if cats:
            meta["tags"] = cats
        if src_author:
            meta["source_author"] = src_author
        guid = _child_text(it, "guid") or it.get("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}about") or link
        yield E.entry(conv, E.identity_for(opts, src_author), w, text, title=_child_text(it, "title"), url=link,
                      native_id=guid or "n%d" % k, attachments=atts, meta=meta)


# ------------------------------------------------------------------ Atom
def _atom_content(el):
    """Text of an Atom content/summary/title element: html (escaped), xhtml (inline elements) or text."""
    if el is None:
        return None, None
    typ = (el.get("type") or "text").lower()
    if typ == "xhtml":
        parts = [el.text or ""]
        for c in el:
            for x in c.iter():
                x.tag = _local(x.tag)
            parts.append(ET.tostring(c, encoding="unicode"))
        return "".join(parts), "html"
    if typ in ("html", "text/html"):
        return el.text or "", "html"
    return el.text or "", "text"


def read_atom(path, clock, opts):
    order = getattr(opts, "date_order", None) or "auto"
    for k, (ftitle, it, _a) in enumerate(_items(path, "entry", "feed"), 1):
        conv = _conv(path, opts, ftitle)
        if _child(it, "in-reply-to") is not None:
            E.skipped(opts, "comments")
            continue
        link = None
        for l in _children(it, "link"):
            if (l.get("rel") or "alternate") == "alternate":
                link = l.get("href")
                break
        if link and "#comment-" in link:
            E.skipped(opts, "comments")
            continue
        a = _child(it, "author")
        src_author = _child_text(a, "name") if a is not None else None
        if not E.keep_author(opts, src_author):
            E.skipped(opts, "other_author")
            continue
        status = None
        ctl = _child(it, "control")
        if ctl is not None and (_child_text(ctl, "draft") or "").lower() == "yes":
            status = "draft"
        if not E.keep_status(opts, status):
            E.skipped(opts, "draft")
            continue
        meta = {}
        pub = _child_text(it, "published")
        meta["date_from"] = "published"
        if not pub:
            pub = _child_text(it, "updated")
            meta["date_from"] = "updated"
        d = E.parse_any_date(pub, order) if pub else None
        if not d:
            E.skipped(opts, "no_date")
            continue
        w = E.when(clock, d[0], d[1], conv)
        body, kind = _atom_content(_child(it, "content"))
        meta["content_from"] = "content"
        if body is None:
            body, kind = _atom_content(_child(it, "summary"))
            meta["content_from"] = "summary"
        atts = []
        if kind == "html":
            body, atts = _body(body, meta)
        title, tkind = _atom_content(_child(it, "title"))
        if title and tkind == "html":
            title = E.html_to_text(title)["text"]
        cats = [c.get("term") for c in _children(it, "category") if c.get("term")]
        if cats:
            meta["tags"] = cats
        if status:
            meta["status"] = status
        if src_author:
            meta["source_author"] = src_author
        yield E.entry(conv, E.identity_for(opts, src_author), w, body or "", title=title, url=link,
                      native_id=_child_text(it, "id") or link or "n%d" % k, attachments=atts, meta=meta)
