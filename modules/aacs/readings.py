"""The reading of the AACS answers, worked out when the sphere's vessel is opened (docs/design/essence.md,
sections 2.1 and 3.1). It leaves by the first channel of the station's route, or, for a station with no route
of its own (the gather's), by Malkhut's inlet (modules/structure/tree.json `ruling`; the registry's passages rows record
it). The scorer calls the same `scoring.continuum`."""
from . import scoring

HOME = "aacs"
VERSION = "1"
INSTRUMENT = "AACS"
# Answers a take keeps in its side block (the store's export joins its answer rows back under this field).
SIDE_BLOCK_ANSWERS = {"responses": INSTRUMENT}

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {scoring.KEY: (INSTRUMENT, "1-6")}


def work_out(essence, as_of=None):
    """{aacs.continuum: value} when at least 5 of the 6 answers are given, else {}."""
    try:
        answers = scoring.answers_of((essence.answers or {}).get(INSTRUMENT))
    except scoring.ScoringError:
        return {}
    c = scoring.continuum(answers)
    return {} if c is None else {scoring.KEY: c}
