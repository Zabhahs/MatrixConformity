"""Map runner: parameters, defaults, rules and the explain record (clarity-and-scene.md section 6.3).

A rule whose `when` and `set` parse in the expression grammar runs here. A namespace whose rules
are written in prose (sky, metal, form, motion, style) is interpreted by its own module, which
writes through Context.set() so every parameter still records the map, rule, status, basis and
the route of each gathered input.
"""
import copy
import re

from . import expr as X

SCENE_NS = ("clarity", "sky", "metal", "form", "motion", "familiar", "style")
ORDER = ("clarity", "sky", "metal", "form", "motion", "familiar", "style")


def put(root, dotted, value):
    parts = dotted.split(".")
    d = root
    for p in parts[:-1]:
        nxt = d.get(p)
        if not isinstance(nxt, dict):
            nxt = {}
            d[p] = nxt
        d = nxt
    d[parts[-1]] = value


def get(root, dotted):
    return X.get_path(root, dotted.split("."))


def expand(name, tables, spec):
    m = re.search(r"<(\w+)>", name)
    if not m:
        return [name]
    w = m.group(1)
    vals = spec.get("for")
    if vals is None and w == "module":
        vals = tables.get("module_order")
    if not vals:
        return []
    out = []
    for v in vals:
        out.extend(expand(name.replace("<%s>" % w, str(v), 1), tables, spec))
    return out


class Context:
    def __init__(self, gather, maps, previous=None, daat=None, lexicon=None):
        self.g = gather
        self.maps = maps
        self.previous = previous or {}
        self.daat = daat
        self.lexicon = lexicon or {}
        self.scene = {ns: {} for ns in SCENE_NS}
        self.explain = {}
        self.unresolved = []
        self.functions = {}
        self.current = None

    # values --------------------------------------------------------------------------------
    def gv(self, key, default=None):
        """A gathered value (the only way a map reads the profile)."""
        v = self.g.get(key)
        return default if v is None else v

    def has(self, key):
        return self.g.has(key)

    def measure(self, ns):
        return self.g.measure.get(ns) or {}

    def param(self, dotted, default=None):
        v = get(self.scene, dotted)
        return default if v is None else v

    def route(self, key):
        g = self.g.keys.get(key)
        if g is None:
            r = self.g.route(key)
            return {"key": key, "route": list(r) if r else None}
        return {"key": key, "route": list(g.route) if g.route else None, "letters": list(g.letters or ()),
                "station": g.station}

    def inputs(self, names):
        """Each name read: a gathered key with its route, or an earlier scene parameter. Keys the
        gather does not hold were not read and are left out; duplicates are dropped."""
        out, seen = [], set()
        for n in names:
            if not n or n in seen:
                continue
            seen.add(n)
            p0 = n.split(".")[0]
            if p0 in ("tables", "previous"):
                continue
            if p0 in SCENE_NS:
                out.append({"key": n})
                continue
            k = self.gkey(n.split("."))
            if k is None or k in seen and k != n:
                continue
            seen.add(k)
            out.append(self.route(k))
        return out

    def gkey(self, parts):
        for i in range(len(parts), 0, -1):
            k = ".".join(parts[:i])
            if k in self.g.keys:
                return k
        return None

    # writing -------------------------------------------------------------------------------
    def set(self, name, value, rule=None, inputs=(), ns=None, status=None, basis=None):
        ns = ns or name.split(".", 1)[0]
        put(self.scene, name, value)
        m = self.maps.get(ns) or {}
        rules = m.get("rules") or []
        r = rules[rule] if isinstance(rule, int) and 0 <= rule < len(rules) else {}
        e = {"map": m.get("_file", ns), "rule": rule if isinstance(rule, int) else 0,
             "status": status or r.get("status") or "proposed"}
        b = basis or r.get("basis")
        if b:
            e["basis"] = b if isinstance(b, str) else str(b)
        e["inputs"] = self.inputs(inputs)
        e["value"] = _json_safe(value)
        if rule is None:
            e["note"] = "map default"
        self.explain[name] = e

    def unresolved_rule(self, ns, i, rule, reason):
        self.unresolved.append({"where": "%s rule %d" % (ns, i),
                                "expression": str(rule.get("when"))[:300], "reason": reason})


def _json_safe(v):
    if isinstance(v, float):
        return round(v, 6)
    if isinstance(v, (list, tuple)):
        return [_json_safe(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _json_safe(x) for k, x in v.items()}
    if hasattr(v, "isoformat"):
        return v.isoformat()
    if isinstance(v, set):
        return sorted(_json_safe(x) for x in v)
    return v


class Env:
    """Name and function lookup for one map's expressions."""

    def __init__(self, ctx, ns, tables, extra=None, readable=None):
        self.ctx = ctx
        self.ns = ns
        self.tables = tables
        self.extra = extra or {}
        if readable is not None:
            self.readable = set(readable)
        else:
            self.readable = set(ORDER[:ORDER.index(ns) + 1]) if ns in ORDER else set(SCENE_NS)

    def lookup(self, parts):
        p0 = parts[0]
        if p0 in self.extra and len(parts) == 1:
            return self.extra[p0]
        if p0 == "tables":
            return X.get_path(self.tables, list(parts[1:]))
        if p0 == "previous":
            return X.get_path(self.ctx.previous, list(parts[1:]))
        if p0 in SCENE_NS:
            if p0 not in self.readable:
                raise X.ExprError("%s reads %s, a later namespace" % (self.ns, p0))
            return X.get_path(self.ctx.scene.get(p0), list(parts[1:]))
        k = self.ctx.gkey(list(parts))
        if k is None:
            return None
        rest = list(parts[len(k.split(".")):])
        return X.get_path(self.ctx.g.get(k), rest)

    def call(self, name, args, asts):
        f = self.ctx.functions.get(name)
        if f is not None:
            return f(*args)
        if name in X.BUILTINS:
            return X.BUILTINS[name](*args)
        if name == "table":
            return X.get_path(self.tables, [args[0], args[1]]) if args[1] is not None else None
        if name in ("value",):
            return self.lookup(tuple(str(args[0]).split("."))) if args[0] else None
        if name == "present":
            if not args[0]:
                return False
            return self.lookup(tuple(str(args[0]).split("."))) is not None
        raise X.ExprError("unknown function %s" % name)


def coerce(v, ptype):
    if v is None:
        return v
    if ptype in ("integer", "int") and isinstance(v, (int, float)) and not isinstance(v, bool):
        return int(X.round_half_up(v))
    if ptype in ("number", "float", "scalar", "degrees") and isinstance(v, bool):
        return v
    if isinstance(v, float) and v.is_integer() and ptype in ("integer", "int"):
        return int(v)
    return v


def apply_defaults(ctx, ns, skip_unparsed=True):
    m = ctx.maps[ns]
    tables = m.get("tables") or {}
    env = Env(ctx, ns, tables)
    for p in m.get("parameters") or []:
        for name in expand(p["name"], tables, p):
            d = copy.deepcopy(p.get("default"))
            if isinstance(d, str) and X.is_expression(d):
                try:
                    d = X.evaluate(X.parse(d), env)
                except X.ExprError:
                    d = None
            put(ctx.scene, name, coerce(d, p.get("type")))


def param_types(m):
    out = {}
    tables = m.get("tables") or {}
    for p in m.get("parameters") or []:
        for name in expand(p["name"], tables, p):
            out[name] = p.get("type")
    return out


def run_rules(ctx, ns, phase="main", functions=None, skip=lambda i, r: False, readable=None):
    """Run every rule of the map whose `when` and `set` parse. Returns the indices it could not parse."""
    m = ctx.maps[ns]
    tables = m.get("tables") or {}
    types = param_types(m)
    unparsed = []
    for i, rule in enumerate(m.get("rules") or []):
        if rule.get("phase", "main") != phase or skip(i, rule):
            continue
        when = rule.get("when")
        when = "true" if when in (None, True, "always", "true") else when
        wa = X.try_parse(when) if isinstance(when, str) else None
        if wa is None:
            unparsed.append(i)
            continue
        env = Env(ctx, ns, tables, readable=readable)
        try:
            ok = X.truthy(X.evaluate(wa, env))
        except X.ExprError as e:
            ctx.unresolved_rule(ns, i, rule, str(e))
            continue
        if not ok:
            continue
        for name, rhs in (rule.get("set") or {}).items():
            if isinstance(rhs, str) and X.is_expression(rhs):
                ast = X.parse(rhs)
                try:
                    v = X.evaluate(ast, env)
                except X.ExprError as e:
                    ctx.unresolved.append({"where": "%s rule %d: %s" % (ns, i, name), "expression": rhs,
                                           "reason": str(e)})
                    continue
                reads = X.names_read(ast) + X.names_read(wa)
            elif isinstance(rhs, str) and X.try_parse(rhs) is None and re.search(r"[(=]", rhs):
                unparsed.append(i)
                break
            else:
                v, reads = rhs, X.names_read(wa)
            if v is None:
                continue
            ctx.set(name, coerce(v, types.get(name)), rule=i, inputs=reads, ns=ns)
    return unparsed
