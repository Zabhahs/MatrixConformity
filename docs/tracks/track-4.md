# Track 4: engineering

The owner's order of 2026-12-26: "initiate & oversee fable sessions to address incomplete features"
and, of the speed of the checks and the calculations, "Full optimization and efficiency audit - i
want it done NEARLY INSTANTLY. THAT IS THE GOAL. DO THAT WITHOUT COMPROMISING QUALITY".

This file says, item by item, what is done, what is not, and every decision taken. The branch is
claude/track-4-engineering. The figures are in `CHANGELOG.md` under "Not yet on main".

## Item 1: the cache review

State: done. Both halves are merged into the branch.

Done (the half under `modules/`; reviewer: a second independent Opus session):

- Every file-stamp cache (the registry file, the profile schema, the PASQ key files, the schema's
  symbols, the insights rules and lexicon, the write-up templates), the sync digest, the Axis
  objects, the pivot-view SQL, the polar view lines, the one-query polar read and the plain copy in
  modules/descent/passage.py were read with every caller in `modules/`, `server/` and `tools/`.
  None serves a stale value, and no caller changes a shared object. The caches hold definitions,
  never a person's values, and nothing in them depends on the date.
- Tried by script: a file changed on disk by the same and by another process; SYNC_VERSION raised;
  6 to 8 threads at once; the same id in two stores; a row changed by another connection. After the
  full server suite, each of the 463 objects still held equals a fresh read.
- Fault fixed (latent): three bounded memories could raise KeyError if a second thread emptied
  them between two steps. Reproduced only under a line tracer. Each now reads once.
- Eleven tests added for refresh and sharing conditions that no test guarded.
- One mutation is caught by no test and cannot be with today's files: a sync that rewrites the
  module rows in place writes the values already there.

Done (server half; reviewer: an independent Opus session that did not build step 1):

- The per-call profile memory, the frozen question list and the one snapshot per call were read,
  with every caller, and tried: a write between two answers, by the same app, a second app and a
  second process; two accounts in two threads, 40 answers each; a write inside one request. No
  stale value and no other person's value was served.
- Mutations in a scratch copy. A memory that is never cleared, kept at module level, shared by
  threads or not keyed by account: each is caught by an existing test. Three were caught by no
  test, and each now has one: the question list handed out shared, one person's wording written
  into the shared question, and a store never set up again after its file was deleted.
- Fault fixed: the "no such person" shortcut built a file address without escaping the path. With a
  store in a folder named `a%41` beside one named `aA` it read the other store and the person came
  back with no profile. Unlikely in production; real.
- Fault fixed: a store named by a `sqlite:///` address was not set up again after its file was
  deleted (from pull request #11).
- Work done twice: the shortcut and pull request #11's "sync once per file" did the same job. The
  shortcut is removed. An answer of a person with a profile went from about 7.0 ms to about 5.1 ms;
  an answer of a person with no profile yet from about 3.1 ms to about 4.4 ms (medians of two runs
  on a shared machine). Pull request #11's guard and step 1's remembered registry digest overlap
  only inside the server; the command line and the tests still gain from the digest, so both stay.
- The nine rows of `docs/audit/efficiency/review.md` that read "Not confirmed" are settled from the
  code and written into the record.

Found, not built (each is the owner's or the overseer's to decide):

- An older backup put back into the live store file while the server runs. Since pull request #11
  the server does not migrate that file again, and every profile read fails until a restart. Choices:
  (a) leave it, since the documents say to stop the server before a restore; (b) check the schema
  version at each open, one small query per use. Recommended: (a). Meanwhile: a restart cures it.
  Undo: none needed, nothing was built.
- Two tabs answering one session. If the other tab's answer lands between the save and the choice
  of the next question, the reply can offer a question that was just answered. Both answers are
  stored correctly and the next request is right. Choices: leave it, or read the answers a second
  time on every answer (step 1 removed that read for speed). Recommended: leave it.
- A settings file replaced with the same size and the same modification time (a copy that keeps
  times) stays stale until a restart. Choices: leave it as the documents describe it (no cost), or
  add the file's inode and change time to the stamp (small; changes documented behaviour).
  Recommended: leave it.
- Four older memories keep their first read for the life of the process: the passages registry,
  the item map, the item modules and the polar data. After an edit to the registry file in a
  running process they disagree with the caches that do refresh, until a restart. Choices: restart
  after changing data files (a deployment does), or stamp these too (more file checks per request).
  Recommended: restart.
- Seen in passing: ingesting the sample files warns that some readings "could not be worked out".
  The code before step 1 gives the same warnings. Not looked into.
- The same unescaped file address remains in server/examrunner/adapter.py (two places) and
  server/examrunner/geo.py (one place). It affects command-line queries, restore and the place
  database on unusual folder names. It is older than step 1.

Decisions taken by delegation (VISION 21st statement):

- Removed the "no such person" shortcut in place of repairing it. Why: the owner asked for speed
  without loss of quality, the shortcut had a fault and had become a net cost for a person with a
  profile, which is most answers. It changes no output and nothing stored. Undo word: "put the
  shortcut back" (revert commit 9cfbabd).

Decided on 2026-12-28 by delegation under the forty-first statement of `docs/VISION.md` ("You
have to make the decisions with the information I have given you"), passed on by the overseer.
These are no longer open:

- An older backup restored into the live file under a running server: left as it is. Undo word:
  "check the schema at each open".
- Two tabs answering one session: left as it is. Undo word: "read the answers twice per answer".
- The same-second tie (D1, and the order of the open sessions list): the order is to be made
  defined. Wherever rows are ordered by the whole-second time alone, the stable second key the
  table already has is added, so two rows made in the same second come back in the order they
  were made; one test per place; the 1.1 second waits in the tests then come out. State: to
  build, after the per-answer changes of item 3 are merged (both touch the same file). Undo: revert
  that commit.
- The removal of step 1's "no such person" shortcut: stands.

## Item 2: the CI repair

State: done. GitHub's check is green: run 52019369718, commit 863c2b8, 28 steps, 17 minutes 22
seconds.

- Cause, fix and figures: the block "track 4, item 2" in `CHANGELOG.md`.
- Who checked: a Sonnet session found the cause and reproduced it here at an 87-character path
  (the same three failures as on GitHub; 75 characters run, 76 abort). The lead applied the fix.
  GitHub's own run is the independent check.
- Decision taken by delegation: fix the Astrolog source (three lines) and not only the Python that
  calls it. Why: the brief says fix the cause; the source fix also covers the binary run by hand
  and by `render.sh`. Undo word: "revert the Astrolog path fix" (revert commit 863c2b8; CI then
  fails again).
- A second red check, on the next push (run 52021538472, commit 7d662d7), at the step "Every store
  test on PostgreSQL": `test_open_sessions_list` in server/tests/test_exam_flow.py gave the two open
  sessions in the other order. Cause (reproduced with a set clock): the clock keeps whole seconds.
  When a second boundary falls between the making of session a and session b, and the later write
  to a lands in b's second, the two have the same time, and PostgreSQL then gives them in the other
  order than SQLite. It is the same tie as decision D1, in the list of open sessions. Nothing in
  the review commits caused it; the test was unsteady. Fixed in the test the way the suite already
  does it: a 1.1 second wait before the write. The product's order of two open sessions touched in
  the same second is not changed: it belongs with D1, for the owner. Choices there: leave it (the
  list can show two sessions touched in the same second in either order); or break the tie by a
  second column, which changes the order a person can see. Recommended: decide it with D1.
- Not done: the 5 browser tests skip on GitHub (no playwright package there). They are taken up
  with the browser checks of item 3.
- Not checked: other unbounded writes in the Astrolog source.

## Item 3: speed step 2

State on 2026-12-28: STOPPED on the overseer's word (the owner is checking what uses the
allowance). Everything below is on the branch so that nothing lives only in the build machine.
NONE of it is accepted. The merged tree has not been run: no suite, no comparison.

- The shared test people (commits e1dba35 and b18f222): built, NOT ACCEPTED. The builder measured
  the server suite at 57.7 s on four processors once the people exist, about 110 s on a first run
  (119.9 s before). An independent reviewer reproduced three faults: a person built by old code
  could be kept under new code's key; the execute bit of a file, the `python3` on the path and
  the time-zone data were not in the key; the two-hour clean-up could crash tests that start
  together. The builder's fix (b18f222) was committed, and the builder was stopped while
  repeating the proofs. The fix has NOT been reviewed and its checks were not finished.
- What one answer costs (four commits, 80286d4 to b627354): built, NOT REVIEWED. The builder
  measured one battery's answers at 5.66 s, then 3.16 s, under the profiler; exports and stores
  byte-equal; the comparison passing. Its reviewer was stopped part way and gave no verdict. One
  edge the builder named: a malformed take in a sphere that was not asked for no longer makes a
  filtered opening fail.
- The browser checks side by side and playwright on GitHub: UNFINISHED. The builder was stopped
  while making one check steady: "landscape" failed once when the whole suite ran beside it.
  P6b (the renderer check's fixed waits) was not done.
- Not started: the same-second tie (decided above), the polar table in several processes, the
  batch route reading the profile once, the record's measured figure for the whole check.
- Measured, by a Sonnet session, on the integration head fba09d3, four processors, a loaded
  machine, real engines: one whole profile, finish plus the five result reads, about 0.71 s of
  processor time (finish alone about 0.32 s; 46 store opens are about 44% of it). Entering birth
  data: about 0.65 s more. One answer on the page's route: about 7.3 ms. Nobody has checked these
  figures a second time. The scripts were in the build machine's scratch folder, not in the
  repository.

To go on: review b18f222 and the four per-answer commits with a fresh reviewer each, finish the
browser checks, then run every suite, the one-process server suite and the comparison on the
merged tree before any pull request.

## Item 4: the runner's weak points

State: done, but for one point the overseer added on 2026-12-27 (below).

- Done: the runner covers three test folders it had missed (symbols, the explorer, the armillary
  sphere file); a test folder in no suite stops the run with its name; `--pg` runs the profile
  suite on PostgreSQL too; GitHub's check uses both. Figures: the block "track 4, item 4" in
  `CHANGELOG.md`.
- Written down, not built: two runs at once on one checkout; faults that separate processes hide.
  Both are in the runner's text and in `docs/modules/server.md`.
- Checked by: the lead, by running it (the new suites, a made-up unlisted folder, one full `--pg`
  run on a local PostgreSQL). No second reviewer read the runner's change.
- Done on the overseer's word of 2026-12-27: the six entries of `tools/compare/allowed.json` for
  the change X31 were of the kind "ignore" on wildcard paths in one task, so a real fault in
  Borderline's clarity numbers in that task would have passed. They now name the exact old and
  new value of each of their 668 places. The format had no way to say that in one entry, so the
  tool has one more kind of entry, changed_each in tools/compare/jsondiff.py (two lines of code,
  one test). The other 148 entries are the same byte for byte; 154 in all, as before.
  Proof: the comparison passes with 0 differences; with the resolver made to give 0.7 where 0.8
  is right, the task fails with 6 differences, where under the old entries it passed.
  Built by a Sonnet session; the lead ran the full comparison again on the merged tree.
  What it costs: a later intended change to these numbers means making the six entries again
  from the two result sets of a comparison run. The values are exact to the last digit and were
  made on this machine only; another machine could differ in a last digit.
  Undo word: "put the X31 ignore entries back" (revert commit dc42f7d).
- GitHub's check on the item 4 commit e4ef9a3: success, 8 minutes 43 seconds.

## Item 5: phase 18 (docs and housekeeping)

State: waits for the other tracks.

## Notes for every item

- The comparison with the old build ends with 12 differences on `main` itself (the overseer's
  message of 2026-12-26; cause: commit 04a02c9). The gate for this track is "exactly these 12 and
  no other". `tools/compare/allowed.json` is not touched.
