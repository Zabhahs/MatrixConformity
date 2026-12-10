"""The runner's own SQLite store: accounts, sign-in sessions, birth data, exam sessions and answers.

Scores never live here: scored observations go to the Universal Profile store (modules/profile).
"""
import json
import sqlite3
import threading

SCHEMA = """
CREATE TABLE IF NOT EXISTS account (
  id INTEGER PRIMARY KEY, subject_uid TEXT UNIQUE NOT NULL, email TEXT, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS identity (
  provider TEXT NOT NULL, sub TEXT NOT NULL, account_id INTEGER NOT NULL REFERENCES account(id),
  email TEXT, created_at TEXT NOT NULL, PRIMARY KEY (provider, sub));
CREATE TABLE IF NOT EXISTS auth_session (
  token_hash TEXT PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES account(id),
  created_at TEXT NOT NULL, expires_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS login_state (
  state TEXT PRIMARY KEY, provider TEXT NOT NULL, nonce TEXT NOT NULL, code_verifier TEXT,
  redirect_uri TEXT, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS birth (
  account_id INTEGER PRIMARY KEY REFERENCES account(id), date TEXT NOT NULL, time TEXT,
  time_uncertainty_min REAL, place_name TEXT, lat REAL, lon REAL, tz TEXT, geocoder TEXT,
  country_code TEXT, updated_at TEXT NOT NULL, geonameid INTEGER, utc TEXT, utc_offset TEXT,
  offset_source TEXT, time_check TEXT);
CREATE TABLE IF NOT EXISTS exam_session (
  id TEXT PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES account(id), exams TEXT NOT NULL,
  sequence TEXT NOT NULL, plan TEXT, status TEXT NOT NULL, created_at TEXT NOT NULL,
  finished_at TEXT, consistency TEXT, scored TEXT);
CREATE TABLE IF NOT EXISTS answer (
  session_id TEXT NOT NULL REFERENCES exam_session(id), exam TEXT NOT NULL, item TEXT NOT NULL,
  answer TEXT, before_16 TEXT, skipped INTEGER NOT NULL DEFAULT 0, via TEXT, answered_at TEXT NOT NULL,
  PRIMARY KEY (session_id, exam, item));
"""
BIRTH_ADDED = (("geonameid", "INTEGER"), ("utc", "TEXT"), ("utc_offset", "TEXT"), ("offset_source", "TEXT"),
               ("time_check", "TEXT"))


class DB:
    def __init__(self, path):
        self.path = path
        self.lock = threading.RLock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        have = {r[1] for r in self.conn.execute("PRAGMA table_info(birth)")}
        for col, typ in BIRTH_ADDED:
            if col not in have:  # a store made before these columns existed
                self.conn.execute("ALTER TABLE birth ADD COLUMN %s %s" % (col, typ))
        self.conn.commit()

    def q(self, sql, args=()):
        with self.lock:
            return self.conn.execute(sql, args).fetchall()

    def one(self, sql, args=()):
        rows = self.q(sql, args)
        return rows[0] if rows else None

    def x(self, sql, args=()):
        with self.lock:
            cur = self.conn.execute(sql, args)
            self.conn.commit()
            return cur

    def close(self):
        self.conn.close()


def dumps(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True)


def loads(s):
    return None if s is None else json.loads(s)
