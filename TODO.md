# TODO

The next round of work, collected from every agent report and module document as of
2026-12-10. Each line points to where the detail lives.

The owner wants to work with this project **through GitHub**: everything should be live and
testable from the repository (Actions, Pages, issues and PRs). A module that can't yet be run
or tested there is listed under "Modules to code".

---

## 1. Live and testable on GitHub

| Part | Runnable here | On GitHub today | To do |
| --- | --- | --- | --- |
| Chat + journal intake | yes, 83 tests | CI runs the tests | A workflow that takes an uploaded export and returns chunks (workflow_dispatch + artifact) |
| Consistency checker | yes, tests + CLI | CI | A workflow that checks a responses file |
| Insights engine | yes, 64 tests + `check` | CI | A workflow that renders insights from a profile JSON |
| Tree audit (`modules/structure/audit.py`) | yes | CI | none |
| Visualizer maps and schemas | validation only | CI validates samples | Needs the resolver and renderer (see §3) |
| Shaders | compile in headless Chromium | no | Shader compile check in CI (Playwright) |
| UI prototype (`ui/prototype/`) | static, opens from disk | no | **Owner:** turn on GitHub Pages (Pages on a private repo needs a paid plan) |
| AstroFAIT armillary | `render.sh` with a local build | no | Needs the Astrolog source and ephemeris in CI; licence decision first (§2) |
| Jyotish engine | builds with AstroFAIT supplied | no | Same as above; then a workflow that takes birth data and returns `jyotish.*` |
| PASF knowledgebase builder | synthetic mirror only | no | Decide whether a CI run against pasf.org is wanted |

## 2. Open decisions for the owner

### Licensing and access
- [ ] **Swiss Ephemeris licence**: AGPL (then the project is AGPL when distributed) or the paid professional licence. Astrolog is GPL v2+ and needs credits. The repo has no LICENSE file. (`docs/visualizer/astrofait-render.md`)
- [ ] **PASQ**: ask PASF for the Primitive and Basic scoring keys and permission to use the item text. The key is server-side (`iairesult.php`, `iairesultb.php`) and isn't public. (`docs/instruments/borderline-and-pas.md`)
- [ ] **PAI-BOR**: buy a PAR licence, or use the free alternatives drafted (MSI-BPD, LPFS-BF 2.0, PID-5-BF, PDS-ICD-11, ITQ). (`docs/instruments/borderline-and-pas.md`)
- [ ] **SL-TDI**: proprietary; find a licence or a replacement (24-item type-mode set drafted). (`docs/instruments/jungian.md`)
- [ ] Licence statements from memory need checking; publisher sites were blocked from this session. (`docs/instruments/borderline-and-pas.md`)

### Structure (Tree of Life)
- [ ] Ratify the Ari-tree station table. All three council members agree; the reconciler's version is in `docs/audit/council/resolution.md`.
- [ ] Ari path letters are derived from the Sefer Yetzirah classes, not taken from a traditional source; accept or replace.
- [ ] Add the proposed `kabbalah.sefer_yetzirah` lexicon tradition (62 entries)? (`modules/structure/proposed_lexicon_kabbalah.json`)
- [ ] Rahu / Ketu as the Teli (keeps the planets at seven)?
- [ ] Four-worlds scheme: YHVH or triad.

### Exams and overlaps
- [ ] Remaining overlap groups not ruled on by the council (`docs/audit/overlap-council/resolution.md`, `modules/consistency/overlaps.json`).
- [ ] TMF: accept the 11-point to 7-point change and set the neutral band. (`docs/instruments/jungian.md`)
- [ ] AACS item wordings, norms and sign convention; or agency/communion coordinates (McKenzie 2016). (`docs/research/anima-animus-routing.md` §4)
- [ ] Self-rated or observer-rated polarity as the conscious gender position.
- [ ] Anima routing rules C1 and C2 await ratification.
- [ ] SOI-R scoring: sum or average, 9- or 5-point.
- [ ] Borderline coordinate: formula, weights and range.
- [ ] Fidelity formula: ratify F_m = C·(0.30R + 0.30K + 0.40Q) or replace it. (`docs/visualizer/clarity-and-scene.md`)
- [ ] How the app responds to positive answers on self-harm items `dcs.5a`, `dcs.5b`.
- [ ] PASQ Basic score 6 of 12 maps to PASF's "o" (not quite compensated), which is not in `pas.md`'s four symbols; add it?
- [ ] `pas.normal_level`: rounded or unrounded. `pas.digit_symbol`: l/m/h or u/c.
- [ ] `qcae.split` sign direction.
- [ ] Settle where `OBJECTIVE.md` and the module documents disagree: anima axes, QCAE split, a RAADS-R "structure" subscale, Bollas constructs (7 vs 9).
- [ ] Rename or accept the proposed keys: `pas.formula`, `borderline.ampd.*`, `.icd11.*`, `.cptsd.*`, `.bollas.*`, `.features.*`, `.states.*`, `journal.*`, `consistency.*`. (`docs/visualizer/clarity-and-scene.md` §4.3)
- [ ] Journal key names disagree: `journal.word_count` against `journal.words` / `entries_count`.

### Display and product
- [ ] Profile JSON export holds every score. Should exports follow the no-numbers rule? (`docs/ui/frutiger-aero.md` §6)
- [ ] Words and pearl counts for magnitudes are the prototype's own bands; ratify. (`docs/ui/frutiger-aero.md`)
- [ ] Consent and retention terms; accounts; the observer flow.
- [ ] Geocoding service for birth place.
- [ ] Chat intake consumer (the analysis tool) and an `intake.*` profile namespace.
- [ ] `docs/modules/intake.md` against the code: resolve minimum length, Facebook reaction time, bracketed timestamps.

## 3. Modules to code

Specified but not code (no scorer, nothing to test on GitHub):

- [ ] **PAS scorer**: Wechsler subtests to NL29, the threshold charts and the formula string (`docs/modules/pas.md`). A provisional PASQ key from item wording, marked as provisional, until PASF's key or an empirical key exists.
- [ ] **QCAE scorer** (`docs/modules/qcae.md`)
- [ ] **RAADS-R scorer**: cut points 31/15/4/16, total 65 (`docs/modules/raads-r.md`)
- [ ] **SOI-R scorer**: blocked on the sum/average decision (`docs/modules/soi-r.md`)
- [ ] **Anima / Animus**: routing plus polarity, type and stage reads (`docs/modules/anima-animus.md`, `docs/instruments/jungian.md`)
- [ ] **Borderline composite**: blocked on the formula (`docs/modules/borderline.md`, `docs/instruments/borderline-and-pas.md`)
- [ ] **Universal Profile assembler**: gathers every `module.*` key; the Yesod gather step the tree audit requires (no direct reads into Malkhut).
- [ ] **Visualizer resolver**: profile to `scene.json` through clarity, sky, metal, form, motion, clarity compose and style (`docs/visualizer/*.md`, `modules/visualizer/schema/scene.schema.json`)
- [ ] **Visualizer maps read through Yesod**, not from the modules directly (tree resolution).
- [ ] **Renderer**: WebGL scene using the shaders and the PS1 / Valheim style; emergence stages; familiar; skybox.
- [ ] **Write-up engine**: no templates yet.
- [ ] **Exam runner backend**: the prototype's exam screens with real storage, ask-once and divergence text boxes wired to `modules/consistency`.
- [ ] **Jyotish driver outputs**: RAMC/MC and planetary latitudes, so the skybox stops approximating ecliptic tilt and lagna azimuth (`docs/visualizer/astrofait-render.md`).
- [ ] **AstroFAIT widget**: daily armillary PNG (phone widget) and zoom-out view.
- [ ] **Instrument item banks into exams**: `modules/instruments/jungian.json` (68 items), `borderline_pas.json` (73 items). All are drafts without validation; pilot sizes are in the documents.
- [ ] 39 insight rules wait on module values that don't exist yet (`docs/modules/insights.md`).

## 4. Housekeeping
- [ ] Update `docs/system-map.html` and `docs/ARCHITECTURE.md` with the new modules, then republish the artifact.
- [ ] PASQ client files (`pasq*.js`, `pasq*.htm`) are kept outside the repo: PASF copyright, no reuse licence.
