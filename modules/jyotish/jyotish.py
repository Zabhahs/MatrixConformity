"""Jyotish engine: sidereal chart, Vimshottari Mahadasha / Antardasha / Pratyantardasha, Sade Sati.

Positions come from the Swiss Ephemeris sources and data files in AstroFAIT (see build.sh).

Example:
  ./build.sh ../../../astrofait
  python3 jyotish.py --ephe ../../../astrofait --name A --local "1990-01-01 12:00" \
      --tz America/Los_Angeles --lat 47.6 --lon -122.3

Without an AstroFAIT build, --drv stub/drv_stub.py replays recorded driver output for the
charts in stub/fixtures.json (used by the tests).
"""
try:
    import mclog
except ImportError:  # run from outside modules/ (mclog.py lives there)
    import os as _os, sys as _sys
    _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
    import mclog
import argparse, json, os, re, subprocess
from datetime import datetime, timedelta, timezone
from math import asin, atan2, cos, degrees, radians, sin, tan
from zoneinfo import ZoneInfo

J2000 = datetime(2000, 1, 1, 12)
jd = lambda dt: 2451545.0 + (dt - J2000).total_seconds() / 86400
dt = lambda j: J2000 + timedelta(days=j - 2451545.0)
SIGNS = "Mesha Vrishabha Mithuna Karka Simha Kanya Tula Vrischika Dhanu Makara Kumbha Meena".split()
NAKS = ("Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha PurvaPhalguni "
        "UttaraPhalguni Hasta Chitra Swati Vishakha Anuradha Jyeshtha Mula PurvaAshadha UttaraAshadha "
        "Shravana Dhanishta Shatabhisha PurvaBhadrapada UttaraBhadrapada Revati").split()
SEQ = [("Ketu",7),("Venus",20),("Sun",6),("Moon",10),("Mars",7),("Rahu",18),("Jupiter",16),("Saturn",19),("Mercury",17)]
YR = 365.25
def fmt(lon): s = int(lon // 30); d = lon % 30; return f"{SIGNS[s]} {int(d):02d}°{int((d%1)*60):02d}'"
ANGLES = ("MC", "RAMC", "Obliquity", "Ayanamsa")  # driver lines that are angles, not chart points
def horizon(lon, beta, ayanamsa, obliquity, ramc, lat):
    """Altitude and azimuth (degrees; azimuth 0 = north, 90 = east) of the point at sidereal
    ecliptic longitude lon and ecliptic latitude beta, for the sky with this RAMC seen from lat."""
    lam, b, e, r, p = (radians(v) for v in (lon + ayanamsa, beta, obliquity, ramc, lat))
    ra = atan2(sin(lam) * cos(e) - tan(b) * sin(e), cos(lam))
    dec = asin(max(-1.0, min(1.0, sin(b) * cos(e) + cos(b) * sin(e) * sin(lam))))
    h = r - ra
    alt = asin(max(-1.0, min(1.0, sin(p) * sin(dec) + cos(p) * cos(dec) * cos(h))))
    az = atan2(-cos(dec) * sin(h), sin(dec) * cos(p) - cos(dec) * sin(p) * cos(h))
    return degrees(alt), degrees(az) % 360
def frame(asc, mc, ramc, obliquity, ayanamsa, lat):
    """The birth sky's horizon frame (docs/modules/jyotish.md, Frame).
    ecliptic_tilt_deg: altitude of the nonagesimal (the ecliptic point 90 deg before the Asc, the
    ecliptic's highest point), measured from the horizon point 90 deg clockwise of the Asc
    (south of the zenith for an Asc near east) over the zenith, 0..180."""
    hz = lambda l: horizon(l, 0.0, ayanamsa, obliquity, ramc, lat)
    asc_az = hz(asc)[1]; mc_alt, mc_az = hz(mc); n_alt, n_az = hz((asc - 90) % 360)
    # the nonagesimal lies in the vertical plane at right angles to the Asc direction
    side = cos(radians(n_az - (asc_az + 90)))  # +1 on the clockwise side of the Asc, -1 across the zenith
    tilt = n_alt if side >= 0 else 180 - n_alt
    return {"ramc_deg": round(ramc, 4), "mc_lon": round(mc, 4), "obliquity_deg": round(obliquity, 4),
            "asc_azimuth_deg": round(asc_az, 4),
            "mc_altitude_deg": round(mc_alt, 4), "mc_azimuth_deg": round(mc_az, 4),
            "ecliptic_tilt_deg": round(tilt, 4), "nonagesimal_lon": round((asc - 90) % 360, 4)}
RETRO_NEVER = ("RahuMean", "RahuTrue", "KetuMean", "Asc")
def position_fields(name, lon, speed):
    """One chart point's stored fields from its sidereal longitude and speed (the engine and
    jyotish.readings share this)."""
    return {"lon": round(lon, 4), "sign_pos": fmt(lon), "nakshatra": NAKS[int(lon // (360/27))],
            "pada": int((lon % (360/27)) // (360/108)) + 1, "retro": speed < 0 and name not in RETRO_NEVER}
def chart_signs(moon, asc):
    """lagna, moon_sign and janma_nakshatra from the Moon's and the ascendant's sidereal longitudes (either
    may be None: its readings are left out)."""
    out = {}
    if moon is not None:
        out["moon_sign"] = SIGNS[int(moon // 30)]
    if asc is not None:
        out["lagna"] = SIGNS[int(asc // 30)]
    if moon is not None:
        out["janma_nakshatra"] = NAKS[int(moon // (360 / 27))]
    return out
def ketu_position(rahu):
    """The mean Ketu's stored position from the mean Rahu's: 180 degrees on, its ecliptic latitude reversed."""
    p = position_fields("KetuMean", (rahu["lon"] + 180) % 360, 0)
    if rahu.get("lat") is not None:
        p["lat"] = -rahu["lat"] + 0.0
    return p
def sade_sati_cycles(segs):
    """The Sade Sati cycles from Saturn's transit segments: the three Sade Sati phases joined, gaps under
    400 days closed (dhaiya segments left out)."""
    cyc = []
    for s in [s for s in segs if "dhaiya" not in s["phase"]]:
        if cyc and (datetime.fromisoformat(s["start"]) - datetime.fromisoformat(cyc[-1]["end"])).days < 400: cyc[-1]["end"] = s["end"]
        else: cyc.append({"start": s["start"], "end": s["end"]})
    return cyc
def _readings():
    """modules/jyotish/readings.py: the package's module, or (this file run as a script) the file itself."""
    if __package__:
        from . import readings
        return readings
    import importlib.util
    spec = importlib.util.spec_from_file_location("jyotish_readings", os.path.join(os.path.dirname(os.path.abspath(__file__)), "readings.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod
@mclog.traced("jyotish.chart", arg=None)
def chart(name, utc, lat, lon, local, run, now):
    NOW = now
    d = lambda x: x.strftime("%Y-%m-%d")
    out = {"name": name, "birth_local": local, "birth_utc": utc.isoformat(), "lat": lat, "lon": lon, "ayanamsa": "Lahiri"}
    pos = {}
    for ln in run("pos", f"{jd(utc):.6f}", lat, lon).splitlines():
        f = ln.split()
        if len(f) != 5:
            raise SystemExit("error: the driver prints the old 4-column format; rebuild it with build.sh")
        n, l, b, sp, fl = f; pos[n] = (float(l), float(b), float(sp), int(fl))
    assert pos["Moon"][3] & 2, "not using Swiss ephemeris files"
    pos["KetuMean"] = ((pos["RahuMean"][0] + 180) % 360, -pos["RahuMean"][1], 0, 0)
    ang = {k: pos.pop(k)[0] for k in ANGLES}
    out["ayanamsa_deg"] = round(ang["Ayanamsa"], 4)
    out["frame"] = frame(pos["Asc"][0], ang["MC"], ang["RAMC"], ang["Obliquity"], ang["Ayanamsa"], lat)
    out["ecliptic_lat"] = {n: round(v[1], 4) + 0.0 for n, v in pos.items()}
    out["positions"] = {n: position_fields(n, v[0], v[2]) for n, v in pos.items()}
    moon = pos["Moon"][0]; span = 360 / 27; nk = int(moon // span); f = (moon % span) / span
    out.update(chart_signs(moon, pos["Asc"][0])); i0 = nk % 9
    start = utc - timedelta(days=f * SEQ[i0][1] * YR)
    out["dasha_balance_at_birth"] = f"{SEQ[i0][0]} {(1-f)*SEQ[i0][1]:.3f}y"
    if NOW < utc:
        raise SystemExit(f"error: as-of date {d(NOW)} is before the birth ({utc.isoformat()} UTC)")
    # the 120-year cycle repeats: list the nine of the first cycle, and more until the as-of date is covered
    mds = []; t = start; k = 0
    while k < 9 or t <= NOW:
        lord, y = SEQ[(i0 + k) % 9]; e = t + timedelta(days=y * YR); mds.append((lord, y, t, e, (i0 + k) % 9)); t = e; k += 1
    def subs(pi, s, total_days):
        r = []; t = s
        for k in range(9):
            lord, y = SEQ[(pi + k) % 9]; e = t + timedelta(days=total_days * y / 120); r.append((lord, t, e, (pi + k) % 9)); t = e
        return r
    out["mahadashas"] = [{"lord": l, "start": d(max(s, utc)), "end": d(e)} for l, y, s, e, _ in mds]
    # The running periods are picked from the day-rounded lists by the rule the passage uses to work them out
    # (jyotish/readings.py containing_engine), so the stored lists and the stored choice cannot disagree.
    R = _readings(); day = NOW.date()
    def running(rows, full, start, end):
        i, _ = R.containing_engine(rows, day)
        if i is not None:
            return full[i]
        return next(x for x in full if x[start] <= NOW < x[end])  # the as-of day is the birth day: no whole day before it
    md = running(out["mahadashas"], mds, 2, 3); ads = subs(md[4], md[2], md[1] * YR)
    ad = running([{"start": d(a[1]), "end": d(a[2])} for a in ads], ads, 1, 2)
    pds = subs(ad[3], ad[1], (ad[2] - ad[1]).total_seconds() / 86400)
    pd = running([{"start": d(p[1]), "end": d(p[2])} for p in pds], pds, 1, 2)
    out["current"] = {"as_of": d(NOW), "mahadasha": md[0], "antardasha": ad[0], "pratyantardasha": pd[0],
                      "label": f"{md[0]}–{ad[0]}–{pd[0]}", "pratyantardasha_window": [d(pd[1]), d(pd[2])]}
    out["antardashas_in_current_md"] = [{"lord": a[0], "start": d(a[1]), "end": d(a[2])} for a in ads]
    out["pratyantardashas_in_current_ad"] = [{"lord": p[0], "start": d(p[1]), "end": d(p[2])} for p in pds]
    # Sade Sati: Saturn in 12th / 1st / 2nd sign from natal Moon
    # scan 90 years from birth, and at least 5 years past the as-of date so the stay holding it is closed
    m = int(moon // 30); j0 = jd(utc); j1 = max(j0 + 90*YR, jd(NOW) + 5*YR)
    rows = run("sat", f"{j0:.2f}", f"{j1:.2f}", 1).splitlines()
    ph = {(m - 1) % 12: "rising (12th)", m: "peak (1st)", (m + 1) % 12: "setting (2nd)", (m + 3) % 12: "dhaiya (4th)", (m + 7) % 12: "dhaiya (8th)"}
    segs = []; cur = None
    for ln in rows:
        j, l = map(float, ln.split()); p = ph.get(int(l // 30))
        if p != cur:
            if cur: segs[-1]["end"] = d(dt(j))
            if p: segs.append({"phase": p, "start": d(dt(j)), "end": None})
            cur = p
    out["saturn_transits"] = segs
    out["sade_sati_cycles"] = sade_sati_cycles(segs)
    out["saturn_status_now"] = R.saturn_phase([s for s in segs if s["end"]], day)  # the passage's rule (readings.py)
    st = out["saturn_status_now"]
    out["profile"] = profile_keys(out)
    return out
# Engine fields that become profile keys in the namespace's own names (docs/modules/jyotish.md, Profile
# dimensions). Every reading of the chart is a key; what is left of the engine document (the birth input it
# ran on, the name) is provenance.
# The MC's altitude and azimuth, the nonagesimal's longitude and the dasha balance at birth are made from the
# values above and read by nothing downstream: not stored (docs/VISION.md, nineteenth statement).
FRAME_KEYS = {"ramc_deg": "ramc", "mc_lon": "mc", "obliquity_deg": "obliquity", "asc_azimuth_deg": "asc_azimuth",
              "ecliptic_tilt_deg": "ecliptic_tilt"}
LIST_KEYS = {"mahadashas": "jyotish.periods.mahadasha", "antardashas_in_current_md": "jyotish.periods.antardasha",
             "pratyantardashas_in_current_ad": "jyotish.periods.pratyantardasha",
             "saturn_transits": "jyotish.saturn.transits", "sade_sati_cycles": "jyotish.saturn.sade_sati_cycles"}
POSITION_FIELDS = ("lon", "sign_pos", "nakshatra", "pada", "retro")
# Engine fields held in no key: the birth input the engine ran on (subject.birth.* is its one store), the
# subject's name, and fields the keys above already hold (current, saturn_status_now, the plain ayanamsa name,
# which the observation records).
CONSUMED = ("profile", "positions", "lagna", "moon_sign", "janma_nakshatra", "name", "frame", "ecliptic_lat",
            "ayanamsa_deg", "dasha_balance_at_birth", "current", "saturn_status_now", "ayanamsa") + tuple(LIST_KEYS)
# The birth input the engine ran on, as its document repeats it. A take that points to the subject.birth observation
# keeps no copy of it in its side block (essence.md section 9, C3; X18 of docs/OPEN-ITEMS.md); a take without the
# pointer keeps it, and the readings fall back to it.
BIRTH_INPUT = ("birth_local", "birth_utc", "lat", "lon")
def profile_keys(out):
    """The profile keys of one engine document (also of one stored before every reading was a key; the
    descent reads such a take forward with this). Keys a document cannot give are left out."""
    st = out.get("saturn_status_now")
    cur = out.get("current") or {}
    p = {}
    for k, f in (("jyotish.lagna", "lagna"), ("jyotish.moon_sign", "moon_sign"), ("jyotish.janma_nakshatra", "janma_nakshatra")):
        if out.get(f) is not None:
            p[k] = out[f]
    lat = out.get("ecliptic_lat") or {}
    for n, v in (out.get("positions") or {}).items():
        if isinstance(v, dict):
            pos = {f: v[f] for f in POSITION_FIELDS if f in v}
            if v.get("lat") is not None or lat.get(n) is not None:
                pos["lat"] = v["lat"] if v.get("lat") is not None else lat[n]
            p[f"jyotish.positions.{n}"] = pos
    for k in ("mahadasha", "antardasha", "pratyantardasha"):
        if cur.get(k):
            p["jyotish." + k] = cur[k]
    if cur.get("pratyantardasha_window"):  # [start, end] of the pratyantardasha running on the engine's as-of
        p["jyotish.pratyantardasha_window"] = cur["pratyantardasha_window"]
    if st is not None:
        p["jyotish.sade_sati_phase"] = st if st in ("rising (12th)", "peak (1st)", "setting (2nd)") else "none"
        p["jyotish.dhaiya"] = st if "dhaiya" in st else "none"
    for f, name in FRAME_KEYS.items():
        if (out.get("frame") or {}).get(f) is not None:
            p["jyotish.frame." + name] = out["frame"][f]
    if out.get("ayanamsa_deg") is not None:
        p["jyotish.ayanamsa_deg"] = out["ayanamsa_deg"]
    for f, key in LIST_KEYS.items():
        if isinstance(out.get(f), list):
            p[key] = out[f]
    return p
UTC = ZoneInfo("UTC")
def parse_tz(name):
    """An IANA zone name, or a fixed UTC offset written UTC+05:30, UTC-8 or +05:30."""
    m = re.fullmatch(r"(?:UTC|GMT)?\s*([+-])(\d{1,2})(?::?(\d{2}))?", name.strip())
    if m:
        sign = -1 if m.group(1) == "-" else 1; h, mi = int(m.group(2)), int(m.group(3) or 0)
        if h > 14 or mi > 59:
            raise ValueError(f"UTC offset out of range: {name!r}")
        off = sign * timedelta(hours=h, minutes=mi)
        return timezone(off, "UTC" + ("+" if sign > 0 else "-") + f"{h:02d}:{mi:02d}")
    return ZoneInfo(name)
def resolve_local(naive, tz):
    """A local wall-clock time (naive datetime) at zone tz -> its UTC reading(s), from the tz database.
    status "ok": one candidate. "ambiguous": the clocks were moved back and the time occurred twice;
    two candidates, earlier (fold 0) first. "nonexistent": the clocks were moved forward over it;
    shifted_local is the wall time it is usually taken to mean (moved on by the gap) and the
    candidates are the readings under the offset before (fold 0) and after (fold 1) the change.
    Each candidate: {fold, utc (naive UTC datetime), offset (timedelta)}."""
    def cand(fold):
        loc = naive.replace(tzinfo=tz, fold=fold)
        return {"fold": fold, "utc": loc.astimezone(UTC).replace(tzinfo=None), "offset": loc.utcoffset()}
    a, b = cand(0), cand(1)
    if a["offset"] == b["offset"]:
        return {"status": "ok", "candidates": [a]}
    back = naive.replace(tzinfo=tz).astimezone(UTC).astimezone(tz).replace(tzinfo=None)
    if back != naive:
        return {"status": "nonexistent", "candidates": [a, b], "shifted_local": back}
    return {"status": "ambiguous", "candidates": sorted([a, b], key=lambda c: c["utc"])}
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ephe", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "astrofait"),
                    help="directory holding the Swiss Ephemeris .se1 files (default: modules/astrofait in this repo)")
    ap.add_argument("--drv", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "drv"))
    ap.add_argument("--name", default="native")
    ap.add_argument("--local", required=True, help='birth date and time, local clock: "YYYY-MM-DD HH:MM"')
    ap.add_argument("--tz", required=True, help="IANA time zone of the birth place, e.g. America/Los_Angeles, "
                    "or the fixed UTC offset in force, e.g. UTC+05:30")
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--lon", type=float, required=True, help="east positive")
    ap.add_argument("--asof", default=None, help="date the running periods are read for, YYYY-MM-DD (default today)")
    ap.add_argument("--out", default=None, help="write the full result as JSON to this path")
    A = ap.parse_args(argv)
    try:
        NOW = datetime.fromisoformat(A.asof) if A.asof else datetime.now(timezone.utc)
    except ValueError:
        ap.error(f"--asof {A.asof!r} is not an ISO date, e.g. 2026-12-10 or 2026-12-10T08:00+05:30")
    if NOW.tzinfo is not None:  # a given UTC offset: compare in UTC like the birth time
        NOW = NOW.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)
    def run(*a): return subprocess.run([A.drv, A.ephe, *map(str, a)], capture_output=True, text=True, check=True).stdout
    try:
        naive = datetime.strptime(A.local, "%Y-%m-%d %H:%M")
    except ValueError:
        ap.error(f'--local {A.local!r} must be "YYYY-MM-DD HH:MM"')
    try:
        TZ = parse_tz(A.tz)
    except Exception:
        ap.error(f"--tz {A.tz!r} is neither an IANA time zone nor a UTC offset such as UTC+05:30")
    hm = lambda off: "UTC{}{:02d}:{:02d}".format("-" if off < timedelta(0) else "+", *divmod(abs(int(off.total_seconds())) // 60, 60))
    res = resolve_local(naive, TZ)
    if res["status"] == "nonexistent":
        ap.error(f"--local {A.local} does not exist in {A.tz} (clocks were moved forward; read as "
                 f"{res['shifted_local']:%H:%M}); check the birth time, or give --tz as the UTC offset in force, "
                 f"e.g. {hm(res['candidates'][0]['offset'])}")
    if res["status"] == "ambiguous":
        c0, c1 = res["candidates"]
        ap.error(f"--local {A.local} occurs twice in {A.tz} (clocks were moved back; UTC offsets "
                 f"{hm(c0['offset'])} and {hm(c1['offset'])}); give --tz as the UTC offset that was in force")
    utc = res["candidates"][0]["utc"]
    r = chart(A.name, utc, A.lat, A.lon, f"{A.local} {A.tz}", run, NOW)
    if A.out:
        with open(A.out, "w", encoding="utf-8") as f:
            json.dump(r, f, indent=1)
    print(r["name"], r["birth_local"], "| Lahiri ayanamsa", r["ayanamsa_deg"])
    print(" lagna", r["lagna"], "| moon", r["moon_sign"], r["janma_nakshatra"], "| balance at birth", r["dasha_balance_at_birth"])
    for n, v in r["positions"].items():
        print("  ", n.ljust(9), v["sign_pos"].ljust(18), v["nakshatra"], "pada %d" % v["pada"], "R" if v["retro"] else "")
    print(" running:", r["current"]["label"], "as of", r["current"]["as_of"], r["current"]["pratyantardasha_window"])
    print(" sade sati cycles:", [(c["start"], c["end"]) for c in r["sade_sati_cycles"]], "| saturn now:", r["saturn_status_now"])
    fr = r["frame"]
    print(" frame: RAMC %.2f, MC %s at altitude %.1f, Asc azimuth %.1f, ecliptic tilt %.1f" % (
        fr["ramc_deg"], fmt(fr["mc_lon"]), fr["mc_altitude_deg"], fr["asc_azimuth_deg"], fr["ecliptic_tilt_deg"]))
    return r


if __name__ == "__main__":
    main()
