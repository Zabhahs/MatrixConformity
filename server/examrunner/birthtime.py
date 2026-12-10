"""Birth time: the local clock at the birth place -> UTC, with the offset that was applied.

The reading comes from the tz database (zoneinfo). When the `tzdata` package is installed
(server/requirements.txt pins it) its data is used rather than the system's, so every machine
reads historic offsets (war time, old zone rules) the same way. The tz logic itself is the Jyotish
engine's (`jyotish.jyotish.resolve_local`), so the server and the engine agree on what is
ambiguous or non-existent.

- One reading: offset_source "tzdb".
- Clocks moved back (the time occurred twice): AmbiguousTime with both candidates, unless the
  caller picks one (`fold` 0 = the earlier, 1 = the later) -> offset_source "tzdb_fold".
- Clocks moved forward (the time never showed on a clock): read with the offset in force before
  the change, which is the clock time `shifted_time`; flagged `time_check: "nonexistent"`.
- `utc_offset` ("+05:30", "UTC-08:00") overrides the tz database: offset_source "manual".
"""
import datetime as dt
import zoneinfo

try:
    import tzdata  # noqa: F401
    zoneinfo.reset_tzpath(to=[])
    zoneinfo.ZoneInfo.clear_cache()
    TZDATA = "tzdata %s" % getattr(tzdata, "IANA_VERSION", getattr(tzdata, "__version__", "?"))
except ImportError:
    TZDATA = "system"

from jyotish.jyotish import parse_tz, resolve_local  # noqa: E402  (modules/ is on sys.path)

class BirthTimeError(ValueError):
    pass


class AmbiguousTime(BirthTimeError):
    def __init__(self, local, tz, candidates):
        super().__init__("%s occurs twice in %s (clocks were moved back): choose one" % (local, tz))
        self.candidates = candidates


def fmt_offset(off):
    m = int(off.total_seconds()) // 60
    return "%s%02d:%02d" % ("-" if m < 0 else "+", abs(m) // 60, abs(m) % 60)


def parse_offset(s):
    try:
        z = parse_tz(str(s))
    except Exception:
        z = None
    if not isinstance(z, dt.timezone):
        raise BirthTimeError("utc_offset: +HH:MM or -HH:MM, e.g. +05:30 (got %r)" % s)
    return z.utcoffset(None)


def check_zone(tz):
    """An IANA zone or a UTC offset (UTC+05:30), as the engines take it; BirthTimeError otherwise."""
    try:
        parse_tz(str(tz))
    except Exception:
        raise BirthTimeError("tz: an IANA time zone such as Europe/Paris, or a UTC offset such as UTC+05:30 (got %r)" % tz)
    return tz


def _iso(utc):
    return utc.strftime("%Y-%m-%dT%H:%MZ")


def _cand(c):
    return {"fold": c["fold"], "utc": _iso(c["utc"]), "utc_offset": fmt_offset(c["offset"])}


def to_utc(date, time, tz, utc_offset=None, fold=None):
    """date "YYYY-MM-DD", time "HH:MM" (local clock), tz an IANA zone. Returns
    {utc, utc_offset, offset_source, time_check, shifted_time?, candidates?, tzdata}."""
    naive = dt.datetime.strptime("%s %s" % (date, time), "%Y-%m-%d %H:%M")
    if utc_offset not in (None, ""):
        off = parse_offset(utc_offset)
        return {"utc": _iso(naive - off), "utc_offset": fmt_offset(off), "offset_source": "manual",
                "time_check": "manual", "tzdata": TZDATA}
    try:
        zone = parse_tz(tz)
    except Exception:
        raise BirthTimeError("unknown time zone %r" % tz)
    res = resolve_local(naive, zone)
    out = {"tzdata": TZDATA}
    if res["status"] == "ok":
        c = res["candidates"][0]
        out.update(offset_source="tzdb", time_check="ok")
    elif res["status"] == "ambiguous":
        cands = [_cand(c) for c in res["candidates"]]
        if fold not in (0, 1):
            raise AmbiguousTime("%s %s" % (date, time), tz, cands)
        c = next(x for x in res["candidates"] if x["fold"] == fold)
        out.update(offset_source="tzdb_fold", time_check="ambiguous", candidates=cands)
    else:  # nonexistent: the offset before the change, i.e. the clock time moved on by the gap
        c = res["candidates"][0]
        out.update(offset_source="tzdb", time_check="nonexistent", shifted_time=res["shifted_local"].strftime("%H:%M"),
                   shifted_date=res["shifted_local"].strftime("%Y-%m-%d"),
                   candidates=[_cand(x) for x in res["candidates"]])
    out.update(utc=_iso(c["utc"]), utc_offset=fmt_offset(c["offset"]))
    return out


def engine_tz(tz, conv):
    """The --tz the Jyotish engine needs for this reading: the IANA zone when the tz database gives
    one plain reading, else the fixed offset that was applied (the engine refuses an ambiguous or
    non-existent local time in an IANA zone)."""
    if conv.get("offset_source") == "tzdb" and conv.get("time_check") == "ok":
        return tz
    return "UTC" + conv["utc_offset"]
