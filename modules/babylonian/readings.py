"""The readings of the Babylonian reading of the sky, worked out when the sphere's vessel is opened (docs/design/
essence.md, sections 1.4 and 3.1). They leave by the first channel of the station's route (modules/structure/
tree.json `ruling`; the registry's passages rows record it).

The take keeps the sky's first readings: positions, the calendar, visibility, rise and set, eclipses, the lunar
three. What can be read again from them exactly is worked out here."""
from . import engine

HOME = "babylonian"
VERSION = "1"
NS = "babylonian."

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {
    NS + "sun_sign": (NS + "positions.Sun",),
    NS + "moon_sign": (NS + "positions.Moon",),
    NS + "moon_sign_uncertain": (NS + "positions.Moon",),
    NS + "eclipse.kind": (NS + "eclipses", NS + "month", NS + "calendar.intercalary"),
    NS + "eclipse.land": (NS + "eclipses", NS + "month", NS + "calendar.intercalary"),
    NS + "eclipse.jupiter_present": (NS + "eclipses", NS + "month", NS + "calendar.intercalary"),
    NS + "calendar.day_uncertain": (NS + "calendar.dates",),
    NS + "moon.waxing": (NS + "positions.Moon", NS + "positions.Sun"),
    NS + "frame.known": (NS + "input_level",),
    NS + "frame.lat": ("the latitude of the birth observation the engine ran on",),
}
# babylonian.omens is not among them: the omen conditions read more than the take keeps (the heliacal events
# around the reading, for "has come forth"; the Moon's latitude speed at the reading and the window's ends; the
# watch), which need the ephemeris. By the test of essence.md section 1.4 (b) the omens are essence, and the
# take stores them (decided by delegation, X13 of docs/OPEN-ITEMS.md; registry held "stored").


def _pos(v, body):
    p = v.get(NS + "positions." + body)
    return p if isinstance(p, dict) else None


def _latitude(essence):
    """As jyotish.readings: through the take's pointer, else the copy of the birth input in the take's side block."""
    given = (essence.answers or {}).get("subject.birth") or {}
    lat = given.get("lat")
    if lat is None:
        lat = ((essence.extra or {}).get("birth") or {}).get("lat")
    return lat if isinstance(lat, (int, float)) and not isinstance(lat, bool) else None


def work_out(essence, as_of=None):
    """{key: value} of every Babylonian reading its essence allows."""
    v = essence.values or {}
    out = {}
    sun, moon = _pos(v, "Sun"), _pos(v, "Moon")
    if sun and sun.get("sign") is not None:
        out[NS + "sun_sign"] = sun["sign"]
    if moon and moon.get("sign") is not None:
        out[NS + "moon_sign"] = moon["sign"]
    if moon and moon.get("sign_uncertain") is not None:
        out[NS + "moon_sign_uncertain"] = moon["sign_uncertain"]
    if sun and moon and isinstance(sun.get("lon"), (int, float)) and isinstance(moon.get("lon"), (int, float)):
        out[NS + "moon.waxing"] = engine.waxing(moon["lon"], sun["lon"])
    dates = v.get(NS + "calendar.dates")
    if isinstance(dates, list):
        out[NS + "calendar.day_uncertain"] = len(dates) > 1
    ecl, month = v.get(NS + "eclipses"), v.get(NS + "month")
    if isinstance(ecl, list) and month is not None:
        pe = engine.birth_month_eclipse(ecl, month, v.get(NS + "calendar.intercalary"))
        out.update({NS + "eclipse." + k: x for k, x in engine.eclipse_keys(pe).items()})
    level = v.get(NS + "input_level") or (essence.take or {}).get("input_level")
    if level in engine.FRAME_KNOWN:
        out[NS + "frame.known"] = engine.FRAME_KNOWN[level]
        lat = _latitude(essence) if level != "date" else None  # a date-only reading has no place
        if lat is not None:
            out[NS + "frame.lat"] = lat
    return out
