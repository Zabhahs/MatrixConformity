#!/usr/bin/env python3
"""Load tree.json, check its integrity, print graph facts, path occupancy on the ratified Ari tree,
the Malkhut inlet check, the ratified stations and the findings.

    python3 audit.py [path/to/tree.json]

The tree is the Lurianic (Ari) tree (ratified decision 1; docs/audit/council/resolution.md).
The letter of each Ari channel is derived from the Sefer Yetzirah classes and order, not read from a
traditional letter-by-letter source; every path carries letter_derived.
"""
import json, os, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))

# Pardes Rimonim 7:1 (editor's figure, after Or Ne'erav VI:2) and 7:3: channels counted from their upper end.
ARI_FROM = {"keter": 3, "chokhmah": 4, "binah": 3, "chesed": 3, "gevurah": 2, "tiferet": 3, "netzach": 2, "hod": 1, "yesod": 1}
ORDER = ["keter", "chokhmah", "binah", "chesed", "gevurah", "tiferet", "netzach", "hod", "yesod", "malkhut"]
LINE_CLASS = {"horizontal": "mother", "vertical": "double", "diagonal": "simple"}
SHORT_PLANETS = {"Bet": "Saturn", "Gimel": "Jupiter", "Dalet": "Mars", "Kaf": "Sun", "Peh": "Venus", "Resh": "Mercury", "Tav": "Moon"}
OFF_STATIONS = ("daat", "letters", "vessels")
WORLDS = ["atzilut", "beriah", "yetzirah", "assiah"]


def integrity(t):
    err = []
    sef = t["sefirot"]
    ids = [s["id"] for s in sef]
    if len(sef) != 10: err.append(f"{len(sef)} sefirot, expected 10")
    if len(set(ids)) != len(ids): err.append("duplicate sefirah id")
    for s in sef:
        for k in ("id", "name", "pillar", "triad", "world", "assigned", "status", "basis", "ratified"):
            if k not in s: err.append(f"sefirah {s.get('id')}: {k} missing")
        if s.get("status") not in ("as-found", "proposed"): err.append(f"sefirah {s['id']}: status {s.get('status')!r}")
    if [d.get("n") for d in t["meta"].get("ratified_decisions", [])] != list(range(1, 8)):
        err.append("meta.ratified_decisions: expected decisions 1..7")
    # Ratified decision 6 (docs/audit/tree-council-2): the four worlds are pipeline stages, each a whole tree.
    stages = t.get("ruling", {}).get("worlds", {}).get("stages", [])
    if [w.get("world") for w in stages] != WORLDS: err.append(f"ruling.worlds: expected stages {WORLDS}")
    for w in stages:
        if sorted(w.get("stations", [])) != sorted(ORDER + ["daat"]): err.append(f"ruling.worlds.{w.get('world')}: does not hold every station")
    if t["meta"].get("arrangement") != "ari": err.append("meta.arrangement is not 'ari'")

    paths = t["paths"]
    if len(paths) != 22: err.append(f"{len(paths)} paths, expected 22")
    if sorted(p["n"] for p in paths) != list(range(1, 23)): err.append("path numbers are not 1..22")
    cls = Counter(p["class"] for p in paths)
    if (cls["mother"], cls["double"], cls["simple"]) != (3, 7, 12): err.append(f"letter classes {dict(cls)}, expected 3/7/12")
    if len({p["letter"] for p in paths}) != 22: err.append("letters are not 22 distinct")
    pairs, upper = set(), Counter()
    for p in paths:
        a, b = p["joins"]
        if a not in ids or b not in ids: err.append(f"path {p['n']} joins unknown sefirah {p['joins']}"); continue
        if a == b: err.append(f"path {p['n']} joins a sefirah to itself")
        if frozenset((a, b)) in pairs: err.append(f"path {p['n']} duplicates a pair")
        pairs.add(frozenset((a, b)))
        upper[min(a, b, key=ORDER.index)] += 1
        geom = p.get("line", "").split(" ")[0]
        if LINE_CLASS.get(geom) != p["class"]: err.append(f"path {p['n']}: class {p['class']} does not follow its line ({p.get('line')})")
        if not isinstance(p.get("letter_derived"), bool): err.append(f"path {p['n']}: letter_derived flag missing")
        if p["class"] == "double" and p["sy_attribution"].get("short") != SHORT_PLANETS.get(p["translit"]):
            err.append(f"path {p['n']} {p['translit']}: planet {p['sy_attribution'].get('short')} is not the Short / Long recension's")
    if dict(upper) != ARI_FROM: err.append(f"channels per upper sefirah {dict(upper)} differ from Pardes 7:1 {ARI_FROM}")
    for bad in (("netzach", "malkhut"), ("hod", "malkhut")):
        if frozenset(bad) in pairs: err.append(f"{bad[0]}-{bad[1]} present: Pardes 7:3 has Malkhut receive only through Yesod")
    for need in (("chokhmah", "gevurah"), ("binah", "chesed"), ("yesod", "malkhut")):
        if frozenset(need) not in pairs: err.append(f"{need[0]}-{need[1]} missing from the Ari tree")

    stations = set(ids) | set(OFF_STATIONS)
    nodes = {n["id"]: n for n in t["graph"]["nodes"]}
    for n in nodes.values():
        if n["station"] not in stations: err.append(f"node {n['id']}: unknown station {n['station']}")
    for e in t["graph"]["edges"]:
        for k in ("from", "to", "value", "declared_at"):
            if not e.get(k): err.append(f"edge {e}: {k} missing")
        if e["from"] not in nodes: err.append(f"edge from unknown node {e['from']}")
        if e["to"] not in nodes: err.append(f"edge to unknown node {e['to']}")
    for f in t["findings"]:
        if not (f.get("item") and f.get("verdict") and f.get("evidence")): err.append(f"finding incomplete: {f.get('item')}")
    r = t.get("ruling", {})
    # the module list and the graph agree: every namespace a sefirah holds has a graph node there
    # (its id, or a node's "namespace"), so a module registered at a station is drawn (data-chain review 13)
    pooled = r.get("pooled_namespaces", {})
    inlet_st = r.get("malkhut_inlet", {}).get("station")
    for name in pooled:  # a pooled namespace is made at the gather (resolution T1): it sits at the inlet station, with no vessel of its own
        if r.get("namespace_stations", {}).get(name) != inlet_st:
            err.append(f"pooled namespace {name}: ruling.namespace_stations must place it at {inlet_st}, the gather's station")
        if r.get("routes", {}).get(inlet_st) != []:
            err.append(f"pooled namespace {name}: the inlet station's route must be empty, so that the route of a pooled value is the inlet alone")
    for name, s in r.get("namespace_stations", {}).items():
        if s not in ids or s == "malkhut":  # Malkhut's namespaces are the outputs' own records
            continue
        if name in pooled:  # made at the gather, held by no vessel: it has no graph node
            continue
        held = [n for n in nodes.values() if n["id"] == name or n.get("namespace") == name]
        if not held:
            err.append(f"namespace {name} ({s}) has no graph node")
        elif not any(n["station"] == s for n in held):
            err.append(f"namespace {name}: graph node at {held[0]['station']}, ruling.namespace_stations says {s}")
    if len(r.get("placements", [])) != 13: err.append("ruling.placements: expected 13 rows")
    if r.get("malkhut_inlet", {}).get("station") != "yesod": err.append("ruling.malkhut_inlet is not Yesod")
    return err


MALKHUT_INLET_KINDS = ("line", "surround")


def route_chain_ok(t, start, route, end):
    """A route is a chain of channels: the first touches start, each next shares a sefirah with the last, it ends at end."""
    pj = {p["n"]: tuple(p["joins"]) for p in t["paths"]}
    at = start
    for n in route:
        if n not in pj or at not in pj[n]:
            return False
        at = pj[n][1] if pj[n][0] == at else pj[n][0]
    return at == end


def route_for_key(t, key):
    """(station, route ending in Tav, letters) of a profile key, by its namespace; None for an unknown namespace.
    The gather records this on every key; insights check can call it for each rule's requires."""
    r = t["ruling"]
    ns = key.split(".", 1)[0]
    st = r.get("namespace_stations", {}).get(ns)
    if st is None or st in ("malkhut", "vessels"):
        return None
    route = r["routes"].get(st)
    if not isinstance(route, list):  # the letters travel with the station of the binding's key
        return (st, None, None)
    tav = r["malkhut_inlet"]["path"]
    full = list(route) + [tav]
    letters = {p["n"]: p["translit"] for p in t["paths"]}
    return (st, full, [letters[n] for n in full])


def verify_design(t):
    """Problems with the ruled design (ruling.design_nodes / design_edges / routes / namespace_stations / proposals)."""
    err = []
    r = t.get("ruling", {})
    sef = {s["id"] for s in t["sefirot"]}
    st = {n["id"]: n["station"] for n in t["graph"]["nodes"]}
    st.update({n["id"]: n["station"] for n in r.get("design_nodes", [])})
    pj = {p["n"]: frozenset(p["joins"]) for p in t["paths"]}
    routes = r.get("routes", {})
    inlet, tav = r["malkhut_inlet"]["station"], r["malkhut_inlet"]["path"]
    D = r.get("design_edges", [])
    kinds = ("line", "surround", "provenance", "write")

    # routes: each a chain of channels ending at the inlet station
    for s, route in routes.items():
        if not isinstance(route, list):
            continue
        if s not in sef and s != "daat":
            err.append(f"routes: unknown station {s}")
        start = "keter" if s == "daat" else s  # Da'at sits on Bet, the Keter-Tiferet line
        if not route_chain_ok(t, start, route, inlet):
            err.append(f"routes.{s} {route} is not a chain of channels from {s} to {inlet}")
    # namespaces
    ns = r.get("namespace_stations", {})
    for name, s in ns.items():
        if s not in sef | {"daat", "letters", "vessels"}:
            err.append(f"namespace_stations.{name}: unknown station {s}")
    for s in routes:
        if not any(v == s for v in ns.values()):
            err.append(f"station {s} has a route but no namespace")

    # edges
    relay = [n["id"] for n in r.get("design_nodes", []) if n["station"] == "tiferet"]
    gather = [n["id"] for n in r.get("design_nodes", []) if n["station"] == inlet]
    if len(gather) != 1:
        err.append(f"design_nodes: expected one gather node at {inlet}, found {gather}")
    for e in D:
        a, b, k, p = e.get("from"), e.get("to"), e.get("kind"), e.get("path")
        if a not in st or b not in st:
            err.append(f"design edge {a} -> {b}: unknown node"); continue
        if k not in kinds:
            err.append(f"design edge {a} -> {b}: kind {k!r} not one of {kinds}"); continue
        sa, sb = st[a], st[b]
        if isinstance(p, int):
            if p not in pj:
                err.append(f"design edge {a} -> {b}: no channel {p}")
            elif pj[p] != frozenset((("keter" if sa == "daat" else sa), sb)):
                err.append(f"design edge {a} -> {b}: channel {p} joins {sorted(pj[p])}, not {sa}-{sb}")
        elif p == "internal" and sa != sb:
            err.append(f"design edge {a} -> {b}: 'internal' across stations {sa}-{sb}")
        elif isinstance(p, str) and p.startswith("letter") and sa != "letters":
            err.append(f"design edge {a} -> {b}: letter layer from {sa}")
        if k == "provenance" and sa != "vessels":
            err.append(f"design edge {a} -> {b}: provenance read from {sa}, only the vessels may be read for provenance")
        if k == "write" and not (sa == "malkhut" and sb == "vessels"):
            err.append(f"design edge {a} -> {b}: a write must go from Malkhut to its own record in the vessels")
        if sa == "malkhut" and k != "write" and sb != "malkhut":
            err.append(f"design edge {a} -> {b}: Malkhut is read as a source")
        if sb == "malkhut" and k in MALKHUT_INLET_KINDS and not (a in gather and p == tav):
            err.append(f"design edge {a} -> {b}: Malkhut's inlet is the gather on channel {tav}")
        # a station's value enters the descent on the first channel of its route
        if a not in relay + gather and k == "line" and sa in routes and isinstance(routes[sa], list):
            route = routes[sa]
            want = route[0] if route else "internal"
            if sa == "tiferet" or sa == inlet:
                want = "internal"
            if p != want:
                err.append(f"design edge {a} -> {b}: {sa} enters on {p}, its route starts {want}")
            target = relay if (route and route[-1] == 9 and sa != "tiferet") or sa == "tiferet" else gather
            if b not in target:
                err.append(f"design edge {a} -> {b}: {sa} must descend into {target}")
    for a in relay:
        outs = [e for e in D if e["from"] == a]
        if [(e["to"], e.get("path")) for e in outs] != [(g, 9) for g in gather]:
            err.append(f"{a}: must feed the gather on Resh (9) only, found {[(e['to'], e.get('path')) for e in outs]}")

    # coverage: every Malkhut node is fed by the gather; every as-found reader into Malkhut has a design source
    mk = {n for n, s in st.items() if s == "malkhut"}
    fed = {e["to"] for e in D if e["from"] in gather and e.get("kind") in MALKHUT_INLET_KINDS}
    for n in sorted(mk - fed):
        err.append(f"Malkhut node {n} has no inlet from the gather")
    srcs = {e["from"] for e in D}
    for e in t["graph"]["edges"]:
        if st.get(e["to"]) == "malkhut" and st.get(e["from"]) not in ("malkhut",) and e["from"] not in srcs:
            err.append(f"as-found reader {e['from']} -> {e['to']} has no design edge")
    bad = malkhut_inlet([e for e in D if e.get("kind") in MALKHUT_INLET_KINDS], st.get, inlet)
    for e in bad:
        err.append(f"design edge {e['from']} -> {e['to']} reads into Malkhut from outside {inlet}")

    # proposals answer the owner's two questions
    pr = r.get("proposals", {})
    for m, route in pr.get("input_routes", {}).get("routes", {}).items():
        s = ns.get(m)
        if not s or not route_chain_ok(t, "keter", route, s):
            err.append(f"proposals.input_routes.{m} {route} is not a chain of channels from keter to {s}")
    empty = sorted(p["n"] for p in t["paths"] if not p["feed"])
    got = sorted(v["n"] for v in pr.get("empty_paths", {}).get("verdicts", []))
    if pr and got != empty:
        err.append(f"proposals.empty_paths covers {got}, the empty paths are {empty}")
    return err


def cycles(nodes, edges):
    adj = defaultdict(set)
    for e in edges:
        adj[e["from"]].add(e["to"])
    found, colour, stack = [], {n: 0 for n in nodes}, []

    def dfs(u):
        colour[u] = 1; stack.append(u)
        for v in sorted(adj[u]):
            if colour[v] == 1: found.append(stack[stack.index(v):] + [v])
            elif colour[v] == 0: dfs(v)
        stack.pop(); colour[u] = 2

    for n in sorted(nodes):
        if colour[n] == 0: dfs(n)
    return found


def components(nodes, edges):
    adj = defaultdict(set)
    for e in edges:
        adj[e["from"]].add(e["to"]); adj[e["to"]].add(e["from"])
    seen, comps = set(), []
    for n in sorted(nodes):
        if n in seen: continue
        comp, todo = [], [n]
        while todo:
            u = todo.pop()
            if u in seen: continue
            seen.add(u); comp.append(u); todo += adj[u] - seen
        comps.append(sorted(comp))
    return comps


def table(rows, head):
    w = [max(len(str(x)) for x in col) for col in zip(head, *rows)]
    line = lambda r: "| " + " | ".join(str(x).ljust(n) for x, n in zip(r, w)) + " |"
    print(line(head)); print("|" + "|".join("-" * (n + 2) for n in w) + "|")
    for r in rows: print(line(r))


def malkhut_inlet(edges, station, inlet):
    """Edges that read into Malkhut from anywhere but the inlet station (Yesod).
    Internal Malkhut edges and reads marked kind 'provenance' are not reads of light."""
    out = []
    for e in edges:
        a, b = station(e["from"]), station(e["to"])
        if b != "malkhut" or a in ("malkhut", inlet) or e.get("kind") == "provenance": continue
        out.append(e)
    return out


def main(argv):
    path = argv[0] if argv else os.path.join(HERE, "tree.json")
    with open(path, encoding="utf-8") as f:
        t = json.load(f)
    err = integrity(t)
    print("INTEGRITY:", "OK" if not err else f"{len(err)} problem(s)")
    for x in err: print("  -", x)
    derr = verify_design(t)
    print("DESIGN (ruling.design_edges, routes, namespaces, proposals):", "OK" if not derr else f"{len(derr)} problem(s)")
    for x in derr: print("  -", x)
    err += derr

    print("\nRATIFIED DECISIONS")
    for d in t["meta"].get("ratified_decisions", []): print(f"  {d['n']}. {d['decision']}")

    g = t["graph"]; nodes = [n["id"] for n in g["nodes"]]; E = g["edges"]
    st = {n["id"]: n["station"] for n in g["nodes"]}
    tracked = [e for e in E if not e.get("untracked")]
    for label, edges in (("tracked documents", tracked), ("tracked + untracked documents", E)):
        used = {e["from"] for e in edges} | {e["to"] for e in edges}
        ns = [n for n in nodes if n in used]
        indeg = Counter(e["to"] for e in edges); outdeg = Counter(e["from"] for e in edges)
        print(f"\nGRAPH ({label}): {len(ns)} nodes, {len(edges)} edges")
        print("  sources (no in-edge):", ", ".join(n for n in ns if not indeg[n]))
        print("  sinks (no out-edge): ", ", ".join(n for n in ns if not outdeg[n]))
        cy = cycles(ns, edges)
        print("  cycles:", "; ".join(" -> ".join(c) for c in cy) if cy else "none")
        comps = components(ns, edges)
        print("  weakly connected components:", len(comps), "".join(f"\n    {c}" for c in comps if len(c) < 5))
    mods = [n["id"] for n in g["nodes"] if n["type"] == "module"]
    print("\nMODULE-TO-MODULE DEGREE (all documents, excluding input/profile/outputs):")
    rows = []
    for m in mods:
        i = sorted({e["from"] for e in E if e["to"] == m and e["from"] in mods})
        o = sorted({e["to"] for e in E if e["from"] == m and e["to"] in mods})
        rows.append((m, st[m], ", ".join(i) or "-", ", ".join(o) or "-"))
    table(rows, ("module", "station", "fed by modules", "feeds modules"))

    print("\nPATH OCCUPANCY (Ari tree, ratified; letters derived from the SY classes and order)")
    rows = []
    for p in sorted(t["paths"], key=lambda p: p["n"]):
        sy = p["sy_attribution"]
        attr = sy["short"] if p["class"] != "double" else f"{sy['short']} (gra {sy['gra']})"
        feeds = p["feed"] or []
        occ = "; ".join(sorted({f.split(":")[0] for f in feeds})) if feeds else "unoccupied"
        gd = p.get("kircher_gd_same_pair")
        rows.append((p["n"], f"{p['letter']} {p['translit']}" + ("*" if p["letter_derived"] else ""), p["class"], p["line"], attr,
                     "-".join(p["joins"]), f"{gd['n']} {gd['letter']}" if gd else "none", occ))
    table(rows, ("n", "letter", "class", "line", "SY (Short/Long)", "joins", "Kircher/GD same pair", "existing feed"))
    occ = [p for p in t["paths"] if p["feed"]]
    print("  * letter derived by rule (paths[0].letter_rule), not read from a traditional letter-by-letter source")
    print(f"\n  occupied {len(occ)} / 22; unoccupied: {', '.join(str(p['n']) for p in t['paths'] if not p['feed'])}")

    off = [e for e in E if e.get("path") == "off-path"]
    off_t = [e for e in off if not e.get("untracked")]
    print(f"\nOFF-PATH EDGES (Ari): {len(off)} ({len(off_t)} in tracked documents, {len(off) - len(off_t)} in untracked documents)")
    for kind in ("feed", "write"):
        sel = [e for e in off_t if (e.get("kind") == "write") == (kind == "write")]
        print(f"  tracked {kind}s: {len(sel)}")
        for e in sel:
            print(f"    {e['from']} ({st[e['from']]}) -> {e['to']} ({st[e['to']]})   {e['declared_at']}")
    other = Counter(str(e.get("path")) for e in E if not isinstance(e.get("path"), int) and e.get("path") != "off-path")
    print("  not station-to-station:", dict(other))
    lost = [e for e in E if isinstance(e.get("gd_path"), int) and not isinstance(e.get("path"), int)]
    print("  on a Kircher / GD path but off the Ari tree:", ", ".join(f"{e['from']}->{e['to']}" for e in lost) or "none")

    r = t["ruling"]; inlet = r["malkhut_inlet"]["station"]
    bad = malkhut_inlet(E, st.get, inlet)
    print(f"\nMALKHUT INLET CHECK: edges reading into Malkhut from anywhere but {inlet.capitalize()} "
          f"(Pardes 7:3; only channel {r['malkhut_inlet']['path']} {r['malkhut_inlet']['letter']})")
    by = defaultdict(list)
    for e in bad: by[st[e["from"]]].append(e)
    for s in sorted(by, key=lambda s: (ORDER + list(OFF_STATIONS)).index(s)):
        print(f"  from {s} ({len(by[s])}):")
        for e in by[s]:
            print(f"    {e['from']} -> {e['to']}: {e['value'][:60]}   {e['declared_at']}" + ("  [untracked]" if e.get("untracked") else ""))
    nt = sum(1 for e in bad if not e.get("untracked"))
    print(f"  as found: {len(bad)} edges read into Malkhut from outside Yesod ({nt} tracked, {len(bad) - nt} untracked), "
          f"from {len(by)} stations; {sum(1 for e in E if st[e['to']] == 'malkhut' and st[e['from']] == inlet)} edges enter from Yesod")
    dst = dict(st); dst.update({n["id"]: n["station"] for n in r.get("design_nodes", [])})
    dbad = malkhut_inlet(r.get("design_edges", []), dst.get, inlet)
    print(f"  ruled design (ruling.design_edges): {len(dbad)} edges into Malkhut from outside Yesod"
          + "".join(f"\n    {e['from']} -> {e['to']}" for e in dbad))

    print("\nROUTES BY NAMESPACE (what the gather records on each key; ruling.namespace_stations, ruling.routes)")
    rows = []
    for name in sorted(r.get("namespace_stations", {})):
        rk = route_for_key(t, name + ".x")
        if rk is None: continue
        s, route, letters = rk
        rows.append((name, s, " ".join(map(str, route)) if route else "with the binding's key", " ".join(letters) if letters else "-"))
    table(rows, ("namespace", "station", "route", "letters"))
    pr = r.get("proposals")
    if pr:
        print(f"\nPROPOSALS FOR THE OWNER ({pr['status']}; {pr['doc']})")
        ir = pr["input_routes"]
        print("  inputs below Keter:", ir["recommendation"])
        print("    " + "; ".join(f"{m} {' '.join(map(str, v))}" for m, v in ir["routes"].items()))
        c = Counter(v["verdict"].split(" ")[0] for v in pr["empty_paths"]["verdicts"])
        print("  empty paths:", ", ".join(f"{k} {n}" for k, n in sorted(c.items())))
        for v in pr["empty_paths"]["verdicts"]:
            print(f"    {v['n']:>2} {v['letter']:<6} {v['verdict'].split()[0]:<8} {v['feed']}")

    print("\nSTATIONS (as found -> ratified)")
    rows = [(s["name"], s["pillar"], s["world"], s["assigned"][0][:40], "; ".join(s["ratified"]["assigned"])[:70]) for s in t["sefirot"]]
    d = t.get("daat")
    if d: rows.append((d["name"] + " (uncounted)", d["pillar"], "-", "; ".join(x.split(" (")[0] for x in d["as_found"])[:40], "; ".join(d["ratified"]["assigned"])[:70]))
    table(rows, ("sefirah", "pillar", "world", "as found", "ratified"))

    print("\nCOUNCIL PLACEMENTS (ruling.placements)")
    rows = [(p["station"], p["occupant"][:38], f"{p['kircher_hermetic']['confidence']}", f"{p['classical_lurianic']['confidence']}",
             f"{p['jungian_alchemical']['confidence']}", p["ruling"][:44], p["status"]) for p in r["placements"]]
    table(rows, ("station", "occupant", "kircher", "classical", "jungian", "ruling", "status"))

    print("\nFINDINGS (audit of 2026-12-10; notes where the ruling changes them)")
    table([(f["item"], f["verdict"], f.get("ruling_note", "")[:60]) for f in t["findings"]], ("item", "verdict", "ruling note"))
    print("\n" + ", ".join(f"{v}: {c}" for v, c in Counter(f["verdict"] for f in t["findings"]).items()))
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
