"""Builds the exam definitions in defs/ from their sources.

Sources (nothing is written back to them):
  modules/consistency/registry/items.json   QCAE, RAADS-R, SOI-R, PASQ Primitive, Anima/Animus routing
                                            (item ids, wording, response scales, reverse keys)
  modules/consistency/scales.py             stored answer values of the registry's response scales
  modules/instruments/pasq_key.json         PASQ option poles (Primitive) and the Basic level items
  modules/instruments/jungian.json          TMF, observer polarity, stage blocks, type modes
  modules/instruments/borderline_pas.json   the borderline-and-PAS draft blocks
  modules/instruments/aacs.json             the AACS self form (instructions, scoring; wordings via the registry)
  (PAI-BOR: from the registry, which reads docs/research/pai-bor/source.md)
  docs/modules/pas.md                       the Wechsler entry form (subtests, test forms)

Run from modules/:  python -m exams build          (writes defs/*.json and the profile registry's items.json)
                    python -m exams build --check  (exit 1 if either differs from the sources)

The profile registry's item list (modules/profile/uprofile/registry/items.json) is generated here from the
definitions, so every answer the profile stores has one listing, made from one source (docs/design/essence.md
section 4.3; TC3-26). It reads the registry's `passages` rows for the readings made from each answer.
"""
import json
import os
import re

from consistency import scales as cscales

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DEFS = os.path.join(HERE, "defs")
FORMAT = "exam-definition/1"
PLANNER = "modules/consistency/plan.py"

REGISTRY = "modules/consistency/registry/items.json"
PASQ_KEY = "modules/instruments/pasq_key.json"
JUNGIAN = "modules/instruments/jungian.json"
BORDERLINE_PAS = "modules/instruments/borderline_pas.json"


def _load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- response formats

def _registry_format(scale_id):
    """A response format from a consistency scale: the values stored are what the scale parses."""
    s = cscales.SCALES[scale_id]
    f = {"consistency_scale": scale_id, "direction": s.direction, "values_in_repo": s.values_in_repo}
    if isinstance(s, cscales.ForcedChoice):
        f.update(type="forced_choice", points=2,
                 options=[{"value": "a", "label": None}, {"value": "b", "label": None}],
                 note="option wording is per item (item.options)")
    elif isinstance(s, cscales.CountBands):
        f.update(type="count_bands", points=s.points, min=s.lo, max=s.hi,
                 options=[{"value": i + 1, "label": lab, "count_min": lo, "count_max": hi}
                          for i, (lab, lo, hi) in enumerate(s.bands)])
    elif isinstance(s, cscales.Likert):
        lab = dict(s.anchors or [])
        f.update(type="likert", points=s.points, min=s.lo, max=s.hi,
                 options=[{"value": v, "label": lab.get(v)} for v in range(s.lo, s.hi + 1)])
    elif isinstance(s, cscales.Options):
        f.update(type="choice", points=s.points, options=[{"value": v, "label": lab} for v, lab in s.anchors])
    elif isinstance(s, cscales.Categorical):
        f.update(type="choice", points=s.points,
                 options=[{"value": v, "label": v} for v in s.values] if s.values else None)
        if not s.values:
            f["note"] = "choice field; its options are not in the repository"
    elif isinstance(s, cscales.Free):
        f.update(type=s.kind if s.kind != "unspecified" else "text")
        if s.kind == "unspecified":
            f["note"] = "entry format not stated in the source; free text (proposed)"
    elif isinstance(s, cscales.Unanchored):
        f.update(type="unanchored", points=s.points)
    return f


def _instrument_format(scale_id, sc, time_frame=None, stem=None):
    """A response format from an instrument JSON's response_scales entry."""
    anchors = sc["anchors"]
    if isinstance(anchors, dict):
        anchors = [[int(k), v] for k, v in anchors.items()]
    values = sc.get("values") or list(range(1, sc["points"] + 1))
    lab = {int(a): b for a, b in anchors}
    f = {"type": "likert", "points": sc["points"], "min": min(values), "max": max(values),
         "options": [{"value": v, "label": lab.get(v)} for v in values],
         "direction": sc.get("direction") or f"{max(values)} = {lab.get(max(values))}",
         "values_in_repo": True, "consistency_scale": None}
    if time_frame:
        f["time_frame"] = time_frame
    if stem:
        f["stem"] = re.sub(r"\s*\([^)]*docs/[^)]*\)$", "", stem)  # drop a trailing source note
    return f


def _item_options(fmt):
    return [o["value"] for o in fmt.get("options") or []]


# ---------------------------------------------------------------- shared pieces

def _exam(id, title, short, module, registry_exam, sources, blocks, items, formats, **extra):
    st = {i["status"] for i in items}
    d = {"format": FORMAT, "id": id, "title": title, "short_title": short, "module": module,
         "registry_exam": registry_exam, "status": st.pop() if len(st) == 1 else "mixed",
         "sources": sources, "generated_by": "python -m exams build (modules/exams/build.py)"}
    d.update(extra)
    d.setdefault("kind", "questionnaire")
    d.setdefault("instructions", None)
    if registry_exam:
        d["ask_once"] = {"planner": PLANNER, "registry_exam": registry_exam,
                         "note": "Ask-once suppression, merged wordings and split responses come from the "
                                 "consistency planner at run time (exams.sequence.administration); they are not "
                                 "copied into this file."}
    d["response_formats"] = formats
    d["blocks"] = blocks
    d["items"] = items
    return d


def _block(id, title, items, order, status, respondent="subject", instructions=None, **extra):
    b = {"id": id, "title": title, "order": order, "respondent": respondent, "status": status,
         "instructions": instructions, "items": [i["id"] for i in items]}
    b.update(extra)
    return b


def _registry_items(reg, exam):
    return [i for i in reg["items"] if i["exam"] == exam]


def _from_registry(ri, block, order, status, fmt_id=None, **extra):
    it = {"id": ri["item"], "block": block, "order": order, "text": ri["text"], "text_kind": ri["text_kind"],
          "response_format": fmt_id or ri["response_scale"]["id"], "reverse_keyed": ri["reverse_keyed"],
          "status": status, "registry": {"exam": ri["exam"], "item": ri["item"]}, "source": ri["source"],
          "subscale": (ri.get("scoring") or {}).get("subscale"), "time_frame": ri.get("time_frame")}
    if ri.get("options"):
        it["options"] = [{"value": k, "label": v} for k, v in ri["options"].items()]
    it.update(extra)
    return it


def _formats_for(items):
    return {fid: _registry_format(fid) for fid in sorted({i["response_format"] for i in items})}


# Items answered once in the profile ("About you" screen, birth data) and not asked again once the key
# holds a given value ("unknown", prefer not to say, is not one; with `values`, only those). answer: true =
# the profile value is the item's answer (same values); false = the item leaves the path and its answer
# is derived elsewhere: `from` names the registry item it is derived from, which the runner fills with the
# profile value in the consistency responses (docs/modules/server.md, Demographics).
PROFILE_FILL = {
    "anima_animus": {
        "sex_at_birth": {"key": "subject.sex_at_birth", "answer": True},
        "gender_identity": {"key": "subject.gender_identity", "answer": True},
        "sex_now": {"key": "subject.gender_identity", "answer": False, "values": ["man", "woman"],
                    "note": "not asked once the identity is man or woman (routing step 4 answers first; step 5 "
                            "reads unknown); still asked for non-binary or unknown"},
    },
    "raadsr": {
        "cover.gender": {"key": "subject.gender_identity", "answer": False,
                         "note": "derived from anima_animus.gender_identity (ask-once overlap)"},
        "cover.age": {"key": "subject.birth.date", "answer": False,
                      "note": "derived from jyotish.birth_date (ask-once overlap)"},
    },
}


def _profile_fill(exam, item):
    """The item's PROFILE_FILL entry, with `from` read from the registry's ask-once overlaps when its answer
    is derived elsewhere (answer: false and an overlap derives it), or None."""
    pf = PROFILE_FILL.get(exam, {}).get(item)
    if not pf or pf["answer"]:
        return pf
    from consistency.registry import Registry
    r = Registry()
    for o in r.overlaps:
        if o.get("decision") != "ask_once" or o.get("status") == "dropped":
            continue
        for e in r.ask_once_effects(o):
            if e["member"] == "%s.%s" % (exam, item) and e.get("derivable"):
                x, i = e["derived_from"].split(".", 1)
                return dict(pf, **{"from": {"exam": x, "item": i}})
    return pf


# ---------------------------------------------------------------- the exams

def qcae(reg):
    items = [_from_registry(ri, "qcae", n, "adopted")
             for n, ri in enumerate(_registry_items(reg, "qcae"), 1)]
    return _exam("qcae", reg["exams"]["qcae"]["label"], "QCAE", "qcae", "qcae",
                 ["docs/modules/qcae.md", REGISTRY], [_block("qcae", "QCAE", items, 1, "adopted")], items,
                 _formats_for(items),
                 order_basis="EMERGE numbering (items grouped by subscale). The published order is printed in "
                             "Reniers et al. (2011), not in hand (docs/modules/qcae.md); administering in EMERGE "
                             "order is proposed.")


def raadsr(reg):
    ris = _registry_items(reg, "raadsr")
    cover = [_from_registry(ri, "cover", n, "adopted", scored=False)
             for n, ri in enumerate([r for r in ris if r["item"].startswith("cover.")], 1)]
    main = [_from_registry(ri, "items", n, "adopted")
            for n, ri in enumerate([r for r in ris if not r["item"].startswith("cover.")], 1)]
    for it in cover:
        it["label"] = it["text"][0].upper() + it["text"][1:]
        if it["id"] in PROFILE_FILL["raadsr"]:
            it["profile_fill"] = _profile_fill("raadsr", it["id"])
    blocks = [_block("cover", "Cover page", cover, 1, "adopted"),
              _block("items", "Some life experiences and personality characteristics that may apply to you",
                     main, 2, "adopted", instructions="Check only one column.")]
    return _exam("raadsr", "Ritvo Autism Asperger Diagnostic Scale-Revised (RAADS-R)", "RAADS-R", "raadsr", "raadsr",
                 ["docs/modules/raads-r.md", REGISTRY], blocks, cover + main, _formats_for(cover + main),
                 instructions="It will take you about an hour to answer all the questions.")


def soir(reg):
    items = [_from_registry(ri, "soir", n, "adopted") for n, ri in enumerate(_registry_items(reg, "soir"), 1)]
    fmts = _formats_for(items)
    for alt in cscales.SOIR_5PT.values():
        fmts[alt] = _registry_format(alt)
    return _exam("soir", "Revised Sociosexual Orientation Inventory (SOI-R)", "SOI-R", "soir", "soir",
                 ["docs/modules/soi-r.md", REGISTRY], [_block("soir", "SOI-R", items, 1, "adopted")], items, fmts,
                 instructions="Please respond honestly to the following questions:",
                 forms={"default": "9-point",
                        "9-point": {"response_formats": {}},
                        "5-point": {"response_formats": dict(cscales.SOIR_5PT),
                                    "note": "Responses carry _meta.form = \"5-point\" (consistency scales.scale_for)."}})


PAIBOR_DOC = "docs/research/pai-bor/source.md"


def paibor(reg):
    """The 24 PAI-BOR items as the registry carries them from the Pittsburgh codebooks
    (docs/research/pai-bor/source.md). profile_key: the feature each item scores."""
    items = [_from_registry(ri, "paibor", n, "adopted", profile_key="borderline.features.%s" % ri["item"],
                            construct=ri["label"])
             for n, ri in enumerate(_registry_items(reg, "paibor"), 1)]
    return _exam("paibor", "Personality Assessment Inventory - Borderline Features Scale (PAI-BOR)", "PAI-BOR",
                 "borderline", "paibor", [PAIBOR_DOC, "docs/modules/borderline.md", REGISTRY],
                 [_block("paibor", "PAI-BOR", items, 1, "adopted")], items, _formats_for(items),
                 scoring_ref={"rule": PAIBOR_DOC + " section 5 (codebook scoring rows 29000-29004); features = "
                                      "item / 3 after reversing the RS items (docs/modules/borderline-scorer.md section 3)",
                              "status": "sourced"},
                 order_basis="Codebook serial order 19400-19423 = items 1-24, checked label by label against the "
                             "feature labels of docs/modules/borderline.md section 6 (source.md section 6).")


def pasq(reg, key):
    by_no = {str(i["item"]): i for i in key["primitive"]["items"]}
    items = []
    for n, ri in enumerate(_registry_items(reg, "pasq"), 1):
        k = by_no[ri["item"]]
        items.append(_from_registry(
            ri, "pasq", n, "adopted", dimension=k["dimension"],
            keying={"poles": k["poles"], "status": k["pole_basis"]["status"],
                    "dimension_status": k["dimension_basis"]["status"], "confidence": k["confidence"],
                    "source": PASQ_KEY}))
    return _exam("pasq", "PAS Indirect Assessment Inventory (PASQ), Primitive level", "PASQ Primitive", "pas", "pasq",
                 ["knowledgebase/pasf/pasq/pasq.js.md", REGISTRY, PASQ_KEY, "docs/instruments/pasq-key.md"],
                 [_block("pasq", "PASQ Primitive", items, 1, "adopted",
                         display="Show the two options in random order; store the option's natural letter "
                                 "(a or b). Source: pasq.htm lines 69-71 (docs/instruments/pasq-key.md).")],
                 items, _formats_for(items),
                 scoring_ref={"rule": PASQ_KEY + " primitive.scoring_rule", "status": "proposed"})


def pasqb(key):
    b = key["basic"]
    dims = {"EI": ("primd1", "Intellectual", ["E", "I"]), "RF": ("primd2", "Procedural", ["R", "F"]),
            "AU": ("primd3", "Social", ["A", "U"])}
    fmts = {"pasq_ab": _registry_format("pasq_ab"),
            "pole_EI": {"type": "choice", "points": 2, "options": [{"value": "E", "label": "E"}, {"value": "I", "label": "I"}],
                        "direction": "unordered", "values_in_repo": True, "consistency_scale": None},
            "pole_RF": {"type": "choice", "points": 2, "options": [{"value": "R", "label": "R"}, {"value": "F", "label": "F"}],
                        "direction": "unordered", "values_in_repo": True, "consistency_scale": None},
            "pole_AU": {"type": "choice", "points": 2, "options": [{"value": "A", "label": "A"}, {"value": "U", "label": "U"}],
                        "direction": "unordered", "values_in_repo": True, "consistency_scale": None}}
    poles = []
    for n, (dim, (pid, name, _)) in enumerate(dims.items(), 1):
        poles.append({"id": pid, "block": "primitive_poles", "order": n,
                      "text": f"Your primitive {name} dimension ({dim[0]}-{dim[1]})", "text_kind": "field label",
                      "response_format": f"pole_{dim}", "reverse_keyed": None, "status": "adopted",
                      "registry": None, "source": "https://www.pasf.org/pasq/pasqb.htm (" + PASQ_KEY + " basic.requires)",
                      "subscale": None, "time_frame": None,
                      "prefill": {"profile_key": f"pas.{dim.lower()}.primitive", "status": "proposed",
                                  "note": "the pole letter of the subject's primitive reading, when one exists"}})
    items = []
    for v in sorted(b["items"], key=lambda x: (x["position"], x["primitive_pole"] not in "ERA")):
        pid = dims[v["dimension"]][0]
        it = {"id": v["id"], "block": "basic", "order": v["position"], "text": v["stem"], "text_kind": "item wording",
              "options": [{"value": k, "label": t} for k, t in v["options"].items()],
              "response_format": "pasq_ab", "reverse_keyed": None, "status": "adopted", "registry": None,
              "source": v["text_source"], "subscale": None, "time_frame": None, "dimension": v["dimension"],
              "show_if": {"item": pid, "equals": v["primitive_pole"]},
              "keying": {"reads": v["options_read"], "status": v["options_read_basis"]["status"],
                         "confidence": v["confidence"], "source": PASQ_KEY}}
        if v.get("flag"):
            it["keying"]["flag"] = v["flag"]
        items.append(it)
    blocks = [_block("primitive_poles", "Your primitive PAS factors", poles, 1, "adopted",
                     instructions="Enter the three primitive factors before the Basic level questions."),
              _block("basic", "PASQ Basic level", items, 2, "adopted",
                     display="Each position has two variants; show the one whose show_if matches the subject's "
                             "primitive pole (36 questions per subject). Show the options in random order and store "
                             "the natural letter (a or b).",
                     per_subject=b["n_items_per_respondent"])]
    return _exam("pasqb", "PAS Indirect Assessment Inventory (PASQ), Basic level", "PASQ Basic", "pas", None,
                 [PASQ_KEY, "docs/instruments/pasq-key.md", "docs/instruments/borderline-and-pas.md"],
                 blocks, poles + items, fmts,
                 requires=[{"item_or_profile_key": f"pas.{d.lower()}.primitive", "for": "show_if of the basic block"}
                           for d in dims],
                 scoring_ref={"rule": PASQ_KEY + " basic.scoring_rule", "status": "proposed"})


WECHSLER = [  # docs/modules/pas.md, "Wechsler subtest map" and "Normal Level"
    ("D", "Digit Span", "E-I primitive"), ("A", "Arithmetic", "E-I compensation"),
    ("I", "Information", "E-I modification"), ("BD", "Block Design", "R-F primitive"),
    ("S", "Similarities", "R-F compensation"), ("C", "Comprehension", "R-F modification"),
    ("PA", "Picture Arrangement", "A-U primitive"), ("PC", "Picture Completion", "A-U compensation"),
    ("OA", "Object Assembly", "A-U modification"), ("DSy", "Digit Symbol", "quality of functioning")]


def pas_wechsler():
    fmts = {"test_form": {"type": "choice", "points": 4, "direction": "unordered", "values_in_repo": True,
                          "consistency_scale": None,
                          "options": [{"value": "WAIS", "label": "WAIS", "table": "Table 2"},
                                      {"value": "WAIS-R", "label": "WAIS-R on WAIS-R norms", "table": "Table 1"},
                                      {"value": "WB", "label": "Wechsler-Bellevue", "table": "Table 2"},
                                      {"value": "WB/G", "label": "Wechsler-Bellevue, modified (WB/G)", "table": "Table 2"}]},
            "weighted_score": {"type": "integer", "min": 0, "max": 19, "range_status": "proposed",
                               "direction": "higher = higher weighted (scaled) score", "values_in_repo": True,
                               "consistency_scale": None,
                               "note": "Weighted subtest scores; pas.md gives no range. 0-19 is the usual Wechsler "
                                       "scaled-score range and the prototype's input range (proposed)."}}
    form = [{"id": "form", "block": "form", "order": 1, "text": "Test form", "text_kind": "field label",
             "response_format": "test_form", "reverse_keyed": None, "status": "adopted", "registry": None,
             "source": "docs/modules/pas.md (Scoring rules step 3; Inputs accepted)",
             "subscale": None, "time_frame": None}]
    subs = [{"id": k, "block": "subtests", "order": n, "text": name, "text_kind": "field label",
             "response_format": "weighted_score", "reverse_keyed": None, "status": "adopted", "registry": None,
             "source": "docs/modules/pas.md (Wechsler subtest map)", "subscale": reading, "time_frame": None,
             "required": True}
            for n, (k, name, reading) in enumerate(WECHSLER, 1)]
    blocks = [_block("form", "Test form", form, 1, "adopted"),
              _block("subtests", "Weighted Wechsler subtest scores", subs, 2, "adopted",
                     instructions="Enter the weighted (scaled) score of each subtest, as printed on the report. "
                                  "Vocabulary is not used.")]
    return _exam("pas_wechsler", "PAS: weighted Wechsler subtest scores (entry form)", "PAS Wechsler entry", "pas", None,
                 ["docs/modules/pas.md"], blocks, form + subs, fmts, kind="entry_form",
                 scoring_ref={"rule": "docs/modules/pas.md (Normal Level, Scoring rules)", "status": "sourced"})


def _jungian_item(j, block, order):
    rs = j["response_scale"]["id"]
    keyed = j.get("keyed", "")
    it = {"id": j["id"], "block": block, "order": order, "text": j["text"], "text_kind": "item wording",
          "response_format": rs, "reverse_keyed": keyed.startswith("negative"), "status": j["status"],
          "registry": None, "source": JUNGIAN, "subscale": j.get("subscale"), "time_frame": None,
          "profile_key": j.get("profile_key"), "construct": j.get("construct")}
    return it


def anima_animus(reg, jg):
    fmts = {}
    routing_labels = {  # subject-facing labels (proposed), as in the UI prototype (ui/prototype/js/app.js)
        "sex_at_birth": "Sex at birth", "sex_now": "Sex now",
        "gender_identity": "What sex or gender do you identify with?",
        "orientation": "Orientation", "presentation": "How you present now",
        "partner_presentation": "The presentation you honestly prefer in a partner"}
    routing = []
    for n, ri in enumerate(_registry_items(reg, "anima_animus"), 1):
        it = _from_registry(ri, "routing", n, "adopted", label=routing_labels.get(ri["item"]), label_status="proposed")
        if ri["item"] in PROFILE_FILL["anima_animus"]:
            it["profile_fill"] = _profile_fill("anima_animus", ri["item"])
        if ri["item"] in ("presentation", "partner_presentation"):
            it["allow_unknown"] = True
        if ri["item"] == "partner_presentation":
            it["show_if"] = {"item": "orientation", "in": ["homosexual", "bisexual"]}
        routing.append(it)
    fmts.update(_formats_for(routing))
    for sid, sc in jg["response_scales"].items():
        fmts[sid] = _instrument_format(sid, sc)
    jitems = {i["id"]: i for i in jg["items"] + jg["adopted_items"]}
    blk = {b["id"]: b for b in jg["blocks"]}
    pol = blk["polarity"]
    tmf = [_jungian_item(jitems[i], "polarity_self", n) for n, i in enumerate([i for i in pol["items"] if i.startswith("tmf_")], 1)]
    obs = [_jungian_item(jitems[i], "polarity_observer", n) for n, i in enumerate([i for i in pol["items"] if i.startswith("aa_pol_obs_")], 1)]
    anima = [_jungian_item(jitems[i], "anima_stage", n) for n, i in enumerate(blk["anima_stage"]["items"], 1)]
    animus = [_jungian_item(jitems[i], "animus_stage", n) for n, i in enumerate(blk["animus_stage"]["items"], 1)]
    blocks = [
        _block("routing", "About you", routing, 1, "adopted",
               scoring_ref={"rule": "docs/modules/anima-animus.md (Routing)", "status": "sourced"}),
        _block("polarity_self", "Masculine and feminine (TMF, self form)", tmf, 2, "adopted",
               instructions=pol["instructions_self"],
               scoring_ref={"rule": pol["scoring"]["anima_animus.polarity.self"], "status": "proposed"}),
        _block("polarity_observer", "Masculine and feminine (observer form)", obs, 3, "draft", respondent="observer",
               instructions=pol["instructions_observer"],
               scoring_ref={"rule": pol["scoring"]["anima_animus.polarity.observer"], "status": "proposed"}),
        _block("anima_stage", "Feminine figures", anima, 4, "draft", instructions=blk["anima_stage"]["instructions"],
               scoring_ref={"rule": blk["anima_stage"]["scoring"], "status": "proposed"}),
        _block("animus_stage", "Masculine figures", animus, 5, "draft", instructions=blk["animus_stage"]["instructions"],
               scoring_ref={"rule": blk["animus_stage"]["scoring"], "status": "proposed"}),
    ]
    items = routing + tmf + obs + anima + animus
    return _exam("anima_animus", "Anima / Animus: routing form, polarity (TMF) and stage blocks", "Anima / Animus",
                 "anima_animus", "anima_animus",
                 ["docs/modules/anima-animus.md", "docs/instruments/jungian.md", REGISTRY, JUNGIAN], blocks, items,
                 {k: fmts[k] for k in sorted({i["response_format"] for i in items})})


AACS = "modules/instruments/aacs.json"


def aacs(reg, form):
    """The AACS self form: six items from the registry (worded in modules/instruments/aacs.json), 0-10."""
    items = [_from_registry(ri, "self", n, "adopted", profile_key="aacs.continuum")
             for n, ri in enumerate(_registry_items(reg, "aacs"), 1)]
    return _exam("aacs", reg["exams"]["aacs"]["label"], "AACS", "aacs", "aacs",
                 ["docs/modules/aacs.md", AACS, REGISTRY],
                 [_block("self", "Masculine and feminine (AACS, self form)", items, 1, "adopted",
                         instructions=form["instructions"],
                         scoring_ref={"rule": form["scoring"]["aacs.continuum"], "status": "sourced"})],
                 items, _formats_for(items), instructions=form["instructions"])


def type_modes(jg):
    blk = next(b for b in jg["blocks"] if b["id"] == "type_modes")
    jitems = {i["id"]: i for i in jg["items"]}
    items = [_jungian_item(jitems[i], "type_modes", n) for n, i in enumerate(blk["items"], 1)]
    fmts = {k: _instrument_format(k, jg["response_scales"][k]) for k in sorted({i["response_format"] for i in items})}
    return _exam("type_modes", "Jungian type modes (eight-mode set)", "Type modes", "anima_animus", None,
                 ["docs/instruments/jungian.md", JUNGIAN],
                 [_block("type_modes", "Type modes", items, 1, "draft", instructions=blk["instructions"],
                         scoring_ref={"rule": blk["scoring"], "status": "proposed"})], items, fmts)


def borderline_pas(bp):
    fmts = {k: _instrument_format(k, sc, sc.get("time_frame"), sc.get("stem")) for k, sc in bp["response_scales"].items()}
    blocks, items = [], []
    for bn, b in enumerate(bp["blocks"], 1):
        bitems = []
        for n, i in enumerate([x for x in bp["items"] if x["block"] == b["id"]], 1):
            it = {"id": i["id"], "block": b["id"], "order": n, "text": i["text"], "text_kind": "item wording",
                  "response_format": i["response_scale"], "reverse_keyed": i["keyed"] == "-", "status": i["status"],
                  "registry": None, "source": BORDERLINE_PAS, "subscale": i.get("subscale"),
                  "time_frame": bp["response_scales"][i["response_scale"]].get("time_frame"),
                  "profile_key": i.get("profile_key"), "construct": i.get("construct")}
            if i.get("fills"):
                dim = i["profile_key"].split(".")[1]
                it["fills"] = {"by": f"pas.{dim}.primitive", "values": i["fills"], "status": "proposed",
                               "note": "replace {natural} and {acquired} with the values for the subject's primitive pole"}
            bitems.append(it)
        sc = sorted({x["response_format"] for x in bitems})
        blocks.append(_block(b["id"], b["name"], bitems, bn, b.get("status", "draft"),
                             instructions=fmts[sc[0]].get("stem") if len(sc) == 1 else None,
                             scoring_ref={"rule": b["scoring"], "status": "proposed"},
                             validation_status=b.get("validation_status")))
        items += bitems
    return _exam("borderline_pas", "Borderline and PAS draft blocks", "Borderline / PAS drafts", "borderline", None,
                 ["docs/instruments/borderline-and-pas.md", BORDERLINE_PAS], blocks, items, fmts,
                 note="Each block can be administered on its own; pasqbs needs the subject's primitive PAS poles for "
                      "its fills, ptarousal supplements the QCAE.")


# ---------------------------------------------------------------- the profile registry's item list

ITEMS_JSON = os.path.join(ROOT, "modules", "profile", "uprofile", "registry", "items.json")
AXES_JSON = os.path.join(ROOT, "modules", "profile", "uprofile", "registry", "axes.json")
ITEMS_FORMAT = "profile-items/1"
# The instrument name of an answer row, by exam (and block where an exam's blocks go to different spheres). QCAE,
# its perspective-under-arousal block, SOI-R and AACS keep the names their stored rows already have.
ANSWER_ROWS = {
    "qcae": ("qcae", "QCAE"), "raadsr": ("raadsr", "RAADS-R"), "soir": ("soir", "SOI-R"), "aacs": ("aacs", "AACS"),
    "pasq": ("pas", "pasq"), "pasqb": ("pas", "pasqb"), "pas_wechsler": ("pas", "pas_wechsler"),
    "anima_animus": ("anima_animus", "anima_animus"), "type_modes": ("anima_animus", "type_modes"),
    "paibor": ("borderline", "paibor"),
    ("borderline_pas", "dcs"): ("borderline", "borderline_pas"),
    ("borderline_pas", "icd11bp"): ("borderline", "borderline_pas"),
    ("borderline_pas", "bollas"): ("borderline", "borderline_pas"),
    ("borderline_pas", "pasqbs"): ("pas", "pasqbs"), ("borderline_pas", "pasqc"): ("pas", "pasqc"),
    ("borderline_pas", "ptarousal"): ("qcae", "QCAE:ptarousal_responses"),
}
# Items that are not stored as answer rows, and why.
NOT_STORED = {
    ("raadsr", "cover"): "a cover-sheet field, not a measurement; kept in the take's side block (extra.cover)",
    ("pas_wechsler", "form"): "the test form, kept on the take as its test_form",
}
TREE_JSON = os.path.join(ROOT, "modules", "structure", "tree.json")
CHART_MODULES = ("jyotish", "babylonian")


def about_you_modules():
    """{module: its FACT_KEYS}: the modules whose reading function names "About you" answers its take points to
    (decided by delegation, T8 of docs/OPEN-ITEMS.md). The keys are the module's own list (readings.FACT_KEYS), kept
    nowhere else."""
    import importlib
    with open(TREE_JSON, encoding="utf-8") as f:
        names = json.load(f)["ruling"]["namespace_stations"]
    out = {}
    for m in sorted(names):
        try:
            keys = getattr(importlib.import_module(m + ".readings"), "FACT_KEYS", None)
        except ImportError:
            continue
        if keys:
            out[m] = tuple(keys)
    return out


def chart_pointers():
    """Takes that point to an observation of another sphere instead of copying it (essence.md sections 1.2 and
    1.4, C3): each chart take points to the subject.birth observation the engine ran on, and the SOI-R take (T8)
    to the observations of the About you answers its norm position was made from. The channel the birth
    data reaches the chart's station by is read from tree.json (the path joining the subject's station and the
    chart's), so a module moved to another station needs no change here. Where no channel joins the two, the
    birth data reaches the chart off the paths, and the row names the
    label proposed for that delivery under decision 4 (ruling.proposals.input_routes), if there is one."""
    with open(TREE_JSON, encoding="utf-8") as f:
        tree = json.load(f)
    ns = tree["ruling"]["namespace_stations"]
    proposed = ((tree["ruling"].get("proposals") or {}).get("input_routes") or {}).get("routes") or {}
    letter = {p["n"]: p["translit"] for p in tree["paths"]}
    rows = []
    for m in CHART_MODULES:
        ends = {ns["subject"], ns[m]}
        path = next((p for p in tree["paths"] if set(p["joins"]) == ends), None)
        if path:
            via = "path %d, %s (%s to %s)" % (path["n"], path["translit"], ns["subject"], ns[m])
        else:
            via = "off the paths: no channel joins %s and %s" % (ns["subject"], ns[m])
            if m in proposed:
                via += "; proposed label under decision 4: %s" % ", then ".join(
                    "path %d, %s" % (n, letter[n]) for n in proposed[m])
        rows.append({"kind": "pointer", "module": m, "field": "birth_observation",
                     "points_to": {"module": "subject", "observation": "the subject.birth take the engine ran on",
                                   "reads": ["subject.birth.lat"]},
                     "via": via, "basis": "essence.md section 1.4 (C3)"})
    for m, keys in about_you_modules().items():
        ends = {ns["subject"], ns[m]}
        path = next((p for p in tree["paths"] if set(p["joins"]) == ends), None)
        if path:
            via = "path %d, %s (%s to %s)" % (path["n"], path["translit"], ns["subject"], ns[m])
        else:
            via = "off the paths: no channel joins %s and %s" % (ns["subject"], ns[m])
            if m in proposed:
                via += "; proposed label under decision 4: %s" % ", then ".join(
                    "path %d, %s" % (n, letter[n]) for n in proposed[m])
        rows.append({"kind": "pointer", "module": m, "field": "about_you_from",
                     "points_to": {"module": "subject", "observation": "the observation each About you answer was given in",
                                   "reads": list(keys)},
                     "via": via, "basis": "T8 of docs/OPEN-ITEMS.md (a reading worked out from About you answers the take points to)"})
    return rows


def entry_rows(passages):
    """The journal entries, the journal's essence (decided by delegation, T11 of docs/OPEN-ITEMS.md): one row per field an
    entry keeps as an answer row of the journal take, under instrument intake.readings.ENTRIES and code
    "<n>.<field>" (n from 1, in the order the counts are made in), with the readings made from it (the passages rows
    whose made_from names the instrument and the field, or every entry)."""
    from intake.readings import ENTRIES, ENTRY_FIELDS
    rows = []
    for f in ENTRY_FIELDS + ("quoted_paragraphs",):
        reads = [r["key"] for r in passages if r["home"] == "journal" and any(
            m.get("answers") == ENTRIES and m.get("fields") in (f, "every entry") for m in r.get("made_from") or [])]
        rows.append({"kind": "entry", "module": "journal", "instrument": ENTRIES, "code": "<n>.%s" % f,
                     "field": f, "stored": True, "readings": reads,
                     "from": "python3 -m intake stats --journal --entries (modules/intake/cli.py), one writer's entries"})
    return rows


def _code(exam, block, iid):
    return iid.split(".", 1)[1] if (exam, block) == ("borderline_pas", "ptarousal") else iid


def _in_items(code, spec):
    """Whether an answer row's item code is named by a passages row's items: "1-10", "a,b,c" or one item."""
    for part in str(spec).split(","):
        part = part.strip()
        m = re.fullmatch(r"(\d+)-(\d+)", part)
        if m and code.isdigit() and int(m.group(1)) <= int(code) <= int(m.group(2)):
            return True
        if part == code:
            return True
    return False


def _readings_of(module, instrument, code, profile_key, passages, held):
    out = []
    for r in passages:
        if r["home"] != module:
            continue
        for mf in r.get("made_from") or []:
            if mf.get("answers") == instrument and ("items" not in mf or _in_items(code, mf["items"])):
                out.append(r["key"])
                break
    if profile_key and held.get(profile_key) == "passage" and profile_key not in out:
        out.append(profile_key)
    return out


def items_registry(defs):
    """The profile registry's item list, generated from the exam definitions: one row per item (the sphere its
    answer is filed under, the instrument and code of its answer row, its answer scale, the readings made from
    it), pointer rows for answers filled from another record and for the chart takes' birth observation, and
    observer rows (answer rows on an answer set whose rater is the observer)."""
    with open(AXES_JSON, encoding="utf-8") as f:
        axes = json.load(f)
    passages = axes.get("passages") or []
    held = {a["key"]: a.get("held") for a in axes["axes"]}
    rows = []
    for d in defs:
        respondent = {b["id"]: b.get("respondent", "subject") for b in d["blocks"]}
        for i in d["items"]:
            exam, block = d["id"], i["block"]
            module, inst = ANSWER_ROWS.get((exam, block)) or ANSWER_ROWS[exam]
            code = _code(exam, block, i["id"])
            row = {"kind": "observer" if respondent.get(block) == "observer" else "item", "exam": exam,
                   "item": i["id"], "block": block, "module": module, "instrument": inst, "code": code,
                   "scale": i["response_format"]}
            why = NOT_STORED.get((exam, block))
            if why:
                row.update({"stored": False, "reason": why, "readings": []})
            else:
                row.update({"stored": True, "readings": _readings_of(module, inst, code, i.get("profile_key"),
                                                                     passages, held)})
            if row["kind"] == "observer":
                row["on"] = "an answer set (role responses) whose rater is the observer, linked to the take of its session"
            rows.append(row)
    exams = {d["id"] for d in defs}
    for d in defs:
        for i in d["items"]:
            pf = i.get("profile_fill")
            if not pf:
                continue
            module, inst = ANSWER_ROWS.get((d["id"], i["block"])) or ANSWER_ROWS[d["id"]]
            row = {"kind": "pointer", "exam": d["id"], "item": i["id"], "module": module, "instrument": inst,
                   "code": _code(d["id"], i["block"], i["id"])}
            frm = pf.get("from")
            if frm and frm["exam"] in exams:
                # as the pipeline points (pipeline._cover_pointers): to the answer of the exam the overlap derives
                # it from when that exam was answered in the session, else to the record that holds the key
                row.update({"points_to": {"exam": frm["exam"], "item": frm["item"]},
                            "else_points_to": {"key": pf["key"]}, "via": "ask-once overlap",
                            "when": "the answer was given in that record and not asked here"})
            elif frm:
                # the overlap derives it from a record that is not an exam (the chart's birth date): the pointer goes
                # to the one store of that fact, the subject's record
                row.update({"points_to": {"key": pf["key"]}, "via": "ask-once overlap",
                            "overlap_from": {"exam": frm["exam"], "item": frm["item"]},
                            "when": "the answer was given in that record and not asked here"})
            else:
                row.update({"points_to": {"key": pf["key"]}, "via": "About you",
                            "when": "the answer was given in that record and not asked here"})
            rows.append(row)
    rows += chart_pointers()
    rows += entry_rows(passages)
    return {"format": ITEMS_FORMAT, "generated_by": "modules/exams/build.py (python3 -m exams build)",
            "about": "Every answer the profile stores, generated from the exam definitions (modules/exams/defs) and "
                     "the axis registry's passages rows; a hand edit is replaced at the next build. kind item: an answer row of the "
                     "sphere it is filed under (module), under its instrument and code; observer: the same, on "
                     "an observer's answer set; pointer: where a take points to an answer or observation kept in "
                     "another record instead of copying it; entry: a field of a journal entry, kept as an answer row of the "
                     "journal take (the journal's essence). stored false: not a measurement, with the reason. "
                     "docs/design/essence.md section 4.3.",
            "counts": {k: sum(1 for r in rows if r["kind"] == k) for k in ("item", "observer", "pointer", "entry")},
            "rows": rows}


def build_all():
    reg, key, jg, bp = _load(REGISTRY), _load(PASQ_KEY), _load(JUNGIAN), _load(BORDERLINE_PAS)
    return [qcae(reg), raadsr(reg), soir(reg), pasq(reg, key), pasqb(key), pas_wechsler(),
            anima_animus(reg, jg), type_modes(jg), borderline_pas(bp), paibor(reg), aacs(reg, _load(AACS))]


def dumps(d):
    return json.dumps(d, indent=1, ensure_ascii=False) + "\n"


def write(check=False):
    """Write defs/<id>.json and the profile registry's items.json; with check=True write nothing and return
    the ids (and "registry/items.json") whose file differs."""
    os.makedirs(DEFS, exist_ok=True)
    stale = []
    defs = build_all()
    targets = [(os.path.join(DEFS, d["id"] + ".json"), d["id"], d) for d in defs]
    targets.append((ITEMS_JSON, "registry/items.json", items_registry(defs)))
    for path, name, d in targets:
        new = dumps(d)
        old = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                old = f.read()
        if old != new:
            stale.append(name)
            if not check:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
    return stale
