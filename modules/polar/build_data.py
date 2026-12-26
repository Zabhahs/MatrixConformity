"""Write modules/polar/data/*.json from the builders' spec and the item-to-line key.

Sources (read only):
  docs/design/polar-spec.json            axes, frame, scoring
  docs/design/polar-scripts/fmap.json    "exam|item" -> [line, pull]
  docs/design/polar-scripts/fleft.json   "exam|item" -> reason left out
  modules/exams/defs/*.json              the 465 item definitions
  modules/exams/defs/pasq.json           the PAS item key (dimension and poles per PASQ item)
  modules/instruments/pasq_key.json      PASF's probed key, used only to cross-check the weights

Run from the repository root or anywhere:  python3 modules/polar/build_data.py
It writes lines.json, key.json, rule.json, frame.json and views.json, then runs check() on them
and prints the counts per line. check() is also what the tests call.
"""
import glob
import json
import os
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(HERE, "data")
SPEC = os.path.join(ROOT, "docs", "design", "polar-spec.json")
FMAP = os.path.join(ROOT, "docs", "design", "polar-scripts", "fmap.json")
FLEFT = os.path.join(ROOT, "docs", "design", "polar-scripts", "fleft.json")
DEFS = os.path.join(ROOT, "modules", "exams", "defs")
PASQ_INSTRUMENT_KEY = os.path.join(ROOT, "modules", "instruments", "pasq_key.json")

VERSIONS = {"lines": "lines-3", "key": "key-2", "rule": "rule-1", "frame": "frame-1", "views": "views-1"}


def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=OrderedDict)


def _write(name, obj):
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def definitions():
    """[(exam, item_id)] in file order, for every item of every exam definition."""
    out = []
    for path in sorted(glob.glob(os.path.join(DEFS, "*.json"))):
        d = _read(path)
        for it in d["items"]:
            out.append((d["id"], str(it["id"])))
    return out


MADE_AT_NOTE = (
    "Where on the tree each position is made (resolutions T1 and X4). made_at 'Yesod gather': the 15 cross-sphere "
    "lines are pooled at the Yesod gather at every descent and never stored; namespace 'polar', route Tav. made_at "
    "'read time': the 6 one-sphere lines are worked out where read by their home module (namespace), leaving on "
    "the channel named, and never stored. The home modules work out their lines (X4) and their share of each of the "
    "15 (T1) by calling modules/polar/home.py (group 7). The pooling step at the gather is modules/descent/pool.py "
    "(group 8). A real person's positions are read from their own gather (T7); a generated person's are worked out "
    "from the answers by modules/polar/score.py.")


def made_at_label(spec_made_at):
    """The spec's made_at in words -> the short label the export and the page carry."""
    if spec_made_at.startswith("Yesod (pooled at the gather"):
        return "Yesod gather"
    if spec_made_at.startswith("worked out where read"):
        return "read time"
    raise ValueError("made_at not known: %r" % spec_made_at)


def build_lines(spec):
    groups = [OrderedDict([("id", t["id"]), ("name", t["name"]), ("lines", list(t["lines"]))])
              for t in spec["frame"]["triads"]]
    lines = []
    for a in spec["axes"]:
        lines.append(OrderedDict([
            ("id", a["id"]), ("pole_a", a["pole_a"]), ("pole_b", a["pole_b"]), ("meaning", a["meaning"]),
            ("group", a["triad"]), ("group_name", a["triad_name"]),
            ("one_sided", not a["both_poles_evidenced"]), ("evidence_note", a["evidence_note"]),
            ("scoring_kind", a["scoring_kind"]), ("direction", list(a["direction"])),
            ("colour_a", a["colour_a"]), ("colour_b", a["colour_b"]), ("colour_centre", a["colour_centre"]),
            # where the design makes the position (polar-axes.md section g; resolutions T1 and X4): "Yesod gather" for
            # a cross-sphere line (pooled at the gather, not stored), "read time" for a line drawn from one sphere's
            # answers only (worked out where read by its home module, not stored)
            ("made_at", made_at_label(a["made_at"])),
            ("namespace", a["namespace"]), ("channel", a["channel"]),
            ("spheres", list(a["spheres"])),
        ]))
    return OrderedDict([("version", VERSIONS["lines"]),
                        ("frame_version", spec["frame"]["version"]),
                        ("made_at_note", MADE_AT_NOTE),
                        ("lines", lines), ("groups", groups),
                        ("default_group", spec["frame"]["default_triad"])])


def build_key(spec):
    fmap, fleft = _read(FMAP), _read(FLEFT)
    kind_of = {a["id"]: ("location" if a["scoring_kind"] == "ideal_point" else "signed") for a in spec["axes"]}
    items = []
    for exam, iid in definitions():
        k = "%s|%s" % (exam, iid)
        if k in fmap:
            line, pull = fmap[k]
            items.append(OrderedDict([("exam", exam), ("item", iid), ("line", line), ("kind", kind_of[line]),
                                      ("pull", pull), ("left_out", None)]))
        else:
            items.append(OrderedDict([("exam", exam), ("item", iid), ("line", None), ("kind", None),
                                      ("pull", None), ("left_out", fleft.get(k))]))
    return OrderedDict([("version", VERSIONS["key"]), ("rule_version", VERSIONS["rule"]),
                        ("pull_means", "kind \"signed\": pull = +1 if agreeing (a statement), option (a) (a forced "
                         "choice) or the high end (a scale with both ends named) pulls toward pole_b, -1 if toward "
                         "pole_a; the same d as fmap.json and the spec's keying_note. kind \"location\" (DRAW, FACE): "
                         "pull is the item's place on the line (-1, -1/3, +1/3, +1), read by endorsement. Each item "
                         "is on at most one of the 21 lines; left_out gives the reason for an item on none."),
                        ("items", items)])


def build_rule(spec):
    out = OrderedDict([("version", VERSIONS["rule"])])
    out.update(spec["scoring"])
    return out


def build_frame(spec):
    out = OrderedDict(spec["frame"])
    assert out["version"] == VERSIONS["frame"]
    return out


PAS_DIMS = [
    # id, dimension code in the PAS key, pole_a (option a), pole_b, meaning (docs/modules/pas.md, Structure)
    ("E-I", "EI", "Externalizer", "Internalizer",
     'Perceptual, environment-dependent, doing ("out there") versus ideational, self-sufficient, thinking ("in here").'),
    ("R-F", "RF", "Rigid", "Flexible",
     "Narrow, focused, insulated reactivity versus wide, sensitive, easily distracted reactivity."),
    ("A-U", "AU", "Acceptable", "Unacceptable",
     "Inherent role-playing adaptability: socially versatile versus limited to a few roles."),
]
PAS_FIRST = {"EI": "E", "RF": "R", "AU": "A"}


def build_views():
    d = _read(os.path.join(DEFS, "pasq.json"))
    inst = {str(it["item"]): it for it in _read(PASQ_INSTRUMENT_KEY)["primitive"]["items"]}
    code_to_id = {code: vid for vid, code, *_ in PAS_DIMS}
    key = []
    for it in d["items"]:
        dim = it.get("dimension")
        if dim not in code_to_id:
            continue  # HL (self-rated intelligence): weight 0 in PASF's scorer, no polar dimension
        poles = it["keying"]["poles"]
        assert poles["a"] == PAS_FIRST[dim], (it["id"], poles)
        i = inst[str(it["id"])]
        assert i["dimension"] == dim and i["poles"] == poles and i["weight"] == 2, it["id"]
        # option (a) is the first pole (E, R, A) = pole_a, so (a) pulls toward pole_a: pull -1
        key.append(OrderedDict([("exam", "pasq"), ("item", str(it["id"])), ("line", code_to_id[dim]), ("pull", -1)]))
    axes = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    lines = [OrderedDict([("id", vid), ("pole_a", a), ("pole_b", b), ("meaning", m), ("direction", axes[n])])
             for n, (vid, code, a, b, m) in enumerate(PAS_DIMS)]
    fmap = _read(FMAP)
    also = sum(1 for k in key if "pasq|%s" % k["item"] in fmap)
    note = (
        "The PAS's own three polar dimensions, as the instrument names them (docs/modules/pas.md), offered as one extra "
        "right-angled group view: E-I on x, R-F on y, A-U on z. Each position is the signed mean, from -1 to +1, of the "
        "person's answers to the 20 PASQ Primitive items the PAS key puts on that dimension (modules/exams/defs/pasq.json, "
        "probed against PASF's scorer in modules/instruments/pasq_key.json: every item weighs the same, option (a) is "
        "always the first pole). Option (a) pulls toward pole_a (E, R, A) and option (b) toward pole_b (I, F, U): "
        "P = sum(pull * y) / n with y = +1 for (a), -1 for (b). Answers in, positions out: no stored PAS score is read. "
        "Placed when at least 10 of the 20 items are answered. 0 is 10 of 20 first-pole answers; PASF's own dividing "
        "line (8 of 20 first-pole answers, strength 0) sits at +0.2. The 10 H/L items (weight 0 in PASF's scorer) and "
        "the PASQB Basic variants (which give compensation, not a place on the dimension) are not used. "
        "This view is not part of the 21-line frame and takes no part in the sphere view. It is the only place where a "
        "question counts on a second line: %d of these 60 PASQ items also count on one of the 21 lines by their wording. "
        "The owner delegated the choice of lines on 2026-12-12." % also)
    view = OrderedDict([("id", "PAS"), ("name", "The PAS's own axes (E-I, R-F, A-U)"), ("note", note),
                        ("outside_frame", True), ("lines", lines), ("key", key)])
    return OrderedDict([("version", VERSIONS["views"]), ("views", [view])])


def check(data_dir=DATA):
    """Mechanical checks on the written files. Returns the counts per line; raises AssertionError."""
    L = _read(os.path.join(data_dir, "lines.json"))
    K = _read(os.path.join(data_dir, "key.json"))
    V = _read(os.path.join(data_dir, "views.json"))
    _read(os.path.join(data_dir, "rule.json")), _read(os.path.join(data_dir, "frame.json"))
    ids = [l["id"] for l in L["lines"]]
    assert len(ids) == 21 and len(set(ids)) == 21, ids
    by = {l["id"]: l for l in L["lines"]}
    # unit vectors, groups at right angles, tight frame
    for l in L["lines"]:
        u = l["direction"]
        assert abs(sum(x * x for x in u) - 1) < 1e-5, l["id"]
    assert len(L["groups"]) == 7
    assert sorted(i for g in L["groups"] for i in g["lines"]) == sorted(ids)
    assert L["default_group"] in {g["id"] for g in L["groups"]}
    for g in L["groups"]:
        assert len(g["lines"]) == 3
        for a in range(3):
            for b in range(a + 1, 3):
                ua, ub = by[g["lines"][a]]["direction"], by[g["lines"][b]]["direction"]
                assert abs(sum(x * y for x, y in zip(ua, ub))) < 1e-5, (g["id"], a, b)
        for i in g["lines"]:
            assert by[i]["group"] == g["id"]
    for r in range(3):
        for c in range(3):
            s = sum(by[i]["direction"][r] * by[i]["direction"][c] for i in ids)
            assert abs(s - (7.0 if r == c else 0.0)) < 1e-4, (r, c, s)
    # the key: one record per definition, at most one line each, every line exists
    defs = definitions()
    assert len(defs) == 465 and len(set(defs)) == 465
    recs = K["items"]
    assert len(recs) == 465
    keys = [(r["exam"], r["item"]) for r in recs]
    assert len(set(keys)) == 465 and set(keys) == set(defs)
    counts = Counter()
    for r in recs:
        if r["line"] is None:
            assert r["kind"] is None and r["pull"] is None and r["left_out"], r
        else:
            assert r["line"] in by and r["left_out"] is None, r
            want = "location" if by[r["line"]]["scoring_kind"] == "ideal_point" else "signed"
            assert r["kind"] == want, r
            assert isinstance(r["pull"], (int, float)) and -1 <= r["pull"] <= 1 and r["pull"] != 0, r
            if r["kind"] == "signed":
                assert r["pull"] in (-1, 1), r
            counts[r["line"]] += 1
    # the PAS view: every keyed item exists in the exam definition
    pasq = {str(it["id"]): it for it in _read(os.path.join(DEFS, "pasq.json"))["items"]}
    for v in V["views"]:
        vids = {l["id"] for l in v["lines"]}
        assert not vids & set(ids), "view line ids must not collide with the 21 lines"
        for a in range(3):
            for b in range(a + 1, 3):
                assert abs(sum(x * y for x, y in zip(v["lines"][a]["direction"], v["lines"][b]["direction"]))) < 1e-9
        per = Counter()
        for k in v["key"]:
            assert k["exam"] == "pasq" and k["item"] in pasq, k
            assert k["line"] in vids and k["pull"] in (-1, 1), k
            per[k["line"]] += 1
        assert len({k["item"] for k in v["key"]}) == len(v["key"])
        assert all(n == 20 for n in per.values()) and len(per) == 3, per
    return OrderedDict((i, counts[i]) for i in ids)


def main():
    spec = _read(SPEC)
    for k in ("key", "rule", "frame", "lines", "views"):
        assert spec["versions"].get(k, VERSIONS[k]) == VERSIONS[k], (k, spec["versions"])
    _write("lines.json", build_lines(spec))
    _write("key.json", build_key(spec))
    _write("rule.json", build_rule(spec))
    _write("frame.json", build_frame(spec))
    _write("views.json", build_views())
    counts = check()
    want = {a["id"]: a["definitions"] for a in spec["axes"]}
    assert dict(counts) == want, (dict(counts), want)
    total = sum(counts.values())
    assert total == spec["counts"]["placed"] and 465 - total == spec["counts"]["left_out"]
    print("465 records; %d on a line, %d left out" % (total, 465 - total))
    print(", ".join("%s %d" % kv for kv in counts.items()))


if __name__ == "__main__":
    main()
