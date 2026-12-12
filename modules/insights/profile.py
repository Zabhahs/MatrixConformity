"""Profile snapshot loading: the gathered snapshot (modules/descent), the provenance view and the
Jyotish timing windows.

Every value the engine reads comes through the Yesod gather (descent.descend(); docs/audit/
architecture-council/resolution.md section 2 and 3.2), run with the letters and Da'at as the scene runs it
(outputs_gather). Accepted inputs:

- a snapshot in the profile format (modules/visualizer/schema/profile.schema.json), as the
  Universal Profile store exports it ({"as_of", "modules": {<module>: {"observation", "values",
  "key_meta", "history", "extra"}}}); it is passed through descend();
- a flat object of profile keys ({"qcae.affective": 33, ...}), optionally under "values";
- a gathered file (python3 -m descent gather), read as is (load_gathered()).

Observation metadata (confidence, observed_at, retake_count, items_answered / items_total, rater,
source) comes from the provenance view; scale fields (aggregation, form, polarity_range,
type_range, value_range, ...) from the gather's `measure`. The Jyotish engine's lists are keys
(`jyotish.periods.*`, `jyotish.saturn.*`). Chat intake keys (`intake.*`) are an `intake` observation the Hod analyser
writes; they descend like any other vessel.
"""
from datetime import date, datetime

from descent import load_gathered as _load_gathered
from descent.asof import containing as _containing_rows


def outputs_gather(data, asof=None):
    """The gather every output reads: letters -> Da'at -> descend() (visualizer.resolver.resolve.gather),
    so key fidelity is Da'at's clarity.<module> and the gates and letters are the scene's
    (docs/audit/data-chain/review.md 10)."""
    from visualizer.resolver.resolve import gather
    return gather(data, as_of=asof)

LORD_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7, "Rahu": 18,
              "Jupiter": 16, "Saturn": 19, "Mercury": 17}  # docs/modules/jyotish.md, Vimshottari Dasha
LORD_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
SADE_SATI = ("rising (12th)", "peak (1st)", "setting (2nd)")
DHAIYA = ("dhaiya (4th)", "dhaiya (8th)")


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
    """The engine's view of one gathered snapshot."""

    def __init__(self, data=None, asof=None, gather=None):
        g = gather if gather is not None else outputs_gather(data, asof)
        self.gather = g
        prov = g.provenance()
        self.values = g.values()
        self.measure = g.measure
        self.obs, self.key_meta = {}, {}
        for ns in prov.namespaces():
            m = {k: v for k, v in (g.measure.get(ns) or {}).items() if k != "keys"}
            self.obs[ns] = dict(m, **prov.of(ns))
            for k in prov.observed_apart(ns):
                km = ((g.measure.get(ns) or {}).get("keys") or {}).get(k) or {}
                self.key_meta[k] = dict(m, **km, **prov.of(ns, k))
        for ns, m in g.measure.items():  # a vessel with scale fields but no observation
            if ns not in self.obs:
                self.obs[ns] = {k: v for k, v in m.items() if k != "keys"}
        self.history = {ns: [{"values": h} for h in takes] for ns, takes in g.history.items()}
        self.notes = list(g.notes)
        self.snapshot_as_of = g.snapshot_as_of
        self.asof = g.as_of
        self.subject = g.subject_id
        self.snapshot_id = g.snapshot_id

    @classmethod
    def from_gather(cls, g):
        return cls(gather=g)

    def route(self, key):
        r = self.gather.route(key)
        return list(r) if r is not None else None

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

    # ---- Jyotish timing ------------------------------------------------------------------
    def _x(self, name):
        """An engine list by the engine's field name, read from its key (jyotish.periods.*, jyotish.saturn.*,
        jyotish.pratyantardasha_window)."""
        from descent.asof import LIST_KEYS
        if name == "current.pratyantardasha_window":
            return self.values.get("jyotish.pratyantardasha_window")
        return self.values.get(LIST_KEYS[name])

    @staticmethod
    def _containing(rows, d):
        return _containing_rows(rows, d)

    def window(self, kind):
        """Timing window holding the as-of date: dict(kind, label, start, end, days_left, next, next_start) or None."""
        d, x = self.asof, self._x
        if kind in ("mahadasha", "antardasha", "pratyantardasha"):
            # The running period is the gathered value (re-dated once, in the gather: descent/asof.py); its
            # dates come from the same lists the gather read (period_lists), not from a second re-dating.
            from descent.asof import period_lists
            rows = period_lists({"mahadashas": x("mahadashas"), "antardashas_in_current_md": x("antardashas_in_current_md"),
                                 "pratyantardashas_in_current_ad": x("pratyantardashas_in_current_ad")}, d)[kind]
            i, r = self._containing(rows, d)
            lord = self.values.get("jyotish." + kind)
            if r and (lord is None or r.get("lord") == lord):
                nxt = rows[i + 1] if i + 1 < len(rows) else None
                if nxt is None:  # next sub-period follows the fixed order
                    k = LORD_ORDER.index(r["lord"]) if r.get("lord") in LORD_ORDER else None
                    nxt = {"lord": LORD_ORDER[(k + 1) % 9], "start": r.get("end")} if k is not None else None
                return self._win(kind, lord or r.get("lord"), r.get("start"), r.get("end"), nxt and nxt.get("lord"),
                                 nxt and nxt.get("start"))
            if kind == "pratyantardasha" and x("current.pratyantardasha_window"):
                s, e = x("current.pratyantardasha_window")
                if to_date(s) <= d < to_date(e):
                    lord = self.values.get("jyotish.pratyantardasha")
                    k = LORD_ORDER.index(lord) if lord in LORD_ORDER else None
                    return self._win(kind, lord, s, e, LORD_ORDER[(k + 1) % 9] if k is not None else None, e)
            return None
        if kind in ("sade_sati_phase", "dhaiya"):
            want = SADE_SATI if kind == "sade_sati_phase" else DHAIYA
            segs = x("saturn_transits")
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
            i, r = self._containing(x("sade_sati_cycles"), d)
            if r:
                return self._win(kind, "Sade Sati", r["start"], r["end"], None, None)
            return None
        if kind == "next_sade_sati":
            for r in x("sade_sati_cycles") or []:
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


def load(path, asof=None):
    """A profile snapshot (passed through descend()) or a gathered file (read as is)."""
    import json
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("gather") == "descent":
        return Snapshot(gather=_load_gathered(path)) if asof is None or str(asof) == data.get("as_of") else \
            _regather_refused(path, asof)
    return Snapshot(data, asof)


def load_gathered(path):
    return Snapshot(gather=_load_gathered(path))


def _regather_refused(path, asof):
    raise ValueError("%s is a gathered file; it holds one as-of date. Gather the snapshot again for %s" % (path, asof))
