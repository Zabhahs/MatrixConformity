"""The readings of the QCAE answers, worked out when the sphere's vessel is opened (docs/design/essence.md,
section 3.1). They leave by the first channel of the station's route; the station and the route are data
(modules/structure/tree.json `ruling`), and the registry's passages rows record them. The scorer
(`qcae.scoring.score`) calls the same functions for the values it still stores."""
from polar import home as polar_home

from . import scoring, signals

HOME = "qcae"
VERSION = "1"
INSTRUMENT = "QCAE"
PTAROUSAL = "QCAE:ptarousal_responses"
# Answers a take keeps in its side block (the store's export joins its answer rows back under these fields).
SIDE_BLOCK_ANSWERS = {"responses": INSTRUMENT, "ptarousal_responses": PTAROUSAL}

# A side-block field that is a second copy of answers held in the observation the take carried them over from
# (X21, statement 28): the exam runner leaves it out of a new take when the opening reads the same answers through
# `carried_over`. A take stored before keeps it, and the opening reads it as it did.
SECOND_COPIES = ("ptarousal_responses",)

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {
    "qcae.perspective_taking": (INSTRUMENT, "1-10"),
    "qcae.online_simulation": (INSTRUMENT, "11-19"),
    "qcae.cognitive": ("qcae.perspective_taking", "qcae.online_simulation"),
    "qcae.emotion_contagion": (INSTRUMENT, "20-23"),
    "qcae.peripheral_responsivity": (INSTRUMENT, "24-27"),
    "qcae.proximal_responsivity": (INSTRUMENT, "28-31"),
    "qcae.affective": ("qcae.emotion_contagion", "qcae.peripheral_responsivity", "qcae.proximal_responsivity"),
    "qcae.split": ("qcae.cognitive", "qcae.affective"),
    "qcae.perspective_taking_stability": (PTAROUSAL, "1-6"),
    "qcae.contagion_vs_perspective": ("qcae.emotion_contagion", "qcae.perspective_taking",
                                      "qcae.perspective_taking_stability"),
}

# The polar readings (X4, T1): the one-sphere lines whose namespace is this module's and its share of each line of several
# spheres. The rule and the key are modules/polar's; the questions each module owns are read from the item list.
READINGS.update(polar_home.readings_map(HOME))


def _answers(rows, valid, name):
    try:
        return scoring._block_answers(rows or {}, valid, name)
    except scoring.ScoringError:
        return {}


def work_out(essence, as_of=None):
    """{key: value} of every QCAE reading its essence allows, and the polar readings of its answers (X4, T1)."""
    out = _scored(essence)
    if essence.take:
        out.update(polar_home.readings(HOME, essence.answers, pointed=essence.pointed))
    return out


def _scored(essence):
    """{key: value} of every QCAE reading its essence allows; a subscale whose items are not all answered is
    left out, as the scorer leaves it out. The contagion-vs-perspective reading is made from the subscales the
    take holds (a take stored with its readings), else from those worked out here."""
    answers = essence.answers or {}
    out = {}
    own = _answers(answers.get(INSTRUMENT), scoring.ITEMS, "qcae")
    if own:
        out.update({k: v for k, v in scoring.score_qcae(own)[0].items() if k in READINGS})
    pa = _answers(answers.get(PTAROUSAL), set(scoring.PTAROUSAL_KEYED), "ptarousal")
    pr = scoring.score_ptarousal(pa) if pa else None
    if pr is not None:
        out[scoring.PTAROUSAL_KEY] = pr[scoring.PTAROUSAL_KEY]
    basis = dict(out)
    basis.update(essence.values or {})  # a stored reading wins (section 6): one live source per reading
    out.update(signals.readings(basis))
    return out
