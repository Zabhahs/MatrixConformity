"""The readings of the RAADS-R answers, worked out when the sphere's vessel is opened (docs/design/essence.md,
section 3.1). They leave by the first channel of the station's route (modules/structure/tree.json `ruling`;
the registry's passages rows record it).

The body is the scoring key and the signal code (`raadsr.key`, `raadsr.signals`) on answers whose pointers are
already resolved; not `raadsr.scorer.score`, which runs Da'at's consistency check to fill item 68 from QCAE 7
(C25). The scorer calls the same `key.values` and `signals.readings` for the values it still stores."""
from . import key, signals

HOME = "raadsr"
VERSION = "1"
INSTRUMENT = "RAADS-R"
# A take keeps its 80 answers in its side block today ({item: {"answer", "score", ...}}); the opening reads the
# answers from there (essence.md section 6) until step 0b stores them as answer rows.
SIDE_BLOCK_ANSWERS = {"items": INSTRUMENT}

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {"raadsr." + s: (INSTRUMENT, ",".join(str(i) for i in sorted(its))) for s, its in key.SUBSCALES.items()}
READINGS["raadsr.total"] = tuple("raadsr." + s for s in key.SUBSCALES)
READINGS["raadsr.autistic_overlap"] = signals.OVERLAP_FROM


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
    """{key: value} of every RAADS-R reading its essence allows (a subscale only when all its items are
    answered). The autistic-overlap reading is made from the scales the take holds, else from those worked
    out here."""
    out = key.values(points((essence.answers or {}).get(INSTRUMENT)))
    basis = dict(out)
    basis.update(essence.values or {})  # a stored reading wins (section 6)
    out.update(signals.readings(basis))
    return out
