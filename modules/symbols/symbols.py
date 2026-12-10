#!/usr/bin/env python3
"""Symbol lexicon: load, validate, look up and render the alchemical dictionary.

    python3 symbols.py validate
    python3 symbols.py show nigredo
    python3 symbols.py bound jyotish.sade_sati_phase
    python3 symbols.py render ../../docs/symbols/dictionary.md
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRADITIONS = ["alchemy.classical", "alchemy.jungian", "rosicrucian.chymical_wedding", "dante.commedia",
              "descartes.aczel_2005", "media.fmab", "media.castlevania"]
TITLES = {"alchemy.classical": "Classical alchemy", "alchemy.jungian": "Jungian alchemy",
          "rosicrucian.chymical_wedding": "The Chymical Wedding of Christian Rosenkreutz (1616)",
          "dante.commedia": "Dante, Commedia", "descartes.aczel_2005": "Aczel, Descartes' Secret Notebook (2005)",
          "media.fmab": "Fullmetal Alchemist: Brotherhood", "media.castlevania": "Castlevania (Netflix)"}
KINDS = {"stage", "operation", "substance", "figure", "principle", "place", "number", "colour", "event", "emblem", "vessel", "body"}
ACCESS = {"full text", "quotation", "search result", "recall"}
RELS = {"precedes", "follows", "equivalent_to", "contains", "part_of", "opposes", "transforms_into", "instance_of", "echoes"}
CHANNELS = {"colour", "colour_name", "texture", "rhythm", "sound", "clarity"}


def load():
    entries = []
    for f in sorted(glob.glob(os.path.join(HERE, "lexicon", "*.json"))):
        for e in json.load(open(f, encoding="utf-8")):
            e["_file"] = os.path.basename(f)
            entries.append(e)
    return entries


def validate(entries):
    err, ids = [], {}
    for e in entries:
        i = e.get("id", "?"); w = f"{e['_file']}:{i}"
        if not re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)*", str(i)): err.append(f"{w}: bad id")
        if i in ids: err.append(f"{w}: duplicate id (also in {ids[i]})")
        ids[i] = e["_file"]
        for k in ("name", "definition"):
            if not e.get(k): err.append(f"{w}: {k} missing")
        if e.get("tradition") not in TRADITIONS: err.append(f"{w}: tradition {e.get('tradition')!r}")
        if e.get("kind") not in KINDS: err.append(f"{w}: kind {e.get('kind')!r}")
        if not e.get("sources"): err.append(f"{w}: no sources")
        for s in e.get("sources", []):
            if not s.get("work"): err.append(f"{w}: source without work")
            if s.get("access") not in ACCESS: err.append(f"{w}: source access {s.get('access')!r}")
        v = e.get("values", {})
        for k in v:
            if k not in CHANNELS: err.append(f"{w}: unknown channel {k!r}")
        if "colour" in v and not re.fullmatch(r"#[0-9a-fA-F]{6}", v["colour"]): err.append(f"{w}: colour must be #rrggbb")
        for b in e.get("bindings", []):
            if not b.get("dimension") or b.get("status") not in ("sourced", "proposed") or not b.get("basis"):
                err.append(f"{w}: binding needs dimension, status (sourced|proposed) and basis")
    for e in entries:
        for r in e.get("relations", []):
            if r.get("type") not in RELS: err.append(f"{e['_file']}:{e.get('id')}: relation type {r.get('type')!r}")
            if r.get("target") not in ids: err.append(f"{e['_file']}:{e.get('id')}: relation target {r.get('target')!r} not in lexicon")
    return err


def render(entries, out):
    by = {e["id"]: e for e in entries}
    L = ["# Alchemical dictionary", "", f"{len(entries)} symbols. Generated from `modules/symbols/lexicon/` by `modules/symbols/symbols.py render`; edit the lexicon, not this file.", ""]
    for t in TRADITIONS:
        es = sorted((e for e in entries if e["tradition"] == t), key=lambda e: e["name"].lower())
        if not es: continue
        L += [f"## {TITLES[t]}", ""]
        for e in es:
            L += [f"### {e['name']}", "", f"`{e['id']}` · {e['kind']}" + (" · also: " + ", ".join(e["aliases"]) if e.get("aliases") else ""), "", e["definition"], ""]
            v = e.get("values", {})
            if v: L += ["Values: " + "; ".join(f"{k.replace('_', ' ')} {v[k]}" for k in ("colour_name", "colour", "texture", "rhythm", "sound", "clarity") if k in v) + ".", ""]
            for r in e.get("relations", []):
                L.append(f"- {r['type'].replace('_', ' ')} [{by[r['target']]['name']}](#{re.sub(r'[^a-z0-9 -]', '', by[r['target']]['name'].lower()).replace(' ', '-')})" + (f": {r['note']}" if r.get("note") else ""))
            if e.get("relations"): L.append("")
            for b in e.get("bindings", []):
                L.append(f"- Binding ({b['status']}): `{b['dimension']}`" + (f" = {b['condition']}" if b.get("condition") else "") + f". {b['basis']}")
            if e.get("bindings"): L.append("")
            L += ["Sources: " + "; ".join(s["work"] + (f", {s['locator']}" if s.get("locator") else "") + f" ({s['access']})" for s in e["sources"]) + ".", ""]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w", encoding="utf-8").write("\n".join(L))


def main(a):
    es = load()
    if not a or a[0] == "validate":
        err = validate(es); print("\n".join(err) if err else f"OK: {len(es)} symbols"); return 1 if err else 0
    if a[0] == "show":
        for e in es:
            if e["id"] == a[1] or a[1].lower() in [x.lower() for x in [e["name"]] + e.get("aliases", [])]:
                print(json.dumps({k: v for k, v in e.items() if k != "_file"}, indent=1, ensure_ascii=False))
        return 0
    if a[0] == "bound":
        for e in es:
            for b in e.get("bindings", []):
                if b["dimension"].startswith(a[1]): print(f"{b['dimension']}\t{b.get('condition', '')}\t{e['id']}\t{b['status']}")
        return 0
    if a[0] == "render":
        err = validate(es)
        if err: print("\n".join(err)); return 1
        render(es, a[1]); print(f"wrote {a[1]}: {len(es)} symbols"); return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
