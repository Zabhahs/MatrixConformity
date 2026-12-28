"""The Jyotish facts of one day: the running periods, the nine grahas, and their signs counted from the
natal Moon and the lagna. Dates and positions only."""
from jyotish.jyotish import SIGNS, position_fields
from jyotish.readings import containing, period_lists, to_date

GRAHAS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "RahuMean", "KetuMean")


def _running(mahadashas, d, antardashas, pratyantardashas):
    """{level: row} of the periods holding date d, or None when no mahadasha holds it."""
    lists = period_lists({"mahadashas": mahadashas, "antardashas_in_current_md": antardashas,
                          "pratyantardashas_in_current_ad": pratyantardashas}, d)
    rows = {k: containing(v, d)[1] for k, v in lists.items()}
    return rows if all(rows.values()) else None


def periods_at(mahadashas, date, antardashas=None, pratyantardashas=None):
    """The Vimshottari periods running on `date` (a date or "YYYY-MM-DD"), worked out from the reading's
    mahadasha rows [{lord, start, end}] (extra.mahadashas, profile key jyotish.periods.mahadasha). No driver.
    antardashas, pratyantardashas: the reading's own lists (extra.antardashas_in_current_md,
    .pratyantardashas_in_current_ad), used for the dates they cover, so the dates are the engine's.

    None when the date is outside the listed mahadashas (before birth, or past the last one). Otherwise:
      {"date": "2026-12-10",
       "mahadasha":       {"lord": "Saturn", "start": "2014-01-14", "end": "2033-01-14", "days_remaining": 2227},
       "antardasha":      {... same keys},
       "pratyantardasha": {... same keys},
       "next": {"lord": "Moon", "start": "2027-02-06"}}    # the next pratyantardasha; None at the end of the list
    A period runs from `start` up to, not including, `end`; days_remaining = end - date. The first mahadasha
    starts at the birth. A sub-period worked out from the mahadasha day dates can start or end a day off the
    engine's own list; pass the lists to avoid that where they reach."""
    d = to_date(date)
    rows = _running(mahadashas, d, antardashas, pratyantardashas)
    if rows is None:
        return None
    out = {"date": d.isoformat()}
    for level, r in rows.items():
        out[level] = {"lord": r["lord"], "start": r["start"], "end": r["end"],
                      "days_remaining": (to_date(r["end"]) - d).days}
    end = rows["pratyantardasha"]["end"]
    after = _running(mahadashas, to_date(end), antardashas, pratyantardashas)
    out["next"] = {"lord": after["pratyantardasha"]["lord"], "start": end} if after else None
    return out


def grahas_at(run, jd, lat=0.0, lon=0.0):
    """The nine grahas at Julian day `jd` (UT), sidereal (Lahiri), from the driver's `pos`. run(*args) -> stdout,
    as jyotish.chart takes it. lat/lon only reach the driver's command line; graha positions do not use them.

    {"Sun": {"lon": 257.4334, "sign": "Dhanu", "sign_pos": "Dhanu 17°26'", "nakshatra": "PurvaAshadha",
             "pada": 2, "retro": False},
     "Moon": ..., "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "RahuMean", "KetuMean"}
    Rahu and Ketu are the mean nodes, as in the natal chart."""
    pos = {}
    for ln in run("pos", f"{jd:.6f}", lat, lon).splitlines():
        name, longitude, _, speed, flags = ln.split()
        pos[name] = (float(longitude), float(speed), int(flags))
    if not pos["Moon"][2] & 2:
        raise SystemExit("error: the driver did not use the Swiss Ephemeris files (.se1); check --ephe")
    pos["KetuMean"] = ((pos["RahuMean"][0] + 180) % 360, 0.0, 0)
    out = {}
    for n in GRAHAS:
        longitude, speed, _ = pos[n]
        out[n] = {**position_fields(n, longitude, speed), "sign": SIGNS[int(longitude // 30)]}
    return out


def counts_from(natal_moon_sign, lagna, grahas):
    """Each graha's sign counted from the natal Moon's sign and from the lagna, 1 to 12 (the same sign is 1).
    natal_moon_sign, lagna: names from jyotish.SIGNS, or None; grahas: what grahas_at returns.

    {"Sun": {"from_moon": 11, "from_lagna": 9}, "Moon": {...}, ...}    # None where that sign is not given"""
    def count(base, sign):
        return None if base is None else (SIGNS.index(sign) - SIGNS.index(base)) % 12 + 1
    return {n: {"from_moon": count(natal_moon_sign, g["sign"]), "from_lagna": count(lagna, g["sign"])}
            for n, g in grahas.items()}
