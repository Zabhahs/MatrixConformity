"""Source adapters. Each turns one file into a stream of normalized records (core.record).

Auto-detection looks at the extension and the first lines/bytes; --adapter overrides it.
Chat adapters yield records of kind message / reaction / system; the journal and blog adapters
(journal, html, dayone, journal-json, keep, enex, wordpress, rss, atom) yield records of kind "entry".
"""
import csv
import os

from . import discord, enex, feeds, generic, imessage, journal, keep, meta, smsxml, telegram, whatsapp
from ..jsonstream import sniff as sniff_head

ADAPTERS = {
    "imessage": imessage.read,
    "whatsapp": whatsapp.read,
    "facebook": meta.read,
    "instagram": meta.read,
    "telegram": telegram.read,
    "discord": discord.read,
    "discord-csv": discord.read_csv,
    "sms-xml": smsxml.read,
    "csv": generic.read_csv,
    "tsv": generic.read_tsv,
    "jsonl": generic.read_jsonl,
    "text": generic.read_text,
    # journal entries and blog posts written by the subject (kind "entry")
    "journal": journal.read_text,
    "html": journal.read_html,
    "dayone": journal.read_dayone,
    "journal-json": journal.read_json,
    "keep": keep.read,
    "enex": enex.read,
    "wordpress": feeds.read_wordpress,
    "rss": feeds.read_rss,
    "atom": feeds.read_atom,
}

ENTRY_ADAPTERS = {"journal", "html", "dayone", "journal-json", "keep", "enex", "wordpress", "rss", "atom"}

MD_EXT = {".md", ".markdown", ".mdown", ".mkd"}
HTML_EXT = {".html", ".htm", ".xhtml"}
DATA_EXT = {".txt", ".json", ".jsonl", ".ndjson", ".csv", ".tsv", ".xml", ".log", ""} \
    | MD_EXT | HTML_EXT | {".text", ".rss", ".atom", ".enex"}


def _first_lines(path, n=200):
    out = []
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if line.strip():
                out.append(line)
                if len(out) >= n:
                    break
    return out


def _head_lines(path, n=8):
    """The first n lines as they are (blank lines included), for the journal date signal."""
    out = []
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            out.append(line.rstrip("\r\n"))
            if len(out) >= n:
                break
    return [l for l in out if l.strip()]


def detect(path, opts=None, from_dir=False):
    """Return the adapter name for path, or None.

    from_dir: the file was found by walking a directory (not named on the command line); a
    Markdown or HTML file found that way is taken as an entry only with an entry signal (§ journal
    detection in docs/index/intake-journal.md)."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xml", ".rss", ".atom"):
        head = sniff_head(path, 8192)
        if ext == ".xml" and smsxml.sniff(head, path):
            return "sms-xml"
        if feeds.sniff_wordpress(head):
            return "wordpress"
        if feeds.sniff_atom(head):
            return "atom"
        if feeds.sniff_rss(head):
            return "rss"
        return None
    if ext == ".enex":
        return "enex"
    if ext == ".json":
        head = sniff_head(path)
        if keep.sniff(head):
            return "keep"
        if meta.sniff(head, path):
            return "instagram" if "instagram" in path.lower() else "facebook"
        if discord.sniff(head, path):
            return "discord"
        if telegram.sniff(head, path):
            return "telegram"
        if journal.sniff_dayone(head):
            return "dayone"
        if journal.sniff_json_head(head):
            return "journal-json"
        return None
    if ext in (".jsonl", ".ndjson"):
        return "journal-json" if journal.sniff_jsonl(path, opts) else "jsonl"
    if ext in (".csv", ".tsv"):
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            header = next(csv.reader(f, delimiter="\t" if ext == ".tsv" else ","), [])
        if discord.sniff_csv(header):
            return "discord-csv"
        return "tsv" if ext == ".tsv" else "csv"
    if ext in HTML_EXT:
        head = sniff_head(path)
        if not from_dir and "<" in head:
            return "html"
        return "html" if journal.sniff_html(head) else None
    if ext in MD_EXT:
        if not from_dir or journal.has_date_signal(path, _head_lines(path)):
            return "journal"
        return None
    lines = _first_lines(path)
    if whatsapp.sniff(lines):
        return "whatsapp"
    if imessage.sniff(lines):
        return "imessage"
    if generic.sniff_text(lines, opts):
        return "text"
    if ext in (".txt", ".text", "") and journal.has_date_signal(path, _head_lines(path)):
        return "journal"
    return None


def iter_files(paths):
    """Expand directories (recursively, sorted) to the data files inside them."""
    for path, from_dir, _root in iter_files_rooted(paths):
        yield path, from_dir


def iter_files_rooted(paths):
    """As iter_files, also giving the input path each file came from (the directory named on the
    command line, or the file's own directory for a named file)."""
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs.sort()
                for fn in sorted(files):
                    if os.path.splitext(fn)[1].lower() in DATA_EXT and not fn.startswith("."):
                        yield os.path.join(root, fn), True, p
        else:
            yield p, False, os.path.dirname(os.path.abspath(p))
