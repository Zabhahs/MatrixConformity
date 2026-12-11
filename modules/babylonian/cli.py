"""Command line: python -m babylonian chart --date YYYY-MM-DD [--time HH:MM] [--tz ZONE] [--lat X --lon Y]
    [--name N] [--drv PATH] [--ephe DIR] [--out f.json]

Without a built driver, --drv babylonian/stub/drv_stub.py replays driver output recorded from a real
build for the test charts (stub/fixtures.json).
"""
import argparse, json, os, sys
from datetime import date, datetime, timedelta, timezone

from jyotish.jyotish import parse_tz, resolve_local
from babylonian.engine import chart

HERE = os.path.dirname(os.path.abspath(__file__))


def local_to_utc(naive, tz, what, ap):
    res = resolve_local(naive, tz)
    if res["status"] == "nonexistent" and what == "time":
        ap.error(f"--time {naive:%H:%M} does not exist on {naive:%Y-%m-%d} in this zone (clocks were moved forward); "
                 "give --tz as the UTC offset in force, e.g. UTC+02:00")
    if res["status"] == "ambiguous" and what == "time":
        ap.error(f"--time {naive:%H:%M} occurs twice on {naive:%Y-%m-%d} in this zone (clocks were moved back); "
                 "give --tz as the UTC offset that was in force")
    return res["candidates"][0]["utc"]


def prepare(A, ap):
    """The birth as the engine takes it (engine.chart)."""
    try:
        d = date.fromisoformat(A.date)
    except ValueError:
        ap.error(f"--date {A.date!r} must be YYYY-MM-DD")
    if (A.lat is None) != (A.lon is None):
        ap.error("--lat and --lon go together")
    place = A.lat is not None
    tz = None
    if A.tz:
        try:
            tz = parse_tz(A.tz)
        except Exception:
            ap.error(f"--tz {A.tz!r} is neither an IANA time zone nor a UTC offset such as UTC+05:30")
    elif place:  # local mean time of the longitude
        tz = timezone(timedelta(hours=A.lon / 15))
    if A.time and tz is None:
        ap.error("--time needs --tz, or --lat and --lon (local mean time)")
    t = None
    if A.time:
        try:
            t = datetime.strptime(A.time, "%H:%M").time()
        except ValueError:
            ap.error(f"--time {A.time!r} must be HH:MM")
    level = "full" if (t and place) else "date_place" if place else "date"
    midnight = datetime.combine(d, datetime.min.time())
    day0 = local_to_utc(midnight, tz, "day", ap) if tz else None
    if t:
        utc = local_to_utc(datetime.combine(d, t), tz, "time", ap)
        reading, window = utc, (utc, utc)
    elif tz:
        reading = local_to_utc(midnight + timedelta(hours=12), tz, "day", ap)
        window = (day0, local_to_utc(midnight + timedelta(days=1), tz, "day", ap))
    else:  # the civil date anywhere on Earth: 00:00 at UTC+14 to 24:00 at UTC-12
        reading = midnight + timedelta(hours=12)
        window = (midnight - timedelta(hours=14), midnight + timedelta(days=1, hours=12))
    return {"level": level, "name": A.name, "date": A.date, "time": A.time, "tz": A.tz, "lat": A.lat, "lon": A.lon,
            "reading": reading, "window": window, "day0": day0, "utc": utc if t else None,
            "label_date": d.toordinal() + 1721425, "items": 1 + place + bool(t)}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m babylonian", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("chart", help="the Babylonian reading of a birth")
    c.add_argument("--date", required=True, help="birth date, YYYY-MM-DD (local civil date)")
    c.add_argument("--time", help="local clock time HH:MM (needs --tz, or --lat/--lon for local mean time)")
    c.add_argument("--tz", help="IANA zone, e.g. America/Los_Angeles, or a UTC offset such as UTC+05:30")
    c.add_argument("--lat", type=float); c.add_argument("--lon", type=float, help="east positive")
    c.add_argument("--name", default="native")
    c.add_argument("--drv", default=os.path.join(HERE, "build", "drv_bab"))
    c.add_argument("--ephe", default=os.path.join(HERE, "..", "astrofait"),
                   help="directory holding the Swiss Ephemeris .se1 files (default: modules/astrofait)")
    c.add_argument("--out", help="write the full result as JSON to this path")
    A = ap.parse_args(argv)
    b = prepare(A, c)

    def run(*a):
        cmd = [A.drv, A.ephe, *a]
        if A.drv.endswith(".py"):
            cmd = [sys.executable] + cmd
        return __import__("subprocess").run(cmd, capture_output=True, text=True, check=True).stdout
    r = chart(b, run)
    if A.out:
        with open(A.out, "w", encoding="utf-8") as f:
            json.dump(r, f, indent=1, ensure_ascii=False)
    cal = r["calendar"]
    print(f"{r['name']} {r['birth']['date']} | {r['input_level']} | {r['zodiac']['name']}, ayanamsa {r['zodiac']['ayanamsa_deg']}")
    md = lambda c: f"{c['month']}{' II' if c['intercalary'] else ''} {c['day']}"
    print(f" S.E. {cal['se_year']} {md(cal)} (day from sunset, {cal['computed_at']})"
          + (f"  (window: {' -> '.join(md(d) for d in cal['dates'])})" if cal.get("day_uncertain") else ""))
    for n, p in r["positions"].items():
        print(f"  {n.ljust(8)} {p['sign'].ljust(9)} {p['deg']:7.3f}{' R' if p['retro'] else ''}"
              + (f"  (window: {' -> '.join(p['signs'])})" if p["sign_uncertain"] else ""))
    print(" visibility:", ", ".join(f"{n} {v['status']}" + (f" ({v['event']})" if v["event"] else "") for n, v in r["visibility"].items()))
    print(" eclipses:", "; ".join(f"{e['kind']} {e['type']} {e['utc'][:10]} {e['month']} -> {e['land']}" for e in r["eclipses"]))
    print(" omens:", ", ".join(o["id"] for o in r["omens"]))
    return r
