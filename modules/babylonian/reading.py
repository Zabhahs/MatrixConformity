"""Picks the nativity omens (data/omens.json) whose condition the chart meets. The protasis and apodosis
are returned verbatim; nothing is composed. docs/modules/babylonian.md, Omens."""
import json, os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "omens.json"), encoding="utf-8") as _f:
    OMENS = json.load(_f)["omens"]
FIRST = ("morning_first", "evening_first")


def come_forth(ctx, body):
    """The body had a first visibility in the come_forth_days up to the reading and is visible at it."""
    J = ctx["reading_jd"]
    return ctx["visibility"][body]["status"] == "visible" and any(
        e["event"] in FIRST and J - ctx["come_forth_days"] <= e["jd"] <= J + 0.5 for e in ctx["events"][body])


def applies(c, ctx):
    t = c["type"]
    if t == "moon_come_forth":   # the Moon's first crescent: day 1 of the month, over the whole window
        return all(d["day"] == 1 for d in ctx["calendar"].get("dates") or [ctx["calendar"]])
    if t == "sun_come_forth":    # the Sun is up: a daytime birth (known only with the time)
        return bool(ctx["watch"]) and ctx["watch"]["part"] == "day"
    if t == "come_forth":
        return come_forth(ctx, c["body"])
    if t == "come_forth_and_set":
        return come_forth(ctx, c["body"]) and ctx["visibility"][c["set"]]["status"] == "invisible"
    if t == "place":             # MLC 2190: every body's place is read
        return True
    if t == "moon_latitude_rising":  # at the reading and at both ends of the window
        return all(lat >= 0 and speed > 0 for lat, speed in ctx["moon_lat"])
    if t == "sign":
        p = ctx["positions"][c["body"]]
        return not p["sign_uncertain"] and p["sign"] == c["sign"]
    raise ValueError(f"unknown omen condition {t!r}")


def select(ctx):
    return [{k: o[k] for k in ("id", "source", "protasis", "apodosis", "status")} for o in OMENS if applies(o["condition"], ctx)]
