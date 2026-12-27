# Efficiency audit: the record

Ordered by the owner on 2026-12-26. Built in "efficiency, step 1", on main since pull request #14
(2026-12-26), merged on top of the earlier audit work in pull request #11
(docs/audit/dead-code-perf/review.md).

This record holds every finding of four audit reports and the report of the builder of step 1,
with what became of each. Nothing from those reports is left out. Where a source gives a figure,
the figure is kept with its unit. Where I (the author of this record) work something out from two
figures, I say so.

## 1. What was asked, and the answer

The owner said, in the thirtieth statement of docs/VISION.md (2026-12-26):

> 40 minutes is insane. Open a ponytail session auditing efficiency here. Whatever tool is doing calculations should never take this long one what is essentially just mathematics. Full optimization and efficiency audit - i want it done NEARLY INSTANTLY. THAT IS THE GOAL. DO THAT WITHOUT COMPROMISING QUALITY

The answer in three sentences. The time was the same work done again and again, not the
mathematics: the scoring maths takes under 0.2 s of a finish that took about 1.2 s, while one
answer reopened the whole profile four times and re-read and re-hashed the same settings files each
time. Step 1 removed most of that repeated work with no change to any stored value or any output
the checks compare, and all 1,397 tests now pass in 234 s on four processors. It is not yet
"nearly instant": one answer still takes about 21 to 26 ms, the server suite on one processor
still takes 8.5 to 11 minutes, and the route to the rest is in section 5.

Four audits and one build make up the record:

- Product-calculations audit (local auditor). Findings are numbered 1 to 6 in its report; this
  record calls them P1 to P6.
- Read audit (local auditor). Findings F1 to F8, an experiment E9 (one kept SQLite connection),
  an experiment E8, and four "lean" items; this record calls the lean items L1 to L4.
- Cloud timing auditor (commit 7cb89f5, clean machine). Called W1 here.
- Cloud split-and-PostgreSQL auditor (code at 54a484a, clean machine, 4 processors). Called W2.
- The builder of step 1 (report eff1_build.json). Called "the builder".

## 2. Where the time went

Most costly first. Sizes are the auditors' own measurements, on shared machines (section 4).

1. **The whole profile opened four times per answer, and a new store opened for each.** The
   product audit counted 1,530 whole-profile snapshots for 381 answers (four per answer). In its
   57.6 s profiled answer phase, taking those snapshots cost 40.4 s. Each store open cost about
   15.6 ms (1,530 opens, 23.8 s). The answer does not change the profile, so the four reads
   return the same values. One answer cost about 150 ms; 381 answers took 55 s to 65 s.
2. **The same settings files re-read and re-hashed on every store open.** axes.json (312 KB) was
   parsed 3,060 times per 381 answers (9.1 s). The digest of it (json dump plus sha256) ran 1,530
   times (8.0 s). The Registry was rebuilt each open (10.9 s, 645,660 Axis objects). The view SQL
   was rebuilt each open (5.1 s). The schema file was parsed 1,530 times (1.76 s). The two cache
   steps alone took the answer phase from 55 s to 30.7 s.
3. **The frozen question list parsed again and again.** It is 436 KB of JSON, 8.05 ms per parse,
   2 to 3 parses per answer (about 8 s per battery). The read audit put this at about 30% of the
   wall time of test_pipeline.
4. **The polar table asked the database once per person, and each question scanned the whole
   store.** The view v_current numbers all 93,832 values before it filters, so each person cost
   3.86 s to 4.55 s (the read audit measured 4.9 s). For 313 people that is about 22 minutes
   (an estimate from the measured cost per person; the old run was stopped after about 7 minutes).
5. **Copying data that was not changed.** deepcopy (the Python copy module) was 46% (26.5 s) of the 57 s of
   rebuilding readings for 313 people. JSON files were re-parsed 35,994 times (5.6 s).
6. **The per-answer replay of the PAS home.** In test_passage, 62% of the file's time went to
   working out the exam's profile values again for each of 9,827 answers; the replay alone was
   137 s of a 1,052.6 s profiled run.
7. **Stored answers decoded again.** The answers of a session were read and parsed twice per
   answer: 330,000 json loads calls per battery (3.3 s of 14.7 s profiled after the fixes).
8. **Tests run on one of four processors, and a few tests that dominate.** test_passage (699 s of
   test bodies) and test_readings_table (444 s plus most of 193 s of fixtures) are about 88% of
   the server suite. The longest single unit is the Population class fixture (about 170 s before
   the fixes; 37 to 40 s after).
9. **Checks that are slow on purpose.** The intake volume tests (a 200,000-message JSON stream,
   200,000 WhatsApp messages; 62.4 s for the suite) use tracemalloc to prove memory stays bounded.
   The renderer check waits a fixed 1 to 3 s in each of its 20 shots (147 s).
10. **The mathematics.** The scorers take under 0.2 s of a finish. The polar scoring maths is
    repeated per take (item_entries 10.3 s of 17.8 s in the polar suite), which is repetition,
    not hard arithmetic.

The 40 minutes, in the local auditor's words, is "roughly 40 batteries run by the tests": each
battery took 55 s to 65 s in its answer phase, and the server suite runs many of them.

## 3. The findings

Status is one of: Built in step 1 (pull request #14); To build (engineering track); Tried and
rejected; Waiting for the owner. "Not confirmed" is used where the build report does not say
whether a finding was built, and the row says what would confirm it. Source: P, F, E, L, W1, W2 as
above. "Gain" is what the source measured; "est." marks an estimate.

| Id | What it is | Where | Measured gain | Status |
|---|---|---|---|---|
| P1 | Every answer reads the whole profile four times; the frozen question list is parsed 2 to 3 times. Fix: read once per call (memo that lives only inside the call), one snapshot in place of two, parse the question list once | server/examrunner/runner.py (_path, present, save_answer), server/examrunner/app.py (_exam_profile_values, _profile_values) | Answer phase 55 s to 65 s down to about 9.6 s (5.7 times); export of one person 1.04 s to 1.28 s down to 0.28 s to 0.50 s | Built in step 1 (pull request #14) |
| P2 | Every store open re-reads and re-hashes axes.json, the schema and the view SQL. Fix: cache by file stamp, remember the digest (with SYNC_VERSION in its key), remember the view SQL | modules/profile/uprofile/registry.py (load_data, _sync_digest), export.py (load_schema), views.py (pivot_sql) | About 18 s of the 55 s answer phase; 2 ms to 3 ms off every store open | Built in step 1 (pull request #14) |
| P3 | Polar table: one whole-store ranking query per person. Fix: read everyone's subject values in one query | modules/polar/table.py (_profile_about, _people), view v_current in migrations/0002_query.sql | About 22 minutes (est.) down to 8.8 s for 313 people (local); the builder: 1,319.5 s down to 9.7 s, whole table byte-equal | Built in step 1 (pull request #14) |
| P3b | Restrict the same polar query to the module "subject" (smaller scan) | modules/polar/table.py | est. 0.3 s instead of 3.8 s; unmeasured idea | To build (engineering track) |
| P4a | Rebuilding readings: deepcopy of the opened view. Fix: a small plain-dict clone | modules/descent/passage.py (open_snapshot, essence_of) | rebuild-readings 57 s down to 31 s with P2 (local); builder: 19.0 s and 18.6 s down to 13.1 s and 12.4 s | Built in step 1 (pull request #14) |
| P4b | PASQ key, schema and enum files re-read on every call. Fix: cache by file stamp | modules/pas/pasq.py (load_key), modules/pas/observe.py (_enums, _place), export.py (load_schema) | est. 5 s to 8 s (10% to 14%) with P4c | Built in step 1 (pull request #14) for the key files, the enums and the schema. To build (engineering track) for the rulings file: params in modules/pas/observe.py still reads it on each call, when a Wechsler input gives no rounding rule. modules/pas/pasq.py reads no rulings file. Settled by reading the code on 2026-12-26 |
| P4c | readings_module scans all passages rows on every call (41,100 calls); build the home-to-row map once | modules/descent/passage.py (readings_module) | est. part of the 5 s to 8 s above | To build (engineering track): readings_module in modules/descent/passage.py still scans the passages rows on every call. The registry file behind it is read once per process. Settled by reading the code on 2026-12-26 |
| P5a | Polar scoring rebuilds each view line's key list and pulls dict for every line of every take. Fix: build once | modules/polar/score.py (score_views) | est. 25% to 40% of scoring time; builder: scoring 45.3 s down to 35.5 s, table byte-equal | Built in step 1 (pull request #14) (the builder lists "polar score view_line_keys") |
| P5b | Skip the shown() check for items that have no show_if (a set built once) | modules/polar/score.py (shown, item_entries) | est., part of the 25% to 40% | To build (engineering track): item_entries in modules/polar/score.py still calls shown for every item. For an item with no show_if it returns at once after one lookup, so the gain may be small. Settled by reading the code on 2026-12-26 |
| P5c | The 313 people are independent: score them in four processes | modules/polar/table.py (person_entry) | est. 16 s down to about 4 s (local, from its 15.6 s profiled scoring figure) | To build (engineering track) |
| P6a | Module suites and the comparison run one after the other, on one processor | how the checks are run | est. suites down to the length of the longest (intake, 52 s to 62 s) instead of the sum (about 175 s) | Built (track 4, 2026-12-26): GitHub's check and the development checks run every suite through tools/run_checks.py. On GitHub's four processors: 1,397 tests in 247.1 s |
| P6b | Renderer check: fixed waits of 1 s to 3 s in each of 20 shots. Fix: wait for the frame count where a shot does not depend on elapsed play time | modules/visualizer/renderer/headless_check.cjs | est. 147 s down to about 60 s to 90 s; depends on SwiftShader frame rate | To build (engineering track): needs checking shot by shot, since some shots are timed on purpose |
| P6c | Intake volume tests (200,000-message streams) are slow by design | modules/intake/tests/test_large.py | none proposed | Tried and rejected: not tried; the auditor rejected shortening them because they are the check |
| P6d | The comparison's four old-build prefix scenarios run in sequence (about 6 s) | tools/compare/compare.py | about 6 s | Already in the code before step 1: the four prefixes in tools/compare/compare.py run side by side, one worker per processor. The other tasks still start only after all four have finished. Settled by reading the code on 2026-12-26 |
| F1 | Every open re-reads and re-hashes the 312 KB registry file. Fix: (a) cache load_data by (mtime, size) as load_tree does; (b) reuse the last digest when inputs and SYNC_VERSION are the same | modules/profile/uprofile/registry.py (load_data, sync, _sync_digest, the Registry setup in registry.py) | test_pipeline profiled 77.2 s down to 40.2 s; user CPU about 64 s down to about 24 s with F2a | Built in step 1 (pull request #14) |
| F2a | The same person's snapshot taken twice per call | server/examrunner/app.py (_exam_profile_values, _profile_values) | halves the opens made by this function (store opens 2,146 down to 1,164 in test_pipeline) | Built in step 1 (pull request #14) |
| F2b | Remember the exam's profile values per account across requests, keyed on (subject, count of observations, highest observation id, latest ingested_at, today's UTC date) | server/examrunner/app.py | removes most of the 62% share in test_passage | To build (engineering track): the builder did not build anything that remembers a profile from one request to the next. It needs a rule for a second writer and for the date rolling over |
| F3 | The runner re-parses the question list and every answer several times per answer. Fix: parse the list once; pass the answers from save to next question | server/examrunner/runner.py (_path, save_answer, answers) | question-list cache about 30% of test_pipeline wall time; passing answers: est. 15% to 25% of the remaining per-answer time. Answers read per answer 2.00 down to 1.00 | Built in step 1 (pull request #14) |
| F4 and E9 | Keep one SQLite connection for the process. Cut the suite from 10 min 22 s to 7 min 05 s (about 30%), but failed 3 tests | server/examrunner/pipeline.py (open in ProfileStore) | about 30% of the remaining suite time | Tried and rejected: it failed test_hosting (ProfileStoreOnSQLite), test_readings_table (the app never reads the readings table) and test_passage (DaatSessionRecords). The builder read the code: the first two pin one connection per use on purpose; the third is the clock tie (see D1). The kept connection was not re-run with the tie fixed. See D2 for the connection per web request |
| E8 | Skip the pivot-view rebuild check when the axis table and view hash have not changed since the process last checked | modules/profile/uprofile/views.py | battery test user time 9.5 s down to 8.8 s (noisy, load 6); est. 5% to 7% of the suite | Built for the exam server by pull request #11, not by step 1: ProfileStore in server/examrunner/pipeline.py checks the views once per store file per process. refresh in modules/profile/uprofile/views.py is unchanged, so other callers still check on each open. The gain was not measured again. Settled by reading the code on 2026-12-26 |
| F5 | Same as P3 (polar table, one query per person) | modules/polar/table.py (_profile_about, line 114) | about 313 x 3.4 s to 4.9 s (18 to 25 minutes) down to about 5 s plus 3.7 s (est.) | Built in step 1 (pull request #14) |
| F6 | PAS scoring and every snapshot re-read schema and key files | modules/pas/observe.py (_enums), pasq.py (_load, load_key), uprofile/export.py (load_schema) | about 6% of test_passage before F2b | Built in step 1 (pull request #14) |
| F7a | Run the comparison with the existing --reuse-old option (the old build's outputs cannot change) | tools/compare/compare.py | est. about half the comparison run time | To build (engineering track): --reuse-old in tools/compare/compare.py is off by default. No check script runs the comparison; tools/run_checks.py runs only the tool's own unit tests. The builder used the option by hand. Settled by reading the code on 2026-12-26 |
| F7b | The server suite uses one of four processors. Fix: run tests as separate processes four at a time | how the tests are run | est. 2.5 to 3.5 times faster wall clock on four free processors; measured later by W2 (see W2-run) | Built (track 4, 2026-12-26): tools/run_checks.py is in the repository and GitHub's check runs through it |
| F8a | Insights and write-up re-read rules, lexicon and templates per call | modules/insights/engine.py (run), modules/writeup/engine.py (build) | part of "under 1 minute on the whole suite" (est.); load_rules 5.1 ms, load_lexicon 4.7 ms, load_templates 1.3 ms | Built in step 1 (pull request #14) |
| F8b | Real sleeps of 1.1 s in tests to separate timestamps (use the fixed clock) | server/tests/test_passage.py (lines 298 and 1324) | part of the same under 1 minute (est.) | To build (engineering track), and it waits on D1: the sleeps remain in server/tests/test_passage.py. Line 299 runs three times, between PAS sessions. Line 1326 separates a Wechsler session from its supplement. Step 1 added line 438, between two sessions that Da'at combines. All keep two sessions from finishing in the same second. Settled by reading the code on 2026-12-26 |
| F8c | RSA 2048 keys generated for every test in test_oidc | server/tests/helpers.py (Keys) | part of the same under 1 minute (est.) | To build (engineering track): server/tests/helpers.py is not in the builder's file list |
| F8d | Every test builds a fresh store and runs migrations and a full registry sync; copy a migrated template instead | modules/profile/uprofile/tests/helpers.py (StoreCase) | fresh store 94, 35, 39, 40, 36 ms against 16 ms for a copy | To build (engineering track): that file is not in the builder's file list |
| L1 | sync recomputes and compares the full registry hash on every open | modules/profile/uprofile/registry.py (sync) | becomes one comparison with F1(b) | Built in step 1 (pull request #14) |
| L2 | A one-time data move (migration 0004 columns) runs at every App start | server/examrunner/app.py (_demographic_columns_to_profile) | one query per start; negligible | To build (engineering track) |
| L3 | Two JSON round-trip copies (a copy of a copy) in store_consistency and one in _session_record | server/examrunner/pipeline.py (store_consistency), app.py (_session_record) | small | To build (engineering track) |
| L4 | The snapshot opens the whole store only to answer "no such subject" (1,051 of 2,146 opens in test_pipeline) | server/examrunner/pipeline.py (snapshot in ProfileStore) | on 41 server tests CPU 12.0 s to 12.9 s with the shortcut against 14.6 s without | Built in step 1 (pull request #14), then removed by the cache review (track 4, 2026-12-26): it could read the wrong store on unusual folder names, and beside pull request #11's once-per-file sync it had become a net cost (about 7.0 ms against 5.1 ms per answer of a known person) |
| W1-safe | The "safe product fixes" (the notes name them "a to h" but do not list them one by one; they are "step 1's set") | the product files named above | server suite on one processor 1,365 s down to 437 s | Built in step 1 (pull request #14) as far as the builder's list goes. The record does not list the items a to h, so they cannot be matched one by one. The one letter it does identify, g (the next row), is not built. The timing auditor's own list would settle the rest |
| g | A request-scoped store: inside one web request a thread's SQLite uses share one Store, closed at the end of the request | server/examrunner/app.py (dispatch), server/examrunner/pipeline.py (request and open in pipeline.py) | 437 s down to 353 s on one processor (about 20%); almost nothing on four processors. Its first version had a locking fault no test caught (see D2) | Waiting for the owner |
| W1-axes | Reuse Axis objects (keyed by the row) in the registry | modules/profile/uprofile/registry.py (_axis, and the Registry setup) | Registry init 4.4 ms down to 2.3 ms to 3.0 ms in a micro-run (builder) | Built in step 1 (pull request #14) (the builder's registry _axis_of) |
| W1-browser | Browser exam-flow checks run side by side (Promise all over the checks) | server/tests/browser/exam_flow.js | that test class 37.5 s down to 14.3 s; no failure in 4 isolated runs | To build (engineering track): that file is not in the builder's file list |
| W1-clock | Two tests depend on a 1.1 s gap between two sessions (the product has the same tie) | server/tests/test_pas_supplement.py (test_wechsler_keeps_its_modification), server/tests/test_passage.py (test_a_later_session_is_combined_from_the_records) | removes a random failure; 12 runs each, 12 passes each | Built in step 1 (pull request #14) for the tests. The product's tie is a decision: Waiting for the owner (D1) |
| W1-appkept | One SQLite connection for the App's life plus caching across requests | server/examrunner/pipeline.py | 198 s on one processor, but failed 4 more tests (hosting opens count (4,1) against (4,4); readings table "0 not greater than 50"; two PAS and Da'at tests, which proved to be the clock tie) | Tried and rejected |
| W1-left | What is left in an 81 s profile after the fixes: Registry rebuild per open about 8 s, deepcopy in open_snapshot about 9 s, chart driver stub subprocesses about 10 s (315 spawns for 35 births), _path computed twice per answer | modules/profile/uprofile/registry.py, modules/descent/passage.py, the chart driver stub, server/examrunner/runner.py | about 27 s of 81 s named | Deepcopy item: built in step 1 (pull request #14); open_snapshot in modules/descent/passage.py now copies with _clone. The time saved in this profile was not measured again. To build (engineering track): the Registry rebuild per open, the chart driver stub and the _path items. Settled by reading the code on 2026-12-26 |
| W1-pop | Longest unit after the fixes: the Population setUpClass (a 34-person build) | server/tests (Population class) | 37 s to 40 s; it limits the four-processor wall time | To build (engineering track): no fix was proposed in the notes |
| W1-pkgs | A fresh checkout lacks timezonefinder and psycopg | the cloud environment's setup step | 5 failures and 1 error out of 252 without them | Waiting for the owner (D3) |
| W2-run | Split runner: server one process per test (per class where a fixture exists), module suites one process per class, longest first from a timings file | tools/run_checks.py (new file, with this record) | server suite on SQLite 1,511.3 s down to 427.9 s split four ways (252 ids and outcomes identical); every check at once 440.5 s (1,391 tests, before the fixes); merged tree after step 1: 1,397 tests in 234 s | Built (track 4, 2026-12-26): GitHub's check runs through it, full run and --pg run (253 server tests on PostgreSQL in 323.5 s on GitHub). The runner also covers the three folders it missed (symbols, the explorer, the armillary sphere file) and the profile suite on PostgreSQL |
| W2-pg | PostgreSQL costs 2.7% to 2.8% more than SQLite under equal load. It is not database creation (CREATE 57 ms, migrations about 165 ms, drop 87 ms); it is the number of statements (Population fixture about 193,000; one EssenceIsEnough test about 66,500; one SQLite server run about 2.65 million statements and 77,000 connects). A template database was tried | the PostgreSQL path | template database: no measurable gain | Tried and rejected (template database). The statement count is the same work as the route in section 5 |
| W2-ram | Put tmp in RAM | the test temp folder | 43.6 s against 44.0 s: no gain | Tried and rejected |
| W2-six | Six workers instead of four | the runner | 426.1 s against 446.2 s: CPU is the limit | Tried and rejected |
| W2-coll | Two runners on one checkout would collide at the tmp folder that modules/intake/tests/helpers.py (lines 13 to 19) makes inside the repository. No fixed ports; random database names; environment changes stay in the process | modules/intake/tests/helpers.py | none (a hazard) | Written down, not built (track 4, 2026-12-26): the runner's own text and docs/modules/server.md say never to start two runs on one checkout |
| W2-pkgs | The fresh-checkout packages (same item as W1-pkgs, with the detail in section 7) | server/requirements.txt, server/requirements-pg.txt | see section 7 | Waiting for the owner (D3) |
| W2-risks | Per-process tests can hide bugs that show only through state left by an earlier test; a new suite folder is not found automatically | the runner | none (a hazard) | Built for the folder half (track 4, 2026-12-26): a test folder that no suite covers stops the run with its name. The other half stays a hazard by nature: it is written in the runner's own text and in docs/modules/server.md, with the one-process command to run before a release |
| W2-skip | Still skipped: 2 server tests need the Astrolog build; 1 needs a TLS PostgreSQL (local_pg.sh start --ssl, not tried) | server tests | none | Built for the Astrolog tests (track 4, 2026-12-26): GitHub's check builds Astrolog and the 2 tests run there. The TLS PostgreSQL test and, on GitHub, the 5 browser tests still skip: To build (engineering track) |
| F-answers | Stored answers decoded again (330,000 json loads per battery, 3.3 s of 14.7 s profiled); answers in runner.py still reads them once per call | server/examrunner/runner.py (answers) | 1.4 s of a 10.05 s profile after step 1 (builder) | To build (engineering track): the builder lists it as not done |

Findings not in a numbered list in the sources, but stated in them as ideas for the route to
"nearly instant", are in section 5 with their own figures.

### Decisions waiting for the owner

Each one is a choice only the owner can make. None is built. Meanwhile, everything below behaves
as before.

**D1. The order of two sessions of one person that finish in the same second.**

- What it is: modules/consistency/readings.py (latest_per_session) sorts a person's session
  records by finished_at as text, then by session id. finished_at has no microseconds and the
  session id is random, so two sessions finishing in the same second are ordered at random.
- Why it came up: two tests failed at random. The builder found the product has the same tie.
  It shows only when two sessions of one person finish in the same second (tests, scripts), not
  with a person at a screen. The builder put a 1.1 s gap in the two tests.
- Choices. A: leave it; nothing moves. B: break the tie by the order the sessions were stored
  (sort on finished_at alone and rely on the stable sort over storage order); for such pairs only,
  this can change which session Da'at counts as later, the consistency-<session> observation id
  and the consistency "sources", so output for old stored data with such a pair could differ and
  the comparison would need a look. C: keep microseconds in now_iso(); this changes every stored
  time and is not recommended.
- Recommendation: B.
- If you do not answer: A holds, and every new test with two sessions of one person needs the
  1.1 s gap.
- Undo: B is a change in how records are sorted, not in what is stored; reverting the sort
  restores the earlier order (my reading of the builder's description; not tested).

**D2. Keeping one store connection for the length of a web request (finding g).**

- What it is: inside one web request, all SQLite uses of a thread share one connection, closed
  when the request ends. PostgreSQL is unchanged.
- Why it came up: the store opens a fresh connection for every use, 4 to 50 times per request.
- What it costs and gains: about 20% on one processor (437 s down to 353 s), almost nothing on
  four. Its first version had a locking fault that no test caught: a request that writes the
  profile and registers a new axis, then reads inside a batch, hit "database is locked". The
  fixed version refreshes the views on the shared connection when its stamp shows a write. Two
  full parallel runs passed (98.2 s and 99.0 s); no serial full run was made. The test in
  server/tests/test_hosting.py that says "on SQLite every use opens and closes its own file
  connection" would still pass (it uses the store directly) but would no longer be true inside
  web requests.
- Recommendation (mine, not from a source): do not build it now. The gain on four processors is
  almost nothing, and a locking fault got past 252 tests once. Revisit after the independent
  cache read, and if you want it, run the full suite serially as well.
- If you do not answer: a connection per use, as now.
- Undo: not built, so nothing to undo; if built, the change is two files (app.py and pipeline.py).

**D3. Installing timezonefinder and psycopg in the cloud environment's setup step.**

- What it is: timezonefinder==8.2.5 (server/requirements.txt) and psycopg[binary]==3.3.10
  (server/requirements-pg.txt) are not on a fresh machine.
- Why it came up: without them a fresh machine fails 5 server tests and errors on 1, and no
  PostgreSQL run works.
- Choices: install both in the setup step, or leave a fresh machine failing those tests.
- Recommendation (mine): install both. It adds no code, and the tests then match the clean
  machines the auditors used.
- If you do not answer: a fresh machine shows 5 failures and 1 error that are not code faults.
- Undo: remove the two lines from the setup step.

## 4. Before and after

Who measured: the builder (on its own tree, copies of 54a484a), the local auditors (copies of
90dffce), and the two cloud auditors on clean machines with 4 processors. The builder's machine
was shared, load average 1 to 5 from its own parallel jobs; the local auditors' load was 2.3 to
7.3. Read every figure as a size, not as an exact time. "Same" means output checked equal (section
8 lists what).

| What | Before | After | Who measured |
|---|---|---|---|
| Server suite, one processor (252 tests before, 253 after) | 2,489.6 s and 2,372.2 s | 650.8 s, 498.8 s, 508.3 s (the 508.3 s run was on a quiet machine, load 1 to 2) | the builder |
| Server suite, one processor, clean machine | 1,365 s (W1); 1,511.3 s (W2) | 437 s with step 1's safe set (W1); 353 s with g added | W1, W2 |
| Server suite, one processor, local experiment | 40 minutes (the owner's figure; not re-measured) | 587 s (252 tests, experiment tree); 10 min 22 s with F1 to F6 and F8 (read audit) | local auditors |
| Server suite split on 4 processors | 427.9 s (W2, before any fix) | 98 s to 115 s (W1, with the safe set and g) | W2, W1 |
| Every check on 4 processors, through the split runner | 440.5 s, 1,391 tests (W2, before fixes) | 234 s, 1,397 tests (merged tree, all on SQLite) | W2, the orchestrator's run |
| Server suite on PostgreSQL | 462.0 s and 417.6 s split (W2, before fixes) | 907 s in one process (builder) | W2, the builder |
| One battery, answer phase (381 answers) | 66.3 s, 50.7 s (builder); 55 s to 65 s (local) | 7.9 s, 13.1 s (builder); about 9.6 s (local) | the builder, local |
| One answer | about 150 ms (local) | about 21 ms to 26 ms (builder) | local, the builder |
| Whole-profile reads, answers decoded, store opens per answer (40 answers, fixed clock) | 4.00, 2.00, 4.00 | 1.00, 1.00, 1.00 | the builder |
| One finish | 1.71 s, 1.31 s | 0.62 s, 0.80 s | the builder |
| Export of the 8-session person | 0.93 s, 0.96 s, 1.39 s, 1.55 s | 0.37 s, 0.41 s, 0.26 s, 0.37 s | the builder |
| One battery test (EssenceIsEnough full battery) | 45.5 s (read audit); 52.7 s (local) | about 12 s (read audit); 9.7 s (local) | local auditors |
| test_pipeline | 66.3 s | 20.8 s | read audit |
| Comparison tool (31 tasks, 734 outputs, 0 differences) | 717 s and 445 s (builder); 864 s (local) | 319 s and 287 s (builder); 281 s (local) | the builder, local |
| Polar table, reading the stores (313 people) | 1,319.5 s (once; the old run needs about 22 minutes) | 9.7 s | the builder |
| Polar table, scoring | 45.3 s (score only 44.3 s) | 35.5 s (score only 36.1 s) | the builder |
| rebuild-readings (313 people) | 19.0 s, 18.6 s (builder); 57.7 s, 57.1 s (local) | 13.1 s, 12.4 s (builder); 30.8 s (local) | the builder, local |
| uprofile suite | 34.1 s | 21.5 s | local |
| Fresh profile store | 94, 35, 39, 40, 36 ms | not changed (a copy of a ready store: 16 ms) | read audit |

Earlier work, pull request #11 (docs/audit/dead-code-perf/review.md): the whole server suite
(161 tests) 121 s down to 89 s; one answer request about 31 ms down to about 13 ms. Step 1 builds
on that.

Output checks behind the "after" column (all by the builder unless noted): the finish result and
the full export are byte-equal with a fixed clock and ids (two runs); the export of the 8-session
person is byte-equal; the polar table for 313 people is byte-equal (72 MB); the scoring alone is
byte-equal; rebuild-readings tables w_value (77,466 rows), w_take (10,425), w_stored (25,102) and
w_pooled (4,371) have 0 differing rows, and w_meta (313 rows) is equal except built_at. The
comparison ends "PASS: checks 1,2,3,4,5,6, 31 tasks, 734 outputs compared, 0 with differences",
and allowed.json is unchanged (142 entries). Nothing stored changes: no key, value, format,
version or migration.

## 5. What still costs time, and the route to "nearly instantly"

Where step 1 stands (the builder's profiles; load 2 to 4): one answer about 21 ms to 26 ms (381
answers 7.9 s to 13 s; profiled 10.05 s); one finish 0.6 s to 1.1 s; the server suite on one
processor 8.5 to 11 minutes (508 s quiet, 651 s loaded); every check on four processors 234 s;
the comparison 287 s to 319 s; the polar table 9.7 s to read plus 35.5 s to score;
rebuild-readings 12 s to 13 s; the headless renderer check plus the explorer tests 234 s; the
intake volume tests about 60 s.

Of the 10.05 s profiled answer phase, 7.4 s is Runner _path (called twice per answer). It holds
the 6.4 s profile read, of which 5.1 s is ProfileStore snapshot (opening the store 2.7 s; the
Registry rebuild 1.0 s, 2.6 ms per open; the "no such subject" check 1.3 s, 3.5 ms per answer of
a known person; open_snapshot and as_of_view 1.3 s; Runner answers 1.4 s; pivot_sql 0.31 s).

The route, in the order I would take it. "Measured" is a figure an auditor measured; "estimate"
is not measured.

| Step | What | Figure |
|---|---|---|
| 1 | Independent read of every new cache for stale or leaked values. It was started twice and stopped when main moved. It is the first item of the engineering track. Several caches return shared objects, and the builder did not prove that no consumer edits them (insights items hold r["modules"] and r["basis"] by reference into the cached rules) | no time gain; it protects the gains already taken |
| 2 | Run the checks through tools/run_checks.py, with --serial before a release | measured: 234 s for 1,397 tests on four processors |
| 3 | Remember the profile between answers, by a write counter. Removes the one remaining profile read per answer. Needs a rule for a second process writing the file and for the date rolling over | estimate: about 40% of the 9.6 s answer phase; 5 s to 6 s for 381 answers, about 15 ms per answer (local auditor) |
| 4 | Skip the "no such subject" check when a person is known to have answers | measured: 1.3 s of the 10 s profiled answer phase (3 ms per answer) |
| 5 | Pass the answers and pending list already computed in save into next question so _path runs once per answer (already partly done by the builder) | measured: _path is 7.4 s of 10.05 s profiled; est. gain not given |
| 6 | Read only the profile keys the exams use | no figure in the sources |
| 7 | Stop fetching and tupling the registry rows on each open; stop pivot_sql asking the store's rows each open | measured: Registry 1.0 s and pivot_sql 0.31 s of the profiled answer phase |
| 8 | Decode stored answers once (330,000 json loads per battery) | measured: Runner answers 1.4 s of 10.05 s profiled |
| 9 | Polar scoring in four processes, plus skip shown() for items with no show_if | estimate: 16 s down to about 4 s (local, on its 15.6 s figure). The builder measured 35.5 s of scoring, so a quarter would be about 9 s (my arithmetic; an estimate) |
| 10 | Polar read restricted to module "subject" | estimate: 0.3 s instead of 3.8 s |
| 11 | Chart driver stub subprocesses in tests (315 spawns for 35 births) | measured: about 10 s of an 81 s profile |
| 12 | Split the Population class fixture (the longest unit, 37 s to 40 s) | it is the floor under the four-processor suite time |
| 13 | Browser exam-flow checks side by side | measured: 37.5 s down to 14.3 s |
| 14 | Renderer waits replaced by waits for the frame count, shot by shot | estimate: 147 s down to about 60 s to 90 s |
| 15 | Test sleeps, per-class RSA keys, copied store template | estimate: under 1 minute on the whole suite (read audit) |
| 16 | A connection per web request (D2) | measured: 437 s down to 353 s on one processor; almost nothing on four |
| 17 | The order of same-second sessions (D1) | no time gain; removes a random failure |

Intake volume tests are slow by design and cannot be shortened without changing what they check.

Estimates in the sources for the end state: with a suite four times shorter, the server suite on
one processor would be about 380 s and split about 105 s, every check about 140 s, both engines
about 4 minutes (W2 estimate). Whether "nearly instant" is reachable for the full suites is not
shown by any source; for one answer it already is (about 21 ms to 26 ms).

Separate finding: CI on GitHub has failed at the "Headless Astrolog" step on every commit since
2026-12-10, so the server suite has never run in CI. It was found during the audit and is not
caused by it.

## 6. How to run the checks now

The runner is tools/run_checks.py (the orchestrator's copy has sha256 c277d977d1d7f0b52ba12413b387206c96ac6a9665c1c717263142a7766f58dd,
the same as the cloud session reported). From its own text:

- `python3 tools/run_checks.py` : every suite, one worker per processor.
- `python3 tools/run_checks.py server intake` : only the suites named.
- `-j N` : set the number of workers. `-v` : list every test id and outcome.
- `--json FILE` : write ids, outcomes and seconds; the timings order the next run that names the
  file (`--times FILE` names an earlier file).
- `--serial` : each suite as one process, one at a time (the baseline to compare with).
- `--pg URL` : add the suite server-pg, the server suite again on PostgreSQL (start it with
  tools/local_pg.sh start).

It runs the server suite one process per test (per class where a class or module fixture exists)
and each module suite one process per class, longest first. Each unit gets its own temporary
folder, removed afterwards. Plain `python3 -m unittest discover -s tests -t .` stays a valid way
to run the server suite.

Known weaknesses:

- Per-process tests can hide a bug that shows only through state left by an earlier test. Run
  `--serial` before a release.
- A new suite folder is not found automatically; add it to PKGS or SUITES in the file.
- Two runners on one checkout collide at the tmp folder that modules/intake/tests/helpers.py makes
  inside the repository (W2-coll).
- The last edit to the runner (--pg keeps UPROFILE_TEST_PG_TLS; the "no test ran" guard; timings
  default to --json) was checked by W2 with a compile and small suites only. A full run and a
  --pg run after that edit are not confirmed. The merged tree's run of 1,397 tests was on SQLite.
- The split run with no timings file was not measured, and neither was the PostgreSQL suite in one
  process.
- The notes of the timing auditor describe a different file, run_parallel.py, meant for
  server/tests; the repository's runner is tools/run_checks.py, which covers the same ground and more.

## 7. What a fresh machine lacks

- timezonefinder==8.2.5 (server/requirements.txt). Without it: 5 failures (test_geonames
  BirthRoute test_manual_offset_reaches_the_engine; test_review_fixes BirthReentry, 4 tests), 1
  error (test_pg_hosting URLForms test_hosted_url_forms) and 2 skips.
- psycopg[binary]==3.3.10 (server/requirements-pg.txt). Without it no PostgreSQL run works.
- tzdata==2026.6 is not in pip list, but no test failed for it.
- PyJWT, cryptography and jsonschema are present at their pins.
- The Astrolog build: 2 server tests skip without it.
- A TLS PostgreSQL (local_pg.sh start --ssl, not tried): 1 test skips without it.
- On GitHub, the CI step "Headless Astrolog" has failed on every commit since 2026-12-10 (section 5).

The decision to install the two packages in the setup step is D3.

## 8. What was not checked

By the builder and the auditors, as they reported it:

- An independent read of every new cache for stale or leaked values: started twice, stopped when
  main moved. It is the first item of the engineering track. The builder found no mutation of the
  shared objects by reading and by the suites, but did not prove none exists in every consumer
  (insights items, r["modules"] and r["basis"]).
- A second process writing the profile in the middle of one answer call: not tested. The answer
  would be built on a profile a few ms old.
- A file rewritten with the same size inside the file system's clock tick is not seen by the
  stamp caches (stated in the docs; not a realistic case).
- Why the kept SQLite connection (E9) changed a Da'at result: not investigated by the read
  auditor. The builder explains it from reading as the clock tie, but did not rebuild it and run
  it with the gap.
- The server suite on an unmodified baseline in the local audits: the 40 minutes is the owner's
  figure; the local auditors measured one test, one battery and test_pipeline. The builder's and
  W1's baselines are whole-suite runs of 252 tests (2,372.2 s to 2,489.6 s and 1,365 s).
- PostgreSQL in the local audits: nothing was run. The builder ran the server suite and the
  profile-store suite on its own PostgreSQL (253 tests in 907.127 s, 129 tests in 162.990 s).
- Astrolog and real chart engines: stubs were used. The browser tests (test_exam_flow_browser)
  and tools/explorer were run only as the suites run them, and were not profiled.
- Per-answer cost with a large profile history: the store used for the answer measurements was
  empty at the start.
- Intake, the visualizer resolver beyond its loaders, the babylonian and jyotish engines, the
  vanilla-JS explorer, tools/compare/run_tree.py internals and the PAS replay algorithm itself
  were not read in detail by the read audit.
- The final fixed-key version of the first local experiment was not re-run against all 252 server
  tests and the comparison (only uprofile 128 and 28 other tests); the builder's later runs cover
  the final tree.
- The F7 parallel run and --reuse-old in the read audit: not run there (later covered by W2 and
  the builder).
- Template databases for PostgreSQL: tried by W2, no gain; not recommended.

By the author of this record:

- I read the five sources and the earlier audit record. I ran nothing and changed nothing in the
  repository. The status of each finding comes from reading the builder's done and not-done lists
  against the audit reports; where they do not settle it, the row says "Not confirmed".
- Whether the code on main matches the builder's report line by line: not checked here.
- Where the sources give different figures for the same thing (the server suite before the fixes:
  1,365 s, 1,511.3 s, 2,372.2 s, 2,489.6 s; the polar scoring: 15.6 s profiled in the local audit,
  against 45.3 s down to 35.5 s from the builder; the comparison before: 864 s, 717 s, 445 s),
  I give them all. They were measured on different trees, machines and loads, and I did not
  reconcile them.
