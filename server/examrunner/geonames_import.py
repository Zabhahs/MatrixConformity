"""Build the local GeoNames place database (SQLite + FTS5) from the GeoNames dump files.

Sources (https://download.geonames.org/export/dump/):
  cities1000.zip         every populated place with 1000+ people (or a seat of administration)
  admin1CodesASCII.txt   first-level region names (states, provinces, regions) by CC.code
  countryInfo.txt        country names and ISO codes

  python3 -m examrunner.geonames_import build [--db geonames.sqlite] [--src DIR] [--keep DIR]
      download the three files (or read them from --src, where cities1000.zip or cities1000.txt
      may stand) and build the database. --keep saves the downloads in DIR.
  python3 -m examrunner.geonames_import fixture --src DIR --ids IDS.txt --out DIR2
      cut a test fixture (cities1000.txt + the matching admin1 / country lines) for the
      geonameids listed in IDS.txt (one per line, # comments allowed) out of full source files.

Tables:
  places(geonameid PK, name, asciiname, alternatenames, admin1_code, admin1, country_code, iso3,
         country, population, lat, lon, timezone, admin1_fold, country_fold)
  places_fts  FTS5 over name, asciiname, alternatenames (external content = places,
              tokenizer unicode61 remove_diacritics 2)
  meta(key, value)  source, built_at, rows
"""
import argparse
import datetime as dt
import io
import os
import shutil
import sqlite3
import sys
import tempfile
import unicodedata
import urllib.request
import zipfile

BASE_URL = "https://download.geonames.org/export/dump/"
FILES = ("cities1000.zip", "admin1CodesASCII.txt", "countryInfo.txt")
SCHEMA_VERSION = "1"


def fold(s):
    """Case- and accent-folded text: NFKD, combining marks dropped, casefolded."""
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).casefold()


def download(dest_dir, base_url=BASE_URL, opener=None):
    """Fetch FILES into dest_dir; returns dest_dir."""
    os.makedirs(dest_dir, exist_ok=True)
    get = opener or (lambda url: urllib.request.urlopen(url, timeout=120))
    for name in FILES:
        path = os.path.join(dest_dir, name)
        if os.path.exists(path):
            continue
        with get(base_url + name) as r, open(path + ".part", "wb") as f:
            shutil.copyfileobj(r, f)
        os.replace(path + ".part", path)
    return dest_dir


def _cities_lines(src):
    z = os.path.join(src, "cities1000.zip")
    if os.path.exists(z):
        with zipfile.ZipFile(z) as zf:
            with zf.open("cities1000.txt") as f:
                yield from io.TextIOWrapper(f, encoding="utf-8")
        return
    with open(os.path.join(src, "cities1000.txt"), encoding="utf-8") as f:
        yield from f


def read_admin1(src):
    out = {}
    with open(os.path.join(src, "admin1CodesASCII.txt"), encoding="utf-8") as f:
        for ln in f:
            p = ln.rstrip("\n").split("\t")
            if len(p) >= 2 and p[0]:
                out[p[0]] = p[1]
    return out


def read_countries(src):
    out = {}
    with open(os.path.join(src, "countryInfo.txt"), encoding="utf-8") as f:
        for ln in f:
            if ln.startswith("#") or not ln.strip():
                continue
            p = ln.rstrip("\n").split("\t")
            if len(p) >= 5:
                out[p[0]] = {"iso3": p[1], "name": p[4]}
    return out


def build(db_path, src, source_label=None):
    """Build db_path from the files in src. Written to a temporary file and moved into place."""
    admin1, countries = read_admin1(src), read_countries(src)
    d = os.path.dirname(os.path.abspath(db_path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(suffix=".sqlite", dir=d)
    os.close(fd)
    conn = sqlite3.connect(tmp)
    try:
        conn.executescript("""
            PRAGMA journal_mode = OFF; PRAGMA synchronous = OFF;
            CREATE TABLE places (
              geonameid INTEGER PRIMARY KEY, name TEXT NOT NULL, asciiname TEXT, alternatenames TEXT,
              admin1_code TEXT, admin1 TEXT, country_code TEXT, iso3 TEXT, country TEXT,
              population INTEGER NOT NULL DEFAULT 0, lat REAL NOT NULL, lon REAL NOT NULL, timezone TEXT,
              admin1_fold TEXT, country_fold TEXT);
            CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
        """)
        rows = []
        n = 0
        for ln in _cities_lines(src):
            p = ln.rstrip("\n").split("\t")
            if len(p) < 19 or not p[0].isdigit():
                continue
            cc, a1 = p[8], p[10]
            a1name = admin1.get("%s.%s" % (cc, a1), "")
            c = countries.get(cc, {})
            rows.append((int(p[0]), p[1], p[2], p[3], a1, a1name, cc, c.get("iso3", ""), c.get("name", cc),
                         int(p[14] or 0), float(p[4]), float(p[5]), p[17], fold(a1name), fold(c.get("name", cc))))
            if len(rows) >= 5000:
                conn.executemany("INSERT INTO places VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
                n += len(rows)
                rows = []
        conn.executemany("INSERT INTO places VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
        n += len(rows)
        if n == 0:
            raise ValueError("no rows read from %s" % src)
        conn.executescript("""
            CREATE INDEX places_pop ON places(population DESC);
            CREATE VIRTUAL TABLE places_fts USING fts5(
              name, asciiname, alternatenames, content='places', content_rowid='geonameid',
              tokenize='unicode61 remove_diacritics 2');
            INSERT INTO places_fts(places_fts) VALUES ('rebuild');
            INSERT INTO places_fts(places_fts) VALUES ('optimize');
        """)
        conn.executemany("INSERT INTO meta VALUES (?, ?)", [
            ("schema", SCHEMA_VERSION), ("source", source_label or BASE_URL + "cities1000.zip"),
            ("built_at", dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()), ("rows", str(n))])
        conn.commit()
        conn.execute("VACUUM")
        conn.close()
        os.replace(tmp, db_path)
    except BaseException:
        conn.close()
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    return n


def build_from_network(db_path, keep_dir=None, base_url=BASE_URL):
    """Download the dump files and build db_path. keep_dir keeps the downloads (CI caches them)."""
    if keep_dir:
        return build(db_path, download(keep_dir, base_url), base_url + "cities1000.zip")
    with tempfile.TemporaryDirectory() as d:
        return build(db_path, download(d, base_url), base_url + "cities1000.zip")


def cut_fixture(src, ids, out_dir):
    """Write cities1000.txt, admin1CodesASCII.txt and countryInfo.txt for these geonameids."""
    ids = set(int(i) for i in ids)
    os.makedirs(out_dir, exist_ok=True)
    keep, a1, ccs = [], set(), set()
    for ln in _cities_lines(src):
        p = ln.split("\t", 11)
        if p[0].isdigit() and int(p[0]) in ids:
            keep.append(ln if ln.endswith("\n") else ln + "\n")
            a1.add("%s.%s" % (p[8], p[10]))
            ccs.add(p[8])
    with open(os.path.join(out_dir, "cities1000.txt"), "w", encoding="utf-8") as f:
        f.writelines(keep)
    with open(os.path.join(src, "admin1CodesASCII.txt"), encoding="utf-8") as f, \
            open(os.path.join(out_dir, "admin1CodesASCII.txt"), "w", encoding="utf-8") as o:
        o.writelines(ln for ln in f if ln.split("\t", 1)[0] in a1)
    with open(os.path.join(src, "countryInfo.txt"), encoding="utf-8") as f, \
            open(os.path.join(out_dir, "countryInfo.txt"), "w", encoding="utf-8") as o:
        o.writelines(ln for ln in f if not ln.startswith("#") and ln.split("\t", 1)[0] in ccs)
    return len(keep)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m examrunner.geonames_import", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build the place database")
    b.add_argument("--db", default=os.environ.get("MC_GEONAMES_DB", "geonames.sqlite"))
    b.add_argument("--src", help="directory already holding the dump files (no download)")
    b.add_argument("--keep", help="download into this directory and keep the files")
    b.add_argument("--base-url", default=os.environ.get("MC_GEONAMES_URL", BASE_URL))
    fx = sub.add_parser("fixture", help="cut a test fixture out of the full dump files")
    fx.add_argument("--src", required=True)
    fx.add_argument("--ids", required=True, help="file of geonameids, one per line")
    fx.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "build":
        n = build(a.db, a.src, a.src) if a.src else build_from_network(a.db, a.keep, a.base_url)
        print("geonames: %d places -> %s" % (n, a.db), file=sys.stderr)
    else:
        with open(a.ids, encoding="utf-8") as f:
            ids = [ln.split("#", 1)[0].strip() for ln in f]
        n = cut_fixture(a.src, [i for i in ids if i], a.out)
        print("geonames fixture: %d places -> %s" % (n, a.out), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
