"""The Provenance view: Malkhut's only direct view of a vessel (resolution section 2.3).

It exposes ruling.provenance_fields of modules/structure/tree.json (namespace, station, route,
observed_at, confidence, retake_count, rater, source, instrument, instrument_version,
items_answered, items_total) and nothing else: no value, no scale field. Values come only from
the gather. Status: proposed.
"""


class ProvenanceError(AttributeError):
    """An output asked the provenance view for something that is not provenance."""


class Provenance:
    __slots__ = ("_g",)

    def __init__(self, gather):
        object.__setattr__(self, "_g", gather)

    def namespaces(self):
        return sorted(self._g.provenance_data)

    def of(self, namespace, key=None):
        """Provenance of a vessel: its main observation's provenance fields, plus station and route.
        With key: the key's own observation when it was observed separately (an observer rating)."""
        d = self._g.provenance_data.get(namespace)
        if d is None:
            return {}
        out = dict(d["observation"])
        if key is not None and key in d.get("key_meta", {}):
            out = dict(d["key_meta"][key])
        out["namespace"] = namespace
        g = self._g.keys.get(key) if key else next((v for k, v in sorted(self._g.keys.items())
                                                     if v.namespace == namespace), None)
        if g is not None:
            out["station"], out["route"] = g.station, list(g.route) if g.route is not None else None
        return out

    def observed_apart(self, namespace):
        """Keys of a vessel observed on their own (an observer rating), each with its own provenance."""
        d = self._g.provenance_data.get(namespace)
        return sorted(d.get("key_meta", {})) if d else []

    def history(self, namespace):
        """Provenance of the earlier takes of a vessel, oldest first (motion's observation timestamps)."""
        d = self._g.provenance_data.get(namespace)
        return [dict(h) for h in d["history"]] if d else []

    def __getattr__(self, name):
        raise ProvenanceError("the provenance view exposes no %r; values come only from the gather" % name)

    def __setattr__(self, name, value):
        raise ProvenanceError("the provenance view is read-only")

    def __getitem__(self, name):
        raise ProvenanceError("the provenance view exposes no %r; values come only from the gather" % name)
