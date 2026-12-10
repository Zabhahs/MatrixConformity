"""Expression language of the visualizer maps (docs/visualizer/clarity-and-scene.md section 6.3).

The grammar of section 6.3, plus three extensions the familiar map uses (proposed):
  - the conditional `c ? a : b` (lowest precedence),
  - `not in`,
  - object literals `{name: expr, ...}`.

Semantics: arithmetic on null gives null; ordering comparisons with null are false; `==` / `!=`
compare as is (so `x != null` works); a `when` that evaluates to null is false.
"""
import math
import re

_TOKEN = re.compile(r"""
    (?P<ws>\s+)
  | (?P<num>\d+\.\d*|\.\d+|\d+)
  | (?P<str>'[^']*')
  | (?P<op>==|!=|<=|>=|<|>|\+|-|\*|/|\(|\)|\[|\]|,|\.|\?|:|\{|\})
  | (?P<name>[A-Za-z_][A-Za-z0-9_]*)
""", re.X)

KEYWORDS = {"and", "or", "not", "in", "true", "false", "null"}


class ExprError(Exception):
    pass


def tokenize(s):
    out, i = [], 0
    while i < len(s):
        m = _TOKEN.match(s, i)
        if not m:
            raise ExprError("unexpected character %r at %d in %r" % (s[i], i, s))
        i = m.end()
        kind = m.lastgroup
        if kind == "ws":
            continue
        out.append((kind, m.group(kind)))
    out.append(("end", None))
    return out


# AST nodes are tuples: (kind, ...)
class Parser:
    def __init__(self, s):
        self.toks = tokenize(s)
        self.i = 0

    def peek(self, k=0):
        return self.toks[self.i + k]

    def take(self, kind=None, val=None):
        t = self.toks[self.i]
        if (kind and t[0] != kind) or (val is not None and t[1] != val):
            raise ExprError("expected %s %s, got %r" % (kind, val, t))
        self.i += 1
        return t

    def at(self, kind, val=None):
        t = self.toks[self.i]
        return t[0] == kind and (val is None or t[1] == val)

    def at_name(self, val):
        return self.at("name", val)

    def parse(self):
        e = self.cond()
        if not self.at("end"):
            raise ExprError("trailing input at %r" % (self.peek(),))
        return e

    def cond(self):
        c = self.or_()
        if self.at("op", "?"):
            self.take()
            a = self.cond()
            self.take("op", ":")
            b = self.cond()
            return ("if", c, a, b)
        return c

    def or_(self):
        e = self.and_()
        while self.at_name("or"):
            self.take()
            e = ("or", e, self.and_())
        return e

    def and_(self):
        e = self.not_()
        while self.at_name("and"):
            self.take()
            e = ("and", e, self.not_())
        return e

    def not_(self):
        if self.at_name("not"):
            self.take()
            return ("not", self.not_())
        return self.cmp()

    def cmp(self):
        e = self.sum()
        if self.at("op") and self.peek()[1] in ("==", "!=", "<", "<=", ">", ">="):
            op = self.take()[1]
            return ("cmp", op, e, self.sum())
        if self.at_name("in"):
            self.take()
            return ("in", e, self.sum())
        if self.at_name("not") and self.peek(1) == ("name", "in"):
            self.take(); self.take()
            return ("not", ("in", e, self.sum()))
        return e

    def sum(self):
        e = self.prod()
        while self.at("op") and self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            e = ("bin", op, e, self.prod())
        return e

    def prod(self):
        e = self.unary()
        while self.at("op") and self.peek()[1] in ("*", "/"):
            op = self.take()[1]
            e = ("bin", op, e, self.unary())
        return e

    def unary(self):
        if self.at("op", "-"):
            self.take()
            return ("neg", self.unary())
        return self.postfix()

    def postfix(self):
        e = self.atom()
        while True:
            if self.at("op", "."):
                self.take()
                name = self.take("name")[1]
                if e[0] == "name":
                    e = ("name", e[1] + (name,))
                else:
                    e = ("attr", e, name)
            elif self.at("op", "["):
                self.take()
                idx = self.cond()
                self.take("op", "]")
                e = ("index", e, idx)
            elif self.at("op", "(") and e[0] == "name":
                self.take()
                args = []
                if not self.at("op", ")"):
                    args.append(self.cond())
                    while self.at("op", ","):
                        self.take()
                        args.append(self.cond())
                self.take("op", ")")
                e = ("call", ".".join(e[1]), args)
            else:
                return e

    def atom(self):
        t = self.peek()
        if t[0] == "num":
            self.take()
            return ("lit", float(t[1]))
        if t[0] == "str":
            self.take()
            return ("lit", t[1][1:-1])
        if t[0] == "name":
            if t[1] == "true":
                self.take(); return ("lit", True)
            if t[1] == "false":
                self.take(); return ("lit", False)
            if t[1] == "null":
                self.take(); return ("lit", None)
            if t[1] in KEYWORDS:
                raise ExprError("unexpected keyword %r" % t[1])
            self.take()
            return ("name", (t[1],))
        if t == ("op", "("):
            self.take()
            e = self.cond()
            self.take("op", ")")
            return e
        if t == ("op", "["):
            self.take()
            items = []
            if not self.at("op", "]"):
                items.append(self.cond())
                while self.at("op", ","):
                    self.take()
                    items.append(self.cond())
            self.take("op", "]")
            return ("list", items)
        if t == ("op", "{"):
            self.take()
            items = []
            if not self.at("op", "}"):
                while True:
                    k = self.take("name")[1]
                    self.take("op", ":")
                    items.append((k, self.cond()))
                    if not self.at("op", ","):
                        break
                    self.take()
            self.take("op", "}")
            return ("obj", items)
        raise ExprError("unexpected token %r" % (t,))


_CACHE = {}


def parse(s):
    if s not in _CACHE:
        _CACHE[s] = Parser(s).parse()
    return _CACHE[s]


def try_parse(s):
    try:
        return parse(s)
    except ExprError:
        return None


def is_expression(s):
    """Section 6.3: a string is an expression if it parses and holds an operator, a call or a dotted name."""
    if not isinstance(s, str):
        return False
    ast = try_parse(s)
    if ast is None:
        return False
    return _has_structure(ast)


def _has_structure(ast):
    k = ast[0]
    if k == "lit":
        return False
    if k == "name":
        return len(ast[1]) > 1
    return True


def names_read(ast, out=None):
    """Dotted names an expression reads (for the explain view)."""
    out = [] if out is None else out
    if ast is None:
        return out
    k = ast[0]
    if k == "name":
        n = ".".join(ast[1])
        if n not in out:
            out.append(n)
    elif k == "call":
        for a in ast[2]:
            names_read(a, out)
        if ast[1] in ("present", "value", "norm", "band") and ast[2] and ast[2][0][0] == "lit" \
                and isinstance(ast[2][0][1], str) and ast[2][0][1] not in out:
            out.append(ast[2][0][1])
    else:
        for x in ast[1:]:
            if isinstance(x, tuple):
                names_read(x, out)
            elif isinstance(x, list):
                for y in x:
                    if isinstance(y, tuple) and len(y) == 2 and isinstance(y[0], str) and isinstance(y[1], tuple):
                        names_read(y[1], out)
                    elif isinstance(y, tuple):
                        names_read(y, out)
    return out


# ---- evaluation ---------------------------------------------------------------------------------
def truthy(v):
    return bool(v) if v is not None else False


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def evaluate(ast, env):
    k = ast[0]
    if k == "lit":
        return ast[1]
    if k == "name":
        return env.lookup(ast[1])
    if k == "list":
        return [evaluate(x, env) for x in ast[1]]
    if k == "obj":
        return {name: evaluate(x, env) for name, x in ast[1]}
    if k == "if":
        return evaluate(ast[2], env) if truthy(evaluate(ast[1], env)) else evaluate(ast[3], env)
    if k == "or":
        a = evaluate(ast[1], env)
        return True if truthy(a) else truthy(evaluate(ast[2], env))
    if k == "and":
        a = evaluate(ast[1], env)
        return truthy(evaluate(ast[2], env)) if truthy(a) else False
    if k == "not":
        return not truthy(evaluate(ast[1], env))
    if k == "cmp":
        op, a, b = ast[1], evaluate(ast[2], env), evaluate(ast[3], env)
        if op == "==":
            return _eq(a, b)
        if op == "!=":
            return not _eq(a, b)
        if a is None or b is None:
            return False
        try:
            return {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]
        except TypeError:
            return False
    if k == "in":
        a, b = evaluate(ast[1], env), evaluate(ast[2], env)
        if b is None:
            return False
        try:
            return a in b
        except TypeError:
            return False
    if k == "bin":
        op, a, b = ast[1], evaluate(ast[2], env), evaluate(ast[3], env)
        if a is None or b is None:
            return None
        if op == "+" and isinstance(a, str) and isinstance(b, str):
            return a + b
        if op == "+" and isinstance(a, str):
            return a + _fmt(b)
        if op == "+" and isinstance(b, str):
            return _fmt(a) + b
        if not (_num(a) or isinstance(a, bool)) or not (_num(b) or isinstance(b, bool)):
            return None
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            return None if b == 0 else a / b
    if k == "neg":
        a = evaluate(ast[1], env)
        return None if a is None or not _num(a) else -a
    if k == "attr":
        return get_path(evaluate(ast[1], env), [ast[2]])
    if k == "index":
        base, idx = evaluate(ast[1], env), evaluate(ast[2], env)
        return get_path(base, [idx])
    if k == "call":
        args = [evaluate(a, env) for a in ast[2]]
        return env.call(ast[1], args, ast[2])
    raise ExprError("bad node %r" % (k,))


def _fmt(v):
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _eq(a, b):
    if _num(a) and _num(b):
        return abs(a - b) < 1e-12
    if isinstance(a, str) and _num(b) and b == int(b):
        return a == str(int(b))
    if isinstance(b, str) and _num(a) and a == int(a):
        return b == str(int(a))
    return a == b


def get_path(obj, parts):
    for p in parts:
        if obj is None:
            return None
        if isinstance(obj, dict):
            if p in obj:
                obj = obj[p]
            elif _num(p) and int(p) == p and str(int(p)) in obj:
                obj = obj[str(int(p))]
            else:
                return None
        elif isinstance(obj, (list, tuple)):
            if _num(p) and int(p) == p and -len(obj) <= int(p) < len(obj):
                obj = obj[int(p)]
            else:
                return None
        else:
            return None
    return obj


# ---- builtins ----------------------------------------------------------------------------------
def smoothstep(e0, e1, x):
    if x is None:
        return None
    if e1 == e0:
        return 0.0 if x < e0 else 1.0
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def clamp(x, lo=0.0, hi=1.0):
    if x is None:
        return None
    return max(lo, min(hi, x))


def interp(x, xs, ys):
    if x is None:
        return None
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            t = (x - xs[i - 1]) / (xs[i] - xs[i - 1]) if xs[i] != xs[i - 1] else 0
            return ys[i - 1] + t * (ys[i] - ys[i - 1])
    return ys[-1]


def round_half_up(x):
    if x is None:
        return None
    return math.floor(x + 0.5)


def _guard(f):
    def g(*a):
        if any(x is None for x in a):
            return None
        return f(*a)
    return g


BUILTINS = {
    "abs": _guard(abs), "min": lambda *a: _minmax(min, a), "max": lambda *a: _minmax(max, a),
    "round": _guard(round_half_up), "floor": _guard(math.floor), "ceil": _guard(math.ceil),
    "sqrt": _guard(lambda x: math.sqrt(max(0.0, x))), "exp": _guard(math.exp),
    "log": _guard(lambda x: math.log(x) if x > 0 else None), "pow": _guard(lambda x, y: math.pow(x, y)),
    "clamp": _guard(clamp), "lerp": _guard(lambda a, b, t: a + (b - a) * t), "smoothstep": _guard(smoothstep),
    "interp": _guard(interp), "bucket": _guard(lambda x, th: sum(1 for t in th if t <= x)),
    "coalesce": lambda *a: next((x for x in a if x is not None), None),
    "count": lambda l: None if l is None else len(l),
    "sum": lambda l: None if l is None else sum(x for x in l if x is not None),
    "mean": lambda l: None if not l else sum(l) / len(l),
    "argmax": lambda l: None if not l else max(range(len(l)), key=lambda i: (l[i], -i)),
}


def _minmax(f, a):
    if len(a) == 1 and isinstance(a[0], (list, tuple)):
        a = a[0]
    a = [x for x in a if x is not None]
    return f(a) if a else None
