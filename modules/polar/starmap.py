"""The weekly star-map print (the spec's `starmap` shape; docs/design/polar-axes.md (e) and (h) 17), written
from the command line so that it can be run at the fixed weekly moment by a scheduler outside this module.

The explorer's "Star map print" button writes the same file from the page (tools/explorer/explorer.js,
starmap()); both follow these numbers:
  print moment   the last Monday 12:13 UTC on or before the given time
  orientation    ecliptic; the turn R has as its rows the frame's directions of PEOPLE, EASE and OPEN, so
                 their second poles go to the skybox's south (+x), up (+y) and west (+z)
  lean           |x| / the rule's sphere-view max_radius (1.541), at most 1; magnitude = lean
  hold radius    0.12 of the full lean: a star under it keeps last print's direction, when last print is given
  colour         the MF line's position, between its centre colour and its pole colours

write_week() keeps one file per week in a directory and never rewrites one: it reads the latest earlier print
there as last week's, and refuses when the week's file is already written.
"""
import datetime as dt
import glob
import json
import os
import re
from collections import OrderedDict

from . import score as S
from . import table

WEEKDAY, HOUR, MINUTE = 0, 12, 13  # Monday (Python's weekday 0), 12:13 UTC
HOLD = 0.12
# polar-axes.md (h) 17. The ecliptic, brightness = lean, the hold radius and the weekly moment were decided by delegation
# and confirmed under P-18; the turn is put to the owner (P-18t) and stands as drafted meanwhile. The page writes the
# same words (tools/explorer/explorer.js, PRINT.decided).
DECIDED = ("polar-axes.md (h) 17: orientation on the ecliptic, magnitude = lean, hold radius 0.12 and the moment Monday "
           "12:13 UTC decided by delegation on 2026-12-12 and confirmed under P-18; the turn (group 1 on the skybox's "
           "south, up and west) is put to the owner under P-18t and stands as drafted meanwhile")
TURN = (("PEOPLE", "south", [1, 0, 0]), ("EASE", "up", [0, 1, 0]), ("OPEN", "west", [0, 0, 1]))
NAME = re.compile(r"^starmap-(\d{4}-W\d{2})\.json$")


def _parse(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


def _iso(t):
    return t.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def print_moment(at_iso):
    """The last print moment (Monday 12:13 UTC) on or before at_iso."""
    t = _parse(at_iso)
    m = t.replace(hour=HOUR, minute=MINUTE, second=0, microsecond=0)
    while m.weekday() != WEEKDAY or m > t:
        m -= dt.timedelta(days=1)
    return _iso(m)


def iso_week(iso):
    y, w, _ = _parse(iso).isocalendar()
    return "%d-W%02d" % (y, w)


def _apply(R, v):
    return [sum(R[r][c] * v[c] for c in range(3)) for r in range(3)]


def rotation(data):
    ids = [t[0] for t in TURN]
    lines = ids if all(i in data.line for i in ids) else data.groups[0]["lines"]
    R = [[round(v, 9) for v in data.line_direction(i)] for i in lines]
    check = []
    for k, i in enumerate(lines):
        got = _apply(R, data.line_direction(i))
        want = TURN[k][2]
        check.append(OrderedDict([("line", i), ("pole", data.line[i]["pole_b"]), ("to", TURN[k][1]), ("skybox", want),
                                  ("R_times_u", [round(v, 6) for v in got]),
                                  ("ok", sum((g - w) ** 2 for g, w in zip(got, want)) ** 0.5 < 1e-6)]))
    det = S._det3(R)
    return R, check, round(det, 6)


def _hex_rgb(h):
    n = int((h or "#888888")[1:], 16)
    return [((n >> 16) & 255) / 255.0, ((n >> 8) & 255) / 255.0, (n & 255) / 255.0]


def _rgb_hex(c):
    # as the page: Math.round, halves up
    return "#" + "".join("%02x" % max(0, min(255, int(v * 255 + 0.5))) for v in c)


def line_colour(data, line_id, p):
    if p is None:
        return [0.33, 0.35, 0.38]
    L = data.line[line_id]
    a, b, c = _hex_rgb(L.get("colour_a") or "#1F8A8A"), _hex_rgb(L.get("colour_b") or "#D99A1E"), \
        _hex_rgb(L.get("colour_centre") or "#A0A0A0")
    t = min(1.0, max(0.0, -p if p < 0 else p))
    end = a if p < 0 else b
    return [c[k] + (end[k] - c[k]) * t for k in range(3)]


def _r(v, n):
    return None if v is None else round(v, n)


def build(people, at, previous=None, data=None, generated=False, made_at=None):
    """people: [{"star_id", "rows"}], each person's visible answers from finished sessions. at: ISO time; the
    print is for the last print moment on or before it. previous: last week's print (a dict) or None."""
    data = data or S.load()
    moment = print_moment(at)
    pid = iso_week(moment)
    if previous is not None and not previous.get("print_id", "") < pid:
        raise ValueError("last week's print must be of an earlier week than %s; the print given is %s"
                         % (pid, previous.get("print_id")))
    max_r = (data.rule.get("sphere_view") or {}).get("max_radius") or 1.541
    colour_line = "MF" if "MF" in data.line else next(iter(data.line))
    R, check, det = rotation(data)
    prev = {s["star_id"]: s for s in (previous or {}).get("stars", [])}
    stars = []
    for p in people:
        sc = S.score(p["rows"], data, as_of=moment, behind=False)
        sp = sc["sphere"]
        if not sp["x"] or sp["lines_placed"] < 3:
            continue
        r = sum(v * v for v in sp["x"]) ** 0.5
        lean = min(1.0, r / max_r)
        ps = prev.get(p["star_id"])
        held = bool(ps and lean < HOLD)
        if held:
            d = ps["dir"]
        else:
            d = [round(v, 5) for v in (_apply(R, [v / r for v in sp["x"]]) if r > 0 else [0, 0, 0])]
        conf = [sc["lines"][i]["confidence"] for i in data.line if sc["lines"][i]["placed"]]
        stars.append(OrderedDict([
            ("star_id", p["star_id"]), ("dir", d), ("lean", round(lean, 4)), ("magnitude", round(lean, 4)),
            ("colour", _rgb_hex(line_colour(data, colour_line, sc["lines"][colour_line]["position"]))),
            ("confidence", _r(sum(conf) / len(conf), 4) if conf else None), ("fit", sp["fit"]),
            ("lines_placed", sp["lines_placed"]), ("held", held),
            ("built_without", sorted({m for r in (p.get("gathered") or {}).values() if r["placed"] for m in r.get("missing_sphere") or ()})),
            ("first_print", (ps.get("first_print") or previous["print_id"]) if ps else pid)]))
    return OrderedDict([
        ("print_id", pid), ("as_of", moment), ("made_at", made_at or table.now_iso()),
        ("key_version", data.versions["key"]), ("frame_version", data.versions["frame"]),
        ("rule_version", data.versions["rule"]), ("lines_version", data.versions["lines"]),
        ("views_version", data.versions["views"]), ("orientation", "ecliptic"), ("rotation_R", R),
        ("rotation_rule", "R's rows are the frame's directions of " + ", ".join(c["line"] for c in check)
         + ", so their second poles go to the skybox's "
         + ", ".join("%s (%s)" % (c["to"], ", ".join(str(v) for v in c["skybox"])) for c in check)
         + "; skybox frame east -z, up +y, south +x"),
        ("rotation_check", OrderedDict([("determinant", det), ("poles", check)])),
        ("orientation_decided", DECIDED), ("magnitude_rule", "lean = |x| / %s; magnitude = lean" % max_r),
        ("hold_radius", HOLD), ("colour_line", colour_line), ("generated", bool(generated)),
        ("previous_print", previous["print_id"] if previous else None), ("stars", stars)])


# ---- where the people come from -------------------------------------------------------------------------
def people_from_table(doc, at=None):
    """An explorer export (python3 -m polar table): each person's answers as written there, and the gathered positions of the
    take in force at `at` (a real person's; the print names the spheres they were built without)."""
    at = at or doc["export"]["as_of"]
    def gathered(p):
        took = [t["gathered"] for t in p["takes"] if t.get("gathered") and t["as_of"] <= at]
        return took[-1] if took else None
    return [{"star_id": p["star_id"], "rows": p["answers"], "gathered": gathered(p)} for p in doc["people"]], \
        bool(doc["export"].get("generated"))


def people_from_records(records, at, salt=table.DEFAULT_SALT):
    """People records (table.from_runner_db, from_export_files, synth.population): the visible answers of the
    sessions finished by the time `at`, and a real person's gathered positions at the print moment."""
    out = []
    for p in records:
        rows = [a for s in p["sessions"] if table.finished(s, at) for a in s["answers"]]
        out.append({"star_id": table.star_id(p["person_id"], salt), "rows": rows,
                    "gathered": table.gathered_lines(S.load(), p["snapshot"], print_moment(at)) if p.get("snapshot") else None})
    return out


# ---- one file per week -----------------------------------------------------------------------------------
def prints_in(directory):
    """{print_id: path} of the prints kept in a directory."""
    out = {}
    for path in glob.glob(os.path.join(directory, "starmap-*.json")):
        m = NAME.match(os.path.basename(path))
        if m:
            out[m.group(1)] = path
    return out


def previous_in(directory, pid):
    """Last week's print: the latest one kept in the directory before print pid, or None."""
    earlier = sorted(k for k in prints_in(directory) if k < pid)
    if not earlier:
        return None
    with open(prints_in(directory)[earlier[-1]], encoding="utf-8") as f:
        return json.load(f)


def write_week(directory, people, at, data=None, generated=False, made_at=None):
    """Write starmap-<week>.json into the directory, holding near-centre stars at the latest earlier print
    there. -> (path, doc). Raises FileExistsError when that week's print is already kept."""
    pid = iso_week(print_moment(at))
    path = os.path.join(directory, "starmap-%s.json" % pid)
    if os.path.exists(path):
        raise FileExistsError("%s is already written; a week's print is never rewritten" % path)
    doc = build(people, at, previous_in(directory, pid), data, generated, made_at)
    os.makedirs(directory, exist_ok=True)
    with open(path, "x", encoding="utf-8") as f:
        f.write(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    return path, doc
