"""Verified birth time (docs/design/daily-loop-api.md section 3): the history of the birth record, how many
sources agree on the time, and what a new time changed in the chart, in words and dates."""
import datetime as dt

from babylonian.engine import moon_star
from insights.engine import date_words, exact_span
from jyotish.readings import to_date

from . import sky
from .db import dumps, loads

TIME_SOURCES = ("memory", "family", "birth_certificate", "hospital_record", "other_record", "unknown")
RECORD_SOURCES = ("birth_certificate", "hospital_record", "other_record")  # 5 minutes unless said (decision P8)
LEVEL = {"full": "date, time and place", "date_place": "date and place", "date": "date only"}


def time_sources(old, new, source):
    """2 when the previous time came from another source and agrees with the new one within the larger of the two
    uncertainties, else 1. old, new: birth records."""
    if not old.get("time") or source == "unknown" or old.get("time_source") in (None, "unknown", source):
        return 1
    if old.get("utc") and new.get("utc"):
        a, b = (dt.datetime.strptime(r["utc"], "%Y-%m-%dT%H:%MZ") for r in (old, new))
    else:
        a, b = (dt.datetime.strptime(r["time"], "%H:%M") for r in (old, new))
    within = max(old.get("time_uncertainty_min") or 0, new.get("time_uncertainty_min") or 0)
    return 2 if abs((a - b).total_seconds()) <= within * 60 else 1


# ---- history ---------------------------------------------------------------------------------
def supersede(app, aid, old, at):
    """The record being replaced, kept: closed at `at`, and written now when it is from before the history."""
    app.db.x("INSERT INTO birth_history(account_id, version, record, time_source, created_at, superseded_at) "
             "VALUES (?,?,?,?,?,?) ON CONFLICT (account_id, version) DO UPDATE SET superseded_at = excluded.superseded_at",
             (aid, old["version"], dumps(old), old.get("time_source"), old.get("updated_at") or at, at))


def keep(app, aid, record, at):
    app.db.x("INSERT INTO birth_history(account_id, version, record, time_source, created_at) VALUES (?,?,?,?,?) "
             "ON CONFLICT (account_id, version) DO UPDATE SET record = excluded.record, "
             "time_source = excluded.time_source, charts = NULL, created_at = excluded.created_at, superseded_at = NULL",
             (aid, record["version"], dumps(record), record["time_source"], at))


def keep_charts(app, aid, version, charts):
    app.db.x("UPDATE birth_history SET charts = ? WHERE account_id = ? AND version = ?", (dumps(charts), aid, version))


def charts_of(app, aid, version):
    row = app.db.one("SELECT charts FROM birth_history WHERE account_id = ? AND version = ?", (aid, version))
    return loads(row["charts"]) if row and row["charts"] else {}


def versions(app, aid, current):
    """The history, newest first. current: the birth record now, listed first even when no row holds it yet."""
    rows = [dict(loads(r["record"]), version=r["version"], created_at=r["created_at"], superseded_at=r["superseded_at"])
            for r in app.db.q("SELECT * FROM birth_history WHERE account_id = ? ORDER BY version DESC", (aid,))]
    if current and not (rows and rows[0]["version"] == current["version"]):
        rows.insert(0, dict(current, created_at=current.get("updated_at"), superseded_at=None))
    return [{k: r.get(k) for k in ("version", "time", "time_source", "time_uncertainty_min", "created_at",
                                   "superseded_at")} for r in rows]


# ---- what changed (progression.md section 5.2 step 6) ----------------------------------------
# Each fact is key -> (field, label, value, the words for a side that does not have it).
def _jyotish_facts(v, day):
    rows = v.get("jyotish.periods.mahadasha")
    if not rows:
        return {}
    out = {}

    def add(key, label, value, field=None):
        out[key] = (field or key, label, value, "not read")

    add("lagna", "Rising sign", sky._rashi(v["jyotish.lagna"]))
    add("moon_sign", "Moon sign", sky._rashi(v["jyotish.moon_sign"]))
    moon = v["jyotish.positions.Moon"]
    add("janma_nakshatra", "Birth nakshatra", "%s, pada %d" % (sky._spaced(moon["nakshatra"]), moon["pada"]))
    add("dasha_balance", "Period left at birth", "%s, %s" % (rows[0]["lord"], exact_span(rows[0]["start"], rows[0]["end"])))
    for i, r in enumerate(rows):  # matched by lord, so a shifted sequence compares like with like
        add("start " + r["lord"], "Start of the %s period" % r["lord"], r["start"], "mahadasha_%d" % (i + 1))
    add("end " + rows[-1]["lord"], "End of the %s period" % rows[-1]["lord"], rows[-1]["end"], "mahadasha_end")
    running = sky._periods(v, day)
    for level in ("mahadasha", "antardasha", "pratyantardasha") if running else ():
        p = running[level]
        add("running_" + level, "Running %s" % level,
            "%s, %s to %s" % (p["lord"], date_words(p["start"]), date_words(p["end"])))
    for n, c in enumerate(v.get("jyotish.saturn.sade_sati_cycles") or [], 1):
        add("sade_sati_%d" % n, "Sade Sati, cycle %d" % n,
            "%s to %s" % (date_words(c["start"]), date_words(c["end"])) if c.get("end")
            else "from %s" % date_words(c["start"]))
    return out


def _babylonian_facts(v, watch):
    level = v.get("babylonian.input_level")
    if not level:
        return {}
    out = {}

    def add(key, label, value, missing="not read"):
        out[key] = (key, label, value, missing)

    add("input_level", "Read from", LEVEL.get(level, level))
    add("babylonian_day", "Babylonian day", "%d %s, year %d of the Seleucid Era" % (
        v["babylonian.day"], sky._month(v["babylonian.month"], v.get("babylonian.calendar.intercalary")),
        v["babylonian.calendar.se_year"]))
    if watch:
        add("watch", "Watch", "the %s watch of the %s" % (watch["watch"], watch["part"]))
    if level == "full" and v.get("babylonian.normal_stars"):
        stars = v["babylonian.normal_stars"]
        add("moon_star", "The Moon by a Normal Star", sky.star_words(moon_star(v["babylonian.positions.Moon"], stars), stars))
    texts = {o["id"]: o["protasis"] for o in sky._data("omens.json")["omens"]}
    for oid in v.get("babylonian.omens") or []:
        add("omen_" + oid, "Omen: " + texts.get(oid, oid).rstrip(" :,"), "selected", "not selected")
    return out


def _diff(before, after):
    if not (before and after):  # no reading on one side: nothing to compare
        return []
    out = []
    for key in list(after) + [k for k in before if k not in after]:
        field, label, _, missing = after.get(key) or before[key]
        old, new = (side[key][2] if key in side else missing for side in (before, after))
        if old == new:
            continue
        entry = {"field": field, "label": label, "before": old, "after": new}
        if field.startswith("mahadasha_") and missing not in (old, new):
            entry["shift_days"] = (to_date(new) - to_date(old)).days
        out.append(entry)
    return out


def changes(before, after, day, watch_before=None, watch_after=None):
    """before, after: the profile's jyotish.* and babylonian.* values around the recalculation. day: the date the
    running periods are read for. The watch is not a profile value, so it comes with the readings' outcome."""
    if watch_before is None and before.get("babylonian.input_level") == "full":
        watch_after = None  # the earlier watch was not kept: it cannot be said to have changed
    return {"jyotish": _diff(_jyotish_facts(before, day), _jyotish_facts(after, day)),
            "babylonian": _diff(_babylonian_facts(before, watch_before), _babylonian_facts(after, watch_after))}
