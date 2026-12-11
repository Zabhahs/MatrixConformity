"""Write-up engine: fill the section templates from the gathered profile, add the insights, and
return a document that renders to Markdown or HTML.

Authoritative description: docs/modules/writeup.md. Templates: templates/*.json. They use the
insights condition language (modules/insights/expr.py) and the insights evaluation context, so a
template slot obeys the same words-not-numbers check (insights.keys.disclosure_problems).
"""
import mclog
import glob
import json
import os

from insights import engine as ins
from insights import expr
from insights.expr import Missing, Undefined
from insights.profile import Snapshot

from . import source

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(HERE, "templates")
INSIGHTS_TOP = 6          # insights listed in the "What the insights point to" section
INSIGHTS_SECTION = {"id": "insights", "title": "What the insights point to", "order": 12}


def load_templates(templates_dir=TEMPLATES_DIR):
    """-> (sections sorted by order, word tables). Each section: {section, title, order, paragraphs}."""
    sections, tables = [], {}
    for path in sorted(glob.glob(os.path.join(templates_dir, "*.json"))):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if os.path.basename(path) == "tables.json":
            tables.update({k: v for k, v in data.items() if not k.startswith("_")})
        else:
            data["_file"] = os.path.basename(path)
            sections.append(data)
    sections.sort(key=lambda s: s["order"])
    ids = [p["id"] for s in sections for p in s["paragraphs"]]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise ValueError("duplicate template ids: %s" % ", ".join(dup))
    return sections, tables


def paragraphs(sections):
    """Every paragraph template, in the rule shape insights.keys reads (`says`, `threshold_disclosure`)."""
    return [p for s in sections for p in s["paragraphs"]]


def _lexicon_names(active, lexicon):
    out, seen = [], set()
    for s in active or []:
        sid = s.get("id") if isinstance(s, dict) else s
        if sid in lexicon and sid not in seen:
            seen.add(sid)
            out.append({"id": sid, "name": lexicon[sid]["name"], "means": ins.first_sentence(lexicon[sid]["definition"])})
    return out


@mclog.traced("writeup.build", arg=None)
def build(snapshot=None, as_of=None, gathered=None, templates=None, insights_result=None, top=INSIGHTS_TOP):
    """The write-up document.

    snapshot: a profile snapshot (read through source.gather, i.e. the Yesod gather), or
    gathered: a descent.Gather already made. insights_result: an insights run to reuse (else run here).
    -> {"writeup", "version", "as_of", "snapshot_id", "subject_id", "sections": [{id, title, blocks}],
        "skipped": [{id, missing | blocked}], "notes"}
    Each block is {"kind": "p" | "li", "text", "id", "status", "basis"}.
    """
    g = gathered if gathered is not None else source.gather(snapshot, as_of)
    snap = Snapshot.from_gather(g)
    sections, wtables = templates or load_templates()
    rules, itables, thresholds = ins.load_rules()
    tables = dict(itables, **wtables)
    ctx = ins.Context(snap, tables, thresholds, [])
    out, skipped = [], []
    for sec in sections:
        blocks = []
        for p in sec["paragraphs"]:
            miss = [k for k in p.get("requires", []) if not snap.has(k)]
            if miss:
                skipped.append({"id": p["id"], "missing": miss})
                continue
            try:
                if p.get("when") and not expr.evaluate(expr.parse(p["when"]), ctx):
                    continue
                window = snap.window(p["timing"]["window"]) if p.get("timing") else None
                if p.get("timing") and not window:
                    skipped.append({"id": p["id"], "missing": ["timing window " + p["timing"]["window"]]})
                    continue
                text = ins.fill(p["says"], ctx, window)
            except Missing as e:
                skipped.append({"id": p["id"], "missing": [e.key]})
                continue
            except Undefined as e:
                skipped.append({"id": p["id"], "blocked": e.what})
                continue
            except (KeyError, TypeError, ValueError, ZeroDivisionError) as e:
                skipped.append({"id": p["id"], "blocked": "unexpected profile value: %s: %s" % (type(e).__name__, e)})
                continue
            blocks.append({"kind": p.get("kind", "p"), "text": text.strip(), "id": p["id"],
                           "status": p["status"], "basis": p.get("basis", "")})
        if blocks:
            out.append({"id": sec["section"], "title": sec["title"], "order": sec["order"], "blocks": blocks})

    # Insights: the engine's own words (already checked by `insights check`), from the same gather.
    res = insights_result if insights_result is not None else ins.run(snap, rules, itables, thresholds)
    acts = sorted((a for grp in ins.GROUPS for a in res["groups"][grp]), key=lambda a: (-a["rank"], a["id"]))[:top]
    if acts:
        blocks = []
        for a in acts:
            t = a["title"].rstrip(".") + ". " + a["text"]
            if a.get("timing") and a["timing"].get("text"):
                t += " " + a["timing"]["text"]
            blocks.append({"kind": "li", "text": t, "id": "insight:" + a["id"], "status": a["status"], "basis": a["basis"]})
        out.append(dict(INSIGHTS_SECTION, blocks=blocks))

    vocab = _lexicon_names(g.get("symbol.active"), ins.load_lexicon())
    out.sort(key=lambda s: s["order"])
    return {"writeup": "writeup", "version": "1", "as_of": str(g.as_of), "snapshot_id": g.snapshot_id,
            "subject_id": g.subject_id, "sections": out, "vocabulary": vocab, "skipped": skipped,
            "notes": list(g.notes)}
