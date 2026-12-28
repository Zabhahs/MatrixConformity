"""Differences between two recorded outputs, and the allowed differences that may be set aside.

A path is a list of segments (dict keys, list indices as strings), written joined by "/". In a rule,
`*` matches one segment (and may be part of one, as in `qcae.*`), `**` matches any number of segments.
Each `*` and `**` is captured, in order, as {0}, {1}, ... for a `moved` rule's `to`.

Rule kinds (allowed.json):
  ignore   any difference at or under a matching path
  removed  a matching path the old build has and the working tree lacks. `paths` name what may go, each at
           or under it. `whole` (optional) names objects that may go as one only when every leaf they held is
           at or under a path some `removed` rule of the output names (its own or another's); an object that
           held anything else is a difference
  added    a matching path the working tree has and the old build lacks
  moved    the old value at `from` is the working tree's value at `to` (and absent at `from`)
  changed  at a matching path, the old value is exactly `old` and the working tree's is exactly `new`
  changed_each  `values` is {concrete path: [old, new]}: at a listed path (no globs), the old value is exactly
           the first and the working tree's exactly the second
  text     a regex substitution applied to both texts of a text output before they are compared
"""
import difflib
import fnmatch
import json
import re

MISSING = object()


def walk_diff(a, b, path=()):
    """-> [(path tuple, old, new)], old or new MISSING where absent."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b), key=str):
            out += walk_diff(a.get(k, MISSING), b.get(k, MISSING), path + (str(k),))
        return out
    if isinstance(a, list) and isinstance(b, list):
        out = []
        for i in range(max(len(a), len(b))):
            out += walk_diff(a[i] if i < len(a) else MISSING, b[i] if i < len(b) else MISSING, path + (str(i),))
        return out
    if a is MISSING and b is MISSING:
        return []
    if type(a) is not type(b) or a != b:
        return [(path, a, b)]
    return []


def match(pattern, path):
    """-> list of captures if the glob `pattern` ("a/*/b/**") matches the path tuple, else None."""
    pat = [p for p in pattern.split("/") if p != ""]

    def rec(i, j):
        if i == len(pat):
            return [] if j == len(path) else None
        if pat[i] == "**":
            for k in range(j, len(path) + 1):
                rest = rec(i + 1, k)
                if rest is not None:
                    return ["/".join(path[j:k])] + rest
            return None
        if j < len(path) and fnmatch.fnmatchcase(path[j], pat[i]):
            rest = rec(i + 1, j + 1)
            if rest is not None:
                return ([path[j]] if any(ch in pat[i] for ch in "*?[") else []) + rest
        return None

    return rec(0, 0)


def under(pattern, path):
    """Whether the path is at or under a path the pattern matches."""
    return any(match(pattern, path[:n]) is not None for n in range(len(path) + 1))


def get(obj, path):
    for seg in path:
        if isinstance(obj, dict):
            if seg not in obj:
                return MISSING
            obj = obj[seg]
        elif isinstance(obj, list):
            try:
                obj = obj[int(seg)]
            except (ValueError, IndexError):
                return MISSING
        else:
            return MISSING
    return obj


def rules_for(rules, check, output_id):
    return [r for r in rules if check in r.get("checks", [check]) and fnmatch.fnmatchcase(output_id, r.get("outputs", "*"))]


def apply_text_rules(text, rules):
    for r in rules:
        if r["kind"] == "text":
            text = re.sub(r["pattern"], r.get("replace", ""), text)
    return text


def filter_diffs(diffs, old, new, rules):
    """-> (differences left, [(rule name, path)] set aside)."""
    left, allowed, consumed = [], [], set()
    for path, a, b in diffs:
        why = None
        for r in rules:
            k = r["kind"]
            if k == "ignore" and any(under(p, path) for p in r["paths"]):
                why = r
            elif k == "removed" and b is MISSING and any(under(p, path) for p in r["paths"]):
                why = r
            elif k == "removed" and b is MISSING and any(match(p, path) is not None for p in r.get("whole", [])) \
                    and a is not MISSING and all(any(under(q, leaf) for x in rules if x["kind"] == "removed" for q in x["paths"])
                                          for leaf, _ in leaves(a, path)):
                why = r
            elif k == "added" and a is MISSING and any(under(p, path) for p in r["paths"]):
                why = r
            elif k == "changed" and a == r["old"] and b == r["new"] and any(match(p, path) is not None for p in r["paths"]):
                why = r
            elif k == "changed_each" and r["values"].get("/".join(path)) == [a, b]:
                why = r
            elif k == "moved" and b is MISSING:
                for n in range(len(path), 0, -1):
                    cap = match(r["from"], path[:n])
                    if cap is not None:
                        to = tuple(seg for seg in r["to"].format(*cap).split("/") if seg) + path[n:]
                        if get(new, to) == get(old, path[:n] + path[n:]) and get(new, to) is not MISSING:
                            why = r
                            consumed.add(to)
                        break
            if why:
                break
        if why:
            allowed.append((why["name"], "/".join(path)))
        else:
            left.append((path, a, b))
    if consumed:  # what a `moved` rule found at its new place is not also new there
        kept = []
        for path, a, b in left:
            if a is not MISSING:
                kept.append((path, a, b))
                continue
            for leaf, v in leaves(b, path):
                if not any(leaf[:len(t)] == t for t in consumed):
                    kept.append((leaf, MISSING, v))
        left = kept
    return left, allowed


def leaves(v, path):
    if isinstance(v, dict) and v:
        return [x for k in sorted(v, key=str) for x in leaves(v[k], path + (str(k),))]
    if isinstance(v, list) and v:
        return [x for i, e in enumerate(v) for x in leaves(e, path + (str(i),))]
    return [(path, v)]


def show(v, n=160):
    if v is MISSING:
        return "(absent)"
    s = json.dumps(v, ensure_ascii=False, sort_keys=True, default=str)
    return s if len(s) <= n else s[:n] + "...(%d chars)" % len(s)


def as_json(text):
    """A recorded wire text ("<status>\\n<body>") or a JSON text -> an object, or MISSING."""
    head, _, body = text.partition("\n")
    if head.isdigit() and body:
        try:
            return {"status": int(head), "body": json.loads(body)}
        except ValueError:
            return MISSING
    try:
        return json.loads(text)
    except ValueError:
        return MISSING


def compare_output(old, new, rules):
    """old, new: recorded outputs {"kind", "value"} (either may be None: not produced).
    -> (list of difference lines, list of allowed (rule, path))."""
    if old is None or new is None:
        return ["produced by %s only" % ("the old build" if new is None else "the working tree")], []
    if old["kind"] == "text" and new["kind"] == "text":
        a, b = apply_text_rules(old["value"], rules), apply_text_rules(new["value"], rules)
        if a == b:
            return [], []
        ja, jb = as_json(a), as_json(b)
        if ja is not MISSING and jb is not MISSING:
            diffs = walk_diff(ja, jb)
            left, allowed = filter_diffs(diffs, ja, jb, rules)
            if not diffs:
                return ["same content, different bytes (key order or number format)"], []
            return ["%s: old %s, new %s" % ("/".join(p) or "(root)", show(x), show(y)) for p, x, y in left], allowed
        lines = list(difflib.unified_diff(a.splitlines(), b.splitlines(), "old", "new", n=1, lineterm=""))
        return lines[:40] + (["... %d more diff lines" % (len(lines) - 40)] if len(lines) > 40 else []), []
    ja = old["value"] if old["kind"] == "json" else as_json(old["value"])
    jb = new["value"] if new["kind"] == "json" else as_json(new["value"])
    diffs = walk_diff(ja, jb)
    left, allowed = filter_diffs(diffs, ja, jb, rules)
    return ["%s: old %s, new %s" % ("/".join(p) or "(root)", show(x), show(y)) for p, x, y in left], allowed
