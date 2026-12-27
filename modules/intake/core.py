"""Shared primitives: the normalized record, time handling, ids, identity keys, mojibake repair."""
import hashlib
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

UTC = timezone.utc
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)


# ---------------------------------------------------------------- records
def record(conversation, identity, utc, local, tz, text="", *, kind="message", display=None,
           attachments=None, edited=False, unsent=False, native_id=None, reply_native=None,
           react_native=None, reaction=None, meta=None, time_inferred=False):
    """A normalized record as every adapter yields it.

    utc: aware datetime in UTC; local: ISO string of the original local time with offset;
    tz: IANA zone name, or a "+HH:MM" offset when only the offset is known.
    native_id / reply_native / react_native are adapter-scoped keys, unique within
    (source, conversation); the store resolves them to stable message ids.
    """
    return {
        "conversation": str(conversation), "identity": str(identity),
        "display": None if display is None else str(display), "kind": kind,
        "utc": utc, "local": local, "tz": tz, "text": text or "",
        "attachments": list(attachments or []), "edited": bool(edited), "unsent": bool(unsent),
        "native_id": None if native_id is None else str(native_id),
        "reply_native": None if reply_native is None else str(reply_native),
        "react_native": None if react_native is None else str(react_native),
        "reaction": reaction, "meta": meta or {}, "time_inferred": bool(time_inferred),
    }


# ---------------------------------------------------------------- time
def iso_utc(dt):
    """2023-10-02T13:15:22Z (milliseconds kept only when present)."""
    dt = dt.astimezone(UTC)
    # isoformat, not strftime: a year before 1000 stays four digits
    return dt.replace(tzinfo=None).isoformat(timespec="milliseconds" if dt.microsecond else "seconds") + "Z"


def iso_local(dt):
    """Local wall time with its UTC offset, e.g. 2023-10-02T09:15:22-04:00."""
    s = dt.replace(tzinfo=None).isoformat(timespec="milliseconds" if dt.microsecond else "seconds")
    off = dt.utcoffset() or timedelta(0)
    return s + fmt_offset(off)


def fmt_offset(off):
    total = int(off.total_seconds())
    sign = "+" if total >= 0 else "-"
    total = abs(total)
    return "%s%02d:%02d" % (sign, total // 3600, (total % 3600) // 60)


def epoch_seconds(dt):
    return (dt - EPOCH).total_seconds()


class Clock:
    """Turns source times into (utc, local ISO, tz).

    zone: the zone set by --tz, used for sources whose times carry no zone (and for rendering
    local times of sources that only carry UTC). Naive local times that are ambiguous at a DST
    fall-back are resolved so the stream stays monotonic: the earlier reading (fold=0) is used
    unless it would put the message before the previous one in the same stream.
    """

    def __init__(self, zone="UTC"):
        self.zone_name = zone or "UTC"
        self.zone = ZoneInfo(self.zone_name)
        self.last_utc = {}

    def naive(self, dt, stream=""):
        """dt: naive local wall time in self.zone."""
        a = dt.replace(tzinfo=self.zone, fold=0)
        b = dt.replace(tzinfo=self.zone, fold=1)
        ua, ub = a.astimezone(UTC), b.astimezone(UTC)
        meta = {}
        chosen = a
        if ua != ub:
            # either ambiguous (fall back) or nonexistent (spring forward)
            back = a.astimezone(UTC).astimezone(self.zone).replace(tzinfo=None)
            if back != dt:  # nonexistent local time: keep the pre-transition offset reading
                meta["nonexistent_local"] = dt.isoformat()
                chosen = a
            else:
                last = self.last_utc.get(stream)
                chosen = b if (last is not None and ua < last) else a
                meta["ambiguous_local"] = dt.isoformat()
        u = chosen.astimezone(UTC)
        prev = self.last_utc.get(stream)
        if prev is None or u > prev:
            self.last_utc[stream] = u
        local = u.astimezone(self.zone) if "nonexistent_local" not in meta else chosen
        return u, iso_local(local), self.zone_name, meta

    def epoch(self, seconds):
        u = EPOCH + timedelta(seconds=seconds)
        return u, iso_local(u.astimezone(self.zone)), self.zone_name

    def aware(self, dt):
        """An aware datetime from the source: its own offset is the original local zone."""
        u = dt.astimezone(UTC)
        tz = dt.tzinfo
        name = getattr(tz, "key", None) or fmt_offset(dt.utcoffset() or timedelta(0))
        return u, iso_local(dt), name


_ISO_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2})(?:[.,](\d{1,9}))?)?\s*(Z|[+-]\d{2}:?\d{2})?$")


def parse_iso(s):
    """ISO-8601 date-time; returns aware datetime when an offset/Z is present, else naive."""
    s = s.strip()
    m = _ISO_RE.match(s)
    if not m:
        return None
    y, mo, d, h, mi, sec, frac, off = m.groups()
    us = int((frac or "0")[:6].ljust(6, "0"))
    dt = datetime(int(y), int(mo), int(d), int(h), int(mi), int(sec or 0), us)
    if off:
        if off == "Z":
            return dt.replace(tzinfo=UTC)
        sign = 1 if off[0] == "+" else -1
        off = off[1:].replace(":", "")
        return dt.replace(tzinfo=timezone(sign * timedelta(hours=int(off[:2]), minutes=int(off[2:]))))
    return dt


def parse_time_value(value, clock, stream="", fmt=None):
    """Interpret a time cell from generic sources: epoch s/ms, ISO, or strptime(fmt).
    Returns (utc, local, tz, meta)."""
    v = str(value).strip()
    if fmt:
        dt = datetime.strptime(v, fmt)
    elif re.fullmatch(r"-?\d+(\.\d+)?", v):
        x = float(v)
        if abs(x) > 1e14:      # microseconds
            x /= 1e6
        elif abs(x) > 1e11:    # milliseconds
            x /= 1e3
        u, loc, tz = clock.epoch(x)
        return u, loc, tz, {}
    else:
        dt = parse_iso(v)
        if dt is None:
            dt = parse_loose(v)
        if dt is None:
            raise ValueError("unrecognized time: %r" % v)
    if dt.tzinfo is not None:
        u, loc, tz = clock.aware(dt)
        return u, loc, tz, {}
    return clock.naive(dt, stream)


_LOOSE_FORMATS = [
    "%m/%d/%Y %I:%M %p", "%m/%d/%Y %I:%M:%S %p", "%m/%d/%Y %H:%M", "%m/%d/%Y %H:%M:%S",
    "%d-%b-%y %I:%M %p", "%d-%b-%Y %I:%M %p", "%b %d, %Y %I:%M:%S %p", "%b %d, %Y %I:%M %p",
    "%Y/%m/%d %H:%M:%S", "%Y/%m/%d %H:%M", "%d.%m.%Y %H:%M:%S", "%d.%m.%Y %H:%M",
]


def parse_loose(v):
    v = re.sub(r"\s+", " ", v.replace(" ", " ").replace("‎", "")).strip()
    for f in _LOOSE_FORMATS:
        try:
            return datetime.strptime(v, f)
        except ValueError:
            pass
    return None


# ---------------------------------------------------------------- identities, ids, text
def short_hash(*parts, n=16):
    h = hashlib.sha1("\x1f".join("" if p is None else str(p) for p in parts).encode("utf-8"))
    return h.hexdigest()[:n]


def text_hash(text, attachments=()):
    t = norm_text(text)
    if not t:
        t = "\x00att:%d" % len(attachments)
    return short_hash(t)


def norm_text(text):
    t = unicodedata.normalize("NFC", text or "").casefold()
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t).strip()


def identity_key(raw):
    """Normalized key used to compare identities: phone -> digits, email -> lower, else casefold."""
    s = unicodedata.normalize("NFC", str(raw)).strip()
    if "@" in s and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", s):
        return "email:" + s.lower()
    digits = re.sub(r"\D", "", s)
    if re.fullmatch(r"[+\d][\d\s().\-]{5,}", s) and len(digits) >= 6:
        return "tel:" + digits
    return "name:" + re.sub(r"\s+", " ", s.casefold())


def slug(s, maxlen=60):
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^A-Za-z0-9+@._-]+", "_", s).strip("_.")
    return (s or "speaker")[:maxlen]


def fix_mojibake(s):
    """Repair UTF-8 that was decoded as latin-1 (Facebook / Instagram JSON exports)."""
    if not isinstance(s, str) or not s or s.isascii():
        return s
    try:
        return s.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


def fix_mojibake_deep(obj):
    if isinstance(obj, str):
        return fix_mojibake(obj)
    if isinstance(obj, list):
        return [fix_mojibake_deep(x) for x in obj]
    if isinstance(obj, dict):
        return {fix_mojibake(k): fix_mojibake_deep(v) for k, v in obj.items()}
    return obj
