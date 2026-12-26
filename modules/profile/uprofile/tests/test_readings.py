"""The readings table (migration 3, uprofile/readings.py; docs/modules/profile.md, "Queries across profiles"): a rebuildable
copy of the readings the app works out when it opens a profile, so plain SQL can answer questions across many profiles.

What these tests hold it to: v_now equals what the opened view and the query command give, for every subject and every
reading held 'passage' (and every stored key besides); a rebuild twice, and a drop and a rebuild, give identical rows; a refresh
touches one subject; a failed refresh marks the subject stale and a rebuild picks it up; the tree and the registry as
reference tables equal tree.json and the registry; the bundle leaves the tables out and import makes them again; and the
two old stores (one written before this step, one by the old build) open, migrate and read as before. Under
UPROFILE_TEST_PG_ALL=1 every case runs on PostgreSQL."""
import hashlib
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from uprofile import adapter, bundle, db, export, query, readings
from uprofile import registry as registry_mod
from uprofile.store import Store

from . import equality
from .helpers import FIX, MODULES, PG, PG_ALL, StoreCase, fixture, load, pg_url

if MODULES not in sys.path:
    sys.path.insert(0, MODULES)

AS_OF = "2026-12-10"
PEOPLE = 36


def _passage():
    from descent import passage
    return passage


def qcae_essence(oid, at, shift=0):
    """A QCAE take as the pipeline stores it: its answers and the values its function does not work out."""
    from qcae import scoring
    doc = load(os.path.join(MODULES, "qcae", "tests", "fixtures", "responses_example.json"))
    doc["qcae"] = {k: (v if k.startswith("_") else max(1, min(4, v - shift))) for k, v in doc["qcae"].items()}
    e = scoring.score(doc, observed_at=at, source="in_app")
    e["observation"]["observation_id"] = oid
    e["observation"].pop("retake_count", None)
    e["values"] = _passage().stored_part("qcae", e)
    return e


def aacs_essence(oid, at, plus=0):
    from aacs import scoring
    doc = load(os.path.join(MODULES, "aacs", "tests", "fixtures", "responses_example.json"))
    doc["aacs"] = {k: (v if k.startswith("_") else max(1, min(6, v + plus))) for k, v in doc["aacs"].items()}
    e = scoring.score(doc, observed_at=at, source="in_app", observation_id=oid)
    e["values"] = _passage().stored_part("aacs", e)
    return e


def anima_essence(at="2026-12-06T10:00:00Z"):
    """An Anima / Animus take as the pipeline stores it since X21: its answers (the four routing answers among them), no
    value of the 34 readings and none of the four routing keys."""
    from anima_animus.scorer import score
    doc = load(os.path.join(MODULES, "anima_animus", "tests", "fixtures", "straight_man.json"))
    doc["observers"] = []
    e = score(doc)
    e["observation"]["observed_at"] = at
    e["values"] = _passage().stored_part("anima_animus", e)
    return e


class Population(StoreCase):
    """A generated population of PEOPLE subjects: QCAE (some twice), AACS, a Jyotish and a Babylonian chart, and an About-you
    answer, each stored as the pipeline stores it (the essence: answers and what a function does not work out)."""

    def populate(self, n=PEOPLE):
        genders = ("woman", "man", "non-binary")
        for i in range(n):
            s = "P%02d" % i
            self.ingest(qcae_essence("q-%s-1" % s, "2026-12-01T10:00:00Z", i % 3), "observation", s, module="qcae")
            if i % 3 == 0:  # a retake
                self.ingest(qcae_essence("q-%s-2" % s, "2026-12-03T10:00:00Z", (i + 1) % 3), "observation", s, module="qcae")
            if i % 4 != 3:
                self.ingest(aacs_essence("a-%s" % s, "2026-12-04T10:00:00Z", i % 3), "observation", s, module="aacs")
            if i % 2 == 0:
                self.ingest(fixture("jyotish_engine_synthetic.json"), "jyotish", s, observed_at="2026-12-05T10:00:00Z")
            if i % 5 == 0:
                self.ingest(fixture("babylonian_engine_synthetic.json"), "babylonian", s, observed_at="2026-12-05T10:00:00Z")
            self.ingest({"observation": {"observation_id": "about-%s" % s, "observed_at": "2026-12-01T09:00:00Z", "rater": "self",
                                         "source": "in_app", "instrument": "about you"},
                         "values": {"subject.gender_identity": genders[i % 3]}}, "observation", s, module="subject")
        self.conn.commit()
        return ["P%02d" % i for i in range(n)]

    def setUp(self):
        super().setUp()
        self.subjects = self.populate()

    def cli(self, *args, **kw):
        self.conn.commit()      # a command in another process needs the locks a read here holds (PostgreSQL: DROP VIEW)
        return super().cli(*args, **kw)

    def table_rows(self):
        return equality.table_rows(self.conn)

    def v_now(self):
        cells, twice = equality.v_now_cells(self.conn)
        self.assertEqual(twice, [])
        return cells

    def opened_now(self, subjects=None, as_of=AS_OF):
        return equality.opened_cells(self.conn, subjects or self.subjects, as_of)


class Equality(Population):
    def test_v_now_equals_the_opened_view_and_the_query_command(self):
        res = readings.rebuild(self.conn, as_of=AS_OF)
        self.assertEqual(res["failed"], {})
        self.assertEqual(res["subjects"], PEOPLE)
        self.assertEqual(equality.problems(self.conn, self.subjects, AS_OF, equality.population_keys(self.conn) + ["qcae.cognitive"]), {})
        got = self.v_now()
        held = registry_mod.held()
        shown = {k[1] for k in got if held.get(k[1]) == "passage"}
        self.assertGreater(len(shown), 20)       # the readings of QCAE, AACS, Jyotish and Babylonian, worked out
        self.assertTrue(all(v[3] == {"passage": "worked out", "pooled": "pooled"}.get(held.get(k[1]), "stored") for k, v in got.items()))

    def test_the_pooled_polar_positions_are_cells_of_v_now_held_pooled_and_stored_nowhere(self):
        """T1, group 8: a position made of shares has no take, so it has a row of w_pooled and a `pooled` cell of v_now with no
        observation; no value, w_value or v_reading row holds it; dropping the table and making it again gives the same rows."""
        readings.rebuild(self.conn, as_of=AS_OF)
        rows = self.conn.execute("SELECT subject, axis, observation, observed_at, module, station FROM v_now WHERE held = 'pooled'").fetchall()
        self.assertGreater(len(rows), 3)
        self.assertEqual({(r[2], r[3], r[4], r[5]) for r in rows}, {(None, None, "polar", "yesod")})
        self.assertEqual(len(rows), self.count("SELECT count(*) FROM w_pooled"))
        for t in ("value", "w_value"):
            self.assertEqual(self.count("SELECT count(*) FROM %s v JOIN axis a ON a.id = v.axis_id WHERE a.key LIKE 'polar.%%'" % t), 0)
        before = equality.table_rows(self.conn)
        readings.drop(self.conn)
        readings.rebuild(self.conn, as_of=AS_OF)
        self.assertEqual(equality.table_rows(self.conn), before)

    def test_a_filtered_opened_view_holds_no_pooled_positions(self):
        """One sphere's shares cannot make a position: the other asking spheres would be named missing, wrongly."""
        docs, _ = query.opened(self.conn, self.subjects[:1], AS_OF, ["qcae"])
        self.assertNotIn("pooled", docs[self.subjects[0]])

    def test_the_four_anima_animus_routing_answers_are_worked_out_readings_in_v_now(self):
        """X21: a new take stores no value for the four routing answers; they are readings made from its answer rows, so v_now
        holds them as worked out, equal to the opened view; a take stored before X21 with the values reads the same."""
        keys = ["anima_animus.input." + k for k in ("sex_now", "orientation", "presentation", "partner_presentation")]
        self.assertEqual({registry_mod.held()[k] for k in keys}, {"passage"})
        self.ingest(anima_essence(), "observation", "P00", module="anima_animus")
        self.conn.commit()
        self.assertEqual(self.count("SELECT count(*) FROM value v JOIN axis a ON a.id = v.axis_id WHERE a.key IN (%s)"
                                    % ", ".join("'%s'" % k for k in keys)), 0)        # nothing stored for them
        readings.rebuild(self.conn, as_of=AS_OF)
        got = {r[0]: (r[1], r[2]) for r in self.conn.execute(
            "SELECT axis, held, txt FROM v_now WHERE subject = 'P00' AND axis IN (%s)" % ", ".join("'%s'" % k for k in keys))}
        self.assertEqual(sorted(got), sorted(keys))
        self.assertEqual({v[0] for v in got.values()}, {"worked out"})
        want = self.opened_now(["P00"])
        self.assertEqual({k: (want[("P00", k)][1], ) for k in keys}, {k: (got[k][1], ) for k in keys})
        self.assertEqual(equality.problems(self.conn, self.subjects, AS_OF), {})

    def test_history_rows_are_kept_with_is_current_zero(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        row = self.conn.execute("SELECT count(*), sum(is_current) FROM v_reading WHERE subject = 'P00' AND axis = 'qcae.cognitive'").fetchone()
        self.assertEqual(tuple(row), (2, 1))           # two takes, one of them current
        self.assertEqual(self.count("SELECT count(*) FROM v_now WHERE subject = 'P00' AND axis = 'qcae.cognitive'"), 1)

    def test_v_now_joins_on_the_recorded_choice_and_restates_no_rule(self):
        """The stored half of v_now is the cells the rebuild recorded from the opened document (w_stored): the SQL holds no
        rule of its own for which stored value is current (no drops_removed, no test of key observations)."""
        with open(os.path.join(db.MIGRATIONS, "0003_readings.sql"), encoding="utf-8") as f:
            text = f.read()
        view = text[text.index("CREATE VIEW v_now"):]
        self.assertIn("w_stored", view)
        for word in ("drops_removed", "EXISTS", "role", "w_take", "is_current = 1 AND"):
            self.assertNotIn(word, view)
        readings.rebuild(self.conn, as_of=AS_OF)
        n = self.count("SELECT count(*) FROM v_now WHERE held = 'stored'")
        self.assertEqual(n, self.count("SELECT count(*) FROM w_stored"))
        self.assertGreater(n, 0)
        # what v_now shows follows the record, not a rule: take one recorded cell out and that cell leaves v_now
        row = self.conn.execute("SELECT c.observation_id, c.axis_id FROM w_stored c ORDER BY 1, 2").fetchone()
        self.conn.execute("DELETE FROM w_stored WHERE observation_id = ? AND axis_id = ?", tuple(row))
        self.conn.commit()
        self.assertEqual(self.count("SELECT count(*) FROM v_now WHERE held = 'stored'"), n - 1)
        # a refresh puts it back, and v_now is again the opened view
        readings.rebuild(self.conn, as_of=AS_OF)
        self.assertEqual(self.count("SELECT count(*) FROM v_now WHERE held = 'stored'"), n)

    def test_v_now_is_as_fresh_as_the_last_refresh_and_the_value_table_is_live(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        before = self.v_now()
        gender = "SELECT %s FROM %s WHERE subject = 'P00' AND axis = 'subject.gender_identity'"
        self.assertEqual(self.conn.execute(gender % ("txt", "v_now")).fetchone()[0], "woman")
        self.ingest({"observation": {"observation_id": "about-late", "observed_at": "2026-12-09T09:00:00Z", "rater": "self",
                                     "source": "in_app", "instrument": "about you"},
                     "values": {"subject.gender_identity": "man"}}, "observation", "P00", module="subject")
        self.conn.commit()
        self.assertEqual(self.v_now(), before)    # stored after the last refresh: v_now still shows what that refresh recorded
        self.assertEqual(self.conn.execute(gender % ("txt", "v_current")).fetchone()[0], "man")   # the value table is live
        readings.refresh(self.conn, "P00", AS_OF)
        self.assertEqual(self.conn.execute(gender % ("txt", "v_now")).fetchone()[0], "man")

    def test_one_reading_across_everyone(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        rows = self.conn.execute("SELECT subject, num FROM v_reading WHERE axis = 'qcae.cognitive' AND is_current = 1").fetchall()
        self.assertEqual(len(rows), PEOPLE)
        # and a reading against a stored fact (About you), in one view
        g = self.conn.execute("SELECT g.txt, count(*) FROM v_now r JOIN v_now g ON g.subject = r.subject AND g.axis = 'subject.gender_identity' "
                              "WHERE r.axis = 'qcae.cognitive' GROUP BY g.txt ORDER BY 1").fetchall()
        self.assertEqual(sum(r[1] for r in g), PEOPLE)
        self.assertEqual(sorted(r[0] for r in g), ["man", "non-binary", "woman"])

    def test_the_views_carry_the_tree(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        tree = registry_mod.load_tree()
        paths = {p["n"]: p for p in tree["paths"]}
        seen = set()
        for r in self.conn.execute("SELECT module, station, path, letter, axis, held FROM v_now"):
            leave = registry_mod.passage_of(r[0], tree)
            self.assertEqual(r[1], self.conn.execute("SELECT station FROM module WHERE code = ?", (r[0],)).fetchone()[0])
            if leave:
                self.assertEqual((r[2], r[3]), (leave["passage"]["path"], paths[leave["passage"]["path"]]["translit"]), r[0])
            else:
                self.assertEqual((r[2], r[3]), (None, None))
            seen.add(r[0])
        self.assertTrue({"qcae", "aacs", "jyotish", "subject"} <= seen)
        # 'what left by this letter': a plain filter
        letter = paths[registry_mod.passage_of("qcae", tree)["passage"]["path"]]["translit"]
        n = self.count("SELECT count(DISTINCT axis) FROM v_now WHERE letter = ?", letter)
        self.assertGreater(n, 5)


class Rebuild(Population):
    def test_rebuild_twice_gives_identical_rows(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        first = self.table_rows()
        self.assertGreater(len(first[0]), 500)
        readings.rebuild(self.conn, as_of=AS_OF)
        self.assertEqual(self.table_rows(), first)

    def test_drop_and_rebuild_gives_identical_rows(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        first = self.table_rows()
        self.cli("drop-readings")
        self.assertFalse(readings.enabled(self.conn))
        self.assertNotIn("v_now", self.conn.views())
        # the answers are untouched, and the app's own read paths still work
        self.assertEqual(self.count("SELECT count(*) FROM subject"), PEOPLE)
        snap, _ = export.export(self.conn, "P00", AS_OF)
        self.assertIn("qcae", snap["modules"])
        self.assertIsNone(readings.refresh(self.conn, "P00", AS_OF))   # off: nothing to refresh, no error
        out = self.cli("rebuild-readings", "--as-of", AS_OF).stdout
        self.assertIn("readings: %d subjects" % PEOPLE, out)
        self.assertEqual(self.table_rows(), first)
        self.assertIn("v_now", self.conn.views())

    def test_a_refresh_replaces_one_subjects_rows_only(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        before = self.table_rows()
        # a new take for one subject: only that subject's rows change
        self.ingest(qcae_essence("q-P01-9", "2026-12-08T10:00:00Z", 2), "observation", "P01", module="qcae")
        self.assertEqual(self.table_rows(), before)             # nothing follows by itself: the server (or a command) refreshes
        n = readings.refresh(self.conn, "P01", AS_OF)
        self.assertGreater(n, 0)
        after = self.table_rows()
        others = lambda rows: [r for r in rows if r[0] != "P01"]
        self.assertEqual([others(a) for a in after], [others(b) for b in before])
        self.assertNotEqual([r for r in after[0] if r[0] == "P01"], [r for r in before[0] if r[0] == "P01"])
        self.assertEqual(self.v_now(), self.opened_now())       # and it reads as the opened view does

    def test_a_failed_refresh_marks_the_subject_stale_and_a_rebuild_picks_it_up(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        self.assertEqual(readings.subjects_to_rebuild(self.conn, stale_only=True), [])
        with mock.patch.object(readings, "rows_for", side_effect=RuntimeError("readings down")):
            note = readings.refresh_or_mark(self.conn, "P03", AS_OF)
        self.assertIn("readings down", note)
        row = self.conn.execute("SELECT stale, stale_note FROM w_meta m JOIN subject s ON s.id = m.subject_id WHERE s.uid = 'P03'").fetchone()
        self.assertEqual(row[0], 1)
        self.assertIn("readings down", row[1])
        self.assertEqual(readings.subjects_to_rebuild(self.conn, stale_only=True), ["P03"])
        out = self.cli("rebuild-readings", "--stale", "--as-of", AS_OF).stdout
        self.assertIn("readings: 1 subjects", out)
        self.assertEqual(self.count("SELECT count(*) FROM w_meta WHERE stale <> 0"), 0)

    def test_a_stored_value_the_opened_view_shows_without_a_cell_is_a_fault_not_a_gap(self):
        held = registry_mod.held()
        have = {r[0] for r in self.conn.execute("SELECT a.key FROM value v JOIN axis a ON a.id = v.axis_id "
                                                "JOIN observation o ON o.id = v.observation_id JOIN subject s ON s.id = o.subject_id "
                                                "WHERE s.uid = 'P00'")}
        key = sorted(k for k, h in held.items() if h not in ("passage", "removed") and k not in have and k.startswith("subject."))[0]
        real = query.opened

        def opened(conn, subjects, as_of, reg=None):
            docs, reg = real(conn, subjects, as_of, reg=reg)
            docs["P00"]["modules"]["subject"]["values"][key] = 1
            return docs, reg
        readings.rebuild(self.conn, as_of=AS_OF)
        with mock.patch.object(query, "opened", opened):
            with self.assertRaises(RuntimeError) as cm:
                readings.rows_for(self.conn, "P00", AS_OF)
            self.assertIn("no cell in the store", str(cm.exception))
            note = readings.refresh_or_mark(self.conn, "P00", AS_OF)
        self.assertIn("no cell in the store", note)
        self.assertEqual(readings.subjects_to_rebuild(self.conn, stale_only=True), ["P00"])

    def test_a_subject_never_built_or_built_under_older_versions_is_found(self):
        readings.rebuild(self.conn, ["P00", "P01"], AS_OF)
        self.assertEqual(readings.subjects_to_rebuild(self.conn, True), self.subjects[2:])
        readings.rebuild(self.conn, as_of=AS_OF)
        self.assertEqual(readings.subjects_to_rebuild(self.conn, True), [])
        with mock.patch.object(readings, "versions", return_value=dict(readings.versions(), qcae="2")):
            self.assertEqual(readings.subjects_to_rebuild(self.conn, True), self.subjects)   # a function was changed
            readings.rebuild(self.conn, stale_only=True, as_of=AS_OF)
            self.assertEqual(readings.subjects_to_rebuild(self.conn, True), [])
            self.assertIn("qcae=2", self.conn.execute("SELECT versions FROM w_meta LIMIT 1").fetchone()[0])
        self.assertEqual(readings.subjects_to_rebuild(self.conn, True), self.subjects)   # and back to the functions as they are

    def test_a_change_of_the_registry_marks_everyone_stale(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        self.assertEqual(readings.subjects_to_rebuild(self.conn, True), [])
        # axes.json, the tree or DROP_REMOVED changed: the sync digest in store_meta is another one
        self.conn.execute("UPDATE store_meta SET value = 'another-digest-0000' WHERE key = 'registry'")
        self.conn.commit()
        self.assertEqual(readings.subjects_to_rebuild(self.conn, True), self.subjects)
        readings.rebuild(self.conn, stale_only=True, as_of=AS_OF)
        self.assertEqual(readings.subjects_to_rebuild(self.conn, True), [])
        self.assertIn("registry=another-digest-0", self.conn.execute("SELECT versions FROM w_meta LIMIT 1").fetchone()[0])

    def test_the_last_step_of_every_route_is_read_from_the_tree(self):
        self.assertEqual(registry_mod.inlet_path({"ruling": {"malkhut_inlet": {"path": 99}}}), 99)
        self.assertEqual(registry_mod.inlet_path(), registry_mod.load_tree()["ruling"]["malkhut_inlet"]["path"])

    def test_the_date_is_kept_and_a_rebuild_takes_one(self):
        readings.rebuild(self.conn, as_of="2026-12-10")
        a = self.table_rows()
        self.assertEqual({r[1] for r in a[3]}, {"2026-12-10"})
        readings.rebuild(self.conn, as_of="2029-06-01")
        b = self.table_rows()
        self.assertEqual({r[1] for r in b[3]}, {"2029-06-01"})
        # the Jyotish running periods are worked out for the date: a reading that depends on it moved
        moved = {r[2] for r in b[0] if r not in set(a[0]) and r[2].startswith("jyotish.")}
        self.assertTrue(moved, "no Jyotish reading depends on the date?")
        opened = self.opened_now(as_of="2029-06-01")
        self.assertEqual(self.v_now(), opened)

    def test_the_app_never_reads_the_readings_table(self):
        statements = []
        if PG_ALL:
            self.skipTest("the statements are traced on SQLite")
        self.conn.set_trace_callback(statements.append)
        readings.rebuild(self.conn, ["P00"], AS_OF)
        self.conn.set_trace_callback(None)
        reads = [s for s in statements if s.lstrip().upper().startswith("SELECT") and readings.uses_readings_table(s)]
        self.assertEqual(reads, [])        # building the table reads the answers; it never selects from the table itself
        statements.clear()
        self.conn.set_trace_callback(statements.append)
        export.export(self.conn, "P00", AS_OF)
        query.opened(self.conn, ["P00"], AS_OF)
        self.conn.set_trace_callback(None)
        self.assertEqual([s for s in statements if readings.uses_readings_table(s)], [])


class Reference(StoreCase):
    def test_tree_path_and_module_route_equal_tree_json(self):
        tree = registry_mod.load_tree()
        got = [tuple(r) for r in self.conn.execute("SELECT n, letter, translit, class, sphere_a, sphere_b FROM tree_path ORDER BY n")]
        want = [(p["n"], p["letter"], p.get("translit") or p["letter"], p.get("class"), p["joins"][0], p["joins"][1])
                for p in sorted(tree["paths"], key=lambda p: p["n"])]
        self.assertEqual(got, want)
        self.assertEqual(len(got), 22)
        # every sphere a path joins is a station of the store
        stations = {r[0] for r in self.conn.execute("SELECT code FROM station")}
        self.assertTrue({x for r in got for x in r[4:]} <= stations)
        ruling = tree["ruling"]
        for code, station in self.conn.execute("SELECT code, station FROM module").fetchall():
            route = ruling["routes"].get(ruling["namespace_stations"].get(code, station))
            steps = [r[0] for r in self.conn.execute("SELECT path FROM module_route WHERE module = ? ORDER BY step", (code,))]
            self.assertEqual(steps, (list(route) + [ruling["malkhut_inlet"]["path"]]) if isinstance(route, list) else [], code)
            leave = registry_mod.passage_of(code, tree)
            self.assertEqual(self.conn.execute("SELECT leaves_by FROM module WHERE code = ?", (code,)).fetchone()[0],
                             leave["passage"]["path"] if leave else None, code)
        # the route text the module row already had is the same steps
        for code, text in self.conn.execute("SELECT code, route FROM module WHERE route IS NOT NULL").fetchall():
            steps = [str(r[0]) for r in self.conn.execute("SELECT path FROM module_route WHERE module = ? ORDER BY step", (code,))]
            if steps:   # a module whose route tree.json gives as a rule ('with the station of the binding's key') has no steps
                self.assertEqual(text, " ".join(steps), code)

    def test_axis_held_and_item_module_equal_the_registry(self):
        want = registry_mod.held()
        got = dict(self.conn.execute("SELECT key, held FROM axis").fetchall())
        self.assertEqual({k: got[k] for k in want}, want)
        self.assertEqual(set(got.values()) - {None}, {"stored", "passage", "removed", "pooled"})
        # the opened view's rule for removed keys (DROP_REMOVED) is not restated in the store: no column holds it
        self.assertNotIn("drops_removed", self.conn.columns("module"))
        # an answer is filed under its module when it is stored (and for an old row, at the next sync)
        self.ingest(qcae_essence("q-1", "2026-12-01T10:00:00Z"), "observation", "S", module="qcae")
        self.conn.commit()
        rows = self.conn.execute("SELECT instrument, module, count(*) FROM item GROUP BY instrument, module").fetchall()
        self.assertTrue(rows)
        for inst, module, n in rows:
            self.assertEqual(module, registry_mod.item_modules()[inst], inst)

    def test_item_module_is_filled_for_rows_stored_before(self):
        self.ingest(qcae_essence("q-1", "2026-12-01T10:00:00Z"), "observation", "S", module="qcae")
        self.conn.execute("UPDATE item SET module = NULL")
        self.conn.commit()
        registry_mod.sync(self.conn, force=True)
        self.assertEqual(self.count("SELECT count(*) FROM item WHERE module IS NULL"), 0)

    def test_the_tree_is_synced_not_typed_into_code(self):
        # a change to tree.json is what moves a module: the rows follow it at the next sync
        tree = json.loads(json.dumps(registry_mod.load_tree()))
        tree["ruling"]["namespace_stations"]["qcae"] = "gevurah"
        with mock.patch.object(registry_mod, "load_tree", return_value=tree):
            registry_mod.sync(self.conn)
        before = registry_mod.passage_of("qcae", tree)["passage"]["path"]
        self.assertEqual(self.conn.execute("SELECT leaves_by, station FROM module WHERE code = 'qcae'").fetchone()[0], before)
        self.assertEqual(self.conn.execute("SELECT station FROM module WHERE code = 'qcae'").fetchone()[0], "gevurah")
        registry_mod.sync(self.conn)    # back as tree.json has it
        self.assertEqual(self.conn.execute("SELECT station FROM module WHERE code = 'qcae'").fetchone()[0],
                         registry_mod.tree_ruling()[0]["qcae"])


class Writes(Population):
    def test_a_cli_ingest_refreshes_the_subject(self):
        d = os.path.join(self.tmp, "doc.json")
        with open(d, "w", encoding="utf-8") as f:
            json.dump(qcae_essence("q-cli", "2026-12-02T10:00:00Z"), f)
        self.cli("ingest", d, "--subject", "NEW", "--module", "qcae", "--kind", "observation")
        self.assertEqual(self.count("SELECT count(*) FROM w_meta m JOIN subject s ON s.id = m.subject_id WHERE s.uid = 'NEW' AND m.stale = 0"), 1)
        self.assertGreater(self.count("SELECT count(*) FROM v_now WHERE subject = 'NEW' AND held = 'worked out'"), 0)
        self.assertEqual(self.count("SELECT count(*) FROM w_meta"), 1)   # only the subject written was refreshed


class Bundles(Population):
    def target(self, name):
        """A new, empty store to import into, of the same kind as the one under test."""
        if PG_ALL:
            import uuid
            import psycopg
            dbname = "uprofile_test_%s" % uuid.uuid4().hex[:10]
            with psycopg.connect(PG, autocommit=True) as c:
                c.execute('CREATE DATABASE "%s"' % dbname)
            self.addCleanup(lambda: psycopg.connect(PG, autocommit=True).execute('DROP DATABASE IF EXISTS "%s" WITH (FORCE)' % dbname))
            return pg_url(PG, dbname)
        return os.path.join(self.tmp, name)

    def test_a_bundle_is_readable_by_code_from_before_the_readings_table(self):
        """A bundle holds only what a store of migration 2 has: no readings table, no tree table, and none of the columns
        the registry sync fills at import (axis.held, item.module, module.leaves_by); its manifest says schema 2."""
        import shutil
        old_dir = os.path.join(self.tmp, "migrations_to_2")
        os.makedirs(old_dir)
        for f in os.listdir(db.MIGRATIONS):
            if f[:4] in ("0001", "0002"):
                shutil.copy(os.path.join(db.MIGRATIONS, f), old_dir)
        old = adapter.connect(os.path.join(self.tmp, "schema2.sqlite"))
        adapter.migrate(old, old_dir)
        have = {t: set(old.columns(t)) for t in old.tables()}
        old.close()
        readings.rebuild(self.conn, as_of=AS_OF)
        out = os.path.join(self.tmp, "bundle_old_readable")
        manifest = bundle.export_bundle(out, profile=self.path)
        self.assertEqual(manifest["stores"]["profile"]["schema_version"], 2)
        for table, t in manifest["stores"]["profile"]["tables"].items():
            self.assertLessEqual(set(t["columns"]), have[table], table)
        for table, col in (("axis", "held"), ("item", "module"), ("module", "leaves_by")):
            self.assertNotIn(col, manifest["stores"]["profile"]["tables"][table]["columns"])
        # this tree reads it too, and the sync makes the left-out columns again, equal to the source's
        dest = self.target("imported_old_readable.sqlite")
        bundle.import_bundle(out, profile=dest)
        conn = db.open_store(dest)
        try:
            for sql in ("SELECT key, held FROM axis ORDER BY key", "SELECT instrument, module FROM item ORDER BY id",
                        "SELECT code, leaves_by FROM module ORDER BY code"):
                self.assertEqual([tuple(r) for r in conn.execute(sql)], [tuple(r) for r in self.conn.execute(sql)], sql)
            self.assertEqual(equality.problems(conn, self.subjects, AS_OF), {})
        finally:
            conn.close()

    def test_a_subject_whose_readings_fail_does_not_stop_the_import(self):
        out = os.path.join(self.tmp, "bundle_fail")
        bundle.export_bundle(out, profile=self.path)
        dest = self.target("imported_fail.sqlite")
        real = readings.rows_for

        def rows(conn, subject, *a, **k):
            if subject == "P03":
                raise ValueError("a take this function rejects")
            return real(conn, subject, *a, **k)
        import contextlib
        import io
        err = io.StringIO()
        with mock.patch.object(readings, "rows_for", side_effect=rows), contextlib.redirect_stderr(err):
            res = bundle.import_bundle(out, profile=dest)       # no BundleError: the table is a copy, the move goes on
        self.assertIn("profile", res)
        self.assertIn("P03", err.getvalue())
        conn = db.open_store(dest)
        try:
            self.assertEqual(readings.subjects_to_rebuild(conn, stale_only=True), ["P03"])
            self.assertEqual(conn.execute("SELECT count(*) FROM subject").fetchone()[0], len(self.subjects))
        finally:
            conn.close()

    def test_the_readings_tables_are_left_out_and_rebuilt_on_import(self):
        readings.rebuild(self.conn, as_of=AS_OF)
        out = os.path.join(self.tmp, "bundle")
        bundle.export_bundle(out, profile=self.path)
        files = set(os.listdir(os.path.join(out, "profile")))
        for t in ("w_value", "w_take", "w_stored", "w_meta", "tree_path", "module_route"):
            self.assertNotIn(t + ".jsonl", files)
        self.assertIn("value.jsonl", files)
        with open(os.path.join(out, "manifest.json"), encoding="utf-8") as f:
            manifest = json.load(f)
        self.assertTrue(set(manifest["stores"]["profile"]["tables"]).isdisjoint({"w_value", "w_take", "w_stored", "w_meta"}))
        dest = self.target("imported.sqlite")
        calls = []
        real = readings.analyze
        with mock.patch.object(readings, "analyze", side_effect=lambda c: calls.append(1) or real(c)):
            bundle.import_bundle(out, profile=dest)
        self.assertEqual(calls, [1])                       # ANALYZE is asked for after the import (PostgreSQL runs it)
        conn = db.open_store(dest)
        try:
            self.assertEqual(self.count("SELECT count(*) FROM w_value"), conn.execute("SELECT count(*) FROM w_value").fetchone()[0])
            # the same rows (the as-of date is the date of the import, so compare the keys and the values of the readings
            # that do not depend on it)
            mine = [tuple(r) for r in self.conn.execute(
                "SELECT subject, axis, num, txt, json, is_current FROM v_reading WHERE axis NOT LIKE 'jyotish.%' ORDER BY subject, observation, axis")]
            theirs = [tuple(r) for r in conn.execute(
                "SELECT subject, axis, num, txt, json, is_current FROM v_reading WHERE axis NOT LIKE 'jyotish.%' ORDER BY subject, observation, axis")]
            self.assertEqual(theirs, mine)
            self.assertEqual(conn.execute("SELECT count(*) FROM tree_path").fetchone()[0], 22)
            if conn.dialect == "postgres":
                n = conn.execute("SELECT count(*) FROM pg_stat_user_tables WHERE relname = 'w_value' AND last_analyze IS NOT NULL").fetchone()[0]
                self.assertEqual(n, 1)
        finally:
            conn.close()


class OldStores(unittest.TestCase):
    """A store written before this step, and one written by the old build (commit 747e637), open, migrate and read as the
    code before this step read them; the readings table fills at the first rebuild. fixtures/make_old_stores.py made them."""

    def setUp(self):
        import shutil
        import tempfile
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.expected = load(os.path.join(FIX, "old_store_expected.json"))

    def outputs(self, store):
        script = os.path.join(FIX, "make_old_stores.py")
        root = os.path.abspath(os.path.join(MODULES, ".."))
        r = subprocess.run([sys.executable, "-I", script, "outputs", root, store], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def without_polar(self, got):
        """What the old code read: the polar lines and shares (group 7, X4 and T1) are readings it did not make, and a take with
        answers now shows them in the current values and in the pivot of its module; the rest reads exactly as before."""
        polar = {r["key"] for r in registry_mod.passages() if r.get("polar")}
        short = {k.split(".", 1)[1] for k in polar}
        out = dict(got)
        out["current"] = [r for r in got["current"] if r["axis"] not in polar]
        out["pivot qcae"] = [{k: v for k, v in r.items() if k not in short} for r in got["pivot qcae"]]
        return out

    def check(self, name):
        import shutil
        store = os.path.join(self.tmp, name + ".sqlite")
        shutil.copy(os.path.join(FIX, name + ".sqlite"), store)
        old = adapter.connect(store)
        self.assertEqual(adapter.schema_version(old), 2)                        # as written, before migration 3
        self.assertNotIn("w_value", old.tables())
        old.close()
        got = self.outputs(store)                                               # opens, migrates and reads
        got = self.without_polar(got)
        digest = {k: hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, indent=1).encode()).hexdigest()
                  for k, v in got.items()}
        self.assertEqual([k for k in digest if digest[k] != self.expected[name][k]], [])   # reads exactly as before
        self.assertEqual(sorted(digest), sorted(self.expected[name]))
        conn = adapter.connect(store)
        try:
            self.assertEqual(adapter.schema_version(conn), 4)
            self.assertEqual(conn.execute("SELECT count(*) FROM w_value").fetchone()[0], 0)    # empty until the first rebuild
            self.assertEqual(conn.execute("SELECT count(*) FROM v_now").fetchone()[0], conn.execute(
                "SELECT count(*) FROM w_take").fetchone()[0])
            self.assertEqual(readings.subjects_to_rebuild(conn, True), ["A", "B", "C"])
            res = readings.rebuild(conn, as_of="2026-12-10")
            self.assertEqual((res["subjects"], res["failed"]), (3, {}))
            self.assertEqual(readings.subjects_to_rebuild(conn, True), [])
            docs, reg = query.opened(conn, ["A", "B", "C"], "2026-12-10")
            want = {}
            for sub, d in docs.items():
                for m, b in d["modules"].items():
                    for k, v in b["values"].items():
                        if v is not None:
                            n, t, j = query._cells(reg.get(k, register=False), v)
                            want[(sub, k)] = (None if n is None else float(n), t, None if j is None else json.loads(j))
                for k, v in d["pooled"].items():
                    n, t, j = query._cells(reg.get(k, register=False), v)
                    want[(sub, k)] = (None, t, json.loads(j))
            got = {(r[0], r[1]): (None if r[2] is None else float(r[2]), r[3], None if r[4] is None else json.loads(r[4]))
                   for r in conn.execute("SELECT subject, axis, num, txt, json FROM v_now")}
            self.assertEqual(got, want)
            self.assertGreater(len(got), 30)
        finally:
            conn.close()
        return store

    def test_a_store_written_before_this_step(self):
        self.check("old_store_before_step")

    def test_a_store_written_by_the_old_build(self):
        store = self.check("old_store_old_build")
        conn = adapter.connect(store)
        try:    # the old build kept each reading on its take: readings held 'passage' are read as stored, and are in the table
            self.assertGreater(conn.execute("SELECT count(*) FROM v_reading WHERE axis = 'qcae.cognitive'").fetchone()[0], 0)
        finally:
            conn.close()


class Migration(StoreCase):
    def test_a_new_store_is_at_version_4_with_the_tables_empty(self):
        self.assertEqual(adapter.schema_version(self.conn), 4)
        for t in ("w_value", "w_take", "w_stored", "w_meta", "w_pooled"):
            self.assertEqual(self.count("SELECT count(*) FROM %s" % t), 0)
        for v in ("v_reading", "v_now"):
            self.assertIn(v, self.conn.views())
        self.assertIn("-- 0003_readings.sql", db.schema_sql("postgres"))
        self.assertIn("-- 0004_pooled.sql", db.schema_sql("postgres"))

    def test_a_dropped_table_makes_a_refresh_do_nothing_not_fail(self):
        self.ingest(qcae_essence("q-1", "2026-12-01T10:00:00Z"), "observation", "S", module="qcae")
        readings.drop(self.conn)
        self.assertIsNone(readings.refresh_or_mark(self.conn, "S"))
        self.assertFalse(readings.mark_stale(self.conn, "S", "x"))
        readings.create(self.conn)
        self.assertEqual(readings.refresh(self.conn, "S", AS_OF) > 0, True)

    def test_a_store_whose_readings_table_was_dropped_at_version_3_still_upgrades(self):
        """Migration 4 re-makes v_now; PostgreSQL checks the view's tables, so it makes the tables itself if they were dropped."""
        self.ingest(qcae_essence("q-1", "2026-12-01T10:00:00Z"), "observation", "S", module="qcae")
        readings.drop(self.conn)
        self.conn.execute("DELETE FROM schema_migration WHERE version = 4")
        self.conn.commit()
        self.assertEqual(db.migrate(self.conn), ["0004_pooled.sql"])
        self.assertEqual(adapter.schema_version(self.conn), 4)
        readings.create(self.conn)
        self.assertGreater(readings.refresh(self.conn, "S", AS_OF), 0)


if __name__ == "__main__":
    unittest.main()
