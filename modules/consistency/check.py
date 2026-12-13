"""Checker: derive ask_once answers, compare ask_both groups, build follow-up prompts,
capture explanations and write consistency.* observations."""
import mclog
import copy
import datetime as dt

from . import config, scales
from .registry import SPLIT_PART_B, is_split, member_items

VERSION = "1"
EPS = 1e-9

PHRASE = {"identical": "the same thing", "near-identical": "nearly the same thing",
          "same construct": "closely related things", "opposite pole": "the same thing, worded in opposite directions"}
RAADS_TIME = {"now_and_young": "now and before age 16", "only_now": "now", "only_young": "before age 16"}
# A reversed RAADS-R item read from its partner keeps the period and reverses the endorsement.
RAADS_PERIOD_FLIP = {"now_and_young": "never", "never": "now_and_young", "only_now": "only_young",
                     "only_young": "only_now"}
# Split response: (true now, true before 16) -> RAADS-R option.
RAADS_FROM_PARTS = {(True, True): "now_and_young", (True, False): "only_now", (False, True): "only_young",
                    (False, False): "never"}
EXPLICIT_TIME = {"school years / growing up", "growing up and now", "the past 12 months", "at birth", "now"}


# ---------------------------------------------------------------- responses
def parse_time(s):
    if not s:
        return None
    s = str(s).replace("Z", "+00:00")
    t = dt.datetime.fromisoformat(s)
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def parse_yes_no(v):
    if v is None or isinstance(v, bool):
        return v
    a = str(v).strip().lower()
    if a in ("yes", "y", "true", "1"):
        return True
    if a in ("no", "n", "false", "0"):
        return False
    raise ValueError(f"{SPLIT_PART_B['key']}: expected Yes or No, got {v!r}")


def load_responses(raw):
    """exam -> item -> answer | {"answer", "at", "before_16"}; exam-level "_at" and "_meta" allowed;
    top-level keys starting with "_" are ignored. `before_16` is Part B of a split response
    (Yes / No). Returns (answers, meta)."""
    answers, meta = {}, {}
    for exam, block in raw.items():
        if exam.startswith("_"):
            continue
        meta[exam] = dict(block.get("_meta", {}))
        default_at = block.get("_at") or meta[exam].get("at")
        for item, v in block.items():
            if item.startswith("_"):
                continue
            if isinstance(v, dict) and "answer" in v:
                rec = {"answer": v["answer"], "at": v.get("at", default_at), "derived": bool(v.get("derived"))}
                if v.get("profile"):  # given once in the profile, not in this session: derives, is not counted
                    rec["profile"] = True
                b16 = parse_yes_no(v.get(SPLIT_PART_B["key"]))
                if b16 is not None:
                    rec[SPLIT_PART_B["key"]] = b16
            else:
                rec = {"answer": v, "at": default_at, "derived": False}
            if rec["answer"] is None:
                continue
            answers[(exam, str(item))] = rec
    return answers, meta


def dump_responses(answers):
    out = {}
    for (exam, item), rec in answers.items():
        r = {"answer": rec["answer"], "at": rec["at"]}
        if SPLIT_PART_B["key"] in rec:
            r[SPLIT_PART_B["key"]] = rec[SPLIT_PART_B["key"]]
        if rec.get("profile"):
            r["profile"] = True
        if rec.get("derived"):
            r["derived"] = True
            r["derived_from"] = rec["derived_from"]
            r["overlap"] = rec["overlap"]
        out.setdefault(exam, {})[item] = r
    return out


# ---------------------------------------------------------------- values
class Checker:
    def __init__(self, registry, answers, meta, now=None):
        self.reg, self.answers, self.meta = registry, answers, meta
        self.now = now or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    def scale(self, exam, item):
        return scales.scale_for(self.reg.item(exam, item), self.meta.get(exam))

    def item_norm(self, m, item, keyed=False):
        """0-1 value of one answered item for member m (before the member's flip)."""
        rec = self.answers[(m["exam"], item)]
        sc = self.scale(m["exam"], item)
        if keyed:
            it = self.reg.item(m["exam"], item)
            if m["exam"] == "raadsr":
                v = sc.norm(rec["answer"], "scored")
                return 1 - v if it["reverse_keyed"] else v
            v = sc.norm(rec["answer"])
            return 1 - v if it["reverse_keyed"] else v
        if isinstance(sc, scales.ForcedChoice):
            return 1.0 if sc.key(rec["answer"]) == m.get("pole", "a") else 0.0
        if "map" in m:
            key = str(rec["answer"]).strip().lower()
            return m["map"].get(key)
        return sc.norm(rec["answer"], m.get("footing"))

    def member_value(self, m):
        """-> (value after flip or None, [item detail], reason if None)."""
        details, vals = [], []
        its = member_items(m)
        for item in its:
            rec = self.answers.get((m["exam"], item))
            if rec is None:
                continue
            if rec.get("derived"):
                continue
            v = self.item_norm(m, item, keyed=m.get("keyed", False))
            details.append({"exam": m["exam"], "item": item, "answer": rec["answer"],
                            "answer_label": self.answer_label(m["exam"], item, rec["answer"]),
                            "normalised": None if v is None else round(v, config.DECIMALS), "at": rec["at"]})
            if v is not None:
                vals.append(v)
        if "items" in m:
            need = config.SCALE_MIN_ANSWERED * len(its) if m.get("keyed") else 1
            if len(vals) < need:
                return None, details, f"{len(vals)} of {len(its)} items answered"
        if not vals:
            return None, details, "not answered" if not details else "answer not mapped for this comparison"
        v = sum(vals) / len(vals)
        if m.get("flip"):
            v = 1 - v
        return v, details, None

    def answer_label(self, exam, item, answer):
        it = self.reg.item(exam, item)
        sc = self.scale(exam, item)
        if isinstance(sc, scales.ForcedChoice):
            k = sc.key(answer)
            return f"({k}) {it['options'][k]}"
        try:
            if isinstance(sc, scales.Options):
                return sc.label(sc.key(answer))
            if isinstance(sc, scales.Likert):
                x = sc.raw(answer)
                lab = sc.label(x)
                return lab if lab != str(x) else f"{x} on the {sc.lo}-{sc.hi} scale"
        except ValueError:
            pass
        return str(answer)

    # ------------------------------------------------------------ ask_once
    @mclog.traced("consistency.derive", level=mclog.DEBUG, inp=lambda a, k: {"overlap": a[1].get("id")}, out=lambda r: {"n": len(r or [])})
    def derive(self, o, effects):
        members = self.reg.resolved(o)
        order = [o.get("canonical", 0)] + [i for i in range(len(members)) if i != o.get("canonical", 0)]
        src = next((i for i in order if "item" in members[i]
                    and (members[i]["exam"], members[i]["item"]) in self.answers
                    and not self.answers[(members[i]["exam"], members[i]["item"])].get("derived")), None)
        if src is None:
            return []
        s = members[src]
        out = []
        for i, m in enumerate(members):
            if i == src or "item" not in m or (m["exam"], m["item"]) in self.answers:
                continue
            if not self._derivable_pair(o, s, m):
                continue
            ans = self._derive_answer(o, s, m)
            if ans is None:
                continue
            srec = self.answers[(s["exam"], s["item"])]
            self.answers[(m["exam"], m["item"])] = {
                "answer": ans, "at": srec["at"], "derived": True,
                "derived_from": {"exam": s["exam"], "item": s["item"]}, "overlap": o["id"]}
            if srec.get("profile"):  # derived from a profile answer alone: not an exam the session took
                self.answers[(m["exam"], m["item"])]["profile"] = True
            src_info = {"exam": s["exam"], "item": s["item"], "answer": srec["answer"]}
            if SPLIT_PART_B["key"] in srec:
                src_info[SPLIT_PART_B["key"]] = srec[SPLIT_PART_B["key"]]
            out.append({"exam": m["exam"], "item": m["item"], "answer": ans,
                        "answer_label": self.answer_label(m["exam"], m["item"], ans),
                        "derived_from": src_info, "overlap": o["id"]})
        return out

    def _derivable_pair(self, o, s, m):
        if o["comparator"] == "age_vs_birthdate":
            return s["item"] == "birth_date"
        if o["comparator"] == "equal":
            return True
        if "map" in s or "map" in m or self.reg.not_comparable_reason(o):
            return False
        return True

    def _derive_answer(self, o, s, m):
        srec = self.answers[(s["exam"], s["item"])]
        if o["comparator"] == "equal":
            v = o.get("value_map", {}).get(str(srec["answer"]).strip().lower())
            return v
        if o["comparator"] == "age_vs_birthdate":
            ref = self.answers.get(("raadsr", "cover.date"))
            ref = ref["answer"] if ref and not ref.get("derived") else (srec["at"] or self.now)
            return age_on(srec["answer"], ref)
        flip = bool(s.get("flip")) != bool(m.get("flip"))
        ssc = self.scale(s["exam"], s["item"])
        sc = self.scale(m["exam"], m["item"])
        if ssc.id == sc.id == "raadsr4":
            # RAADS-R from RAADS-R: carry the four-option answer; a reversed item keeps the period
            k = ssc.key(srec["answer"])
            return RAADS_PERIOD_FLIP[k] if flip else k
        if sc.id == "raadsr4" and is_split(o):
            # split response: Part A (the rating) gives "now", Part B gives "before 16"
            young = srec.get(SPLIT_PART_B["key"])
            v = self.item_norm(s, s["item"])
            if v is None or young is None:
                return None
            now = v >= 0.5
            if flip:
                now, young = not now, not young
            return RAADS_FROM_PARTS[(now, young)]
        v = self.item_norm(s, s["item"])
        if v is None:
            return None
        if flip:
            v = 1 - v
        if isinstance(sc, scales.ForcedChoice):
            p = m.get("pole", "a")
            return p if v >= 0.5 else ("b" if p == "a" else "a")
        return sc.from_norm(v, m.get("footing"))

    # ------------------------------------------------------------ compare
    @mclog.traced("consistency.compare", level=mclog.DEBUG, inp=lambda a, k: {"overlap": a[1].get("id")}, out=lambda r: {"flagged": bool(r.get("flagged")), "skipped": "skipped" in r})
    def compare(self, o):
        """-> comparison dict (with magnitude) or a skip dict."""
        why = self.reg.not_comparable_reason(o)
        if why:
            return {"id": o["id"], "skipped": why}
        if o["comparator"] == "equal":
            return self._compare_equal(o)
        if o["comparator"] == "age_vs_birthdate":
            return self._compare_age(o)
        members = self.reg.resolved(o)
        if all(m["exam"] == "raadsr" and "footing" not in m and not m.get("keyed") for m in o["members"]):
            # RAADS-R against RAADS-R: compare the "now" and the "before 16" readings; keep the larger gap
            runs = [self._sides([dict(m, footing=f) for m in o["members"]]) for f in ("now", "young")]
            sides = max(runs, key=lambda r: _gap(r))
        else:
            sides = self._sides(members)
        live = [s for s in sides if s[1] is not None]
        if len(live) < 2:
            return {"id": o["id"], "skipped": "; ".join(
                f"{m['exam']}.{m.get('item') or 'scale'}: {r}" for m, v, d, r in sides if r) or "not enough answers"}
        hi = max(live, key=lambda s: s[1])
        lo = min(live, key=lambda s: s[1])
        mag = hi[1] - lo[1]
        pair = tuple(s for s in live if s is hi or s is lo)
        return self._result(o, mag, live, pair if len(pair) == 2 else (hi, lo))

    def _sides(self, members):
        out = []
        for m in members:
            v, det, reason = self.member_value(m)
            out.append((m, v, det, reason))
        return out

    def _compare_equal(self, o):
        vals = []
        for m in o["members"]:
            rec = self.answers.get((m["exam"], m["item"]))
            if rec is None or rec.get("derived"):
                return {"id": o["id"], "skipped": f"{m['exam']}.{m['item']}: not answered"}
            key = str(rec["answer"]).strip().lower()
            mapped = o.get("value_map", {}).get(key, key)
            det = {"exam": m["exam"], "item": m["item"], "answer": rec["answer"], "answer_label": str(rec["answer"]),
                   "normalised": mapped, "at": rec["at"]}
            vals.append((m, mapped, [det], None))
        if any(v in ("unknown", "") for _, v, _, _ in vals):
            return {"id": o["id"], "skipped": "an answer is unknown"}
        mag = 0.0 if len({v for _, v, _, _ in vals}) == 1 else 1.0
        return self._result(o, mag, vals, (vals[0], vals[1]))

    def _compare_age(self, o):
        age = self.answers.get(("raadsr", "cover.age"))
        bd = self.answers.get(("jyotish", "birth_date"))
        if not age or not bd or age.get("derived") or bd.get("derived"):
            return {"id": o["id"], "skipped": "age or birth date not answered"}
        ref = self.answers.get(("raadsr", "cover.date"))
        ref = ref["answer"] if ref else (age["at"] or self.now)
        derived = age_on(bd["answer"], ref)
        try:
            if float(age["answer"]) != int(age["answer"]):
                raise ValueError
        except (TypeError, ValueError):
            return {"id": o["id"], "skipped": "age not a whole number"}
        mag = 0.0 if int(age["answer"]) == derived else 1.0
        sides = [({"exam": "raadsr", "item": "cover.age"}, float(age["answer"]),
                  [{"exam": "raadsr", "item": "cover.age", "answer": age["answer"], "answer_label": str(age["answer"]),
                    "normalised": int(age["answer"]), "at": age["at"]}], None),
                 ({"exam": "jyotish", "item": "birth_date"}, float(derived),
                  [{"exam": "jyotish", "item": "birth_date", "answer": bd["answer"],
                    "answer_label": f"{bd['answer']} (age {derived} on {str(ref)[:10]})", "normalised": derived,
                    "at": bd["at"]}], None)]
        return self._result(o, mag, sides, (sides[0], sides[1]))

    def _result(self, o, mag, sides, pair):
        key = self.reg.threshold_key(o)
        thr = config.THRESHOLDS[key]
        items = []
        for m, v, det, _ in sides:
            for d in det:
                d = dict(d)
                d["flip"] = bool(m.get("flip"))
                if m.get("footing"):
                    d["footing"] = m["footing"]
                d["text"] = self.reg.item(d["exam"], d["item"])["text"]
                items.append(d)
            if "items" in m:
                items.append({"exam": m["exam"], "side": m.get("label"), "value": round(v, config.DECIMALS),
                              "flip": bool(m.get("flip"))})
        times = [parse_time(i.get("at")) for i in items if i.get("at")]
        interval = round((max(times) - min(times)).total_seconds() / 86400, 2) if len(times) >= 2 else None
        res = {"id": o["id"], "relation": o["relation"], "level": self.reg.level(o), "construct": o["construct"],
               "status": o["status"], "decision": o.get("decision", "undecided"),
               "items": items, "magnitude": round(mag, config.DECIMALS), "threshold": thr,
               "weight": config.WEIGHTS[key], "flagged": mag >= thr - EPS, "interval_days": interval,
               "long_interval": interval is not None and interval > config.LONG_INTERVAL_DAYS}
        if res["flagged"]:
            res["prompt"] = self.prompt(o, pair)
        return res

    # ------------------------------------------------------------ prompts
    def _side_text(self, n, side):
        m, v, det, _ = side
        ex = self.reg.exams[m["exam"]]["label"]
        if "items" in m and m.get("keyed"):
            return (f"{n}. {m.get('label')}: your answers place you at {round(100 * (1 - v if m.get('flip') else v))}% "
                    f"of that scale's range."), True, [None]
        lines, ready, frames = [], True, []
        for d in det:
            it = self.reg.item(d["exam"], d["item"])
            if it["text"] is None:
                ready = False
                q = f"[{d['exam']} item {d['item']}: wording not in the repository]"
            elif it["text_kind"] == "field description":
                q = d["item"].replace("cover.", "").replace("_", " ")
            else:
                q = f"“{it['text']}”"
                if it.get("options"):
                    q += f" (a) {it['options']['a']} / (b) {it['options']['b']}"
            lab = f"{ex}, {('question ' + d['item']) if it['text_kind'] == 'item wording' else 'field'}"
            lines.append(f"{lab}: {q}\n   You answered: {d['answer_label']}")
            frames.append(self._frame(it, d["answer"]))
        body = f"{n}. " + "\n   ".join(lines) if len(lines) == 1 else f"{n}. " + "\n   ".join(
            ["Several questions:"] + [ln.replace("\n   ", "\n      ") for ln in lines])
        return body, ready, frames

    def _frame(self, it, answer):
        if it["exam"] == "raadsr" and not it["item"].startswith("cover."):
            try:
                return RAADS_TIME.get(scales.SCALES["raadsr4"].key(answer))
            except ValueError:
                return None
        tf = it["time_frame"]
        if tf.startswith("now") or tf.startswith("none stated (present"):
            return "now"
        return tf if tf in EXPLICIT_TIME else None

    def prompt(self, o, pair):
        a, b = pair
        ta, ra, fa = self._side_text(1, a)
        tb, rb, fb = self._side_text(2, b)
        level = self.reg.level(o)
        head = ("Your answers to two groups of questions point in different directions:" if level == "scale"
                else f"Two questions ask about {PHRASE[o['relation']]}, and your answers to them point different ways:")
        notes = []
        if (bool(a[0].get("flip")) != bool(b[0].get("flip")) and level != "scale"
                and o["relation"] != "opposite pole"):
            notes.append("The two statements are worded in opposite directions.")
        if level == "scale":
            notes.append("A high position on one usually goes with a low position on the other.")
        f1 = fa[0] if len(fa) == 1 else None
        f2 = fb[0] if len(fb) == 1 else None
        if f1 and f2 and f1 != f2:
            notes.append(f"The first is about {f1}; the second is about {f2}.")
        text = "\n\n".join([head, ta, tb] + ([" ".join(notes)] if notes else []) +
                           ["In a few words, how do these two answers fit together for you?"])
        return {"text": text, "ready": ra and rb, "input": "short_text"}


def _gap(sides):
    vals = [s[1] for s in sides if s[1] is not None]
    return max(vals) - min(vals) if len(vals) >= 2 else -1


def age_on(birth, ref):
    b = dt.date.fromisoformat(str(birth)[:10])
    r = dt.date.fromisoformat(str(ref)[:10])
    return r.year - b.year - ((r.month, r.day) < (b.month, b.day))


# ---------------------------------------------------------------- run
@mclog.traced("consistency.check", arg=1, out=lambda r: {"derived": len(r["values"]["consistency.asked_once"]), "compared": r["values"]["consistency.compared"], "flagged": r["values"]["consistency.count"], "skipped": len(r["extra"]["skipped"])})
def run(registry, raw_responses, now=None):
    answers, meta = load_responses(raw_responses)
    ck = Checker(registry, answers, meta, now)
    asked_once = []
    for o in registry.overlaps:
        if o.get("decision") == "ask_once" and o.get("status") != "dropped":
            asked_once += ck.derive(o, registry.ask_once_effects(o))
    comparisons, skipped = [], []
    present = {e for (e, _), r in answers.items() if not r.get("profile")}
    for o in registry.overlaps:
        if o.get("status") == "dropped" or not {m["exam"] for m in o["members"]} <= present:
            continue
        r = ck.compare(o)
        (skipped if "skipped" in r else comparisons).append(r)
    flagged = sorted([c for c in comparisons if c["flagged"]], key=lambda c: -c["magnitude"] * c["weight"])
    divs = []
    for c in flagged:
        divs.append({"id": c["id"], "relation": c["relation"], "level": c["level"], "construct": c["construct"],
                     "items": c["items"], "magnitude": c["magnitude"], "threshold": c["threshold"],
                     "prompt": c["prompt"], "explanation": None, "explained_at": None,
                     "detected_at": ck.now, "interval_days": c["interval_days"], "long_interval": c["long_interval"]})
    values = scores(comparisons, registry)
    values.update({"consistency.divergences": divs, "consistency.count": len(divs),
                   "consistency.unexplained": len(divs), "consistency.asked_once": asked_once,
                   "consistency.compared": len(comparisons)})
    eligible = len(comparisons) + len(skipped)
    exams_seen = sorted(present)
    observation = {"instrument": "consistency", "instrument_version": VERSION, "observed_at": ck.now,
                   "confidence": round(len(comparisons) / eligible, config.DECIMALS) if eligible else 0.0,
                   "retake_count": 0, "rater": "computed", "source": "computed",
                   "items_answered": sum(1 for r in answers.values() if not r.get("derived") and not r.get("profile")),
                   "items_total": sum(1 for e, _ in registry.order if e in exams_seen)}
    # Every comparison made (its magnitude, flag and weight) is Da'at's reading of the answers' agreement, so
    # a key, consistency.comparisons (docs/VISION.md, fifteenth statement). extra keeps the skipped overlaps
    # (provenance) and the filled responses (the answers the scorers read; see docs/modules/consistency.md).
    values["consistency.comparisons"] = comparisons
    return {"observation": observation, "values": values,
            "extra": {"skipped": skipped, "filled_responses": dump_responses(answers)}}


def comparisons_of(result):
    """A check's comparisons: the key, or (a result stored before it was a key) extra.comparisons."""
    v = (result.get("values") or {}).get("consistency.comparisons")
    return v if v is not None else (result.get("extra") or {}).get("comparisons") or []


def scores(comparisons, registry):
    v = {}
    if not comparisons:
        v["consistency.severity"] = 0.0
        v["consistency.score.total"] = None
        return v
    tw = sum(c["weight"] for c in comparisons)
    v["consistency.severity"] = round(sum(c["weight"] * c["magnitude"] for c in comparisons if c["flagged"]) / tw,
                                      config.DECIMALS)
    v["consistency.score.total"] = round(1 - sum(c["weight"] * c["magnitude"] for c in comparisons) / tw,
                                         config.DECIMALS)
    exams = sorted({it["exam"] for c in comparisons for it in c["items"]})
    for e in exams:
        cs = [c for c in comparisons if any(it["exam"] == e for it in c["items"])]
        w = sum(c["weight"] for c in cs)
        v[f"consistency.score.{e}"] = round(1 - sum(c["weight"] * c["magnitude"] for c in cs) / w, config.DECIMALS)
    return v


def combine(results, registry=None):
    """The subject's current consistency from the checks of their sessions, oldest first.

    Each check sees one session. An overlap's current comparison is the one from the latest check that
    compared it, so a later session supersedes a score or a divergence only for what it compared itself;
    its divergence entry (with any explanation given for it) comes from that same check. The ask-once
    derivations are the latest per item. The scores are computed again over those comparisons. The
    observation and `extra` are the latest check's (the session that produced this reading), except
    `extra.comparisons`, the combined comparisons, and `extra.sources`, naming the check each overlap was
    read from (its observation_id, else its position in `results`).
    -> a result in the format of run()."""
    if not results:
        raise ValueError("no consistency results to combine")
    comps, divs, derived, src = {}, {}, {}, {}
    for n, r in enumerate(results):
        own = {d["id"]: d for d in r["values"].get("consistency.divergences") or []}
        for c in comparisons_of(r):
            comps[c["id"]] = c
            src[c["id"]] = (r.get("observation") or {}).get("observation_id") or n
            divs.pop(c["id"], None)
            if c["flagged"] and c["id"] in own:
                divs[c["id"]] = own[c["id"]]
        for a in r["values"].get("consistency.asked_once") or []:
            derived[(a.get("exam"), a.get("item"))] = a
    comparisons = list(comps.values())
    last = results[-1]
    values = scores(comparisons, registry)
    flagged = sorted([c for c in comparisons if c["flagged"] and c["id"] in divs],
                     key=lambda c: -c["magnitude"] * c["weight"])
    dl = [divs[c["id"]] for c in flagged]
    values.update({"consistency.divergences": dl, "consistency.count": len(dl),
                   "consistency.unexplained": sum(1 for d in dl if not d.get("explanation")),
                   "consistency.asked_once": list(derived.values()), "consistency.compared": len(comparisons),
                   "consistency.comparisons": copy.deepcopy(comparisons)})  # what the scores are computed from
    extra = copy.deepcopy(last.get("extra") or {})
    extra.pop("comparisons", None)
    extra["sources"] = src
    return {"observation": copy.deepcopy(last["observation"]), "values": values, "extra": extra}


@mclog.traced("consistency.explain", arg=None, inp=lambda a, k: {"overlap": a[1] if len(a) > 1 else k.get("overlap_id")})
def explain(result, overlap_id, text, at=None):
    result = copy.deepcopy(result)
    divs = result["values"]["consistency.divergences"]
    for d in divs:
        if d["id"] == overlap_id:
            d["explanation"] = text
            d["explained_at"] = at or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            break
    else:
        raise KeyError(f"no divergence with id {overlap_id!r}; ids: {[d['id'] for d in divs]}")
    result["values"]["consistency.unexplained"] = sum(1 for d in divs if not d["explanation"])
    return result
