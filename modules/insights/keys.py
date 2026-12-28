"""Profile keys the documents name, and validation of the rule files against them.

Module keys are read from the "Profile dimensions" section of each docs/modules/*.md. Keys of
namespaces that have no module document are listed in OPEN_KEYS with the place that names them.
"""
import fnmatch
import os
import re

from . import expr
from .engine import GROUPS, load_lexicon, load_rules

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
NAMESPACES = {"pas", "qcae", "raadsr", "soir", "anima_animus", "aacs", "borderline", "jyotish", "babylonian"}
MODULE_DOCS = ["pas.md", "qcae.md", "raads-r.md", "soi-r.md", "anima-animus.md", "aacs.md", "borderline.md",
               "jyotish.md", "babylonian.md"]

# Namespaces without a module document. Each key is named where stated.
OPEN_KEYS = {
    "journal.words": "docs/modules/intake.md 9.7 (python3 -m intake stats --journal), modules.journal",
    "journal.entries_count": "docs/modules/intake.md 9.7 (python3 -m intake stats --journal), modules.journal",
    "journal.span_days": "docs/modules/intake.md 9.7 (python3 -m intake stats --journal), modules.journal",
    "consistency.divergences": "docs/modules/consistency.md 5, modules.consistency",
    "intake.messages": "docs/audit/architecture-council/resolution.md 5.4 (Hod intake analysis), modules.intake",
    "intake.coverage": "docs/audit/architecture-council/resolution.md 5.4",
    "intake.chunks_total": "docs/audit/architecture-council/resolution.md 5.4",
    "intake.actors": "docs/audit/architecture-council/resolution.md 5.4",
    "intake.span_days": "docs/audit/architecture-council/resolution.md 5.4",
    "intake.first_day": "docs/audit/architecture-council/resolution.md 5.4",
    "intake.last_day": "docs/audit/architecture-council/resolution.md 5.4",
    # the thematic groups' readings: one document for every module that has them
    **{m + ".groups.*": "docs/modules/exams.md, The groups"
       for m in ("qcae", "raadsr", "soir", "pas", "anima_animus", "aacs", "borderline")},
}
# Inputs named here that no module produces yet; only blocked rules may require them. They move to
# OPEN_KEYS when the Hod analyser writes them (resolution.md 3.2).
FUTURE_KEYS = {
    "journal.content.*": "content analysis of the subject's writing: the Hod analyser (resolution.md 5), not built",
    "intake.content.*": "content analysis of chat intake: the Hod analyser (resolution.md 5), not built",
    "pas.indirect.*": "PAS indirect assessment (PASQ, reading speeches): no scoring specified (docs/modules/pas.md)",
}


def route_problems(rules, tree=None):
    """Every key a rule requires must have a route to Yesod (structure.audit.route_for_key)."""
    from structure.audit import route_for_key
    if tree is None:
        from descent import load_tree
        tree = load_tree()
    out = []
    for r in rules:
        for k in r.get("requires", []):
            probe = k[:-2] + ".x" if k.endswith(".*") else k
            if route_for_key(tree, probe) is None:
                out.append("%s: requires %s, which has no route to Yesod" % (r.get("id", "?"), k))
    return out


def _section(text, title="## Profile dimensions"):
    i = text.find(title)
    if i < 0:
        return ""
    j = text.find("\n## ", i + 1)
    return text[i:j if j > 0 else len(text)]


def doc_keys(repo=REPO):
    """Every key (or key pattern ending in .*) the module documents list as a profile dimension."""
    keys = set()
    for name in MODULE_DOCS:
        with open(os.path.join(repo, "docs", "modules", name), encoding="utf-8") as f:
            sec = _section(f.read())
        for para in re.split(r"\n\s*\n|\n- |\n\|", sec):
            toks = re.findall(r"`([^`]+)`", para)
            bases = []
            m = re.search(r"For each of (.*?):", para, re.S)
            if m:
                bases = re.findall(r"`([^`]+)`", m.group(1))
            prev = None
            for i, t in enumerate(toks):
                t = t.strip()
                t = re.sub(r"<[^>]+>", "*", t)
                if t in bases:
                    continue
                if "." not in t:
                    for b in bases:
                        keys.add(b + "." + t)
                    continue
                if t.startswith("."):
                    if prev is None:
                        continue
                    seg = t[1:].split(".")
                    full = ".".join(prev.split(".")[:-len(seg)] + seg)
                else:
                    full = t
                if full.split(".")[0] in NAMESPACES:
                    keys.add(full)
                # "x.1 … x.9" ranges
                if prev and "…" in para:
                    a, b = prev.rsplit(".", 1), full.rsplit(".", 1)
                    if a[0] == b[0] and a[1].isdigit() and b[1].isdigit() and para.find("`%s`" % toks[i - 1]) < para.find("…") < para.find("`%s`" % toks[i]):
                        for n in range(int(a[1]), int(b[1]) + 1):
                            keys.add("%s.%d" % (a[0], n))
                prev = full
    return keys


def key_known(key, known):
    """key (or key pattern ending in .*) is named by a known key or known pattern."""
    if key in known:
        return True
    for k in known:
        if "*" in k and fnmatch.fnmatchcase(key, k):
            return True
        if key.endswith(".*") and k.startswith(key[:-1]):
            return True
    return False


def validate(rules=None, tables=None, thresholds=None, lexicon=None, repo=REPO):
    """List of problems (empty when the rule files are consistent with the documents and the lexicon)."""
    if rules is None:
        rules, tables, thresholds = load_rules()
    lexicon = load_lexicon() if lexicon is None else lexicon
    known = doc_keys(repo) | set(OPEN_KEYS)
    future = set(FUTURE_KEYS)
    problems = []
    need = ("id", "title", "group", "modules", "requires", "when", "when_text", "strength", "says", "do",
            "symbols", "status", "basis")
    for r in rules:
        rid = r.get("id", "?")
        for f in need:
            if f not in r:
                problems.append("%s: missing field %s" % (rid, f))
        if r.get("status") not in ("sourced", "proposed"):
            problems.append("%s: status must be sourced or proposed" % rid)
        if r.get("group") not in GROUPS:
            problems.append("%s: unknown group %r" % (rid, r.get("group")))
        if not r.get("do"):
            problems.append("%s: no actions" % rid)
        for ref in re.findall(r"docs/[A-Za-z0-9_./-]+?\.md", r.get("basis", "")):
            if not os.path.exists(os.path.join(repo, ref)):
                problems.append("%s: basis cites %s, which does not exist" % (rid, ref))
        blocked = bool(r.get("blocked_until"))
        for k in r.get("requires", []):
            if key_known(k, known):
                continue
            if blocked and key_known(k, future):
                continue
            problems.append("%s: requires %s, which no module document lists" % (rid, k))
        texts = {"when": r.get("when") or "true", "strength": r.get("strength") or "0"}
        for slot in re.findall(r"\{=([^{}]+)\}", " ".join([r.get("says", "")] + list(r.get("do", [])) +
                                                       [(r.get("timing") or {}).get("says", "")])):
            texts["slot"] = texts.get("slot", "true") + " and (" + slot + ") == (" + slot + ")"
        used = set()
        for name, t in texts.items():
            try:
                node = expr.parse(t)
            except expr.ParseError as e:
                problems.append("%s: %s does not parse: %s" % (rid, name, e))
                continue
            used |= expr.keys_in(node)
            for th in expr.thresholds_in(node):
                if th not in thresholds:
                    problems.append("%s: unknown threshold T.%s" % (rid, th))
            for c in expr.calls_in(node):
                from .engine import Context
                if not hasattr(Context, "f_" + c):
                    problems.append("%s: unknown function %s()" % (rid, c))
        for s in re.findall(r"\{([^{}=][^{}]*)\}", " ".join([r.get("says", "")] + list(r.get("do", [])))):
            if not s.startswith("timing."):
                used.add(s.strip())
        req = set(r.get("requires", []))
        for k in used:
            if k not in req and not any(q.endswith(".*") and k.startswith(q[:-1]) for q in req):
                problems.append("%s: reads %s but does not list it in requires" % (rid, k))
        for sid in r.get("symbols", []):
            if sid not in lexicon:
                problems.append("%s: symbol %s is not in the lexicon" % (rid, sid))
        for sf in r.get("symbols_from", []):
            if sf.get("table") not in tables:
                problems.append("%s: symbols_from table %s missing" % (rid, sf.get("table")))
                continue
            for ids in tables[sf["table"]].values():
                for sid in ids:
                    if sid not in lexicon:
                        problems.append("%s: symbol %s (table %s) is not in the lexicon" % (rid, sid, sf["table"]))
        for tname in re.findall(r"lookup\('([^']+)'", json_dump(r)):
            if tname not in tables:
                problems.append("%s: lookup table %s missing" % (rid, tname))
        if r.get("timing") and r["timing"].get("window") not in (
                "mahadasha", "antardasha", "pratyantardasha", "sade_sati_phase", "sade_sati_cycle",
                "next_sade_sati", "dhaiya"):
            problems.append("%s: unknown timing window" % rid)
    for name, th in thresholds.items():
        for f in ("value", "meaning", "basis"):
            if f not in th:
                problems.append("threshold %s: missing %s" % (name, f))
        if th.get("value") is None and not th.get("defined_by"):
            problems.append("threshold %s: null value needs defined_by" % name)
    problems += disclosure_problems(rules, tables, thresholds)
    problems += route_problems(rules)
    return problems


def json_dump(r):
    import json
    return json.dumps(r)


# ---- what the subject reads: no scores (owner decision, docs/modules/insights.md 10.1) ----------
# Names of instruments and classifications that carry digits but are not values.
NAME_DIGITS = re.compile(r"DSM-5-TR|DSM-5|ICD-11|SCID-5-PD")
# Keys whose values are names or categories, never scores.
CATEGORICAL_KEYS = {"jyotish.mahadasha", "jyotish.antardasha", "jyotish.pratyantardasha", "intake.actors",
                    "journal.content.themes", "intake.content.pattern", "pas.indirect.pattern"}
# Functions whose output is words, names or table text (never a score).
WORD_FUNCS = {"lookup", "agree", "raads", "polarity_dir", "pas_basic", "pas_cluster", "pas_appear", "pas_dims",
              "best_exam_name", "count_words", "div_text", "freq", "names", "feed_names", "window_next", "cap",
              "and_list", "bab_sky", "bab_hidden", "bab_month", "bab_omen_lines", "soir_norm_far",
              "soir_norm_side", "soir_norm_group", "aacs_side"}
# Time: dates, spans and dasha lengths are shown exactly.
TIME_FUNCS = {"dur", "date", "minutes", "lord_years", "bab_date", "bab_eclipse"}
SLOT = re.compile(r"\{([^{}]+)\}")


def user_strings(r):
    out = [("title", r.get("title", "")), ("says", r.get("says", ""))]
    out += [("do", d) for d in r.get("do", [])]
    if r.get("timing") and r["timing"].get("says"):
        out.append(("timing", r["timing"]["says"]))
    return out


def _out_ok(node, disclosed):
    """Can this expression's value reach the subject without showing a score?"""
    k = node[0]
    if k == "lit":
        return isinstance(node[1], str) and not re.search(r"\d", NAME_DIGITS.sub("", node[1]))
    if k == "thr":
        return node[1] in disclosed
    if k == "key":
        return node[1] in CATEGORICAL_KEYS
    if k == "list":
        return all(_out_ok(n, disclosed) for n in node[1])
    if k == "call":
        name, args = node[1], node[2]
        if name == "if":
            return len(args) == 3 and _out_ok(args[1], disclosed) and _out_ok(args[2], disclosed)
        if name in ("cat", "join"):
            return all(_out_ok(a, disclosed) for a in args)
        if name == "words":
            return all(_out_ok(a, disclosed) or (a[0] == "call" and a[1] in TIME_FUNCS) for a in args)
        if name in WORD_FUNCS or name in TIME_FUNCS:
            return True
    return False


def disclosure_problems(rules, tables, thresholds):
    problems = []
    for r in rules:
        rid = r.get("id", "?")
        disclosed = set()
        for d in r.get("threshold_disclosure", []):
            t = d.get("threshold")
            if t not in thresholds or thresholds[t].get("value") is None:
                problems.append("%s: threshold_disclosure names %r, not a defined threshold" % (rid, t))
            if not d.get("why"):
                problems.append("%s: threshold_disclosure for %s gives no reason" % (rid, t))
            disclosed.add(t)
        used = set()
        for field, text in user_strings(r):
            literal = NAME_DIGITS.sub("", SLOT.sub("", text))
            if re.search(r"\d", literal):
                problems.append("%s: %s has a number in its text: %r" % (rid, field, text))
            for slot in SLOT.findall(text):
                slot = slot.strip()
                if slot.startswith("timing."):
                    continue
                if slot.startswith("="):
                    node = expr.parse(slot[1:])
                    used |= expr.thresholds_in(node) & disclosed
                    if not _out_ok(node, disclosed):
                        problems.append("%s: %s slot {%s} can show a score" % (rid, field, slot))
                elif slot not in CATEGORICAL_KEYS and ".groups." not in slot:  # a group reading is a band in words
                    problems.append("%s: %s slot {%s} shows a profile value" % (rid, field, slot))
        for t in disclosed - used:
            problems.append("%s: threshold_disclosure names %s but no user text shows it" % (rid, t))
    for name, tab in (tables or {}).items():
        for key, v in tab.items():
            for x in (v if isinstance(v, list) else [v]):
                if isinstance(x, str) and re.search(r"[A-Za-z]", x) and re.search(r"\d", NAME_DIGITS.sub("", x)):
                    problems.append("table %s[%s]: number in user text: %r" % (name, key, x))
    return problems
