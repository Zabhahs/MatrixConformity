"""Command line: python3 -m writeup <run|check> ...  (run from modules/)

  run    write the write-up for a profile snapshot (read through the Yesod gather) as Markdown,
         HTML or JSON
  check  validate the templates (words-not-numbers rule, expressions, tables, routes)
"""
import argparse
import json
import sys

from . import engine, render, source


def main(argv=None):
    ap = argparse.ArgumentParser(prog="writeup", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--profile", help="profile snapshot JSON (profile.schema.json format or a flat key object)")
    src.add_argument("--gathered", help="a gathered snapshot (python3 -m descent gather)")
    p.add_argument("--asof", help="as-of date for the gather (YYYY-MM-DD)")
    p.add_argument("--format", choices=["md", "html", "json"], default="md")
    p.add_argument("--basis", action="store_true", help="show each paragraph's id, status and basis")
    p.add_argument("-o", "--out")
    sub.add_parser("check")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        from .check import validate
        problems = validate()
        for x in problems:
            print(x)
        n = len(engine.paragraphs(engine.load_templates()[0]))
        print("%d templates, %d problems" % (n, len(problems)))
        return 1 if problems else 0
    from descent import DescentError
    try:
        if a.gathered:
            doc = engine.build(gathered=source.load_gathered(a.gathered))
        else:
            with open(a.profile, encoding="utf-8") as f:
                doc = engine.build(json.load(f), as_of=a.asof)
    except DescentError as e:
        print("writeup: %s" % e, file=sys.stderr)
        return 2
    text = {"md": lambda: render.markdown(doc, a.basis), "html": lambda: render.html_document(doc, a.basis),
            "json": lambda: json.dumps(doc, indent=1, ensure_ascii=False) + "\n"}[a.format]()
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0
