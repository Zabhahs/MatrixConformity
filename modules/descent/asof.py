"""As-of readers the gather calls when its date differs from the snapshot's.

Each station that can re-date its own values registers a reader here. Only Jyotish has one: the
running periods and Saturn status for another date are read from the engine's own lists
(`jyotish.periods.*`, `jyotish.saturn.*`), so values descend already dated (docs/audit/architecture-council/resolution.md
section 2.3, gather step 1).

The resolution places this reader on the station side (`modules/jyotish`, `at(values, extra,
as_of)`); it sits here until the Jyotish module takes it over (proposed).
"""
from datetime import date, datetime, timedelta

SADE_SATI = ("rising (12th)", "peak (1st)", "setting (2nd)")
DHAIYA = ("dhaiya (4th)", "dhaiya (8th)")
# Vimshottari order and years (modules/jyotish/jyotish.py SEQ, YR): sub-periods of a period the engine's
# lists do not cover are laid out from it in proportion, as the engine does.
VIMSHOTTARI = (("Ketu", 7), ("Venus", 20), ("Sun", 6), ("Moon", 10), ("Mars", 7), ("Rahu", 18), ("Jupiter", 16),
               ("Saturn", 19), ("Mercury", 17))
YEAR_DAYS = 365.25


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
    return rows


def _true_start(row):
    """A mahadasha's start before it was cut at the birth: its end less its years (the first one in the
    engine's list starts at the birth, not at its own start)."""
    years = dict(VIMSHOTTARI).get(row.get("lord"))
    end = to_date(row.get("end"))
    return (end - timedelta(days=round(years * YEAR_DAYS))) if years and end else to_date(row.get("start"))


def period_lists(extra, as_of, values=None):
    """{mahadasha, antardasha, pratyantardasha: rows} that hold as_of: the engine's lists, with the
    sub-periods laid out from the period holding the date where the engine's lists do not cover it.
    The one place the running periods are re-dated: jyotish_at() and the insights' timing windows
    (insights/profile.py Snapshot.window) both read it (docs/audit/data-chain/review.md 3).
    values: when given, a sub-period list is laid out only for a key it holds."""
    d = to_date(as_of)
    ads, pds = extra.get("antardashas_in_current_md"), extra.get("pratyantardashas_in_current_ad")
    _, md = containing(extra.get("mahadashas"), d)
    if md and (values is None or "jyotish.antardasha" in values) and containing(ads, d)[1] is None:
        ads = subperiods(md["lord"], _true_start(md), to_date(md["end"]))
    _, ad = containing(ads, d)
    if ad and (values is None or "jyotish.pratyantardasha" in values) and containing(pds, d)[1] is None:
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
        _, r = containing(segs, d)
        ph = r.get("phase") if r else "none"
        out["jyotish.sade_sati_phase"] = ph if ph in SADE_SATI else "none"
        out["jyotish.dhaiya"] = ph if ph in DHAIYA else "none"
        notes.append("Saturn status read for %s from saturn_transits: %s" % (d, ph))
    elif out.get("jyotish.sade_sati_phase") not in (None, "none") and extra.get("sade_sati_cycles"):
        _, r = containing(extra["sade_sati_cycles"], d)
        if r is None:
            out["jyotish.sade_sati_phase"] = "none"
            notes.append("jyotish.sade_sati_phase set to none for %s: no Sade Sati cycle holds that date" % d)
    return out, notes


# namespace -> reader(values, as_of) -> (values, notes)
READERS = {"jyotish": jyotish_at}
