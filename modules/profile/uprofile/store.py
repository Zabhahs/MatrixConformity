"""The store's interface to the rest of the system.

This is the contract the architecture council binds the descent to
(docs/audit/architecture-council/resolution.md 2.2): `append`, `snapshot`, `observation`. The
Tiferet relay and the Yesod gather (proposed package modules/descent/) run as pure functions over
`snapshot()`; nothing in this package routes, gates or merges. `routes()` and `provenance()`
give that layer each namespace's station and route and an observation's provenance fields.

    from uprofile.store import Store
    s = Store("profile.sqlite")
    s.append("A", "qcae", {"observation": {...}, "values": {...}})
    snap = s.snapshot("A", "2026-12-10")          # profile.schema.json document
"""
import contextlib
import json

from . import db, export, ingest
from .adapter import begin_write
from .registry import Registry

PROVENANCE_FIELDS = ("observed_at", "confidence", "retake_count", "rater", "source", "instrument",
                     "instrument_version", "items_answered", "items_total")


class Store:
    def __init__(self, path, sync=True):
        """sync=False only connects: for a caller that has already opened this store once in this process
        (migrations applied, axis registry synced, views refreshed), which axes.json cannot outdate."""
        self.conn = db.open_store(path) if sync else db.connect(path)
        self.reg = Registry(self.conn)
        self._tx = False

    def close(self):
        self.conn.close()

    @contextlib.contextmanager
    def transaction(self):
        """Every append and ingest inside the block is stored together or not at all (one pipeline
        stage: a scorer's takes, or a set of key observations)."""
        if self._tx:
            yield self
            return
        self._tx = True
        try:
            begin_write(self.conn)
            yield self
        except BaseException:
            self.conn.rollback()
            self.reg = Registry(self.conn)  # drop axes registered in the rolled-back transaction
            raise
        finally:
            self._tx = False
        self.conn.commit()

    def append(self, subject_id, namespace, observation):
        """Store one observation document ({"observation", "values", ...}) for namespace.
        Returns the stored observation ids (history takes and key observations included)."""
        ing = ingest.ingest(self.conn, self.reg, observation, "observation", subject_id, module=namespace,
                            origin="Store.append", commit=not self._tx)
        return [self._uid(i) for i in ing.observation_ids]

    def append_keys(self, subject_id, namespace, items, origin="Store.append_keys"):
        """Store [(key, value, observation meta)] as key observations only, in one transaction."""
        with self.transaction():
            ing = ingest.Ingestor(self.conn, self.reg, origin)
            for k, v, meta in items:
                ing.store(subject_id, namespace, meta, {k: v}, role="key")
            return [self._uid(i) for i in ing.observation_ids]

    def append_record(self, subject_id, namespace, doc, role="record", origin="Store.append_record"):
        """Store one observation that is not a take ({"observation", "values", "extra", "answers"}): role
        'record' (Da'at's session records, modules/consistency/readings.py), which the snapshot does not show; or
        role 'responses' (an answer set: answers given where the sphere has no take, an observer's answers), which
        the snapshot shows as the module's `answer_sets`. Neither ever becomes the module's current take.
        answers: {instrument: {item: answer}}, stored as response rows. Returns its observation id."""
        with self.transaction():
            ing = ingest.Ingestor(self.conn, self.reg, origin)
            ing.store(subject_id, namespace, doc.get("observation") or {}, doc.get("values") or {}, role=role,
                      extra=doc.get("extra"), answers=doc.get("answers"))
            return self._uid(ing.observation_ids[-1])

    def records(self, subject_id, namespace, role="record", as_of=None):
        """The observations of one role of a namespace, oldest first: [{"observation", "values", "extra"}]
        (export.records)."""
        return export.records(self.conn, subject_id, namespace, role, as_of, self.reg)

    def ingest(self, doc, kind="auto", subject_id=None, **opts):
        return ingest.ingest(self.conn, self.reg, doc, kind, subject_id, commit=not self._tx, **opts)

    def snapshot(self, subject_id, as_of=None, strict=True):
        snap, _report, _ids = export.build(self.conn, subject_id, as_of, strict=strict, reg=self.reg)
        return snap

    def observation(self, observation_id, subject_id=None):
        """One stored observation: its metadata, values, station and route."""
        sql = ("SELECT o.*, s.uid AS subject_uid, i.name AS instrument, i.version AS instrument_version FROM observation o "
               "JOIN subject s ON s.id = o.subject_id LEFT JOIN instrument i ON i.id = o.instrument_id WHERE o.uid = ?")
        args = [observation_id]
        if subject_id:
            sql += " AND s.uid = ?"
            args.append(subject_id)
        rows = self.conn.execute(sql, args).fetchall()
        if len(rows) != 1:
            raise KeyError("%d observations with id %s" % (len(rows), observation_id))
        r = rows[0]
        vals = {}
        for v in self.conn.execute("SELECT axis_id, num, txt, jsn FROM value WHERE observation_id = ? ORDER BY axis_id",
                                   (r["id"],)):
            a = self.reg.by_id[v["axis_id"]]
            vals[a.key] = a.decode(v["num"], v["txt"], v["jsn"])
        out = {"observation_id": r["uid"], "subject_id": r["subject_uid"], "namespace": r["module"], "role": r["role"]}
        out.update(self.routes()[r["module"]])
        out.update({f: r[f] for f in PROVENANCE_FIELDS})
        out["meta"] = json.loads(r["meta"]) if r["meta"] else {}
        out["values"] = vals
        return out

    def provenance(self, observation_id, subject_id=None):
        """Namespace, station, route and the provenance fields of tree.json ruling.provenance_fields."""
        o = self.observation(observation_id, subject_id)
        return {k: o[k] for k in ("namespace", "station", "route") + PROVENANCE_FIELDS}

    def routes(self):
        """namespace -> {"station", "route"} as synced from tree.json's ruling (axes.json as fallback)."""
        return {m: {"station": info["station"], "route": info["route"]} for m, info in self.reg.modules.items()}

    def key_station(self, key):
        a = self.reg.get(key, register=False)
        return a.station if a else None

    def _uid(self, oid):
        return self.conn.execute("SELECT uid FROM observation WHERE id = ?", (oid,)).fetchone()[0]
