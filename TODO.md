# TODO

The state of the project as of 2026-12-10, after the build wave and its integration pass. Each
line points to where the detail lives.

The owner works with this project **through GitHub**: everything should be runnable and testable
from the repository. `.github/workflows/ci.yml` runs every test suite below on push, pull request
and manual run.

---

## 1. Built and tested

Every part below is code with a test suite that CI runs (step names as in `ci.yml`).

| Part | Station | Location | Tests in CI |
| --- | --- | --- | --- |
| Chat and journal intake | Hod | `modules/intake/` | 83 tests |
| Consistency checker | Da'at | `modules/consistency/` | 72 tests |
| Insights engine | Malkhut | `modules/insights/` | 106 tests, `insights check` (184 rules, 3 blocked; `docs/modules/insights.md` 11.4) |
| Tree audit | all | `modules/structure/` | `audit.py` and 17 tests |
| QCAE scorer | Chesed | `modules/qcae/` | 24 tests |
| SOI-R scorer and the author's norm tables | Netzach | `modules/soir/` | 42 tests |
| RAADS-R scorer | Gevurah | `modules/raadsr/` | 35 tests |
| Anima / Animus scorer | Yesod | `modules/anima_animus/` | 57 tests, plus a scored fixture validated against the schema |
| PAS scorer (Wechsler, PASQ, PASQ supplements) | Binah | `modules/pas/` | 48 tests |
| Borderline composite | Tiferet | `modules/borderline/` | 35 tests, plus a scored fixture validated against the schema |
| Jyotish engine | Chokhmah | `modules/jyotish/` | 12 tests on the stub driver (recorded output of a real build) |
| Exam definitions | | `modules/exams/` | `exams validate` and 24 tests |
| Universal Profile store | the vessels | `modules/profile/` | 37 tests, plus ingest, export and insights on the export |
| Descent: Tiferet relay, Yesod gather, provenance | Tiferet, Yesod | `modules/descent/` | 19 tests, plus a gather of the full sample |
| Write-up engine | Malkhut | `modules/writeup/` | `writeup check`, 12 tests, an HTML run |
| Exam runner backend (Google / Apple sign-in, dev login, geocoder, exams, pipeline, outputs) | | `server/` | 72 tests, end to end over HTTP, including the insights review |
| Visualizer resolver (profile to `scene.json`) | Malkhut | `modules/visualizer/resolver/` | 21 tests, plus both samples resolved and validated |
| GeoNames place database | | `server/examrunner/geonames_import.py` | full cities1000 build (cached monthly) and a search smoke test |
| Samples and JSON | | `modules/visualizer/samples/`, `modules/**/*.json` | samples against the profile schema; every JSON file parses |

Code without a CI step:

| Part | Location | How it is checked |
| --- | --- | --- |
| WebGL renderer | `modules/visualizer/renderer/` | `headless_check.cjs` in headless Chromium (Playwright), by hand |
| UI prototype | `ui/prototype/` | static; opens from disk |
| AstroFAIT armillary | `modules/visualizer/astrofait/` | needs a local Astrolog build (`render.sh`, from `modules/astrofait`) |
| Jyotish engine on a real build | `modules/jyotish/build.sh` | the tests compare against `build/drv` when it is built (ephemeris from `modules/astrofait`, or `ASTROFAIT`) |
| PASF knowledgebase builder | `tools/pasf_kb.py` | synthetic mirror only |

## 2. Owner decisions recorded as done

- [x] **No unordained rules; no legal content.** (`CLAUDE.md`)
- [x] **Scores are never shown to the subject on screen**; dates, periods and dashas are exact; a
  threshold is named only where crossing it is the point. (`docs/modules/insights.md` 10.1)
- [x] **JSON export carries the scores.** (`server/`, `GET /api/me/export`)
- [x] **Self-harm is handled in the analysis only.** No support card, no hotline text, no
  disclaimer: once the subject marks `dcs.5a` or `dcs.5b`, `borderline.flags.self_harm_positive`
  is raised in the analysis (insight BL-SELF-HARM-MARKED; write-up BL-SELFHARM, WHOLE-SELFHARM).
  Amended by the owner on 2026-12-12 for the Homunculus's conversation only (`docs/VISION.md`,
  third statement): there the Homunculus answers as the owner wrote, and ends the conversation
  with a referral card to support services. Not built yet.
- [x] **Accounts: Google OAuth and Apple OAuth.** (`server/examrunner/oidc.py`, `docs/modules/server.md`)
- [x] **Birth place: local GeoNames cities1000** geocoder; Nominatim and Google remain as fallbacks.
- [x] **RAADS-R gender** is the gender the subject identifies with (the merged Anima / Animus field).
- [x] **Demographics asked once** (**ruled**, docs/VISION.md eleventh statement): sex at birth and "What sex or gender do you identify with?" on the About you screen, stored as `subject.sex_at_birth` and `subject.gender_identity`; no instrument asks them again (`docs/modules/server.md` §4, Demographics).
- [x] **AstroFAIT widget dropped.**
- [x] **Tree of Life: the Lurianic (Ari) tree.** Decisions 1-3 (station table, derived path
  letters, the four worlds as pipeline stages) ruled by the second council
  (`docs/audit/tree-council-2/resolution.md`).
- [x] **Netzach and Hod keep their shares** in Malkhut's `face` and `feet` zones (Pardes 8:23).
- [x] **PASF probing has ended.** 125 requests were sent, the last ones rate-limited; the 96
  prepared probes will not be sent. (`docs/instruments/pasq-key.md` 7.6)

## 3. Owner decisions still open

### Tree of Life (`docs/audit/tree-decisions-explained.md`, decisions 4-9)
- [ ] 4. Inputs below Keter (`subject.*` into QCAE, RAADS-R, SOI-R, Anima / Animus, intake): via Bet to Tiferet, or off-path.
- [ ] 5. Feeds for the 12 empty paths: adopt all, some, or none.
- [ ] 6. Rahu and Ketu as the Teli.
- [ ] 7. The `kabbalah.sefer_yetzirah` lexicon tradition (its 22 path entries regenerated on the Ari table first).
- [ ] 8. Partzufim: the emergence stages, or station groups.
- [ ] 9. Amend `OBJECTIVE.md` §4-5 and `docs/modules/symbols.md` to the read / write rule.

### Architecture (`docs/audit/architecture-council/resolution.md` §6)
- [ ] Inputs below Keter recorded on Bet as a label (same question as tree decision 4).
- [ ] The `hod` row replacing `journal` in the fidelity tables and zone matrix.
- [ ] The Hod analyser's extractor model, and whether a cheaper one is tried on the benchmark.
- [ ] Whether text divergences are shown to the subject as prompts.

### Decisions council rulings to ratify (`docs/audit/decisions-council/resolution.md`; all proposed)
- [ ] Overlap leftovers A-F as applied (§2), above all the four C drops.
- [ ] Polarity: TMF 7-point, feminine high, the neutral band 3.5-4.5, self-rated as the conscious position (§3).
- [ ] SOI-R average, 9-point (§4).
- [ ] Borderline coordinate: structure and weights (§4); the council expects a revisit once the scorer runs.
- [ ] Fidelity `F_m = C·(0.30R + 0.30K + 0.40Q)` and the cross-check amendment (§4).
- [ ] Key names and the `OBJECTIVE.md` edits (§6).

### Thresholds set in the insights review (`docs/modules/insights.md` 11.4; all proposed)
- [ ] Anima / Animus: stage flat 0.3, polarity gap large two TMF points and small one point, inferior mode low 0.25.
- [ ] Borderline: coordinate high 0.5, criterion high 0.75 and low 0.25, Bollas high 0.75, feature high 2/3, state high 0.5, axis high 0.5.
- [ ] QCAE perspective-taking instability: 3 points between takes. Observation confidence low: 0.5.
- [x] SOI-R norms: **ruled** (docs/VISION.md, eleventh statement: no cut-off). A position, not a threshold: one insight, SOIR-NORM-POSITION, names the facet furthest from its group's mean and its side. Row from `subject.gender_identity`, else `subject.sex_at_birth`, else both sexes pooled; age from `subject.birth.date`, the nearest group outside a table (`docs/audit/instrument-council/resolution.md` A).

### Scorers and store
- [ ] Anima / Animus: the integration axis (keep in `extra`, give it a key, or drop it); type-ranking ties; per-observation confidence. (`docs/modules/anima-animus-scorer.md` 8)
- [x] AACS: **ruled** (docs/VISION.md, eleventh, twelfth and thirteenth statements). A new module, `aacs`, beside the TMF-based Anima / Animus form, which stays as it is; the six adopted wordings on 0–10, self form; not redundant with the BPD questions; the AACS and the TMF are separate readings, both asked (`docs/modules/aacs.md`; `docs/audit/instrument-council/resolution.md` C).
- [ ] Borderline: 0-1 readings for `anima_animus.projection` and `.stage` as coordinate feeds; the signal rules, feature-to-deficit grouping, QCAE blend weight and SOI-R weight; check the LPFS-BF, PID-5-BF and ITQ groupings, written from recall, against the scoring sheets. (`docs/modules/borderline-scorer.md` 9)
- [ ] PAS: note b's replacement symbol, note a's "3 points below"; PASQ `+` threshold, partial-answer scaling, the `?` formula mark, confidence base; the 10 self-rated-intelligence items; the `pasqbs` / `pasqc` scoring. (`docs/modules/pas-scorer.md`)
- [ ] RAADS-R: `extra.cover` copies the cover fields (name, address, phone) into the profile; keep or drop them. (`docs/modules/raadsr-scorer.md` 2.2)
- [ ] QCAE and RAADS-R do not prorate unanswered items; confirm.
- [ ] `qcae.perspective_taking_stability` (from the `ptarousal` block): add it to the profile schema, or keep it in `extra.proposed`.
- [ ] `jyotish.extra.frame` and `ecliptic_lat`: make them profile keys, or keep them in `extra`.
- [ ] Profile store: narrow typed rows; a population index; several observers for one polarity rating (latest or mean); `--pre-ruling-names`; a `clarity` module in the schema. (`docs/modules/profile.md` 9)
- [ ] Exams and write-up assumptions marked proposed (`docs/modules/exams.md`, `docs/modules/writeup.md` 6).

### Product
- [ ] The observer polarity form: build an invite (a link with its own token)? Without it, `anima_animus.polarity.observer` and `.gap` never reach the profile through the server. (`docs/modules/server.md` 10)
- [ ] The words and pearl counts the UI prototype uses for magnitudes. (`docs/ui/frutiger-aero.md`)
- [ ] `docs/modules/intake.md` against the code: minimum length, Facebook reaction time, bracketed timestamps.

## 4. Not yet live on GitHub

- [ ] **GitHub Pages is off.** The owner turns it on in the repository settings (Pages → Source:
  GitHub Actions). `.github/workflows/pages.yml` publishes the UI prototype and the renderer demo,
  and runs on `workflow_dispatch` only, so it is started by hand from the Actions tab.
- [ ] The renderer's headless check is not a CI step (it needs Playwright and Chromium on the runner).
- [x] The Jyotish engine is also checked against a real build in CI (Codespaces setup step), from the kept as a system module `modules/astrofait`.
- [ ] `python -m exams build --check` (exam definitions up to date with their sources) is not a CI step.
- Logging and a live deployment are being handled by other agents.

## 5. Module values still missing

From the insights review (`docs/modules/insights.md` 11.4): profiles built end to end through the
exam runner, the scorers, the profile store and the Yesod gather. 134 of 175 rules fire on at
least one test profile; 7 were blocked, and 3 are since the SOI-R norm tables came in (2026-12-12).

| Missing value | Rules | Why |
| --- | --- | --- |
| `pas.indirect.*` | PAS-INDIRECT | no scorer emits it (indirect assessment has no scoring) |
| `journal.content.*` | JOURNAL-CONTENT | no scorer emits it (nothing reads the content of the writing) |
| `intake.content.*` | INTAKE-CONTENT | no scorer emits it (the Hod analyser is not built) |

Defined, but not produced by the in-app battery (the rules run when the values come from
scorer input files or CLI ingest):

- [ ] `anima_animus.polarity.observer`, `.gap`: the observer form is not offered (§3, Product).
- [ ] `borderline.ampd.*` beyond empathy and intimacy: LPFS-BF 2.0 and PID-5-BF are not runner exams.
- [ ] `borderline.cptsd.*`: ITQ is not a runner exam.
- [x] `borderline.features.*`: all 24 come from the PAI-BOR runner exam (`paibor`) since its wordings
  came in from the Pittsburgh codebooks (`docs/research/pai-bor/source.md`), with
  `borderline.paibor.total` and the four subscale sums.
- [ ] `borderline.states.*` beyond `autistic_overlap`: GAD-7, PHQ-9, DES-B and B-PNI are not runner exams.
- [ ] `journal.*`, `intake.*`: the app's journal writes `journal.entries_count`, `journal.words` and `journal.span_days`. The
  other journal keys and `intake.*` have no upload through the server.

No key-name mismatches were found. The review fixed one pipeline fault (a PASQ take stored after a
Wechsler take in the same session hid `pas.digit_symbol`) and set 13 thresholds (§3).

## 6. Still to build

- [ ] **The Hod analyser** (`intake.*` and `intake.content.*`, architecture council §5).
- [x] **Instrument item banks**: the AACS bank is **ruled** (docs/VISION.md, eleventh and twelfth statements): the six adopted wordings, exam `aacs` (`modules/instruments/aacs.json`). The PAI-BOR is built: exam `paibor`, from the
  Pittsburgh codebooks (`docs/research/pai-bor/source.md`).
- [x] **Babylonian sky backup for Jyotish** (owner, 2026-12-10). Built: `modules/babylonian/`
  (engine and driver), `babylonian.*` at Chokhmah (at Hod since tree-council-4, 2026-12-13) (schema, registry, gather), the server's
  Babylonian reading on every birth (beside Jyotish when time and place are given), the Babylonian
  skybox and familiar tier, the armillary's Babylonian mode (`modules/visualizer/astrofait/sphere.py`),
  insights and write-up. The owner's ruling (D7): the reading complements Jyotish, it does not
  replace it; where only one reading can be shown, the one with the higher fidelity leads. Research:
  `docs/research/babylonian-sky/`; plan and decisions D1-D7: `implementation_plan.md`; module doc:
  `docs/modules/babylonian.md`. Still open:
  - [x] Heliacal events come from the Swiss Ephemeris `swehel` module (`swe_heliacal_ut`, SE
    2.10.03, `modules/astrofait/swehel.cpp`; D2), in place of the earlier arcus-visionis rule, so
    the Ptolemaic arcus visionis values no longer need checking against the *Almagest*. The Moon's
    crescent stays on Yallop's criterion (docs/modules/babylonian.md, Visibility).
  - [ ] SAA 8 / SAA 10 omen wording (incl. the EAE 20 Jupiter-in-eclipse line) was from search
    extracts. Now checked on ORACC (docs/research/babylonian-sky/alexander.md §4, §8): SAA 8 373,
    459, 370 and SAA 10 352 verified; the Jupiter line replaced by its attested wording (SAA 10 90
    r 10'–11', also SAA 8 300, 535, 316); the watch scheme corrected (morning = Elam). Still open,
    none found stated in SAA 8 / SAA 10: months I, VII, VIII, IX and XII of the month scheme (II,
    III, IV, V, VI, X and XI are attested and agree), the 13th-day and middle-watch assignments,
    and the tablet number EAE 20. The next source to check is Rochberg-Halton's ABCD (EAE 15–22).
  - [x] Owner review of the `proposed` choices: sign colours, the familiar creatures for seven
    signs, the date-only frame, the confidence values (0.35 / 0.45 / 0.55). Delegated by the
    owner and ruled by the Babylonian council: `docs/audit/babylonian-council/resolution.md`
    (sign colours by land; GreatOne fish, the other six kept; the unrouted Babylonian familiar;
    the date frame; confidence 0.40 / 0.45 / 0.55; date-only precision as a window range).
  - [ ] Fantastic forms per sign (council 2e), and the swallow-fish for Tails, wait for creature
    geometry (resolution §3).
  - [ ] M's observations (resolution §3): coverage counts date, place and time as equal thirds,
    though the lower levels hold 77 % and 79 % of the full reading's content; date + zone + time
    without a place is labelled the date level; the Babylonian retake count is fixed at 1; the
    server names Jyotish as the leading chart when both run, while the scene follows fidelity.
  - [ ] The sign-by-sign stone and wood lists (Heeßel 2005; the tabular part of VAT 7847 +
    AO 6448), the one possible cuneiform route to sign colours, not yet read (resolution §3).
  - [ ] Visibility beyond ±60° latitude is computed at Babylon (`swe_heliacal_ut`'s range); not put
    to the council (resolution §3).
  - [x] The Docker image builds both ephemeris drivers (2026-12-13: `server/Dockerfile`'s engines stage, with
    the headless Astrolog; built and run locally, `docs/DEPLOY.md`).

## 7. Future

- [ ] **A helper daemon.** A small language model trained as a helpdesk character: a little
  homunculus in a glass flask in the bottom-right corner of the UI that explains the interface.
  Later, the person's own profile data is distilled into its weights, so they can "speak to their
  soul". To do only; nothing is built yet.

- [ ] **The project's own matrix** (owner, 2026-12-12, `docs/VISION.md`, tenth statement; late
  stage). The AACS, the PAI-BOR and the SOI-R norms are filled in from their published sources for
  now. All three are to be resolved by developing them into the project's own "matrix" — hence
  "matrix conformity" — based on the owner's own psychometric tuning. Open; nothing is built yet.
- [ ] **The seven chakras as a mirror of the Tree of Life view** (owner, 2026-12-12,
  `docs/VISION.md`): tapping the soul brings the sefirot forward to show what each has revealed;
  the same view with the 7 chakras, to explore blockages. To do only; nothing is built yet.

## 8. Housekeeping

- [ ] `modules/consistency/registry/items.json` records doc line numbers, so an edit to a module
  doc can fail CI until `python3 -m consistency build` is rerun from `modules/`.
