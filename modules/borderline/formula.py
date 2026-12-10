"""The coordinate formula: a data file, evaluated over the scorer's components.

Two kinds are understood (docs/modules/borderline-scorer.md section 5):

  weighted_mean  {"terms": [{"component", "weight"}], "missing": "renormalise" | "zero",
                  "adjustments": [{"component", "op": "discount", "factor"}]}
  expression     {"expression": "0.5*dsm_mean + 0.5*get('features_weighted', 0)"}

Both may carry "range": [min, max]; the 0-1 result is mapped linearly onto it.
"""
import ast
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FORMULA = os.path.join(HERE, "data", "coordinate.default.json")

KINDS = ("weighted_mean", "expression")


class FormulaError(ValueError):
    pass


def load(path=DEFAULT_FORMULA):
    with open(path, encoding="utf-8") as f:
        return validate(json.load(f))


def validate(spec):
    if not isinstance(spec, dict):
        raise FormulaError("formula must be an object")
    kind = spec.get("kind", "weighted_mean")
    if kind not in KINDS:
        raise FormulaError("unknown formula kind %r" % kind)
    rng = spec.get("range", [0, 1])
    if not (isinstance(rng, list) and len(rng) == 2 and all(isinstance(x, (int, float)) for x in rng)
            and rng[0] < rng[1]):
        raise FormulaError("range must be [min, max] with min < max")
    if kind == "weighted_mean":
        terms = spec.get("terms")
        if not terms:
            raise FormulaError("weighted_mean needs terms")
        for t in terms:
            if not isinstance(t.get("component"), str) or not isinstance(t.get("weight"), (int, float)):
                raise FormulaError("each term needs component and numeric weight: %r" % t)
        if spec.get("missing", "renormalise") not in ("renormalise", "zero"):
            raise FormulaError("missing must be renormalise or zero")
        for a in spec.get("adjustments", []):
            if a.get("op") != "discount" or not isinstance(a.get("factor"), (int, float)):
                raise FormulaError("adjustment must be {component, op: discount, factor}: %r" % a)
    else:
        if not isinstance(spec.get("expression"), str):
            raise FormulaError("expression formula needs an expression string")
        _check_expr(ast.parse(spec["expression"], mode="eval"))
    return spec


def components_used(spec):
    if spec.get("kind", "weighted_mean") == "weighted_mean":
        names = [t["component"] for t in spec["terms"]]
        names += [a["component"] for a in spec.get("adjustments", [])]
        return names
    tree = ast.parse(spec["expression"], mode="eval")
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id not in _FUNCS:
            out.append(node.id)
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "get"
                and node.args and isinstance(node.args[0], ast.Constant)):
            out.append(node.args[0].value)
    return out


def _clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def _logistic(x, center=0.5, slope=10.0):
    return 1.0 / (1.0 + math.exp(-slope * (x - center)))


_FUNCS = {"min": min, "max": max, "abs": abs, "clamp": _clamp, "logistic": _logistic, "sqrt": math.sqrt}
_ALLOWED = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Call, ast.Name, ast.Load, ast.Constant,
            ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.IfExp, ast.Compare,
            ast.Gt, ast.GtE, ast.Lt, ast.LtE, ast.BoolOp, ast.And, ast.Or)


def _check_expr(tree):
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED):
            raise FormulaError("expression element not allowed: %s" % type(node).__name__)
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in set(_FUNCS) | {"get"}:
                raise FormulaError("function not allowed in expression")


def _eval_expr(text, comps):
    tree = ast.parse(text, mode="eval")
    _check_expr(tree)
    missing = []

    def get(name, default=None):
        v = comps.get(name)
        return default if v is None else v

    env = dict(_FUNCS, get=get)

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.Name):
            if n.id in env:
                return env[n.id]
            v = comps.get(n.id)
            if v is None:
                missing.append(n.id)
                raise _Missing()
            return v
        if isinstance(n, ast.UnaryOp):
            v = ev(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            op = type(n.op)
            return {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b,
                    ast.Div: lambda: a / b, ast.Pow: lambda: a ** b}[op]()
        if isinstance(n, ast.Call):
            return env[n.func.id](*[ev(x) for x in n.args])
        if isinstance(n, ast.IfExp):
            return ev(n.body) if ev(n.test) else ev(n.orelse)
        if isinstance(n, ast.Compare):
            left = ev(n.left)
            for op, right in zip(n.ops, n.comparators):
                r = ev(right)
                ok = {ast.Gt: left > r, ast.GtE: left >= r, ast.Lt: left < r, ast.LtE: left <= r}[type(op)]
                if not ok:
                    return False
                left = r
            return True
        if isinstance(n, ast.BoolOp):
            vals = [ev(x) for x in n.values]
            return all(vals) if isinstance(n.op, ast.And) else any(vals)
        raise FormulaError("cannot evaluate %s" % type(n).__name__)

    try:
        return ev(tree), missing
    except _Missing:
        return None, missing


class _Missing(Exception):
    pass


def evaluate(spec, comps):
    """Return (coordinate in spec range or None, detail dict)."""
    kind = spec.get("kind", "weighted_mean")
    lo, hi = spec.get("range", [0, 1])
    detail = {"kind": kind, "range": [lo, hi]}
    if kind == "weighted_mean":
        total_w = sum(abs(t["weight"]) for t in spec["terms"])
        num = den = 0.0
        used, absent = [], []
        for t in spec["terms"]:
            v = comps.get(t["component"])
            if v is None:
                absent.append(t["component"])
                if spec.get("missing", "renormalise") == "zero":
                    den += t["weight"]
                continue
            num += t["weight"] * v
            den += t["weight"]
            used.append(t["component"])
        detail.update(used=used, absent=absent,
                      coverage=round(sum(abs(t["weight"]) for t in spec["terms"] if t["component"] in used)
                                     / total_w, 4) if total_w else 0.0)
        if not used or den == 0:
            return None, detail
        x = num / den
        applied = []
        for a in spec.get("adjustments", []):
            v = comps.get(a["component"])
            if v is not None:
                x *= (1.0 - a["factor"] * v)
                applied.append(a["component"])
        detail["adjustments_applied"] = applied
    else:
        x, missing = _eval_expr(spec["expression"], comps)
        names = sorted(set(components_used(spec)))
        present = [n for n in names if comps.get(n) is not None]
        detail.update(used=present, absent=[n for n in names if n not in present],
                      coverage=round(len(present) / len(names), 4) if names else 1.0)
        if x is None:
            return None, detail
        x = float(x)
    x = _clamp(x)
    return lo + (hi - lo) * x, detail
