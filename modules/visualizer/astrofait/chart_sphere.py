"""The subject's own chart sphere for the armillary, the dome of the firmament (scene.armillary).

Runs a headless Astrolog built from modules/astrofait (build.sh) for one birth, the same way
render.sh draws the engine's example chart: the chart sphere as a Daedalus wireframe (`-XX -X3`),
sidereal Lahiri (`-s Lahiri`), whole-sign houses (`-c 14`), the seven grahas and the mean nodes
(`-R0 Sun Moon Mercury Venus Mars Jupiter Saturn Node South`), plus the Ascendant and Midheaven
markers that the converter aligns and checks with. A second, text run of the same chart gives
Astrolog's own sidereal longitudes (`-sd =b0`, to 1e-7 degree) for the ecliptic fit. The wireframe
is converted by dw2json.convert() into the sphere object: the shape of sphere.sample.json, in the
visualizer's frame (+y up, east -z, south +x; unit sphere), coordinates to 4 decimals. Every sphere
carries `glyphs`: Astrolog's own sign and object glyphs as polylines (glyphs.json, made by glyphs.py
from the turtle strings in modules/astrofait/xdata.cpp), keyed by sign number and by objects[].name.

The birth moment is given to Astrolog in UTC (`-qb M D Y HH:MM:SS 0 0`, standard time, zone 0), so
the time zone rules are applied once, here (or by the caller, who passes `utc`), and Astrolog's
own zone and daylight defaults never enter. Astrolog runs in the ephemeris directory
(modules/astrofait), where it finds the .se1 files and its astrolog.as settings, as in render.sh.

Results are cached on disk, one JSON file per birth: the file name is the SHA-256 of the UTC
moment, the place and the chart arguments, so the same birth is computed once. A birth that cannot
be computed (no birth time, no Astrolog configured, Astrolog failing) gives None; failures are
logged (stage `astrofait.sphere`, without the birth data) and never raised.

    from visualizer.astrofait import chart_sphere
    chart_sphere.compute(date="1990-01-01", time="12:00", tz="America/Los_Angeles", lat=47.6, lon=-122.3,
                         astrolog="modules/visualizer/astrofait/build/astrolog", cache_dir="/data/spheres")

    python -m visualizer.astrofait.chart_sphere --date 1990-01-01 --time 12:00 --tz America/Los_Angeles \\
        --lat 47.6 --lon -122.3 -o sphere.json          (from modules/)

Environment: MC_ASTROLOG (the binary; unset: no sphere), MC_ASTROLOG_EPHE (default modules/astrofait).
docs/visualizer/astrofait-render.md, section 5.
"""
import argparse
import copy
import datetime as dt
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time as _time

import mclog

try:
    from . import dw2json, glyphs
except ImportError:  # run as a plain script
    import dw2json
    import glyphs

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DEFAULT_EPHE = os.path.join(REPO, "modules", "astrofait")
DEFAULT_BUILD = os.path.join(HERE, "build", "astrolog")
STAGE = "astrofait.sphere"

# Chart conventions (render.sh, the Jyotish engine): sidereal Lahiri, whole signs, grahas and mean nodes.
CHART_FLAGS = ["-s", "Lahiri", "-c", "14"]
OBJECTS = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Node", "South", "Ascendant", "Midheaven"]
NAMES = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Rahu", "Ketu", "Asc", "MC"]
FORMAT = 3  # part of the cache key: raise it when the converter's output changes (2: glyphs; 3: ecliptic fitted from the zodiac circle)
_OFFSET = re.compile(r"^(?:UTC|GMT)?\s*([+-])(\d{1,2}):?(\d{2})$")
_TEXT_ROW = re.compile(r"^\s*([A-Za-z][A-Za-z ]{0,3}):\s+(-?\d+\.\d+)\s+(?:R\s+)?([+-]\d+\.\d+)")


class SphereError(Exception):
    """The chart sphere could not be computed (message free of birth data)."""


def default_astrolog():
    """MC_ASTROLOG, or None (no sphere)."""
    return os.environ.get("MC_ASTROLOG") or None


def default_ephe():
    return os.environ.get("MC_ASTROLOG_EPHE") or DEFAULT_EPHE


def birth_utc(date=None, time=None, tz=None, utc=None):
    """The birth moment as a naive UTC datetime: `utc` (YYYY-MM-DDTHH:MM[:SS][Z]) when given, else the
    local date and time at an IANA zone or a fixed offset (UTC+05:30, -08:00). None without a time."""
    if utc:
        s = str(utc).strip().rstrip("Zz")
        try:
            return dt.datetime.fromisoformat(s).replace(tzinfo=None)
        except ValueError:
            raise SphereError("birth utc is not YYYY-MM-DDTHH:MM[:SS]Z")
    if not time:
        return None
    try:
        local = dt.datetime.fromisoformat("%sT%s" % (date, time))
    except (TypeError, ValueError):
        raise SphereError("birth date or time is not YYYY-MM-DD and HH:MM")
    m = _OFFSET.match(str(tz or "").strip())
    if m:
        off = dt.timedelta(hours=int(m.group(2)), minutes=int(m.group(3)))
        return local - off if m.group(1) == "+" else local + off
    try:
        from zoneinfo import ZoneInfo
        zone = ZoneInfo(str(tz))
    except Exception:
        raise SphereError("birth time zone is not an IANA zone or a UTC offset")
    return local.replace(tzinfo=zone).astimezone(dt.timezone.utc).replace(tzinfo=None)


def chart_args(utc, lat, lon):
    """Astrolog's arguments for the chart at a UTC moment and place (east and north positive)."""
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise SphereError("birth latitude or longitude out of range")
    place = ["%.6f%s" % (abs(lon), "E" if lon >= 0 else "W"), "%.6f%s" % (abs(lat), "N" if lat >= 0 else "S")]
    return (["-qb", str(utc.month), str(utc.day), str(utc.year), utc.strftime("%H:%M:%S"), "0", "0"] + place
            + CHART_FLAGS + ["-R0"] + OBJECTS)


def cache_key(utc, lat, lon):
    """SHA-256 of the birth data and the chart arguments (the cache file name)."""
    doc = {"format": FORMAT, "utc": utc.isoformat(), "lat": round(float(lat), 6), "lon": round(float(lon), 6),
           "args": CHART_FLAGS + OBJECTS}
    return hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()


def _run(astrolog, ephe, args, timeout):
    try:
        p = subprocess.run([astrolog] + args, cwd=ephe, capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise SphereError("Astrolog did not finish in %ss" % timeout)
    except OSError as e:
        raise SphereError("Astrolog could not be started: %s" % e.strerror)
    if p.returncode != 0:
        raise SphereError("Astrolog exited with status %d" % p.returncode)
    return p.stdout


def longitudes(text):
    """Astrolog's text chart with -sd =b0 -> {name: sidereal longitude} for NAMES, in object order."""
    rows = []
    for line in text.splitlines():
        m = _TEXT_ROW.match(line)
        if m:
            rows.append(float(m.group(2)))
        if len(rows) == len(NAMES):
            break
    if len(rows) != len(NAMES):
        raise SphereError("Astrolog's text chart gave %d positions, expected %d" % (len(rows), len(NAMES)))
    return dict(zip(NAMES, rows))


def run_astrolog(utc, lat, lon, astrolog, ephe=None, timeout=30):
    """Run Astrolog for the chart: -> the sphere object (dw2json.convert). Raises SphereError."""
    ephe = os.path.abspath(ephe or default_ephe())
    # Astrolog runs in the ephemeris directory: a relative path to it is taken from here, a bare name from PATH
    astrolog = os.path.abspath(astrolog) if os.sep in astrolog else (shutil.which(astrolog) or astrolog)
    if not os.path.isfile(os.path.join(ephe, "sepl_18.se1")):
        raise SphereError("no Swiss Ephemeris files (sepl_18.se1) in the ephemeris directory")
    args = chart_args(utc, lat, lon)
    lons = longitudes(_run(astrolog, ephe, args + ["-sd", "=b0"], timeout))
    with tempfile.TemporaryDirectory(prefix="mc-sphere-") as d:
        dw = os.path.join(d, "sphere.dw")
        _run(astrolog, ephe, args + ["-XX", "-X3", "-Xo", dw], timeout)
        if not os.path.isfile(dw):
            raise SphereError("Astrolog wrote no wireframe")
        with open(dw, encoding="ascii", errors="replace") as f:
            text = f.read()
    try:
        out = dw2json.convert(dw2json.parse_text(text), NAMES, lons=lons, lat=lat)
    except (ValueError, IndexError, ZeroDivisionError) as e:
        raise SphereError("wireframe conversion failed: %s" % e)
    if not out.get("ecliptic"):
        raise SphereError("the ecliptic could not be fitted")
    try:
        out["glyphs"] = copy.deepcopy(glyphs.load())
    except (OSError, ValueError) as e:
        raise SphereError("glyphs.json could not be read: %s" % e)
    return out


def _read_cache(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        return None  # a damaged file is recomputed and replaced


def _write_cache(path, obj):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".sphere-", suffix=".tmp", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, separators=(",", ":"))
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def compute(date=None, time=None, tz=None, lat=None, lon=None, utc=None, astrolog=None, ephe=None,
            cache_dir=None, timeout=30):
    """The chart sphere for a birth, or None when it cannot be computed (logged, never raised).

    date / time / tz: the local birth date (YYYY-MM-DD), clock time (HH:MM) and IANA zone or UTC offset;
    `utc` (YYYY-MM-DDTHH:MMZ), when known, is used instead of them. lat / lon: degrees, north and east
    positive. astrolog: the binary (None: MC_ASTROLOG; "": none, only the cache answers); ephe: the ephemeris directory (default
    MC_ASTROLOG_EPHE, else modules/astrofait); cache_dir: where computed spheres are kept (None: no cache)."""
    t0 = _time.perf_counter()

    def log(level, **fields):
        mclog.emit(STAGE, level, duration_ms=round((_time.perf_counter() - t0) * 1000, 2), **fields)

    try:
        when = birth_utc(date, time, tz, utc)
        if when is None:
            log(logging.INFO, status="no birth time")
            return None
        if lat is None or lon is None:
            log(logging.INFO, status="no birth place")
            return None
        lat, lon = float(lat), float(lon)
        key = cache_key(when, lat, lon)
        path = os.path.join(cache_dir, key + ".json") if cache_dir else None
        if path:
            hit = _read_cache(path)
            if isinstance(hit, dict) and hit.get("vertices") and hit.get("glyphs"):
                log(logging.INFO, status="cached")
                return hit
        if astrolog is None:
            astrolog = default_astrolog()
        if not astrolog:
            log(logging.INFO, status="not run: MC_ASTROLOG is not set")
            return None
        out = run_astrolog(when, lat, lon, astrolog, ephe, timeout)
        if path:
            try:
                _write_cache(path, out)
            except OSError as e:
                log(logging.WARNING, status="computed", warnings=["cache not written: %s" % e.strerror])
                return out
        log(logging.INFO, status="computed", out={"vertices": len(out["vertices"]), "objects": len(out["objects"])})
        return out
    except SphereError as e:
        log(logging.WARNING, status="failed", error="SphereError: %s" % mclog.scrub(e))
        return None
    except Exception as e:  # never let the scene fail on the armillary
        log(logging.WARNING, status="failed", error="%s: %s" % (type(e).__name__, mclog.scrub(e)))
        return None


def for_birth(birth, **kw):
    """compute() from a birth record: {date, time, tz, lat, lon, utc?} (the server's birth row)."""
    if not birth:
        return None
    return compute(date=birth.get("date"), time=birth.get("time"), tz=birth.get("tz"), lat=birth.get("lat"),
                   lon=birth.get("lon"), utc=birth.get("utc"), **kw)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m visualizer.astrofait.chart_sphere",
                                 description="The chart sphere for one birth (scene.armillary).")
    ap.add_argument("--date", required=True, help="YYYY-MM-DD, local")
    ap.add_argument("--time", required=True, help="HH:MM, local clock at the birth place")
    ap.add_argument("--tz", required=True, help="IANA zone (America/Los_Angeles) or UTC offset (UTC-08:00)")
    ap.add_argument("--lat", type=float, required=True, help="degrees, north positive")
    ap.add_argument("--lon", type=float, required=True, help="degrees, east positive")
    ap.add_argument("--astrolog", default=None,
                    help="the headless binary (default: MC_ASTROLOG, else build/astrolog beside this file)")
    ap.add_argument("--ephe", default=None, help="ephemeris directory (default: MC_ASTROLOG_EPHE, else modules/astrofait)")
    ap.add_argument("--cache", default=None, help="cache directory (default: none)")
    ap.add_argument("-o", "--out", default=None, help="write here (default stdout)")
    a = ap.parse_args(argv)
    astrolog = a.astrolog or default_astrolog() or (DEFAULT_BUILD if os.path.isfile(DEFAULT_BUILD) else None)
    if not astrolog:
        sys.stderr.write("no Astrolog binary: run build.sh, or give --astrolog or MC_ASTROLOG\n")
        return 2
    try:
        when = birth_utc(a.date, a.time, a.tz)
        out = run_astrolog(when, a.lat, a.lon, astrolog, a.ephe)
    except SphereError as e:
        sys.stderr.write("chart_sphere: %s\n" % e)
        return 1
    if a.cache:
        _write_cache(os.path.join(a.cache, cache_key(when, a.lat, a.lon) + ".json"), out)
    if a.out:
        dw2json.write(out, a.out)
    else:
        sys.stdout.write(json.dumps(out, separators=(",", ":")) + "\n")
    sys.stderr.write("\n".join(dw2json.summary(out, name="sphere")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
