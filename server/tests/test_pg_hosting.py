"""The stores on a hosted PostgreSQL (docs/DEPLOY.md): connections that drop and come back, TLS, and the URL
forms a hosted database hands out.

  UPROFILE_TEST_PG       a server URL whose user may create databases (tools/local_pg.sh start prints one)
  UPROFILE_TEST_PG_TLS   the same server through TLS, with sslmode=require (tools/local_pg.sh start --ssl)
Without them the PostgreSQL cases are skipped; the URL-form case always runs.
Run from server/: python -m unittest tests.test_pg_hosting -v"""
import os
import unittest

from tests import helpers as H
from examrunner.app import App
from uprofile import adapter

TLS = os.environ.get("UPROFILE_TEST_PG_TLS")


def _admin():
    import psycopg
    return psycopg.connect(H.PG, autocommit=True)


def _backends(dbname):
    with _admin() as c:
        return [r[0] for r in c.execute("SELECT pid FROM pg_stat_activity WHERE datname = %s AND pid <> pg_backend_pid()",
                                        (dbname,))]


def _terminate(dbname):
    pids = _backends(dbname)
    with _admin() as c:
        for pid in pids:
            c.execute("SELECT pg_terminate_backend(%s, 5000)", (pid,))
    return pids


class URLForms(unittest.TestCase):
    """The URL forms docs/DEPLOY.md names are PostgreSQL URLs to the adapter and to libpq (fake values)."""

    def test_hosted_url_forms(self):
        from psycopg import conninfo
        forms = [
            # Supabase session pooler (IPv4, port 5432; the user is postgres.<project ref>)
            "postgresql://postgres.abcdefghijklmnop:PASSWORD@aws-0-us-east-1.pooler.supabase.com:5432/postgres"
            "?sslmode=require&keepalives=1&keepalives_idle=30",
            # transaction pooler (port 6543)
            "postgresql://postgres.abcdefghijklmnop:PASSWORD@aws-0-us-east-1.pooler.supabase.com:6543/postgres?sslmode=require",
            # direct connection
            "postgres://postgres:PASSWORD@db.abcdefghijklmnop.supabase.co:5432/postgres?sslmode=verify-full&sslrootcert=/run/ca.crt",
        ]
        for url in forms:
            with self.subTest(url=url):
                self.assertEqual(adapter.dialect_of(url), "postgres")
                info = conninfo.conninfo_to_dict(url)  # libpq's own parser: every parameter is known to it
                self.assertIn(info["sslmode"], ("require", "verify-full"))
                self.assertEqual(info["dbname"], "postgres")


@unittest.skipUnless(H.PG, "UPROFILE_TEST_PG is not set (a PostgreSQL server URL)")
class Reconnect(unittest.TestCase):
    def setUp(self):
        self.url = H.pg_database("examrunner_reconnect")
        self.dbname = self.url.rsplit("/", 1)[1].split("?")[0]

    def test_app_survives_dropped_connections(self):
        """The runner store's connection (held for the life of the process) is ended by the server, as a
        pooler or a restart would: the next requests still succeed on a new connection. (The profile store's
        kept connection, examrunner/pipeline.py ProfileStore, is ended too, and reopens the same way.)"""
        cfg = H.config(H.tempdir(self))
        cfg.db_path = cfg.profile_db_path = self.url
        app = App(cfg, http=H.FakeHTTP())
        self.addCleanup(app.db.close)
        st, out = app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "rc"}', "application/json")
        self.assertEqual(st, 200, out)
        auth = {"Authorization": "Bearer " + out["token"]}
        self.assertGreaterEqual(len(_terminate(self.dbname)), 1)
        st, out = app.dispatch("GET", "/healthz", {}, {}, b"", None)
        self.assertEqual((st, out), (200, {"ok": True, "db": "ok", "profile_db": "ok"}))
        st, me = app.dispatch("GET", "/api/me", {}, auth, b"", None)
        self.assertEqual(st, 200, me)
        self.assertEqual(app.db.conn.reconnects, 1)
        # and a write after another drop
        _terminate(self.dbname)
        st, out = app.dispatch("PUT", "/api/me/birth", {}, auth,
                               b'{"date": "1990-01-01", "time": "12:00", "place": {"query": "Seattle"}}', "application/json")
        self.assertEqual(st, 200, out)

    def _app(self):
        cfg = H.config(H.tempdir(self))
        cfg.db_path = cfg.profile_db_path = self.url
        app = App(cfg, http=H.FakeHTTP())
        self.addCleanup(app.db.close)
        self.addCleanup(app.store.close)
        return app

    def test_the_profile_store_keeps_one_connection(self):
        """ProfileStore.open on PostgreSQL reuses one connection for the life of the process: several requests
        (sign-in, birth data, the profile, the export) open one connection to the database for the profile store,
        not one per use, and none is left in a transaction between requests."""
        import psycopg
        from unittest import mock
        made = []
        real = psycopg.connect

        def counting(*a, **k):
            if self.dbname in str(a[0] if a else k.get("conninfo")):  # this test's database (other tests' servers may run)
                made.append(1)
            return real(*a, **k)
        with mock.patch.object(psycopg, "connect", counting):
            app = self._app()
            st, out = app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "one-conn"}', "application/json")
            self.assertEqual(st, 200, out)
            auth = {"Authorization": "Bearer " + out["token"]}
            st, out = app.dispatch("PUT", "/api/me/birth", {}, auth,
                                   b'{"date": "1990-01-01", "time": "12:00", "place": {"query": "Seattle"}}', "application/json")
            self.assertEqual(st, 200, out)
            for _ in range(3):
                self.assertEqual(app.dispatch("GET", "/api/me", {}, auth, b"", None)[0], 200)
            self.assertEqual(app.dispatch("GET", "/api/me/export", {}, auth, b"", None)[0], 200)
        self.assertGreater(app.store.opens, 6)             # the store was used many times ...
        self.assertEqual(app.store.connections_opened, 1)  # ... on one connection
        self.assertEqual(len(made), 2)                     # the runner store's and the profile store's, for the whole run
        with _admin() as c:
            states = [r[0] for r in c.execute("SELECT state FROM pg_stat_activity WHERE datname = %s AND pid <> pg_backend_pid()",
                                              (self.dbname,))]
        self.assertEqual(sorted(states), ["idle", "idle"], states)  # the runner's and the profile store's, neither inside a transaction

    def test_the_kept_profile_connection_survives_a_drop_and_a_failed_use(self):
        app = self._app()
        self.assertFalse(app.store.has_subject("nobody"))
        self.assertGreaterEqual(len(_terminate(self.dbname)), 1)
        self.assertFalse(app.store.has_subject("nobody"))   # reopened by PGConnection, still the one ProfileStore connection
        with self.assertRaises(RuntimeError):
            with app.store.open() as s:
                s.conn.execute("INSERT INTO subject (uid, created_at) VALUES ('rolled-back', 'x')")
                raise RuntimeError("a use that fails")
        self.assertFalse(app.store.has_subject("rolled-back"))  # what it did not commit is gone
        with self.assertRaises(Exception):
            with app.store.open() as s:
                s.conn.execute("SELECT * FROM no_such_table")
        self.assertFalse(app.store.has_subject("nobody"))   # the aborted transaction did not stick
        self.assertEqual(app.store.connections_opened, 1)

    def test_a_use_inside_a_batch_has_a_connection_of_its_own(self):
        """As before: a read opened while a batch is open does not see the batch's uncommitted rows."""
        app = self._app()
        with app.store.batch() as b:
            b.conn.execute("INSERT INTO subject (uid, created_at) VALUES ('inside', 'x')")
            self.assertFalse(app.store.has_subject("inside"))
        self.assertTrue(app.store.has_subject("inside"))
        self.assertEqual(app.store.connections_opened, 2)

    def test_lost_inside_a_transaction_is_not_retried(self):
        """A connection lost with a transaction open: the statement fails, the next one is refused until
        rollback(), and nothing of the transaction is kept."""
        import psycopg
        conn = adapter.connect(self.url)
        self.addCleanup(conn.close)
        conn.execute("CREATE TABLE t (id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY, v TEXT)")
        conn.commit()
        conn.execute("INSERT INTO t (v) VALUES ('a')")  # a transaction is open
        _terminate(self.dbname)
        with self.assertRaises(psycopg.OperationalError):
            conn.execute("INSERT INTO t (v) VALUES ('b')")
        with self.assertRaises(psycopg.OperationalError):
            conn.execute("SELECT 1")
        with self.assertRaises(psycopg.OperationalError):
            conn.commit()
        conn.rollback()
        self.assertEqual(conn.execute("SELECT count(*) FROM t").fetchone()[0], 0)
        conn.execute("INSERT INTO t (v) VALUES ('c')")
        conn.commit()
        self.assertEqual([r[0] for r in conn.execute("SELECT v FROM t")], ["c"])

    def test_a_failed_read_does_not_stick_the_runner_connection(self):
        """DB.q rolls back when a statement fails, as DB.x does: on PostgreSQL the next statement would
        otherwise fail with InFailedSqlTransaction until the process restarted."""
        from examrunner.db import DB
        db = DB(self.url)
        self.addCleanup(db.close)
        with self.assertRaises(Exception):
            db.q("SELECT * FROM no_such_table")
        self.assertEqual(db.one("SELECT 1 + 1")[0], 2)

    def test_no_server_side_prepared_statements(self):
        """Safe on a transaction pooler: a statement run many times is never prepared on the server."""
        conn = adapter.connect(self.url)
        self.addCleanup(conn.close)
        for _ in range(12):
            conn.execute("SELECT ?::int + 1", (1,)).fetchone()
        self.assertEqual(conn.execute("SELECT count(*) FROM pg_prepared_statements").fetchone()[0], 0)


@unittest.skipUnless(H.PG and TLS, "UPROFILE_TEST_PG_TLS is not set (tools/local_pg.sh start --ssl)")
class OverTLS(unittest.TestCase):
    def test_app_on_a_tls_url(self):
        """The whole app on a URL with sslmode=require (a role the server admits only over TLS); the server
        reports both stores' connections encrypted."""
        name = H.pg_database("examrunner_tls").rsplit("/", 1)[1]
        url = H.pg_url(TLS, name)
        user = url.split("://", 1)[1].split("@", 1)[0].split(":", 1)[0]
        with _admin() as c:  # the database's owner may create tables in its public schema (PostgreSQL 15+)
            c.execute('ALTER DATABASE "%s" OWNER TO "%s"' % (name, user))
        self.assertIn("sslmode=require", url)
        cfg = H.config(H.tempdir(self))
        cfg.db_path = cfg.profile_db_path = url
        app = App(cfg, http=H.FakeHTTP())
        self.addCleanup(app.db.close)
        st, out = app.dispatch("POST", "/api/auth/dev", {}, {}, b'{"subject": "tls"}', "application/json")
        self.assertEqual(st, 200, out)
        ssl = "SELECT ssl FROM pg_stat_ssl WHERE pid = pg_backend_pid()"
        self.assertTrue(app.db.conn.execute(ssl).fetchone()[0])
        with app.store.open() as s:
            self.assertTrue(s.conn.execute(ssl).fetchone()[0])
        with _admin() as c:
            rows = c.execute("SELECT s.ssl, a.usename FROM pg_stat_activity a JOIN pg_stat_ssl s USING (pid) "
                             "WHERE a.datname = %s", (name,)).fetchall()
        self.assertTrue(rows)
        self.assertTrue(all(r[0] and r[1] == user for r in rows))


if __name__ == "__main__":
    unittest.main()
