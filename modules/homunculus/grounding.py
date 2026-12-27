"""The checks on a reply before it is stored or shown: check(reply, request) -> the reasons it fails, [] when it passes.

shortcut: digits, written dates and planet names only; a number in words or a weekday passes. Widen it when the
evaluation shows one getting through."""
import re

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")
_M = "(%s)[a-z]*" % "|".join(m[:3] for m in MONTHS)
_D = r"\b(\d{1,2})(?:st|nd|rd|th)?"
DATES = ((re.compile(r"\b(\d{4})-(\d\d)-(\d\d)\b"), "ymd"),
         (re.compile(_D + r"\s+(?:of\s+)?" + _M + r"(?:,?\s+(\d{4}))?\b"), "dmy"),
         (re.compile(r"\b" + _M + r"\s+(\d{1,2})(?:st|nd|rd|th)?\b(?:,?\s+(\d{4}))?"), "mdy"),
         (re.compile(r"\b" + _M + r"\s+(\d{4})\b"), "my"))
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
PLANET = "Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu"
LEVEL = "mahadasha|antardasha|pratyantardasha"
LORDS = ((re.compile(r"\b(%s)(?:['\u2019]s)?\s+(%s)\b" % (PLANET, LEVEL)), (1, 2)),
         (re.compile(r"\b(%s)(?: of| is| lord is|:)\s+(%s)\b" % (LEVEL, PLANET)), (2, 1)))


def check(reply, request):
    text = reply["text"]
    if not text.strip():
        return ["no text"]
    material = "\n".join(str(s[k]) for s in request["sources"] for k in ("title", "text", "date") if s[k])
    material += "\n" + request["day"]["date"]
    talk = "\n".join(m["text"] for m in request["messages"])
    known = {s["id"] for s in request["sources"]}
    out = ["source not in the context: %s" % i for i in reply["sources"] if i not in known]

    said, rest = _dates(text)
    given, material_rest = _dates(material)
    # a date the person named themselves may be said back; a number may not, since it could be a score
    for d in said:
        if not any(all(a is None or a == b for a, b in zip(d, g)) for g in given + _dates(talk)[0]):
            out.append("date not in the context: %s" % " ".join(str(p) for p in d if p))
    numbers = set(NUMBER.findall(material_rest)) | {str(y) for _, _, y in given if y}
    out += ["number not in the context: %s" % n for n in NUMBER.findall(rest) if n not in numbers]

    planets = set(re.findall(r"\b(?:%s)\b" % PLANET, material + "\n" + talk))
    out += ["planet not in the context: %s" % p for p in re.findall(r"\b(?:%s)\b" % PLANET, text) if p not in planets]
    out += ["period lord not in the context: %s %s" % pair for pair in sorted(_lords(text) - _lords(material))]
    return out


def _dates(text):
    """([(day, month, year)], the text without them); a part that is not named is None."""
    found = []
    for pattern, order in DATES:
        def take(m):
            part = dict(zip(order, m.groups()))
            month = part["m"]
            month = int(month) if month.isdigit() else [n[:3] for n in MONTHS].index(month) + 1
            found.append((int(part["d"]) if "d" in part else None, month, int(part["y"]) if part["y"] else None))
            return " "
        text = pattern.sub(take, text)
    return found, text


def _lords(text):
    return {(m[p], m[l]) for pattern, (p, l) in LORDS for m in pattern.finditer(text)}
