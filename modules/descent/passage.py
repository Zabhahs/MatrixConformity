"""The passage: a sphere's vessel opened, and its readings worked out from its essence.

Design: docs/design/essence.md, sections 2, 3.1, 5 and 6, and its Build plan ("The mechanism, in exact terms").
A take keeps the sphere's essence: its answers, the first readings of a chart or a page, its bookkeeping. A
reading made from that essence alone is worked out by one function, the home module's
`readings.work_out(essence, as_of)`, when a descent opens the vessel; it then leaves by the first channel of its
station's route. The station and the route are data (modules/structure/tree.json `ruling`); the registry's
`passages` rows (modules/profile/uprofile/registry/axes.json) name each reading's home and the function that
makes it. Nothing here names a station or a channel.

    open_take(module, take, block, as_of)  -> the take's values, opened
    open_snapshot(snapshot, as_of, modules) -> {"modules": {m: {observation, values, key_meta, history, extra}}}
    resolve_pointer(view, pointer)          -> the first stored answer at the end of a pointer chain

`descent.gather.as_of_view` opens every take it keeps through open_take. A take stored before the change holds
its readings; they are read as stored and only what the take lacks is filled (section 6).

What a home module's readings.py may declare besides HOME, VERSION, READINGS and work_out (each optional):
    SIDE_BLOCK_ANSWERS  {side-block field: instrument}: answers a take keeps in its side block today; they are
                        read into the Essence's answers (section 6: RAADS-R's `extra.items`, the QCAE, SOI-R and
                        AACS rows the store's export joins back into the side block)
    EARLIER_TAKES       True: the Essence's history holds the earlier takes of the module, oldest first, each an
                        Essence (PAS's replay, section 5 rule 6)
    ALL_ANSWER_SETS     True: every answer set of the module on or before the as-of date belongs to the take
                        (PAS's supplements); otherwise only the sets of the take's own session (observers)
    reread(values, observation, extra, as_of, default_ref) -> (values, notes)
                        the opening's last step for the current take: readings that depend on the date re-read
                        for the as-of date (Jyotish's running periods, section 6, C22)
    work_out_earlier(essence, as_of) -> dict
                        the readings of a take a later take replaced, where they differ from what the current take
                        shows (PAS: the take's own entry, without the supplements that outlive it)

What a take keeps besides its answer rows (step 0b): `readings_version`, the version of its home module's
functions it was scored under (a take that records it gets back every key its scorer made, a None among them);
`carried_over`, each group its session lacked and the earlier observation it came from, which the opening reads;
`unanswered`, the carry-over items its session showed and left unanswered.
"""
import copy
import importlib
import json
import os
from dataclasses import dataclass, field

from . import legacy

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = os.path.dirname(HERE)
AXES = os.path.join(MODULES, "profile", "uprofile", "registry", "axes.json")

# The modules whose removed keys (registry `held: "removed"`) open_take drops. Each group of the Build plan adds
# its modules when its scorer stops writing them ("The groups, in order"); none has yet, so nothing is dropped
# and no output moves.
DROP_REMOVED = frozenset()
# The take field that records the version of its home module's reading functions it was scored under (TC3-18).
# A take that records none was scored before versions were recorded: the module's current VERSION is used.
VERSION_FIELD = "readings_version"
POINTER = "pointer"
# The take field that names, for each group of answers its session lacked, the earlier observation of the same
# sphere the group was carried over from (section 5, rule 4): [{"instrument", "items" (the codes' prefix, "" for
# the whole instrument), "from" (the observation id; None when that session's answers are not in the profile)}].
# The opening reads the group from that observation, as the scorer did; the take keeps no copy of it.
CARRIED_OVER = "carried_over"
# The field that lists, for the groups that can be carried over, the items its session showed and left
# unanswered ({instrument: [codes]}): a later session carries a group over only from a complete set first.
UNANSWERED = "unanswered"
SUPERSEDED = "superseded_values"  # uprofile.ingest.SUPERSEDED: key observations a later one covers


@dataclass
class Essence:
    """One sphere's essence for one take, as `work_out` receives it (essence.md section 3.1).

    module       the namespace (its station comes from tree.json)
    take         the take's observation: provenance, scale fields, instrument_version
    answers      {instrument: {item: answer}}: the take's own answer rows, any carried-over group, and every
                 pointer already resolved (a value held in another record is looked up by open_take)
    answer_sets  the sphere's role-"responses" observations that belong to this take (observers of its session,
                 each with its rater), and for PAS every supplement set on or before the as-of date
    values       the take's stored keys (its essence and bookkeeping; in an old take, also its stored readings)
    extra        the take's own side block
    history      PAS: the earlier PAS takes and answer sets, oldest first, each an Essence (the replay of
                 section 5, rule 6); Da'at: every session record on or before the as-of date
    """
    module: str
    take: dict = field(default_factory=dict)
    answers: dict = field(default_factory=dict)
    answer_sets: list = field(default_factory=list)
    values: dict = field(default_factory=dict)
    extra: dict = field(default_factory=dict)
    history: list = field(default_factory=list)


# ---- where each module's readings are -----------------------------------------------------------
_REGISTRY = None


def registry_passages(path=None):
    """The registry's `passages` rows (one per reading worked out at a passage), and `held` per key."""
    global _REGISTRY
    if path is None and _REGISTRY is not None:
        return _REGISTRY
    with open(path or AXES, encoding="utf-8") as f:
        data = json.load(f)
    out = {"passages": data.get("passages") or [],
           "held": {a["key"]: a.get("held") for a in data.get("axes") or []}}
    if path is None:
        _REGISTRY = out
    return out


def readings_module(module):
    """The home module's readings.py for a namespace, found through the registry's `passages` rows (their
    `function`, e.g. "qcae.readings.work_out"); None for a namespace with no reading worked out."""
    for row in registry_passages()["passages"]:
        if row.get("home") == module and row.get("function"):
            return importlib.import_module(row["function"].rsplit(".", 1)[0])
    return None


def removed_keys(module):
    held = registry_passages()["held"]
    return {k for k, h in held.items() if h == "removed" and k.split(".", 1)[0] == module}


# ---- pointers -----------------------------------------------------------------------------------
def _observations(view):
    """Every observation a snapshot or as-of view holds: [(module, take dict)], takes and answer sets."""
    blocks = (view or {}).get("blocks") or (view or {}).get("modules") or {}
    out = []
    for mod, b in blocks.items():
        if not isinstance(b, dict):
            continue
        for t in b.get("history") or []:
            out.append((mod, t))
        out.append((mod, {"observation": b.get("observation"), "values": b.get("values") or {},
                          "answers": b.get("answers") or {}, "extra": b.get("extra") or {}}))
        for s in b.get("answer_sets") or []:
            out.append((mod, s))
        for k, meta in (b.get("key_meta") or {}).items():
            out.append((mod, {"observation": meta, "values": {k: (b.get("values") or {}).get(k)}}))
        # key observations a later one covers (the export keeps them on the main observation): a pointer made
        # before an answer was corrected still finds the answer it was made to
        for k, entries in ((b.get("observation") or {}).get(SUPERSEDED) or {}).items():
            for e in entries or []:
                if isinstance(e, dict) and e.get("role") == "key" and isinstance(e.get("observation"), dict):
                    out.append((mod, {"observation": e["observation"], "values": {k: e.get("value")}}))
    return out


def _find(view, oid):
    for mod, t in _observations(view):
        if ((t.get("observation") or {}).get("observation_id")) == oid:
            return mod, t
    return None, None


def resolve_pointer(view, pointer, _seen=None):
    """The first stored answer at the end of a pointer chain (essence.md section 1.2, TC3-11; C3 for the
    birth observation). pointer: {"observation_id", "item", optional "instrument", "via"}: the observation the
    answer was given in, and the item (an answer row's item, or a stored key such as subject.birth.lat).
    An answer that is itself a pointer ({"pointer": {...}}) is followed. None when the chain ends nowhere."""
    seen = set(_seen or ())
    oid = (pointer or {}).get("observation_id")
    if oid is None or oid in seen:
        return None
    seen.add(oid)
    _, t = _find(view, oid)
    if t is None:
        return None
    item, inst = str(pointer.get("item")), pointer.get("instrument")
    val = None
    answers = t.get("answers") or {}
    for name, rows in answers.items():
        if (inst is None or name == inst) and isinstance(rows, dict) and item in rows:
            val = rows[item]
            break
    else:
        vals = t.get("values") or {}
        if item in vals:
            val = vals[item]
    if isinstance(val, dict) and POINTER in val:
        return resolve_pointer(view, val[POINTER], seen)
    return val


# ---- opening a take -----------------------------------------------------------------------------
def _answer(v):
    return v.get("answer") if isinstance(v, dict) and "answer" in v else v


def _declared(module, name, default=None):
    rm = readings_module(module)
    return getattr(rm, name, default) if rm is not None else default


def take_answers(module, take, view=None, _seen=None):
    """{instrument: {item: answer}} of one take: answer rows it carries, answers its side block keeps (a take
    stored before answer rows; the module's SIDE_BLOCK_ANSWERS), every pointer resolved through the view, and each
    group it carried over read from the observation it names (CARRIED_OVER)."""
    answers = _own_answers(module, take, view)
    obs = take.get("observation") or {}
    seen = set(_seen or ()) | {obs.get("observation_id")}
    for c in obs.get(CARRIED_OVER) or []:
        inst, pre, src = c.get("instrument"), str(c.get("items") or ""), c.get("from")
        if not inst or not src or src in seen or view is None:
            continue  # carried over from a session whose answers are not in the profile: as stored
        _, s = _find(view, src)
        if s is None:
            continue
        rows = take_answers(module, s, view, seen).get(inst) or {}
        mine = {k: v for k, v in (answers.get(inst) or {}).items() if not str(k).startswith(pre)}
        mine.update({k: v for k, v in rows.items() if str(k).startswith(pre)})
        answers[inst] = mine
    if obs.get("birth_observation") and view is not None:  # a chart take's pointer to subject.birth (C3)
        lat = resolve_pointer(view, {"observation_id": obs["birth_observation"], "item": "subject.birth.lat"})
        if lat is not None:
            answers.setdefault("subject.birth", {})["lat"] = lat
    return answers


def _own_answers(module, take, view=None):
    answers = {}
    extra = take.get("extra") or {}
    for f, inst in (_declared(module, "SIDE_BLOCK_ANSWERS") or {}).items():
        a = extra.get(f)
        if isinstance(a, dict) and a:
            answers[inst] = {str(k): _answer(v) for k, v in a.items()}
    for inst, rows in (take.get("answers") or {}).items():
        if isinstance(rows, dict):
            answers.setdefault(inst, {}).update({str(k): v for k, v in rows.items()})
    for inst, rows in answers.items():
        for k, v in list(rows.items()):
            if isinstance(v, dict) and POINTER in v:
                rows[k] = resolve_pointer(view, v[POINTER])
    return answers


def _session(obs):
    return (obs or {}).get("session")


def _answer_sets(module, take, block, as_of):
    """The answer sets that belong to this take: those of its session (observers, linked by `take` or
    `session`); for a module that declares ALL_ANSWER_SETS, every set on or before the as-of date."""
    from .asof import to_date
    out = []
    every = bool(_declared(module, "ALL_ANSWER_SETS"))
    oid = (take.get("observation") or {}).get("observation_id")
    for s in block.get("answer_sets") or []:
        o = s.get("observation") or {}
        when = to_date(o.get("observed_at")) if o.get("observed_at") else None
        if as_of is not None and when is not None and when > to_date(as_of):
            continue
        if every or (o.get("take") and o.get("take") == oid) or \
                (_session(o) and _session(o) == _session(take.get("observation"))):
            out.append(s)
    return out


def essence_of(module, take, block=None, as_of=None, values=None, view=None, history=None):
    """The Essence of one take (section 3.1). values: the take's values as the opening reads them (stored keys,
    read forward when the take is older than its keys); default the take's own."""
    block = block or {}
    vals = dict(take.get("values") or {}) if values is None else dict(values)
    return Essence(module=module, take=copy.deepcopy(take.get("observation") or {}),
                   answers=take_answers(module, take, view), answer_sets=_answer_sets(module, take, block, as_of),
                   values=vals, extra=copy.deepcopy(take.get("extra") or {}), history=list(history or []))


def work_out(module, essence, as_of=None, earlier=False, keep_none=False):
    """The home module's readings of an essence, {key: value}; {} when the module has no readings.py or the take
    records a version of its functions that is not the module's (its stored readings then stand; keeping earlier
    versions callable is the owner's choice 7). A reading the function leaves at None is left out, unless
    keep_none: a take scored under the functions (it records their version) holds every key its scorer made,
    a None among them, and the opening gives it back as it was stored. earlier: the take is one a later take
    replaced (the module's `work_out_earlier` when it declares one: PAS, whose current take also shows the
    supplements that outlive it)."""
    rm = readings_module(module)
    if rm is None:
        return {}
    want = (essence.take or {}).get(VERSION_FIELD)
    if want is not None and str(want) != str(rm.VERSION):
        return {}
    fn = getattr(rm, "work_out_earlier", None) if earlier else None
    out = (fn or rm.work_out)(essence, as_of) or {}
    return {k: v for k, v in out.items() if keep_none or v is not None}


def open_take(module, take, block=None, as_of=None, *, view=None, earlier=None, current=True, default_ref=None,
              notes=None, side=True):
    """The take's values, opened (Build plan): its stored keys (a take older than its keys read forward by
    descent.legacy, as before), then every reading `work_out` returns for a key the take does not hold, then
    the removed keys dropped (modules in DROP_REMOVED), then, for the current take of a module that declares
    `reread` (Jyotish), the dated readings re-read for as_of unless as_of is the take's reference date.

    take: {"observation", "values", "extra", optional "answers"}; block: the snapshot block the take is from
    (answer sets, key observations); view: the snapshot pointers are followed in; earlier: the earlier takes of
    the module, oldest first (a module that declares EARLIER_TAKES replays them); default_ref: the reference
    date of a take that records none (the snapshot's as-of); notes: a list the dated re-read appends to;
    side: whether the legacy fill and the dated re-read read the take's side block (as_of_view: for the
    block's latest take only, as before the passage; the reading functions always receive it in the Essence).
    -> a new dict."""
    obs = take.get("observation") or {}
    extra = (take.get("extra") or None) if side else None
    vals = legacy.lift(module, take.get("values") or {}, extra, obs)
    history = []
    if _declared(module, "EARLIER_TAKES"):
        history = [essence_of(module, t, block, as_of, view=view) for t in earlier or []]
    ess = essence_of(module, take, block, as_of, vals, view, history)
    keep_none = obs.get(VERSION_FIELD) is not None
    filled = False
    for k, v in work_out(module, ess, as_of, earlier=not current, keep_none=keep_none).items():
        if k not in vals:
            vals[k], filled = v, True
    if filled:  # the legacy fill once more, on the stored keys and the readings together, as it ran on a take
        vals = legacy.lift(module, vals, extra, obs)  # that stored them all (it adds only what is missing)
    if module in DROP_REMOVED:
        for k in removed_keys(module):
            vals.pop(k, None)
    reread = _declared(module, "reread")
    if reread is not None and current and as_of is not None:
        vals, n = reread(vals, obs, extra or {}, as_of, default_ref)
        if notes is not None:
            notes.extend(n)
    return vals


def open_snapshot(snapshot, as_of=None, modules=None):
    """A snapshot-shaped document with every take opened, {"modules": {m: {"observation", "values", "key_meta",
    "history", "extra"}}}, for the readers that take a snapshot (the coordinate at a finish, M2; the query
    tool). modules: the namespaces to keep (all when None)."""
    from .gather import as_of_view
    view = as_of_view(snapshot, as_of)
    out = {}
    for m, b in view["blocks"].items():
        if modules is not None and m not in modules:
            continue
        out[m] = {"observation": copy.deepcopy(b["observation"]), "values": copy.deepcopy(b["values"]),
                  "key_meta": copy.deepcopy(b["key_meta"]), "history": copy.deepcopy(b["history"]),
                  "extra": copy.deepcopy(b["extra"])}
    return {"as_of": str(view["as_of"]), "snapshot_id": view["snapshot_id"], "subject_id": view["subject_id"],
            "modules": out}


def readings_block(gather, snapshot=None):
    """Every reading in a gather that its home module works out at a passage (registry `held: "passage"`), as
    the export's `readings` block lists it (essence.md section 9): {key: {"value", "home", "station", "passage",
    "route", "worked_out"}}. The station and the passage come from modules/structure/tree.json through the
    registry (uprofile.registry.passages), the route from the gather's stamp. `worked_out` is true when the take
    in `snapshot` did not store the value and the opening made it. A copy for whoever reads the export: the
    snapshot stays the one source."""
    try:
        from uprofile import registry
    except ImportError:  # modules/profile not on the path
        import sys
        sys.path.append(os.path.join(MODULES, "profile"))
        from uprofile import registry
    data = registry.load_data()
    held = registry.held(data)
    rows = {r["key"]: r for r in registry.passages(data)}
    stored = {}
    for m, b in ((snapshot or {}).get("modules") or {}).items():
        if isinstance(b, dict):
            stored[m] = set(b.get("values") or {})
    out = {}
    for k in sorted(gather.keys):
        row = rows.get(k)
        if row is None or held.get(k) != "passage":
            continue
        g = gather.keys[k]
        out[k] = {"value": g.value, "home": row.get("home"), "station": row.get("station"),
                  "passage": row.get("passage"), "route": list(g.route) if g.route is not None else None,
                  "worked_out": k not in stored.get(g.namespace, set())}
    return out


__all__ = ["Essence", "readings_block", "open_take", "open_snapshot", "resolve_pointer", "essence_of", "work_out", "take_answers",
           "readings_module", "DROP_REMOVED", "VERSION_FIELD"]
