"""scene.garden from the login days, and nothing else (maps/garden.json; docs/visualizer/clarity-and-scene.md).

One plant for each day, keyed to the day's number (1 is the first). Multiples of 3, 5 and 7 days add a specialty
plant; some of them bring a creature, one of each kind. A plant's spot and look come from the account seed and its
day number, so it never moves; the ground they stand on is the ground the camera's opening shot shows (the map's `bed`). Above the density cap no plant is added: each later day goes into an older one,
oldest first, which grows.
"""
import hashlib
import json
import math
import os

MAP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "maps", "garden.json")


def load(path=MAP):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _unit(*parts):
    """A number in [0, 1) fixed by its parts."""
    h = hashlib.sha256("|".join(str(p) for p in parts).encode()).digest()
    return int.from_bytes(h[:6], "big") / 2.0 ** 48


def _spots(seed, name, data):
    """(x, back, how far x may stray) in the account's order: from the group's `first` point outward. The bed lies
    behind the soul as the opening shot sees it, half to each side, between two sight lines from the eye. A spot
    strays only as far as its nearer neighbour in the row allows: two in a row stay `apart` from each other."""
    bed, first, out = data["bed"], data["bed"]["first"][name], []
    for row in data["rows"][name]:
        n, away = row["spots"] // 2, bed["eye"] + row["back"]
        xs = [away * (bed["inner"] + (bed["outer"] - bed["inner"]) * ((k + 0.5) / n) ** bed["thin"]) for k in range(n)]
        gaps = [b - a for a, b in zip(xs, xs[1:])]
        for k, x in enumerate(xs):
            stray = (min(gaps[max(0, k - 1):k + 1]) - bed["apart"]) / 2
            out += [(side * x, row["back"], stray) for side in (1, -1)]
    return sorted(out, key=lambda s: math.dist(s[:2], first) + bed["mix"] * _unit(seed, name, s[0], s[1]))


def _position(spot, *key):
    x, back, stray = spot
    return [round(x + (_unit(*key, "x") - 0.5) * 2 * stray, 3), round(-back - (_unit(*key, "z") - 0.5) * 0.4, 3)]


def build(garden, data=None):
    """garden: {seed, days: the login dates in the order they happened, streak}. -> scene.garden."""
    data = data or load()
    seed, dates = garden["seed"], list(garden["days"])
    if data["meters"]["plants"] == "streak":
        dates = dates[len(dates) - garden["streak"]:]
    days, cap = len(dates), data["density"]
    daily = _spots(seed, "daily", data)
    special = _spots(seed, "specialty", data)
    plants, newest = {}, None

    def add(group, i, limit, spot_of, kind, day):
        """The i-th plant of its group: a new one below the limit, else growth of the (i mod limit)-th."""
        slot = i % limit
        pid = "%s-%d" % (group, slot)
        p = plants.get(pid)
        if p is None:
            p = plants[pid] = {"id": pid, "kind": kind, "position": _position(spot_of(slot), seed, day, kind),
                               "day": day, "date": dates[day - 1], "merged": 0}
        p["merged"] += 1
        p["last_day"] = day
        p["size"] = round(min(cap["size_max"], 1 + cap["grow_step"] * (p["merged"] - 1)), 3)
        return p

    for day in range(1, days + 1):
        kind = data["plants"][int(_unit(seed, day, "kind") * len(data["plants"]))]["kind"]
        p = add("daily", day - 1, cap["daily"], daily.__getitem__, kind, day)
        newest = {"id": p["id"], "day": day, "date": dates[day - 1], "grew": p["merged"] > 1}
        for j, s in enumerate(data["specialties"]):
            if day % s["every"] == 0:
                add(s["kind"], day // s["every"] - 1, cap["each_specialty"],
                    lambda k: special[j + k * len(data["specialties"])], s["kind"], day)

    spots = _spots(seed, "creature", data)
    creatures = []
    for j, c in enumerate(data["creatures"]):
        day = -(-c["from"] // c["every"]) * c["every"]  # the first multiple of `every` from `from` on
        if day <= days:
            creatures.append({"kind": c["kind"], "position": _position(spots[j], seed, c["kind"]),
                              "day": day, "date": dates[day - 1]})
    return {"days": days, "plants": list(plants.values()), "creatures": creatures, "newest": newest}
