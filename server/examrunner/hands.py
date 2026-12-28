"""The dealer: a course's cards in hands of seven, a few hands a day, never a whole instrument
(docs/modules/server.md, The dealer)."""
import hashlib
import itertools

from . import app as web  # HTTPError; used at call time only (app imports this module)
from . import course, daily
from .db import dumps, loads
from .runner import now_iso

SIZE = 7   # question cards in a hand
RUNS = 2   # blocks a hand is dealt from

# The order in which blocks are opened: short and light ones first, what others are worded from before them, and the
# Borderline blocks after what they read. Among such orders, one of those with the fewest hands.
ORDER = (("qcae", "qcae"), ("soir", "soir"), ("borderline_pas", "ptarousal"), ("anima_animus", "polarity_self"),
         ("anima_animus", "anima_stage"), ("anima_animus", "animus_stage"), ("aacs", "self"), ("raadsr", "items"),
         ("borderline_pas", "dcs"), ("borderline_pas", "icd11bp"), ("type_modes", "type_modes"), ("pasq", "pasq"),
         ("borderline_pas", "bollas"), ("paibor", "paibor"), ("pasqb", "basic"), ("borderline_pas", "pasqbs"),
         ("borderline_pas", "pasqc"))


def _block(g):
    return g["group"]["exam"], g["group"]["block"]


def deal(groups, carried, begun, station=None):
    """The next hand: [(group, cards)], cards of one block together. The same input gives the same hand.
    groups: course.State's, in file order; carried: the ids of groups dealt before; begun: the blocks with a card
    dealt or answered. station: the station of the day, which breaks ties."""
    open_ = sorted((g for g in groups.values() if g["pending"]), key=lambda g: ORDER.index(_block(g)))
    hand, blocks, room = [], [], SIZE

    def take(g):
        nonlocal room
        hand.append((g, g["pending"]))
        room -= len(g["pending"])
        if _block(g) not in blocks:
            blocks.append(_block(g))

    def ours(g):
        return station is not None and course.stations().get(g["group"]["module"]) == station
    # what an earlier hand left, then groups with some cards answered
    first = [g for g in open_ if g["group"]["id"] in carried]
    first += [g for g in open_ if g not in first and len(g["pending"]) < len(g["cards"])]
    for g in first:
        if len(g["pending"]) <= room and (_block(g) in blocks or len(blocks) < RUNS):
            take(g)
    rest = [g for g in open_ if g not in first]
    # blocks already begun, then new ones: the station's first, then in order
    for b in sorted(dict.fromkeys(map(_block, rest)), key=lambda b: b not in begun and
                    (1 + (not any(ours(g) for g in rest if _block(g) == b)))):
        if b not in blocks and len(blocks) < RUNS:
            blocks.append(b)
    rest = [g for g in rest if _block(g) in blocks]

    def rank(pick):
        """The fullest hand; then the station's cards; then the larger groups, which are hardest to place; then order."""
        sizes = [len(g["pending"]) for g in pick]
        return (-sum(sizes), -sum(n for n, g in zip(sizes, pick) if ours(g)), [-n for n in sorted(sizes, reverse=True)],
                [rest.index(g) for g in pick])
    picks = [p for n in range(1, SIZE // 2 + 1) for p in itertools.combinations(rest, n)
             if sum(len(g["pending"]) for g in p) <= room]
    if picks:
        for g in min(picks, key=rank):
            take(g)
    return sorted(hand, key=lambda h: blocks.index(_block(h[0])))


# ---- a hand's row ------------------------------------------------------------------------------
def _rows(app, aid, day):
    return app.db.q("SELECT * FROM daily_plan WHERE account_id = ? AND local_date = ? ORDER BY number", (aid, day))


def presentation(app, account):
    """How the person's questions are shown: their own choice, or "cards" or "list" as assigned once: the parity of a
    hash of the account's random subject id, which halves the accounts, kept in account.presentation_assigned."""
    a = daily._account(app, account["id"])
    if a["presentation"] or a["presentation_assigned"]:
        return a["presentation"] or a["presentation_assigned"]
    v = ("cards", "list")[hashlib.sha256(a["subject_uid"].encode()).digest()[0] % 2]
    app.db.x("UPDATE account SET presentation_assigned = ? WHERE id = ?", (v, a["id"]))
    return v


def _next(app, account, st, station=None):
    """The next hand of this course: [(group, cards)], [] when nothing is left that can be dealt."""
    if st.row["status"] != "open":
        return []
    dealt = [c for r in app.db.q("SELECT cards FROM daily_plan WHERE session_id = ?", (st.sid,)) for c in loads(r["cards"])
             if c["kind"] == "question"]
    carried = {c["group"] for c in dealt}
    begun = {(c["exam"], c["block"]) for c in dealt} | {_block(st.groups[i]) for i in st.marks}
    return deal(st.groups, carried, begun, station)


def _can_deal(app, account, st, rows):
    return len(rows) < app.cfg.hands_per_day and all(r["done_at"] for r in rows) and bool(_next(app, account, st))


def _deal(app, account, station=None):
    """Deals today's next hand and stores it. A hand left open on another day is closed first: its cards carry over."""
    aid, day = account["id"], daily.local_date(app, account).isoformat()
    for r in app.db.q("SELECT * FROM daily_plan WHERE account_id = ? AND local_date <> ? AND done_at IS NULL", (aid, day)):
        _close(app, account, r)
    st = course.settle(app, account)
    picked = _next(app, account, st, station)
    if not picked:
        raise web.HTTPError(409, "the course has no card left to deal", reason="nothing_to_deal")
    told = {(c["exam"], c["block"]) for r in app.db.q("SELECT cards FROM daily_plan WHERE session_id = ?", (st.sid,))
            for c in loads(r["cards"]) if c["kind"] == "instruction"}
    cards, n = [], 0
    for g, qs in picked:
        for q in qs:
            b = (q["exam"], q["block"])
            if b not in told and app.runner._frame(q).get("instructions"):
                told.add(b)
                cards.append({"kind": "instruction", "exam": q["exam"], "block": q["block"], "item": q["item"]})
            n += 1
            cards.append({"kind": "question", "exam": q["exam"], "block": q["block"], "item": q["item"],
                          "group": g["group"]["id"], "position": n})
    app.db.x("INSERT INTO daily_plan(account_id, local_date, number, session_id, cards, dealt_at) VALUES (?,?,?,?,?,?)",
             (aid, day, len(_rows(app, aid, day)) + 1, st.sid, dumps(cards), now_iso()))


def _close(app, account, row):
    st = course.settle(app, account, row)
    if row["done_at"] is None:
        app.db.x("UPDATE daily_plan SET done_at = ?, divergences = ? WHERE account_id = ? AND local_date = ? AND number = ?",
                 (now_iso(), dumps(course.check(app, st)), row["account_id"], row["local_date"], row["number"]))


def _view(app, account, row, rows):
    """The hand as docs/design/daily-loop-api.md section 4.2 gives it."""
    aid, runner = account["id"], app.runner
    session = runner.session(aid, row["session_id"])
    ans = runner.answers(row["session_id"])
    seq = {(q["exam"], q["item"]): q for q in runner.sequence(session)}
    prof = runner.values(aid, session, ans)
    cards, answered, total = [], 0, 0
    for c in loads(row["cards"]):
        q = runner.present(aid, seq[(c["exam"], c["item"])], prof)
        if c["kind"] == "instruction":
            cards.append(dict({k: q[k] for k in ("exam", "exam_title", "block", "block_title", "instructions")},
                              kind="instruction"))
            continue
        a = ans.get((c["exam"], c["item"]))
        total, answered = total + 1, answered + (a is not None)
        cards.append(dict(q, kind="question", group=c["group"], position=c["position"],
                          saved=a and {"answer": a["answer"], "skipped": a["skipped"]}))
    return {"local_date": row["local_date"], "session_id": row["session_id"], "number": row["number"],
            "cap": app.cfg.hands_per_day, "status": "done" if row["done_at"] else "open",
            "presentation": presentation(app, account), "dealt_at": row["dealt_at"], "done_at": row["done_at"],
            "cards": cards, "progress": {"answered": answered, "total": total}, "result": None,  # phase 9 fills it
            "can_deal_next": _can_deal(app, account, course.State(app, course.latest(app, aid)), rows)}


def _course(app, aid):
    if course.latest(app, aid) is None:
        raise web.HTTPError(409, "no course has been started", reason="no_course")


# ---- the routes --------------------------------------------------------------------------------
def get(app, req):
    """GET /api/me/hand[?number=]."""
    account, number = req.account, req.query.get("number")
    if number is not None and not number.isdecimal():
        raise web.HTTPError(400, "number: 1, 2 or 3")
    with app.course_lock:
        _course(app, account["id"])
        day = daily.local_date(app, account).isoformat()
        if not _rows(app, account["id"], day):
            _deal(app, account)
        rows = _rows(app, account["id"], day)
        row = rows[-1] if number is None else next((r for r in rows if r["number"] == int(number)), None)
        if row is None:
            raise web.HTTPError(404, "no hand %s was dealt today" % number)
        return 200, _view(app, account, row, rows)


def post(app, req):
    """POST /api/me/hand."""
    account = req.account
    with app.course_lock:
        _course(app, account["id"])
        day = daily.local_date(app, account).isoformat()
        rows = _rows(app, account["id"], day)
        if any(r["done_at"] is None for r in rows):
            raise web.HTTPError(409, "finish the hand on the table first", reason="hand_open")
        if len(rows) >= app.cfg.hands_per_day:
            raise web.HTTPError(409, "that was today's last hand", reason="cap", cap=app.cfg.hands_per_day)
        _deal(app, account)
        rows = _rows(app, account["id"], day)
        return 201, _view(app, account, rows[-1], rows)


def finish(app, req, number):
    """POST /api/me/hand/{number}/finish."""
    account = req.account
    with app.course_lock:
        day = daily.local_date(app, account).isoformat()
        row = next((r for r in _rows(app, account["id"], day) if r["number"] == number), None)
        if row is None:
            raise web.HTTPError(404, "no hand %d was dealt today" % number)
        _close(app, account, row)
        rows = _rows(app, account["id"], day)
        return 200, _view(app, account, rows[number - 1], rows)


def today(app, account, day):
    """The `course` and `hands` keys of GET /api/me/today."""
    row = course.latest(app, account["id"])
    rows = _rows(app, account["id"], day.isoformat())
    st = row and course.State(app, row)
    current = None
    if rows:
        asked = [(c["exam"], c["item"]) for c in loads(rows[-1]["cards"]) if c["kind"] == "question"]
        ans = app.runner.answers(rows[-1]["session_id"])
        current = {"number": rows[-1]["number"], "status": "done" if rows[-1]["done_at"] else "open",
                   "answered": sum(k in ans for k in asked), "total": len(asked)}
    return st and st.object(), {"cap": app.cfg.hands_per_day, "dealt": len(rows),
                                "done": sum(r["done_at"] is not None for r in rows), "current": current,
                                "can_deal_next": bool(st) and _can_deal(app, account, st, rows)}
