"""Structured logging for every place data is transformed (docs/modules/logging.md).

One JSON object per line, on the standard library `logging` module, under the logger "mc".
A record carries: ts, level, run_id, stage, in / out (keys and counts, never values), duration_ms,
warnings, and error when the stage raised. Values (answers, names, places) are left out unless
MC_LOG_DEBUG is on.

    import mclog

    @mclog.traced("qcae.score")                 # summarises the first argument and the return value
    def score(responses, ...): ...

    with mclog.stage("pipeline.consistency", session=sid) as st:
        ...
        st.out(result); st.warn("...")

    mclog.call("resolver.sky", sky.run, ctx)    # one step, timed

    with mclog.run("xs-123"):                   # every record inside carries this run id
        ...

Environment: MC_LOG_LEVEL (default WARNING; the server's `serve` uses INFO when unset),
MC_LOG_FILE (a path, `stderr` (default) or `stdout`), MC_LOG_DEBUG (1: include values, truncated).
Logging never changes what a function returns: summaries are built only when the record will be
emitted, and an error inside the logger is swallowed.
"""
import contextlib
import contextvars
import functools
import json
import logging
import os
import re
import secrets
import sys
import time

LOGGER = "mc"
DEBUG, INFO, WARNING = logging.DEBUG, logging.INFO, logging.WARNING
MAX_KEYS = 40
MAX_VALUE_CHARS = 2000
_run = contextvars.ContextVar("mc_run_id", default=None)
_parent = contextvars.ContextVar("mc_parent_id", default=None)
_PROCESS_RUN = "proc-" + secrets.token_hex(4)
_configured = False
_QUOTED = re.compile(r"(['\"]).*?\1")
_FREE = re.compile(r"\s|@")


# ---- configuration -------------------------------------------------------------------------------
class JSONFormatter(logging.Formatter):
    def format(self, record):
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(record.created)) + ".%03dZ" % record.msecs,
               "level": record.levelname, "logger": record.name}
        data = getattr(record, "mc", None)
        if data:
            rec.update(data)
        else:
            rec["msg"] = record.getMessage()
        if record.exc_info and debug():
            rec["traceback"] = self.formatException(record.exc_info)
        return json.dumps(rec, ensure_ascii=False, default=str, sort_keys=False)


def debug():
    return os.environ.get("MC_LOG_DEBUG", "").strip().lower() in ("1", "true", "yes", "on")


def configure(level=None, dest=None, force=False):
    """Attach the JSON-lines handler to the "mc" logger. Called on first use; the server calls it
    with level INFO when MC_LOG_LEVEL is unset."""
    global _configured
    if _configured and not force:
        return logging.getLogger(LOGGER)
    lg = logging.getLogger(LOGGER)
    for h in list(lg.handlers):
        if getattr(h, "_mc", False):
            lg.removeHandler(h)
            if isinstance(h, logging.FileHandler):
                h.close()
    level = os.environ.get("MC_LOG_LEVEL") or level or "WARNING"
    dest = os.environ.get("MC_LOG_FILE") or dest or "stderr"
    if dest == "stderr":
        h = logging.StreamHandler(sys.stderr)
    elif dest == "stdout":
        h = logging.StreamHandler(sys.stdout)
    else:
        os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
        h = logging.FileHandler(dest, encoding="utf-8")
    h._mc = True
    h.setFormatter(JSONFormatter())
    lg.addHandler(h)
    lg.setLevel(getattr(logging, str(level).upper(), logging.WARNING))
    lg.propagate = False
    _configured = True
    return lg


def get(name=None):
    configure()
    return logging.getLogger(LOGGER + ("." + name if name else ""))


def enabled(level=logging.INFO, name=None):
    return get(name).isEnabledFor(level)


# ---- run ids -------------------------------------------------------------------------------------
def new_id(prefix="run"):
    return "%s-%s" % (prefix, secrets.token_hex(6))


def run_id():
    return _run.get() or _PROCESS_RUN


@contextlib.contextmanager
def run(rid=None):
    """Records inside carry run_id = rid, and parent_id = the enclosing run (a request around a
    pipeline run) when there is one."""
    ptok = _parent.set(_run.get())
    tok = _run.set(rid or new_id())
    try:
        yield _run.get()
    finally:
        _run.reset(tok)
        _parent.reset(ptok)


# ---- summaries: keys and counts, never values ----------------------------------------------------
def summarise(obj):
    try:
        return _summary(obj)
    except Exception:  # a summary must never break the caller
        return {"type": type(obj).__name__}


def _summary(obj):
    if obj is None:
        return None
    if isinstance(obj, dict):
        s = {"type": "dict", "n": len(obj)}
        keys = sorted(str(k) for k in obj)
        if not debug():  # free-text keys (a person's name, a phrase) are withheld; ids and dotted keys stay
            held = [k for k in keys if _FREE.search(k) or len(k) > 80]
            if held:
                keys = [k for k in keys if k not in held]
                s["keys_withheld"] = len(held)
        s["keys"] = keys[:MAX_KEYS] + (["…+%d" % (len(keys) - MAX_KEYS)] if len(keys) > MAX_KEYS else [])
        if isinstance(obj.get("values"), dict):
            s["values_n"] = len(obj["values"])
        if isinstance(obj.get("summary"), dict) and all(isinstance(v, (int, float)) for v in obj["summary"].values()):
            s["summary"] = obj["summary"]
        if isinstance(obj.get("sections"), list):
            s["sections_n"] = len(obj["sections"])
        w = obj.get("warnings")
        if isinstance(w, list):
            s["warnings_n"] = len(w)
    elif isinstance(obj, (list, tuple, set, frozenset)):
        s = {"type": type(obj).__name__, "n": len(obj)}
    elif isinstance(obj, str):
        s = {"type": "str", "len": len(obj)}
    elif isinstance(obj, (bytes, bytearray)):
        s = {"type": "bytes", "len": len(obj)}
    elif isinstance(obj, (bool, int, float)):
        s = {"type": type(obj).__name__}
    else:
        s = {"type": type(obj).__name__}
    if debug():
        s["value"] = _value(obj)
    return s


def _value(obj):
    try:
        t = json.dumps(obj, ensure_ascii=False, default=str, sort_keys=True)
    except Exception:
        t = repr(obj)
    return t if len(t) <= MAX_VALUE_CHARS else t[:MAX_VALUE_CHARS] + "…"


def scrub(msg):
    """A warning message, with quoted text (which may echo an answer) removed unless debug is on."""
    msg = str(msg)
    if debug():
        return msg[:500]
    return _QUOTED.sub("'…'", msg)[:300]


def _warnings_of(obj):
    w = obj.get("warnings") if isinstance(obj, dict) else None
    if isinstance(w, list):
        return [scrub(x if isinstance(x, str) else json.dumps(x, default=str)) for x in w[:10]]
    return []


# ---- emitting -----------------------------------------------------------------------------------
def emit(stage, level=logging.INFO, **fields):
    try:
        lg = get(stage.split(".", 1)[0])
        if not lg.isEnabledFor(level):
            return
        rec = {"run_id": fields.pop("run_id", None) or run_id(), "parent_id": _parent.get(), "stage": stage}
        if rec["parent_id"] is None:
            del rec["parent_id"]
        rec.update({k: v for k, v in fields.items() if v is not None and v != []})
        lg.log(level, stage, extra={"mc": rec})
    except Exception:
        pass


class Stage:
    def __init__(self, name, fields):
        self.name, self.fields = name, fields
        self.warnings, self._out, self._has_out = [], None, False

    def inp(self, obj):
        self.fields["in"] = summarise(obj)

    def out(self, obj):
        self._out, self._has_out = summarise(obj), True
        self.warnings.extend(_warnings_of(obj))

    def set(self, **kw):
        self.fields.update(kw)

    def warn(self, msg):
        self.warnings.append(scrub(msg))


class _Null:
    def inp(self, obj): pass
    def out(self, obj): pass
    def set(self, **kw): pass
    def warn(self, msg): pass


@contextlib.contextmanager
def stage(name, inp=None, level=logging.INFO, **fields):
    """Time a block and emit one record for it, at `level` (INFO; DEBUG for per-item steps). Records
    nothing (and summarises nothing) below the configured level, except an error, emitted at WARNING."""
    on = enabled(level, name.split(".", 1)[0])
    st = Stage(name, dict(fields)) if on else _Null()
    if on and inp is not None:
        st.inp(inp)
    t0 = time.perf_counter()
    try:
        yield st
    except BaseException as e:
        if not isinstance(e, (GeneratorExit, KeyboardInterrupt)):
            f = dict(st.fields) if on else dict(fields)
            f.update(duration_ms=_ms(t0), error="%s: %s" % (type(e).__name__, scrub(e)),
                     warnings=st.warnings if on else None)
            emit(name, logging.WARNING, **f)
        raise
    if on:
        f = dict(st.fields)
        if st._has_out:
            f["out"] = st._out
        f["duration_ms"], f["warnings"] = _ms(t0), st.warnings
        emit(name, level, **f)


def _ms(t0):
    return round((time.perf_counter() - t0) * 1000, 2)


def traced(name, arg=0, out=None, inp=None, level=logging.INFO):
    """Decorator: one record per call. `arg`: the positional index or keyword name summarised as the
    input; `inp(args, kwargs)` / `out(result)`: custom summaries (keys and counts only)."""
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            if not enabled(level, name.split(".", 1)[0]):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    emit(name, logging.WARNING, error="%s: %s" % (type(e).__name__, scrub(e)))
                    raise
            with stage(name, level=level) as st:
                try:
                    if inp is not None:
                        st.set(**{"in": inp(args, kwargs)})
                    elif isinstance(arg, int) and len(args) > arg:
                        st.inp(args[arg])
                    elif isinstance(arg, str) and arg in kwargs:
                        st.inp(kwargs[arg])
                except Exception:
                    pass
                res = fn(*args, **kwargs)
                try:
                    if out is not None:
                        st.set(out=out(res))
                        st.warnings.extend(_warnings_of(res))
                    else:
                        st.out(res)
                except Exception:
                    pass
                return res
        return wrapper
    return deco


def call(name, fn, *args, _after=None, **kwargs):
    """Run one step under a stage record: mclog.call("resolver.sky", sky.run, ctx, _after=lambda: ...).
    The input summary is the first argument when it is a dict or list; the output summary is the
    return value, or `_after()` when the step returns nothing (it changed an object in place)."""
    with stage(name) as st:
        if args and isinstance(args[0], (dict, list)):
            st.inp(args[0])
        res = fn(*args, **kwargs)
        try:
            if res is not None:
                st.out(res)
            elif _after is not None and not isinstance(st, _Null):
                st.out(_after())
        except Exception:
            pass
        return res
