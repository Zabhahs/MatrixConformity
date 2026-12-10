"""Actor map: declares that identities from different sources are the same actor.

JSON or YAML (the YAML subset of mappings, "- item" lists, [a, b] inline lists, quotes, # comments):

    actors:
      alex:
        identities:
          - "imessage_alex:Me"      # "<source>:<identity>" = this identity in this source only
          - "+15550100"             # bare identity = this identity in any source
          - Alex                    # matches identity or display name
      sam:
        identities: ["+15550199", "sam@example.com", "whatsapp_chat:Sam"]

Matching: a qualified "<source>:<identity>" entry wins; otherwise a bare entry matches when its
normalized key (phone digits, lower-cased email, case-folded name) equals the identity's or its
display name's key. resolve proposes a map for the operator to confirm.
"""
import mclog
import json
import re

from .core import identity_key, slug


# ------------------------------------------------------------------ tiny YAML subset
def _scalar(s):
    s = s.strip()
    if not s:
        return None
    if s[0] in "\"'" and s[-1] == s[0] and len(s) >= 2:
        return json.loads(s) if s[0] == '"' else s[1:-1].replace("''", "'")
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1]
        items, cur, q = [], "", None
        for ch in inner:
            if q:
                cur += ch
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
                cur += ch
            elif ch == ",":
                items.append(cur)
                cur = ""
            else:
                cur += ch
        if cur.strip():
            items.append(cur)
        return [_scalar(x) for x in items]
    if s in ("null", "~"):
        return None
    if s in ("true", "false"):
        return s == "true"
    return s


def _strip_comment(line):
    out, q = "", None
    for i, ch in enumerate(line):
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            break
        out += ch
    return out.rstrip()


def parse_yaml(text):
    lines = []
    for raw in text.splitlines():
        line = _strip_comment(raw)
        if line.strip() and line.strip() != "---":
            lines.append((len(line) - len(line.lstrip(" ")), line.strip()))

    def block(i, indent):
        if i < len(lines) and lines[i][1].startswith("- "):
            out = []
            while i < len(lines) and lines[i][0] == indent and lines[i][1].startswith("- "):
                out.append(_scalar(lines[i][1][2:]))
                i += 1
            return out, i
        out = {}
        while i < len(lines) and lines[i][0] == indent:
            content = lines[i][1]
            m = re.match(r'^("[^"]*"|\'[^\']*\'|[^:]+?):(?:\s+(.*))?$', content)
            if not m:
                raise ValueError("YAML: cannot parse line %r" % content)
            key = _scalar(m.group(1))
            rest = m.group(2)
            i += 1
            if rest is not None and rest.strip():
                out[key] = _scalar(rest)
            elif i < len(lines) and lines[i][0] > indent:
                out[key], i = block(i, lines[i][0])
            elif i < len(lines) and lines[i][0] == indent and lines[i][1].startswith("- "):
                out[key], i = block(i, indent)
            else:
                out[key] = None
        return out, i

    if not lines:
        return {}
    val, _ = block(0, lines[0][0])
    return val


def load_map(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    data = json.loads(text) if text.lstrip().startswith("{") else parse_yaml(text)
    return normalize_map(data)


@mclog.traced("intake.normalize", inp=lambda a, k: {"n": len(a[0]) if a and hasattr(a[0], "__len__") else 0}, out=lambda r: {"actors": len(r.get("actors") or {})})
def normalize_map(data):
    actors = data.get("actors", data) if isinstance(data, dict) else {}
    out = {}
    for name, spec in actors.items():
        if isinstance(spec, dict):
            ids = spec.get("identities") or []
        else:
            ids = spec or []
        if isinstance(ids, str):
            ids = [ids]
        out[str(name)] = [str(x) for x in ids if x is not None]
    return {"actors": out}


# ------------------------------------------------------------------ apply
def _resolver(amap, sources):
    qualified, bare = {}, {}
    for actor, ids in sorted(amap["actors"].items()):
        for ident in ids:
            src, sep, rest = ident.partition(":")
            if sep and src in sources:
                qualified[(src, rest)] = actor
            else:
                k = identity_key(ident)
                if bare.get(k, actor) != actor:
                    raise SystemExit("actor map: %r is given for both %r and %r" % (ident, bare[k], actor))
                bare[k] = actor

    def resolve(source, identity, display):
        for v in (identity, display):
            if v is not None and (source, v) in qualified:
                return qualified[(source, v)]
        for v in (identity, display):
            if v is not None and identity_key(v) in bare:
                return bare[identity_key(v)]
        return None
    return resolve


@mclog.traced("intake.normalize.apply", inp=lambda a, k: {"actors": len((a[1] or {}).get("actors") or {}) if len(a) > 1 else 0})
def apply_map(store, amap):
    store.kv_set("actor_map", amap)
    apply_stored(store)
    store.db.commit()


def apply_stored(store):
    amap = store.kv_get("actor_map")
    db = store.db
    db.execute("DELETE FROM actor_map")
    db.execute("UPDATE messages SET actor=NULL")
    if not amap:
        return
    resolve = _resolver(amap, set(store.sources()) | {r[0] for r in db.execute("SELECT DISTINCT source FROM speakers")})
    rows = []
    for r in db.execute("SELECT source, identity, display FROM speakers ORDER BY source, identity").fetchall():
        a = resolve(r["source"], r["identity"], r["display"])
        if a:
            rows.append((r["source"], r["identity"], a))
    db.executemany("INSERT INTO actor_map VALUES(?,?,?)", rows)
    db.executemany("UPDATE messages SET actor=? WHERE source=? AND identity=?", [(a, s, i) for s, i, a in rows])


def list_identities(store):
    out = []
    for r in store.db.execute("""SELECT s.source, s.identity, s.display, s.speaker, s.messages, a.actor
                                 FROM speakers s LEFT JOIN actor_map a ON a.source=s.source AND a.identity=s.identity
                                 ORDER BY s.source, s.identity"""):
        out.append(dict(r))
    return out


# ------------------------------------------------------------------ resolve (proposals)
def _digits(s):
    return re.sub(r"\D", "", s or "")


@mclog.traced("intake.normalize.resolve", arg=None, out=lambda r: {"actors": len(r.get("actors") or {}), "evidence": len(r.get("evidence") or [])})
def resolve(store, window=180, min_shared=2, min_len=8):
    """Propose actor groups. Returns {"actors": {...}, "evidence": [...]} for the operator to confirm."""
    db = store.db
    nodes = [dict(r) for r in db.execute(
        "SELECT source, identity, display, messages FROM speakers WHERE identity NOT LIKE '\\_%' ESCAPE '\\' "
        "ORDER BY source, identity")]
    key = lambda n: "%s:%s" % (n["source"], n["identity"])
    parent = {key(n): key(n) for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    evidence = {}

    def link(a, b, why):
        ka, kb = sorted((key(a), key(b)))
        if ka == kb:
            return
        evidence.setdefault((ka, kb), []).append(why)
        ra, rb = find(ka), find(kb)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if a["source"] == b["source"]:
                continue
            ka = {identity_key(a["identity"])} | ({identity_key(a["display"])} if a["display"] else set())
            kb = {identity_key(b["identity"])} | ({identity_key(b["display"])} if b["display"] else set())
            same = sorted(ka & kb)
            if same == ["name:me"]:
                link(a, b, "both are the exporting account ('Me') of their export")
            elif same:
                link(a, b, "same identity: " + ", ".join(same))
            else:
                da, dbb = _digits(a["identity"]), _digits(b["identity"])
                if (identity_key(a["identity"]).startswith("tel:") and identity_key(b["identity"]).startswith("tel:")
                        and min(len(da), len(dbb)) >= 7 and (da.endswith(dbb) or dbb.endswith(da))):
                    link(a, b, "phone numbers match on the last %d digits" % min(len(da), len(dbb)))
    by = {(n["source"], n["identity"]): n for n in nodes}
    for r in db.execute("""SELECT a.source s1, a.identity i1, b.source s2, b.identity i2, count(*) n
                           FROM messages a JOIN messages b ON a.thash=b.thash AND a.source<b.source
                           WHERE a.kind='message' AND b.kind='message' AND length(a.text)>=?
                           AND abs(a.epoch-b.epoch)<=? GROUP BY 1,2,3,4 HAVING n>=? ORDER BY 1,2,3,4""",
                        (min_len, window, min_shared)):
        a, b = by.get((r["s1"], r["i1"])), by.get((r["s2"], r["i2"]))
        if a and b:
            link(a, b, "%d identical messages within %ds of each other" % (r["n"], window))
    groups = {}
    for n in nodes:
        groups.setdefault(find(key(n)), []).append(n)
    actors, used = {}, set()
    for root in sorted(groups):
        members = groups[root]
        names = sorted(((not identity_key(m["display"] or m["identity"]).startswith("name:"), -m["messages"],
                         m["display"] or m["identity"]) for m in members
                        if (m["display"] or m["identity"]) != "Me"))
        base = slug(names[0][2]).lower() if names else "me"
        name, k = base, 2
        while name in used:
            name, k = "%s_%d" % (base, k), k + 1
        used.add(name)
        actors[name] = {"identities": sorted(key(m) for m in members)}
    ev = [{"a": a, "b": b, "why": w} for (a, b), w in sorted(evidence.items())]
    return {"actors": actors, "evidence": ev}


def dump_yaml(amap):
    out = ["# Proposed actor map: confirm, rename or split, then: intake actors apply <this file>", "actors:"]
    for name, spec in amap["actors"].items():
        out.append("  %s:" % json.dumps(name))
        out.append("    identities:")
        for i in spec["identities"] if isinstance(spec, dict) else spec:
            out.append("      - %s" % json.dumps(i, ensure_ascii=False))
    if amap.get("evidence"):
        out.append("# evidence:")
        for e in amap["evidence"]:
            out.append("#   %s == %s: %s" % (e["a"], e["b"], "; ".join(e["why"])))
    return "\n".join(out) + "\n"
