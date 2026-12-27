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
    reaching(module)                        -> the modules that reach the sphere `module` sits on (Tiferet's intake, M2)
    dated_readings(module, take, ...)       -> {key: (value, when)} of a module that replays its takes (PAS): what the gather
                                               sets against the key observations the store still holds

`descent.gather.as_of_view` opens every take it keeps through open_take. A take stored before the change holds
its readings; they are read as stored and only what the take lacks is filled (section 6).

What a home module's readings.py may declare besides HOME, VERSION, READINGS and work_out (each optional):
    SIDE_BLOCK_ANSWERS  {side-block field: instrument}: answers a take keeps in its side block today; they are
                        read into the Essence's answers (section 6: RAADS-R's `extra.items`, the QCAE, SOI-R and
                        AACS rows the store's export joins back into the side block)
    SIBLING_ANSWERS     the modules of the same sphere whose latest take's answers the Essence also holds (Anima / Animus: the
                        AACS answers its polar line MF is made of); the take's own answers win where both hold an instrument
    SECOND_COPIES       the side-block fields that are a second copy of answers the take's answer rows (or the
                        observation it carried them over from) hold: the exam runner leaves each out of a new take
                        when the opening gets the same answers without it (X21, statement 28; with an optional
                        same_answers(field, copy, rows, take) -> bool that says when). A take stored before keeps
                        the field and the opening reads it as before
    LEGACY_FILL         False: a take that records readings_version is not read forward by descent/legacy.py (PAS: some of
                        its readings are stored with the take, the rest worked out, and a signal made from the stored
                        ones alone would leave out the others)
    work_out_dated(essence, as_of) -> {key: (value, when)}
                        PAS: the replay's readings, each with the time of what gave it (dated_readings; the gather)
    SIDE_BLOCK_COPIES, shown_block(essence), session_exact(before, after, entries, takes)
                        PAS, which replays its takes: the side-block fields that repeat a value the take holds
                        (drop_side_copies); the profile block the scorer is handed when the takes store no reading
                        (shown_block); and the pairs the exam runner compares before it stores less (session_exact)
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
`about_you_from` (FACTS_FROM), the observation each "About you" answer its readings were made with was given in; the
opening reads each through its pointer and gives the function the answers as the instrument ABOUT_YOU (SOI-R's norm
position, T8 of docs/OPEN-ITEMS.md).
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

# The modules whose group of the Build plan is done ("The groups, in order"): their scorer stores only the essence
# on a new take (stored_part), and open_take drops their removed keys (registry `held: "removed"`) from every take,
# old ones included. Group 1 (2026-12-13): consistency, journal and intake. Group 2 (2026-12-13): jyotish and
# babylonian (they hold no removed key; their new takes store no reading their function works out equal). Group 3
# (2026-12-19): qcae, raadsr, soir and aacs (qcae.total, soir.norm.z.global and soir.norm.mean.global are removed). Group 4
# (2026-12-20): anima_animus (its 13 removed keys are listed in the registry). Group 5 (2026-12-20): pas (its 16
# removed keys are listed in the registry). Group 6 (2026-12-20): borderline (its 31 removed keys are listed in the
# registry; the coordinate and the feed switches, made where the spheres meet, stay stored: Q4).
DROP_REMOVED = frozenset({"consistency", "journal", "intake", "jyotish", "babylonian", "qcae", "raadsr", "soir", "aacs",
                          "anima_animus", "pas", "borderline"})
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
# The take field that names the "About you" facts a take's readings were made with, as the observation each was
# given in: {profile key: observation id}. The opening reads each fact through its pointer (the SOI-R norm position
# is worked out from the birth date and the sex it was scored with; T8 of docs/OPEN-ITEMS.md). The facts reach the
# function as the answers of the instrument ABOUT_YOU, item by profile key.
FACTS_FROM = "about_you_from"
ABOUT_YOU = "About you"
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

    # Not a field (section 3.1 fixes the seven): beside the answers, {instrument: {item}} of those the take holds only by pointer,
    # set by essence_of. An answer held by pointer is another sphere's answer, counted where it was given: the polar shares skip it,
    # as score.py skips a row filled `via` another item.
    pointed = None


# ---- where each module's readings are -----------------------------------------------------------
_REGISTRY = None


def registry_passages(path=None):
    """The registry's `passages` rows (one per reading worked out at a passage), `held` and `types` per key, `homes` per module."""
    global _REGISTRY
    if path is None and _REGISTRY is not None:
        return _REGISTRY
    with open(path or AXES, encoding="utf-8") as f:
        data = json.load(f)
    out = {"passages": data.get("passages") or [],
           "held": {a["key"]: a.get("held") for a in data.get("axes") or []},
           "types": {a["key"]: a.get("type") for a in data.get("axes") or []},
           "homes": {}}  # {home: the module its readings are made in}, from the first row of the home that names a function
    for r in out["passages"]:
        if r.get("function"):
            out["homes"].setdefault(r.get("home"), r["function"].rsplit(".", 1)[0])
    if path is None:
        _REGISTRY = out
    return out


def readings_module(module):
    """The home module's readings.py for a namespace, found through the registry's `passages` rows (their
    `function`, e.g. "qcae.readings.work_out"); None for a namespace with no reading worked out."""
    name = registry_passages()["homes"].get(module)
    return importlib.import_module(name) if name else None


def polar_keys():
    """The keys of the polar readings (group 7: the 6 one-sphere lines and the 40 shares), found by the registry's passages rows
    that carry a `polar` field. They are worked out for any take that holds an answer of the sphere, even a partial one, so a
    reader that asks whether a sphere has a reading to show (Da'at's coverage) does not count them."""
    return {r["key"] for r in registry_passages()["passages"] if r.get("polar")}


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


def take_answers(module, take, view=None, _seen=None, pointed=None):
    """{instrument: {item: answer}} of one take: answer rows it carries, answers its side block keeps (a take
    stored before answer rows; the module's SIDE_BLOCK_ANSWERS), every pointer resolved through the view, and each
    group it carried over read from the observation it names (CARRIED_OVER). pointed: a dict the call fills with
    {instrument: {item}} of the answers the take holds only by pointer (those it carried over, as the source held them)."""
    pointed = {} if pointed is None else pointed
    answers = _own_answers(module, take, view, pointed)
    obs = take.get("observation") or {}
    seen = set(_seen or ()) | {obs.get("observation_id")}
    for c in obs.get(CARRIED_OVER) or []:
        inst, pre, src = c.get("instrument"), str(c.get("items") or ""), c.get("from")
        if not inst or not src or src in seen or view is None:
            continue  # carried over from a session whose answers are not in the profile: as stored
        _, s = _find(view, src)
        if s is None:
            continue
        sub = {}
        rows = take_answers(module, s, view, seen, sub).get(inst) or {}
        mine = {k: v for k, v in (answers.get(inst) or {}).items() if not str(k).startswith(pre)}
        mine.update({k: v for k, v in rows.items() if str(k).startswith(pre)})
        answers[inst] = mine
        pointed[inst] = {k for k in pointed.get(inst, ()) if not str(k).startswith(pre)} | \
            {k for k in sub.get(inst, ()) if str(k).startswith(pre)}
    if obs.get(FACTS_FROM) and view is not None:  # the "About you" facts the take's readings were made with (T8)
        for k, oid in (obs[FACTS_FROM] or {}).items():
            v = resolve_pointer(view, {"observation_id": oid, "item": k})
            if v is not None:
                answers.setdefault(ABOUT_YOU, {})[k] = v
    if obs.get("birth_observation") and view is not None:  # a chart take's pointer to subject.birth (C3)
        lat = resolve_pointer(view, {"observation_id": obs["birth_observation"], "item": "subject.birth.lat"})
        if lat is not None:
            answers.setdefault("subject.birth", {})["lat"] = lat
    return answers


def _own_answers(module, take, view=None, pointed=None):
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
                if pointed is not None:
                    pointed.setdefault(inst, set()).add(k)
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


_PLAIN = (str, int, float, bool, type(None))


def _clone(x):
    """copy.deepcopy for a snapshot's dicts, lists and plain values, without its memo of every object met (several times
    faster). Two references to one list inside what is copied become two lists; anything not plain goes to deepcopy."""
    t = type(x)
    if t is dict:
        return {k: _clone(v) for k, v in x.items()}
    if t is list:
        return [_clone(v) for v in x]
    return x if t in _PLAIN else copy.deepcopy(x)


def essence_of(module, take, block=None, as_of=None, values=None, view=None, history=None, sibling_until=None):
    """The Essence of one take (section 3.1). values: the take's values as the opening reads them (stored keys,
    read forward when the take is older than its keys); default the take's own. sibling_until: the date the answers of a
    sibling module (SIBLING_ANSWERS) are read up to; default as_of (an earlier take is given its own date)."""
    block = block or {}
    vals = dict(take.get("values") or {}) if values is None else dict(values)
    pointed = {}
    answers = take_answers(module, take, view, None, pointed)
    for sib in _declared(module, "SIBLING_ANSWERS") or ():
        sp = {}
        for inst, rows in _sibling_answers(sib, view, sibling_until or as_of, sp).items():
            if inst not in answers:
                answers[inst] = rows
                if sp.get(inst):
                    pointed[inst] = set(sp[inst])
    ess = Essence(module=module, take=_clone(take.get("observation") or {}),
                  answers=answers, answer_sets=_answer_sets(module, take, block, as_of),
                  values=vals, extra=_clone(take.get("extra") or {}), history=list(history or []))
    ess.pointed = pointed
    return ess


def _sibling_answers(sibling, view, as_of=None, pointed=None):
    """The answers of the latest take of another module of the same sphere on or before as_of (the view's date), as its
    own opening reads them: what a module that declares SIBLING_ANSWERS (Anima / Animus, whose polar line MF has questions
    of the AACS) adds to its essence. {} when the view holds no take of the module. No reading is made from them here."""
    from .asof import to_date
    b = ((view or {}).get("blocks") or (view or {}).get("modules") or {}).get(sibling)
    if not isinstance(b, dict):
        return {}
    takes = list(b.get("history") or []) + [{"observation": b.get("observation"), "values": b.get("values") or {},
                                              "answers": b.get("answers") or {}, "extra": b.get("extra") or {}}]
    want = to_date(as_of) if as_of is not None else None
    kept = [t for t in takes if (t.get("observation") or {}).get("role", "take") == "take"
            and (t.get("observation") or {}).get("observed_at")
            and (want is None or to_date(t["observation"]["observed_at"]) <= want)]
    if not kept:
        return {}
    return take_answers(sibling, kept[-1], view, None, pointed)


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
    if module in DROP_REMOVED and want is not None:
        # a take a done group's scorer may have stored without its readings (it records the version): each reading
        # in the form the store would have read the stored value back in. A take that records no version was stored
        # with its readings, and a reading filled into it is given as the function returns it, as before.
        out = {k: as_stored(k, v) for k, v in out.items()}
    return {k: v for k, v in out.items() if keep_none or v is not None}


def as_stored(key, value):
    """A value in the form the profile store reads it back (uprofile.registry number_as_read, which Axis.decode
    uses): a whole number held as a float in a key of type integer or number comes back as an int (1.0 is read as
    1). Other values as they are."""
    return _uregistry().number_as_read(registry_passages()["types"].get(key), value)


def _same(key, worked_out, stored):
    """Whether a reading worked out equals the value stored for it, both in the form the store reads them back."""
    a, b = as_stored(key, worked_out), as_stored(key, stored)
    return a == b and type(a) is type(b)


def _uregistry():
    """uprofile.registry (modules/profile put on the path when it is not)."""
    try:
        from uprofile import registry
    except ImportError:  # modules/profile not on the path
        import sys
        sys.path.append(os.path.join(MODULES, "profile"))
        from uprofile import registry
    return registry


def _lift(module, values, extra, obs):
    """The first legacy fill (descent/legacy.py: readings a take older than its keys lacks, made from what it stores). A
    take that records readings_version was scored since the version was recorded (after the old build, before or after
    its group was done), and a module that declares LEGACY_FILL = False (PAS) is not read forward from what the take stores: a take of its own stores some readings and not others, and a signal
    made from the stored readings alone would leave out those it no longer stores. The fill that runs once the function
    has given the readings back (open_take, after `work_out`) stays: it then reads the whole of the take."""
    if (obs or {}).get(VERSION_FIELD) is not None and not _declared(module, "LEGACY_FILL", True):
        return dict(values)
    return legacy.lift(module, values, extra, obs)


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
    vals = _lift(module, take.get("values") or {}, extra, obs)
    history = []
    if _declared(module, "EARLIER_TAKES"):
        history = [essence_of(module, t, block, as_of, view=view) for t in earlier or []]
    ess = essence_of(module, take, block, as_of, vals, view, history,
                     None if current else (obs.get("observed_at") or None))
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


def dated_readings(module, take, block=None, as_of=None, view=None, earlier=None):
    """{key: (value, when)}: the readings a module that replays its takes (EARLIER_TAKES: PAS) works out for a take, each with
    the time of what gave it (the module's `work_out_dated`). A new take of such a module stores no reading, so the gather
    cannot tell from the take's values that a take, or a key observation a take would have given, is later than a key
    observation the store still holds (a session that gave the supplements alone stores some): it asks here, and the later
    stands, as it did when the take stored its readings (descent.gather, `_key_values`). {} for a take that records no
    readings_version (it holds its readings and is read as stored) and for a module that does not declare it.
    take: {"observation", "values", "extra", "answers"}; earlier: the earlier takes, oldest first."""
    rm = readings_module(module)
    obs = take.get("observation") or {}
    if rm is None or not getattr(rm, "work_out_dated", None) or obs.get(VERSION_FIELD) is None:
        return {}
    if str(obs[VERSION_FIELD]) != str(rm.VERSION):
        return {}
    block = block or {}
    history = [essence_of(module, t, block, as_of, view=view) for t in earlier or []]
    return rm.work_out_dated(essence_of(module, take, block, as_of, None, view, history), as_of) or {}


def stored_part(module, take, view=None):
    """The values a new take of `module` stores, once its group is done (Build plan, "The groups, in order"; the
    module is in DROP_REMOVED): the take's values without each key of the module the registry holds `removed`, and
    without each `passage` key the home module's function works out, equal, from the take's own essence (its
    answers and the values that stay). A passage key its passages row marks `not_made`, or one the
    essence does not give back equal, stays stored: it is then the one source of that value. A module whose group is not done keeps
    every value. take: {"observation", "values", "extra", "answers"}. -> a new dict."""
    vals = dict(take.get("values") or {})
    if module not in DROP_REMOVED:
        return vals
    reg = registry_passages()
    held = reg["held"]
    # rows marked not_made (the function does not make the reading): the take keeps the value
    unmade = {r["key"] for r in reg["passages"] if r.get("not_made")}
    own = lambda k: k.split(".", 1)[0] == module
    rest = {k: v for k, v in vals.items() if not (own(k) and held.get(k) in ("passage", "removed"))}
    ess = essence_of(module, take, values=rest, view=view)
    got = work_out(module, ess, keep_none=True)
    out = {}
    for k, v in vals.items():
        if own(k) and held.get(k) == "removed":
            continue
        if own(k) and held.get(k) == "passage" and k not in unmade and k in got and _same(k, got[k], v):
            continue
        out[k] = v
    # what the opening will read is the take as stored, the readings kept among it: a reading left out must still come
    # back equal from that (a Jyotish take that keeps one dated reading has the others read as stored, not worked out)
    while True:
        back = work_out(module, essence_of(module, take, values=out, view=view), keep_none=True)
        lost = [k for k, v in vals.items() if k not in out and own(k) and held.get(k) == "passage"
                and not (k in back and _same(k, back[k], v))]
        if not lost:
            return out
        out.update({k: vals[k] for k in lost})


def removed_key(module, key):
    """Whether `key` is one of the module's keys the registry holds `removed` and the module's group is done: a new
    observation never stores it, and the opening drops it from every take."""
    return module in DROP_REMOVED and key.split(".", 1)[0] == module and registry_passages()["held"].get(key) == "removed"


def worked_out_key(module, key):
    """Whether a new take of a done group's module (DROP_REMOVED) leaves `key` out of its own values when the replay of
    the module gives it back for the whole session (`session_exact`): the registry holds it `passage`, and its row is not
    marked `not_made`. A key of another module is never left out. (A row marked `kept_stored` is left out of a take too:
    the mark says the reading is still stored as a key observation of a session with no take, `key_observation_kept`.)"""
    if module not in DROP_REMOVED or key.split(".", 1)[0] != module:
        return False
    reg = registry_passages()
    return reg["held"].get(key) == "passage" and not any(
        r["key"] == key and r.get("not_made") for r in reg["passages"])


def key_observation_kept(module, key):
    """Whether a session of `module` with no take of it (its supplements given alone) still stores `key` as a key
    observation: the registry's passages row is marked `kept_stored`. That key observation is what gives the profile its
    block for the module, with the block's observation (the date and the scale fields the clarity reads), when no take
    does; it is stored as the scorer made it, equal to the reading the function gives back."""
    return module in DROP_REMOVED and any(
        r["key"] == key and r.get("home") == module and r.get("kept_stored") for r in registry_passages()["passages"])


def drop_side_copies(module, entry):
    """Leave out of a new take's side block each field the module declares in SIDE_BLOCK_COPIES that only repeats a value
    the take holds. A declaration is (path, of): path, the keys down the side block ("*" for every key of a level), and of,
    what the field repeats: a registry key with "{}" for the key the "*" matched (`"pas.{}.primitive"`), among the take's
    values, or (instrument, {key matched: item}), an answer among its rows. The field goes only when it equals what it
    repeats; a level left empty goes with it. A field the take does not hold, or that differs, stays (X21, statement 28).
    -> the paths dropped."""
    extra = entry.get("extra") or {}
    vals = entry.get("values") or {}
    rows = entry.get("answers") or {}
    gone = []

    def repeated(of, star):
        if isinstance(of, (tuple, list)):
            return (rows.get(of[0]) or {}).get(of[1].get(star))
        return vals.get(of.format(star))

    def walk(node, path, rest, of, star):
        if not rest or not isinstance(node, dict):
            return
        for key in (list(node) if rest[0] == "*" else [rest[0]]):
            if key not in node:
                continue
            st = key if rest[0] == "*" else star
            if len(rest) > 1:
                walk(node[key], path + (key,), rest[1:], of, st)
                continue
            src = repeated(of, st)
            if src is not None and node[key] == src and type(node[key]) is type(src):
                del node[key]
                gone.append(path + (key,))

    for path, of in _declared(module, "SIDE_BLOCK_COPIES") or ():
        walk(extra, (), tuple(path), of, None)
    for path in gone:  # a level the drop left empty goes with it (one that was empty before stays)
        for n in range(len(path) - 1, 0, -1):
            node = extra
            for k in path[:n - 1]:
                node = node.get(k) if isinstance(node, dict) else None
            if not isinstance(node, dict) or not isinstance(node.get(path[n - 1]), dict) or node[path[n - 1]]:
                break
            del node[path[n - 1]]
    return gone


def disagreements(snapshot, as_of=None):
    """Every reading a take of a done group's module (DROP_REMOVED) stores although its home function, given the
    take's essence, gives back another value: {module: [{"take", "key", "stored", "worked_out"}]}, the modules with
    none left out. stored_part keeps such a reading on a new take, so that nothing is lost; this lists it, so that the
    before-and-after comparison (tools/compare) shows a function that no longer gives back what the scorer made.
    A take whose function gives nothing back (an older shape, a take stored before its answers) is not listed: its
    stored readings stand (section 6). snapshot: the store's snapshot (`{"modules": {m: block}}`)."""
    reg = registry_passages()
    held = reg["held"]
    unmade = {r["key"] for r in reg["passages"] if r.get("not_made")}
    out = {}
    for module in sorted(DROP_REMOVED):
        block = ((snapshot or {}).get("modules") or {}).get(module)
        if not isinstance(block, dict):
            continue
        takes = list(block.get("history") or []) + [{"observation": block.get("observation"),
                                                     "values": block.get("values") or {},
                                                     "answers": block.get("answers") or {},
                                                     "extra": block.get("extra") or {}}]
        rows = []
        replays = bool(_declared(module, "EARLIER_TAKES"))  # PAS: each take is opened with every other take
        for n, t in enumerate(takes):
            vals = t.get("values") or {}
            own = {k: v for k, v in vals.items() if k.split(".", 1)[0] == module and held.get(k) == "passage"
                   and k not in unmade}
            if not own:
                continue
            if replays and (t.get("observation") or {}).get(VERSION_FIELD) is None:
                continue  # a take that holds its readings and no answers is read as stored (it enters the replay as stored)
            rest = {k: v for k, v in vals.items() if k not in own}  # what the opening reads beside the readings
            history = [essence_of(module, x, block, as_of, view=snapshot) for x in takes if x is not t] if replays else None
            got = work_out(module, essence_of(module, t, block, as_of, rest, snapshot, history), as_of,
                           earlier=replays and n < len(takes) - 1, keep_none=True)
            for k in sorted(own):
                if k in got and not _same(k, got[k], own[k]):
                    rows.append({"take": (t.get("observation") or {}).get("observation_id"), "key": k,
                                 "stored": own[k], "worked_out": got[k]})
        if rows:
            out[module] = rows
    return out


def as_scored(snapshot, modules):
    """The store's snapshot as a reader of the raw snapshot saw it before a module's group was done: the current take
    of each of `modules` whose group is done (DROP_REMOVED) and that was stored without its readings (it records
    readings_version) gets back the readings its scorer made, worked out for the take's own date (open_take with no
    as-of date: Jyotish's running periods for the engine's own as-of, as the take stored them). A take stored with
    its readings, and every other module, stay as stored. The Borderline coordinate's feeds read it at
    a finish until Tiferet took in an opened document (essence.md section 2.2, M2, built after group 6: the pipeline now hands
    the scorer `open_snapshot`); kept for a reader of a raw snapshot that wants the take's own date.
    -> a new snapshot; the one given is not changed."""
    out = copy.deepcopy(snapshot) if snapshot else snapshot
    for m in modules or ():
        b = ((out or {}).get("modules") or {}).get(m)
        if m not in DROP_REMOVED or not isinstance(b, dict) or not (b.get("observation") or {}).get(VERSION_FIELD):
            continue
        take = {"observation": b["observation"], "values": b.get("values") or {}, "extra": b.get("extra") or {},
                "answers": b.get("answers") or {}}
        b["values"] = open_take(m, take, b, None, view=snapshot, earlier=list(b.get("history") or []))
    return out


def _replay_essences(module, block, takes, snapshot):
    """The Essence of the last of `takes` (an empty one when there is none), with the earlier ones as its history: the
    form a module that replays its takes (EARLIER_TAKES) is handed. block: the snapshot block (its answer sets)."""
    takes = [dict(t, values=t.get("values") or {}) for t in takes]
    history = [essence_of(module, t, block, None, view=snapshot) for t in takes[:-1]]
    main = takes[-1] if takes else {"observation": {}, "values": {}, "extra": {}, "answers": {}}
    vals = _lift(module, main["values"], main.get("extra") or {}, main.get("observation") or {})
    return essence_of(module, main, block, None, vals, snapshot, history)


def _past_takes(block):
    """The takes a snapshot block holds, oldest first: its earlier takes, then its current take."""
    out = list(block.get("history") or [])
    if block.get("observation"):
        out.append({"observation": block["observation"], "values": block.get("values") or {},
                    "extra": block.get("extra") or {}, "answers": block.get("answers") or {}})
    return out


def shown_block(module, snapshot):
    """The block the profile showed for `module` before its group was done, {"values", "key_meta"}: for a module whose
    readings function declares `shown_block(essence)` (PAS, whose scorer is handed the profile's current block: its
    readings and the key observations that outlive a take). The block is made again from the stored takes and the
    answers, as the gather reads them, so a new take that stores no reading hands the scorer what the stored one did.
    None when the module declares none, has no block in the snapshot, or neither its takes nor its answer sets record
    readings_version (a profile all of whose takes hold their readings: the stored block is what the scorer is handed,
    as before)."""
    fn = _declared(module, "shown_block")
    block = ((snapshot or {}).get("modules") or {}).get(module)
    if fn is None or not isinstance(block, dict):
        return None
    takes = _past_takes(block)
    sets = [s.get("observation") or {} for s in block.get("answer_sets") or []]
    if not any((o or {}).get(VERSION_FIELD) for o in [t.get("observation") for t in takes] + sets):
        return None
    return fn(_replay_essences(module, block, takes, snapshot))


def session_exact(module, snapshot, entries, sets, report=None):
    """For a module that replays its takes (PAS): whether the readings the opening will work out after a session is
    stored equal the readings the profile shows after the entries the scorer made are stored, and each take's own
    readings equal those the opening works out for it as an earlier take. A session for which they differ is stored as
    the scorer made it, every reading kept, so that nothing is lost. The module's own `session_exact` gives the pairs
    to compare. A module that does not replay its takes: True.
    entries: [(entry, keys_only)], as the scorer made them and `_finish` completed the takes; sets: the answer sets the
    session stores. snapshot: the profile as stored (the module's answer sets in its block). report: a list that gets the
    keys that differ."""
    fn = _declared(module, "session_exact")
    if fn is None:
        return True
    block = dict(((snapshot or {}).get("modules") or {}).get(module) or {})
    past = _past_takes(block)
    before = _replay_essences(module, block, past, snapshot)
    after_block = dict(block, answer_sets=list(block.get("answer_sets") or []) + list(sets or []))
    new = [e for e, keys_only in entries if not keys_only]
    all_takes = past + new
    after = _replay_essences(module, after_block, all_takes, snapshot)
    each = [_replay_essences(module, after_block, [t for t in all_takes if t is not x] + [x], snapshot) for x in new]
    differ = []
    for want, have in fn(before, after, entries, each):
        differ += sorted(k for k in set(want) | set(have) if k not in want or k not in have or not _same(k, have[k], want[k]))
    if report is not None:
        report += differ
    return not differ


def reaching(module):
    """The modules that reach the sphere `module` sits on, with `module` itself: every module whose readings leave by a channel
    that ends at that sphere (the registry's passages rows: the passage's `to`), the sphere's own module among them. Sphere,
    channels and the sefirot are read from modules/structure/tree.json through the registry, never written here: Tiferet's intake
    at a finish (essence.md section 2.2, M2) is handed these modules and no other (Chokhmah, Binah, Chesed, Gevurah and Tiferet:
    SOI-R and Anima / Animus lie below Tiferet, and Da'at sits on a channel, not at a sphere). A module that is on no sphere of the
    tree is alone. -> a set of namespaces."""
    registry = _uregistry()
    tree = registry.load_tree()
    station = ((tree.get("ruling") or {}).get("namespace_stations") or {}).get(module)
    spheres = {x["id"] for x in tree.get("sefirot") or []}
    out = {module}
    for row in registry.passages():
        if station is not None and (row.get("passage") or {}).get("to") == station and row.get("station") in spheres:
            out.add(row["home"])
    return out


def open_snapshot(snapshot, as_of=None, modules=None):
    """A snapshot-shaped document with every take opened, {"modules": {m: {"observation", "values", "key_meta",
    "history", "extra"}}}, for the readers that take a snapshot (the coordinate at a finish, M2; the query
    tool). modules: the namespaces to keep (all when None)."""
    from .gather import as_of_view
    view = as_of_view(snapshot, as_of, modules)
    out = {}
    for m, b in view["blocks"].items():
        if modules is not None and m not in modules:
            continue
        out[m] = {"observation": _clone(b["observation"]), "values": _clone(b["values"]),
                  "key_meta": _clone(b["key_meta"]), "history": _clone(b["history"]),
                  "extra": _clone(b["extra"])}
    return {"as_of": str(view["as_of"]), "snapshot_id": view["snapshot_id"], "subject_id": view["subject_id"],
            "modules": out}


def readings_block(gather, snapshot=None):
    """Every reading in a gather that its home module works out at a passage (registry `held: "passage"`), as
    the export's `readings` block lists it (essence.md section 9): {key: {"value", "home", "station", "passage",
    "route", "worked_out"}}. The station and the passage come from modules/structure/tree.json through the
    registry (uprofile.registry.passages), the route from the gather's stamp. `worked_out` is true when the take
    in `snapshot` did not store the value and the opening made it. A copy for whoever reads the export: the
    snapshot stays the one source."""
    registry = _uregistry()
    data = registry.load_data()
    held = registry.held(data)
    rows = {r["key"]: r for r in registry.passages(data) + registry.pooled(data)}  # a pooled position is listed too (T1)
    stored = {}
    for m, b in ((snapshot or {}).get("modules") or {}).items():
        if isinstance(b, dict):
            stored[m] = set(b.get("values") or {})
    out = {}
    for k in sorted(gather.keys):
        row = rows.get(k)
        if row is None or held.get(k) not in ("passage", "pooled"):
            continue
        g = gather.keys[k]
        out[k] = {"value": g.value, "home": row.get("home"), "station": row.get("station"),
                  "passage": row.get("passage"), "route": list(g.route) if g.route is not None else None,
                  "worked_out": k not in stored.get(g.namespace, set())}
    return out


__all__ = ["Essence", "polar_keys", "readings_block", "open_take", "open_snapshot", "reaching", "resolve_pointer", "essence_of", "work_out", "take_answers",
           "readings_module", "stored_part", "dated_readings", "disagreements", "as_scored", "shown_block", "session_exact", "worked_out_key", "key_observation_kept", "removed_key", "drop_side_copies", "DROP_REMOVED", "VERSION_FIELD"]
