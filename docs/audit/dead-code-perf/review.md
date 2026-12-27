# Dead code and speed audit

Scope: first-party Python under `modules/`, `server/`, `tools/`, and the JS under
`modules/visualizer/renderer/` and `ui/prototype/js/`. Method: `vulture` and `pyflakes` for
candidates, then every candidate searched by name across code, tests, rule and template JSON, CI
files and docs. `cProfile` on the server answer path and on gather, insights, write-up and scene
resolve.

## Speed

| What | Before | After |
|---|---|---|
| `server/tests/test_pipeline.py` (673 requests, 631 answers) | 14.1 s | 6.6 s |
| Whole server suite (161 tests) | 121 s | 89 s |
| One answer request, profiled | about 31 ms | about 13 ms |

Two causes, both on every exam answer:

1. **The profile store was migrated and re-synced on every open.** `ProfileStore.open` built a
   `Store`, which ran the migrations check, upserted every station, module, axis and alias from
   `axes.json`, and dropped and rebuilt the generated views. That was 7.6 s of the 22 s profiled
   run. Now it happens once per store file per process (`Store(path, sync=False)` afterwards). The
   key is the file's inode, so a store file that is deleted or replaced under a running server is
   synced again.
2. **The session's frozen sequence was parsed from JSON up to four times per answer.** It never
   changes after the session is created. `runner._sequence` now parses each stored text once
   (`lru_cache`, 64 sessions). The server suite was run with a wrapper that compared every cached
   read (10,593 of them) against a fresh parse: none had been mutated.

Not changed, with the reason:

- Gather, insights, write-up and scene resolve take 6, 9, 6 and 40 ms for the full sample. About
  11 ms of that is re-reading rule, lexicon and template JSON on each call. Caching it would stop
  an edit to those files reaching a running server, which is a behaviour change. Since then
  (2026-12-26, efficiency step 1) these files are read once per change of the file: each is kept
  with its modification time and size, so an edit still reaches a running server on the next call.
- `Registry.__init__` (2 ms per open) is still run per open. The registry is mutated by
  auto-registration, so sharing one needs more care than it is worth here. `axes.json` is, since
  efficiency step 1, read once per change of the file.
- `resolver/engine.py` `_json_safe` is 22 ms of a scene resolve; it shapes the `explain` output.

## Dead code removed

No caller anywhere (code, tests, rules, templates, docs):

| Removed | Where |
|---|---|
| `OPPOSITE` | `anima_animus/routing.py` |
| `_item_options` | `exams/build.py` |
| `USER_FIELDS` | `insights/keys.py` |
| `LOG_FIELDS` | `intake/store.py` |
| `_is_pasqc` | `pas/supplement.py` |
| `is_url` | `profile/uprofile/adapter.py` |
| `OBS_ORDER` | `profile/uprofile/export.py` |
| `mean_frac` (and the `TOP` import it alone used) | `soir/norms.py` |
| `DEM_VAR` | `visualizer/resolver/motion.py` |
| `obj_runs` | `visualizer/astrofait/dw2json.py` |
| `Pipeline.clear_jyotish` | `server/examrunner/pipeline.py` |
| `fmt` | `ui/prototype/js/app.js` |
| Unused imports | `anima_animus/scorer.py` (`TMF`), `consistency/registry.py` (`os`), `intake/adapters/feeds.py` (`re`), `intake/adapters/smsxml.py` (`os`), `uprofile/ingest.py` (`RegistryError`), `resolver/form.py` (`jy`), `examrunner/app.py` (`NotFound`) |

## Unused but left in place

| Item | Why it stays |
|---|---|
| `f_pfrac`, `f_div_items`, `f_second_exam`, `f_raads` in `insights/engine.py` | No rule or template calls them, but they are documented functions of the rule language (`docs/modules/insights.md`, `docs/modules/writeup.md`). |
| `Store.key_station` | Documented API in `docs/modules/profile.md`. |
| `adapters.iter_files` | `docs/index/intake-journal.md` says it is kept for its old signature. |
| `TABLES` in `examrunner/db.py` | Read by nothing; a plan in `docs/research/daily-practice/progression.md` builds on it. |
| `aacs.scoring.load_form`, `Context._soir_norm_sex`, `expr.all_keys`, `raadsr.key.OPTIONS` | Used only by tests. |
| `Route` in `descent/gather.py` | A type alias used as documentation. |
| Unused parameters (`asts`, `skip_unparsed`) | Part of function signatures. |
| `pid5bf.ampd_axes` in `borderline/data/params.json` | Data, read by no code. |

## Checks

Every module suite, `insights check`, `writeup check`, `exams validate`, `exams build --check`,
the structure audit and the server suite pass. Scene, insights result and write-up for all four
samples under `visualizer/samples/` are byte-identical before and after (1.7 MB compared).
