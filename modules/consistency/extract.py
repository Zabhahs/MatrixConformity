"""Build the item registry (registry/items.json) from the repository's documents.

Item text is copied from the documents as written; nothing is reconstructed. Instruments
whose item wording is not in the repository are registered with text null (if their item
count is documented) or listed under `instruments_without_items`.

Run from modules/: python3 -m consistency build
"""
import json
import os
import re

from soir import scoring as soir_scoring

from . import scales

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
REG = os.path.join(HERE, "registry")
ITEMS_PATH = os.path.join(REG, "items.json")
OVERLAPS_PATH = os.path.join(REG, "overlaps.json")

QCAE_DOC = "docs/modules/qcae.md"
RAADS_DOC = "docs/modules/raads-r.md"
SOIR_DOC = "docs/modules/soi-r.md"
ANIMA_DOC = "docs/modules/anima-animus.md"
BORD_DOC = "docs/modules/borderline.md"
PAIBOR_DOC = "docs/research/pai-bor/source.md"
JYOTISH_DOC = "docs/modules/jyotish.md"
AACS_DOC = "docs/research/aacs/paper.md"
AACS_FORM = "modules/instruments/aacs.json"
PASQ_DOC = "knowledgebase/pasf/pasq/pasq.js.md"

EXAMS = {
    "qcae": {"label": "Questionnaire of Cognitive and Affective Empathy (QCAE)", "module": "qcae",
             "source": QCAE_DOC, "item_text_in_repo": True, "administered": True,
             "note": "Item numbers are EMERGE's (grouped by subscale), not the published order "
                     "(qcae.md lines 9-23)."},
    "raadsr": {"label": "RAADS-R", "module": "raadsr", "source": RAADS_DOC, "item_text_in_repo": True,
               "administered": True, "note": "Items 1-80 plus the cover-page fields (ids cover.*)."},
    "soir": {"label": "SOI-R", "module": "soir", "source": SOIR_DOC, "item_text_in_repo": True,
             "administered": True, "note": "9-point version; the 5-point form is read when the "
                                           "responses carry _meta.form = \"5-point\"."},
    "pasq": {"label": "PAS Indirect Assessment Inventory (PASQ), primitive level", "module": "pas",
             "source": PASQ_DOC, "item_text_in_repo": True, "administered": True,
             "note": "70 forced-choice (a)/(b) items. The scoring key (which item reads which PAS "
                     "factor, which option is which pole) is not in the repository; construct tags "
                     "are proposed from the wording."},
    "anima_animus": {"label": "Anima / Animus routing inputs", "module": "anima_animus",
                     "source": ANIMA_DOC, "item_text_in_repo": True, "administered": True,
                     "note": "Field definitions, not subject-facing wording (text_kind field description)."},
    "jyotish": {"label": "Jyotish birth data", "module": "jyotish", "source": JYOTISH_DOC,
                "item_text_in_repo": True, "administered": True,
                "note": "Field definitions (text_kind field description)."},
    "aacs": {"label": "Anima-Animus Continuum Scale (AACS), self-rated", "module": "aacs",
             "source": AACS_FORM, "item_text_in_repo": True, "administered": True,
             "note": "6 items, 0-10 (0 extremely masculine, 5 equally masculine and feminine, 10 extremely "
                     "feminine). The project's wordings of the article's six item contents (aacs_article), "
                     "adopted by the owner (docs/modules/aacs.md). Scored by the aacs module."},
    "paibor": {"label": "PAI-BOR", "module": "borderline", "source": PAIBOR_DOC, "item_text_in_repo": True,
               "administered": True,
               "note": "24 items, 0-3. Wordings, anchors, subscales and reverse keys from the Pittsburgh "
                       "codebooks (docs/research/pai-bor/source.md); feature labels from borderline.md "
                       "section 6. Exam paibor; scored by the borderline module."},
}

INSTRUMENTS_WITHOUT_ITEMS = [
    {"instrument": "SL-TDI (Singer-Loomis Type Deployment Inventory)", "module": "anima_animus",
     "what_is_in_repo": "Eight mode scales IS, ES, IN, EN, IT, ET, IF, EF; scored independently.",
     "missing": "Item set, item count, response scale (not in hand).",
     "ref": "docs/modules/anima-animus.md:135-158"},
    {"instrument": "Anima / Animus stage item bank", "module": "anima_animus",
     "what_is_in_repo": "Four stages per figure and positive/negative face.",
     "missing": "No items specified (OBJECTIVE phase 4).", "ref": "docs/modules/anima-animus.md:87-117"},
    {"instrument": "PASQ basic level", "module": "pas",
     "what_is_in_repo": "Its existence and purpose (pasq.html.md).",
     "missing": "Questions file pasq/pasqbques.js was skipped by the knowledgebase builder.",
     "ref": "knowledgebase/pasf/SKIPPED.md:22-23"},
    {"instrument": "PASQ contact level", "module": "pas", "what_is_in_repo": "Marked not yet developed.",
     "missing": "Not developed by the source.", "ref": "knowledgebase/pasf/pasq/pasqc.htm.md"},
    {"instrument": "Wechsler subtests (PAS input)", "module": "pas",
     "what_is_in_repo": "Ten weighted subtest scores and the scoring charts.",
     "missing": "Performance tests, not questionnaire items; not registered.",
     "ref": "docs/modules/pas.md:35-47"},
]


def _read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read().split("\n")


def _numbered(lines, start_pat, stop_pat, item_pat=r"^(\d+)\.\s+(.*)$"):
    """Numbered list items with indented continuation lines -> [(n, text, line_no)]."""
    out, on = [], False
    for i, ln in enumerate(lines, 1):
        if re.match(start_pat, ln):
            on = True
            continue
        if on and re.match(stop_pat, ln):
            break
        if not on:
            continue
        m = re.match(item_pat, ln)
        if m:
            out.append([int(m.group(1)), m.group(2).strip(), i])
        elif out and ln.startswith("    ") and ln.strip():
            out[-1][1] += " " + ln.strip()
    return out


def qcae_items():
    lines = _read(QCAE_DOC)
    sub, subs = None, {}
    for ln in lines:
        m = re.match(r"^\*\*(.+)\*\*$", ln.strip())
        if m:
            sub = m.group(1)
        m = re.match(r"^(\d+)\.", ln)
        if m and sub:
            subs[int(m.group(1))] = sub
    scale = scales.SCALES["qcae4"].describe()
    out = []
    for n, text, ln in _numbered(lines, r"^## Items", r"^## Scoring"):
        rev = text.endswith("*")
        text = text.rstrip("*").strip()
        cog = n <= 19
        out.append({"exam": "qcae", "item": str(n), "text": text, "text_kind": "item wording",
                    "source": f"{QCAE_DOC}:{ln}", "response_scale": scale, "reverse_keyed": rev,
                    "scoring": {"subscale": subs[n], "scale": "Cognitive Empathy" if cog else "Affective Empathy"},
                    "time_frame": "none stated (present tense)"})
    return out


def _raads_subscales(lines):
    subs = {}
    for ln in lines:
        m = re.match(r"^\| (Social Relatedness|Circumscribed Interests|Language|Sensory Motor) \| ([\d, ]+) \| \d+ \| \d+ \| \d+ \|$", ln)
        if m:
            for n in m.group(2).split(","):
                subs[int(n)] = m.group(1)
    return subs


def raadsr_items():
    lines = _read(RAADS_DOC)
    subs = _raads_subscales(lines)
    scale = scales.SCALES["raadsr4"].describe()
    out = []
    cover_line = next(i for i, ln in enumerate(lines, 1) if "The cover page collects" in ln)
    cover = [("name", "name", "text"), ("address", "address", "text"), ("phone", "phone", "text"),
             ("date", "date", "date"), ("age", "age", "number"), ("gender", "gender", "unspecified_choice"),
             ("marital_status", "marital status", "unspecified_choice"),
             ("children", "children (with any psychiatric or neurological disabilities)", "unspecified"),
             ("drivers_license", "driver's license", "unspecified_choice"),
             ("education", "education (regular class or special education)", "education_class"),
             ("prior_diagnoses", "prior diagnoses", "text"),
             ("speech_onset", "when the person began speaking (at the usual time, about 24 months; late, at or "
                              "after 30 months; or no information)", "speech_onset")]
    for key, text, sid in cover:
        out.append({"exam": "raadsr", "item": "cover." + key, "text": text, "text_kind": "field description",
                    "source": f"{RAADS_DOC}:{cover_line}", "response_scale": scales.SCALES[sid].describe(),
                    "reverse_keyed": False, "scoring": {"subscale": None, "note": "cover page; no scoring use stated"},
                    "time_frame": "at the time of answering" if key != "speech_onset" else "early childhood"})
    for n, text, ln in _numbered(lines, r"^## Items", r"^## Normative"):
        norm = text.startswith("\\*")
        text = re.sub(r"^\\\*\s*", "", text)
        out.append({"exam": "raadsr", "item": str(n), "text": text, "text_kind": "item wording",
                    "source": f"{RAADS_DOC}:{ln}", "response_scale": scale, "reverse_keyed": norm,
                    "scoring": {"subscale": subs[n], "keying": "normative (0/1/2/3)" if norm else "symptom (3/2/1/0)"},
                    "time_frame": "given by the answer: now, before age 16, both, or never"})
    return out


def soir_items():
    lines = _read(SOIR_DOC)
    out = []
    facet = {n: k.split(".")[1].capitalize() for k, ns in soir_scoring.FACETS.items() if k != "soir.global"
             for n in ns}
    for i, ln in enumerate(lines, 1):
        m = re.match(r"^\| (\d) \| (.+?) \| (.+?) \|$", ln)
        if not m:
            continue
        n, text = int(m.group(1)), m.group(2)
        sid = "soir_count9" if n <= 3 else ("agree9" if n <= 6 else "freq9")
        tf = "the past 12 months" if "past 12 months" in text else "none stated"
        out.append({"exam": "soir", "item": str(n), "text": text, "text_kind": "item wording",
                    "source": f"{SOIR_DOC}:{i}", "response_scale": scales.SCALES[sid].describe(),
                    "reverse_keyed": n in soir_scoring.REVERSED, "scoring": {"subscale": facet[n]}, "time_frame": tf})
    return out


PASQ_TIME = [
    (r"and even today|Even today|As far back as I can remember|I have always|I have often|Normally, I have|"
     r"I normally have", "growing up and now"),
    (r"growing up|high school|elementary school|in school|In school|school playground|school years|"
     r"During school|when I was young|early school years|When I was in school|As I was growing", "school years / growing up"),
    (r"\bNow\b|present work", "now"),
]


def pasq_time(stem, options=None):
    # The stem decides; when it names no period, the options may (PASQ 57: "... in school
    # subjects"). Decisions council, docs/audit/decisions-council/resolution.md §2 F.
    for text in (stem, " ".join((options or {}).values())):
        for pat, tf in PASQ_TIME:
            if re.search(pat, text):
                return tf
    return "now (none stated)"


def pasq_items(tags):
    lines = _read(PASQ_DOC)
    out, cur = [], None
    for i, ln in enumerate(lines, 1):
        m = re.match(r"^(\d+)\.\s+(.*)$", ln)
        if m:
            cur = {"exam": "pasq", "item": m.group(1), "stem": m.group(2).strip(), "options": {},
                   "source": f"{PASQ_DOC}:{i}"}
            out.append(cur)
            continue
        m = re.match(r"^\s+- \(([ab])\) (.*)$", ln)
        if m and cur:
            cur["options"][m.group(1)] = m.group(2).strip()
    scale = scales.SCALES["pasq_ab"].describe()
    res = []
    for it in out:
        res.append({"exam": "pasq", "item": it["item"], "text": it["stem"], "text_kind": "item wording",
                    "options": it["options"], "source": it["source"], "response_scale": scale,
                    "reverse_keyed": None, "scoring": {"subscale": None,
                                                       "note": "scoring key not in repository"},
                    "time_frame": pasq_time(it["stem"], it["options"]),
                    "_proposed": tags.get(int(it["item"]), [])})
    return res


def anima_items():
    lines = _read(ANIMA_DOC)
    sids = {"sex_at_birth": "sex", "sex_now": "sex", "gender_identity": "gender_identity",
            "orientation": "orientation", "presentation": "presentation7", "partner_presentation": "presentation7"}
    tf = {"sex_at_birth": "at birth", "sex_now": "now", "presentation": "now", "partner_presentation": "now"}
    out = []
    for i, ln in enumerate(lines, 1):
        m = re.match(r"^\| `(\w+)` \| (.+) \|$", ln)
        if m and m.group(1) in sids:
            out.append({"exam": "anima_animus", "item": m.group(1), "text": m.group(2), "text_kind": "field description",
                        "source": f"{ANIMA_DOC}:{i}", "response_scale": scales.SCALES[sids[m.group(1)]].describe(),
                        "reverse_keyed": False, "scoring": {"subscale": "routing input"},
                        "time_frame": tf.get(m.group(1), "none stated")})
    return out


# The six items in the order the article lists them: (content as the article describes it,
# Table 1 variable name as printed, whether the name-to-item match is certain).
AACS_CONTENT = [
    ("where they thought P should be", "R_P", False),
    ("where they thought P would place themself", "P_P", False),
    ("how P looks", "PLOOK.S", True),
    ("how P feels", "PFEELS", True),
    ("what P does", "PDOES", True),
    ("what P's interests are", "PINTERES", True),
]
AACS_CONTINUUM = {
    "ends": {"masculine": "extremely masculine", "feminine": "extremely feminine"},
    "centre": "equally masculine and feminine",
    "numeric_range": None, "low_end": None,
    "note": "The article gives the two ends and the centre only. The numbers on the 11 points "
            "(1-11, 0-10 or -5..+5), which end carries the low number and the labels between are unknown."}


def aacs_items():
    """The six AACS items, worded in modules/instruments/aacs.json (scored by modules/aacs)."""
    lines = _read(AACS_FORM)
    with open(os.path.join(ROOT, AACS_FORM), encoding="utf-8") as f:
        form = json.load(f)
    sc = scales.SCALES["aacs11"].describe()
    out = []
    for it in form["items"]:
        ln = next(i for i, l in enumerate(lines, 1) if json.dumps(it["text"]) in l)
        out.append({"exam": "aacs", "item": it["item"], "text": it["text"], "text_kind": "item wording",
                    "source": f"{AACS_FORM}:{ln}", "response_scale": sc, "reverse_keyed": False,
                    "scoring": {"subscale": "continuum (unidimensional)"}, "time_frame": "now (present tense)"})
    return out


def aacs_article():
    """The AACS as the article describes it (Chow & Jeffery 2018, quoted in docs/research/aacs/paper.md):
    item contents, Table 1 variable names and loadings, the continuum, the rater. A record beside the
    aacs exam items, which word these contents (modules/instruments/aacs.json)."""
    lines = _read(AACS_DOC)
    ln = next(i for i, l in enumerate(lines, 1) if l.startswith("> The Anima-Animus Continuum Scale: A 6-item"))
    loads = {}
    for i, l in enumerate(lines, 1):
        m = re.match(r"^\| (PFEELS|PLOOK\.S|P_P|R_P|PDOES|PINTERES) \| (\.\d+) \|$", l)
        if m:
            loads[m.group(1)] = (float(m.group(2)), i)
    if len(loads) != 6:
        raise ValueError(f"aacs: Table 1 of {AACS_DOC} gives {sorted(loads)}, not six loadings")
    items = [{"item": str(n), "content": content,
              "variable": var,
              "variable_match": "certain from the name" if certain else "reading of the name, not stated in the article",
              "factor_loading": loads[var][0], "table_source": f"{AACS_DOC}:{loads[var][1]}"}
             for n, (content, var, certain) in enumerate(AACS_CONTENT, 1)]
    return {"source": f"{AACS_DOC}:{ln}",
            "content_kind": "the article's description of each item (Instrument paragraph), in the article's "
                            "order; not the verbatim instrument text, which the article does not print",
            "rater": "observer: the rater places P, someone they are extremely close to and have known for at "
                     "least three years",
            "points": 11, "continuum": AACS_CONTINUUM,
            "reliability": {"alpha": 0.964, "one_component_variance": 0.86},
            "slots": "worded by the aacs exam items 1-6, in this order (modules/instruments/aacs.json)",
            "items": items}


def paibor_items():
    """Labels and RS marks from borderline.md section 6; wording, codebook serial, RS mark, subscale and
    page from the item table of docs/research/pai-bor/source.md section 5. The two RS marks must agree."""
    labels = {}
    for i, ln in enumerate(_read(BORD_DOC), 1):
        if not re.match(r"^\| \d+ [A-Z]", ln):
            continue
        for cell in ln.strip("|").split("|"):
            m = re.match(r"^\s*(\d+) (.+?)\s*$", cell)
            if m:
                labels[int(m.group(1))] = (m.group(2).replace("(RS)", "").strip(), m.group(2).endswith("(RS)"))
    row = re.compile(r"^\| (\d+) \| (194\d\d) \| (.+?) \| (RS|) *\| (.+?) \| ([\d-]+) \| .+ \|$")
    out = {}
    for i, ln in enumerate(_read(PAIBOR_DOC), 1):
        m = row.match(ln)
        if not m:
            continue
        n = int(m.group(1))
        lab, rs = labels[n]
        if rs != (m.group(4) == "RS"):
            raise ValueError(f"paibor {n}: reverse key differs between {BORD_DOC} and {PAIBOR_DOC}")
        out[n] = {"exam": "paibor", "item": str(n), "text": m.group(3), "label": lab,
                  "text_kind": "item wording", "source": f"{PAIBOR_DOC}:{i}",
                  "origin": {"document": "35408 PAI-BOR codebooks (EIFB and Couples), D-Scholarship@Pitt",
                             "serial": m.group(2), "page": m.group(6)},
                  "response_scale": scales.SCALES["paibor4"].describe(),
                  "reverse_keyed": rs, "scoring": {"subscale": m.group(5)},
                  "time_frame": "none stated in the source"}
    if sorted(out) != sorted(labels) or len(out) != 24:
        raise ValueError(f"paibor: {PAIBOR_DOC} items {sorted(out)} do not match the 24 labels of {BORD_DOC}")
    return [out[k] for k in sorted(out)]


def jyotish_items():
    lines = _read(JYOTISH_DOC)
    ln = next(i for i, l in enumerate(lines, 1) if l.startswith("Birth date, local clock time"))
    fields = [("birth_date", "Birth date", "date"), ("birth_time", "local clock time", "time"),
              ("time_zone", "IANA time zone of the birth place", "text"), ("latitude", "latitude", "number"),
              ("longitude", "longitude", "number")]
    return [{"exam": "jyotish", "item": k, "text": t, "text_kind": "field description",
             "source": f"{JYOTISH_DOC}:{ln}", "response_scale": scales.SCALES[s].describe(),
             "reverse_keyed": False, "scoring": {"subscale": "engine input"}, "time_frame": "at birth"}
            for k, t, s in fields]


def build():
    from .tags import PASQ_TAGS
    with open(OVERLAPS_PATH, encoding="utf-8") as f:
        overlaps = json.load(f)["overlaps"]
    items = (qcae_items() + raadsr_items() + soir_items() + pasq_items(PASQ_TAGS) + anima_items()
             + jyotish_items() + aacs_items() + paibor_items())
    constructs = {}
    for o in overlaps:
        for m in o["members"]:
            for it in m.get("items", [m.get("item")]):
                constructs.setdefault((m["exam"], it), []).append(o["construct"])
    for it in items:
        sourced = [x for x in (it["scoring"].get("subscale"), it["scoring"].get("scale")) if x]
        proposed = list(dict.fromkeys(it.pop("_proposed", []) + constructs.get((it["exam"], it["item"]), [])))
        it["construct_tags"] = {"sourced": sourced, "proposed": proposed}
    return {"generated_by": "python3 -m consistency build (modules/consistency/extract.py)",
            "exams": EXAMS, "instruments_without_items": INSTRUMENTS_WITHOUT_ITEMS,
            "aacs_article": aacs_article(), "items": items}


def write(path=ITEMS_PATH):
    data = build()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return data
