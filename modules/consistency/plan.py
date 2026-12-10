"""Planner: question order for a list of exams, with ask_once duplicates removed."""
import mclog
from .registry import SPLIT_PART_B, is_split


@mclog.traced("consistency.plan", arg=1)
def plan(registry, exams, preview_relations=(), preview_cross_exam_only=False):
    """exams: exam ids in administration order. preview_relations: relations whose
    `undecided` groups are treated as ask_once for this plan only (a preview for the owner)."""
    unknown = [e for e in exams if e not in registry.exams]
    if unknown:
        raise ValueError(f"unknown exam(s) {unknown}; known: {sorted(registry.exams)}")
    in_plan = {(e, i) for e, i in registry.order if e in exams}
    suppressed, applied, reworded = {}, [], {}
    for o in registry.overlaps:
        if o.get("status") == "dropped":
            continue
        dec = o.get("decision", "undecided")
        cross = len({m["exam"] for m in o["members"]}) > 1
        if dec == "undecided" and o["relation"] in preview_relations and (cross or not preview_cross_exam_only):
            dec = "ask_once"
        if dec != "ask_once":
            continue
        effects = {e["member"]: e for e in registry.ask_once_effects(o)}
        members = o["members"]
        ci = o.get("canonical", 0)
        order = [ci] + [i for i in range(len(members)) if i != ci]
        src = next((i for i in order if "item" in members[i]
                    and (members[i]["exam"], members[i]["item"]) in in_plan
                    and (members[i]["exam"], members[i]["item"]) not in suppressed), None)
        if src is None:
            continue
        s = members[src]
        for i, m in enumerate(members):
            if i == src or "item" not in m:
                continue
            key = (m["exam"], m["item"])
            if key not in in_plan or key in suppressed:
                continue
            if src == ci:
                eff = effects.get(f"{m['exam']}.{m['item']}")
                if not eff or not eff.get("derivable"):
                    continue
            elif registry.not_comparable_reason(o) or "map" in m or "map" in s or (
                    o["comparator"] == "age_vs_birthdate" and s["item"] != "birth_date"):
                continue
            suppressed[key] = {"exam": m["exam"], "item": m["item"],
                               "derived_from": {"exam": s["exam"], "item": s["item"]}, "overlap": o["id"]}
            applied.append(o["id"])
            spec = o.get("ask_once")
            if spec and src == ci:
                r = reworded.setdefault((s["exam"], s["item"]), {
                    "text": spec["wording"], "response_format": spec["response_format"], "overlaps": []})
                r["overlaps"].append(o["id"])
                r.setdefault("answers_for", []).append(f"{m['exam']}.{m['item']}")
                if spec.get("options"):
                    r["options"] = spec["options"]
                if is_split(o):
                    r["part_b"] = dict(SPLIT_PART_B)
    order = []
    for e in exams:
        for ex, it in registry.order:
            if ex == e and (ex, it) not in suppressed:
                item = registry.item(ex, it)
                q = {"exam": ex, "item": it, "text": item["text"], "text_kind": item["text_kind"]}
                if item.get("options"):
                    q["options"] = item["options"]
                if (ex, it) in reworded:
                    r = reworded[(ex, it)]
                    q.update({"source_text": item["text"], "text": r["text"], "text_kind": "merged wording",
                              "response_format": r["response_format"], "merged": sorted(set(r["overlaps"])),
                              "answers_for": r["answers_for"]})
                    if "options" in r:
                        q["source_options"], q["options"] = q.get("options"), r["options"]
                    if "part_b" in r:
                        q["part_b"] = r["part_b"]
                order.append(q)
    asked = {(q["exam"], q["item"]) for q in order}
    compares = []
    for o in registry.overlaps:
        if o.get("decision", "undecided") == "ask_once" or o["id"] in applied or o.get("status") == "dropped":
            continue
        keys = {(m["exam"], i) for m in o["members"] for i in (m["items"] if "items" in m else [m["item"]])}
        exams_in = {m["exam"] for m in o["members"]}
        if exams_in <= set(exams) and keys & asked:
            compares.append(o["id"])
    total = len(in_plan)
    return {"exams": list(exams), "count_total": total, "count_asked": len(order),
            "count_saved": total - len(order), "order": order, "suppressed": list(suppressed.values()),
            "ask_once_groups_applied": sorted(set(applied)), "comparisons": compares}
