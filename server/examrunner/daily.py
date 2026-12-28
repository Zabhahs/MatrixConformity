"""The person's day: the local date from the account's time zone, the settings, and the `today` payload
(docs/design/daily-loop-api.md section 2; docs/modules/server.md, The day)."""
import datetime as dt
import importlib
import zoneinfo

from . import app as web  # HTTPError; used at call time only (app imports this module)
from . import hands, outputs, sky


def zone(account):
    return account["tz"] or "UTC"


def local_date(app, account):
    return app.clock().astimezone(zoneinfo.ZoneInfo(zone(account))).date()


def _observed(node):
    """Every dict in a snapshot that carries an `observed_at`."""
    if isinstance(node, dict):
        if isinstance(node.get("observed_at"), str):
            yield node
        node = list(node.values())
    if isinstance(node, list):
        for v in node:
            yield from _observed(v)


def snapshot_on(store, subject, day, strict=False):
    """The profile as it stands now, to be read for the date `day` (snapshot or None).

    Observations are stamped with the UTC date, so a local date behind it would hide what was observed this
    evening. Then every observation date is moved back by the same number of days (the order and the gaps
    stay), on this copy only."""
    if day >= dt.datetime.now(dt.timezone.utc).date():
        return store.snapshot(subject, day.isoformat(), strict=strict)
    snap = store.snapshot(subject, None, strict=strict)
    if snap:
        seen = list(_observed(snap))
        ahead = max([dt.date.fromisoformat(o["observed_at"][:10]) for o in seen], default=day) - day
        if ahead.days > 0:
            for o in {id(o): o for o in seen}.values():
                moved = dt.date.fromisoformat(o["observed_at"][:10]) - ahead
                o["observed_at"] = moved.isoformat() + o["observed_at"][10:]
        snap["as_of"] = day.isoformat()
    return snap


# ---- settings --------------------------------------------------------------------------------
def settings_of(account):
    home = None
    if account["home_lat"] is not None:
        home = {"name": account["home_place_name"], "lat": account["home_lat"], "lon": account["home_lon"],
                "geonameid": account["home_geonameid"]}
    return {"tz": account["tz"], "home_place": home, "presentation": account["presentation"]}


def _check_tz(tz):
    if not isinstance(tz, str) or tz not in zoneinfo.available_timezones():
        raise web.HTTPError(400, "tz: an IANA time zone, e.g. Europe/Vienna")


def _garden():
    """garden.py, or None where it is not there."""
    name = __package__ + ".garden"
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name:
            raise
        return None


def _zone_set(app, account, tz):
    """Tells the garden when an account's time zone goes from none to a value. account: as before the change."""
    garden = _garden()
    if garden and account["tz"] is None:
        garden.zone_set(app.db, account["id"], tz)


def _account(app, aid):
    return app.db.one("SELECT * FROM account WHERE id = ?", (aid,))


def put_settings(app, req):
    b, cols = req.body, {}
    if "tz" in b:
        _check_tz(b["tz"])
        cols["tz"] = b["tz"]
    if "presentation" in b:
        if b["presentation"] not in (None, "cards", "list"):
            raise web.HTTPError(400, 'presentation: "cards", "list" or null')
        cols["presentation"] = b["presentation"]
    if "home_place" in b:
        place = b["home_place"]
        if place is None:
            pl = {}
        elif not isinstance(place, dict):
            raise web.HTTPError(400, "home_place: {geonameid} or {lat, lon, name?}, or null")
        else:
            name = place.get("name")
            if name is not None:
                if not isinstance(name, str):
                    raise web.HTTPError(400, "home_place.name: text")
                place = dict(place, name=name[:200])
            try:
                pl = app._birth_place(place)  # a place as the birth route takes it
            except web.geo_mod.GeoError as e:
                raise web.HTTPError(502, str(e))
        cols.update(home_place_name=pl.get("name"), home_lat=pl.get("lat"),
                    home_lon=pl.get("lon"), home_geonameid=pl.get("geonameid"))
    if cols:  # the column names are the ones above, never the request's
        app.db.x("UPDATE account SET %s WHERE id = ?" % ", ".join(c + " = ?" for c in cols),
                 (*cols.values(), req.account["id"]))
    if "tz" in cols:
        _zone_set(app, req.account, cols["tz"])
    return 200, settings_of(_account(app, req.account["id"]))


# ---- today -----------------------------------------------------------------------------------
def _stage(value):
    return None if value is None else value.replace("_", " ").capitalize()


def _missing(me):
    """The nudge for what the account has not told yet (me: as GET /api/me gives it), or None."""
    if not me["birth_data"]:
        return {"id": "BIRTH-DATA", "text": "Add your birth date", "href": "#/birth"}
    if not me["demographics"]:
        return {"id": "ABOUT-YOU", "text": "Tell us two things about you", "href": "#/birth"}
    return None


def _nudge(insights):
    """The highest-ranked next_step insight (the unlock counts reach it as NEXT-EXAM), or None."""
    cards = insights["groups"]["next_step"]
    if not cards:
        return None
    c = cards[0]
    href = "#/birth" if c["id"] in ("JY-BIRTH-TIME", "NEXT-BABYLONIAN-TO-JYOTISH") else \
        "#/exams" if c["id"].startswith("NEXT-") else "#/insights"
    action = (c.get("actions") or [""])[0]
    return {"id": c["id"], "text": action if 0 < len(action) <= 80 else c["title"], "href": href}


def _soul_and_nudge(app, account, day):
    from visualizer.resolver.resolve import daat_phase
    subject = account["subject_uid"]
    stage, before, nudge = None, None, None
    snap = snapshot_on(app.store, subject, day)
    if snap and snap.get("modules"):
        g = outputs.gathered(snap)
        stage = _stage(g.keys["clarity.emergence_name"].value)
        nudge = _nudge(outputs.insights_full(g))
        # the profile as it was at the instant the person's local yesterday began
        began = dt.datetime.combine(day - dt.timedelta(days=1), dt.time(), zoneinfo.ZoneInfo(zone(account)))
        earlier = app.store.snapshot(subject, began.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                     strict=False)
        if earlier and earlier.get("modules"):
            before = _stage(daat_phase(earlier)["flat"]["clarity.emergence_name"])
    return {"stage": stage, "moved_since_yesterday": stage is not None and stage != before}, nudge


def today(app, req):
    """GET /api/me/today: the landing screen in one call. A later phase adds its key to `out`."""
    account = req.account
    tz = req.query.get("tz")
    if tz:
        _check_tz(tz)
        if tz != account["tz"]:
            app.db.x("UPDATE account SET tz = ? WHERE id = ?", (tz, account["id"]))
            _zone_set(app, account, tz)
            account = dict(account, tz=tz)
    day = local_date(app, account)
    soul, nudge = _soul_and_nudge(app, account, day)
    out = {"local_date": day.isoformat(),
           "tz": zone(account),
           "soul": soul,
           "sky": sky.folded(app, account, day),
           "nudge": _missing(app._me(account["id"])) or nudge,
           "settings": settings_of(account)}
    out["course"], out["hands"] = hands.today(app, account, day)
    garden = _garden()
    if garden:
        out["garden"] = garden.meters_and_maxim(app.db, account)
    return 200, out
