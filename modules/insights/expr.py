"""The condition language of the insight rules.

An expression is written over profile keys by their exact names (`qcae.affective`,
`borderline.dsm.1`), thresholds (`T.raadsr_sr_cut`), literals (`12`, `0.5`, `'c+'`,
`['E', 'E+']`, `true`, `false`, `null`), arithmetic (`+ - * /`), comparisons
(`== != < <= > >=`, `in`, `not in`), `and` / `or` / `not` and function calls (`frac(qcae.affective)`).

parse(text) gives a tree; evaluate(tree, ctx) gives its value. The context supplies the
key values, the thresholds and the functions. A key that is absent raises Missing, a
threshold with no value (null in rules/thresholds.json) or a function that cannot compute
raises Undefined; the engine turns the first into "skipped, unlocked by ..." and the second
into "blocked until defined".
"""
import re

KEY = r"[A-Za-z_][A-Za-z0-9_]*(?:\.(?:[A-Za-z0-9_]+|\*))+"
TOKEN = re.compile(r"""\s*(?:
    (?P<num>\d+(?:\.\d+)?)
  | (?P<str>'[^']*'|"[^"]*")
  | (?P<key>""" + KEY + r""")
  | (?P<name>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<op>==|!=|<=|>=|<|>|\+|-|\*|/|\(|\)|\[|\]|,)
)""", re.X)

WORDS = {"and", "or", "not", "in", "true", "false", "null"}


class Missing(Exception):
    """A profile key the expression needs is absent."""

    def __init__(self, key):
        super().__init__(key)
        self.key = key


class Undefined(Exception):
    """A value the expression needs is not defined (null threshold, open range, absent metadata)."""

    def __init__(self, what):
        super().__init__(what)
        self.what = what


class ParseError(ValueError):
    pass


def tokenize(text):
    pos, out = 0, []
    text = text.rstrip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m or m.end() == pos:
            raise ParseError("cannot read %r at %d in %r" % (text[pos:pos + 12], pos, text))
        pos = m.end()
        kind = m.lastgroup
        val = m.group(kind)
        if kind == "key" and val.startswith("T."):
            kind, val = "thr", val[2:]
        elif kind == "name" and val in WORDS:
            kind = "word"
        out.append((kind, val))
    return out


class _Parser:
    def __init__(self, toks, text):
        self.t, self.i, self.text = toks, 0, text

    def peek(self, kind=None, val=None):
        if self.i >= len(self.t):
            return False
        k, v = self.t[self.i]
        return (kind is None or k == kind) and (val is None or v == val)

    def take(self, kind=None, val=None):
        if not self.peek(kind, val):
            got = self.t[self.i] if self.i < len(self.t) else ("end", "")
            raise ParseError("expected %s %s, got %r in %r" % (kind or "", val or "", got[1], self.text))
        self.i += 1
        return self.t[self.i - 1]

    def expr(self):
        node = self.and_()
        while self.peek("word", "or"):
            self.take()
            node = ("or", node, self.and_())
        return node

    def and_(self):
        node = self.not_()
        while self.peek("word", "and"):
            self.take()
            node = ("and", node, self.not_())
        return node

    def not_(self):
        if self.peek("word", "not"):
            self.take()
            return ("not", self.not_())
        return self.cmp()

    def cmp(self):
        node = self.sum()
        for op in ("==", "!=", "<=", ">=", "<", ">"):
            if self.peek("op", op):
                self.take()
                return ("cmp", op, node, self.sum())
        if self.peek("word", "in"):
            self.take()
            return ("cmp", "in", node, self.sum())
        if self.peek("word", "not") and self.i + 1 < len(self.t) and self.t[self.i + 1] == ("word", "in"):
            self.take(); self.take()
            return ("cmp", "not in", node, self.sum())
        return node

    def sum(self):
        node = self.term()
        while self.peek("op", "+") or self.peek("op", "-"):
            op = self.take()[1]
            node = ("bin", op, node, self.term())
        return node

    def term(self):
        node = self.unary()
        while self.peek("op", "*") or self.peek("op", "/"):
            op = self.take()[1]
            node = ("bin", op, node, self.unary())
        return node

    def unary(self):
        if self.peek("op", "-"):
            self.take()
            return ("neg", self.unary())
        return self.atom()

    def atom(self):
        if self.peek("num"):
            v = self.take()[1]
            return ("lit", float(v) if "." in v else int(v))
        if self.peek("str"):
            return ("lit", self.take()[1][1:-1])
        if self.peek("word", "true"):
            self.take(); return ("lit", True)
        if self.peek("word", "false"):
            self.take(); return ("lit", False)
        if self.peek("word", "null"):
            self.take(); return ("lit", None)
        if self.peek("thr"):
            return ("thr", self.take()[1])
        if self.peek("key"):
            return ("key", self.take()[1])
        if self.peek("op", "("):
            self.take()
            node = self.expr()
            self.take("op", ")")
            return node
        if self.peek("op", "["):
            self.take()
            items = []
            while not self.peek("op", "]"):
                items.append(self.expr())
                if not self.peek("op", "]"):
                    self.take("op", ",")
            self.take("op", "]")
            return ("list", items)
        if self.peek("name"):
            name = self.take()[1]
            self.take("op", "(")
            args = []
            while not self.peek("op", ")"):
                args.append(self.expr())
                if not self.peek("op", ")"):
                    self.take("op", ",")
            self.take("op", ")")
            return ("call", name, args)
        got = self.t[self.i] if self.i < len(self.t) else ("end", "")
        raise ParseError("unexpected %r in %r" % (got[1], self.text))


_cache = {}


def parse(text):
    if text in _cache:
        return _cache[text]
    toks = tokenize(text)
    p = _Parser(toks, text)
    node = p.expr()
    if p.i != len(toks):
        raise ParseError("trailing %r in %r" % (toks[p.i][1], text))
    _cache[text] = node
    return node


def keys_in(node, out=None, skip_calls=("has", "prev", "delta", "conf", "retakes", "age_days")):
    """Profile keys an expression reads directly (not those only tested by has() or read from history)."""
    out = set() if out is None else out
    if not isinstance(node, tuple):
        return out
    if node[0] == "key":
        out.add(node[1])
    elif node[0] == "call":
        if node[1] not in skip_calls:
            for a in node[2]:
                keys_in(a, out, skip_calls)
    elif node[0] == "list":
        for a in node[1]:
            keys_in(a, out, skip_calls)
    else:
        for a in node[1:]:
            keys_in(a, out, skip_calls)
    return out


def all_keys(node, out=None):
    """Every key token in an expression, including those inside has() and history functions."""
    return keys_in(node, out, skip_calls=())


def thresholds_in(node, out=None):
    out = set() if out is None else out
    if isinstance(node, tuple):
        if node[0] == "thr":
            out.add(node[1])
        elif node[0] == "call":
            for a in node[2]:
                thresholds_in(a, out)
        elif node[0] == "list":
            for a in node[1]:
                thresholds_in(a, out)
        else:
            for a in node[1:]:
                thresholds_in(a, out)
    return out


def calls_in(node, out=None):
    out = set() if out is None else out
    if isinstance(node, tuple):
        if node[0] == "call":
            out.add(node[1])
            for a in node[2]:
                calls_in(a, out)
        elif node[0] == "list":
            for a in node[1]:
                calls_in(a, out)
        else:
            for a in node[1:]:
                if isinstance(a, tuple):
                    calls_in(a, out)
    return out


def _num(v, node):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise Undefined("not a number: %r" % (v,))
    return v


def evaluate(node, ctx):
    """ctx provides .get(key), .threshold(name), .call(name, raw_args, evaluate)."""
    kind = node[0]
    if kind == "lit":
        return node[1]
    if kind == "key":
        return ctx.get(node[1])
    if kind == "thr":
        return ctx.threshold(node[1])
    if kind == "list":
        return [evaluate(a, ctx) for a in node[1]]
    if kind == "and":
        return bool(evaluate(node[1], ctx)) and bool(evaluate(node[2], ctx))
    if kind == "or":
        return bool(evaluate(node[1], ctx)) or bool(evaluate(node[2], ctx))
    if kind == "not":
        return not evaluate(node[1], ctx)
    if kind == "neg":
        return -_num(evaluate(node[1], ctx), node)
    if kind == "bin":
        a, b = _num(evaluate(node[2], ctx), node), _num(evaluate(node[3], ctx), node)
        op = node[1]
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if b == 0:
            raise Undefined("division by zero")
        return a / b
    if kind == "cmp":
        op, a, b = node[1], evaluate(node[2], ctx), evaluate(node[3], ctx)
        if op == "in":
            return a in b
        if op == "not in":
            return a not in b
        if op == "==":
            return a == b
        if op == "!=":
            return a != b
        if a is None or b is None:
            raise Undefined("comparison with null")
        return {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]
    if kind == "call":
        return ctx.call(node[1], node[2])
    raise ParseError("unknown node %r" % (kind,))
