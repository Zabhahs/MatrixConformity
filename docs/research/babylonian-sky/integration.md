# Babylonian sky backup: integration map (read-only survey)

Repo: `/home/user/MatrixConformity`, branch `claude/sleepy-euler-ojozya`. Task source: `TODO.md:153-169` (§6). Ground rule (`CLAUDE.md`): no rules, guardrails, restrictions, disclaimers or policy constraints unless the owner ordained them. The TODO itself ordains: real tradition-grounded reading, station Chokhmah, lower confidence, feeds skybox / familiar / insights, replaced by a later Jyotish reading, built in `modules/` with CI. Nothing beyond that (for example "for entertainment only" text, extra refusal paths) should be added without asking.

---

## 1. Jyotish engine, driver, stub, tests, CI

### 1.1 `modules/jyotish/jyotish.py` (218 lines, stdlib only)
- `chart(name, utc, lat, lon, local, run, now)` at `:57`, decorated `@mclog.traced("jyotish.chart", arg=None)`. `run` is a callable `run(*args) -> stdout` that wraps the driver, so the computation is decoupled from the binary (tests inject the stub through `--drv`).
- Driver contract it consumes: `run("pos", f"{jd(utc):.6f}", lat, lon)` gives 5-column lines; it refuses old 4-column output (`:65-66`, "rebuild it with build.sh"). It asserts `pos["Moon"][3] & 2` (Swiss Ephemeris files, not Moshier) at `:67`. The angles `MC RAMC Obliquity Ayanamsa` are popped out (`ANGLES`, `:32`).
- Reusable helpers for a new engine: `jd()`/`dt()` (`:23-24`), `horizon(lon, beta, ayanamsa, obliquity, ramc, lat)` (`:33`), `frame(asc, mc, ramc, obliquity, ayanamsa, lat)` (`:44`), `parse_tz` (`:131`), `resolve_local` (`:142`). `server/examrunner/birthtime.py:27` imports `parse_tz, resolve_local` from here.
- Output: full JSON plus `out["profile"]` (`:116-124`), which maps to `jyotish.*` keys. Positions use `SIGNS` (Sanskrit) and `NAKS` (27 nakshatras), with Lahiri hardcoded in the output (`"ayanamsa": "Lahiri"`, `:61`).
- CLI `main(argv)` (`:158`): `--local "YYYY-MM-DD HH:MM"`, `--tz`, `--lat`, `--lon` are all `required=True` (`:164-169`). There is no partial-input mode, and the module has no `__main__.py` (it runs as `python3 jyotish.py`, imported as `jyotish.jyotish`).

### 1.2 `modules/jyotish/drv.cpp` (56 lines) and `build.sh`
- Commands: `drv EPHEPATH pos JDUT LAT LON` and `drv EPHEPATH sat JD0 JD1 STEP` (`:11`, `:21`). Exactly 6 argv.
- **Ayanamsa is hardcoded:** `swe_set_sid_mode(SE_SIDM_LAHIRI, 0, 0)` (`:26`). `fl = SEFLG_SWIEPH | SEFLG_SIDEREAL | SEFLG_SPEED` (`:27`). `pos` prints 9 bodies (Sun..Saturn, RahuMean, RahuTrue) and then Asc, MC, RAMC, Obliquity, Ayanamsa (`:30-44`), with whole-sign houses (`'W'`).
- Babylonian sidereal modes are available in the bundled headers (`modules/astrofait/swephexp.h:238-276`): `SE_SIDM_FAGAN_BRADLEY 0`, `SE_SIDM_BABYL_KUGLER1..3 9-11`, `SE_SIDM_BABYL_HUBER 12`, `SE_SIDM_BABYL_ETPSC 13`, `SE_SIDM_ALDEBARAN_15TAU 14`, `SE_SIDM_BABYL_BRITTON 38`. A new engine needs one of these: a new driver command, an extra argument, or a second driver. Every option changes `drv.cpp`, the stub and the fixtures.
- `build.sh:68-69` compiles `swecl swedate swehouse swejpl swemmoon swemplan sweph swephlib`. **No `swehel` (heliacal) source exists in `modules/astrofait`**, so `swe_heliacal_ut` is unavailable. Eclipse functions are in `swecl.cpp`. The `.se1` files present are `sepl_18`, `semo_18` and `seas_18` (1800-2400 CE) plus a few asteroid files.
- `stub/astrolog.h` is a 7-line shim (`#define SWISS`) that `build.sh` copies.

### 1.3 Stub driver: `stub/drv_stub.py` and `stub/fixtures.json`
- Same CLI as `drv.cpp`. `EPHEPATH` is ignored.
- `fixtures.json` = `{"_about", "pos": [...], "sat": {jd0, step_days, lon[]}}` (41 KB, one line).
  - `pos[]` entries: `{"chart": "<label>", "jd": "2447893.333333" (string, as the engine formats it), "lat", "lon", "lines": [...]}`. Three charts are recorded: Seattle 1990-01-01 12:00, Sydney 1985-07-13 06:30, Mumbai 2001-03-21 18:45.
  - **Keying:** `abs(float(c["jd"]) - jd) < 1e-5 and abs(c["lat"]-lat) < 1e-9 and abs(c["lon"]-lon) < 1e-9` (`drv_stub.py:117`). An unrecorded chart prints `ERR the stub has no recorded chart ...` and exits 1 (`:119-121`).
  - `sat`: Saturn sidereal longitude every 10 days from JD 2445700.0, 5131 samples, linearly interpolated (`saturn()`, `:98-105`). This is **Lahiri** Saturn only.
- So a new engine can be tested in CI without g++ only if (a) its driver calls exactly match recorded `(jd, lat, lon)` triples, and (b) the recorded lines come from the same sidereal mode. A Babylonian mode, or extra commands (for example the Moon/planets sampled over a day, or `lat=0 lon=0` for date-only), requires **new recorded entries** made with a real build. The `RealDriver` test (`tests/test_jyotish.py:138-145`) replays every `pos` fixture against `build/drv` when it exists, so new fixtures are checked in the Codespaces CI step.

### 1.4 `tests/test_jyotish.py` (166 lines)
- Run from `modules/`: `python -m unittest discover -s jyotish/tests -t . -v` (`:5`). It imports `from jyotish.jyotish import horizon, main` (`:12`).
- Pattern: `main(["--ephe","unused","--drv",STUB,"--asof","2026-12-10", *CHARTS[name]])` with stdout redirected, cached (`:27-31`).
- Asserts against Astrolog 7.80 listings (`-v`, `-Z`) to the arcminute (`:44-71`, `:92-97`), checks profile positions against `profile.schema.json $defs/position` (`:115-121`), refuses the old driver format (`:123-131`), skips `RealDriver` unless `build/drv` exists (`:138`), checks the stub's unrecorded-chart failure (`:149-152`), and checks the CLI `--out` JSON (`:154-162`).

### 1.5 CI and Codespaces
- `.github/workflows/ci.yml`: Python 3.12 (`:15`) and `pip install jsonschema` (`:16`).
  - "Jyotish engine tests (stub driver)" (`:72-74`).
  - Server tests use the stub (`:98-102`).
  - Resolver runs `sample_jyotish_only.json` explicitly (`:108`).
  - "Visualizer samples against schema" globs `modules/visualizer/samples/*.json` (`:31-39`), so a new sample is validated automatically.
  - "JSON files parse" covers `modules/**/*.json` (`:40-47`).
  - The "Logging on" loop lists module test dirs explicitly (`:142`), and **jyotish is not in it**.
  - Last step (`:170-176`): `MC_DATA_DIR=... bash .devcontainer/post-create.sh`, then reruns the jyotish tests **with the real driver** built.
- `.devcontainer/post-create.sh:27-36` installs g++, checks `sepl_18.se1`/`semo_18.se1`, runs `modules/jyotish/build.sh`, and runs a smoke chart (Seattle). `server/run.sh:17-24` builds the driver if missing and exports `MC_JYOTISH_DRV`/`MC_JYOTISH_EPHE`.

---

## 2. Profile keys, station, confidence

### 2.1 Schema: `modules/visualizer/schema/profile.schema.json` (1605 lines)
- `properties.modules` has `additionalProperties: false` (`:43`), so **a new namespace needs its own block** (as `jyotish` has at `:46-245`). The jyotish block itself has `values.additionalProperties: false` (`:213`): every value key is enumerated.
- Value enums are Jyotish-specific: lagna and moon_sign use the 12 Sanskrit signs (`:61-92`), `janma_nakshatra` the 27 (`:93-123`), and `jyotish.positions.*` use `$ref: #/$defs/position` (`:124-156`). `$defs/position` (`:1407-1466`) **requires `nakshatra` and `pada`** with `additionalProperties: false`.
- `$defs/observation` (`:1292-1355`) requires `observed_at`, `confidence` (0..1) and `retake_count`, and allows `rater`, `source` (`engine`), `instrument`, `items_answered/items_total`, with `additionalProperties: true`. `$defs/observation_jyotish` (`:1467-1497`) adds `birth_time_uncertainty_min`, `birth_time_sources`, `as_of`, `ayanamsa`.
- `extra` is open: "Module output that is not a profile key (for Jyotish: the engine's full JSON...)" (`:241-244`).
- `subject.birth.*` typed keys (`:1100-1180`): `date`, `time` (absent when unknown), `time_uncertainty_min`, `place`, `lat`, `lon`, `tz`, `geonameid`, `utc`, `utc_offset`, `offset_source` (`tzdb|tzdb_fold|manual`), `time_check` (`ok|ambiguous|nonexistent|manual`).

### 2.2 Registry: `modules/profile/uprofile/registry/axes.json`
- `stations[]` (`:23-83`): `chokhmah` has occupant `"Jyotish"` (`:30-33`).
- `modules[]`: `{"code":"jyotish","station":"chokhmah","route":"14 9 10","doc":"docs/modules/jyotish.md","retest_interval_days":null,"default_confidence":0.925,"half_life_days":null,"items_total":5}` (`:96-104`).
- `axes[]`: one row per key with `type`, `levels`, `unit`, `aggregation`, `retest` (`sources` for lagna, moon sign, nakshatra and mahadasha; `none` otherwise), `status` (`sourced|proposed`), `source`, and `window` (`mahadasha`, `antardasha`, `pratyantardasha`, `saturn_transit`) (`:227-525`). There are 258 axes in all (`docs/modules/profile.md:49`).
- **Station is per module, not per key.** `registry.py:44-60` overrides a module's station and route from `tree.json ruling.namespace_stations`, and every axis inherits its module's station (`registry.py:80`). Tests enforce this:
  - `test_registry.py:114-126`: every axes.json module must be in `tree.json ruling.namespace_stations`.
  - `:128-130`: every axis has its module's station.
  - `:50-58`: every schema key is registered with matching levels.
  - `:60-76`: every module-doc key and rule `requires` key is registered.
  - `:78-83`: every key of `sample_full.json` and `sample_jyotish_only.json` is registered. This file list is hardcoded.
  - `:93-104`: `default_confidence`, `items_total` and the half-life must equal the values in `visualizer/maps/clarity.json` tables.
- A key unknown in a known module is auto-registered as `proposed`/`unregistered` (`registry.py:200-229`). An unknown module raises `RegistryError` (`:207`).

### 2.3 Ingest and export (`modules/profile/uprofile/`)
- `ingest.py:33-41`: `WINDOW_LISTS` (mahadashas, saturn_transits, ...) are split into `time_window` rows **only when `module == "jyotish"`** (`:187`).
- `Ingestor.jyotish()` at `:277-302`:
  - `instrument "jyotish.py"`, `rater "computed"`, `source "engine"`, `items_answered 5 / items_total 5`.
  - Confidence = `1 - 0.6*min(1, u/120)` when `uncertainty_min` is given (`:285`).
  - Copies every `positions[point]` to `jyotish.positions.<point>` (`:298-301`).
- **Pitfall:** `detect()` (`:413-422`) classifies any doc with `"profile"` and (`"positions"` or `"mahadashas"`) as `jyotish`. A Babylonian engine output shaped like the Jyotish one would be mis-ingested unless its shape differs or `kind=` is passed explicitly. `_dispatch` (`:465-489`) needs a new `kind` branch.
- `export.py:72-77`: `_default_confidence` special-cases `jyotish` with uncertainty, and otherwise uses the module's `default_confidence`. The latest take is the module's main observation; earlier takes become `history` (`:128-150`). Strict export moves keys the schema does not allow to `values_outside_schema`.

### 2.4 Tree and descent
- `modules/structure/tree.json`:
  - The `chokhmah` sefirah `assigned` list names the jyotish keys (`:87-123`).
  - `graph.nodes` has `{"id":"jyotish","station":"chokhmah"}` (`:1249-1253`).
  - `graph.edges` has input→jyotish, declared at `docs/modules/jyotish.md:11` (`:1444-1450`).
  - `ruling.namespace_stations` has `"jyotish":"chokhmah"`.
  - `ruling.routes` has `"chokhmah":[14,9]`.
  - `ruling.design_edges` has `{"from":"jyotish","to":"tiferet.relay","path":14,"kind":"line"}`.
  - `ruling.provenance_fields` = namespace, station, route, observed_at, confidence, retake_count, rater, source, instrument, instrument_version, items_answered, items_total.
- `modules/structure/audit.py` `verify_design` (`:117-216`):
  - Every graph or design node must have a known station.
  - A `line` design edge from a station must enter on the first channel of its route (Chokhmah → 14) into `tiferet.relay`.
  - Every station with a route needs a namespace.
  - It does **not** require a station per key. Keys get their station through `namespace_stations` (`route_for_key`, `:100-115`), and `insights check` refuses a rule `requires` key with no route (`insights/keys.py` `route_problems`).
- `modules/descent/gather.py`:
  - `relay_namespaces` (`:144`): any namespace whose station's route passes Resh is relayed, so a new namespace mapped to `chokhmah` is relayed automatically.
  - **The engine block becomes `<ns>.extra.*` only for jyotish:** `if mod == "jyotish" and b["extra"]: ... _flatten("jyotish.extra", ...)` (`:289-292`).
  - The Yesod gather refuses a namespace with no station (`:322-326`, "namespace %s has no station").
  - `MEASURE_FIELDS` (`:24-26`) decides which observation fields reach outputs (`birth_time_uncertainty_min`, `ayanamsa`, `as_of`, ...).
- `modules/descent/asof.py`: `jyotish_at()` re-reads dashas and Saturn status for another date (`:36-63`). The registry is `READERS = {"jyotish": jyotish_at}` (`:67`).

### 2.5 Docs that describe keys and confidence
- `docs/modules/jyotish.md`:
  - Inputs at `:9-11`.
  - The Profile dimensions table at `:160-174`. `insights/keys.py doc_keys()` parses its backticked keys.
  - `jyotish.md:11` ("Birth date, local clock time, ...") is cited by line number in the consistency registry, `tree.json`, `docs/modules/consistency.md:37` and `docs/audit/tree-of-life.md:528`.
- `docs/modules/profile.md`:
  - Module table, jyotish row with Chokhmah and its confidence formula (`:75-78`).
  - Condensed registry (`:92-101`).
  - New dimensions (`:389-398`): "A new module also needs `profile.schema.json` to name it before a strict export includes it."
  - The count of 258 axes (`:49`) is prose to update.
- `docs/index/dimensions.md`: jyotish inputs and keys at `:117-118` and the feed table at `:479-497` (prose, with line citations).
- `docs/visualizer/clarity-and-scene.md`:
  - Coverage: "Jyotish | inputs present / 5 (date, clock time, time zone, latitude, longitude)" (`:83`). This already models partial input through `items_answered/items_total`.
  - Retakes: `n_eff = birth_time_sources` (`:115-116`).
  - Confidence: `1 − 0.6·min(1,u/120)`, default u = 15 (`:163`).
  - `clarity.<module>` = F_m (`:275`) and `sky_detail` (`:301`).

---

## 3. Server pipeline (`server/examrunner/`)

- `app.py:265-317` `put_birth`:
  - Validates the date; `time` may be null (`:272-273`).
  - **Place is mandatory**: `_birth_place` raises 400 "place: {geonameid}, {query} or {name, lat, lon}" (`:237-263`). A date-only birth cannot be stored today. The DB columns for place, lat, lon and tz are nullable (`migrations/0001_init.sql:33-50`); `date` is NOT NULL.
  - `birthtime.to_utc` runs only when the time is given (`:283-291`). The record carries `utc`, `utc_offset`, `offset_source` and `time_check` (`:293-297`).
  - `run = dict(rec, tz=birthtime.engine_tz(tz, conv))` (`:305`), then `jy = self.pipeline.birth(subject, run)` inside try/except, with `SystemExit` caught (`:306-311`).
  - Afterwards `_birth_keys` appends `subject.birth.tz/geonameid/utc/utc_offset/offset_source/time_check` as key observations (`:319-334`).
  - The response is `dict(rec, jyotish=jy)` (`:313`). `ui/prototype/js/live.js:103` shows it as "Chart".
- `pipeline.py:306-337` `birth()`:
  - Appends the `subject` take (date, place, lat, lon, tz, plus time and time_uncertainty_min when present).
  - **Skip points**:
    ```python
    if not b.get("time"):
        return "not run: birth time unknown"
    if not (self.cfg.jyotish_drv and self.cfg.jyotish_ephe):
        return "not run: MC_JYOTISH_DRV and MC_JYOTISH_EPHE are not set"
    ```
    The Babylonian engine would hook in at the first return. A missing place cannot reach here today.
  - On success it calls `jyotish.jyotish.main([...,"--out",out])` and `self.store.ingest(doc, kind="jyotish", subject_id=subject, observed_at=at, uncertainty_min=...)` and returns `"computed"`.
- `config.py:62-63, 98-99`: `jyotish_drv` and `jyotish_ephe` come from `MC_JYOTISH_DRV` and `MC_JYOTISH_EPHE`. A Babylonian engine using the same driver can reuse them.
- `birthtime.py`: `to_utc`, `engine_tz` (`:94-100`). It imports the tz logic from the jyotish engine.
- Tests:
  - `server/tests/helpers.py:19,73-78`: `STUB_DRV = modules/jyotish/stub/drv_stub.py`, `config(tmp, jyotish=True)` sets `c.jyotish_drv, c.jyotish_ephe = STUB_DRV, "unused"`.
  - `test_e2e.py:72-79` (PUT birth 1990-01-01 12:00 → `b["jyotish"] == "computed"`), `:101`, `:131`, and `:316-320` (expects stage `pipeline.birth`).
  - `test_geonames.py:278-285` (time None → `utc` None, no chart), `:315-328`.
  - `test_insights_review.py:29-52`.
  - `test_storage.py:129-148`.
  - Any new server test must use charts the stub has recorded, for both the jyotish and the Babylonian paths.
- `docs/modules/server.md:126-132` (birth contract: "when the birth time is known and the driver is configured, the Jyotish engine runs") and `:72`, `:301-302` (env vars).

---

## 4. Visualizer

### 4.1 Resolver order (`resolver/resolve.py:68-126`)
bind → Da'at (`fidelity.Daat`) → `descend()` → sky → metal → form → motion → familiar → clarity compose → style. Maps read only gathered keys through `ctx.gv(key)` (`engine.py:63-66`).

### 4.2 `resolver/jy.py` (shared helpers; the plug-in surface)
- `SIGNS` (Sanskrit), `GRAHAS` (9), `POINT` (Rahu→RahuMean), and `NK = 360/27` (`:5-9`).
- `position(ctx, name)` reads `jyotish.positions.<name>` (`:23-28`); `positions(ctx)` iterates Asc..RahuTrue (`:31-38`); `any_jyotish(ctx)` (`:58-59`).
- `Frame(asc_lon, alt_deg, mirror_x)` (`:82-104`) takes only numbers, with `theta(lon)` and `position(lon, beta)`. Any tradition can drive it if it supplies an ecliptic reference longitude and a culmination altitude.
- The key prefix `"jyotish."` is hardcoded in `position`, `any_jyotish` and every caller. This is the single point to parametrise (for example a namespace argument) if the backup writes its own namespace.

### 4.3 `resolver/sky.py` (skybox; `maps/skybox.json` has 43 rules)
- **Missing input:**
  ```python
  if not jy.any_jyotish(ctx) or "Asc" not in pos:
      s("sky.mode", "neutral", rule=0, ...)
  ```
  (`:44-54`). With no Asc (no time or place), the sky is the neutral dome.
- Reads:
  - `jyotish.extra.birth_utc` (star seed, `:41-43`)
  - `jyotish.extra.frame.ecliptic_tilt_deg` / `.asc_azimuth_deg` (rule 3), with `jyotish.extra.lat` as fallback (rule 2, `:58-67`)
  - `jyotish.lagna` and `.moon_sign` (rules 7-9), `.janma_nakshatra` (rule 13)
  - `jyotish.extra.ayanamsa_deg` (equinox marker, rule 15)
  - `jyotish.extra.frame.mc_lon` and `jyotish.extra.ecliptic_lat.<pt>`
  - `jyotish.mahadasha/antardasha/pratyantardasha` (key light, halos, rules 24-32)
  - `jyotish.extra.current.pratyantardasha_window`, `jyotish.extra.antardashas_in_current_md`, `pratyantardashas_in_current_ad`
  - `jyotish.sade_sati_phase/dhaiya` and `jyotish.extra.saturn_transits` (rules 33-40)
- `maps/skybox.json`:
  - `parameters` includes `sky.mode` (type enum, `range: ["chart","neutral"]`). A Babylonian mode needs a new range value, or reuse of `chart`.
  - `inputs` lists every jyotish key read.
  - `tables` = graha, signs (12, with `name` Sanskrit, `start_lon`, `colour`), nakshatras (27), sade_sati_levels, dasha_halos, dik_vectors, neutral.
- `docs/visualizer/skybox.md`: §2 Inputs (`:25`), §3 frame (`:44`, mean-frame fallback `:88`), §9 "the sky with no Jyotish input" (`:301-313`), §11 mapping table (`:335`).

### 4.4 `resolver/familiar.py` and `maps/familiar.json` (the existing fallback chain)
- Functions: `unit(route, figure)` uses `jy.position` for Venus, Jupiter, Asc and Moon. When the birth time is absent (`btu() >= 720`) or there is no Asc, it falls back to the Moon / chandra-seventh (`:49-67`). `sun_tropical(d)` is a low-precision tropical Sun from `subject.birth.date`, with `subject.birth.lon` or `jyotish.extra.lon` for local mean noon (`:96-109`). The other functions are `fantastic_of(species, tradition, sex)` (`:119-124`, where a tradition is a key in `creatures[*].fantastic_form`, today `{"jyotish","western"}`), `sky.frame.theta/position`, which return None unless `sky.mode == "chart"` (`:203-204`), and `birth_time_uncertainty()` from Da'at.
- Rules (`familiar.json`):
  - 0: no `clarity.gate.anima_animus`, no `clarity.gate.jyotish` and no `subject.birth.date` → none.
  - 2-4: yoni → rashi → western tiers.
  - **5: `clarity.gate.anima_animus and (not clarity.gate.jyotish or familiar.tier=='western') and present('subject.birth.date')` → tier `western` (tropical Sun).**
  - 6: lexicon tier.
  - 7: jyotish without anima → vahana.
  - 8: `fantastic_of(..., 'jyotish', ...)`.
  - 25-26 and 44: dasha-lord bonds.
  - 34: `familiar.clarity` from `local('jyotish')`.
- `familiar.tier` enum = `["yoni","rashi","vahana","western","lexicon","none"]` (`docs/visualizer/familiar.md:587`). A Babylonian tier would slot in beside rule 5. The tables already cite "Babylonian star lore (MUL.APIN) ... goat-fish (suhurmashu)" for Capricorn (`familiar.json:2672-2678`).
- `docs/visualizer/familiar.md` §5 "Partial birth data and the Western fallback" (`:258-300`) has the table of what date-only, date+place and full data allow. It is the natural place for a Babylonian tier.
- Tests: `resolver/tests/test_resolver.py` `test_familiar_jyotish_only` (`:137`), `test_each_scorer_alone` (expects `sky.mode == "neutral"` without jyotish, `:282-285`), `test_western_fallback` (`:295-307`).

### 4.5 Fidelity and clarity (`resolver/fidelity.py`, `maps/clarity.json`)
- `MODULES = ("jyotish","pas","qcae","raadsr","soir","anima_animus","journal","borderline")` (`:14`). `importance_weights`, `body.rows` and `items_total` in clarity.json have the same membership. A new module needs entries in all of them, or must reuse the jyotish row.
- `coverage(m)` = `items_answered/items_total` when present (`:105-108`). `gate(m)` = coverage > 0 (`:339`).
- `confidence(m)`: jyotish has `q = 1 - uncertainty_weight*min(1, u/full_scale)` when the observation has no `confidence` (`:303-324`). `birth_time_uncertainty()` reads `obs("jyotish").birth_time_uncertainty_min`, default 15 (`:298-300`).
- `occupancy()` (`:364-381`) uses the Kalapurusha (BPHS) sign→zone table. Its basis already notes Manilius as the Western alternative (`clarity.json body.kalapurusha.basis`).
- clarity.json `tables.jyotish` = `{asc_deg_per_min, moon_deg_per_min, uncertainty_full_scale_min:120, uncertainty_weight:0.6, default_uncertainty_min:15}`.

### 4.6 Other passes that read `jyotish.*`
`metal.py` (`:33-142`: positions, sign lords, dasha lords, Sade Sati), `form.py:119,177`, `motion.py:186,364-390`, `style.py:251`. Without jyotish keys they do nothing or stay neutral (`metal.py:101`).

### 4.7 Renderer (`renderer/renderer.js`, `index.html`)
- `_sky()` (`renderer.js:308-372`):
  - Fixed `GRAHAS` list of 9 (`:24`), packed into a uniform array padded to 9 (36 floats).
  - Reads `sky.graha.<G>.{position, lon, beta, size_deg, brightness, disc_colour, glow_colour, glow_radius_deg, node_style}`.
  - Builds the ecliptic basis from `sky.frame.N` and a placed graha.
  - `neutral = sky.mode === "neutral" || band.hidden` turns the band off.
  - Dasha halos come from `sky.dasha.{md,ad,pd}_halo`.
  - The band uses a 27-entry nakshatra colour texture from `sky.band.nakshatra_colour` (`:249-257`).
- `index.html:29-30`: hardcoded scene list (`scenes/sample_full.scene.json`, `scenes/sample_jyotish_only.scene.json`). `label()` reads the dasha halos (`:53-61`).
- `scene.schema.json`: `sky` is an open object, so no schema change is needed for new `sky.*` parameters.

### 4.8 Sample
`samples/sample_jyotish_only.json`: a schema-valid snapshot with a `jyotish` block (observation with `birth_time_uncertainty_min:15`, `confidence:0.925`, values and extra). It is the template for a `sample_babylonian_only.json`, which CI would validate through the glob. The registry test and the resolver CI line list sample names explicitly.

---

## 5. Insights and write-up

- **Rule format** (`docs/modules/insights.md:97-119`): `id` (prefix by source: `JY-`, `X-`, `NEXT-` ...), `title`, `group` (`now|pattern|relationship|timing|next_step`), `modules`, `requires`, `when`, `when_text`, `strength`, `says`, `do`, `symbols`, `symbols_from`, `timing {window, says, required}`, `blocked_until {by, what, ref}`, `status` (`sourced|proposed`), `basis`, and `threshold_disclosure`. Keys appear bare in expressions (`jyotish.mahadasha`) and in `{key}` / `{=expr}` template slots.
- `modules/insights/rules/jyotish.json`: 12 rules, all requiring `jyotish.*` keys, for example JY-MD:
  ```json
  {"id":"JY-MD","group":"timing","requires":["jyotish.mahadasha"],"when":"true",
   "says":"You are in your {jyotish.mahadasha} mahadasha, a {=lord_years(jyotish.mahadasha)}-year period ...",
   "timing":{"window":"mahadasha", ...},"status":"sourced","basis":"docs/modules/jyotish.md ..."}
  ```
  JY-BIRTH-TIME uses `birth_shift_days()` from `meta('jyotish','birth_time_uncertainty_min')`.
- **Missing and blocked:**
  - An absent `requires` key means the rule is skipped and counted in `unlock` under the exam from `engine.py EXAMS` (`:41-58`, where `("jyotish.", "Jyotish (birth date, time and place)")`).
  - `blocked_until` or a `null` threshold means it is listed as blocked (`engine.py:757-767`).
  - Runtime `Missing` means skipped.
  - A Babylonian namespace needs an `EXAMS` row.
- Timing windows are a fixed set (`docs/modules/insights.md:263-271`: mahadasha, antardasha, pratyantardasha, sade_sati_phase, dhaiya, sade_sati_cycle, next_sade_sati), implemented in `insights/profile.py:110-167` (reads `jyotish.extra.*`, `LORD_YEARS` at `:24`).
- `modules/insights/keys.py`:
  - `NAMESPACES = {..., "jyotish"}` and `MODULE_DOCS = [..., "jyotish.md"]` (`:14-15`).
  - `doc_keys()` parses each doc's "## Profile dimensions" backticked keys (`:63-101`).
  - `route_problems` requires a route for every `requires` key (`:43-55`).
  - `disclosure_problems`: no digits in user text. A new namespace must be added to both lists, and its doc must have a Profile dimensions section, or `python -m insights check` and `test_rules.py:24-33` fail.
- Conventions (§10.1, `:303-340`): scores never shown to the subject; "Timing is exact" (dates, periods, lords); a threshold number may be named only through `threshold_disclosure`. `check` refuses literal digits in user text.
- `data.json`: `NEXT-JYOTISH-PERIODS` and `NEXT-CONFIDENCE-LOW` (`min_confidence() <= T.confidence_low`, 0.5). A lower-confidence Babylonian observation could trip the latter. `thresholds.json:177-180`.
- Catalogue counts in `docs/modules/insights.md:344-378` (175 rules, per-file table) are prose to update.
- Write-up:
  - `modules/writeup/templates/timing.json`, section "Timing: dasha and Sade Sati": TIME-CHART requires lagna, moon_sign and janma_nakshatra, and uses `lookup('sign_name'|'nakshatra_name')` from `templates/tables.json:41,55`. TIME-MD, TIME-MD-NOWIN, TIME-AD, TIME-PD, TIME-SADE*, TIME-NOSADE and TIME-DHAIYA follow.
  - `synthesis.json`: `WHOLE-TIMING` requires the three dasha keys.
  - `writeup/check.py` reuses the insights disclosure and route checks.
  - CI runs `python -m writeup check`.

---

## 6. Consistency registry and the structure audit

- `modules/consistency/registry/items.json` is generated by `python3 -m consistency build` (`extract.py`). It registers docs: anima-animus, borderline, **jyotish**, pas, qcae, raads-r, soi-r.
- `extract.py:278-287` `jyotish_items()` finds the line starting `"Birth date, local clock time"` in `docs/modules/jyotish.md` and records five items with `source: "docs/modules/jyotish.md:11"`.
- `consistency/tests/test_registry.py:17-18` fails with "registry/items.json is stale: run python3 -m consistency build" if any line moves. So **any insertion above line 11 of jyotish.md** (or any edit to the other registered docs) needs a rebuild from `modules/`. Prose citations of `jyotish.md:11` in `tree.json:838,1446,2524`, `docs/modules/consistency.md:37` and `docs/audit/tree-of-life.md:528` are not tested but would go stale.
- A separate `docs/modules/babylonian.md` (or similar) is not registered, so editing it needs no rebuild unless it is added to `extract.py`.
- `structure/audit.py` requirements for a new module:
  - Graph and design nodes must name a known station.
  - A new design node at Chokhmah needs a `line` design edge on path 14 into `tiferet.relay`.
  - `namespace_stations` must hold the namespace (the registry test and the gather refusal both depend on it).
  - There is no per-key station requirement. CI runs `python modules/structure/audit.py` and its tests.

---

## 7. UI prototype (`ui/prototype/js/`)
- `app.js` (static prototype, fed by `data.js` from `build_data.py`):
  - Hardcoded weights `W = {pas:.18, jyotish:.14, ...}`, `NAMES`, `ORB` and `ICON` maps (`:90-93`).
  - A fixed fidelity row for jyotish (`:96`) and a Vimshottari reconstruction (`:121-140`).
  - Chart rows read `jyotish.positions.*`, `.lagna` and `.janma_nakshatra` (`:191-198`).
  - Module card summary (`:828`) and the tree station row `["Chokhmah", 82, 17, "Jyotish", "jyotish"]` (`:850`).
- `live.js` (real API):
  - `birthKv` shows `["Chart", b.jyotish]`, the pipeline status string (`:101-106`).
  - The home screen redirects to birth when `!me.birth_data` (`:42`).
  - The birth form posts `PUT /api/me/birth` (`:144-162`). A date-only option would change the form and its validation.
- `soul.js:117`: `sky_detail` assumes jyotish clarity is high.

---

## 8. Symbols lexicon: Babylonian material
- `grep -i` over `modules/symbols`, `docs/symbols/dictionary.md` and `docs/modules/symbols.md` for chaldea, babylon, akkad, sumer, ishtar, marduk, nergal, ninurta, nabu, shamash, mesopotam, enuma and mul.apin finds **no Babylonian entries**.
- The only hits are "the Chaldean order" of the seven planetary flasks (Splendor Solis) in the `precedes`/`follows` notes of `metal_*` entries (`alchemy.json:3364` and others; dictionary.md `:304-1140`). "sin" hits are the English word (Dante entries).
- Elsewhere in the repo:
  - `familiar.json` cites "Babylonian star lore (MUL.APIN) ... goat-fish (suhurmashu)" (`:2672-2678`, `:3854`, `:4730`), and `familiar.md:299` says the same.
  - `metals.md` and the `tree.json` evidence (`:2457`) mention the Chaldean order.
  - `TODO.md:153-169`.
- Planet entries: `planet_saturn` (`alchemy.json:3858`), `planet_jupiter` (`:3916`), `planet_mars` (`:3960`), `planet_venus` (`:4004`), `planet_mercury` (`:4052`), plus `sol` and `luna`. Their `bindings` target `jyotish.positions.<P>` and `jyotish.mahadasha`.
- Adding Babylonian symbols means adding a value to `TRADITIONS` and `TITLES` in `modules/symbols/symbols.py:12-17`, a `tradition` value in `SCHEMA.md`, and a regenerated `docs/symbols/dictionary.md` (`python3 symbols.py render ../../docs/symbols/dictionary.md`; the header says "Generated ... edit the lexicon, not this file"). Bindings on new keys go through `binder.py`.

---

## 9. Conventions for a new module
- Layout: see `modules/borderline` and `modules/pas`.
  - `__init__.py`.
  - `__main__.py` (`from .cli import main; raise SystemExit(main())`).
  - `cli.py` (argparse with subcommands and a docstring usage line, "run from modules/").
  - The logic modules and a `data/` directory.
  - `tests/__init__.py` and `tests/test_*.py` (unittest; run as `python -m unittest discover -s <mod>/tests -t . -v` from `modules/`), with `tests/fixtures/`.
  - Jyotish is the exception: it is a script plus package with no `__main__.py`.
- Each module gets a doc `docs/modules/<name>.md` with a "## Profile dimensions" table, which insights parses. Some modules also have a `-scorer.md`.
- Each module gets a CI step in `ci.yml`, an entry in the "Logging on" loop (`:142`), and a row in `docs/ARCHITECTURE.md:23` and `docs/system-map.html`.
- Python 3.12 (CI, Dockerfile, devcontainer). The standard library only. `jsonschema` is used only for `--validate` and tests, and is installed in CI. Server deps are pinned in `server/requirements.txt` (PyJWT, cryptography, jsonschema, timezonefinder, tzdata).
- Logging: `import mclog` with the fallback that appends `modules/` to `sys.path` (`jyotish.py:13-18`), plus `@mclog.traced("<area>.<step>")` (for example `jyotish.chart`). New stage names belong in the stage table of `docs/modules/logging.md:51-63`.
- Status vocabulary everywhere is `sourced` / `proposed`. Source `access` is `full text|quotation|search result|recall`.

---

## Files an implementer must create or modify

**Engine and tests**
- [NEW] `modules/<babylonian>/` (`__init__.py`, `__main__.py`, `cli.py`, engine module, `tests/`, fixtures): the engine, which works from date only, date+place or date+time+place.
- [MODIFY] `modules/jyotish/drv.cpp`: the sidereal mode is hardcoded to Lahiri (`:26`). It needs a Babylonian ayanamsa option or a new command, keeping the `pos` 5-column format the engine checks.
- [MODIFY or NEW] `modules/jyotish/stub/drv_stub.py` and `stub/fixtures.json` (or a parallel stub for the new module): record real-driver output for the new `(jd, lat, lon)` calls and mode, because the stub matches exactly and its Saturn samples are Lahiri.
- [MODIFY] `modules/jyotish/build.sh`: only if new Swiss Ephemeris sources or a second driver are needed (no `swehel` is present).
- [MODIFY] `modules/jyotish/tests/test_jyotish.py`: only if the driver's CLI or output changes. The `RealDriver` check must cover the new fixtures.
- [MODIFY] `.github/workflows/ci.yml`: add the new module's test step and its entry in the "Logging on" loop. Resolve the new sample.
- [MODIFY] `.devcontainer/post-create.sh`: add a smoke run of the new engine on the real driver, if a new driver build is added.

**Profile, structure and descent**
- [MODIFY] `modules/visualizer/schema/profile.schema.json`: add a new `modules.<ns>` block (with value enums, observation def and extra) because `modules` is `additionalProperties:false`. If the backup writes into `jyotish.*` instead, relax the enums and `$defs/position`.
- [MODIFY] `modules/profile/uprofile/registry/axes.json`: add the module row (station chokhmah, route "14 9 10", `default_confidence`, `items_total`) and the axes. Update the chokhmah occupant text.
- [MODIFY] `modules/profile/uprofile/ingest.py`: add a new `kind` and `Ingestor` method. Keep `detect()` from classifying the new output as `jyotish`. Handle WINDOW_LISTS if the new output has dated lists.
- [MODIFY] `modules/profile/uprofile/export.py`: extend `_default_confidence` if confidence depends on which inputs were given.
- [MODIFY] `modules/structure/tree.json`: add the new namespace to `ruling.namespace_stations` (`chokhmah`), add the namespace to the chokhmah `assigned` list, and add a graph node plus a design edge (path 14 → `tiferet.relay`), with input edges.
- [MODIFY] `modules/descent/gather.py`: relay the engine block as `<ns>.extra.*` (today only jyotish, `:289`). Add new observation scale fields to `MEASURE_FIELDS`.
- [MODIFY] `modules/descent/asof.py`: register a reader in `READERS` if the backup has date-dependent values.

**Server**
- [MODIFY] `server/examrunner/pipeline.py`: run the backup where `birth()` returns "not run: birth time unknown" (`:319-320`). Ingest with lower confidence and return a status string.
- [MODIFY] `server/examrunner/app.py`: decide whether `put_birth` accepts a missing place (date only). `_birth_place` raises 400 today. Expose the status in the response.
- [MODIFY] `server/examrunner/config.py`: only if the backup needs its own driver or ephemeris settings.
- [MODIFY] `server/tests/test_e2e.py`, `test_geonames.py`, `helpers.py`: cover the no-time and no-place paths with the stub. Assert that a later timed submission yields a Jyotish reading that takes over.

**Visualizer**
- [MODIFY] `modules/visualizer/resolver/jy.py`: parametrise the hardcoded `"jyotish."` prefix and `SIGNS`/`GRAHAS`, or add a parallel helper, so `Frame` and positions can come from the backup.
- [MODIFY] `modules/visualizer/resolver/sky.py` and `maps/skybox.json`: add a mode or branch for the backup sky (new `sky.mode` range value, rules, tables of Babylonian signs and colours). Today a missing Asc means neutral.
- [MODIFY] `modules/visualizer/resolver/familiar.py` and `maps/familiar.json`: add a tier next to rule 5 (western), a `fantastic_form` tradition key, and the tier enum.
- [MODIFY] `modules/visualizer/resolver/fidelity.py` and `maps/clarity.json`: add `MODULES`, `importance_weights`, `body.rows`, `items_total`/`reliability` and the confidence formula for the new namespace (the registry test cross-checks these with axes.json).
- [MODIFY] `modules/visualizer/resolver/metal.py`, `motion.py`, `form.py`, `style.py`: only if the backup should drive them.
- [NEW] `modules/visualizer/samples/sample_babylonian_only.json`: a schema-validated sample for CI and resolver tests.
- [MODIFY] `modules/visualizer/resolver/tests/test_resolver.py`: test the backup sky and familiar, and that Jyotish takes over when present.
- [MODIFY] `modules/profile/uprofile/tests/test_registry.py`: add the new sample to the hardcoded list (`:79`).
- [MODIFY] `modules/visualizer/renderer/renderer.js` and `index.html`: only if the sky uses more or fewer than 9 bodies or 27 band segments, or needs a new scene in the picker. [NEW] `renderer/scenes/<sample>.scene.json`.

**Insights and write-up**
- [NEW] `modules/insights/rules/<babylonian>.json`: rules in the standard format, with words only (no scores).
- [MODIFY] `modules/insights/keys.py`: add the namespace to `NAMESPACES` and the doc to `MODULE_DOCS` (`:14-15`).
- [MODIFY] `modules/insights/engine.py`: add an `EXAMS` row (`:41-58`), plus functions and timing-window kinds if needed.
- [MODIFY] `modules/insights/profile.py`: only if the backup adds timing windows.
- [MODIFY or NEW] `modules/writeup/templates/timing.json` / a new template, and `templates/tables.json`: the backup's paragraphs and sign-name tables.

**Docs**
- [NEW] `docs/modules/<babylonian>.md`: tradition of record, inputs per case, method, output, and the "## Profile dimensions" table (parsed by insights).
- [MODIFY] `docs/modules/jyotish.md`: cross-reference the backup and its replacement. If lines above `:11` move, run `python3 -m consistency build` from `modules/` (items.json records `jyotish.md:11`).
- [MODIFY] `docs/modules/profile.md`: update the module and station table, the axis count (258) and the condensed registry.
- [MODIFY] `docs/modules/server.md` §4: the birth-data contract and the backup run.
- [MODIFY] `docs/modules/insights.md`: catalogue counts (§11.1), timing windows (§9) and inputs (§3).
- [MODIFY] `docs/visualizer/skybox.md` §9, `familiar.md` §5, `resolver.md` and `clarity-and-scene.md` §2.2 and §2.5: the backup sky, familiar tier, coverage and confidence.
- [MODIFY] `docs/modules/logging.md`: add new stage names.
- [MODIFY] `docs/ARCHITECTURE.md`, `docs/system-map.html`, `docs/index/dimensions.md`: the module row and Chokhmah occupant.
- [MODIFY] `TODO.md` §6: tick items as they are done.

**Symbols and UI**
- [MODIFY] `modules/symbols/symbols.py` (`TRADITIONS`/`TITLES`), `SCHEMA.md`, `lexicon/*.json` (new entries or bindings), and `docs/symbols/dictionary.md` (regenerate it): only if Babylonian symbols are added. None exist today.
- [MODIFY] `ui/prototype/js/live.js`: the birth form (date-only option) and the "Chart" status display.
- [MODIFY] `ui/prototype/js/app.js`: the hardcoded module maps and the Chokhmah row, if the prototype should show the backup.
