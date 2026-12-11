# Logging (modules/mclog.py)

Structured logs at every place data is transformed. Status: proposed.

One shared helper, `modules/mclog.py`, on the standard library `logging` module (logger `mc`).
Each record is one JSON object on one line.

## 1. A record

```json
{"ts": "2026-12-10T17:04:54.250Z", "level": "INFO", "logger": "mc.pipeline",
 "run_id": "xs-PUty9PMAKHapf0_I", "parent_id": "req-d4801ac5840b", "stage": "pipeline.run",
 "subject": "u-1bf4591a6756ebad", "in": {"type": "dict", "n": 2, "keys": ["qcae", "soir"]},
 "out": {"scored": ["qcae", "soir"], "not_scored": []}, "duration_ms": 43.44}
```

| Field | Meaning |
|---|---|
| `run_id` | the run the record belongs to: `req-…` for one HTTP request, the exam session id `xs-…` inside the pipeline, `proc-…` (one per process) for a CLI run |
| `parent_id` | the enclosing run, when a run sits inside another (a pipeline run inside a request) |
| `stage` | what ran, `<area>.<step>` (table below) |
| `in`, `out` | summaries: type, count (`n`, `len`), sorted key names (at most 40), `values_n` for a block with `values`, an insights `summary`, `sections_n`, `warnings_n` |
| `duration_ms` | wall time of the stage |
| `warnings` | warning messages the stage returned or raised (quoted text replaced by `'…'`) |
| `error` | `Type: message` when the stage raised (the record is then at WARNING); the exception still propagates |

Stages may add their own fields: `server.request` has `method`, `route` (the route pattern, not
the path with its ids), `status`, `query_keys`, `subject`; `server.auth.owner` has `outcome`.

## 2. What is kept out

By default a record holds no values: no answers, no free text, no name, address, place, date of
birth or phone number, no passphrase or token. Summaries carry key names and counts only, and key
names with a space or an `@` (a person's name or an e-mail used as a key) are withheld and counted
in `keys_withheld`. Warning and error messages have quoted text removed.

`MC_LOG_DEBUG=1` adds `value` (the JSON of the input or output, cut at 2000 characters) to each
summary, the full warning text, and tracebacks. For local debugging only.

## 3. Configuration (environment)

| Variable | Default | Meaning |
|---|---|---|
| `MC_LOG_LEVEL` | `WARNING`; `INFO` for `python -m examrunner serve` | `DEBUG` adds the per-overlap consistency steps; `INFO` every stage; `WARNING` only errors |
| `MC_LOG_FILE` | `stderr` | a file path (appended), `stderr` or `stdout`. `stdout` mixes with CLI output: use it only for the server |
| `MC_LOG_DEBUG` | off | `1`: include values (section 2) |

Below the configured level nothing is summarised: the wrapped function runs as it would without
logging. Logging never changes a result; an error inside the logger is swallowed.

## 4. Stages

| Area | Stages | Where |
|---|---|---|
| Intake (Hod) | `intake.parse`, `intake.normalize`, `intake.normalize.apply`, `intake.normalize.resolve`, `intake.flag`, `intake.flag.mine`, `intake.synth`, `intake.export` | `intake/store.py` `ingest`, `actors.py`, `flags.py`, `synth.py`, `export.py` |
| Scorers | `qcae.score`, `raadsr.score`, `soir.score`, `pas.score`, `pas.supplement`, `anima_animus.score`, `borderline.score`, `jyotish.chart`, `babylonian.chart` | each scorer's entry point |
| Consistency (Da'at) | `consistency.plan`, `consistency.check` (with `derived`, `compared`, `flagged`, `skipped`), `consistency.derive` and `consistency.compare` (one per overlap, DEBUG), `consistency.explain` | `consistency/plan.py`, `check.py` |
| Profile | `profile.ingest`, `profile.export` | `profile/uprofile/ingest.py`, `export.py` |
| Descent | `descent.relay` (Tiferet), `descent.gather` (Yesod), `descent.descend` | `descent/gather.py` |
| Resolver | `resolver.resolve`, and its steps `resolver.bind`, `resolver.clarity_main`, `resolver.descend`, `resolver.sky`, `resolver.metal`, `resolver.form`, `resolver.motion`, `resolver.familiar`, `resolver.clarity_compose`, `resolver.style` (each step's `out` is the namespace it wrote) | `visualizer/resolver/resolve.py` |
| Chart sphere (AstroFAIT) | `astrofait.sphere`: `status` (computed, cached, failed, no birth time, no birth place, not run), `duration_ms`, and on failure the error at WARNING; never the birth data | `visualizer/astrofait/chart_sphere.py` |
| Insights | `insights.run`: rules, fired, shown, skipped, blocked, per group, unlock count | `insights/engine.py` |
| Write-up | `writeup.build`, `writeup.render.md`, `writeup.render.html` | `writeup/engine.py`, `render.py` |
| Server | `server.start`, `server.request`, `server.auth.owner`, `pipeline.run`, `pipeline.consistency`, `pipeline.score.<module>`, `pipeline.birth`, `pipeline.explain` | `server/examrunner/` |

## 5. Using it

```python
import mclog

@mclog.traced("qcae.score")                 # summarises argument 0 and the return value
def score(responses, ...): ...

@mclog.traced("consistency.check", arg=1, out=lambda r: {"flagged": r["values"]["consistency.count"]})
def run(registry, raw_responses, now=None): ...

with mclog.run(session_id), mclog.stage("pipeline.run", inp=answers) as st:
    ...; st.set(out={...}); st.warn("...")

mclog.call("resolver.sky", sky.run, ctx, _after=lambda: ctx.scene.get("sky"))
```

Modules under `modules/` import `mclog` directly; `uprofile` (run from `modules/profile`) and the
Jyotish engine (runnable as a script) fall back to adding `modules/` to `sys.path`.

## 6. Tests

`server/tests/test_logging.py` (the helper: records, summaries, withheld keys, debug, errors,
levels, files) and `server/tests/test_e2e.py` `LiveUI.test_4_logs` (a full run over HTTP: the
stages are present, each record has a run id and a duration, and no answer, place, date of birth,
explanation or passphrase appears). Every module suite also passes with `MC_LOG_LEVEL=INFO`.
