"""The Yesod gather: Malkhut's only inlet (docs/audit/architecture-council/resolution.md section 2).

    snapshot(as_of) -> as-of view -> letters -> Da'at -> Tiferet relay -> Yesod gather -> outputs

`descend()` is what every output (resolver maps, insights, write-up) calls. Its input is a
profile snapshot in the modules/visualizer/schema/profile.schema.json format, as the Universal
Profile store's `snapshot(subject, as_of)` exports it. Status: proposed.
"""
import mclog
import copy
import json
import os
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timezone

from . import passage, pool
from .asof import to_date

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.dirname(HERE)
TREE = os.path.join(MODULES, "structure", "tree.json")

# Scale fields carried with the values as `measure` (resolution section 2.3, gather step 5).
MEASURE_FIELDS = ("aggregation", "form", "polarity_range", "polarity_feminine_high", "type_range", "value_range",
                  "test_form", "chart", "birth_time_uncertainty_min", "birth_time_sources", "ayanamsa", "as_of",
                  "model", "codebook_version", "lexicon_version", "coverage", "input_level")
# Every reading is a key (docs/VISION.md, fifteenth statement): nothing of a take's `extra` passes the gather.
# A take stored before its readings were keys is read forward by descent.legacy.lift, at read time.
# The Babylonian and Jyotish readings complement each other: both namespaces are gathered whenever
# both are stored (jyotish.* by the relay, babylonian.* with the lower stations)
# (implementation_plan.md D7); where only one reading can be shown, the outputs pick the
# one with the higher fidelity (modules/visualizer/resolver/fidelity.py).
# Stations below Tiferet whose namespaces the gather adds itself (resolution section 2.3, step 3).
LOWER = ("netzach", "hod", "yesod")
# Keys a closed gate does not hold back. The owner's decision of 2026-12-10 (writeup/tests/test_writeup.py
# SelfHarm): a positive self-harm answer is raised in the analysis, plainly. The insights and the write-up
# read the gather with Da'at's gates, as the scene does (docs/audit/data-chain/review.md 10); a Borderline
# take with no feed on has no coverage, and its gate would otherwise hide that answer. The scene never
# reads borderline.flags.* (resolver binder).
RAISED_THROUGH_GATES = ("borderline.flags.self_harm_positive",)
PREPARED = "_descent_as_of_view"
SUPERSEDED = "superseded_values"  # the store export's record of overridden dated values (uprofile/export.py)


class DescentError(Exception):
    """A snapshot the descent cannot read (for example one dated after the gather's as-of)."""


Route = tuple


@dataclass(frozen=True)
class Gathered:
    key: str
    value: object
    namespace: str
    station: str
    route: tuple
    letters: tuple
    observation_id: object = None
    surround: bool = False          # clarity.gate.*, clarity.<module>, clarity.daat, clarity.total
    via_routes: tuple = ()          # symbol.active only: the route of each binding's key, in order

    def to_json(self):
        d = {"value": self.value, "namespace": self.namespace, "station": self.station,
             "route": list(self.route) if self.route is not None else None, "letters": list(self.letters or ()),
             "observation_id": self.observation_id, "surround": self.surround}
        if self.via_routes:
            d["via_routes"] = [list(r) if r else None for r in self.via_routes]
        return d


@dataclass
class Gather:
    as_of: date
    snapshot_id: object
    keys: dict
    measure: dict = field(default_factory=dict)        # namespace -> scale fields
    closed: list = field(default_factory=list)         # namespaces with a closed gate
    unresolved: list = field(default_factory=list)     # {"where", "key", "reason"}
    subject_id: object = None
    snapshot_as_of: object = None
    history: dict = field(default_factory=dict)        # namespace -> [{key: value}] of earlier takes, oldest first
    notes: list = field(default_factory=list)
    provenance_data: dict = field(default_factory=dict, repr=False)

    def get(self, key, default=None):
        g = self.keys.get(key)
        return default if g is None else g.value

    def has(self, key):
        if key.endswith(".*"):
            p = key[:-1]
            return any(k.startswith(p) and g.value is not None for k, g in self.keys.items())
        g = self.keys.get(key)
        return g is not None and g.value is not None

    def route(self, key):
        g = self.keys.get(key)
        if g is None and key.endswith(".*"):
            g = next((v for k, v in sorted(self.keys.items()) if k.startswith(key[:-1])), None)
        return None if g is None or g.route is None else tuple(g.route)

    def values(self):
        return {k: g.value for k, g in self.keys.items()}

    def provenance(self):
        from .provenance import Provenance
        return Provenance(self)

    def to_json(self):
        return {"gather": "descent", "version": "1", "as_of": str(self.as_of),
                "snapshot_as_of": str(self.snapshot_as_of) if self.snapshot_as_of else None,
                "snapshot_id": self.snapshot_id, "subject_id": self.subject_id,
                "keys": {k: self.keys[k].to_json() for k in sorted(self.keys)},
                "measure": self.measure, "closed": self.closed, "unresolved": self.unresolved,
                "history": self.history, "notes": self.notes, "provenance": self.provenance_data}

    @classmethod
    def from_json(cls, d):
        keys = {}
        for k, g in d["keys"].items():
            keys[k] = Gathered(k, g["value"], g["namespace"], g["station"],
                               tuple(g["route"]) if g.get("route") is not None else None,
                               tuple(g.get("letters") or ()), g.get("observation_id"), bool(g.get("surround")),
                               tuple(tuple(r) if r else None for r in g.get("via_routes") or ()))
        return cls(to_date(d["as_of"]), d.get("snapshot_id"), keys, d.get("measure") or {}, d.get("closed") or [],
                   d.get("unresolved") or [], d.get("subject_id"), to_date(d.get("snapshot_as_of")),
                   d.get("history") or {}, d.get("notes") or [], d.get("provenance") or {})


# ---- the tree ---------------------------------------------------------------------------------
_TREE = None


def load_tree(path=None):
    global _TREE
    if path is None and _TREE is not None:
        return _TREE
    with open(path or TREE, encoding="utf-8") as f:
        t = json.load(f)
    if path is None:
        _TREE = t
    return t


def _route_for_key(tree, key):
    """audit.route_for_key() from modules/structure/audit.py."""
    from structure.audit import route_for_key
    return route_for_key(tree, key)


def station_of(tree, namespace):
    return tree["ruling"].get("namespace_stations", {}).get(namespace)


def relay_namespaces(tree):
    """Namespaces whose station's route passes Resh (path 9): what the Tiferet relay forwards."""
    r = tree["ruling"]
    ok = {s for s, route in r["routes"].items() if isinstance(route, list) and 9 in route}
    return {ns for ns, st in r["namespace_stations"].items() if st in ok}


def stamp(tree, key, value, namespace, observation_id=None, surround=False):
    """A Gathered with its station, route (ending in 10, Tav) and letters; None for a key with no route."""
    r = _route_for_key(tree, key)
    if r is None:
        return None
    st, route, letters = r
    return Gathered(key, value, namespace, st, tuple(route) if route is not None else None,
                    tuple(letters or ()), observation_id, surround)


# ---- as-of view of a snapshot -----------------------------------------------------------------
def _obs_date(o):
    return to_date((o or {}).get("observed_at"))


def _block_values(block):
    vals = block.get("values")
    if vals is None:  # open modules may carry keys directly
        vals = {k: v for k, v in block.items() if "." in k}
    return dict(vals)


def as_of_view(snapshot, as_of=None, modules=None):
    """Normalise a snapshot and keep what was observed on or before as_of (gather step 1).

    -> {"as_of", "snapshot_as_of", "snapshot_id", "subject_id", "notes",
        "blocks": {module: {"observation", "values", "key_meta", "history", "extra"}}}
    modules: open these only (all when None). A block does not depend on another being opened: takes are read from the snapshot."""
    if isinstance(snapshot, dict) and snapshot.get(PREPARED):
        if as_of is None or to_date(as_of) == snapshot["as_of"]:
            return snapshot
        snapshot = snapshot["source"]
    data = snapshot
    if "modules" not in data:  # a flat key object, optionally under "values"
        flat = data.get("values", data)
        mods = {}
        for k, v in flat.items():
            if "." in k:
                mods.setdefault(k.split(".", 1)[0], {"values": {}})["values"][k] = v
        data = {k: v for k, v in data.items() if k not in flat or k in ("as_of", "subject_id", "snapshot_id")}
        data["modules"] = mods
    snap_as_of = to_date(data.get("as_of")) if data.get("as_of") else None
    want = to_date(as_of) if as_of else (snap_as_of or date.today())
    if snap_as_of and snap_as_of > want:
        raise DescentError("snapshot %s is dated %s, after the gather's as-of %s; export the snapshot at %s"
                           % (data.get("snapshot_id"), snap_as_of, want, want))
    notes, blocks, dated_notes = [], {}, []
    for mod, block in (data.get("modules") or {}).items():
        if not isinstance(block, dict) or (modules is not None and mod not in modules):
            continue
        # each take keeps its own side block and answers (essence.md section 6): an earlier take carries them
        # when the snapshot gives them; the block's own belong to its latest take
        takes = [{"observation": h.get("observation") or {}, "values": dict(h.get("values") or {}),
                  "extra": h.get("extra") or {}, "answers": h.get("answers") or {}}
                 for h in block.get("history") or []]
        main = {"observation": block.get("observation") if isinstance(block.get("observation"), dict) else None,
                "values": _block_values(block), "extra": block.get("extra") or {}, "answers": block.get("answers") or {}}
        takes.append(main)
        dated = [t for t in takes if t["observation"] and _obs_date(t["observation"])]
        no_take = False
        if dated or main["observation"]:
            kept = [t for t in takes if t["observation"] is None or _obs_date(t["observation"]) is None
                    or _obs_date(t["observation"]) <= want]
            if len(kept) < len(takes):
                notes.append("%s: %d take(s) observed after %s left out" % (mod, len(takes) - len(kept), want))
            # the current take is the latest observation of role take (section 5, rule 1): an answer set is
            # never the current take
            kept = [t for t in kept if (t["observation"] or {}).get("role", "take") == "take"]
            if kept:
                main, earlier = kept[-1], kept[:-1]
            else:  # no take yet; a key observation on or before as_of still stands
                main, earlier, no_take = {"observation": None, "values": {}, "extra": {}, "answers": {}}, [], True
        else:
            earlier = []
        vals, key_meta = _key_values(takes, main, block, want, notes)
        if key_meta and main["observation"]:
            # a new take of a module that replays its takes (PAS) stores no reading, so a take, or a key observation it would
            # have given, that is later than a key observation the store still holds is found in the replay, and stands over
            # it, as its stored value did (a key observation wins a tie)
            far = datetime.max.replace(tzinfo=timezone.utc)
            for k, (v, when) in passage.dated_readings(mod, dict(main, values=vals), block, want, data, earlier).items():
                m = key_meta.get(k)
                if m is not None and when is not None and when > (_obs_time(m) or far):
                    vals[k] = v
                    del key_meta[k]
        # every take is opened through the passage (essence.md, Build plan): stored keys as stored, readings the
        # take lacks worked out by its home module's readings.py; the current Jyotish take re-dated last. Each
        # take is opened with its own side block: the block's for its latest take, a history entry's own for an
        # earlier one (none, in a snapshot that does not give history entries theirs)
        # The side block the opening's legacy fill and dated re-read use is as before: the block's, for its
        # latest take only (an earlier take kept for the date is read from its values); the Essence a reading
        # function receives always has the take's own side block.
        latest = main is takes[-1]
        vals = passage.open_take(mod, dict(main, values=vals), block, want, view=data, earlier=earlier,
                                 current=True, default_ref=snap_as_of, notes=dated_notes, side=latest)
        # an earlier take is opened with every other take the view keeps: a module that replays its takes (PAS)
        # stops the replay at the end of the take's own session, so a take scored with a later one of its session
        # is scored as it was (the session's last take is the one the profile's block was handed to)
        kept = earlier + [main]
        earlier = [dict(t, values=passage.open_take(mod, t, block, want, view=data,
                                                    earlier=[x for x in kept if x is not t],
                                                    current=False, side=False))
                   for t in earlier]
        if no_take and not key_meta:
            continue
        if no_take:  # as the export: the latest key observation is main
            main = {"observation": max(key_meta.values(), key=lambda m: _obs_time(m) or datetime.max.replace(
                tzinfo=timezone.utc)), "values": vals}
        out = {"observation": main["observation"], "values": vals, "key_meta": key_meta,
               "history": earlier, "extra": copy.deepcopy(block.get("extra") or {}) if main is takes[-1] else {}}
        if main is not takes[-1] and block.get("extra"):
            notes.append("%s: engine block left out with the later take" % mod)
        blocks[mod] = out
    view = {PREPARED: True, "source": snapshot, "as_of": want, "snapshot_as_of": snap_as_of,
            "snapshot_id": data.get("snapshot_id"), "subject_id": data.get("subject_id"),
            "notes": notes + dated_notes, "blocks": blocks}
    return view


def _obs_time(o):
    """observed_at as an aware datetime for ordering (a date alone is its midnight UTC); None if undated."""
    t = (o or {}).get("observed_at")
    if not t:
        return None
    t = str(t).strip()
    try:
        dt = datetime.fromisoformat((t + "T00:00:00" if len(t) == 10 else t).replace("Z", "+00:00"))
    except ValueError:
        dt = datetime.combine(to_date(t), datetime.min.time())
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _key_values(takes, main, block, want, notes):
    """The main take's values with each separately observed key set to its value as of want.

    A key's candidates: the main take's own value (dated by that take) and every key observation of the
    key on or before want (key_meta, and the store export's SUPERSEDED record of the values the merged
    `values` override). The latest stands; a key observation wins a tie, as in the export. -> (values,
    key_meta of the keys whose value is a key observation's)."""
    vals = dict(main["values"])
    block_main = main is takes[-1]
    latest = takes[-1]["values"]
    km_in = block.get("key_meta") or {}
    sup = (block.get("observation") if isinstance(block.get("observation"), dict) else {}) or {}
    sup = sup.get(SUPERSEDED) or {}
    key_meta = {}
    for k in list(km_in) + [k for k in sup if k not in km_in]:
        entries = sup.get(k) or []
        own = [e for e in entries if e.get("role") == "take"]
        if block_main:  # the block's values hold the key observation's value; the take's own is recorded apart
            take = (own[-1]["value"],) if own else (vals[k],) if k in vals and k not in km_in else ()
        else:
            take = (vals[k],) if k in vals else ()
        cands = [(km_in[k], latest[k])] if k in km_in and k in latest else []  # else moved out of `values`
        cands += [(e.get("observation") or {}, e.get("value")) for e in entries if e.get("role") == "key"]
        kept = []
        for m, v in cands:
            if _obs_date(m) and _obs_date(m) > want:  # a key observed on its own, after as_of
                notes.append("%s: observed %s, after %s; left out" % (k, m.get("observed_at"), want))
            else:
                kept.append((m, v))
        far = datetime.max.replace(tzinfo=timezone.utc)
        best = max(kept, key=lambda c: _obs_time(c[0]) or far, default=None)
        tt, bt = _obs_time(main["observation"]), best and (_obs_time(best[0]) or far)
        if take and (best is None or (tt is not None and tt > bt)):
            vals[k] = take[0]
        elif best is not None:
            vals[k] = best[1]
            key_meta[k] = best[0]
        else:
            vals.pop(k, None)
    return vals, key_meta


def _measure(obs):
    return {f: obs[f] for f in MEASURE_FIELDS if obs and obs.get(f) is not None}


def _provenance_fields(tree):
    return tuple(tree["ruling"].get("provenance_fields") or ())


def _is_surround(key, modules):
    parts = key.split(".")
    if parts[0] != "clarity" or len(parts) < 2:
        return False
    return parts[1] == "gate" or (len(parts) == 2 and (parts[1] in ("daat", "total") or parts[1] in modules))


# ---- the Tiferet relay ------------------------------------------------------------------------
@mclog.traced("descent.relay")
def tiferet_relay(snapshot, daat, tree=None):
    """Forward every namespace of Keter, Da'at, Chokhmah, Binah, Chesed, Gevurah and Tiferet intact,
    each key tagged with its station and route. Every reading is a key of its namespace (the engines'
    frame, period lists and sky detail included); nothing is relayed from a take's extra.
    No gate, no merge, no arithmetic. -> {key: Gathered}"""
    tree = tree or load_tree()
    view = as_of_view(snapshot)
    relayed = relay_namespaces(tree)
    out = {}
    for mod, b in view["blocks"].items():
        oid = (b["observation"] or {}).get("observation_id")
        for k, v in b["values"].items():
            ns = k.split(".", 1)[0]
            if ns not in relayed:
                continue
            km = b["key_meta"].get(k) or {}
            g = stamp(tree, k, v, ns, km.get("observation_id", oid))
            if g:
                out[k] = g
    modules = set(view["blocks"]) | set(tree["ruling"].get("namespace_stations", {}))
    for k, v in (daat or {}).items():
        if k.split(".", 1)[0] in relayed:
            g = stamp(tree, k, v, k.split(".", 1)[0], None, _is_surround(k, modules))
            if g:
                out[k] = g
    return out


# ---- the Yesod gather -------------------------------------------------------------------------
@mclog.traced("descent.gather")
def yesod_gather(relay, snapshot, daat, active_symbols, tree=None, as_of=None):
    """Gates, the lower stations, route stamps, measure, refusals (resolution section 2.3)."""
    tree = tree or load_tree()
    view = as_of_view(snapshot, as_of)
    ns_st = tree["ruling"].get("namespace_stations", {})
    daat = daat or {}
    # 2. gates, applied once
    closed = sorted(m for m in set(view["blocks"]) | set(ns_st)
                    if daat.get("clarity.gate." + m) is False)
    keys, unresolved, withheld = {}, [], {}
    for k, g in relay.items():
        if g.namespace in closed and not g.surround and k not in RAISED_THROUGH_GATES:
            withheld[k] = g.value   # POOL counts the items of a withheld share as shown, never its answers (X30)
            continue
        keys[k] = g
    notes = list(view["notes"])
    # 3. lower stations: soir (Tzadi), babylonian, intake and journal (Qof), anima_animus (at Yesod)
    for mod, b in view["blocks"].items():
        oid = (b["observation"] or {}).get("observation_id")
        for k, v in b["values"].items():
            ns = k.split(".", 1)[0]
            st = ns_st.get(ns)
            if st is None:
                unresolved.append({"where": "modules.%s" % mod, "key": k, "reason": "namespace %s has no station" % ns})
                continue
            if st in ("malkhut", "vessels"):
                unresolved.append({"where": "modules.%s" % mod, "key": k,
                                   "reason": "%s is Malkhut's own record; outputs do not read it as a source" % ns})
                continue
            if st not in LOWER:
                continue
            if ns in closed:
                withheld[k] = v
                continue
            km = b["key_meta"].get(k) or {}
            g = stamp(tree, k, v, ns, km.get("observation_id", oid))
            if g:
                keys[k] = g
    # POOL (resolutions T1, T5): the polar positions made of the shares that arrived after the gates; stored by no take
    for k, v in pool.pool({k: g.value for k, g in keys.items()}, withheld).items():
        g = stamp(tree, k, v, k.split(".", 1)[0])
        if g:
            keys[k] = g
    # letters: symbol.active, each binding with the route of its key
    if active_symbols is not None:
        routes = []
        for s in active_symbols:
            via = s.get("via") or {}
            k = via.get("key") or (via.get("dimension") or "").replace(".*", ".x")
            r = _route_for_key(tree, k) if k else None
            routes.append(tuple(r[1]) if r and r[1] else None)
        keys["symbol.active"] = Gathered("symbol.active", active_symbols, "symbol", ns_st.get("symbol", "letters"),
                                         None, (), None, False, tuple(routes))
    # 5. measure and the provenance the view may open
    measure, prov, history = {}, {}, {}
    pf = _provenance_fields(tree)
    for mod, b in view["blocks"].items():
        if mod in closed:
            continue
        ns = mod
        st = ns_st.get(ns)
        if st is None or st in ("malkhut", "vessels"):
            continue
        m = _measure(b["observation"])
        if m:
            measure[ns] = m
        if b["observation"]:
            prov[ns] = {"observation": {f: b["observation"][f] for f in pf if f in b["observation"]},
                        "key_meta": {k: {f: v[f] for f in pf if f in v} for k, v in b["key_meta"].items()
                                     if k in keys},
                        "history": [{f: t["observation"][f] for f in pf if f in (t["observation"] or {})}
                                    for t in b["history"]]}
        if b["history"]:
            history[ns] = [{k: v for k, v in t["values"].items() if k in keys or k.split(".", 1)[0] == ns}
                           for t in b["history"]]
        for k, km in b["key_meta"].items():
            mk = _measure(km)
            if mk and k in keys:
                measure.setdefault(ns, {}).setdefault("keys", {})[k] = mk
    return Gather(view["as_of"], view["snapshot_id"], keys, measure, closed, unresolved, view["subject_id"],
                  view["snapshot_as_of"], history, notes, prov)


def stored_symbols(snapshot):
    """symbol.active as the snapshot stores it (the resolver's binding step writes it)."""
    view = as_of_view(snapshot)
    b = view["blocks"].get("symbol")
    return None if b is None else b["values"].get("symbol.active")


@mclog.traced("descent.descend")
def descend(snapshot, tree=None, lexicon=None, as_of=None, daat=None, bind=None):
    """What every output calls: snapshot -> letters -> Da'at -> relay -> gather.

    snapshot: profile.schema.json document (the store's snapshot(subject, as_of)), or a flat key object.
    lexicon, bind: bind(view, lexicon) -> symbol.active. Without a binder the stored symbol.active is used
        (no Python binder exists yet; the resolver's step 2 writes it; proposed).
    daat: the clarity main phase's clarity.* keys, or a callable(view) -> dict. None: no clarity keys,
        every gate open (no Python clarity main phase exists yet; proposed).
    """
    tree = tree or load_tree()
    view = as_of_view(snapshot, as_of)
    active = bind(view, lexicon) if bind else stored_symbols(view)
    d = daat(view) if callable(daat) else (daat or {})
    relay = tiferet_relay(view, d, tree)
    return yesod_gather(relay, view, d, active, tree, view["as_of"])


def load_gathered(path):
    with open(path, encoding="utf-8") as f:
        return Gather.from_json(json.load(f))


__all__ = ["Gathered", "Gather", "DescentError", "tiferet_relay", "yesod_gather", "descend", "as_of_view",
           "load_tree", "load_gathered", "relay_namespaces", "stamp", "replace"]
