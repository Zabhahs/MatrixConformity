"""The readings of the SOI-R answers, worked out when the sphere's vessel is opened (docs/design/essence.md,
section 3.1). They leave by the first channel of the station's route (modules/structure/tree.json `ruling`;
the registry's passages rows record it).

The answers are the item codes the take keeps (item 6 already reversed, as the scorer stores them). The norm
position (`soir.norm.z.*`, the row's sex, group and whether the age was outside the table, the group's published
mean, or the refusal) is worked out here from those answers and the "About you" facts the take points to (its
observation field `about_you_from`: the observation each of the birth date and the sex was given in; T8 of
docs/OPEN-ITEMS.md, the owner's choice 8). A take stored before that keeps the norm keys it stored; the published
mean of its row is a value of the table and is worked out from that row."""
from polar import home as polar_home

from . import norms, scoring

HOME = "soir"
VERSION = "1"
INSTRUMENT = "SOI-R"
# Answers a take keeps in its side block (the store's export joins its answer rows back under this field).
SIDE_BLOCK_ANSWERS = {"item_codes": INSTRUMENT}
MEAN_SCALES = ("behavior", "attitude", "desire")
# The instrument the "About you" facts are given under in the essence's answers (descent.passage.ABOUT_YOU), item by
# profile key: the birth date, and the two answers the norm row's sex is read from (norms.SUBJECT_KEYS).
ABOUT_YOU = "About you"
BIRTH_DATE = "subject.birth.date"
FACT_KEYS = (BIRTH_DATE,) + norms.SUBJECT_KEYS
POSITION_KEYS = ("soir.norm.sex", "soir.norm.group", "soir.norm.age_outside_table", "soir.norm.refused") + tuple(
    "soir.norm.%s.%s" % (f, s) for f in ("z", "mean") for s in MEAN_SCALES)

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {
    "soir.behavior": (INSTRUMENT, "1-3"),
    "soir.attitude": (INSTRUMENT, "4-6"),
    "soir.desire": (INSTRUMENT, "7-9"),
    "soir.global": (INSTRUMENT, "1-9"),
    "soir.desire_behavior_gap": ("soir.behavior", "soir.desire"),
}
_FROM = "the birth date and the sex the take points to (about_you_from)"
READINGS.update({"soir.norm.sex": (_FROM,), "soir.norm.group": (_FROM, "modules/soir/norms.json"),
                 "soir.norm.age_outside_table": (_FROM, "modules/soir/norms.json"),
                 "soir.norm.refused": (_FROM, "modules/soir/norms.json")})
READINGS.update({"soir.norm.z." + s: ("soir." + s, _FROM, "modules/soir/norms.json") for s in MEAN_SCALES})
READINGS.update({"soir.norm.mean." + s: (_FROM, "modules/soir/norms.json") for s in MEAN_SCALES})
# The polar readings (X4, T1): SEX, the one line of the SOI-R alone (soir.polar.sex). The rule and the key are modules/polar's.
READINGS.update(polar_home.readings_map(HOME))


def codes(rows):
    """{item number: code} from answer rows {item: code}; unreadable rows left out."""
    out = {}
    for k, v in (rows or {}).items():
        try:
            i = int(str(k))
        except ValueError:
            continue
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v == int(v):
            out[i] = int(v)
    return out


def position(scores, aggregation, form, facts, when):
    """{key: value} of the norm position (norms.reading, as the scorer stores it): the row's sex, group and whether
    the age was outside the table, z and the group's mean per facet; or the refusal ({soir.norm.refused: why}, for a
    birth date after the take); {} when no birth date is given. facts: {profile key: value} of FACT_KEYS."""
    from . import observe
    if not facts.get(BIRTH_DATE):
        return {}
    try:
        nr = norms.reading(scores, aggregation, form, facts, when)
    except (norms.NormError, ValueError) as e:
        return {"soir.norm.refused": str(e)}
    return {k: v for k, v in observe.norm_keys(nr or {}).items() if k in POSITION_KEYS}


def work_out(essence, as_of=None):
    """{key: value} of every SOI-R reading its essence allows, and the polar readings of its answers, on the form the take
    was answered on (X4, T1)."""
    out = _scored(essence)
    if essence.take:
        form = (essence.take or {}).get("form")
        out.update(polar_home.readings(HOME, essence.answers, {"soir": form} if form else None, pointed=essence.pointed))
    return out


def _scored(essence):
    """{key: value} of every SOI-R reading its essence allows: the facets (each only when all its items are
    coded), the gap, the norm position made from the "About you" facts the take points to, and, for a take that
    stored its norm row, the published mean of that row for each facet it scores."""
    take = essence.take or {}
    agg, form = take.get("aggregation"), take.get("form")
    out = {}
    c = codes((essence.answers or {}).get(INSTRUMENT))
    if c and agg in scoring.AGGREGATIONS:
        out.update({k: v for k, v in scoring.facet_values(c, agg).items() if k in READINGS})
    v = dict(out)
    v.update(essence.values or {})  # a stored reading wins (section 6)
    sex, group = v.get("soir.norm.sex"), v.get("soir.norm.group")
    facts = (essence.answers or {}).get(ABOUT_YOU)
    if not (sex and group) and facts and take.get("observed_at") and form in scoring.FORMS \
            and agg in scoring.AGGREGATIONS:
        out.update(position(v, agg, form, {k: facts[k] for k in FACT_KEYS if facts.get(k) is not None},
                            take.get("observed_at")))
        return out
    if sex and group and form in scoring.FORMS:
        for s in MEAN_SCALES:
            if v.get("soir." + s) is None:
                continue
            try:
                out["soir.norm.mean." + s] = round(norms.group_cell(form, sex, group, "soir." + s)["m"], 4)
            except norms.NormError:
                pass
    return out
