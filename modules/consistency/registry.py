"""Load the item and overlap registries and describe each overlap group.

`describe(group)` adds computed fields to a group: its level (wording / construct / scale),
whether it can be compared, and, for every non-canonical member, what `ask_once` would do
(derivation rule and its effect on the instrument's scoring and published norms).
"""
import json
import os

from raadsr import key as raadsr_key

from . import config, scales
from .extract import ITEMS_PATH, OVERLAPS_PATH

RELATIONS = ("identical", "near-identical", "same construct", "opposite pole")
DECISIONS = ("undecided", "ask_once", "ask_both")
# `dropped`: the overlap council found the group is not a real overlap; it is never compared or derived.
STATUSES = ("sourced", "proposed", "dropped")
# Split response (ask_once.split): Part B asks whether the statement was true before 16.
SPLIT_PART_B = {"key": "before_16", "text": "Was this true of you before you were 16?", "options": ["Yes", "No"]}

# Exam ids that are not registry exams (blocks and earlier names), and the module each belongs to.
EXAM_ALIASES = {"pasqb": "pas", "pas_wechsler": "pas", "tmf": "anima_animus", "type_modes": "anima_animus",
                "sltdi": "anima_animus", "borderline_pas": "borderline"}
_exam_modules = None


def exam_module(exam):
    """The profile module an exam's answers belong to: the registry's `module` (items.json `exams`),
    else the alias above, else any other `pas*` block is PAS, else the exam's own name."""
    global _exam_modules
    if _exam_modules is None:
        with open(ITEMS_PATH, encoding="utf-8") as f:
            _exam_modules = {e: v.get("module", e) for e, v in json.load(f)["exams"].items()}
    if exam in _exam_modules:
        return _exam_modules[exam]
    return EXAM_ALIASES.get(exam, "pas" if str(exam).startswith("pas") else exam)


NORMS = {
    "raadsr": "The RAADS-R cut points (Social Relatedness %d, Circumscribed Interests %d, Language %d, Sensory Motor %d, "
              "total %d), sensitivity/specificity and group means (raads-r.md lines 156-183) were obtained with every "
              "item answered by the subject; they do not describe a total that contains derived answers." % tuple(
                  raadsr_key.CUT["raadsr." + k] for k in ("social_relatedness", "circumscribed_interests", "language",
                                                          "sensory_motor", "total")),
    "qcae": "The QCAE subscale ranges and validation (Reniers et al., 2011) assume all 31 items answered by the subject; "
            "a derived answer is not covered by them.",
    "soir": "The SOI-R facet alphas (soi-r.md line 42-47) and the author's norms assume every item answered by the "
            "subject; a derived answer is not covered by them.",
    "pasq": "The PASQ scoring key is not in the repository, so the effect on the PAS factor estimate cannot be stated.",
}


class Registry:
    def __init__(self, items_path=ITEMS_PATH, overlaps_path=OVERLAPS_PATH, items=None, overlaps=None):
        if items is None:
            with open(items_path, encoding="utf-8") as f:
                items = json.load(f)
        if overlaps is None:
            with open(overlaps_path, encoding="utf-8") as f:
                overlaps = json.load(f)
        self.data = items
        self.exams = items["exams"]
        self.items = {(it["exam"], it["item"]): it for it in items["items"]}
        self.order = [(it["exam"], it["item"]) for it in items["items"]]
        self.overlaps = overlaps["overlaps"]
        self.by_id = {o["id"]: o for o in self.overlaps}
        self.validate()

    def validate(self):
        seen = set()
        for o in self.overlaps:
            if o["id"] in seen:
                raise ValueError(f"duplicate overlap id {o['id']}")
            seen.add(o["id"])
            if o["relation"] not in RELATIONS:
                raise ValueError(f"{o['id']}: relation {o['relation']!r} not in {RELATIONS}")
            if o.get("decision", "undecided") not in DECISIONS:
                raise ValueError(f"{o['id']}: decision {o['decision']!r} not in {DECISIONS}")
            if o.get("status", "proposed") not in STATUSES:
                raise ValueError(f"{o['id']}: status {o['status']!r} not in {STATUSES}")
            if o.get("status") == "dropped" and o.get("decision") == "ask_once":
                raise ValueError(f"{o['id']}: a dropped group cannot be ask_once")
            self._validate_ask_once(o)
            if len(o["members"]) < 2:
                raise ValueError(f"{o['id']}: needs at least two members")
            for m in o["members"]:
                for it in member_items(m):
                    if (m["exam"], it) not in self.items:
                        raise ValueError(f"{o['id']}: unknown item {m['exam']}.{it}")

    def _validate_ask_once(self, o):
        spec = o.get("ask_once")
        if spec is None:
            return
        for k in ("wording", "response_format", "mapping_rule"):
            if not spec.get(k):
                raise ValueError(f"{o['id']}: ask_once.{k} is required")
        if spec.get("split"):
            can = o["members"][o.get("canonical", 0)]
            if "item" not in can or self.item(can["exam"], can["item"])["response_scale"]["id"] == "raadsr4":
                raise ValueError(f"{o['id']}: a split response needs a rated canonical item (Part A)")
            if not any(self.item(m["exam"], it)["response_scale"]["id"] == "raadsr4"
                       for m in o["members"] for it in member_items(m)):
                raise ValueError(f"{o['id']}: a split response needs a RAADS-R member (rebuilt from Parts A and B)")

    def apply_decisions(self, decisions):
        for oid, d in (decisions or {}).items():
            if oid not in self.by_id:
                raise ValueError(f"decisions: unknown overlap id {oid}")
            if isinstance(d, dict):
                self.by_id[oid]["decision"] = d.get("decision", self.by_id[oid]["decision"])
                if "canonical" in d:
                    self.by_id[oid]["canonical"] = d["canonical"]
            else:
                self.by_id[oid]["decision"] = d
            if self.by_id[oid]["decision"] not in DECISIONS:
                raise ValueError(f"decisions: {oid}: {d!r} not in {DECISIONS}")
            if self.by_id[oid]["decision"] == "ask_once" and self.by_id[oid].get("status") == "dropped":
                raise ValueError(f"decisions: {oid}: the group is dropped (not an overlap); it cannot be ask_once")

    def item(self, exam, item):
        return self.items[(exam, str(item))]

    # ---- per-group facts ----
    def level(self, o):
        if o.get("level") == "scale":
            return "scale"
        for m in o["members"]:
            for it in member_items(m):
                if self.item(m["exam"], it)["text"] is None:
                    return "construct"
        return "wording"

    def threshold_key(self, o):
        return "scale" if self.level(o) == "scale" else o["relation"]

    def not_comparable_reason(self, o):
        if o.get("status") == "dropped":
            return "dropped by the overlap council: not a real overlap"
        for m in o["members"]:
            ex = self.exams[m["exam"]]
            if not ex.get("administered", True):
                return f"{m['exam']} is not administered by any module"
            for it in member_items(m):
                sc = scales.SCALES[self.item(m["exam"], it)["response_scale"]["id"]]
                if not sc.values_in_repo and o["comparator"] == "scale":
                    return f"{m['exam']}.{it}: scale values / anchors not in the repository"
        if o.get("direction_confirmed") is False:
            return "direction between the members is not confirmed (item text or sign convention not in repository)"
        return None

    def footing(self, o, m):
        """RAADS-R footing for member m: the group's own, else matched to the partners' time frame."""
        if m["exam"] != "raadsr" or "footing" in m or m.get("keyed"):
            return m.get("footing")
        frames = {self.item(x["exam"], i)["time_frame"] for x in o["members"]
                  if x is not m and x["exam"] != "raadsr" for i in member_items(x)}
        if len(frames) == 1:
            f = config.RAADS_FOOTING_BY_PARTNER_TIME.get(frames.pop())
            if f:
                return f
        return "now"

    def resolved(self, o):
        """Members with their RAADS-R footing filled in."""
        out = []
        for m in o["members"]:
            f = self.footing(o, m)
            out.append(dict(m, footing=f) if f and "footing" not in m else m)
        return out

    def ask_once_effects(self, o):
        """Per non-canonical member: derivable?, rule, scoring effect (statements of fact)."""
        out = []
        ci = o.get("canonical", 0)
        members = self.resolved(o)
        can = members[ci]
        lvl = self.level(o)
        for i, m in enumerate(members):
            if i == ci:
                continue
            ref = f"{m['exam']}.{m.get('item') or '+'.join(m['items'])}"
            e = {"member": ref, "derived_from": f"{can['exam']}.{can.get('item') or '+'.join(can['items'])}"}
            why = None
            if lvl == "scale":
                why = "scale-level cross-check: item answers cannot be derived from a scale score"
            elif "items" in m or "items" in can:
                why = "one side is several items; no single answer to derive"
            elif "map" in m or "map" in can:
                why = "one side is categorical with a partial mapping; no inverse"
            elif self.not_comparable_reason(o):
                why = self.not_comparable_reason(o)
            elif o["comparator"] == "age_vs_birthdate" and m["item"] == "birth_date":
                why = "a birth date cannot be derived from an age"
            if why:
                e.update({"derivable": False, "reason": why})
                out.append(e)
                continue
            e["derivable"] = True
            e["rule"] = self._rule(o, can, m)
            e["scoring_effect"] = self._effect(o, can, m)
            out.append(e)
        return out

    def _rule(self, o, can, m):
        if o["comparator"] == "equal":
            return f"copy the canonical value through value_map ({', '.join(sorted(set(o.get('value_map', {}).values())))})"
        if o["comparator"] == "age_vs_birthdate":
            return ("age = whole years from jyotish.birth_date to raadsr.cover.date (or, if absent, the time the "
                    "birth date was answered)")
        cs = scales.SCALES[self.item(can["exam"], can["item"])["response_scale"]["id"]]
        ms = scales.SCALES[self.item(m["exam"], m["item"])["response_scale"]["id"]]
        flip = bool(can.get("flip")) != bool(m.get("flip"))
        if cs.id == ms.id == "raadsr4":
            return ("copy the four-option answer as given" + (
                "; reversed: now_and_young <-> never, only_now <-> only_young" if flip else ""))
        if ms.id == "raadsr4" and is_split(o):
            p = "(A >= 3)" if not flip else "(A <= 2)"
            y = "(B = Yes)" if not flip else "(B = No)"
            return (f"now = {p}, young = {y} (A = the canonical rating, B = '{SPLIT_PART_B['text']}'); "
                    "now and young -> now_and_young, now only -> only_now, young only -> only_young, "
                    "neither -> never")
        parts = [f"v = {norm_text(cs, can)}"]
        if flip:
            parts.append("v = 1 - v (the two members point in opposite directions)")
        parts.append(f"answer = {inverse_text(ms, m)}")
        return "; ".join(parts)

    def _effect(self, o, can, m):
        it = self.item(m["exam"], m["item"])
        cit = self.item(can["exam"], can["item"])
        sc = it["scoring"]
        facts = []
        if m["exam"] == "raadsr" and m["item"].startswith("cover."):
            return ["RAADS-R cover-page field; raads-r.md gives it no scoring use, so no RAADS-R score changes."]
        if m["exam"] in ("anima_animus", "jyotish"):
            return [f"{m['exam']}.{m['item']} is a {sc.get('subscale')}; the derived value is used where the "
                    f"answered value would be."]
        if m["exam"] == "raadsr":
            facts.append(f"RAADS-R item {m['item']} is summed into {sc['subscale']} and the total, keyed "
                         f"{sc['keying']}; the derived option's score enters both.")
            if can["exam"] != "raadsr" and is_split(o):
                facts.append("Split response: the RAADS-R option is rebuilt from the rating (now) and Part B "
                             "(before 16), so all four options can be written.")
            elif can["exam"] != "raadsr":
                fp = m.get("footing", "now")
                facts.append(f"The canonical item carries no RAADS-R time frame, so on the '{fp}' footing only "
                             f"'{config.RAADS_DERIVE_TRUE.get(fp, 'only_now')}' or 'never' can be written; the other "
                             f"two options are never produced.")
        elif m["exam"] == "qcae":
            facts.append(f"QCAE item {m['item']} is summed into {sc['subscale']} and {sc['scale']}"
                         f"{' (reverse-scored 1<->4, 2<->3)' if it['reverse_keyed'] else ''}; the derived rating enters "
                         f"both sums.")
            if cit["response_scale"]["points"] == 2 or can["exam"] == "raadsr":
                facts.append("The canonical answer has two levels on the common footing, so only 1 (Strongly "
                             "disagree) or 4 (Strongly agree) can be derived.")
        elif m["exam"] == "soir":
            facts.append(f"SOI-R item {m['item']} enters the {sc['subscale']} facet and the global score"
                         f"{' after reverse-coding' if it['reverse_keyed'] else ''}.")
        elif m["exam"] == "pasq":
            facts.append("PASQ item; the derived (a)/(b) choice enters the PASQ algorithm, whose key is not in the "
                         "repository.")
        if can["exam"] == m["exam"]:
            same = cit["scoring"].get("subscale") == sc.get("subscale") and sc.get("subscale")
            facts.append("Both items belong to the same instrument" + (f" and subscale ({sc['subscale']})" if same else "")
                         + ": with one derived from the other they agree by construction, so the instrument's "
                           "published internal consistency no longer describes this administration, and the "
                           "canonical answer is counted twice" + (" in that subscale." if same else "."))
        if m["exam"] in NORMS:
            facts.append(NORMS[m["exam"]])
        return facts

    def describe(self, o):
        d = dict(o)
        d["level"] = self.level(o)
        d["threshold"] = config.THRESHOLDS[self.threshold_key(o)]
        d["weight"] = config.WEIGHTS[self.threshold_key(o)]
        d["exams"] = sorted({m["exam"] for m in o["members"]})
        d["not_comparable"] = self.not_comparable_reason(o)
        d["ask_once_effects"] = self.ask_once_effects(o)
        return d


def is_split(o):
    return bool((o.get("ask_once") or {}).get("split"))


def member_items(m):
    return m["items"] if "items" in m else [m["item"]]


def norm_text(sc, m):
    if isinstance(sc, scales.ForcedChoice):
        return f"1 if option ({m.get('pole', 'a')}) chosen else 0"
    if isinstance(sc, scales.Options):
        fp = m.get("footing", sc.default_footing)
        return f"RAADS-R '{fp}' footing {config.RAADS_FOOTINGS[fp]}"
    if isinstance(sc, scales.Likert):
        return f"(x - {sc.lo}) / {sc.hi - sc.lo}"
    return "n/a"


def inverse_text(sc, m):
    if isinstance(sc, scales.ForcedChoice):
        p = m.get("pole", "a")
        q = "b" if p == "a" else "a"
        return f"({p}) if v >= 0.5 else ({q})"
    if isinstance(sc, scales.Options):
        fp = m.get("footing", sc.default_footing)
        return f"'{config.RAADS_DERIVE_TRUE.get(fp)}' if v >= 0.5 else 'never'"
    if isinstance(sc, scales.Likert):
        return f"round({sc.lo} + v * {sc.hi - sc.lo})"
    return "n/a"
