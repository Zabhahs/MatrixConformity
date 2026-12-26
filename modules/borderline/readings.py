"""Borderline's own readings of its answers, worked out when the sphere's vessel is opened (docs/design/
essence.md, sections 1.3 and 3.1). They leave by the first channel of the station's route (modules/structure/
tree.json `ruling`; the registry's passages rows record it).

The essence: the 40 draft-block answers (dcs, icd11bp, bollas) and PAI-BOR's 24 as given. The body is the
scorer's own-answer part (`borderline.scorer.own_parts`, `own_keys`); neither this file nor importing the scorer
loads `borderline/feeds.py` (C25: the scorer imports it only inside the coordinate's run). The coordinate is
made where the spheres meet and stays stored, with its feed switches; nothing here reads another sphere."""
import os

from polar import home as polar_home

from . import rulings as rulings_mod
from . import scorer

HOME = "borderline"
VERSION = "1"
DRAFT = "borderline_pas"   # the exam that asks dcs, icd11bp and bollas (items "dcs.1a", ...)
PAIBOR = "paibor"          # the PAI-BOR exam (items "1".."24", raw 0-3, reverse-keyed items not yet reversed)

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {"borderline.dsm.%d" % k: (DRAFT, "dcs.%da,dcs.%db" % (k, k)) for k in range(1, 10)}
READINGS["borderline.dsm.count"] = tuple("borderline.dsm.%d" % k for k in range(1, 10))
READINGS.update({"borderline.features.%d" % k: (PAIBOR, str(k)) for k in range(1, 25)})
READINGS["borderline.flags.self_harm_positive"] = (DRAFT, "dcs.5a,dcs.5b")
_PARAMS = scorer.load_params()
_ITEMS = scorer.load_items(_PARAMS)[0]
for _fid, _srcs in _PARAMS["features"]["mapped_from_free_items"].items():  # without PAI-BOR: mapped draft answers
    if _fid != "note":
        READINGS["borderline.features." + _fid] = (PAIBOR, _fid, DRAFT, ",".join(_srcs))
for _short, _long in _PARAMS["bollas_slugs"].items():
    READINGS["borderline.bollas." + _long] = (DRAFT, ",".join(sorted(i for i, it in _ITEMS.items()
                                                                     if it["block"] == "bollas" and it["subscale"] == _short)))
# The slots below have no producer today (instruments the app does not ask); they are listed so their passage
# is recorded, and are worked out only from answers the essence carries.
READINGS.update({"borderline.ampd.negative_affectivity": ("pid5bf",), "borderline.ampd.antagonism": ("pid5bf",),
                 "borderline.cptsd.affect_dysregulation": ("itq",), "borderline.cptsd.negative_self_concept": ("itq",),
                 "borderline.cptsd.disturbed_relationships": ("itq",)})
READINGS.update({"borderline.states." + s: ("screener",) for s in scorer.STATES})

# The polar readings (X4, T1): the one-sphere lines whose namespace is this module's and its share of each line of several
# spheres. The rule and the key are modules/polar's; the questions each module owns are read from the item list.
READINGS.update(polar_home.readings_map(HOME))

_CACHE = {}


def _stamp(path):
    try:
        st = os.stat(path)
        return (path, st.st_mtime_ns, st.st_size)
    except OSError:
        return (path, None, None)


def _setup():
    """(params, items, scales, rulings) as the scorer reads them on each run (scorer.prepared). Kept while the
    parameters file and the rulings file are unchanged, and read again when either changes, so a long-running
    server works readings out under the same rulings its scorer stores takes under."""
    stamp = (_stamp(scorer.PARAMS_PATH), _stamp(rulings_mod.RULINGS_PATH))
    if _CACHE.get("stamp") != stamp:
        _CACHE["run"], _CACHE["stamp"] = scorer.prepared(), stamp
    return _CACHE["run"]


def scorer_input(answers):
    """The scorer's answers document from answer rows: the draft items and PAI-BOR's raw answers."""
    inp = {}
    items = {k: v for k, v in (answers.get(DRAFT) or {}).items() if v is not None}
    if items:
        inp["items"] = items
    pai = {k: v for k, v in (answers.get(PAIBOR) or {}).items() if v is not None}
    if pai:
        inp["paibor"] = {"items": pai, "reverse_applied": False}
    return inp


def work_out(essence, as_of=None):
    """{key: value} of every own-answer reading its essence allows, and the polar readings of its answers (X4, T1: Tiferet's
    share of each line stays Tiferet's and is never added to the coordinate)."""
    out = _scored(essence)
    if essence.take:
        out.update(polar_home.readings(HOME, essence.answers, pointed=essence.pointed))
    return out


def _scored(essence):
    """{key: value} of every own-answer reading its essence allows, on the take's value range; {} for a take
    that keeps no answers (a take stored before its answers: its readings stand as stored)."""
    inp = scorer_input(essence.answers or {})
    if not inp:
        return {}
    params, items, scales, rulings = _setup()
    lo, hi = (essence.take or {}).get("value_range") or [0, 1]
    try:
        p = scorer.own_parts(inp, params, items, scales)
    except (scorer.InputError, ValueError):
        return {}
    head, tail, _ = scorer.own_keys(p, params, rulings, lo, hi)
    keys = dict(head)
    keys.update(tail)
    return {k: v for k, v in scorer.tidy(keys, rulings).items() if k in READINGS}
