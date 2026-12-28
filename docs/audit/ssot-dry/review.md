# SSOT / DRY review: one place per constant, one copy of each helper

Whole-repository audit of 2026-12-26, following the data-chain review
([`../data-chain/review.md`](../data-chain/review.md)). Six read-only passes, one per area (scorers;
intake, consistency, exams, descent; insights, write-up, profile store; visualizer and chart engines;
server, CI and Codespaces; renderer and UI). Every merged item was re-read and tested in the tree; of the open ones, 1, 5 and 6 were reproduced by the lead and the rest are as the passes reported them, with file and line. Vendored code (`modules/astrofait`) was not audited.

"Merged" means the refactor that came with this review removed the copy. "Open" means it is still in
the tree, with the reason.

## Merged

Checked by the module suites, the server suite (161 tests), `exams build --check`, the registry
rebuild (`items.json` unchanged), the four sample scenes (byte-identical before and after), the
Borderline fixture (identical output) and the renderer's headless check.

| # | Fact or helper | Was in | Now in |
| --- | --- | --- | --- |
| 1 | Exam → module map | `insights/engine.py` `EXAM_MODULE`, `resolver/fidelity.py` `_exam_module`, `uprofile/ingest.py` `_exam_modules` (three maps that disagreed) | `consistency.registry.exam_module` |
| 2 | Source factors (`in_app`, `transcribed`, …) | `aacs`, `qcae`, `soir`, `pas/wechsler` and `maps/clarity.json` | `maps/clarity.json`, read through `modules/mcobs.py` |
| 3 | Observation clock | six `_now()` copies in the scorers and `runner.now_iso` | `mcobs.now_iso` |
| 4 | RAADS-R cuts and maxima, QCAE ranges in Borderline | `borderline/data/params.json` | `raadsr/key.py`, `qcae/scoring.py` (filled in `borderline.scorer.load_params`) |
| 5 | SOI-R facet span and default form in Borderline | `borderline/feeds.py`, `params.json` `soir_default_scale` | `soir.scoring.facet_range`, `soir.config.PROPOSED` |
| 6 | RAADS-R and QCAE ranges in the resolver | `resolver/motion.py` (`lin(…, 10, 30)` …), `resolver/form.py` (`/ 117.0`) | `tables.key_ranges` (from the scorers) |
| 7 | Demographic enums | `consistency/scales.py` literals | `anima_animus.routing.ENUMS` |
| 8 | SOI-R facets and reverse key in the registry builder | `consistency/extract.py` | `soir.scoring.FACETS`, `REVERSED` |
| 9 | RAADS-R cut points in the ask-once note | `consistency/registry.py` text | built from `raadsr.key.CUT` |
| 10 | Vimshottari order and years, year length, Saturn phase names | `jyotish.py`, `descent/asof.py`, `insights/profile.py` | `jyotish/jyotish.py` (`SEQ`, `YR`, `SADE_SATI`, `DHAIYA`) |
| 11 | `to_date` | `descent/asof.py`, `insights/profile.py`, `resolver/fidelity.py` | `descent.asof.to_date` |
| 12 | Jyotish sign names in the resolver | `resolver/jy.py` | `jyotish.jyotish.SIGNS` |
| 13 | The birth-chart reading pair | `fidelity.CHART_READINGS` and `clarity.json` `shared_weight.modules` | `clarity.json` |
| 14 | PAS dimensions and poles | `pas/pasq.py`, `pas/supplement.py`, `borderline/feeds.py` | `pas/pasq.py` |
| 15 | Borderline item blocks, PASQ supplement blocks | the scorers and `server/examrunner/pipeline.py` | the scorers (`DRAFT_BLOCKS`, `BLOCKS`) |
| 16 | Current profile values `{key: value}` | `app._profile_values`, `Pipeline._values` | `ProfileStore.values` |
| 17 | `REPO`, the `HH:MM` pattern | three and two copies in `server/examrunner` | `examrunner.REPO`, `runner.TIME_RE` |
| 18 | `--post-types` parsing | `intake/adapters/feeds.py`, `journal.py` | `adapters/entries.post_types` |
| 19 | Rule groups; `f_comp` | `insights/keys.py` literal; a copy of `f_pole` | `engine.GROUPS`; `f_comp = f_pole` |
| 20 | `perpTo` | `renderer/geometry.js`, `renderer.js` (`perpTo3`) | `geometry.js` |
| 21 | Babylonian driver build in CI | built twice in the Codespaces step | once, by `post-create.sh` |

One change of behaviour comes with 1: `paibor` now maps to `borderline`. Before, a divergence
between a PAI-BOR item and another exam named the module "paibor" in the insight and write-up text,
and Da'at did not count it against Borderline. A PAI-BOR score with no divergences also lifts
Borderline's consistency component from 0.5 to 0.8, so its fidelity and clarity rise too (X31).

The "byte-identical" check held for the four sample scenes. After item 6, a value at the end of a
scale is written 1.0 where it was 1 (the same number; the renderer reads them alike). The
comparison with the old build allows it (X32).

## Open: a divergence that is live today

1. **Committed sample scenes are stale.** `modules/visualizer/renderer/scenes/*.scene.json` no longer
   match what the resolver makes from `visualizer/samples` and `visualizer/maps` (no `clarity.aacs`,
   old map hashes). CI resolves the samples to `/dev/null`, so nothing compares them; Pages
   regenerates them, the server, the prototype and `headless_check.cjs` read the committed files.
   Fix: regenerate with the commands in `pages.yml`, and have CI write to the committed paths and
   run `git diff --exit-code`. Not done here: it rewrites about 53,000 generated lines.
2. **`ui/prototype/js/data.js` is stale** against `build_data.py` (the sample has no `subject`
   block; insight fidelities differ). Same fix: regenerate and add a CI diff check.
3. **`ui/prototype/js/app.js` hand-copies clarity numbers** (`FID`, `TOTAL = 0.757`, weights `W`);
   the resolver gives 0.765 for the same sample. Fix: `build_data.py` emits them.
4. **Six `forms.json` rules never fire.** Rules 199-204 state a RAADS-R cut as `>= 31 (published
   cut)`; `Binder.evaluate` has no `>=` form and reads it as an option list. Owner's choice: delete
   the rules (no change in output) or make them fire (changes scenes).
5. **RAADS-R stamps `+00:00`, every other scorer `Z`** (`raadsr/scorer.py:36`, `:164`). The profile
   export orders `observed_at` as text. Left as it is because it changes a stored format.
6. **`ui/prototype/js/live.js` `MODULES` lacks `aacs` and `babylonian`**, so the clarity panel never
   lists them. Left: the panel says every listed module adds to emergence, and the AACS weight is 0
   until the owner sets it.
7. **`route6` in `app.js` and `anima_animus/routing.py` disagree** on step 1 (the demo asks partner
   presentation only for homosexual or bisexual; the scorer has no such gate). Which is right is the
   owner's call.
8. **Babylonian writing of Mercury**: `GU4.UD` in `maps/skybox.json`, `GU₄.UD` in `sphere.py` and
   `babylonian/data/gods.json`.
9. **Soul defaults in three places, four values apart** (`ui/prototype/js/soul.js` against
   `renderer.js` and `maps/style.json`: Eye-moon 16° against 40°, night dome opacity 0.6 against 0.4).
10. **`chart_sphere.py` parses UTC offsets itself** and differs from `jyotish.parse_tz` (rejects
    `UTC-8`, accepts `+99:00`). The server passes a stored UTC, so only the CLI meets it.
11. **`geonames_import` ignores `MC_DATA_DIR`** for its default `--db`, while `config.py` honours it.
12. **The "logging on" CI loop is a second suite list** and omits `intake`, `jyotish`, `exams` and
    `structure`.

## Open: identical today, no check guards them

13. Chart confidence: Babylonian `CONFIDENCE` in `babylonian/engine.py`, `uprofile/ingest.py` and
    `clarity.json`; the Jyotish formula `1 - 0.6 * min(1, u / 120)` in `ingest.py`, `export.py` and
    `clarity.json`.
14. Module reliabilities: `soir/observe.py` 0.83, `qcae/scoring.py` 0.80, `pas/wechsler.py` 0.80 and
    `FORM_FACTOR`, against `clarity.json`.
15. Config defaults written in the `Config` dataclass and again in `from_env`; the GeoNames URL a
    third time.
16. `start.sh` exports what `run.sh`, which it ends by running, exports again.
17. Sun, Moon and sidereal-time maths in `renderer.js` and `soul.js`; helpers shared by `app.js` and
    `live.js` (`esc`, `download`, `hop`, `sw`, the clarity word bands); the sign-in form twice in
    `live.html`; the armillary legend colours as literals.
18. Wechsler tables in `app.js` (`pasRead` also omits notes a and b); Wechsler form codes mapped in
    `pipeline.py` with a silent fallback to WAIS.
19. In the resolver: the stage spread in four files; the polarity span default `[1, 7]` in eight
    places with different clamping; combustion orbs in `skybox.json` and `metals.json`; the horizon
    formula in `jyotish.py` and `astrofait/sphere.py`; Jyotish and Akkadian sign tables in
    `sphere.py` and `dw2json.py` (both also run as plain scripts).
20. In intake: 12-hour clock conversion, UTC-offset parsing and epoch-unit detection, two to four
    copies each.
21. Smaller: the profile gate in `runner._path` and `script`; the birth field list three times in
    `put_birth`; AACS scale and item count (`aacs/scoring.py`, `scales.py` `aacs11`,
    `instruments/aacs.json`; a test guards the first pair); Jungian scale points in
    `anima_animus/scoring.py`; rule and template validation in `insights/keys.py` and
    `writeup/check.py`; the lexicon loader in three files; retake history in four scorers; rulings
    and schema paths per scorer.

## Checked and left

- `insights/expr.py` and `resolver/expr.py` are two languages (thresholds and `Missing` against
  ternaries, objects and null propagation; different rounding). Merging them is not a deletion.
- Generated copies that CI keeps in step: `consistency/registry/items.json`, `exams/defs/*.json`,
  `axes.json` against the clarity tables, `fidelity.MODULES` against `module_order` and `tree.json`.
- SQLite and PostgreSQL: one migration set rendered per dialect.
- `soir/norms.py` `mean_frac` has no caller.
- `server/Dockerfile` builds Astrolog only, not the Jyotish or Babylonian drivers.

## After the merge with pull request #8 (2026-12-26)

Pull request #8 rewrote several of the files this audit touched. Where the two met, #8's behaviour
was kept and the audit's changes were applied on top. What that changed in the lists above:

- **Superseded by #8.** The Borderline feed copies (`params.json` `soir_default_scale`, `raadsr`,
  the two QCAE ranges, `feeds.soir_span`) are gone: each signal is now read from its home module
  (`pas.signals`, `qcae.signals`, `raadsr.signals`).
- **Applied again on #8's code.** `mcobs.now_iso` in the Anima/Animus, QCAE and Borderline scorers;
  `exam_module` in `uprofile/ingest.py` and `resolver/fidelity.py`; the chart readings read from
  `shared_weight.modules`; `LORD_YEARS`, `LORD_ORDER`, `SADE_SATI`, `DHAIYA`, `YEAR_DAYS` and
  `to_date` in `insights/profile.py` read from `descent.asof`; `ProfileStore.values`; the block
  names in `pipeline.py` read from their scorers; `REPO` and `TIME_RE` in `app.py`.
- **Open again.** The Vimshottari table, year length and Saturn phase names are written in both
  `jyotish/jyotish.py` (the engine) and `jyotish/readings.py` (#8's as-of reader). `readings.py` is
  also loaded as a plain file when the engine runs as a script, so it cannot import the engine.
