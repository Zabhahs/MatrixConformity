"""Source adapters. Each turns one file into a stream of normalized records (core.record).

Auto-detection looks at the extension and the first lines/bytes; --adapter overrides it.
"""
import csv
import os

from . import discord, generic, imessage, meta, smsxml, telegram, whatsapp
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
}

DATA_EXT = {".txt", ".json", ".jsonl", ".ndjson", ".csv", ".tsv", ".xml", ".log", ""}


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


def detect(path, opts=None):
    """Return the adapter name for path, or None."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".xml":
        return "sms-xml" if smsxml.sniff(sniff_head(path, 8192), path) else None
    if ext == ".json":
        head = sniff_head(path)
        if meta.sniff(head, path):
            return "instagram" if "instagram" in path.lower() else "facebook"
        if discord.sniff(head, path):
            return "discord"
        if telegram.sniff(head, path):
            return "telegram"
        return None
    if ext in (".jsonl", ".ndjson"):
        return "jsonl"
    if ext in (".csv", ".tsv"):
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            header = next(csv.reader(f, delimiter="\t" if ext == ".tsv" else ","), [])
        if discord.sniff_csv(header):
            return "discord-csv"
        return "tsv" if ext == ".tsv" else "csv"
    lines = _first_lines(path)
    if whatsapp.sniff(lines):
        return "whatsapp"
    if imessage.sniff(lines):
        return "imessage"
    if generic.sniff_text(lines, opts):
        return "text"
    return None


def iter_files(paths):
    """Expand directories (recursively, sorted) to the data files inside them."""
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs.sort()
                for fn in sorted(files):
                    if os.path.splitext(fn)[1].lower() in DATA_EXT and not fn.startswith("."):
                        yield os.path.join(root, fn), True
        else:
            yield p, False
