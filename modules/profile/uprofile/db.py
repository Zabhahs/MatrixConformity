"""Connection, migrations and dialect rendering for the Universal Profile store.

The connection comes from uprofile.adapter: a path (or sqlite:/// URL) is SQLite, opened with WAL,
foreign keys and a busy timeout; a postgresql:// URL is PostgreSQL. The migrations are written in
the subset both share; render(sql, "postgres") gives the PostgreSQL DDL
(`python3 -m uprofile schema --dialect postgres`).
"""
import os

from . import adapter
from .adapter import DIALECTS, now_iso, render  # noqa: F401  (re-exported)

HERE = os.path.dirname(os.path.abspath(__file__))
MIGRATIONS = os.path.join(HERE, "migrations")
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SCHEMA = os.path.join(REPO, "modules", "visualizer", "schema", "profile.schema.json")
VERSION_TABLE = "schema_migration"


def migration_files():
    return adapter.migration_files(MIGRATIONS)


def connect(path, readonly=False):
    return adapter.connect(path, readonly=readonly)


def migrate(conn):
    """Apply every migration not yet applied, each atomically with its version row. Returns the names applied."""
    return adapter.migrate(conn, MIGRATIONS, VERSION_TABLE)


def schema_sql(dialect="sqlite"):
    return adapter.schema_sql(MIGRATIONS, dialect)


def open_store(path, data=None):
    """Connect, migrate, sync the axis registry and refresh the generated views."""
    from . import registry
    conn = connect(path)
    migrate(conn)
    registry.sync(conn, data)
    return conn
