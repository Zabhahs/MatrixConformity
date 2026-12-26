"""The readings of the RAADS-R answers, worked out when the sphere's vessel is opened (docs/design/essence.md,
section 3.1). They leave by the first channel of the station's route (modules/structure/tree.json `ruling`;
the registry's passages rows record it).

The body is the scoring key and the signal code (`raadsr.key`, `raadsr.signals`) on answers whose pointers are
already resolved; not `raadsr.scorer.score`, which runs Da'at's consistency check to fill item 68 from QCAE 7
(C25). The scorer calls the same `key.values` and `signals.readings` for the values it still stores."""
from polar import home as polar_home

from . import key, signals

HOME = "raadsr"
VERSION = "1"
INSTRUMENT = "RAADS-R"
# A take keeps its 80 answers in its side block today ({item: {"answer", "score", ...}}); the opening reads the
# answers from there (essence.md section 6) until step 0b stores them as answer rows.
SIDE_BLOCK_ANSWERS = {"items": INSTRUMENT}

# Side-block fields that are a second copy of answers the take's answer rows hold (X21, statement 28): the exam
# runner leaves each out of a new take when the opening gets the same answers without it (`same_answers`). A take
# stored before keeps them, and the opening reads its side block as it did.
SECOND_COPIES = ("items", "derived")

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {"raadsr." + s: (INSTRUMENT, ",".join(str(i) for i in sorted(its))) for s, its in key.SUBSCALES.items()}
READINGS["raadsr.total"] = tuple("raadsr." + s for s in key.SUBSCALES)
READINGS["raadsr.autistic_overlap"] = signals.OVERLAP_FROM

# The polar readings (X4, T1): the one-sphere lines whose namespace is this module's and its share of each line of several
# spheres. The rule and the key are modules/polar's; the questions each module owns are read from the item list.
READINGS.update(polar_home.readings_map(HOME))


def points(rows):
    """{item number: points} from answer rows {item: option key (or its index)}; items that are not one of
    the 80, parts such as '12.before_16', and unreadable answers are left out."""
    out = {}
    for k, v in (rows or {}).items():
        try:
            i = int(str(k))
        except ValueError:
            continue
        opt = key.option_of(v)
        if 1 <= i <= key.ITEM_COUNT and opt is not None:
            out[i] = key.item_score(i, opt)
    return out


def work_out(essence, as_of=None):
    """{key: value} of every RAADS-R reading its essence allows, and the polar readings of its answers (X4, T1)."""
    out = _scored(essence)
    if essence.take:
        out.update(polar_home.readings(HOME, essence.answers, pointed=essence.pointed))
    return out


def _scored(essence):
    """{key: value} of every RAADS-R reading its essence allows (a subscale only when all its items are
    answered). The autistic-overlap reading is made from the scales the take holds, else from those worked
    out here."""
    out = key.values(points((essence.answers or {}).get(INSTRUMENT)))
    basis = dict(out)
    basis.update(essence.values or {})  # a stored reading wins (section 6)
    out.update(signals.readings(basis))
    return out


def same_answers(field, copy, rows, take=None):
    """Whether the answer rows give what the side block's copy gives. items: every item of the copy has a row of the
    same option, and the rows hold no readable item the copy lacks (so every item's points are the same). derived: the
    items answered from another record (ask once) are pointer rows, which hold the source, and the copy of them is
    no longer there to be read beside them (so it goes only when `items` has gone)."""
    if field == "items":
        if not isinstance(copy, dict) or not copy:
            return False
        for k, e in copy.items():
            opt = key.option_of((e or {}).get("answer"))
            if opt is None or key.option_of((rows or {}).get(str(k))) != opt:
                return False
        return set(points(rows)) <= {int(k) for k in copy if str(k).isdigit()}
    if field == "derived":
        extra = (take or {}).get("extra") or {}
        own = (((take or {}).get("answers") or {}).get(INSTRUMENT)) or {}
        return "items" not in extra and isinstance(copy, list) and all(
            isinstance(own.get(str(d.get("item"))), dict) and "pointer" in own[str(d.get("item"))] for d in copy)
    return False
