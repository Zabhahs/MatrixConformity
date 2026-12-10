"""Jyotish engine: sidereal chart, Vimshottari Mahadasha / Antardasha / Pratyantardasha, Sade Sati.

Positions come from the Swiss Ephemeris sources and data files in AstroFAIT (see build.sh).

Example:
  ./build.sh ../../../astrofait
  python3 jyotish.py --ephe ../../../astrofait --name A --local "1990-01-01 12:00" \
      --tz America/Los_Angeles --lat 47.6 --lon -122.3
"""
import argparse, json, os, subprocess
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--ephe", required=True, help="directory holding the Swiss Ephemeris .se1 files (an AstroFAIT checkout)")
ap.add_argument("--drv", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "drv"))
ap.add_argument("--name", default="native")
ap.add_argument("--local", required=True, help='birth date and time, local clock: "YYYY-MM-DD HH:MM"')
ap.add_argument("--tz", required=True, help="IANA time zone of the birth place, e.g. America/Los_Angeles")
ap.add_argument("--lat", type=float, required=True)
ap.add_argument("--lon", type=float, required=True, help="east positive")
ap.add_argument("--asof", default=None, help="date the running periods are read for, YYYY-MM-DD (default today)")
ap.add_argument("--out", default=None, help="write the full result as JSON to this path")
A = ap.parse_args()
EPHE = A.ephe
NOW = datetime.fromisoformat(A.asof) if A.asof else datetime.utcnow()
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
def run(*a): return subprocess.run([A.drv, EPHE, *map(str, a)], capture_output=True, text=True, check=True).stdout
def chart(name, utc, lat, lon, local):
    out = {"name": name, "birth_local": local, "birth_utc": utc.isoformat(), "lat": lat, "lon": lon, "ayanamsa": "Lahiri"}
    pos = {}; 
    for ln in run("pos", f"{jd(utc):.6f}", lat, lon).splitlines():
        n, l, sp, fl = ln.split(); pos[n] = (float(l), float(sp), int(fl))
    assert pos["Moon"][2] & 2, "not using Swiss ephemeris files"
    pos["KetuMean"] = ((pos["RahuMean"][0] + 180) % 360, 0, 0)
    out["ayanamsa_deg"] = round(pos.pop("Ayanamsa")[0], 4)
    out["positions"] = {n: {"lon": round(v[0], 4), "sign_pos": fmt(v[0]), "nakshatra": NAKS[int(v[0] // (360/27))],
                            "pada": int((v[0] % (360/27)) // (360/108)) + 1, "retro": v[1] < 0 and n not in ("RahuMean","RahuTrue","KetuMean","Asc")}
                        for n, v in pos.items()}
    moon = pos["Moon"][0]; span = 360 / 27; nk = int(moon // span); f = (moon % span) / span
    out["moon_sign"] = SIGNS[int(moon // 30)]; out["lagna"] = SIGNS[int(pos["Asc"][0] // 30)]
    out["janma_nakshatra"] = NAKS[nk]; i0 = nk % 9
    start = utc - timedelta(days=f * SEQ[i0][1] * YR)
    out["dasha_balance_at_birth"] = f"{SEQ[i0][0]} {(1-f)*SEQ[i0][1]:.3f}y"
    mds = []; t = start
    for k in range(9):
        lord, y = SEQ[(i0 + k) % 9]; e = t + timedelta(days=y * YR); mds.append((lord, y, t, e, (i0 + k) % 9)); t = e
    def subs(pi, s, total_days):
        r = []; t = s
        for k in range(9):
            lord, y = SEQ[(pi + k) % 9]; e = t + timedelta(days=total_days * y / 120); r.append((lord, t, e, (pi + k) % 9)); t = e
        return r
    d = lambda x: x.strftime("%Y-%m-%d")
    out["mahadashas"] = [{"lord": l, "start": d(max(s, utc)), "end": d(e)} for l, y, s, e, _ in mds]
    md = next(m for m in mds if m[2] <= NOW < m[3]); ads = subs(md[4], md[2], md[1] * YR)
    ad = next(a for a in ads if a[1] <= NOW < a[2]); pds = subs(ad[3], ad[1], (ad[2] - ad[1]).total_seconds() / 86400)
    pd = next(p for p in pds if p[1] <= NOW < p[2])
    out["current"] = {"as_of": d(NOW), "mahadasha": md[0], "antardasha": ad[0], "pratyantardasha": pd[0],
                      "label": f"{md[0]}–{ad[0]}–{pd[0]}", "pratyantardasha_window": [d(pd[1]), d(pd[2])]}
    out["antardashas_in_current_md"] = [{"lord": a[0], "start": d(a[1]), "end": d(a[2])} for a in ads]
    out["pratyantardashas_in_current_ad"] = [{"lord": p[0], "start": d(p[1]), "end": d(p[2])} for p in pds]
    # Sade Sati: Saturn in 12th / 1st / 2nd sign from natal Moon
    m = int(moon // 30); j0 = jd(utc); rows = run("sat", f"{j0:.2f}", f"{j0 + 90*YR:.2f}", 1).splitlines()
    ph = {(m - 1) % 12: "rising (12th)", m: "peak (1st)", (m + 1) % 12: "setting (2nd)", (m + 3) % 12: "dhaiya (4th)", (m + 7) % 12: "dhaiya (8th)"}
    segs = []; cur = None
    for ln in rows:
        j, l = map(float, ln.split()); p = ph.get(int(l // 30))
        if p != cur:
            if cur: segs[-1]["end"] = d(dt(j))
            if p: segs.append({"phase": p, "start": d(dt(j)), "end": None})
            cur = p
    out["saturn_transits"] = segs
    ss = [s for s in segs if "dhaiya" not in s["phase"]]; cyc = []
    for s in ss:
        if cyc and (datetime.fromisoformat(s["start"]) - datetime.fromisoformat(cyc[-1]["end"])).days < 400: cyc[-1]["end"] = s["end"]
        else: cyc.append({"start": s["start"], "end": s["end"]})
    out["sade_sati_cycles"] = cyc
    act = [s for s in segs if s["start"] <= d(NOW) < (s["end"] or "9999")]
    out["saturn_status_now"] = act[0]["phase"] if act else "none"
    return out
loc = datetime.strptime(A.local, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo(A.tz))
utc = loc.astimezone(ZoneInfo("UTC")).replace(tzinfo=None)
r = chart(A.name, utc, A.lat, A.lon, f"{A.local} {A.tz}")
if A.out:
    json.dump(r, open(A.out, "w"), indent=1)
print(r["name"], r["birth_local"], "| Lahiri ayanamsa", r["ayanamsa_deg"])
print(" lagna", r["lagna"], "| moon", r["moon_sign"], r["janma_nakshatra"], "| balance at birth", r["dasha_balance_at_birth"])
for n, v in r["positions"].items():
    print("  ", n.ljust(9), v["sign_pos"].ljust(18), v["nakshatra"], "pada %d" % v["pada"], "R" if v["retro"] else "")
print(" running:", r["current"]["label"], "as of", r["current"]["as_of"], r["current"]["pratyantardasha_window"])
print(" sade sati cycles:", [(c["start"], c["end"]) for c in r["sade_sati_cycles"]], "| saturn now:", r["saturn_status_now"])
