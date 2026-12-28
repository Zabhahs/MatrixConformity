"""The spheres of the Tree of Life view: the modules at each station, each station's state and stage, and
whether Da'at is shown. One place for scene.tree (visualizer/resolver) and GET /api/me/tree (server/examrunner/
tree.py), so both give the same states. The data is spheres.json beside this file, and tree.json."""
import json
import os

from consistency.registry import exam_module

HERE = os.path.dirname(os.path.abspath(__file__))
_TABLE = {}


def table():
    if not _TABLE:
        with open(os.path.join(HERE, "spheres.json"), encoding="utf-8") as f:
            _TABLE.update(json.load(f))
    return _TABLE


def station_modules(tree):
    """{station id: the modules that keep a vessel there}, in tree.json's order with Da'at after Binah."""
    t, r = table(), tree["ruling"]
    ids = [s["id"] for s in tree["sefirot"]]
    ids.insert(ids.index("binah") + 1, "daat")
    skip = set(t["not_stored"]) | set(r.get("pooled_namespaces", {}))
    return {sid: [] if sid == t["gathers_all"] else
            [ns for ns, st in r["namespace_stations"].items() if st == sid and ns not in skip] for sid in ids}


def cross_compared(blocks):
    """Whether two instruments have been compared: Da'at is hidden until then."""
    values = (blocks.get("consistency") or {}).get("values") or {}
    for key in ("consistency.comparisons", "consistency.divergences"):
        for c in values.get(key) or []:
            # an item is {exam, item, ...} from a check, or "exam.item" in a hand-written profile
            exams = [i["exam"] if isinstance(i, dict) else str(i).split(".", 1)[0] for i in c.get("items") or []]
            if len({exam_module(e) for e in exams}) >= 2:
                return True
    return False


def _stage_name(clarity_map, value):
    return [s["name"] for s in clarity_map["tables"]["emergence_stages"] if value >= s["from_total"]][-1]


def spheres(tree, clarity_map, blocks, clarity):
    """-> [{id, modules, held, state, stage}] for the stations shown.

    blocks: the as-of view's {module: {"values", "history", ...}} (descent.gather.as_of_view).
    clarity: Da'at's figures by the name after "clarity." ({"qcae": 0.8, "daat": 0.7, "total": 0.6}).
    stage is the emergence stage's name for the station's clarity, None when nothing there is measured."""
    t = table()
    held_all = {m: 1 + len(b.get("history") or []) for m, b in blocks.items() if b.get("values")}
    by_station = station_modules(tree)
    out = []
    for sid, modules in by_station.items():
        if sid == "daat" and not cross_compared(blocks):
            continue
        if sid == t["gathers_all"]:
            counted = [m for ms in by_station.values() for m in ms]
        else:
            counted = modules
        held = [m for m in counted if m in held_all]
        figure = t["station_clarity"].get(sid)
        figures = [clarity.get(figure)] if figure else [clarity.get(m) for m in held]
        figures = [x for x in figures if x is not None]
        level = sum(figures) / len(figures) if held and figures else None
        have = {"held": len(held), "share": len(held) / len(counted) if counted else 0,
                "clarity": (1.0 if level is None else level) if held else 0,
                "takes": min((held_all[m] for m in held), default=0)}
        state = "dark"
        for row in t["states"]:
            if all(have[k] >= v for k, v in row["needs"].items()):
                state = row["state"]
        out.append({"id": sid, "modules": modules, "counted": counted, "held": held, "state": state,
                    "stage": None if level is None else _stage_name(clarity_map, level)})
    return out


def scene_tree(tree, clarity_map, blocks, clarity):
    """scene.tree without the figure: the sphere positions and states, and the paths."""
    pos = table()["positions"]
    return {"frame": table()["frame"],
            "spheres": [{"id": s["id"], "position": pos[s["id"]], "state": s["state"]}
                        for s in spheres(tree, clarity_map, blocks, clarity)],
            "paths": [{"joins": list(p["joins"])} for p in tree["paths"]]}
