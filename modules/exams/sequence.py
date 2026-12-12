"""Administration sequence for a list of exams.

The ask-once and split-response planning is modules/consistency/plan.py; this module calls it
for the exams that carry consistency registry items and lays its result over the exam
definitions. Nothing of the planning is repeated here.
"""
from consistency.plan import plan as consistency_plan
from consistency.registry import Registry

from .loader import items_in_order, load


def administration(exam_ids, decisions=None, preview_relations=(), registry=None, defs=None):
    """The question sequence for exam_ids, in that order.

    decisions: {overlap id: decision} as `python -m consistency check --decisions` takes them.
    preview_relations: relations whose undecided groups are planned as ask_once (a preview).
    Returns {"exams", "plan", "sequence"}. Every item of every exam appears in "sequence";
    an item the planner suppresses has "asked": false and "derived_from"; an item the planner
    rewords carries "merged" (wording, response format, options, part_b for a split response).
    """
    defs = defs or {}
    exams = [defs.get(e) or load(e) for e in exam_ids]
    reg = registry or Registry()
    if decisions:
        reg.apply_decisions(decisions)
    reg_exams = [x["registry_exam"] for x in exams if x["registry_exam"]]
    p = consistency_plan(reg, reg_exams, tuple(preview_relations)) if reg_exams else None
    suppressed = {(s["exam"], s["item"]): s for s in (p["suppressed"] if p else [])}
    merged = {(q["exam"], q["item"]): q for q in (p["order"] if p else []) if q.get("text_kind") == "merged wording"}
    seq = []
    for x in exams:
        blocks = {b["id"]: b for b in x["blocks"]}
        for it in items_in_order(x):
            b = blocks[it["block"]]
            # A session keeps its rows as they are here (the runner stores them at creation): the frame the item
            # is shown in and what its scorer reads (order, block, show_if) travel with it, so a session is shown
            # and scored by the definition it was created with.
            q = {"exam": x["id"], "block": b["id"], "item": it["id"], "order": it.get("order"),
                 "respondent": b["respondent"], "status": it["status"], "text": it["text"], "text_kind": it["text_kind"],
                 "response_format": x["response_formats"][it["response_format"]], "asked": True,
                 "exam_title": x["title"], "block_title": b.get("title"),
                 "instructions": b.get("instructions") or x.get("instructions"), "display": b.get("display")}
            for k in ("label", "options", "show_if", "fills", "allow_unknown", "reverse_keyed", "registry",
                      "profile_fill", "prefill"):
                if it.get(k) is not None:
                    q[k] = it[k]
            ref = it["registry"] and (it["registry"]["exam"], it["registry"]["item"])
            if ref in suppressed:
                q["asked"] = False
                q["derived_from"] = suppressed[ref]["derived_from"]
                q["overlap"] = suppressed[ref]["overlap"]
            elif ref in merged:
                m = merged[ref]
                q["merged"] = {k: m[k] for k in ("text", "response_format", "merged", "answers_for", "options", "part_b")
                               if k in m}
            seq.append(q)
    plan = None
    if p:
        plan = {k: p[k] for k in ("exams", "count_total", "count_asked", "count_saved", "ask_once_groups_applied",
                                  "comparisons")}
    return {"exams": list(exam_ids), "plan": plan, "sequence": seq}
