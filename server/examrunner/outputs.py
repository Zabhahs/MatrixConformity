"""What the screens get, and what the JSON export gets.

Screens: insights and the write-up in words, and which modules the profile holds with their dates.
No score, strength, rank, fidelity or input value. The JSON export carries everything: the profile
snapshot with its scores, the full insights result and the write-up.
"""
from insights import engine as ins
from insights.profile import Snapshot

import writeup
from writeup import source as wsource

INSIGHT_SCREEN_FIELDS = ("id", "title", "group", "modules", "status", "text", "actions", "symbols")
PROFILE_OBS_FIELDS = ("observed_at", "instrument", "items_answered", "items_total", "source", "rater")


def gathered(snapshot, as_of=None):
    """The one read path for outputs: the Yesod gather (writeup.source.gather -> descent.descend)."""
    return wsource.gather(snapshot, as_of)


def gathered_value(g, key):
    """One current value as the gather gives it, or None."""
    return Snapshot.from_gather(g).values.get(key)


def insights_full(g):
    return ins.run(Snapshot.from_gather(g))


def insights_screen(result):
    groups = {}
    for grp in ins.GROUPS:
        items = []
        for a in result["groups"][grp]:
            it = {k: a[k] for k in INSIGHT_SCREEN_FIELDS if k in a}
            if a.get("timing"):
                it["timing"] = {k: a["timing"].get(k) for k in ("kind", "label", "start", "end", "text")}
            items.append(it)
        groups[grp] = items
    return {"as_of": result["as_of"], "snapshot_id": result["snapshot_id"], "groups": groups,
            "group_titles": ins.GROUP_TITLES,
            "unlock": [{"exam": u["exam"], "count": u["count"]} for u in result["unlock"]]}


def writeup_doc(g, insights_result=None):
    return writeup.build(gathered=g, insights_result=insights_result)


def writeup_screen(doc):
    return {"as_of": doc["as_of"], "snapshot_id": doc["snapshot_id"],
            "sections": [{"id": s["id"], "title": s["title"],
                          "blocks": [{"kind": b["kind"], "text": b["text"]} for b in s["blocks"]]}
                         for s in doc["sections"]],
            "vocabulary": doc["vocabulary"]}


def readings_block(g, snapshot):
    """The export's `readings` (docs/design/essence.md section 9): descent.passage.readings_block."""
    from descent import passage
    return passage.readings_block(g, snapshot)


def profile_screen(snapshot):
    """Which vessels hold something, as of when: no values."""
    if not snapshot:
        return {"as_of": None, "modules": {}}
    mods = {}
    for m, b in snapshot.get("modules", {}).items():
        obs = b.get("observation") or {}
        mods[m] = {k: obs.get(k) for k in PROFILE_OBS_FIELDS if obs.get(k) is not None}
        mods[m]["takes"] = 1 + len(b.get("history") or [])
    return {"as_of": snapshot.get("as_of"), "snapshot_id": snapshot.get("snapshot_id"), "modules": mods}
