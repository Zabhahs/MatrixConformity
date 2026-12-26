"""PASQ (PAS Indirect Assessment Inventory) scoring: Primitive (70 items) and Basic (36 items).

The key is a data file. Resolution order:
  1. an explicit path (--key);
  2. modules/instruments/pasq_key.json (PASF's key, when mined), per part, if it is in the
     format below;
  3. modules/pas/data/pasq_key_provisional.json (inferred from wording, status "provisional").
Two formats are read: the scorer's own (data/pasq_key_provisional.json) and the instruments
format of modules/instruments/pasq_key.json (items as a list, dimensions "EI"/"RF"/"AU"/"HL",
Basic `options_read` per primitive-pole variant, count bands). See docs/modules/pas-scorer.md.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROVISIONAL_KEY = os.path.join(HERE, "data", "pasq_key_provisional.json")
INSTRUMENT_KEY = os.path.join(os.path.dirname(HERE), "instruments", "pasq_key.json")

DIMS = ("ei", "rf", "au")
POLES = {"ei": ("E", "I"), "rf": ("R", "F"), "au": ("A", "U"), "hl": ("H", "L")}


class PasqKeyError(ValueError):
    pass


_FILES = {}


def _load(path):
    """A key file, read once per change of the file. Nothing that load_key hands out is changed by its callers
    (score_primitive, score_basic and from_pasq only read it), so the parsed file is shared."""
    st = os.stat(path)
    stamp = (st.st_mtime_ns, st.st_size)
    got = _FILES.get(path)
    if got is None or got[0] != stamp:
        with open(path, encoding="utf-8") as f:
            got = _FILES[path] = (stamp, json.load(f))
    return got[1]


def from_instrument_format(raw):
    """Convert the modules/instruments/pasq_key.json layout to the scorer's own layout."""
    out = {"key_id": f"instruments/pasq_key.json {raw.get('date', '')}".strip(),
           "status": raw.get("status", "unspecified"), "status_note": raw.get("status_note")}
    prov = _load(PROVISIONAL_KEY)
    pr = raw.get("primitive")
    if isinstance(pr, dict) and isinstance(pr.get("items"), list):
        items, flags = {}, {}
        for it in pr["items"]:
            iid = str(it["item"])
            items[iid] = {"dimension": str(it["dimension"]).lower(),
                          "a": it["poles"]["a"], "b": it["poles"]["b"],
                          "confidence": it.get("confidence")}
            if it.get("flag"):
                flags[iid] = it["flag"]
        out["primitive"] = {"items_total": len(items), "items": items, "flags": flags,
                            # PASF's result page has no '+': the scorer's proposed threshold is used
                            "plus_at": prov["primitive"]["plus_at"],
                            "tie_symbol": prov["primitive"]["tie_symbol"]}
        rule = (pr.get("scoring_rule") or {}).get("EI_RF_AU") or {}
        if isinstance(rule.get("first_pole_share_cut"), (int, float)):
            # probed: first pole when share >= cut (no tie); PASF strength = 2n - 16 of 20
            out["primitive"]["first_pole_at"] = rule["first_pole_share_cut"]
    ba = raw.get("basic")
    if isinstance(ba, dict) and isinstance(ba.get("items"), list):
        items, flags = {}, {}
        for it in ba["items"]:
            pos = str(it["position"])
            comp = [o for o, r in it["options_read"].items() if r == "c"]
            e = items.setdefault(pos, {"dimension": str(it["dimension"]).lower(), "by_pole": {}})
            e["by_pole"][it["primitive_pole"]] = comp[0] if len(comp) == 1 else None
            if it.get("flag"):
                flags[f"{it['primitive_pole']}{pos}"] = it["flag"]
        bands = ba.get("scoring_rule", {}).get("bands")
        if isinstance(bands, dict):
            ordered = sorted(bands.items(), key=lambda kv: kv[1][0])
            bands = [[hi + 0.5, sym] for sym, (lo, hi) in ordered[:-1]] + [[None, ordered[-1][0]]]
        out["basic"] = {"items_total": len(items), "items_per_dimension": 12, "items": items,
                        "flags": flags, "bands": bands}
    return out


def _check_part(key, part):
    p = key.get(part)
    if not isinstance(p, dict) or not isinstance(p.get("items"), dict) or not p["items"]:
        return f"no {part}.items"
    for iid, it in p["items"].items():
        if not isinstance(it, dict):
            return f"{part}.items[{iid}] is not an object"
        d = it.get("dimension")
        if part == "primitive":
            if d not in POLES or {it.get("a"), it.get("b")} != set(POLES[d]):
                return f"primitive.items[{iid}] needs dimension in ei/rf/au/hl and a/b poles of it"
        else:
            opts = [it.get("compensated")] if "by_pole" not in it else list(it["by_pole"].values())
            if d not in DIMS or not opts or any(o not in ("a", "b") for o in opts):
                return f"basic.items[{iid}] needs dimension in ei/rf/au and a compensated option a|b"
    if part == "basic" and not isinstance(p.get("bands"), list):
        return "basic.bands missing"
    return None


def load_key(path=None, official=INSTRUMENT_KEY):
    """Return {'primitive': {...}, 'basic': {...}, 'meta': {...}} with per-part provenance."""
    prov = _load(PROVISIONAL_KEY)
    chosen = {"meta": {"parts": {}}}
    candidates = []
    if path:
        candidates.append(path)
    elif official and os.path.exists(official):
        candidates.append(official)
    loaded = None
    for c in candidates:
        try:
            raw = _load(c)
            if isinstance(raw.get("primitive", {}).get("items"), list) or \
                    isinstance(raw.get("basic", {}).get("items"), list):
                raw = from_instrument_format(raw)
            loaded = (c, raw)
        except (OSError, json.JSONDecodeError, KeyError, TypeError, AttributeError) as e:
            if path:
                raise PasqKeyError(f"cannot read key {c}: {e}")
            chosen["meta"]["fallback_reason"] = f"{os.path.basename(c)}: {e}"
    for part in ("primitive", "basic"):
        src, k = prov, PROVISIONAL_KEY
        if loaded:
            problem = _check_part(loaded[1], part)
            if problem is None:
                src, k = loaded[1], loaded[0]
            elif path:
                raise PasqKeyError(f"{path}: {problem}")
            else:
                chosen["meta"].setdefault("fallback_reason", {})
                if isinstance(chosen["meta"]["fallback_reason"], dict):
                    chosen["meta"]["fallback_reason"][part] = problem
        chosen[part] = src[part]
        chosen["meta"]["parts"][part] = {
            "file": os.path.relpath(k, os.path.dirname(os.path.dirname(HERE))).replace(os.sep, "/"),
            "key_id": src.get("key_id"),
            "status": src.get("status", "unspecified"),
            "confidence_base": src.get("confidence_base", prov["confidence_base"]),
        }
        chosen["meta"]["parts"][part]["provisional"] = src.get("status") not in ("source", "official")
        if src.get("status_note"):
            chosen["meta"]["parts"][part]["status_note"] = src["status_note"]
    return chosen


def parse_answers(answers):
    """'A,B,A' | 'ABA' | ['a','b',None] | {'1': 'a'} -> {'1': 'a', ...}; blanks dropped."""
    if answers is None:
        return {}
    if isinstance(answers, str):
        s = answers.replace(" ", "")
        seq = s.split(",") if "," in s else list(s)
        answers = seq
    if isinstance(answers, list):
        answers = {str(i + 1): v for i, v in enumerate(answers)}
    if not isinstance(answers, dict):
        raise ValueError("answers must be a string, list or object")
    out = {}
    for k, v in answers.items():
        if v is None or v == "":
            continue
        v = str(v).strip().lower()
        if v not in ("a", "b"):
            raise ValueError(f"item {k}: answer must be a or b, got {v!r}")
        out[str(k)] = v
    return out


def score_primitive(answers, key):
    k = key["primitive"]
    ans = parse_answers(answers)
    unknown = sorted(set(ans) - set(k["items"]), key=int)
    if unknown:
        raise ValueError(f"primitive: items not in the key: {', '.join(unknown)}")
    plus_at = k.get("plus_at", 0.75)
    ties = k.get("tie_symbol", {"ei": "X", "rf": "Y", "au": "Z"})
    counts = {d: {"answered": 0, "first_pole": 0, "total": 0} for d in POLES}
    for iid, it in k["items"].items():
        d = it["dimension"]
        counts[d]["total"] += 1
        if iid in ans:
            counts[d]["answered"] += 1
            if it[ans[iid]] == POLES[d][0]:
                counts[d]["first_pole"] += 1
    symbols = {}
    for d in DIMS:
        c = counts[d]
        if not c["answered"]:
            continue
        f = c["first_pole"] / c["answered"]
        c["share_first_pole"] = round(f, 4)
        cut = k.get("first_pole_at")
        if cut is not None:
            # PASF's measured rule: strength 2n - 16 on 20 items (n scaled when items are missing)
            c["pasf_strength"] = round(40 * f - 16, 4)
            symbols[d] = POLES[d][0] if f >= cut else POLES[d][1]
            if f >= plus_at or f <= 1 - plus_at:
                symbols[d] += "+"
        elif f == 0.5:
            symbols[d] = ties[d]
        elif f > 0.5:
            symbols[d] = POLES[d][0] + ("+" if f >= plus_at else "")
        else:
            symbols[d] = POLES[d][1] + ("+" if f <= 1 - plus_at else "")
    hl = counts["hl"]
    if hl["answered"]:
        hl["share_first_pole"] = round(hl["first_pole"] / hl["answered"], 4)
    flagged = sorted((i for i in ans if i in k.get("flags", {})), key=int)
    return {"symbols": symbols, "counts": counts, "answered": len(ans),
            "total": len(k["items"]), "flagged_items_answered": flagged}


def _band(s, bands):
    for bound, sym in bands:
        if bound is None or s < bound:
            return sym
    return bands[-1][1]


def score_basic(answers, key, primitive_poles):
    """primitive_poles: {'ei': 'E'|'I'|..., ...} chooses the stem version shown; a dimension with
    no pole (or an X/Y/Z tie) has no Basic reading."""
    k = key["basic"]
    ans = parse_answers(answers)
    unknown = sorted(set(ans) - set(k["items"]), key=int)
    if unknown:
        raise ValueError(f"basic: items not in the key: {', '.join(unknown)}")
    per = k.get("items_per_dimension", 12)
    counts = {d: {"answered": 0, "compensated": 0, "total": 0} for d in DIMS}
    poles = {d: (p or "").rstrip("+") for d, p in (primitive_poles or {}).items()}

    def comp_option(it):
        if "by_pole" in it:
            return it["by_pole"].get(poles.get(it["dimension"]))
        return it["compensated"]

    for iid, it in k["items"].items():
        d = it["dimension"]
        counts[d]["total"] += 1
        if iid in ans:
            counts[d]["answered"] += 1
            if ans[iid] == comp_option(it):
                counts[d]["compensated"] += 1
    symbols, skipped = {}, {}
    for d in DIMS:
        pole = poles.get(d) or None
        c = counts[d]
        if pole not in POLES[d]:
            if c["answered"]:
                skipped[d] = "no primitive pole for this dimension (the Basic stems depend on it)"
            continue
        if not c["answered"]:
            continue
        s = per * c["compensated"] / c["answered"]
        c["scaled"] = round(s, 4)
        symbols[d] = _band(s, k["bands"])
    flagged = [f"{poles.get(k['items'][iid]['dimension'], '')}{iid}" for iid in sorted(ans, key=int)]
    flagged = [f for f in flagged if f in k.get("flags", {})]
    return {"symbols": symbols, "counts": counts, "answered": len(ans),
            "total": len(k["items"]), "skipped": skipped, "flagged_items_answered": flagged}
