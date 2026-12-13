"""The readings of the consistency check's session records, worked out when the vessel is opened; they descend
by the first channel of the station's route (for a station that sits on a channel, from its place on it)
(docs/design/essence.md, sections 2.3, 3.1 and 5; modules/structure/tree.json `ruling`; the registry's passages
rows record it).

Da'at (the station the tree gives this namespace today) holds no answers. What it stores is what each meeting made: one session record per finished session,
with that session's comparisons, divergences and ask-once record, and no copy of the answers (correction C20,
TC3-12). An explanation appends a new record for its session. The combined consistency is today's
`check.combine` over the latest record of each session in the order the sessions finished, and the scores are
today's `check.scores` inside it.

A profile written before session records holds combined takes: such a take enters the combination as one
record, before the session records (section 5).

The session record, as the exam runner's finish stores it (role RECORD, module "consistency"):
    observation  the check's observation, with observation_id "consistency-record-<session>" (an explanation:
                 "consistency-record-<session>-x<n>-<tag>"), plus SESSION and FINISHED (the session's finish)
    values       consistency.comparisons, consistency.divergences, consistency.asked_once
    extra        {"skipped": [...]}: the overlaps the check could not compare
"""
import copy

from . import check

HOME = "consistency"
VERSION = "1"
SCORE_EXAMS = ("qcae", "raadsr", "soir", "pasq", "anima_animus", "jyotish", "aacs", "paibor")

RECORD = "record"                  # the store role of a session record
SESSION = "session"                # observation field: the exam session the record belongs to
FINISHED = "session_finished_at"   # observation field: when that session finished (the combination's order)
RECORD_FIELDS = (SESSION, FINISHED)
RECORD_KEYS = ("consistency.comparisons", "consistency.divergences", "consistency.asked_once")

# reading -> what it is made from (registry/axes.json `passages`)
READINGS = {
    "consistency.count": ("consistency.divergences",),
    "consistency.unexplained": ("consistency.divergences",),
    "consistency.score.total": ("consistency.comparisons",),
}
READINGS.update({"consistency.score." + e: ("consistency.comparisons",) for e in SCORE_EXAMS})


# ---- session records ------------------------------------------------------------------------------
def record_id(session, tail=None):
    """The observation id of a session record: consistency-record-<session>[-<tail>]."""
    return "consistency-record-%s" % session + ("-%s" % tail if tail else "")


def check_id(session):
    """The id the session's check result carries: consistency-<session> (the combination's sources name it)."""
    return "consistency-%s" % session


def make_record(result, session, finished_at, oid=None, observed_at=None):
    """A session record from one session's check result (consistency.check.run, or check.explain of a record):
    its comparisons, divergences and ask-once record, the skipped overlaps, and the check's observation with the
    session it belongs to. No copy of the answers (`extra.filled_responses` is left out, TC3-12)."""
    obs = copy.deepcopy(result.get("observation") or {})
    obs["observation_id"] = oid or record_id(session)
    if observed_at:
        obs["observed_at"] = observed_at
    obs[SESSION], obs[FINISHED] = session, finished_at
    vals = result.get("values") or {}
    values = {k: copy.deepcopy(vals[k]) for k in RECORD_KEYS if k in vals}
    if "consistency.comparisons" not in values:  # a result stored before comparisons were a key
        values["consistency.comparisons"] = copy.deepcopy(check.comparisons_of(result))
    extra = {k: copy.deepcopy(v) for k, v in (result.get("extra") or {}).items()
             if k not in ("filled_responses", "comparisons", "sources")}
    return {"observation": obs, "values": values, "extra": extra}


def is_record(rec):
    return bool(((rec or {}).get("observation") or {}).get(SESSION))


def as_check(rec):
    """A session record in the shape check.combine reads, as the session's check result was: its observation
    without the record's own fields and with the check's id, so the combination names its sources as today."""
    obs = {k: v for k, v in ((rec or {}).get("observation") or {}).items() if k not in RECORD_FIELDS}
    if is_record(rec):
        obs["observation_id"] = check_id(rec["observation"][SESSION])
    return {"observation": obs, "values": dict((rec or {}).get("values") or {}),
            "extra": dict((rec or {}).get("extra") or {})}


def latest_per_session(records):
    """The latest record of each session (records in the order they were stored), in the order the sessions
    finished: [record]. Records of one session are told apart by SESSION; a later one replaces an earlier."""
    by = {}
    for r in records or []:
        if is_record(r):
            by[r["observation"][SESSION]] = r
    return sorted(by.values(), key=lambda r: (str(r["observation"].get(FINISHED) or ""), str(r["observation"][SESSION])))


def combined(records, registry=None):
    """The subject's current consistency from check results and session records, oldest first: today's
    check.combine, each session record read as the check result it holds. -> a result in run()'s format."""
    return check.combine([as_check(r) for r in records], registry)


# ---- the reading function -------------------------------------------------------------------------
def records(essence):
    """The records to combine, oldest first: the current take when it is a combined take written before session
    records (it enters as one record), then the latest session record of each session the essence carries
    (`history`), in finish order."""
    out = []
    cur = {"observation": essence.take or {}, "values": essence.values or {}, "extra": essence.extra or {}}
    hist = [{"observation": h.take, "values": h.values, "extra": h.extra} if hasattr(h, "take") else h
            for h in essence.history or []]
    if cur["values"] and not is_record(cur):
        out.append(cur)
    elif is_record(cur):
        hist.append(cur)
    out += latest_per_session(hist)
    return out


def work_out(essence, as_of=None):
    """{key: value} of the combined consistency's counts and scores. consistency.score.total is None when nothing
    was compared, as the check stores it; the passage leaves a None out unless the take records the version of these
    functions it was scored under (descent.passage.work_out, keep_none)."""
    rs = records(essence)
    if not rs:
        return {}
    try:
        v = combined(rs)["values"]
    except (KeyError, TypeError, ValueError):  # a record in an older shape (divergences without ids): it stands
        return {}
    return {k: x for k, x in v.items() if k in READINGS or k.startswith("consistency.score.")}
