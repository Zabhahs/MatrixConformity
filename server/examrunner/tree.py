"""GET /api/me/tree[/{station}]: the Tree of Life in words. Which stations hold what, and their states, is
modules/structure/spheres.py (shared with scene.tree). Everything here is for the screen: no instrument score."""
from descent.gather import as_of_view, load_tree
from structure.spheres import spheres, table
from visualizer.resolver.resolve import load_maps

from . import outputs
from .runner import PCT_RE, _pct_words

def _read(snapshot):
    """-> (gather or None for an empty profile, {station: its entry from spheres()})."""
    g, blocks, clarity = None, {}, {}
    if snapshot:
        g = outputs.gathered(snapshot)
        blocks = as_of_view(snapshot)["blocks"]
        clarity = {k[len("clarity."):]: x.value for k, x in g.keys.items() if k.startswith("clarity.")}
    shown = spheres(load_tree(), load_maps()[0]["clarity"], blocks, clarity)
    return g, {s["id"]: s for s in shown}


def _station(s):
    tree = load_tree()
    names = dict({x["id"]: x["name"] for x in tree["sefirot"]}, daat=tree["daat"]["name"])
    return {"id": s["id"], "name": names[s["id"]], "state": s["state"],
            "stage": s["stage"] and s["stage"].replace("_", " "),
            "modules": [{"module": m, "title": table()["titles"][m], "held": m in s["held"]} for m in s["modules"]]}


def overview(snapshot):
    g, stations = _read(snapshot)
    return {"as_of": str(g.as_of) if g else None, "stations": [_station(s) for s in stations.values()],
            "paths": [{"joins": p["joins"]} for p in load_tree()["paths"]]}


def station(snapshot, sid):
    """One sphere opened, or None for an id that is not a station shown."""
    g, stations = _read(snapshot)
    s = stations.get(sid)
    if s is None:
        return None
    out = dict(_station(s), as_of=str(g.as_of) if g else None, insights=[], writeup=[],
               group_insights=[], cards=[],  # nothing makes either yet (implementation_plan.md phases 6 and 7)
               reveal_more=[{"title": table()["titles"][m], "how": "retake" if m in s["held"] else "take"}
                            for m in s["counted"] if m not in s["held"] or s["state"] == "whole"])
    if g:
        result = outputs.insights_full(g)
        screen = outputs.insights_screen(result)
        own = set(s["modules"])
        if sid == table()["gathers_all"]:  # its list is empty; tree.json still gives it namespaces of its own
            own |= {m for m, at in load_tree()["ruling"]["namespace_stations"].items() if at == sid}
        out["insights"] = [i for items in screen["groups"].values() for i in items
                           if set(i.get("modules") or []) & own]
        sections = {x["id"]: x for x in outputs.writeup_screen(outputs.writeup_doc(g, result))["sections"]}
        out["writeup"] = [sections[i] for i in table()["writeup_sections"][sid] if i in sections]
    if sid == "daat":
        out["prompts"] = [{"id": d.get("id"), "prompt": PCT_RE.sub(_pct_words, d["prompt"]["text"]),
                           "explanation": d.get("explanation")}
                          for d in (g.get("consistency.divergences") or []) if (d.get("prompt") or {}).get("ready")]
    return out
