"""Babylonian calendar: months from the first crescent at Babylon, days from sunset, the Seleucid Era
year, and the 19-year intercalation cycle extended to modern years (docs/modules/babylonian.md,
Calendar). Works on Julian days (UT), so it serves ancient dates as well as modern ones.

The crescent, na and KUR events come from the driver's `months` command (drv_bab.cpp).
"""
from math import floor

BABYLON = (32.54, 44.42)  # latitude, longitude (east positive)
SYNODIC = 29.530588861    # mean synodic month, days (Meeus)
NM0 = 2451550.09766       # mean new moon of 2000 January 6 (Meeus, lunation 0)
# Nisannu 1, S.E. 1 = 3 April 311 BCE (Julian), chronological Julian day number 1607923
# (Parker & Dubberstein 1971, as tabulated in R. H. van Gent's converter,
# https://webspace.science.uu.nl/~gent0113/babylon/babycal_converter.htm).
SE1_NISANNU1_CJDN = 1607923
# The cycle, read off the same tables for S.E. -100 .. 386 (411 BCE .. 76 CE): a year whose S.E. number
# leaves remainder 1, 4, 7, 9, 12 or 15 on division by 19 has Addaru II; remainder 18 has Ululu II.
ADDARU_II = frozenset({1, 4, 7, 9, 12, 15})
ULULU_II = 18
MONTHS = "Nisannu Ayyaru Simanu Duzu Abu Ululu Tashritu Arahsamnu Kislimu Tebetu Shabatu Addaru".split()
LANDS = ["Akkad", "Elam", "Amurru", "Subartu"]  # by month: I/V/IX, II/VI/X, III/VII/XI, IV/VIII/XII


def lunation(jd):
    """Number of the mean lunation (new moon) nearest to jd; 0 = 2000 January 6."""
    return round((jd - NM0) / SYNODIC)


# the conjunction before Nisannu 1, S.E. 1 falls 1-3 days before that day
K_ANCHOR = lunation(SE1_NISANNU1_CJDN - 0.5 - 2.0)


def year_months(se):
    """The months of S.E. year se: [(key, index 1-12, intercalary)]."""
    ms = [(k, i + 1, False) for i, k in enumerate(MONTHS)]
    r = se % 19
    if r == ULULU_II:
        ms.insert(6, ("Ululu", 6, True))
    elif r in ADDARU_II:
        ms.append(("Addaru", 12, True))
    return ms


def month_of_lunation(k):
    """S.E. year and month of the month that begins after mean lunation k: (se, key, index, intercalary)."""
    n = k - K_ANCHOR; se = 1
    while n < 0:
        se -= 1; n += len(year_months(se))
    while n >= len(year_months(se)):
        n -= len(year_months(se)); se += 1
    key, idx, ic = year_months(se)[n]
    return se, key, idx, ic


def dayno(jd, lon):
    """Civil date (as a Julian day number) at local mean time of longitude lon of the instant jd."""
    return floor(jd + 0.5 + lon / 360)


def land(index):
    return LANDS[(index - 1) % 4]


def months_table(lunations):
    """The driver's lunations -> months [{k, conj, eve, se, month, index, intercalary, days, na, kur}]
    eve: day number (at Babylon) of the evening of first crescent; day 1 of the month is the day that
    begins at that sunset, labelled by the civil date on which it ends (eve + 1).
    A month has 29 or 30 days: an evening that would give fewer or more is moved to the nearest that does not."""
    out = []
    for L in lunations:
        k = lunation(L["conj"])
        eve = dayno(L["first"]["sunset"], BABYLON[1]) if L["first"] else dayno(L["conj"], BABYLON[1]) + 1
        if out and out[-1]["k"] == k - 1:
            eve = min(max(eve, out[-1]["eve"] + 29), out[-1]["eve"] + 30)
        se, key, idx, ic = month_of_lunation(k)
        out.append({"k": k, "conj": L["conj"], "eve": eve, "se": se, "month": key, "index": idx, "intercalary": ic,
                    "na_morning": dayno(L["na"]["sunrise"], BABYLON[1]) if L["na"] else None,
                    "kur_next": None, "_last": L["last_before"]})
    for a, b in zip(out, out[1:]):
        a["days"] = b["eve"] - a["eve"]
        if b["_last"]:
            a["kur_next"] = dayno(b["_last"]["sunrise"], BABYLON[1])
    for m in out:
        m.pop("_last")
    return out


def date_of_label(label, table):
    """The Babylonian date of the day labelled `label` (the civil date on which the sunset-to-sunset
    day ends): (month record, day number), or (None, None) outside the table."""
    for m, nxt in zip(table, table[1:] + [None]):
        if m["eve"] + 1 <= label and (nxt is None and label - m["eve"] <= 30 or nxt and label <= nxt["eve"]):
            return m, label - m["eve"]
    return None, None


def label_at_babylon(jd, sunset_jd):
    """Label of the Babylonian day containing the instant jd at Babylon, given that civil day's sunset."""
    return dayno(jd, BABYLON[1]) + (1 if jd >= sunset_jd else 0)


def label_of(jd, sunsets, lon):
    """Label of the Babylonian day containing the instant jd at longitude lon (east positive): the civil
    date (local mean time) of the first sunset after jd, given the sunsets around it; None when none
    follows jd within the list (or it is more than two days away, as in a polar night)."""
    after = [s for s in sunsets if s > jd]
    if not after or min(after) - jd > 2:
        return None
    return dayno(min(after), lon)


def lunar_three(table, m):
    """Lunar Three of month m (Rochberg 1998, p. 39): length of the previous month (29 or 30), the day of
    na (first moonset after sunrise, mid-month) and the day of KUR (last visible crescent)."""
    i = table.index(m)
    prev = table[i - 1]["days"] if i > 0 and table[i - 1]["k"] == m["k"] - 1 else None
    na = m["na_morning"] - m["eve"] if m["na_morning"] is not None else None
    kur = m["kur_next"] - m["eve"] if m["kur_next"] is not None else None
    return {"prev_month_days": prev, "na_day": na, "kur_day": kur}
