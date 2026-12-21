"""The readings of the Anima / Animus answers, worked out when the sphere's vessel is opened (docs/design/
essence.md, sections 2.1 and 3.1). They leave by the first channel of the station's route, or, for a station
with no route of its own (the gather's), by Malkhut's inlet (modules/structure/tree.json `ruling`; the registry's passages
rows record it).

The essence: the routing answers (answer rows, or in a take stored before them `anima_animus.input.*`; sex at birth
and gender identity reach the routing by pointer from "About you"), the self-form answers (polarity, stages, type modes) and each
observer's answers on an answer set whose rater is the observer. The body is `anima_animus.scorer.values_of`,
the computation the scorer itself runs."""
from polar import home as polar_home

from . import routing, scoring
from .config import Config
from .scorer import NS, values_of

HOME = "anima_animus"
VERSION = "1"
INSTRUMENT = "anima_animus"       # the anima_animus exam: routing answers and the self form
TYPE_MODES = "type_modes"         # the type_modes exam
# The AACS answers (the same sphere, Yesod) are in the essence too: the polar line MF is made of them and of the TMF answers.
SIBLING_ANSWERS = ("aacs",)

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {NS + "figure.step.%d" % k: (INSTRUMENT, ",".join(routing.INPUTS)) for k in range(1, 7)}
# The four routing answers the take holds as answer rows (X21, statement 28): they are made again from those rows, as the
# scorer made them, so that a reader of the gather finds them as before and a new take stores them nowhere else.
# sex at birth and gender identity reach the routing by pointer from "About you" and are not readings (removed).
ANSWER_KEYS = ("sex_now", "orientation", "presentation", "partner_presentation")
READINGS.update({NS + "input." + k: (INSTRUMENT, k) for k in ANSWER_KEYS})
READINGS.update({NS + "figure." + f: tuple(NS + "figure.step.%d" % k for k in range(1, 7))
                 for f in ("operative", "basis", "divergent", "divergent_steps")})
_BANK = scoring.ItemBank()
for _f in scoring.FIGURES:
    READINGS.update({NS + "%s.stage.%d" % (_f, k): (INSTRUMENT, ",".join(_BANK.stage[_f][k])) for k in range(1, 5)})
    READINGS[NS + _f + ".face"] = (INSTRUMENT, ",".join(_BANK.face[_f]["positive"] + _BANK.face[_f]["negative"]))
READINGS.update({NS + "polarity.self": (INSTRUMENT, ",".join(scoring.TMF)),
                 NS + "polarity.observer": (INSTRUMENT, ",".join(scoring.OBS)),  # on observers' answer sets
                 NS + "polarity.gap": (NS + "polarity.self", NS + "polarity.observer")})
READINGS.update({NS + "type." + m: (TYPE_MODES, ",".join(_BANK.mode[m])) for m in scoring.MODES})
READINGS.update({NS + "type." + r: tuple(NS + "type." + m for m in scoring.MODES)
                 for r in ("dominant", "auxiliary", "inferior")})

# The polar readings (X4, T1): the one-sphere lines whose namespace is this module's (MF, DRAW, FACE: anima_animus.polar.*) and
# its share of each line of several spheres (anima_animus.polar_share.*). The rule and the key are modules/polar's.
READINGS.update(polar_home.readings_map(HOME))

_CACHE = {}


def _setup():
    if not _CACHE:
        _CACHE["cfg"], _CACHE["bank"] = Config(), _BANK
    return _CACHE["cfg"], _CACHE["bank"]


def _inputs(essence):
    rows = (essence.answers or {}).get(INSTRUMENT) or {}
    vals = essence.values or {}
    raw = {}
    for k in routing.INPUTS:
        if rows.get(k) not in (None, ""):
            raw[k] = rows[k]
        elif vals.get(NS + "input." + k) not in (None, ""):
            raw[k] = vals[NS + "input." + k]
    return raw


def work_out(essence, as_of=None):
    """{key: value} of every Anima / Animus reading its essence allows; {} for a take that keeps no answers
    (a take stored before its answers: its readings stand as stored). The polar lines and shares (X4, T1) are made
    from the answers alone, whether or not the routing can be read."""
    out = _scored(essence)
    if essence.take:  # a take of its own: a block that holds key observations only has no vessel to open
        out.update(polar_home.readings(HOME, essence.answers, pointed=essence.pointed))
    return out


def _scored(essence):
    cfg, bank = _setup()
    answers = essence.answers or {}
    pts = cfg["polarity_points"]
    own = {k: v for k, v in (answers.get(INSTRUMENT) or {}).items() if k not in routing.INPUTS}
    own.update(answers.get(TYPE_MODES) or {})
    observers = []
    for i, s in enumerate(essence.answer_sets or []):
        o = s.get("observation") or {}
        if o.get("rater") != "observer":
            continue
        rows = {}
        for r in (s.get("answers") or {}).values():
            rows.update({k: v for k, v in (r or {}).items() if k in scoring.OBS})
        if rows:
            observers.append({"id": o.get("observer_id") or o.get("observation_id") or "observer_%d" % (i + 1),
                              "observed_at": o.get("observed_at"), "answers": rows})
    if not own and not observers:  # no self form: the routing answers alone are still read back, when the take has rows
        if not any((answers.get(INSTRUMENT) or {}).get(k) not in (None, "") for k in routing.INPUTS):
            return {}
        try:
            inp = routing.normalise_inputs(_inputs(essence))
        except routing.InputError:
            return {}
        return {NS + "input." + k: inp[k] for k in ANSWER_KEYS}
    try:
        inp = routing.normalise_inputs(_inputs(essence))
        ans = scoring.clean_answers(own, bank, set(bank.self_items()), pts)
        for o in observers:
            o["answers"] = scoring.clean_answers(o["answers"], bank, set(scoring.OBS), pts)
    except (routing.InputError, scoring.ResponseError):
        return {}
    v, _ = values_of(inp, ans, observers, cfg, bank)
    return {k: x for k, x in v.items() if k in READINGS}
