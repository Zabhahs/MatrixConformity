"""A fixed clock and fixed random ids, installed before any project code is imported.

The comparison runs the old build and the working tree on the same inputs. For their outputs to be
comparable byte for byte, every "now" must be the same instant in both, and every random id (session
ids, tokens, observation tags) must be the same string. This module replaces:

- datetime.datetime.now / utcnow / today and datetime.date.today with the clock set by `set_clock`;
- time.time with the same clock (as seconds);
- secrets.token_bytes / token_hex / token_urlsafe / choice, os.urandom and uuid.uuid4 with a random
  generator seeded by `seed`, so the same calls in the same order give the same values.

The clock only moves when the caller sets it. Nothing here reads the project.
"""
import base64
import datetime as _dt
import os
import random
import secrets
import time
import uuid

_REAL_DATETIME = _dt.datetime
_REAL_DATE = _dt.date
_STATE = {"now": _REAL_DATETIME(2026, 12, 1, 10, 0, 0, tzinfo=_dt.timezone.utc), "rng": random.Random("compare")}


def set_clock(iso):
    """Set the clock to an ISO time ("2026-12-01T10:00:00Z")."""
    t = _REAL_DATETIME.fromisoformat(iso.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=_dt.timezone.utc)
    _STATE["now"] = t


def clock():
    return _STATE["now"]


def seed(name):
    """Restart the random ids from a named seed (each run of a scenario part uses its own)."""
    _STATE["rng"] = random.Random(name)


class _Meta(type):
    def __instancecheck__(cls, obj):
        return isinstance(obj, cls._real)

    def __subclasscheck__(cls, sub):
        return issubclass(sub, cls._real)


class FixedDate(_REAL_DATE, metaclass=_Meta):
    _real = _REAL_DATE

    @classmethod
    def today(cls):
        n = _STATE["now"]
        return _REAL_DATE(n.year, n.month, n.day)


class FixedDatetime(_REAL_DATETIME, metaclass=_Meta):
    _real = _REAL_DATETIME

    @classmethod
    def now(cls, tz=None):
        n = _STATE["now"]
        if tz is None:  # naive local time; the runs set TZ=UTC
            return _REAL_DATETIME(n.year, n.month, n.day, n.hour, n.minute, n.second, n.microsecond)
        return n.astimezone(tz)

    @classmethod
    def utcnow(cls):
        n = _STATE["now"].astimezone(_dt.timezone.utc)
        return _REAL_DATETIME(n.year, n.month, n.day, n.hour, n.minute, n.second, n.microsecond)

    @classmethod
    def today(cls):
        return cls.now()


def _token_bytes(nbytes=None):
    return _STATE["rng"].randbytes(32 if nbytes is None else nbytes)


def _token_hex(nbytes=None):
    return _token_bytes(nbytes).hex()


def _token_urlsafe(nbytes=None):
    return base64.urlsafe_b64encode(_token_bytes(nbytes)).rstrip(b"=").decode("ascii")


def _choice(seq):
    return _STATE["rng"].choice(seq)


def _uuid4():
    return uuid.UUID(bytes=_STATE["rng"].randbytes(16), version=4)


def _time():
    return _STATE["now"].timestamp()


def install():
    _dt.datetime = FixedDatetime
    _dt.date = FixedDate
    time.time = _time
    secrets.token_bytes = _token_bytes
    secrets.token_hex = _token_hex
    secrets.token_urlsafe = _token_urlsafe
    secrets.choice = _choice
    os.urandom = _token_bytes
    uuid.uuid4 = _uuid4
    random.seed("compare")
