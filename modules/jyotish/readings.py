"""The readings of the Jyotish chart, worked out when the sphere's vessel is opened (docs/design/essence.md,
section 3.1; Build plan). The take keeps the sky's first readings (positions, frame angles, Saturn's transits
and the engine's three period lists); what can be rebuilt from them exactly is worked out here. They leave by
the first channel of the station's route (modules/structure/tree.json `ruling`; the registry's passages rows
record it).

The as-of reader lives here too (TC3-15): the running periods and Saturn status for another date are read
from the engine's own lists (`jyotish.periods.*`, `jyotish.saturn.*`). `descent.gather.as_of_view` calls it
through `descent.passage.open_take`; `descent/asof.py` re-exports these names for older callers.
"""
from datetime import date, datetime, timedelta

HOME = "jyotish"
VERSION = "1"

SADE_SATI = ("rising (12th)", "peak (1st)", "setting (2nd)")
DHAIYA = ("dhaiya (4th)", "dhaiya (8th)")
# Vimshottari order and years (modules/jyotish/jyotish.py SEQ, YR): sub-periods of a period the engine's
# lists do not cover are laid out from it in proportion, as the engine does.
VIMSHOTTARI = (("Ketu", 7), ("Venus", 20), ("Sun", 6), ("Moon", 10), ("Mars", 7), ("Rahu", 18), ("Jupiter", 16),
               ("Saturn", 19), ("Mercury", 17))
YEAR_DAYS = 365.25
# The readings that depend on the date (essence.md section 6, C22): a take's stored value holds on its own
# reference date only.
DATED = ("jyotish.mahadasha", "jyotish.antardasha", "jyotish.pratyantardasha", "jyotish.sade_sati_phase",
         "jyotish.dhaiya", "jyotish.pratyantardasha_window")

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {
    "jyotish.lagna": ("jyotish.positions.Asc",),
    "jyotish.moon_sign": ("jyotish.positions.Moon",),
    "jyotish.janma_nakshatra": ("jyotish.positions.Moon",),
    "jyotish.positions.KetuMean": ("jyotish.positions.RahuMean",),
    "jyotish.mahadasha": ("jyotish.periods.mahadasha", "the as-of date"),
    "jyotish.antardasha": ("jyotish.periods.mahadasha", "jyotish.periods.antardasha", "the as-of date"),
    "jyotish.pratyantardasha": ("jyotish.periods.antardasha", "jyotish.periods.pratyantardasha", "the as-of date"),
    "jyotish.sade_sati_phase": ("jyotish.saturn.transits", "the as-of date"),
    "jyotish.dhaiya": ("jyotish.saturn.transits", "the as-of date"),
    "jyotish.frame.asc_azimuth": ("jyotish.positions.Asc", "jyotish.frame.mc", "jyotish.frame.ramc",
                                  "jyotish.frame.obliquity", "jyotish.ayanamsa_deg", "the birth latitude"),
    "jyotish.frame.ecliptic_tilt": ("jyotish.positions.Asc", "jyotish.frame.mc", "jyotish.frame.ramc",
                                    "jyotish.frame.obliquity", "jyotish.ayanamsa_deg", "the birth latitude"),
    "jyotish.pratyantardasha_window": ("jyotish.periods.pratyantardasha", "the as-of date"),
    "jyotish.saturn.sade_sati_cycles": ("jyotish.saturn.transits",),
}


def to_date(s):
    if s is None:
        return None
    if isinstance(s, datetime):
        return s.date()
    if isinstance(s, date):
        return s
    return date.fromisoformat(str(s)[:10])


def containing(rows, d):
    """(index, row) of the row whose [start, end) holds d, or (None, None)."""
    for i, r in enumerate(rows or []):
        s, e = to_date(r.get("start")), to_date(r.get("end"))
        if s and s <= d and (e is None or d < e):
            return i, r
    return None, None


def containing_engine(rows, d):
    """(index, row) of the row running on the engine's own as-of date d: a period ending on d still runs on d
    and one starting on d does not yet (start < d <= end, in days). The engine (jyotish.py chart) picks its
    running periods from its day-rounded lists by this same rule, so the stored choice and the one worked out
    here are one rule. (None, None) when no row holds d."""
    for i, r in enumerate(rows or []):
        s, e = to_date(r.get("start")), to_date(r.get("end"))
        if s and s < d and (e is None or d <= e):
            return i, r
    return None, None


def reference_date(observation, extra):
    """The date a take's values were computed for: the engine's as-of (on the observation, or in the
    engine block's `current`), or None."""
    ref = (observation or {}).get("as_of") or ((extra or {}).get("current") or {}).get("as_of")
    return to_date(ref) if ref else None


def subperiods(lord, start, end):
    """The nine Vimshottari sub-periods of the period of `lord` from start to end (dates), in proportion."""
    names = [n for n, _ in VIMSHOTTARI]
    if lord not in names:
        return []
    i0, total = names.index(lord), (end - start).days
    rows, t = [], datetime.combine(start, datetime.min.time())
    for k in range(9):
        n, y = VIMSHOTTARI[(i0 + k) % 9]
        e = t + timedelta(days=total * y / 120)
        rows.append({"lord": n, "start": t.date().isoformat(), "end": e.date().isoformat()})
        t = e
    rows[-1]["end"] = end.isoformat()  # summed fractions of a day can truncate the last end one day short
    return rows


def _true_start(row):
    """A mahadasha's start before it was cut at the birth: its end less its years (the first one in the
    engine's list starts at the birth, not at its own start)."""
    years = dict(VIMSHOTTARI).get(row.get("lord"))
    end = to_date(row.get("end"))
    start = to_date(row.get("start"))
    # never after the listed start: day rounding would leave the mahadasha's first day in no sub-period
    return min(start, end - timedelta(days=round(years * YEAR_DAYS))) if years and end else start


def period_lists(extra, as_of, values=None, pick=None):
    """{mahadasha, antardasha, pratyantardasha: rows} that hold as_of: the engine's lists, with the
    sub-periods laid out from the period holding the date where the engine's lists do not cover it.
    The one place the running periods are re-dated: jyotish_at() and the insights' timing windows
    (insights/profile.py Snapshot.window) both read it (docs/audit/data-chain/review.md 3).
    values: when given, a sub-period list is laid out only for a key it holds. pick: how a row is found to hold
    the date (containing, the default; containing_engine on the engine's own as-of date)."""
    pick = pick or containing
    d = to_date(as_of)
    ads, pds = extra.get("antardashas_in_current_md"), extra.get("pratyantardashas_in_current_ad")
    _, md = pick(extra.get("mahadashas"), d)
    if md and (values is None or "jyotish.antardasha" in values) and pick(ads, d)[1] is None:
        ads = subperiods(md["lord"], _true_start(md), to_date(md["end"]))
    _, ad = pick(ads, d)
    if ad and (values is None or "jyotish.pratyantardasha" in values) and pick(pds, d)[1] is None:
        pds = subperiods(ad["lord"], to_date(ad["start"]), to_date(ad["end"]))
    return {"mahadasha": extra.get("mahadashas"), "antardasha": ads, "pratyantardasha": pds}


LIST_KEYS = {"mahadashas": "jyotish.periods.mahadasha", "antardashas_in_current_md": "jyotish.periods.antardasha",
             "pratyantardashas_in_current_ad": "jyotish.periods.pratyantardasha",
             "saturn_transits": "jyotish.saturn.transits", "sade_sati_cycles": "jyotish.saturn.sade_sati_cycles"}


def engine_lists(values):
    """The engine's lists under its own field names, from the jyotish.periods.* and jyotish.saturn.* keys."""
    return {f: values.get(k) for f, k in LIST_KEYS.items()}


def has_lists(values):
    return any(values.get(k) for k in LIST_KEYS.values())


def saturn_phase(segs, d):
    """The Saturn phase holding d in the engine's transit segments: a phase name, or "none"."""
    _, r = containing(segs, d)
    return r.get("phase") if r else "none"


def jyotish_at(values, as_of):
    """Jyotish values re-read for as_of from the engine's period lists (the jyotish.periods.* and
    jyotish.saturn.* keys of the same take).

    The antardasha and pratyantardasha lists cover only the periods current on the engine's as-of; for a
    date outside them the sub-periods are laid out from the mahadasha (and antardasha) holding the date.
    Returns (new values, notes). Values the lists do not cover are left as they are."""
    d = to_date(as_of)
    out, notes = dict(values), []
    extra = engine_lists(values)
    lists = period_lists(extra, d, values)
    for kind, rows in lists.items():
        _, r = containing(rows, d)
        key = "jyotish." + kind
        if r and r.get("lord") and out.get(key) != r["lord"]:
            out[key] = r["lord"]
            notes.append("%s read for %s from the engine's period list: %s" % (key, d, r["lord"]))
    segs = extra.get("saturn_transits")
    if segs:
        ph = saturn_phase(segs, d)
        out["jyotish.sade_sati_phase"] = ph if ph in SADE_SATI else "none"
        out["jyotish.dhaiya"] = ph if ph in DHAIYA else "none"
        notes.append("Saturn status read for %s from saturn_transits: %s" % (d, ph))
    elif out.get("jyotish.sade_sati_phase") not in (None, "none") and extra.get("sade_sati_cycles"):
        _, r = containing(extra["sade_sati_cycles"], d)
        if r is None:
            out["jyotish.sade_sati_phase"] = "none"
            notes.append("jyotish.sade_sati_phase set to none for %s: no Sade Sati cycle holds that date" % d)
    return out, notes


def reread(values, observation, extra, as_of, default_ref=None):
    """The opening's last step for the current Jyotish take (essence.md section 6, C22): when the date its
    values were computed for (the engine's own as-of, carried on the observation) is not the as-of date, the
    dated readings are re-read from the take's lists. -> (values, notes)."""
    if not has_lists(values):
        return values, []
    ref = reference_date(observation, extra) or default_ref
    if ref == to_date(as_of):
        return values, []
    return jyotish_at(values, as_of)


# ---- the readings of the first readings -------------------------------------------------------------
def _lon(pos):
    return pos.get("lon") if isinstance(pos, dict) and isinstance(pos.get("lon"), (int, float)) else None


def _latitude(essence):
    """The latitude of the birth observation the engine ran on: through the take's pointer once it has one
    (resolved into answers["subject.birth"] by open_take), else the birth input the take's side block keeps."""
    given = (essence.answers or {}).get("subject.birth") or {}
    lat = given.get("lat")
    if lat is None:
        lat = (essence.extra or {}).get("lat")
    return lat if isinstance(lat, (int, float)) and not isinstance(lat, bool) else None


def running(values, d, engine_day=False):
    """The dated readings that hold on date d, read from the take's lists: {key: value}. engine_day: d is the
    engine's own as-of date, so its periods are chosen as the engine chose them (containing_engine); any other
    date is read as jyotish_at reads it."""
    out = {}
    pick = containing_engine if engine_day else containing
    lists = period_lists(engine_lists(values), d, pick=pick)
    for kind, rows in lists.items():
        _, r = pick(rows, d)
        if r and r.get("lord"):
            out["jyotish." + kind] = r["lord"]
            if kind == "pratyantardasha":
                out["jyotish.pratyantardasha_window"] = [r.get("start"), r.get("end")]
    segs = values.get("jyotish.saturn.transits")
    if segs:
        ph = saturn_phase(segs, d)
        out["jyotish.sade_sati_phase"] = ph if ph in SADE_SATI else "none"
        out["jyotish.dhaiya"] = ph if ph in DHAIYA else "none"
    return out


def work_out(essence, as_of=None):
    """Every reading of the Jyotish take its essence allows: {key: value}. A reading whose inputs are missing
    is left out. as_of: the date the running periods are read for (the take's own reference date when None)."""
    from . import jyotish as engine
    v = essence.values or {}
    out = {}
    asc, moon = _lon(v.get("jyotish.positions.Asc")), _lon(v.get("jyotish.positions.Moon"))
    signs = engine.chart_signs(moon, asc)
    out.update({"jyotish." + k: s for k, s in signs.items()})
    rahu = v.get("jyotish.positions.RahuMean")
    if _lon(rahu) is not None:
        out["jyotish.positions.KetuMean"] = engine.ketu_position(rahu)
    lat = _latitude(essence)
    mc, ramc, obl = v.get("jyotish.frame.mc"), v.get("jyotish.frame.ramc"), v.get("jyotish.frame.obliquity")
    aya = v.get("jyotish.ayanamsa_deg")
    if None not in (asc, mc, ramc, obl, aya, lat):
        fr = engine.frame(asc, mc, ramc, obl, aya, lat)
        out["jyotish.frame.asc_azimuth"] = fr["asc_azimuth_deg"]
        out["jyotish.frame.ecliptic_tilt"] = fr["ecliptic_tilt_deg"]
    segs = v.get("jyotish.saturn.transits")
    if isinstance(segs, list):
        out["jyotish.saturn.sade_sati_cycles"] = engine.sade_sati_cycles(segs)
    # The running periods: a take that stores them (every take written while the engine's ingest stores them)
    # is read as stored and re-dated by the opening's last step (reread), as the as-of reader did before; one
    # that stores none has them worked out here for its own reference date, as the engine stored them, and the
    # same last step re-dates them for the as-of date. So the pratyantardasha window stays the one of the
    # reference date, as today: jyotish_at re-reads the lords and Saturn's phase, not the window.
    ref = reference_date(essence.take, essence.extra)
    d = ref or (to_date(as_of) if as_of else None)
    if d is not None and not any(k in v for k in DATED):
        out.update(running(v, d, engine_day=ref is not None))
    return out
