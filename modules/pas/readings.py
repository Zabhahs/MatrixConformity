"""The readings of the PAS answers, worked out when the sphere's vessel is opened (docs/design/essence.md, sections
3.1 and 5, rule 6). They leave by the first channel of the station's route (modules/structure/tree.json
`ruling`; the registry's passages rows record it).

PAS is replayed. Today each PAS score folds in the profile's current PAS block (`prior`): a later take's
readings can depend on earlier ones (the pasqbs poles, the formula, the signals), and the supplements are key
observations that outlive a later take until a newer value covers them. So `work_out` replays every PAS take
and answer set of the essence, in time order, through today's scorer (`pas.observe.score`, which runs
`pas.supplement.apply` and the signals), rebuilds the block today's pipeline would have stored, and reads it as
the gather reads it. A take that holds its readings (every take stored before the change) enters the replay as
its stored block, never re-derived.

The answers of a take, as answer rows (the instrument is the exam):
    pasq          {"1".."70": "a" | "b"}
    pasqb         {item id ("E1", "I1", ...): answer, "primd1".."primd3": the primitive pole chosen}
    pas_wechsler  {subtest ("D", "A", ...): weighted score}; the test form is the take's `test_form`
    pasqc         {"pasqc.N": 1-5}
    pasqbs        {"pasqbs.N": 1-5}; the pole each dimension was worded from is what the take's side block
                  records with the supplement (`supplement.pasqbs.primitive_poles`), or, on an answer set, its
                  observation field `pasqbs_poles` ({dim: pole})
"""
import copy

from polar import home as polar_home

from . import observe, signals, supplement

HOME = "pas"
VERSION = "1"
LEGACY_FILL = False       # a take that records readings_version is not read forward (descent.passage._lift)
EARLIER_TAKES = True      # the Essence's history holds the earlier PAS takes, oldest first (the replay)
ALL_ANSWER_SETS = True    # every supplement set on or before the as-of date belongs to the take
DIMS = ("ei", "rf", "au")
LEVELS = ("primitive", "compensation", "modification")
EXAMS = ("pasq", "pasqb", "pas_wechsler", "pasqc", "pasqbs")
SUPPLEMENTS = ("pasqc", "pasqbs")
POLE_ITEMS = (("ei", "primd1"), ("rf", "primd2"), ("au", "primd3"))

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {}
for _d in DIMS:
    READINGS["pas.%s.primitive" % _d] = ("pasq", "pas_wechsler")
    READINGS["pas.%s.compensation" % _d] = ("pasqb", "pas_wechsler")
    READINGS["pas.%s.modification" % _d] = ("pasqc", "pas_wechsler")
    READINGS["pas.%s.compensation_state" % _d] = ("pasqbs", "pas.%s.compensation" % _d, "pas.%s.primitive" % _d)
READINGS.update({"pas.digit_symbol": ("pas_wechsler",), "pas.normal_level": ("pas_wechsler",),
                 "pas.formula": ("pas.normal_level",) + tuple("pas.%s.%s" % (d, l) for d in DIMS for l in LEVELS),
                 "pas.contact_stability": ("pasqc", "pasqc.13,pasqc.14,pasqc.15")})
_MOD = tuple("pas.%s.modification" % d for d in DIMS)
READINGS.update({
    "pas.contact_instability": ("pas.contact_stability",) + _MOD,
    "pas.repression": tuple("pas.%s.%s" % (d, l) for d in DIMS for l in ("compensation_state", "compensation", "primitive")),
    "pas.episodic": ("pas.digit_symbol",),
    "pas.regression": tuple("pas.%s.primitive" % d for d in DIMS) + _MOD,
    "pas.stress": ("pas.contact_instability", "pas.repression", "pas.episodic", "pas.regression"),
})

# The polar readings (X4, T1): this module's share of each line of several spheres (pas.polar_share.*). The rule and the key
# are modules/polar's; the questions the module owns are read from the item list (PASQ, PASQB and the two supplements).
READINGS.update(polar_home.readings_map(HOME))

# The side-block fields that only repeat a value the take holds (descent.passage.drop_side_copies; X21, statement 28):
# the symbol each part reads, held beside the take's own reading of it, and the primitive pole each Basic dimension was
# scored against, held beside the pole answers it was chosen from. A new take leaves each out when it equals what it
# repeats. Not these: the Wechsler take's pending symbols (their only home), `supplement.pasqbs.state.*.compensation` (the
# reading the state was read against, which may come from an earlier take, so an equal value in this take cannot be shown),
# `supplement.pasqbs.primitive_poles` and `basic_primitive_poles` where a dimension's pole was not answered (the replay
# reads the first; the second holds the primitive reading instead of an answer). This is a second form beside SECOND_COPIES
# (descent.passage._drop_copies leaves out a whole side-block field equal to answer rows); these are nested fields each
# equal to one value the take holds, so they go through descent.passage.drop_side_copies.
SIDE_BLOCK_COPIES = (
    (("primitive", "symbols", "*"), "pas.{}.primitive"),
    (("basic", "symbols", "*"), "pas.{}.compensation"),
    (("supplement", "pasqc", "modification", "*", "symbol"), "pas.{}.modification"),
    (("supplement", "pasqc", "contact_stability", "value"), "pas.contact_stability"),
    (("supplement", "pasqbs", "state", "*", "state"), "pas.{}.compensation_state"),
    (("basic_primitive_poles", "*"), ("pasqb", dict(POLE_ITEMS))),
)

_ORDER = {}


def _pasqb_rows():
    """{item id: definition row} of the PASQB exam (order and show_if), as the pipeline reads it. This reads a
    file outside the take (modules/exams/defs/pasqb.json); the registry's passages rows for the compensation
    readings name it in their made_from. A change to the order codes or show_if conditions would move the
    readings worked out for a take scored before the change."""
    if not _ORDER:
        from exams import load
        _ORDER.update({i["id"]: i for i in load("pasqb")["items"]})
    return _ORDER


def _met(cond, values):
    if not cond:
        return True
    v = values.get(cond["item"])
    return v == cond["equals"] if "equals" in cond else v in cond["in"]


def _rows(essence, exam):
    return {k: v for k, v in ((essence.answers or {}).get(exam) or {}).items() if v is not None}


def stored(essence):
    """Whether the take enters the replay as its stored block: a take stored before step 0b, which holds its
    readings and no answers. A take that records the version of these functions (step 0b on) is scored again
    from its answers, the readings it may still store beside them notwithstanding: the opening hands the current
    take its values merged with the key observations that outlive it, so its values do not tell what it stored."""
    if (essence.take or {}).get("readings_version") is not None:
        return False
    return any(k in READINGS for k in essence.values or {})


def inputs(essence, at=None):
    """The scorer inputs of one PAS take, in the order the pipeline builds them: the PASQ input (primitive and
    basic answers), then a Wechsler input; [] for a take with neither."""
    at = at or (essence.take or {}).get("observed_at")
    obs = essence.take or {}
    out = []
    inp = {"kind": "pasq", "source": obs.get("source", "in_app"), "observed_at": at}
    pasq = _rows(essence, "pasq")
    if pasq:
        inp["primitive"] = {"answers": pasq}
    b = _rows(essence, "pasqb")
    if b:
        rows = _pasqb_rows()
        shown = {i for i, r in rows.items() if i in b and _met(r.get("show_if"), b)}
        b = {i: v for i, v in b.items() if i in shown}
        poles = {d: b[k] for d, k in POLE_ITEMS if b.get(k)}
        inp["basic"] = {"answers": {str(rows[i]["order"]): v for i, v in b.items() if not i.startswith("primd")},
                        "primitive_poles": poles}
    if "primitive" in inp or "basic" in inp:
        out.append(inp)
    w = _rows(essence, "pas_wechsler")
    if w:
        out.append({"kind": "wechsler", "test_form": obs.get("test_form") or "WAIS", "scores": dict(w),
                    "source": obs.get("source", "in_app"), "observed_at": at})
    return out


def _poles(essence, prior):
    """The primitive pole each pasqbs dimension was worded from: the pole the take records, else the profile's
    current pole (pipeline.pasqbs_poles)."""
    extra = essence.extra or {}
    poles = dict(((extra.get("supplement") or {}).get("pasqbs") or {}).get("primitive_poles") or {})
    poles.update((essence.take or {}).get("pasqbs_poles") or {})  # an answer set records them on its observation
    poles.update(extra.get("pasqbs_poles") or {})
    pv = (prior or {}).get("values") or {}
    for d in DIMS:
        if d not in poles and pv.get("pas.%s.primitive" % d):
            poles[d] = pv["pas.%s.primitive" % d]
    return poles


def score_session(steps, prior):
    """Today's pipeline on one session's PAS observations (`steps`, Essences, in order): the takes' inputs, the
    supplements folded into the last, `prior` given to the last only. -> [(entry, keys_only, step)]: each entry
    with the step (an index into `steps`) whose answers made it; the supplements' step when they alone made it."""
    inps, owner, sup, last_ess, last_i = [], [], {}, steps[-1], len(steps) - 1
    for n, st in enumerate(steps):
        mine = inputs(st)
        inps += mine
        owner += [n] * len(mine)
        for b in SUPPLEMENTS:
            rows = _rows(st, b)
            if rows:
                sup[b] = rows
                last_ess, last_i = st, n
    keys_only = not inps
    if keys_only:
        if not sup:
            return []
        inps.append({"kind": "pasq", "source": (last_ess.take or {}).get("source", "in_app"),
                     "observed_at": (last_ess.take or {}).get("observed_at")})
        owner.append(last_i)
    last = inps[-1]
    if prior:
        last["prior"] = copy.deepcopy(prior)
    if "pasqc" in sup:
        last["pasqc"] = {"answers": sup["pasqc"]}
    if "pasqbs" in sup:
        last["pasqbs"] = {"answers": sup["pasqbs"], "primitive_poles": _poles(last_ess, prior)}
    out = [(observe.score(i), n) for i, n in zip(inps, owner)]
    return [(e, keys_only, n) for e, n in out if e is not None]


def _when(meta):
    """observed_at as an aware datetime for ordering (the store normalises it so); None if undated."""
    from datetime import datetime, timezone
    t = str((meta or {}).get("observed_at") or "").strip()
    if not t:
        return None
    try:
        dt = datetime.fromisoformat((t + "T00:00:00" if len(t) == 10 else t).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def fold(block, entry, keys_only=False):
    """The profile's PAS block after `entry` is stored, as the store keeps it and its export shows it. A take's
    own values are those its entry gives without key metadata; the keys it gives key metadata for are stored as
    key observations, and a supplement-only entry is only those. A key observation is never removed: the latest
    of each key is shown unless the current take holds the key and is later (a key observation wins a tie), so
    one that a take covered shows again under a later take that does not hold its key.
    block: {"values", "key_meta"} as shown, with the take's own values and every key observation kept apart."""
    block = block or {"values": {}, "key_meta": {}}
    take, t, keys = dict(block.get("_take") or {}), block.get("_t"), dict(block.get("_keys") or {})
    km = entry.get("key_meta") or {}
    vals = entry.get("values") or {}
    if not keys_only:
        take = {k: v for k, v in vals.items() if k not in km}
        t = _when(entry.get("observation"))
    for k, m in km.items():
        if k in vals:
            keys[k] = (vals[k], m)
    shown, meta = dict(take), {}
    for k, (v, m) in keys.items():
        tk = _when(m)
        if k in take and t is not None and tk is not None and t > tk:
            continue  # the take is later: its own value stands
        shown[k], meta[k] = v, m
    return {"values": shown, "key_meta": meta, "_take": take, "_t": t, "_keys": keys}


def _prior(block):
    """The block as the scorer is handed it (the profile's current PAS block: its values and key metadata)."""
    return None if block is None else {"values": dict(block["values"]), "key_meta": dict(block["key_meta"])}


def same_session(first, other):
    """Whether `other` is a take of the same session as `first`, the session's first take: by the observations'
    `session` when they record it, else by the pipeline's ids ("pas-<session>", then "pas-<session>-1"). A
    session id may itself end in "-<digits>", so the first take's id is the anchor, never a suffix taken off."""
    sa, sb = (first.take or {}).get("session"), (other.take or {}).get("session")
    if sa or sb:
        return sa == sb
    a, b = str((first.take or {}).get("observation_id") or ""), str((other.take or {}).get("observation_id") or "")
    if not a or not b:
        return False
    tail = b[len(a) + 1:] if b.startswith(a + "-") else None
    return a == b or (tail is not None and tail.isdigit() and len(tail) < 3)


def replay(steps, target=None):
    """The PAS block after every step, in time order (section 5, rule 6); with `target` (one of the steps), also
    the values that step's take keeps of its own, as the store keeps them (the key observations its entry gives
    are kept apart): -> block, or (block, own values) with target."""
    block, own = None, None
    i = 0
    while i < len(steps):
        st = steps[i]
        if stored(st):
            block = fold(block, {"values": dict(st.values), "key_meta": {}, "observation": st.take})
            if st is target:
                own = dict(st.values)
            i += 1
            continue
        group = [st]
        while i + len(group) < len(steps) and not stored(steps[i + len(group)]) \
                and same_session(st, steps[i + len(group)]):
            group.append(steps[i + len(group)])
        for entry, keys_only, n in score_session(group, _prior(block)):
            block = fold(block, entry, keys_only)
            if group[n] is target and not keys_only:
                km = entry.get("key_meta") or {}
                own = {k: v for k, v in (entry.get("values") or {}).items() if k not in km}
        i += len(group)
    return block if target is None else (block, own)


def _steps(essence):
    """The PAS takes and answer sets of the essence in the order they were stored: by time, then by id (a
    session's takes are "pas-<session>" and "pas-<session>-1", in the order the pipeline stores them)."""
    steps = list(essence.history or []) + list(_answer_set_steps(essence)) + [essence]
    return sorted(steps, key=lambda e: (str((e.take or {}).get("observed_at") or ""),
                                        str((e.take or {}).get("observation_id") or "")))


def polar(essence):
    """The polar readings of the PAS answers (X4, T1): the module's share of each line of several spheres. Made from the
    latest answer to each question over every take and supplement set the essence holds, in the order they were stored, as
    the profile holds them now. An answer counts once on its line wherever it was given (X27 of docs/OPEN-ITEMS.md), so the
    supplements given alone, which store no take, give a share too: the profile attaches it to the key observation the block
    stands on. A take stored before answers were kept has none to make a share of (home.readings gives {} for no answers)."""
    answers, pointed = {}, {}
    for st in _steps(essence):
        for inst, rows in (st.answers or {}).items():
            if isinstance(rows, dict):
                got = {k: v for k, v in rows.items() if v is not None}
                answers.setdefault(inst, {}).update(got)
                held = pointed.setdefault(inst, set())
                held.update(k for k in got if k in ((st.pointed or {}).get(inst) or ()))
                held.difference_update(k for k in got if k not in ((st.pointed or {}).get(inst) or ()))
    return polar_home.readings(HOME, answers, pointed=pointed)


def work_out(essence, as_of=None):
    """{key: value} of every PAS reading the replay of the essence gives (the block's values as the profile
    shows them for its current take: the take's own and the supplements that outlive it); a take that holds its
    readings gives them as stored. Then the shares of the polar lines (`polar`), which are never stored."""
    block = replay(_steps(essence))
    out = {k: v for k, v in block["values"].items() if k in READINGS} if block else {}
    out.update(polar(essence))
    return out


def work_out_dated(essence, as_of=None):
    """{key: (value, when)} of every PAS reading the replay of the essence gives, with the time of what gave it: the key
    observation's own date for a reading a part or a supplement gave as a key observation, else the date of the take whose own
    value it is. The gather sets this against the key observations the store still holds: a take that stores no reading is
    dated by the replay, and a key observation older than the replay's value of its key is covered by it (descent.gather)."""
    block = replay(_steps(essence))
    if not block:
        return {}
    meta = block["key_meta"]
    return {k: (v, _when(meta[k]) if k in meta else block.get("_t"))
            for k, v in block["values"].items() if k in READINGS}


def shown_block(essence):
    """The PAS block the profile shows once the essence's take is stored, as the scorer is handed it for the next
    session: {"values", "key_meta"} (the replay's block: the take's readings and the key observations that outlive
    it). A take that stores no reading hands the scorer this, made again, what it was handed when it stored them."""
    return _prior(replay(_steps(essence)))


def session_exact(before, after, entries, takes):
    """What passage.session_exact compares: the readings the profile shows after the session's entries are stored, and
    those the replay gives once they are; then each take of the session's own readings, and those the replay gives for it
    (the take as an earlier take, which is how it is opened once a later take is stored). -> ([(shown, replayed)]).
    before: the Essence of the last take before the session (its history and the answer sets the profile held); after:
    the same with the session's takes and answer sets; entries: [(entry, keys_only)] as the scorer made them, folded over
    the block the profile showed (the replay of `before`) as the store folds them; takes: one Essence for each entry
    that is a take, each with every other take as its history."""
    block = replay(_steps(before))
    for entry, keys_only in entries:
        block = fold(block, entry, keys_only)
    got = replay(_steps(after))
    pick = lambda b: {k: v for k, v in ((b or {}).get("values") or {}).items() if k in READINGS}
    pairs = [(pick(block), pick(got))]
    for (entry, _), ess in zip([e for e in entries if not e[1]], takes):
        km = entry.get("key_meta") or {}
        own = {k: v for k, v in (entry.get("values") or {}).items() if k in READINGS and k not in km}
        pairs.append((own, work_out_earlier(ess)))
    return pairs


def work_out_earlier(essence, as_of=None):
    """The readings of a take that a later take has replaced: the values its own entry kept (the store keeps
    them on the take; the supplements it carried are key observations, which the gather reads for the current
    take only). The essence's history may hold later takes too (the gather passes every other take it keeps):
    the replay stops at the end of the take's own session, so a later session does not reach back into it."""
    steps = _steps(essence)
    idx = next(i for i, st in enumerate(steps) if st is essence)
    first = idx
    while first > 0 and not stored(steps[first - 1]) and same_session(steps[first - 1], essence):
        first -= 1  # the session's first take
    end = idx + 1
    while end < len(steps) and not stored(steps[end]) and same_session(steps[first], steps[end]):
        end += 1  # the rest of its own session: the session's last take was handed the profile's block
    _, own = replay(steps[:end], essence)
    return {k: v for k, v in (own or {}).items() if k in READINGS}


def _answer_set_steps(essence):
    """The PAS answer sets (supplements given without a PAS take) as replay steps."""
    for s in essence.answer_sets or []:
        yield type(essence)(module=HOME, take=s.get("observation") or {}, answers=s.get("answers") or {},
                      values={}, extra=s.get("extra") or {})
