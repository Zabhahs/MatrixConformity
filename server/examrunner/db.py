"""The runner's own store: accounts, sign-in sessions, birth data, exam sessions and answers.

Scores never live here: scored observations go to the Universal Profile store (modules/profile).
Both stores open through the same adapter (modules/profile/uprofile/adapter.py): a path is SQLite
(WAL, foreign keys, busy timeout), a postgresql:// URL is PostgreSQL. The schema is the numbered
migrations in examrunner/migrations/, tracked in `runner_schema_migration`.
"""
import json
import os
import threading

from uprofile import adapter

HERE = os.path.dirname(os.path.abspath(__file__))
MIGRATIONS = os.path.join(HERE, "migrations")
VERSION_TABLE = "runner_schema_migration"
# columns added to birth before migrations were tracked; a store from then may lack them
BIRTH_ADDED = (("geonameid", "INTEGER"), ("utc", "TEXT"), ("utc_offset", "TEXT"), ("offset_source", "TEXT"),
               ("time_check", "TEXT"))
# every table, parents before children (the export / import bundle walks them in this order)
TABLES = ("account", "identity", "auth_session", "login_state", "birth", "birth_history", "exam_session", "answer",
          "activity", "sky_cache", "daily_card",
          "journal_entry", "journal_token", "reminder", "push_subscription",
          "conversation", "conversation_message", "conversation_memory", "usage_ledger")


def open_db(target, **kw):
    conn = adapter.connect(target, **kw)
    adapter.migrate(conn, MIGRATIONS, VERSION_TABLE)
    if conn.dialect == "sqlite":
        have = set(conn.columns("birth"))
        for col, typ in BIRTH_ADDED:
            if col not in have:  # a store made before these columns existed
                conn.execute("ALTER TABLE birth ADD COLUMN %s %s" % (col, typ))
        conn.commit()
    return conn


class DB:
    def __init__(self, path):
        self.path = path
        self.lock = threading.RLock()
        self.conn = open_db(path, check_same_thread=False) if adapter.dialect_of(path) == "sqlite" else open_db(path)
        self.dialect = self.conn.dialect

    def q(self, sql, args=()):
        with self.lock:
            try:
                rows = self.conn.execute(sql, args).fetchall()
            except Exception:
                self.conn.rollback()  # on PostgreSQL a failed statement leaves the transaction aborted
                raise
            if self.dialect == "postgres":
                self.conn.commit()  # end the read's transaction
            return rows

    def one(self, sql, args=()):
        rows = self.q(sql, args)
        return rows[0] if rows else None

    def x(self, sql, args=()):
        with self.lock:
            try:
                cur = self.conn.execute(sql, args)
            except Exception:
                self.conn.rollback()
                raise
            self.conn.commit()
            return cur

    def close(self):
        self.conn.close()


def dumps(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True)


def loads(s):
    return None if s is None else json.loads(s)
