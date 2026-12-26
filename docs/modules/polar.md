# Polar scorer

Code: `modules/polar/` (Python 3 standard library). Design: `docs/design/polar-axes.md` (for the
owner) and `docs/design/polar-spec.json` (the builders' spec); the key review is
`docs/design/polar-key-review.md`.

**What it is.** An internal tool for the owner. It reads people's answers and works out where each
person sits on the 21 polar lines (each from one pole to its opposite, −1 to +1), the point in the
pole sphere those lines give, a few display-only ghosts, and the PAS's own three axes as one extra
view. It writes the explorer's data file. It writes nothing to the profile store and changes no
other store: the databases are read from a private copy. Answers in, positions out: no step reads a
profile key that holds a score, or a questionnaire score.

**Where on the tree the positions are made** (`polar-axes.md` section g; resolutions T1 and X4). The
15 cross-sphere lines are pooled at the Yesod gather at every descent and never stored: each sphere
works out its share from its own answers, and the gather's POOL step adds the shares up. The 6
one-sphere lines are worked out where read by their home modules (anima_animus for MF, DRAW and FACE,
on Tav; soir for SEX, on Tzadi; raadsr for SENSES and MANNER, on Nun) and never stored. This module is
the rule and the key those call as a library: `home.py` (group 7, 2026-12-20) is the part the home modules
`readings.py` call. The 6 lines are keys of their home (`anima_animus.polar.mf`, `.draw`, `.face`,
`soir.polar.sex`, `raadsr.polar.senses`, `.manner`) and the 40 shares are `<module>.polar_share.<LINE>`
(pas 15, raadsr 8, borderline 8, anima_animus 6, qcae 3); all are held `passage` in the registry and stored
by no take. The POOL step is built (group 8, 2026-12-26: `modules/descent/pool.py` makes the 15 positions `polar.people` to `polar.care` from the shares that reach the Yesod gather, through `home.pooled`; `shown` counts every item the person can be shown on the line, as `score.py` does, X30). Real people's positions in the explorer's file are read from their own
gather (T7, step T7, 2026-12-26); the explorer works generated people's positions out from the answers with `score.py`, and what `score.py` computes is unchanged.

| File | Role |
|---|---|
| `data/lines.json` | the 21 lines: poles, meaning, group, direction, colours, `one_sided`, `scoring_kind`, `made_at` ("Yesod gather" or "read time"), `namespace` and `channel` (where each is made: `polar` on Tav for the 15; the home module and its exit channel for the 6), spheres; `made_at_note` says what is built |
| `data/key.json` | all 465 definitions: for each, its line and pull (d for a signed line, location for DRAW and FACE), or the reason it is left out |
| `data/rule.json` | the scoring rule, word for word from the spec, with its test vectors |
| `data/frame.json` | the frame: seven groups of three lines at right angles |
| `data/views.json` | the PAS's own axes (E-I, R-F, A-U), outside the frame |
| `build_data.py` | writes the five data files from the spec and the key scripts (`docs/design/polar-scripts`), and `check()` |
| `score.py` | the rule: one person's answers in, positions out (`item_entries` is the one place an answer is read into an item score; `score_items` and the shares both call it) |
| `home.py` | what a home module works out of the rule and key (group 7): `keys()` the 46 readings and what each is made of, `readings(module, answers)` its one-sphere lines and its shares, `share`, `line_record`, and `pooled` (the sum of the shares of a line, which the gather's POOL step will make) |
| `table.py` | the explorer export (the spec's `table_contract`) from the runner's store, export files, or a generated population |
| `synth.py` | the generated population |
| `starmap.py` | the weekly star-map print (the spec's `starmap` shape), one file per week kept in a directory |
| `cli.py` | `python3 -m polar check | score | table | synth | starmap` |
| `tests/` | `test_data.py` (the files), `test_score.py` (the rule), `test_home.py` (the home modules' readings against `score.py`), `test_table.py` (the export, the generator, the CLI), `test_starmap.py` (the print) |

The data files are the single source: the code reads them and repeats none of their content. Their
versions: lines-3, key-2, rule-1, frame-1, views-1. lines-3 (2026-12-13) is lines-2 with `made_at`
"Yesod gather" instead of "Da'at" for the 15 cross-sphere lines (T1), `namespace`, `channel` and
`made_at_note` added (X4), and FACE's poles renamed "My feminine or masculine side brings out my
best / worst" (P-24). lines-2 was lines-1 plus `made_at` and `spheres`. rule.json kept rule-1 when
the OPEN test vector's sd, band and confidence were corrected to the exact figures (0.799, 0.5537,
0.4463) on 2026-12-13: no position changes with it.

## Commands

Run from `modules/`:

```
python3 -m polar check
python3 -m polar score answers.json [--as-of 2026-12-12T23:59:59Z] [--line OPEN] [--brief] [--soir-form 5-point]
python3 -m polar table --runner-db ../server/data/runner.sqlite --profile-db ../server/data/profile.sqlite -o table.json
python3 -m polar table --export me1.json me2.json -o table.json
python3 -m polar table --synth 313 --seed 786 -o table.json
python3 -m polar synth [-n 313] [--seed 786] -o population.json [--js sample.js]
python3 -m polar synth -n 12 --seed 313 --behind none -o /tmp/polar-sample.json --js ../tools/explorer/sample/sample.js
python3 -m polar starmap --runner-db ../server/data/runner.sqlite --dir ../prints
python3 -m polar starmap --table table.json --at 2026-12-12T23:59:59Z -o print.json [--previous last.json]
python3 -m unittest discover -s polar/tests -t .
```

- `check` validates the data files: 465 definitions, each on at most one of the 21 lines, unit
  directions, each group's three lines at right angles, the frame tight (the sum of u uᵀ over the 21
  lines is 7 I), the PAS view (three lines at right angles, 20 PASQ items each, ids apart from the
  21), every keyed item's answer format in the rule, each format's written formula equal to the one
  its codes give, and the rule's three test vectors.
- `score` reads a JSON list of answer rows (`{exam, item, answer, before_16?, skipped?, via?,
  answered_at}`), `{"answers": [...]}`, or a file as `GET /api/me/export` returns it (its finished
  sessions).
- `table` and `synth` write the explorer export. Options shared by both: `--as-of` (the "now" row;
  default now, for `synth` the end of its anchor day 2026-12-12), `--made-at`, `--salt` (for
  `star_id`, default `polar-786`), `--behind all|now|none` (which takes carry the answers behind each
  line; default `all`, the contract), `--indent`, `--js FILE` (the same data as
  `window.EXPLORER_SAMPLE = …;`), `-o FILE`. A missing folder in the `-o` or `--js` path is created
  (also for `starmap -o`). The `.js` file's first line says it holds the same data as the JSON export
  the same command wrote; it names no file, because the two are often kept apart.
- `starmap` writes the weekly star-map print for the last Monday 12:13 UTC on or before `--at`
  (default now), from the same sources as `table` or from an explorer export (`--table FILE`, its
  people's answers as written there). With `--dir DIR` it keeps the print as
  `DIR/starmap-<week>.json`, reads the latest earlier print in DIR as last week's (near-centre stars
  hold their direction from it, `first_print` carries over), and refuses to write a week whose file is
  already there (the spec: one file per week, never rewritten). With `-o` it writes one file
  (`-` for stdout) and takes last week's print from `--previous`. The numbers are the explorer's
  button's (polar-axes.md (h) 17; see the explorer's Exports); on the sample the two give the same
  stars (tools/explorer/tests compares them star by star).
- `--previous` must be a print of an earlier week; a print of the same or a later week is refused
  (the page's button refuses it too).
- **The run at the fixed weekly time** is set up when the print goes live (P-20, put to the owner),
  not before. Then a scheduler on the machine that holds the runner's store (for example a cron line
  `13 12 * * 1  cd …/modules && python3 -m polar starmap --runner-db … --profile-db … --dir …`, in
  UTC) runs the command once a week. Nothing in this repository sets that schedule up, and the static
  page has no timer: its button writes the print when pressed.

**The explorer's bundled sample** is `tools/explorer/sample/sample.js` only: 12 generated people,
seed 313 (both numbers from the owner's register), about 1.2 MB, written by the second `synth` line
above (the JSON written with `-o` is not kept; put it anywhere outside the repository). Twelve is the
smallest count, among the register's numbers, at which the sample shows every view: trails (every
person has three or more takes), hollow points, one-sided flags, the observer twin, the ideal and
before-16 ghosts and the PAS view. At 1,208,027 bytes it is above the aim of under 1 MB. Measured on
2026-12-13: 9 people with seed 313 come to 978,936 bytes and pass the same data checks in
`test_compact_sample.py` (the browser checks were not run on them). The sample stays at 12: the owner
settled it on 2026-12-13 (statement 24, P-49 of `docs/OPEN-ITEMS.md`): "1.2 is fine. I dont care." It has no intersex person (that value first appears much later in
a population). Regenerate it whenever the data files or the generator change;
`tools/explorer/tests/test_compact_sample.py` fails until it matches the command again.

The full population is not kept in the repository. `python3 -m polar synth --behind now -o
population.json --js sample.js` writes 313 generated people, seed 786, about 34 MB each; with
`--behind all` about 65 MB. The answers behind the earlier takes are left out with `--behind now`, and
the page rebuilds them from the answers in the file with the same rule (the spec's explorer step 2 has
it recompute anyway). The file's `export.answers_behind` says which. To look at it, open the page and
use **Open file…** on `population.json`.

## The export

One JSON file in the shape of the spec's `table_contract`: `export` (made_at, as_of, versions,
`generated`, and for a generated file `generator` with its seed and a note that the people are not
real), `key` (the 21 lines; all 465 items with line, d or location, format, wording, options,
reverse_keyed, show_if, and left_out for those on no line), `frame` (directions, groups), `rule`,
`views`, and `people`. Each person: `person_id`, `star_id` (salted hash), `about_you` (birth date,
time, time uncertainty, place with lat and lon, sex at birth, gender identity), `filters`
(orientation, sex now, partner presentation, the RAADS-R cover fields), `pasqb_poles`, `sessions`
(the finished ones), `answer_count`, `answers` (every row of the finished sessions, skipped ones
included; a row given on another form of its exam, the SOI-R 5-point form, carries `_meta: {form}`)
and `takes`. Each key item whose exam has other forms carries `formats_by_form` (SOI-R: `{"5-point":
"soir_count5"}`), so the page reads a 5-point answer on the 5-point scale.

A take is one row per day on which the person finished an exam session (as of the end of that day,
UTC), plus the row for now. Each take has `age_at_take`, `soir_form` (the form of the SOI-R answers it
uses: "9-point", "5-point", "mixed", or null when it uses none; resolution X2), `gathered` (a real person's only, T7: for each line the
gather made, its record at the take's date; below), and for every line: placed, position,
answered, shown, coverage, sd, half_width, confidence, one_sided, made_at and the answers behind it
(exam, item, answer as stored, answered_at, y, d, contribution, reverse_keyed); DRAW and FACE add
sum_e and n_eff, and there y is the endorsement e and d is the location l. Then `sphere` (x, fit,
visible_share, hidden_share, lines_placed), `ghosts` and `views`.

`gathered` is written for a person whose record holds a profile snapshot (a person from the runner store with a profile store, or from
an export file): `table.gathered_lines` runs the person's descent at the take's date, with Da'at's gates, and keeps the 21 positions: the
6 one-sphere lines are keys of their home module and the 15 are `polar.<line>`. Each is the gather's record (placed, position, answered, shown,
coverage, sd, half_width, confidence, one_sided; the 15 add `pooled_from` and `missing_sphere`). A line the gather made none of is left out. The
file's format name is unchanged: an older file has no `gathered` and is read as before. The snapshot itself is not written to the file.

Sources: the exam runner's SQLite store (`account`, `birth`, `exam_session`, `answer`) and, when
given, the profile store's `subject.*` keys from `v_current`, read for everyone in one query (birth data, sex at birth, gender
identity), both read from a private copy so the stores get no lock and no side files; files from
`GET /api/me/export`; or the generator. About-you: the profile store first, then the runner's `birth`
table; sex at birth and gender identity fall back to the person's own Anima / Animus routing answers
when the About-you screen was not answered. Filters come from the person's own latest answers.
Only finished sessions (status `finishing` or `scored`, with `finished_at`) are read; open and
abandoned ones are not.

## The rule in plain words

1. **Each answer becomes a number y from −1 to +1** in the direction of the item's own wording, the
   middle of its answer range at 0: (x − mid) / half for every numbered scale (AACS 0–10, TMF and
   presentation 1–7, agree and frequency 1–5, the two-year frequency 0–4, QCAE 1–4, PAI-BOR 0–3 raw,
   SOI-R 1–9 or 1–5 on the 5-point form); RAADS-R true now and when young +1, only now +⅓, only before
   16 −⅓, never −1; a forced choice (a) +1, (b) −1. "Unknown", skipped and missing answers are left
   out, never filled in.
2. **Each item has a fixed pull d** in the key: +1 if agreeing (or option (a), or the high end) pulls
   toward the line's second pole, −1 if toward the first. Reverse-keyed items need no extra step.
3. **The position** is the average pull, P = Σ d·y / n over the answered items on the line. Every
   answered question counts once.
4. **DRAW and FACE are read by endorsement**: e = (x − 1) / 4, and P is the endorsement-weighted
   average of the items' places on the line (stages at −1, −⅓, +⅓, +1; best face −1, worst +1).
   Endorsing only stage-1 statements gives exactly −1; an unendorsed figure bank adds nothing.
5. **Confidence**: coverage κ = answered / shown; the band h = 1.96 × spread / √n (for DRAW and FACE
   endorsement-weighted, with the effective n); confidence = κ × max(0, 1 − h).
6. **Placed** when at least half the items this person can be shown are answered, and never fewer
   than 3 (DRAW and FACE also need some endorsement). Below that the partial position is still given,
   to be drawn hollow and faint.
7. **One-sided flag**: no forced choice or two-ended scale among the answers, and every answered
   statement worded toward the same pole.
8. **The sphere view**: the least-squares point x over the placed lines (at least 3, not all in one
   plane), with fit (1 − residual / Σ p²), visible share |Σ p·u| / Σ |p| and hidden share 1 − fit.
   With all 21 placed, x is the mean of the seven group scatters, each turned to its place.
9. **Ghosts**, display only: the observer twin and the ideal ghost on MF (the observer form; AACS 1
   and TMF 2), and the before-16 ghost on SENSES and MANNER (each RAADS-R answer read as true before
   16, +1, or not, −1).

**Worked example: OPEN** for a person whose PAS R-F pole is F, so PASQB F21, F22 and F28 are shown
(eight items shown).

| Item | Answer | y | d | d × y |
|---|---|---:|---:|---:|
| PASQ 17 (feelings open and obvious / kept to myself) | (b) | −1 | +1 | −1 |
| PASQ 44 (want to talk about my feelings / reluctant) | (a) | +1 | +1 | +1 |
| Type mode IF_2 (feel intensely inside, show little) | 5 always | +1 | −1 | −1 |
| Type mode EF_3 (express appreciation openly) | 4 often | +0.5 | +1 | +0.5 |
| RAADS-R 43 (like to talk things over with friends) | true only now | +⅓ | +1 | +0.333 |
| PASQB F21, F22, F28 | (b), (b), (b) | −1 each | +1 | −1 each |

Sum −3.167, n = 8, **P = −0.396**: a lean toward "keeps my feelings to myself". The pulls spread
0.799, so h = 1.96 × 0.799 / √8 = 0.554; coverage 8 of 8; confidence 0.446; placed. For a person
whose R-F pole is R the three F variants are not shown: OPEN then has 5 shown items.

## The PAS's own axes: one extra view, outside the frame

E-I (Externalizer ↔ Internalizer), R-F (Rigid ↔ Flexible) and A-U (Acceptable ↔ Unacceptable),
offered as one right-angled group view, named as the instrument's own axes. The PAS's own key gives
them straight from PASQ answers: 20 of the 70 PASQ Primitive items per dimension, every item weighed
the same, option (a) always the first pole (`modules/exams/defs/pasq.json`, probed against PASF in
`modules/instruments/pasq_key.json`, which reports the pole from the count of (a) answers: 8 or more of
20 is the first pole). Each position is the signed mean of the person's answers on those 20 items by
the same code path as a line: (a) pulls toward E, R or A (−1), (b) toward I, F or U (+1); placed
from 10 of 20 answered. PASF's dividing line sits at +0.2 on this view. No stored PAS score is read.

**This view is not part of the 21-line frame and takes no part in the sphere view. It is the only
place where a question counts on a second line**: 49 of its 60 PASQ items also count on one of the 21
lines by their wording. The view's note in `data/views.json` says the same, for the page to show.

## Settled in code

What the design left to the code, and what the code found:

- **How the runner stores a RAADS-R answer.** `answer.answer` holds one of the four option values
  (`now_and_young`, `only_now`, `only_young`, `never`) as JSON; `before_16` is null. `before_16` is
  set only on a split response: when a decisions file merges a RAADS-R item into another item's
  wording, the runner stores the rating and Part B ("Was this true of you before you were 16?",
  Yes / No) on the merged item and copies them, `via` that item, to the RAADS-R row. With the default
  decisions only two cover fields are merged (gender, age), so no keyed item is. The before-16 ghost
  reads Part B when it is there, else the option (`now_and_young` and `only_young` are true before 16).
- **How PASQB shows only the variants of a person's poles.** Each Basic item carries `show_if:
  {item: primd1|primd2|primd3, equals: pole}`; primd1..3 are answered in the same session, prefilled
  from the person's PAS reading. The scorer reads the person's own primd answers (the latest) and
  counts a variant as shown, and its answer as used, only when its condition is met. With no pole
  entered yet, no variant of that dimension is shown.
- **Rows filled `via` another item** (ask-once copies) are not counted again: an answer counts once,
  on the item that asked it.
- **The answers used** for each item are the latest given answer on or before the as-of time; a
  skipped row is not an answer, so an earlier answer stands; "unknown" is an answer that counts as
  unanswered.
- **Two rows of an item with the same time:** the one later in the list counts. The stores list rows
  in the order they were written, so this is the row written last. The page does the same.
- **A row with no time,** when an as-of time is given, is left out: it cannot be shown to be on or
  before that time. Without an as-of time every row counts. The stores always write a time; this
  matters only for hand-made files given to `score --as-of`.
- **The form of an answer** (resolution X2): a row's `_meta.form` (the SOI-R "5-point") picks that
  form's scale; `--soir-form` (or `forms` in the code) names the form for rows that carry none.
- **Forced choice and two-ended scales** for the one-sided flag: a format coded a / b, and the
  definitions' bipolar scales with both ends named (AACS 0–10, TMF and presentation 1–7). The flag is
  false for DRAW and FACE and when nothing is answered.
- **The ghosts' items** are found from the key's own left-out reasons ("observer twin", "ideal
  ghost") and their lines from the rule's words; their d is MF's (every MF item pulls toward its
  second pole).
- **The OPEN test vector** in the spec gave sd 0.7987, h 0.5535, confidence 0.4465; exact arithmetic
  (and `docs/design/polar-scripts/examples.py`) gives 0.7990, 0.5537, 0.4463. On 2026-12-13 the spec
  and rule.json were corrected to the exact figures; the tests hold them.

## The generated population

`synth.population(n=313, seed=786)` answers the real definitions as the runner would ask them:
show_if branching, PASQB only after a finished PASQ session with primd1..3 from the person's PASQ
answers by PASF's probed rule, profile-filled items not asked when the About-you answers give them,
the Borderline PAS supplement only after a finished PASQ session, no PAS
Wechsler subtests, the RAADS-R cover's text fields skipped. People come from three latent tendencies
(centres in the pole sphere's space, read onto each line through its direction), three shared factors
and noise; MF leans with sex and gender identity; DRAW and FACE come from two figure banks whose
strength follows orientation; statements carry a small yes-saying lean. Some people take only some
exams, skip some questions or leave a session unfinished; about a third retake some exams later,
drifting a little, so trails exist. Observer blocks are not answered by the person; about one in
twelve of those who took Anima / Animus gets a later session (`respondent: "observer"`) holding the
Anima / Animus observer form, its six items leaning like the person's own MF with an observer's own
noise, so the observer twin can be seen (17 of the 313). These forms are drawn from a
separate random stream, so everyone else is the same as without them. The RAADS-R cover's prior
diagnoses (a text field) is answered by about three in five of those who took RAADS-R, from a short
list of generated answers ("none", "ADHD", "anxiety", "depression", "autism", "dyslexia"), from its
own random stream too, so its filter has values and nothing else moves. Same seed, same file. Every
generated file and person is marked `generated`, and person ids start with `gen-`. (The runner does
not ask observer blocks today, so a real export holds no observer form yet.)

## The explorer

Code: `tools/explorer/` (plain JavaScript and WebGL2, classic scripts, no libraries, no build step).
Design: `docs/design/polar-axes.md` sections d and e; the spec's `explorer` list, built in its order.

**Opening it.** Open `tools/explorer/index.html` in a browser, straight from disk: it loads the bundled
compact sample (`sample/sample.js`, 12 generated people; see Commands). For the full 313, write them
with `python3 -m polar synth` and use **Open file…**. If the sample is not there, the page says no
file is open, gives the command that makes it, and its controls do nothing until a file is opened. **Open file…** (or dropping a file on the page) loads any export written by
`python3 -m polar table` or `python3 -m polar synth` (the JSON, or a `--js` file). A file is read 16 MB
at a time and each person is parsed alone, so a file larger than a browser string (about 512 MB) still
opens; the answers_behind lists in the file are not kept (the Person tab works them out from the
answers with the page's scorer; the Check tab gives the count). A file that cannot be read says why
("file too large to read" when the browser runs out of room) and the status line names it; the scene
on screen stays and is named. `table` and `synth` print a note to stderr when the export is over
400 MB, with the lighter `--behind` that makes it smaller. Served over http
(for example `python3 -m http.server` in `tools/explorer/`), `index.html?data=URL` loads an export
from a URL. The lines, groups, directions, colours, rule, key and the PAS view all come from the export;
the page repeats none of them.

| File | Role |
|---|---|
| `index.html`, `explorer.css` | the page |
| `explorer.js` | state, views, drawing, mouse, filters, exports (PNG, CSV, star-map print) |
| `js/scorer.js` | the rule, ported line for line from `score.py`: positions for any as-of date |
| `js/scene.js` | WebGL2 point sprites and thick lines, the label layer, camera, picking |
| `js/glh.js` | shader and matrix helpers copied from `modules/visualizer/renderer/gl.js` (not loaded from there) |
| `js/data.js` | loading, people, the About-you fields for filters, CSV |
| `js/panels.js` | the right-hand tabs: Person, Lines, List, Parallel, Legend, Check |
| `tests/explorer_flow.js`, `tests/test_explorer_browser.py` | headless checks |

**Checks on load.** The rule's three test vectors run in the page; if one fails the page refuses to
draw: the stage and the panels are cleared, the header reads "refused: <file>", the status line says
so, and the Check tab opens on the failures. Then the page works out every take in the file again with its own scorer and
compares it with the export's numbers (placed, position, answered, shown, coverage, confidence,
one-sided, the sphere point, the PAS view); the Check tab and the status line give the count. On the
full generated population (313 people, 1,125 takes, with the observer forms), on the compact sample (12
people, 59 takes) and on 5,000 generated people (17,663 takes) none differ. Rounding follows Python's
`round(v, 4)` (ties to even), so 11/32 shows as 0.3438 in both.

**What it shows.**
- **Views.** The seven groups, each a plain 3-axis scatter with its six pole names, ticks at −1, −0.5,
  +0.5, +1 and a box from −1 to +1 (group 1 is the default). After them, set apart, the PAS's own
  axes, labelled as the instrument's own axes standing outside the 21 lines; it behaves like a group
  (scatter, hue, click-through to the PASQ answers behind each axis) and says beside it that here a
  question counts on a second line. The sphere view: all 21 lines and 42 pole names, each person the
  least-squares point of their placed lines, the readout giving the mean fit and, for a selected
  person, fit, visible share and hidden share; the last group chosen stays bold. In the sphere and fit
  views the readout card is folded to one line (the view, the count shown, the mean fit, and a warning
  if lines were moved by hand), so it covers less of the scene; "more" opens it and "fold to one line"
  folds it again (remembered per view while the page is open). The PNG always writes the full text. The free view: any
  three lines at right angles. The timeline view: birth date across (earliest born left; or age at the
  as-of date, youngest left, so a trail runs to the right as the person ages), two chosen lines up and
  deep at their exact positions, tick numbers in years; the List's "show in 3-D" opens it from a sort by
  birth date or age. "Fit to these people": the shown people's three principal directions
  (correlations), labelled as a view only that moves when people join and is never the sky frame.
  Points glide between views.
- **Left panel.** A bar at its top jumps to View, One or many, Filters or Channels. Filters come
  before Channels; Channels is closed by default, its heading saying what hue, size and shape show.
- **Channels.** Hue: any line (or a PAS axis) as the two-colour gradient through grey, or birth date.
  Size: answers (log), confidence, age, or none. Shape: sex at birth (default), gender identity,
  orientation or any other About-you field. Opacity: confidence of the shown lines (group, free and
  PAS views) or fit (sphere view). Hollow points: a shown line not yet placed. "Isolate line" recolours
  by one line and keeps only its spike.
- **Turn, zoom, pan.** Drag, wheel (toward the place under the mouse), right- or ctrl-drag; double-click a point to turn about it, a line
  to look along it, empty space to come back. While the camera looks along a double-clicked line (until
  a turn takes that line more than about 16 degrees from pointing at the viewer), its two names are written at the foot of the stage as
  "toward you: …" and "away from you: …", and the other names are pushed out from the centre along
  their own lines, each with a leader to its line's end. Pole names have a dark backing at full
  strength (also on far-side names, whose letters fade with depth but to no less than 0.65) and a dark halo round the letters. In the sphere view a pole name can be dragged to move
  its line (view only; the readout says so; Reset view restores the frame).
- **Hover and click.** The hover card (opaque): id, birth date, the three strongest positions in words,
  confidence; it goes when Solo or Compare changes the layout under the mouse. A click opens the Person tab: About-you, the 21 pole bars (dot, ± h band, n of N,
  one-sided flag, "not yet placed", the flags on their own full-width line under the bar's figures)
  and the PAS view's three; a click on a bar lists every answer
  behind it (a row of question id, full date, y, d, contribution, and under it the wording and the
  answer as shown across the panel's width; a "reversed" tag on each row
  with d = −1, whose agreement pulls toward the first pole; the questionnaire's own reverse-keyed mark;
  sorted by contribution) and
  draws that line over time (a point a week, each take marked). Then the ghosts' values and the nearest
  people over all 21 lines (root mean square difference over lines both have placed, at least 10),
  lit in 3-D, with how far apart their points lie in the current view against everyone shown; each
  person in that table is a light-blue link (underlined on hover) that selects them.
- **Spikes, trails, ghosts.** 21 spikes on hovered and selected points (and on everyone, up to 400, at
  close zoom); trails for selected people (weekly points, coloured by date, older faint; thick and
  bright with a ringed marker per take and the first and last dates at its ends, the person's spikes
  thinned while it is drawn; pole names keep off its take markers and the selection ring), and for
  everyone shown from the export's takes if asked; the observer twin and ideal ghost on MF and the
  before-16 ghost on SENSES and MANNER, joined by a dashed line, wherever that line is an axis or in
  the sphere view.
- **One or many.** Cloud (everyone passing the filters; a density haze above 800, drawn at half
  resolution, kept while the camera is still and left out while dragging, zooming or gliding); Solo
  (one person, the camera turned about them); Compare (2 to 5). With exactly two: an overview strip on
  top (the pair in the scene, the faint cloud behind them; a click there adds a third person), and
  under it the two as large stars side by side, each centred in its panel, its spikes only, drawn out
  to fill the panel at one scale for both, the eight longest spikes named by the pole they lean toward
  with their positions; a faint ring marks position 1 in the plane of the screen. From three people on,
  one panel. In Solo and Compare everyone else passing the filters stays behind as a faint cloud that can
  be clicked (a click picks in Solo, adds in Compare; a box under Channels turns it off), and a note on
  the stage says how to pick while no one is picked.
  Group markers A and B keep the mean of each line over the people shown when marked, with spikes.
  "Split into panels by" any About-you field (up to 9 panels).
- **Filters and sorting.** Birth date range, age at the as-of date, the date of a take, own and partner
  presentation, answers, minimum confidence (fit in the sphere view), and chips for sex at birth,
  gender identity, orientation, sex now, birth time (given, uncertain, not given), birth place, birth
  place hemispheres, birth place region, birth decade and the six RAADS-R cover fields; any line's range by brushing its
  row in the Lines tab (highlights by default; "brushed ranges filter" makes it a filter). The List tab
  sorts by any of these or any line, with a timeline of dots along the sort key; a row click selects.
- **Lines tab.** The companion strip: one row per line, pole words at the ends, the histogram of the
  people shown, a dot and band per selected person, group markers, the hovered person; brushable.
- **Parallel tab.** Every shown person's 21 values, one row per line with its two pole words at its
  ends (hover a row for the full words; up to 2,500 people drawn).
- **Region.** The export carries a birth place's name, latitude and longitude, no country. The region
  is worked out on the page from latitude and longitude by coarse boxes (Africa, Europe, Middle East
  with Iran and Turkey, South Asia, Central Asia, East Asia, Southeast Asia, North Asia, Oceania,
  Northern America, Latin America and the Caribbean); a place near a border can land in the
  neighbouring region, and the field's label says it is coarse.
- **Narrow windows.** Below 900 px wide (a phone, a small tablet) the header wraps onto two lines,
  the side panels start hidden, and "Left panel" and "Right panel" open them over the scene, so the
  scene keeps the window's width and nothing is off screen sideways.
- **Small screens.** Below 1250 px wide the side panels are narrower; "Left panel" and "Right panel"
  in the header hide them, and the right panel's left edge can be dragged wider or narrower
  (double-click for its usual width). In the sphere view, the fit view and a group view with all 21
  lines only the bold group's pole names are always placed; the others are placed where they fit and
  left out where they would print over another (the readout gives the count), and hovering near a line
  brings its two names up. In the sphere and fit views each of the other names has a short leader to
  its line's end, and names on the far side fade with depth.
- **List tab.** Columns #, person, birth date, age, sex and the sort key; when the sort key is already
  a column (birth date, age, sex at birth) the arrow marks that column and the last column shows the
  answers.
- **Legend tab.** The channels, each line's three nearest lines with angles, worked out from the
  export's directions, and where each line's position is made (pooled at the Yesod gather, built in group 8; or worked out where read in its home module, on its channel).
- **Time.** The as-of slider (a day per step; Play moves a week at a time) works everyone out again at
  that date with the in-page scorer; the export's date is the right end.
- **Exports.** PNG of the current view (with its readout written in the corner); CSV of the selected
  people, or of everyone shown when none is selected (About-you, filters, every line's position,
  placed, band, confidence, n of N, one-sided, the sphere point and fit, the PAS view); the weekly
  star-map print in the spec's `starmap` shape at the last Monday 12:13 UTC on or before the as-of
  date, with the decisions of polar-axes.md (h) 17 (taken by delegation on 2026-12-12; the
  ecliptic, brightness, radius and moment confirmed under P-18; the turn put to the owner under
  P-18t and drafted meanwhile; the print says so in `orientation_decided`): orientation ecliptic, the
  turn putting group 1 on the skybox's south, up and west, hold radius 0.12 of the full lean. The
  print records the key, frame, rule, lines and views versions. R is worked out from the export's frame (its rows are
  the directions of PEOPLE, EASE and OPEN) rather than written in; with frame-1 it comes out as the
  identity, since those three lines lie on x, y and z. The print carries `rotation_rule` and
  `rotation_check` (the determinant, and R u for each of the three lines against south +x, up +y and
  west +z). Chosen where the spec names nothing: magnitude = lean; a star is
  held only when last week's print is given to the writer (it asks; a print of the same or a later
  week is refused), otherwise none is held. The print is written when the button is pressed; nothing
  in a static page runs it at a fixed time. The fixed weekly run is `python3 -m polar starmap --dir …`
  (see Commands), set up when the print goes live (P-20); it gives the same stars as the button.
- **Where the positions come from** (resolution T7). Real people's positions come from their own
  gather: for a real person the page shows the `gathered` position of the take in force at the chosen date (the date slider, the trails, the
  person panel, the CSV), and a line the gather made none of shows as not placed. Generated people are worked out with the same
  library function (the page's port of `score.py`). The page's scorer also gives the answers behind each line, the sphere point, the ghosts, the
  PAS view and the check at load, for everyone; for a real person those still follow the answers, not a closed gate. So for a real person
the CSV's `<LINE>_placed` and `_position` columns follow the gather, while `lines_placed`, the sphere point, `fit` and the views follow the
answers, and the print's star takes direction, colour, confidence and placed count from the answers and only `built_without` from the gather.
The print made by `python3 -m polar starmap --runner-db` gathers at the print moment; the one made from a table file or the page uses the
`gathered` of the take in force at that moment.
- **The missing-sphere mark** (resolution T5). On each pooled line of a real person the person panel says "built without X", with the
  spheres named (a closed gate, no vessel, or no answer on the line; it is not a fault). The print carries the same as `built_without` on each
  star, from the person's placed gathered lines. Nothing is added to the person's own screen.

**The SOI-R form** (resolution X2). The export carries each SOI-R answer's form (`_meta.form`) and each
take's `soir_form`, and the key carries each item's format on the other form, so the page reads a
5-point answer on the 5-point scale, as `score.py` does. The SOI-R scorer writes the form on each take
(`observation.form`), so the profile in `GET /api/me/export` already carries it; `table.from_export` reads it
from the take of each session (a take's observation is `soir-<session>`) and marks that session's SOI-R answers
`_meta.form`. `modules/profile/uprofile/export.py` is unchanged. No source asks the 5-point form today: the runner
asks the 9-point form, so no stored take is 5-point yet.

**Tests.** From the repository root: `python3 -m unittest discover -s tools/explorer/tests -v`.
`test_compact_sample.py`: the bundled sample is what its command writes, is marked generated and is
small; in Chromium (`compact_flow.js`) it opens with no console error and each of the seven groups,
the PAS view, the sphere, free, timeline and fit views, Solo and Compare draw; a page with no file
open does nothing and throws nothing when every control, the mouse and the keyboard are used, and Play
starts no timer; at 420 x 820 the scene keeps the window's width, every header button is inside the
window and the side panels open over the scene. `test_explorer_browser.py` writes the full generated
population (313 people, seed 786, `--behind now`, about 4 s) into a copy of the page in a temporary
folder and runs `explorer_flow.js` on it (`MC_EXPLORER` names the copy). It
opens the page from disk with the sample (no console errors; test vectors; every take equal to the
export), switches all seven groups and the PAS view (six pole names each, none overlapping), opens the
sphere view (42 pole names at 1440x900, none overlapping; drags a line and resets; looks along MF), clicks a point
and reads the panel and the answers behind OPEN, applies filters and sorts the list, moves the as-of
slider, runs compare, split, channels, markers, a brush, the free and fit views, the exports, and loads
the sample once over http with `?data=`. `MC_SHOTS=<dir>` saves screenshots; `MC_BIG=<export.json>` also
loads a large export through the file picker, times it and counts frames. Also checked: a file whose
test vectors fail is refused with the stage and panels cleared and the file named; the region filter
and split; the timeline view (x ordered by birth date, y and z exact; age across with a trail; opened
from the List); the sphere view at 1100x700 (no pole names over each other, the bold group's six kept,
a hovered line's names brought up, the side panels hidden); Solo and Compare picked from the faint
cloud; the selected trail's dated ends; the "reversed" tag on every d = −1 row; the number boxes while
typing; the parallel strip's pole words; the observer twin in group 3 and the sphere view; zoom toward
the mouse (the point under it moves less than 6 px over six wheel steps), tick numbers off the axis
lines and pole names clear of the end ticks; the print's turn checked pole by pole and every star's
`dir` = R x / |x|. And: Compare with two (the overview with its faint cloud, both stars centred and
filling at least half the way to the panel's nearer edge, the hover card gone, a third person added
from the overview); all 21 lines in groups 1, 3 and 7 at 1100x700 (no overlaps, the group's six kept,
the count left out in the readout); pole names off a selected trail's markers for six people; the fit
view's leaders and the sphere view's far-side fade; the answers table, List headers, opaque hover card,
the Filters shortcut, Channels closed, and the right panel dragged 160 px wider; a file dropped on the
page with a person born in a place the sample does not have (Reykjavik: a new birth place chip,
region Europe); Play run to the end of the timeline; trails for everyone coloured by date; and the
print's "use last week's print" branch (confirm accepted, last week's file picked: the print names it,
keeps each star's first print, and holds only stars under the hold radius, at last week's direction).
In the sample no star falls under the hold radius, so the holding itself is checked only as "none
wrongly held"; the nearest-people links (contrast at least 7:1 on the panel, underlined on hover, a
click selects); the readout folded to one line in the sphere view at 1100x700 (at most 32 px high,
under 5% of the stage), opened (the full text with the selected person) and folded again, the PNG
text in full, the group view's card open; looking along FACE in the sphere view (the two captions at
the foot, every other pole name at least a quarter of the stage's smaller side from the centre, all
with the halo, none overlapping); the pole bars' flags on their own full-width line; and the page's
print at the export's date equal to `python3 -m polar starmap --table` on the same file, star by
star, with the same versions and wording; and the page's print refusing a previous print of the same
week. No real export exists yet, so every check runs on generated people.

**Large files.** With 5,000 generated people and `--behind now` (`python3 -m polar synth -n 5000
--behind now`, 557 MB, not kept in the repository) the file loads in about 6.3 s in headless Chromium
(software WebGL, no GPU), everyone is worked out again in about 1.3 s and all 17,663 takes equal the
export. Frames per second there, measured after the take check: about 22 turning with the haze, 40
while dragging (the haze is left out until the mouse lets go), 41 with the haze off, 30 with a still
camera; 60 drag moves took 2.1 s. The figure on a machine with a GPU has not been measured.
