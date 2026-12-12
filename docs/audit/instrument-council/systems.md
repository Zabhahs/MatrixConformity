# Systems seat: demographics once (and where a new AACS module plugs in)

Source: VISION statements 3, 11 and 12. Two answers are asked once, on the existing birth-data
screen. They are stored on the existing account record and in the profile under `subject.*`
(Keter, beside `subject.birth.*`). Every instrument reads them from there.

## 1. Map: where demographics are today

| Where | What |
|---|---|
| `modules/exams/defs/anima_animus.json:353-409` (built by `modules/exams/build.py:319-335`) | routing items `sex_at_birth`, `sex_now`, `gender_identity`, asked in-session |
| `modules/anima_animus/routing.py:8-14, 96-120` | enums; steps 4 (identity), 5 (sex now), 6 (sex at birth); `_own_gender` |
| `modules/anima_animus/scorer.py:101-102` | writes `anima_animus.input.*` (registered at `modules/profile/uprofile/registry/axes.json:1282-1340`) |
| `modules/exams/defs/raadsr.json:312-347` | cover items `cover.age`, `cover.gender` (not scored) |
| `modules/consistency/registry/overlaps.json:4511-4621` | ask_once: cover.gender comes from `anima_animus.gender_identity` (value_map); cover.age comes from `jyotish.birth_date` |
| `modules/consistency/check.py:188-205, 285-303, 397`; `plan.py:45`; `scales.py:235`; `extract.py:150, 237, 343-352` | derivation of these values, the age check, the `sex` scale, the jyotish items in the registry |
| `modules/raadsr/scorer.py:76-103, 168-179` | `_gender` and `_age` (read the filled anima/jyotish answers) |
| `modules/insights/engine.py:216-247` | SOI-R norm row: sex from `anima_animus.input.sex_now`, then `sex_at_birth`; age from `subject.birth.date` |
| `modules/soir/norms.py:55-90`, `norms.json:2117+` | the norm table cell for a given (form, sex, age) |
| `server/examrunner/migrations/0001_init.sql:5-10, 33-50` | `account` (no demographics); `birth.date NOT NULL` (this is the age source) |
| `server/examrunner/app.py:86-89, 144-148, 255-363` | `/api/me`, `GET/PUT /api/me/birth`; `pipeline.py:363-392` writes `subject.birth.*` |
| `server/examrunner/runner.py:94-97, 133-160, 288-317, 472-507` | `profile_values` hook (used by fills/prefill), `_path`, `by_exam`, `consistency_responses`. `jyotish.birth_date` is never supplied, so in the server `cover.age` is always asked |
| `server/examrunner/pipeline.py:200-211, 290-295` | anima scoring from the session's answers |
| `ui/prototype/live.html:99-126`, `js/live.js:78, 230-341` | birth screen, which is also the first screen (`home → birth` when there is no birth data) |
| `ui/prototype/js/app.js:549-576`, `index.html:147` | sample prototype: the anima form's three selects |
| Homunculus line (VISION:79-82) | not in code yet |

Not demographics: `modules/visualizer/resolver/familiar.py:160-173` (the figure's sex), RAADS-R
"before age 16", `pasq_key.json:86` (item text) and `:4747` (probe marking), and the SOI-R/BPD
items about sexual behaviour.

## 2. Design

**Fields.** `sex_at_birth`: `male`, `female`, `intersex`, `unknown` (shown as "Prefer not to
say"). `gender_identity`, asked as "What sex or gender do you identify with?": Man (male), Woman
(female), Non-binary, Prefer not to say. These are stored as `man`, `woman`, `non-binary`,
`unknown`. Both use the existing enums (`routing.ENUMS`), so no new scale is needed. **Age** is not
asked. It is whole years from `subject.birth.date`, which the astrology side already requires.

**Store.** Migration `0004_demographics.sql` runs `ALTER TABLE account ADD COLUMN sex_at_birth
TEXT`, `... gender_identity TEXT` and `... demographics_at TEXT`. `PUT /api/me/demographics
{sex_at_birth, gender_identity}` validates against `routing.ENUMS`, writes the columns, and appends
a `subject` take with `subject.sex_at_birth` and `subject.gender_identity` (instrument "about you"),
following the pattern of `pipeline.birth`. `GET /api/me` returns both fields plus
`demographics: bool`.

**Auto-fill.** An exam item gets `profile_fill: {"key": <subject key>, "answer": bool}`. The
item leaves the path once `profile_values` holds the key. With `answer: true` the value is injected
at finish.
- `anima_animus.sex_at_birth` and `anima_animus.gender_identity`: answer true.
- `anima_animus.sex_now`: key `subject.gender_identity`, answer false. With no answer it routes as
  `unknown`, and step 6 (sex at birth) applies.
- `raadsr.cover.gender`: key `subject.gender_identity`, answer false.
- `raadsr.cover.age`: key `subject.birth.date`, answer false.

`consistency_responses` always injects `anima_animus.gender_identity`, `anima_animus.sex_at_birth`
and `jyotish.birth_date` (at = the finish time) when the session has not answered them. The
existing overlaps then derive cover.gender and cover.age, and `raadsr/scorer.py` needs no change.
`by_exam` injects the anima pair only when `anima_animus` is in the session.

**Fallback.** If a session needs a field the account lacks, it is asked in-session as it is today.
At finish, `app.finish` writes that answer back to the account, so it is never asked again.

**Consumers.**
- Anima/animus: unchanged. The inputs arrive filled.
- RAADS-R: unchanged.
- SOI-R norm row: `SOIR_NORM_SEX = ("anima_animus.input.sex_now", "subject.sex_at_birth",
  "anima_animus.input.sex_at_birth")`. Older profiles keep their reading. Missing reports
  `subject.sex_at_birth`. z is read as a distance with no cut (ruling). The existing cut sits at
  `insights/rules/soir.json:135-205` and `thresholds.json:165`.
- `engine.py:51` EXAMS gains `("subject.", "About you: sex at birth, identity, birth data")`.
- Homunculus: `subject.gender_identity` selects one of three forms, word for word from
  VISION:80-81:
  - man: "He who lashes out at the world, he makes something of himself!"
  - woman: "She who …, she makes something of herself!"
  - otherwise: "One who …, they makes something of themself!"

**UI.** The live birth screen becomes "About you": the two selects sit above the birth form. The
route goes `home → birth` while `!me.birth_data || !me.demographics`. The prototype `app.js` anima
form shows the two values read-only and drops "Sex now".

## 3. Instruments, registry, stored data

No item is deleted, so the registry and the overlaps are unchanged and need no rebuild for this.
`exams build` emits `profile_fill`. `validate` needs the schema key. Stored answers keep their
place (the `_path` rule). Scored sessions are not re-scored.

## 4. AACS (twelfth statement), systems side

A new module, `aacs`, holds six self-report items (wordings in
`docs/research/aacs/proposed-form.md`, 0-10 feminine-high). The TMF form stays. The registry exam
`aacs` (6 slots, `aacs11`) is currently read by `anima_animus/scorer.py:37,56` as `tmf_1..6`
(fixture `tests/fixtures/exam_form.json:6`). It is also mapped to anima_animus at
`insights/engine.py:111` and `visualizer/resolver/fidelity.py:228`, and noted at
`consistency/extract.py:52-57, 269-306` and `exams/build.py:362-366`. The slots pass to the new
module. The TMF keeps its own ids (`tmf_k`, registry null), so the server never used the alias.
Non-redundancy applies only against `paibor` and `borderline_pas`. A test asserts that no
ask_once/merge overlap joins `aacs` to them.

## 5. Tests and commands

- New `server/tests/test_demographics.py`.
- Edit `server/tests/test_pipeline.py:53-60` and `test_insights_review.py:37-53`.
- `modules/insights/tests/test_soir_norms.py:18-120`.
- `modules/exams/tests` (`profile_fill`, aacs def).
- `modules/consistency/tests/test_registry.py:38,61,83`.
- `modules/anima_animus` fixture.
- New `modules/aacs/tests`.
- `modules/profile/uprofile/tests/test_registry.py`.

Run:
- `cd server && python -m unittest discover -s tests -t .`
- `cd modules && python3 -m unittest discover -s <pkg>/tests -t .` for exams, consistency, insights,
  anima_animus, raadsr, soir, aacs and `profile/uprofile/tests`.
- `cd modules && python3 -m consistency build && python3 -m exams build && python3 -m exams validate
  && python3 -m exams build --check`

## 6. Checklist

**Demographics once**

1. `server/examrunner/migrations/0004_demographics.sql`: add three account columns:
   `sex_at_birth`, `gender_identity`, `demographics_at`.
2. `server/examrunner/app.py`:
   - Add the route `PUT /api/me/demographics`. It validates with `anima_animus.routing.ENUMS`,
     updates the columns, and appends the `subject` take (`subject.sex_at_birth`,
     `subject.gender_identity`).
   - `_me` returns both fields and `demographics`.
   - `finish` writes back in-session answers when the account columns are null.
3. `modules/profile/uprofile/registry/axes.json` (after `:3298`) and
   `modules/visualizer/schema/profile.schema.json:1297+`: type `subject.sex_at_birth` and
   `subject.gender_identity` as categorical, with the existing levels.
4. `modules/exams/schema/exam.schema.json:137`: add `profile_fill` (object: `key`, `answer`).
5. `modules/exams/build.py`:
   - `anima_animus()`: `profile_fill` on `sex_at_birth` and `gender_identity` (answer true), and on
     `sex_now` (key `subject.gender_identity`, false).
   - `raadsr()`: `cover.gender` (key `subject.gender_identity`, false) and `cover.age` (key
     `subject.birth.date`, false).
   - Then run `python3 -m exams build` and `python3 -m exams validate`.
6. `modules/exams/sequence.py:39`: add `"profile_fill"` to the list of copied keys.
7. `server/examrunner/runner.py`:
   - `_path`: skip an unanswered item with `profile_fill` when `profile_values` has its key.
   - `consistency_responses`: inject the anima pair and `jyotish.birth_date` (`subject.birth.date`)
     when absent.
   - `by_exam`: inject the anima pair when `anima_animus` is in the session.
8. `modules/insights/engine.py`:
   - `:218` new `SOIR_NORM_SEX` order.
   - `_soir_norm_sex`: Missing reports `subject.sex_at_birth`.
   - `:51` add the `subject.` row.
9. `ui/prototype/live.html:99-126` and `js/live.js:78, 230-341`:
   - "About you" selects with the option labels of §2, saved via `PUT /api/me/demographics`.
   - Route `home → birth` while demographics or birth data are missing.
10. `ui/prototype/js/app.js:549-576`: read-only sex at birth and identity; drop the "Sex now" select.
11. `docs/modules/server.md` §4: document the route, the columns and the fill.
12. Homunculus module, when it is built: choose the line form from `subject.gender_identity` (§2).
13. Tests:
    - New `server/tests/test_demographics.py`, covering:
      - validation;
      - migration on an old store;
      - the five items off the path;
      - the filled `anima_animus.input.*`;
      - RAADS-R `cover.gender_from` and `cover.age_from`;
      - SOI-R z from `subject.sex_at_birth`;
      - fallback with write-back;
      - an open session keeping its stored answers.
    - Update `test_pipeline.py:53-60` (account with no demographics) and `test_insights_review.py:37-53`.
    - Update `modules/insights/tests/test_soir_norms.py`: the subject key, the fallback, the missing
      key.
    - Add a `profile_fill` and sequence test in `modules/exams/tests`.

**AACS module**

14. `modules/instruments/aacs.json`: the six items, the 0-10 scale and the instructions, from
    `proposed-form.md`.
15. `modules/consistency/extract.py:52-57, 269-306`:
    - Registry exam `aacs` gets module `aacs`.
    - The slots take their text from `aacs.json`.
    - Remove the "read as tmf" notes.
    - Then run `python3 -m consistency build`.
16. `modules/exams/build.py`: add `aacs(reg)` (items `aacs_self_k`, registry `aacs.k`,
    `profile_key` `aacs.*`), list it in `build_all`, and drop the `not_included` entry at
    `:362-366`. Then build and validate.
17. Remove the `aacs → tmf_` alias in `modules/anima_animus/scorer.py:37,56`. Rename the fixture
    block to `tmf` with keys `tmf_1..6`.
18. New `modules/aacs/` (`__init__`, `scorer.py`, `__main__`, tests): it scores the item mean and
    `aacs.polarity = mean/10`.
19. Register the module:
    - `axes.json` modules list and keys.
    - `profile.schema.json` module.
    - `insights/engine.py:111` (`"aacs": "aacs"`) and the EXAMS row.
    - `modules/insights/rules/aacs.json`.
    - `visualizer/resolver/fidelity.py:228`.
20. `server/examrunner/pipeline.py:290-295`: add the job `if "aacs" in ans: score_aacs`.
21. Tests:
    - `consistency/tests/test_registry.py:38,61,83`.
    - The aacs non-redundancy test (no ask_once/merge with `paibor` or `borderline_pas`).
    - `modules/aacs/tests`.
    - Exams def test.
    - Profile registry test.
    - Server pipeline aacs job.
22. Run every test command in §5.
