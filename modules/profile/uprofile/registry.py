"""The axis registry: every profile key, its type, range, unit, aggregation, retest semantics,
module and Tree of Life station. Source data: registry/axes.json. sync() writes it into the store;
Registry gives lookups and the typed encoding of values into the narrow value columns.
"""
import fnmatch
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
AXES_JSON = os.path.join(HERE, "registry", "axes.json")
TREE_JSON = os.path.abspath(os.path.join(HERE, "..", "..", "structure", "tree.json"))

LEVEL_TYPES = ("ordinal", "categorical")


class RegistryError(Exception):
    pass


_DATA = {}


def load_data(path=AXES_JSON):
    """registry/axes.json. Read once per change of the file (every open of a store reads it, twice); callers do not
    change what they are given (a test that wants a changed registry deep-copies it first)."""
    st = os.stat(path)
    key = (st.st_mtime_ns, st.st_size)
    got = _DATA.get(path)
    if got is None or got[0] != key:
        with open(path, encoding="utf-8") as f:
            got = _DATA[path] = (key, json.load(f))
    return got[1]


HELD = ("stored", "passage", "removed", "pooled")  # axes[].held (docs/design/essence.md section 4.1); pooled: made at the Yesod gather (T1)


def held(data=None):
    """{key: held} of every named axis: stored, passage or removed."""
    data = data or load_data()
    return {a["key"]: a.get("held") for a in data["axes"]}


ITEMS_JSON = os.path.join(HERE, "registry", "items.json")
_ITEMS = {}


def items(path=ITEMS_JSON):
    """The rows of the generated item list (registry/items.json, docs/design/essence.md section 4.3): where each
    answer is filed (module, instrument, code), the pointer rows and the observer rows."""
    if path not in _ITEMS:
        with open(path, encoding="utf-8") as f:
            _ITEMS[path] = json.load(f)["rows"]
    return _ITEMS[path]


def item_rows(path=ITEMS_JSON):
    """{(exam, item): row} of the answer rows an exam's item is filed as (kind item or observer)."""
    return {(r["exam"], r["item"]): r for r in items(path) if r["kind"] in ("item", "observer")}


def passages(data=None, tree=None):
    """The registry's passages rows: one per reading worked out at a passage (section 4.2), each with its station
    and passage worked out from tree.json (passage_of), as sync() takes a module's station and route from there.
    axes.json keeps no copy of either, so moving a module to another station changes tree.json alone; the
    generated registry/items.json, which names the paths of the chart pointers, is then made again by
    `python -m exams build` (from modules/)."""
    data = data or load_data()
    tree = load_tree() if tree is None else tree
    out = []
    for r in data.get("passages") or []:
        p = passage_of(r.get("home"), tree)
        out.append(dict(r, **p) if p else dict(r))
    return out


def pooled(data=None, tree=None):
    """The registry's `pooled` rows: one per value made at the Yesod gather from shares (held 'pooled', resolution T1), each with
    its station and passage worked out from tree.json (passage_of, as for a passages row) and the shares it is made from: every
    passages row whose `polar` is {line, as: share} for the row's line, each with its home, station and the channel it
    leaves its sphere by. axes.json keeps no copy of a share's station or channel. -> [row + {"shares": [{"key", "home",
    "station", "passage"}]}]."""
    data = data or load_data()
    tree = load_tree() if tree is None else tree
    shares = {}
    for r in passages(data, tree):
        pl = r.get("polar") or {}
        if pl.get("as") == "share":
            shares.setdefault(pl["line"], []).append({"key": r["key"], "home": r["home"], "station": r.get("station"),
                                                      "passage": r.get("passage")})
    out = []
    for r in data.get("pooled") or []:
        p = passage_of(r.get("home"), tree)
        out.append(dict(r, **(p or {}), shares=sorted(shares.get(r.get("line"), []), key=lambda s: s["key"])))
    return out


_TREES = {}


def load_tree(path=TREE_JSON):
    """modules/structure/tree.json, or {} when it cannot be read. Read once per change of the file (every open of a
    store syncs the registry); callers do not change what they are given."""
    try:
        st = os.stat(path)
        key = (st.st_mtime_ns, st.st_size)
        got = _TREES.get(path)
        if got is None or got[0] != key:
            with open(path, encoding="utf-8") as f:
                got = _TREES[path] = (key, json.load(f))
        return got[1]
    except (OSError, ValueError):
        return {}


def _sefira_names(tree):
    names = {s["id"]: s.get("name") or s["id"] for s in tree.get("sefirot") or []}
    if tree.get("daat"):
        names[tree["daat"].get("id", "daat")] = tree["daat"].get("name") or "daat"
    return names


def passage_of(namespace, tree=None):
    """The station of a namespace's readings and the passage they leave by, worked out from tree.json
    (docs/design/essence.md sections 2.1 and 4.2; ruling.namespace_stations, ruling.routes, paths):
    {"station", "passage": {"path", "letter", "from", "to"[, "made"]}}, or None when tree.json does not place
    the namespace on a station with a route.

    The passage is the first channel of the station's route. A station with an empty route (the gather's)
    makes its readings inside itself, and they leave by Malkhut's inlet (ruling.malkhut_inlet). A station that
    is not an end of its first channel (Da'at, which sits on it) sends them from its place on that channel."""
    tree = load_tree() if tree is None else tree
    ruling = tree.get("ruling") or {}
    st = (ruling.get("namespace_stations") or {}).get(namespace)
    route = (ruling.get("routes") or {}).get(st)
    if st is None or not isinstance(route, list):
        return None
    paths = {p["n"]: p for p in tree.get("paths") or []}
    order = [s["id"] for s in tree.get("sefirot") or []]
    names = _sefira_names(tree)
    if route:
        p = paths.get(route[0])
        if p is None:
            return None
        joins = list(p.get("joins") or [])
        letter = p.get("translit") or p.get("letter")
        if st in joins:
            to = next((j for j in joins if j != st), None)
            return {"station": st, "passage": {"path": p["n"], "letter": letter, "from": st, "to": to}}
        lower = max(joins, key=lambda j: order.index(j) if j in order else -1)
        made = "%s, from %s's place on the %s line" % (letter, names.get(st, st),
                                                       "-".join(names.get(j, j) for j in joins))
        return {"station": st, "passage": {"path": p["n"], "letter": letter, "from": st, "to": lower, "made": made}}
    inlet = ruling.get("malkhut_inlet") or {}
    if inlet.get("station") != st or inlet.get("path") not in paths:
        return None
    p = paths[inlet["path"]]
    letter = p.get("translit") or p.get("letter")
    to = next((j for j in p.get("joins") or [] if j != st), None)
    return {"station": st, "passage": {"path": p["n"], "letter": letter, "from": st, "to": to,
                                       "made": "inside %s, leaving by %s" % (st, letter)}}


def tree_ruling(path=TREE_JSON):
    """(namespace -> station, station -> route) from modules/structure/tree.json `ruling`, or ({}, {})."""
    r = load_tree(path).get("ruling") or {}
    return r.get("namespace_stations") or {}, r.get("routes") or {}


def inlet_path(tree=None):
    """The number of the path every route ends on (Malkhut's inlet), read from tree.json `ruling.malkhut_inlet`."""
    tree = load_tree() if tree is None else tree
    return ((tree.get("ruling") or {}).get("malkhut_inlet") or {}).get("path")


def route_text(station, routes):
    """Channel numbers from a station to Malkhut: its route in tree.json plus the inlet's path (ruling.malkhut_inlet)."""
    r = routes.get(station)
    if isinstance(r, list):
        return " ".join(str(n) for n in r + [inlet_path()])
    return r  # 'letters': with the station of the binding's key; None for Malkhut


SYNC_VERSION = 2  # raise it when sync()'s own logic changes, so stores written by the old logic are synced once more
# 2 (2026-12-20): the tree as reference tables (tree_path, module_route, module.leaves_by), axis.held and item.module


_ITEM_MODULES = {}


def item_modules(path=ITEMS_JSON):
    """{instrument: module} of the answer rows registry/items.json files (an instrument is filed under one module)."""
    if path not in _ITEM_MODULES:
        _ITEM_MODULES[path] = {r["instrument"]: r["module"] for r in items(path) if r["kind"] in ("item", "observer")}
    return _ITEM_MODULES[path]


def drop_removed():
    """The modules whose opened view leaves their removed keys out (descent.passage.DROP_REMOVED: the groups done).
    Not written to the store (the readings table records the opened view's own choice); it is part of the sync digest,
    so a change of it marks every subject for `rebuild-readings --stale`."""
    try:
        from descent import passage
    except ImportError:  # run from outside modules/
        import sys
        sys.path.append(os.path.join(HERE, "..", ".."))
        from descent import passage
    return sorted(passage.DROP_REMOVED)


_DIGESTS = {}


def _sync_digest(data, ns_station, routes, tree_paths=None, item_mod=None, dropped=None):
    """The digest of what sync() writes. For the registry's own cached objects (load_data, load_tree, item_modules) it is
    worked out once: the key holds SYNC_VERSION and the objects, which the entry keeps so that an id is never reused.
    A `data` the caller made is never remembered (it may be changed in place)."""
    if data is not _DATA.get(AXES_JSON, (None, None))[1]:
        return _digest_of(data, ns_station, routes, tree_paths, item_mod, dropped)
    inputs = (data, ns_station, routes, tree_paths, item_mod)
    key = (SYNC_VERSION,) + tuple(id(x) for x in inputs) + (tuple(dropped) if dropped is not None else None,)
    got = _DIGESTS.get(key)  # one read: another thread may clear the entries at any time
    if got is None:
        if len(_DIGESTS) > 16:
            _DIGESTS.clear()
        got = _DIGESTS[key] = (inputs, _digest_of(data, ns_station, routes, tree_paths, item_mod, dropped))
    return got[1]


def _digest_of(data, ns_station, routes, tree_paths, item_mod, dropped):
    blob = json.dumps({"version": SYNC_VERSION, "axes": data, "namespace_stations": ns_station, "routes": routes,
                       "tree_paths": tree_paths, "item_modules": item_mod, "drop_removed": dropped},
                      sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def sync_tree(conn, data, tree, ns_station, routes):
    """The tree as reference rows, from modules/structure/tree.json (never typed into code): tree_path (the paths: number,
    letter, name, class, the two spheres joined), module_route (each module's route to Malkhut: its station's route in
    tree.json, then Tav) and module.leaves_by (the path a module's readings leave by, passage_of)."""
    cur = conn.cursor()
    cur.execute("DELETE FROM tree_path")
    cur.executemany("INSERT INTO tree_path (n, letter, translit, class, sphere_a, sphere_b) VALUES (?, ?, ?, ?, ?, ?)",
                    [(p["n"], p["letter"], p.get("translit") or p["letter"], p.get("class"), p["joins"][0], p["joins"][1])
                     for p in sorted(tree.get("paths") or [], key=lambda p: p["n"])])
    cur.execute("DELETE FROM module_route")
    rows = []
    for m in data["modules"]:
        st = ns_station.get(m["code"], m["station"])
        route = routes.get(st)
        if isinstance(route, list):
            rows += [(m["code"], i + 1, p) for i, p in enumerate(list(route) + [inlet_path(tree)])]
        leave = passage_of(m["code"], tree)
        cur.execute("UPDATE module SET leaves_by = ? WHERE code = ?", (leave["passage"]["path"] if leave else None, m["code"]))
    cur.executemany("INSERT INTO module_route (module, step, path) VALUES (?, ?, ?)", rows)


def sync_items(conn, item_mod):
    """item.module: the module that files each answer, from registry/items.json (new items are given theirs at ingest)."""
    for instrument, module in sorted(item_mod.items()):
        conn.execute("UPDATE item SET module = ? WHERE instrument = ? AND (module IS NULL OR module <> ?)",
                     (module, instrument, module))


def sync(conn, data=None, force=False):
    """Insert or update stations, modules, axes and aliases from axes.json. A module's station and
    route come from tree.json's ruling when it names the namespace (axes.json is the fallback).
    Axis ids are kept. Level lists may only grow at the end: stored values are level indexes.
    A hash of what was synced is kept in store_meta ('registry'); when axes.json and the ruling are
    unchanged since, no registry row is written (the sync is some 400 statements, a network round trip each
    on a hosted PostgreSQL, and every open of the store runs it)."""
    data = data or load_data()
    ns_station, routes = tree_ruling()
    tree = load_tree()
    item_mod = item_modules()
    dropped = drop_removed()
    digest = _sync_digest(data, ns_station, routes, tree.get("paths"), item_mod, dropped)
    if not force:
        row = conn.execute("SELECT value FROM store_meta WHERE key = 'registry'").fetchone()
        if row is not None and row[0] == digest:
            if getattr(conn, "dialect", "sqlite") == "postgres":
                conn.commit()  # end the read's transaction
            from . import views
            views.refresh(conn)  # has its own hash of the view SQL: rebuilds only when that code changed or a view is missing
            if getattr(conn, "dialect", "sqlite") == "postgres":
                conn.commit()
            return
    cur = conn.cursor()
    for s in data["stations"]:
        cur.execute("INSERT INTO station (code, name, occupant) VALUES (?, ?, ?) "
                    "ON CONFLICT (code) DO UPDATE SET name = excluded.name, occupant = excluded.occupant",
                    (s["code"], s["name"], s.get("occupant")))
    station_of = {}
    for m in data["modules"]:
        m = dict(m)
        if m["code"] in ns_station:
            m["station"] = ns_station[m["code"]]
            m["route"] = route_text(m["station"], routes) if m["station"] in routes else m.get("route")
        station_of[m["code"]] = m["station"]
        cur.execute("INSERT INTO module (code, station, route, doc, retest_interval_days, default_confidence, "
                    "half_life_days, items_total) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (code) DO UPDATE SET "
                    "station = excluded.station, route = excluded.route, doc = excluded.doc, "
                    "retest_interval_days = excluded.retest_interval_days, default_confidence = excluded.default_confidence, "
                    "half_life_days = excluded.half_life_days, items_total = excluded.items_total",
                    (m["code"], m["station"], m.get("route"), m.get("doc"), m.get("retest_interval_days"),
                     m.get("default_confidence"), m.get("half_life_days"), m.get("items_total")))
    existing = {r["key"]: r for r in conn.execute("SELECT key, levels FROM axis")}
    for a in data["axes"]:
        module = a["key"].split(".", 1)[0]
        if module not in station_of:
            raise RegistryError("axis %s: namespace %s is not a module in axes.json" % (a["key"], module))
        levels = a.get("levels")
        old = existing.get(a["key"])
        if old is not None and old["levels"]:
            ol = json.loads(old["levels"])
            if levels is None or levels[:len(ol)] != ol:
                raise RegistryError("axis %s: levels %s would change stored codes (was %s); write a migration"
                                    % (a["key"], levels, ol))
        row = (module, a.get("station") or station_of[module], a["type"], json.dumps(levels) if levels else None,
               a.get("min"), a.get("max"), a.get("unit"), a.get("aggregation"), a.get("retest"), a.get("window"),
               a.get("status", "sourced"), a.get("source"), a.get("held"))
        if old is None:
            cur.execute("INSERT INTO axis (module, station, value_type, levels, min_value, max_value, unit, aggregation, "
                        "retest, time_window, status, source, held, key) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        row + (a["key"],))
        else:
            cur.execute("UPDATE axis SET module = ?, station = ?, value_type = ?, levels = ?, min_value = ?, max_value = ?, "
                        "unit = ?, aggregation = ?, retest = ?, time_window = ?, status = ?, source = ?, held = ? WHERE key = ?",
                        row + (a["key"],))
    for al in data.get("aliases", []):
        aid = cur.execute("SELECT id FROM axis WHERE key = ?", (al["key"],)).fetchone()
        if aid is None:
            raise RegistryError("alias %s: no axis %s" % (al["alias"], al["key"]))
        cur.execute("INSERT INTO axis_alias (alias, axis_id, pre_ruling, source) VALUES (?, ?, ?, ?) ON CONFLICT (alias) "
                    "DO UPDATE SET axis_id = excluded.axis_id, pre_ruling = excluded.pre_ruling, source = excluded.source",
                    (al["alias"], aid[0], 1 if al.get("pre_ruling") else 0, al.get("source")))
    sync_levels(conn)
    sync_tree(conn, data, tree, ns_station, routes)
    sync_items(conn, item_mod)
    cur.execute("INSERT INTO store_meta (key, value) VALUES ('registry', ?) "
                "ON CONFLICT (key) DO UPDATE SET value = excluded.value", (digest,))
    conn.commit()
    from . import views
    views.refresh(conn)


def sync_levels(conn):
    """axis_level rows for every ordinal and categorical axis (levels only grow, so rows are only added)."""
    have = {(r[0], r[1]) for r in conn.execute("SELECT axis_id, idx FROM axis_level")}
    rows = []
    for r in conn.execute("SELECT id, levels FROM axis WHERE levels IS NOT NULL"):
        for i, label in enumerate(json.loads(r[1])):
            if (r[0], i) not in have:
                rows.append((r[0], i, str(label)))
    if rows:
        conn.executemany("INSERT INTO axis_level (axis_id, idx, label) VALUES (?, ?, ?)", rows)


class Axis:
    __slots__ = ("id", "key", "module", "station", "type", "levels", "min", "max", "unit", "aggregation",
                 "retest", "window", "status", "source")

    def __init__(self, row):
        self.id, self.key, self.module, self.station = row["id"], row["key"], row["module"], row["station"]
        self.type = row["value_type"]
        self.levels = json.loads(row["levels"]) if row["levels"] else None
        self.min, self.max, self.unit = row["min_value"], row["max_value"], row["unit"]
        self.aggregation, self.retest, self.window = row["aggregation"], row["retest"], row["time_window"]
        self.status, self.source = row["status"], row["source"]

    # ---- typed encoding into (num, txt, jsn) ---------------------------------------------
    def encode(self, v):
        if v is None:
            return (None, None, None)
        if self.type in LEVEL_TYPES and isinstance(v, str) and self.levels and v in self.levels:
            return (self.levels.index(v), None, None)
        if isinstance(v, bool):
            return (int(v), None, None) if self.type == "boolean" else (None, None, _dumps(v))
        if isinstance(v, (int, float)):
            return (v, None, None) if self.type in ("integer", "number") else (None, None, _dumps(v))
        if isinstance(v, str):
            return (None, v, None)
        return (None, None, _dumps(v))

    def decode(self, num, txt, jsn):
        if jsn is not None:
            return json.loads(jsn)
        if txt is not None:
            return txt
        if num is None:
            return None
        if self.type in LEVEL_TYPES:
            return self.levels[int(num)]
        if self.type == "boolean":
            return bool(num)
        return number_as_read(self.type, num)


def number_as_read(value_type, num):
    """A stored number as the store reads it back: a whole number held as a float in a key of type integer or
    number comes back as an int (1.0 is read as 1). descent/passage.py gives a reading it works out in this form,
    where the store would have given the stored value in it."""
    if isinstance(num, float) and num.is_integer() and value_type in ("integer", "number"):
        return int(num)
    return num


def _dumps(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"), sort_keys=False)


def _infer_type(v):
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, int):
        return "integer"
    if isinstance(v, float):
        return "number"
    if isinstance(v, str):
        return "text"
    if isinstance(v, list):
        return "list"
    return "object"


_AXES = {}


def _axis_of(row):
    """The Axis of a stored row, made once for the same row values (every open of a store builds all of them). Nothing
    writes an attribute of an Axis or changes its `levels` list after it is made, so the object is shared."""
    key = tuple(row)
    got = _AXES.get(key)  # one read: another thread may clear the entries at any time
    if got is None:
        if len(_AXES) > 5000:
            _AXES.clear()
        got = _AXES[key] = Axis(row)
    return got


class Registry:
    """In-memory view of the axis table, with alias resolution and auto-registration."""

    def __init__(self, conn, data=None):
        self.conn = conn
        self.data = data or load_data()
        self.families = self.data.get("families", [])
        self.modules = {r["code"]: dict(r) for r in conn.execute("SELECT * FROM module")}
        self.by_key, self.by_id = {}, {}
        for r in conn.execute("SELECT * FROM axis ORDER BY id"):
            self._add(_axis_of(r))
        self.alias, self.pre_ruling = {}, {}
        for r in conn.execute("SELECT alias, axis_id, pre_ruling FROM axis_alias"):
            self.alias[r["alias"]] = self.by_id[r["axis_id"]].key
            if r["pre_ruling"]:
                self.pre_ruling[self.by_id[r["axis_id"]].key] = r["alias"]
        self.warnings = []

    def _add(self, a):
        self.by_key[a.key] = a
        self.by_id[a.id] = a

    def canonical(self, key):
        return self.alias.get(key, key)

    def get(self, key, value=None, register=True):
        """Axis for key (aliases resolved). An unknown key in a known module is registered from its
        family (status proposed) or, failing that, with a type inferred from the value (unregistered)."""
        key = self.canonical(key)
        a = self.by_key.get(key)
        if a is not None or not register:
            return a
        module = key.split(".", 1)[0]
        if module not in self.modules:
            raise RegistryError("key %s: namespace %s is not a module of the profile" % (key, module))
        fam = next((f for f in self.families if fnmatch.fnmatchcase(key, f["pattern"])), None)
        if fam:
            typ, levels, status = fam["type"], fam.get("levels"), "proposed"
            source, unit = "auto-registered from family %s" % fam["pattern"], fam.get("unit")
        else:
            typ, levels, status = _infer_type(value), None, "unregistered"
            source, unit = "auto-registered at ingest; not in registry/axes.json", None
        self.conn.execute("INSERT INTO axis (key, module, station, value_type, levels, unit, retest, status, source) "
                          "VALUES (?, ?, ?, ?, ?, ?, 'none', ?, ?)",
                          (key, module, self.modules[module]["station"], typ,
                           json.dumps(levels) if levels else None, unit, status, source))
        r = self.conn.execute("SELECT * FROM axis WHERE key = ?", (key,)).fetchone()
        if levels:
            self.conn.executemany("INSERT INTO axis_level (axis_id, idx, label) VALUES (?, ?, ?)",
                                  [(r["id"], i, str(x)) for i, x in enumerate(levels)])
        a = Axis(r)
        self._add(a)
        self.warnings.append("registered %s as %s (%s)" % (key, typ, status))
        return a
