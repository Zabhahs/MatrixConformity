"""As-of readers the gather calls when its date differs from the snapshot's.

Each station that can re-date its own values registers a reader here. Only Jyotish has one: the
running periods and Saturn status for another date are read from the engine's own lists
(`jyotish.extra.*`), so values descend already dated (docs/audit/architecture-council/resolution.md
section 2.3, gather step 1).

The resolution places this reader on the station side (`modules/jyotish`, `at(values, extra,
as_of)`); it sits here until the Jyotish module takes it over (proposed).
"""
from datetime import date, datetime

SADE_SATI = ("rising (12th)", "peak (1st)", "setting (2nd)")
DHAIYA = ("dhaiya (4th)", "dhaiya (8th)")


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


def jyotish_at(values, extra, as_of):
    """Jyotish values re-read for as_of from the engine's period lists.

    values: the jyotish.* keys; extra: the engine block (modules.jyotish.extra).
    Returns (new values, notes). Values the lists do not cover are left as they are."""
    d = to_date(as_of)
    out, notes = dict(values), []
    lists = {"mahadasha": extra.get("mahadashas"), "antardasha": extra.get("antardashas_in_current_md"),
             "pratyantardasha": extra.get("pratyantardashas_in_current_ad")}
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


# namespace -> reader(values, extra, as_of) -> (values, notes)
READERS = {"jyotish": jyotish_at}
