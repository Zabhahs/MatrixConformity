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

### Structure (Tree of Life), from `docs/audit/council/resolution.md`
- [ ] Ratify the Ari-tree station table (all three council members agree on every station).
- [ ] Accept the derived Ari path letters, or supply a traditional source such as Kaplan's Ari diagram.
- [ ] Ratify the four worlds as pipeline stages, each one a whole tree.
- [ ] Route the inputs below Keter (QCAE, RAADS-R, SOI-R, Anima/Animus, intake) via Bet to Tiferet, or leave them off-path.
- [ ] Adopt or reject the proposed feeds for the 12 empty paths.
- [ ] Rahu / Ketu as the Teli (keeps the planets at seven)?
- [ ] Add the proposed `kabbalah.sefer_yetzirah` lexicon tradition (62 entries)? If yes, its 22 path entries must first be regenerated on the Ari table.
- [ ] Keep the Netzach/Hod shares in the face and feet zones on the new basis, or move them to Yesod.
- [ ] Partzufim mapped to emergence stages (coordinator's version) or as groups of stations (reconciler's narrowed version).
- [ ] Amend `OBJECTIVE.md` §4–5 and `docs/modules/symbols.md` to match the ruling?

### Exams and overlaps
- [ ] Overlap rulings applied: 2 merged (gender, date of birth), 92 kept, 4 dropped. Still open (`docs/audit/overlap-council/resolution.md`):
  - A. Split-response merges `qcae7-raadsr68`, `qcae8-raadsr44`, `qcae19-raadsr6` (kept, because the construct member showed a shared answer breaks the QCAE/RAADS-R cross-check)
  - B. Merges only the psychometric member proposed: `qcae24-25`, `qcae21-23`, `pasq22-29-57`, `pasq30-52`
  - C. Kept groups where one member voted to drop: `qcae3-raadsr3`, `raadsr62-4`, `pasq52-raadsr69`, `pasq62-raadsr21`, `pasq33-qcae29`
  - D. `paibor10-pasq47` dropped against one vote to keep it
  - E. Keep the five "opposite pole" to "same construct" relation corrections?
  - F. PASQ 57 is tagged "now" but asks about school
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
- [ ] **Tiferet relay and Yesod gather steps** (tree ruling): every value reaches the outputs only through Yesod; outputs read a module directly only for provenance. 51 reads into Malkhut bypass Yesod today. The changes, file by file, are in `docs/audit/council/resolution.md`: the resolver in `clarity-and-scene.md` §6, `route` in explain and `insights.*` inputs, gates applied once in the gather, `skybox`/`metals`/`forms`/`motion`/`familiar`/`style`/`clarity` maps reading gathered keys, `extra.*` renamed to `jyotish.extra.*`, the intake manifest becoming Hod's `intake.*` namespace, and `insights check` verifying each required key has a route.
- [ ] **Renderer**: WebGL scene using the shaders and the PS1 / Valheim style; emergence stages; familiar; skybox.
- [ ] **Write-up engine**: no templates yet.
- [ ] **Exam runner backend**: the prototype's exam screens with real storage, ask-once and divergence text boxes wired to `modules/consistency`.
- [ ] **Jyotish driver outputs**: RAMC/MC and planetary latitudes, so the skybox stops approximating ecliptic tilt and lagna azimuth (`docs/visualizer/astrofait-render.md`).
- [ ] **AstroFAIT widget**: daily armillary PNG (phone widget) and zoom-out view.
- [ ] **Instrument item banks into exams**: `modules/instruments/jungian.json` (68 items), `borderline_pas.json` (73 items). All are drafts without validation; pilot sizes are in the documents.
- [ ] 39 insight rules wait on module values that don't exist yet (`docs/modules/insights.md`).

## 4. Housekeeping
- [x] Update `docs/system-map.html` and `docs/ARCHITECTURE.md` with the new modules, then republish the artifact.
- [ ] PASQ client files (`pasq*.js`, `pasq*.htm`) are kept outside the repo: PASF copyright, no reuse licence.
- [ ] `modules/consistency/registry/items.json` records doc line numbers, so any edit to a module doc fails CI until `python3 -m consistency build` is rerun (from `modules/`).
