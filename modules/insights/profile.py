"""Profile snapshot loading: values, per-key observation metadata, history, Jyotish timing windows.

Accepted inputs:

- a snapshot in the visualizer's format (modules/visualizer/schema/profile.schema.json):
  {"as_of", "modules": {<module>: {"observation", "values", "key_meta", "history", "extra"}}};
- a flat object of profile keys ({"qcae.affective": 33, ...}), optionally under "values".

Chat intake has no profile namespace (docs/index/dimensions.md section 6, item 6). Its export
manifest (docs/modules/intake.md section 3.5) is read with load_intake_manifest() into the
`intake.*` keys this module names: intake.messages, intake.coverage, intake.chunks_total,
intake.actors, intake.span_days, intake.first_day, intake.last_day.
"""
import json
from datetime import date, datetime

SADE_SATI = ("rising (12th)", "peak (1st)", "setting (2nd)")
DHAIYA = ("dhaiya (4th)", "dhaiya (8th)")
LORD_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7, "Rahu": 18,
              "Jupiter": 16, "Saturn": 19, "Mercury": 17}  # docs/modules/jyotish.md, Vimshottari Dasha
LORD_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]


def to_date(s):
    if s is None:
        return None
    if isinstance(s, date) and not isinstance(s, datetime):
        return s
    if isinstance(s, datetime):
        return s.date()
    return date.fromisoformat(str(s)[:10])


def module_of(key):
    return key.split(".", 1)[0]


class Snapshot:
    def __init__(self, data, asof=None):
        self.raw = data
        self.values, self.obs, self.key_meta, self.history, self.extra = {}, {}, {}, {}, {}
        self.notes = []
        if "modules" in data:
            for mod, block in data["modules"].items():
                if not isinstance(block, dict):
                    continue
                vals = block.get("values")
                if vals is None:  # open modules (journal, consistency) may carry keys directly
                    vals = {k: v for k, v in block.items() if "." in k}
                self.values.update(vals)
                if isinstance(block.get("observation"), dict):
                    self.obs[mod] = block["observation"]
                self.key_meta.update(block.get("key_meta") or {})
                self.history[mod] = block.get("history") or []
                self.extra[mod] = block.get("extra") or {}
        else:
            flat = data.get("values", data)
            self.values.update({k: v for k, v in flat.items() if "." in k})
        self.snapshot_as_of = to_date(data.get("as_of")) if data.get("as_of") else None
        self.asof = to_date(asof) if asof else (self.snapshot_as_of or date.today())
        self.subject = data.get("subject_id")
        self.snapshot_id = data.get("snapshot_id")
        self._recompute_jyotish()

    # ---- values and metadata -------------------------------------------------------------
    def has(self, key):
        if key.endswith(".*"):
            p = key[:-1]
            return any(k.startswith(p) and v is not None for k, v in self.values.items())
        return self.values.get(key) is not None

    def matching(self, key):
        if key.endswith(".*"):
            p = key[:-1]
            return sorted(k for k, v in self.values.items() if k.startswith(p) and v is not None)
        return [key] if self.has(key) else []

    def meta(self, key):
        """Observation metadata that applies to one key: key_meta first, then the module's observation."""
        if key in self.key_meta:
            return self.key_meta[key]
        return self.obs.get(module_of(key), {})

    def module_meta(self, module):
        return self.obs.get(module, {})

    def previous(self, key):
        """The key's value in the latest earlier take, or None."""
        for take in reversed(self.history.get(module_of(key), [])):
            v = (take.get("values") or {}).get(key)
            if v is not None:
                return v
        return None

    def add_values(self, vals, module=None, observation=None):
        self.values.update(vals)
        if module and observation:
            self.obs[module] = observation

    # ---- Jyotish timing ------------------------------------------------------------------
    def _jx(self):
        return self.extra.get("jyotish") or {}

    @staticmethod
    def _containing(rows, d):
        for i, r in enumerate(rows or []):
            s, e = to_date(r.get("start")), to_date(r.get("end"))
            if s and s <= d and (e is None or d < e):
                return i, r
        return None, None

    def window(self, kind):
        """Timing window holding the as-of date: dict(kind, label, start, end, days_left, next, next_start) or None."""
        d, x = self.asof, self._jx()
        cur = x.get("current") or {}
        if kind in ("mahadasha", "antardasha", "pratyantardasha"):
            rows = {"mahadasha": x.get("mahadashas"), "antardasha": x.get("antardashas_in_current_md"),
                    "pratyantardasha": x.get("pratyantardashas_in_current_ad")}[kind]
            i, r = self._containing(rows, d)
            if r:
                nxt = rows[i + 1] if i + 1 < len(rows) else None
                if nxt is None:  # next sub-period follows the fixed order
                    k = LORD_ORDER.index(r["lord"]) if r.get("lord") in LORD_ORDER else None
                    nxt = {"lord": LORD_ORDER[(k + 1) % 9], "start": r.get("end")} if k is not None else None
                return self._win(kind, r.get("lord"), r.get("start"), r.get("end"), nxt and nxt.get("lord"),
                                 nxt and nxt.get("start"))
            if kind == "pratyantardasha" and cur.get("pratyantardasha_window"):
                s, e = cur["pratyantardasha_window"]
                if to_date(s) <= d < to_date(e):
                    lord = self.values.get("jyotish.pratyantardasha")
                    k = LORD_ORDER.index(lord) if lord in LORD_ORDER else None
                    return self._win(kind, lord, s, e, LORD_ORDER[(k + 1) % 9] if k is not None else None, e)
            return None
        if kind in ("sade_sati_phase", "dhaiya"):
            want = SADE_SATI if kind == "sade_sati_phase" else DHAIYA
            segs = x.get("saturn_transits")
            if segs:
                i, r = self._containing(segs, d)
                if r and r.get("phase") in want:
                    nxt = next((s for s in segs[i + 1:]), None)
                    return self._win(kind, r["phase"], r["start"], r["end"], nxt and nxt.get("phase"),
                                     nxt and nxt.get("start"))
                return None
            if kind == "sade_sati_phase":  # phases not listed: fall back to the cycle holding the date
                w = self.window("sade_sati_cycle")
                if w:
                    w = dict(w, kind="sade_sati_phase", label=self.values.get("jyotish.sade_sati_phase"),
                             note="cycle dates; phase dates need saturn_transits")
                return w
            return None
        if kind == "sade_sati_cycle":
            i, r = self._containing(x.get("sade_sati_cycles"), d)
            if r:
                return self._win(kind, "Sade Sati", r["start"], r["end"], None, None)
            return None
        if kind == "next_sade_sati":
            for r in x.get("sade_sati_cycles") or []:
                if to_date(r["start"]) > d:
                    return self._win(kind, "Sade Sati", r["start"], r.get("end"), None, None)
            return None
        raise ValueError("unknown timing window %r" % kind)

    def _win(self, kind, label, start, end, nxt, nxt_start):
        e = to_date(end)
        s = to_date(start)
        return {"kind": kind, "label": label, "start": str(s) if s else None, "end": str(e) if e else None,
                "days_left": (e - self.asof).days if e else None,
                "days_to_start": (s - self.asof).days if s else None,
                "years_left": round((e - self.asof).days / 365.25, 1) if e else None,
                "next": nxt, "next_start": str(to_date(nxt_start)) if nxt_start else None}

    def _recompute_jyotish(self):
        """When --asof differs from the snapshot date, read the running periods for --asof from the
        engine's lists (extra) where they cover it."""
        if not self.snapshot_as_of or self.asof == self.snapshot_as_of or not self._jx():
            return
        for kind in ("mahadasha", "antardasha", "pratyantardasha"):
            w = self.window(kind)
            key = "jyotish." + kind
            if w and w["label"] and self.values.get(key) != w["label"]:
                self.values[key] = w["label"]
                self.notes.append("%s read for %s from the engine's period list: %s" % (key, self.asof, w["label"]))
        segs = self._jx().get("saturn_transits")
        if segs:
            i, r = self._containing(segs, self.asof)
            ph = r.get("phase") if r else "none"
            self.values["jyotish.sade_sati_phase"] = ph if ph in SADE_SATI else "none"
            self.values["jyotish.dhaiya"] = ph if ph in DHAIYA else "none"
            self.notes.append("Saturn status read for %s from saturn_transits: %s" % (self.asof, ph))
        elif (self.values.get("jyotish.sade_sati_phase") not in (None, "none")
              and self._jx().get("sade_sati_cycles") and not self.window("sade_sati_cycle")):
            self.values["jyotish.sade_sati_phase"] = "none"
            self.notes.append("jyotish.sade_sati_phase set to none for %s: no Sade Sati cycle holds that date" % self.asof)


def load(path, asof=None):
    with open(path, encoding="utf-8") as f:
        return Snapshot(json.load(f), asof)


def load_intake_manifest(path):
    """Chat intake export manifest -> intake.* keys (volume and span; no content analysis exists)."""
    with open(path, encoding="utf-8") as f:
        m = json.load(f)
    chunks = m.get("chunks") or []
    days = sorted(d for c in chunks for d in (c.get("first_day"), c.get("last_day")) if d)
    vals = {"intake.messages": m.get("messages"), "intake.coverage": m.get("coverage"),
            "intake.chunks_total": m.get("chunks_total"), "intake.actors": m.get("actors")}
    if days:
        vals["intake.first_day"], vals["intake.last_day"] = days[0], days[-1]
        vals["intake.span_days"] = (date.fromisoformat(days[-1]) - date.fromisoformat(days[0])).days + 1
    obs = {"instrument": "chat intake manifest", "source": "computed", "rater": "computed",
           "confidence": None, "retake_count": 0}
    return {k: v for k, v in vals.items() if v is not None}, obs
