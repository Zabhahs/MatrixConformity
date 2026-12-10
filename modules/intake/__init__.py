"""Auditing fictitious narratives against benchmark.

Preface. This module is prefaced "Auditing fictitious narratives against benchmark" because
synthetic narratives will be generated, specific factors in them changed, and the analysis
tool's output measured against them to gauge the tool's effectiveness.

intake: the chat intake module of MatrixConformity.

Large text files and chat exports (iMessage text exports, WhatsApp, Facebook Messenger,
Instagram, Telegram, Discord, Android SMS Backup & Restore, generic CSV/TSV/JSONL and plain
text) are streamed in. Each speaker of each source is first separated into an independent,
timestamped chat log of their own; a single SQLite index records every message so that
meta-analysis can return from a flagged spot in one speaker's log to the full exchange
(flag / context / mine). An actor map declares which identities across sources are the same
actor; synthesize merges their sources into one complete de-duplicated sequence, and
export-analysis writes it in the analysis reader format.

Authoritative description: docs/modules/intake.md. Python 3 standard library only.
Run: python3 -m intake --help   (from modules/), or python3 modules/intake/intake.py --help
"""
__version__ = "1.0.0"
