# Resolution of the architecture council

Council of 2026-12-10 on two questions: the Yesod issue (how the Tiferet relay and the Yesod
gather become software) and the chat intake consumer (the analysis tool and its profile keys).

| Member | Position |
|---|---|
| Data / systems architect | [`data-systems-architect.md`](data-systems-architect.md) |
| Lurianic Kabbalah scholar | [`lurianic-scholar.md`](lurianic-scholar.md) |
| NLP / text-analysis engineer | [`nlp-engineer.md`](nlp-engineer.md) |

**How the council ran.** No agent tool was available in this session, so the chair wrote the
three positions one after another, each from its own discipline and its own reading, before
reconciling them here. Treat them as three briefs by one hand, not as three independent votes.

It builds on the tree ruling of the earlier council ([`../council/resolution.md`](../council/resolution.md),
§4.4 and §5), which stays in force. Everything below that the owner has not ratified is
**proposed**. The machine-readable form is in `modules/structure/tree.json` (`ruling.namespace_stations`,
`ruling.design_edges`, `ruling.gather_contract`, `ruling.proposals`). The check is
`modules/structure/audit.py`, which now fails when the design breaks.

---

## 1. Rulings at a glance

| Question | Architect | Scholar | NLP engineer | Ruling |
|---|---|---|---|---|
| Where relay and gather sit | pure functions over a snapshot, outside the SQL store | the same; the relay must stay a step of its own | indifferent; needs routes on `intake.*` | **`modules/descent/` (proposed package): `tiferet_relay`, `yesod_gather`, `descend`, `Provenance`**, over the store's `snapshot(as_of)` |
| Relay as its own step | could fold into the gather | must stay distinct (Sha'arei Orah 5:2; the letter Resh on every route) | indifferent | **distinct function, thin** |
| Scale fields (`aggregation`, `polarity_range` …) | travel with values, not as provenance | the vessel gives measure (EC 4:3) | needs `model`, `codebook_version` the same way | **carried by the gather as `measure`** |
| Jyotish as-of re-read | Chokhmah's job, not insights' | as the architect | | **a Jyotish as-of reader called by the gather** |
| Inputs below Keter | off-path; a label at most | Bet, by EC 1:2 seg. 5 | no preference; no hop through a composite | **recommend: record on Bet as an `input` label; no runtime hop.** Owner decides. |
| 12 empty paths | adopt only what a computation consumes | a channel flows when faces turn toward each other (Pardes 7:1) | uses Peh, Ayin, Qof, Mem | **adopt 4 (with the intake analysis), defer 5, reject 3.** Owner decides. |
| Intake consumer | two namespaces, evidence keys mirror targets, one observation per run | Hod describes; stations score; keep the subject's own words apart | hybrid: count, code with an LLM, pool | **hybrid; `intake.*` and `journal.*`; `claude-opus-5-5` in batches with structured outputs** |
| Text evidence at Da'at | | rises as *mayin nukvin*; changes measure, never values | agreement `A_txt` in K_m; `text` divergences; a `hod` fidelity row | **as the engineer proposes** |

---

## 2. Question 1: the relay and the gather as software

### 2.1 The descent

```mermaid
flowchart TD
  subgraph STORE["Universal Profile store (modules/profile, SQL): the vessels"]
    OBS[("observations, append-only")]
  end
  OBS -->|"snapshot(subject, as_of)"| SNAP["snapshot: profile.schema.json"]
  SNAP --> LET["letters: symbol bindings → symbol.active (via.key)"]
  SNAP --> DAAT["Da'at: clarity main phase (masach) → clarity.*; reads vessel metadata"]
  SNAP --> REL
  DAAT --> REL["Tiferet relay: subject.*, consistency.*, clarity.* (Bet 4), jyotish.* + jyotish.extra.* (Chet 14), pas.* (Yod 16), qcae.* (Lamed 17), raadsr.* (Nun 18), borderline.* — intact, never merged"]
  REL -->|"Resh 9"| GA
  SNAP -->|"soir.* — Tzadi 21"| GA
  SNAP -->|"intake.*, journal.* — Qof 22"| GA
  SNAP -->|"anima_animus.* — at Yesod"| GA
  LET --> GA
  DAAT -->|"gates"| GA
  GA["Yesod gather: as-of · gates · route stamp · measure · refuse unknown / Malkhut namespaces"]
  GA -->|"Tav 10"| MAPS["resolver maps: sky → metal → form → motion → familiar → clarity compose → style"]
  GA -->|"Tav 10"| INS["insights engine"]
  GA -->|"Tav 10"| WU["write-up"]
  OBS -. "provenance only" .-> PV["Provenance view: observed_at, confidence, retake_count, rater, source, instrument, items …"]
  PV -.-> MAPS & INS & WU
  INS -->|"insights.* (Malkhut's own record)"| OBS
```

### 2.2 Interfaces (proposed)

```python
# modules/descent/gather.py
Route = tuple[int, ...]                      # channel numbers ending in 10 (Tav)

@dataclass(frozen=True)
class Gathered:
    key: str; value: object
    namespace: str; station: str
    route: Route; letters: tuple[str, ...]
    observation_id: str | None
    surround: bool                           # clarity.gate.*, clarity.<m>, clarity.daat, clarity.total

@dataclass
class Gather:
    as_of: date; snapshot_id: str
    keys: dict[str, Gathered]
    measure: dict[str, dict]                 # namespace -> scale fields
    closed: list[str]                        # namespaces with a closed gate
    unresolved: list[dict]                   # {"where", "key", "reason"}
    def get(self, key, default=None): ...
    def has(self, key) -> bool: ...          # "ns.*" allowed
    def route(self, key) -> Route | None: ...
    def values(self) -> dict[str, object]: ...

def tiferet_relay(snapshot, daat, tree) -> dict[str, Gathered]: ...
def yesod_gather(relay, snapshot, daat, active_symbols, tree, as_of) -> Gather: ...
def descend(snapshot, tree, lexicon, as_of=None) -> Gather: ...     # what every output calls

# modules/descent/provenance.py
class Provenance:                            # Malkhut's only direct view of a vessel
    def of(self, namespace) -> dict: ...     # ruling.provenance_fields + station + route
    def __getattr__(self, name): raise ProvenanceError(name)

# modules/jyotish (station side): as-of reader the gather calls
def at(values: dict, extra: dict, as_of: date) -> dict: ...   # running lords, Saturn status for as_of
```

The store needs three calls: `append(subject_id, namespace, observation)`,
`snapshot(subject_id, as_of)` returning a `profile.schema.json` document, and
`observation(id)`. `modules/profile/` did not exist in the working tree when this was written;
the design binds to that contract, whatever the SQL schema.

### 2.3 What each step does

**Relay.** For each namespace whose station's route passes Resh (`subject`, `consistency`,
`clarity`, `jyotish`, `pas`, `qcae`, `raadsr`, `borderline`): copy each key into a `Gathered`
with its station and route prefix. The Jyotish engine block (`modules.jyotish.extra`) becomes
`jyotish.extra.*`. No gate, no merge, no arithmetic.

**Gather.** In this order:

1. **As-of.** Keep observations (main, `key_meta`, `history`) with `observed_at` ≤ `as_of`;
   pick the latest take as the main one. If the snapshot's `as_of` is later than the gather's,
   refuse. If the gather's `as_of` differs from the snapshot's, call each station's registered
   as-of reader (only `jyotish.at` today) so values descend already dated.
2. **Gates.** Apply `clarity.gate.<module>` once. A closed vessel contributes no key and is
   listed in `closed`. Map rules may keep their `clarity.gate.*` conditions; they read surround
   keys and are harmless.
3. **Add the lower stations:** `soir.*` (Tzadi), `intake.*` and `journal.*` (Qof),
   `anima_animus.*` (at Yesod), `symbol.active` (each symbol with the route of its `via.key`).
4. **Route stamp.** Each key gets `route` = its station's route from `ruling.routes` plus 10,
   and the letters. `audit.route_for_key()` computes it from `tree.json`.
5. **Measure.** For each namespace, copy the scale fields into `measure`: `aggregation`,
   `form`, `polarity_range`, `polarity_feminine_high`, `type_range`, `value_range`,
   `test_form`, `chart`, `birth_time_uncertainty_min`, `birth_time_sources`, `ayanamsa`,
   `as_of`, and for Hod `model`, `codebook_version`, `coverage`.
6. **Refuse.** A namespace without a station, or a Malkhut namespace (`insights.*`, scene
   snapshots) offered as a source, goes to `unresolved` and contributes nothing.

**Provenance.** An output that needs a vessel's identity opens `Provenance.of(namespace)`:
`ruling.provenance_fields` plus station and route. Nothing else is reachable. The insights
ranking (confidence, `items_answered` / `items_total`, `retake_count`) and motion's observation
timestamps use it.

**Writes.** Stations append to their own namespace. Malkhut appends `insights.*` and scene
snapshots. `descend()` never reads them.

### 2.4 Tests the package needs (proposed)

A key from every namespace arrives with the right route; a closed gate removes a namespace; an
observation dated after `as_of` is dropped; `insights.*` in a snapshot lands in `unresolved`;
`jyotish.extra.*` exists and `extra` does not; `Provenance` raises on a value field; the
gather's output for the two samples in `modules/visualizer/samples/` is stable.

---

## 3. Change list, file by file

The design changes names in a few places and the loading path everywhere. Key names otherwise
stay; dotted names resolve against the gather.

### 3.1 `modules/visualizer/maps/*.json`

| File | Change |
|---|---|
| `skybox.json` | `inputs`: the nine `engine:*` entries → `jyotish.extra.current.as_of`, `.current.pratyantardasha_window`, `.antardashas_in_current_md`, `.pratyantardashas_in_current_ad`, `.mahadashas`, `.saturn_transits`, `.sade_sati_cycles`, `.ayanamsa_deg`, `.lat`. Rules 2, 14, 30, 31, 39, 41: the same rename inside `when` / `set`. Header: `"light": "surround"`. |
| `metals.json` | none to names. Header: `"light": "line"` (the sheen sits on the figure). |
| `forms.json` | none. The 78 module inputs and `symbol.active` resolve from the gather. |
| `motion.json` | `inputs`: "jyotish engine: mahadashas, antardashas_in_current_md, pratyantardashas_in_current_ad, saturn_transits" → the four `jyotish.extra.*` keys; "observation timestamps (successive snapshots)" → `provenance: observed_at` (rule 74 unchanged in substance). |
| `familiar.json` | `inputs`: `engine:ayanamsa_deg` → `jyotish.extra.ayanamsa_deg`; `birth.date (…)` → `subject.birth.date`. Rules 0, 5, 6: `birth.date` → `subject.birth.date` (route Bet, Resh, Tav). |
| `style.json` | Rule 33 already reads `sky.graha.<jyotish.mahadasha>`; the lord name resolves from the gather. No change. |
| `clarity.json` | Header: `"stations": {"main": "daat", "compose": "malkhut"}`; the main-phase reads of `<module>.observation.*`, `history`, `key_meta` are Da'at's. `tables.journal`: `word_count_key` → `journal.words`, `entry_count_key` → `journal.entries_count` (if the owner accepts the producer's names). With the Hod row (§5.6): `module_order`, `importance_weights`, `reliability` and `recency_half_life_days` rename `journal` → `hod`; `tables.body` zone owners `journal` → `hod`. |

### 3.2 Insights engine: `modules/insights/` and `docs/modules/insights.md`

| Place | Change |
|---|---|
| `profile.py` `Snapshot.__init__` | Build from a `Gather` (new `Snapshot.from_gather(g, provenance)`): `values` = `g.values()`; `obs` → the provenance view; `extra` removed. |
| `profile.py` `load()` | Read the snapshot JSON and call `descent.descend()`; a `--gathered` file is accepted as is. |
| `profile.py` `_jx()`, `window()` | Read `jyotish.extra.mahadashas`, `.antardashas_in_current_md`, `.pratyantardashas_in_current_ad`, `.saturn_transits`, `.sade_sati_cycles`, `.current.pratyantardasha_window` from values. |
| `profile.py` `_recompute_jyotish()` | Remove; the gather's as-of step calls `jyotish.at()`. `notes` take the gather's as-of notes. |
| `profile.py` `load_intake_manifest()` | Remove; Hod writes `intake.*` itself (§5). |
| `profile.py` `meta()`, `module_meta()` | `meta()` reads the provenance view; `module_meta()` reads `Gather.measure` then provenance. |
| `engine.py` `Context.f_meta`, `f_has_meta` | Read `measure` first (scale fields), then provenance. |
| `engine.py` `run()` | Each fired item gets `routes: {key: [17, 9, 10]}` beside `inputs`. |
| `engine.py` `observation()` | `insights.active[].inputs` entries become `{value, route}`. |
| `cli.py` `run` | `--intake-manifest` removed; add `--gathered PATH`; `--asof` is passed to the gather. |
| `cli.py` `check` / `keys.py` `validate()` | For every key in a rule's `requires`: `audit.route_for_key(tree, key)` must not be None, else the problem "requires X, which has no route to Yesod". |
| `keys.py` `OPEN_KEYS` | `intake.*` named in the intake analysis document (§5.4) instead of the manifest; journal keys under the producer's names. `FUTURE_KEYS`: `intake.content.*` and `journal.content.*` move to `OPEN_KEYS` when the analyser exists. |
| `rules/writing.json` | JOURNAL-VOLUME, -RHYTHM, -SPARSE, WRITING-BOTH: `journal.word_count` → `journal.words`, `journal.entry_count` → `journal.entries_count` (if accepted). JOURNAL-CONTENT, INTAKE-CONTENT: drop `blocked_until` when the analyser writes `journal.content.themes` / `intake.content.pattern`. |
| other `rules/*.json` | no key renames; `cross.json` compares namespaces the relay forwards together. |
| `tests/` | fixtures as snapshots passed through `descend()`; `fixtures/intake_manifest.json` becomes an `intake.*` observation; tests for routes in the observation and for the route check. |
| `docs/modules/insights.md` | §1 (options), §2 (files), §3 (inputs are gathered keys; `jyotish.extra.*`; intake keys), §8 (`inputs` with route), §13 (tests). |

### 3.3 `docs/visualizer/clarity-and-scene.md`

Consolidates the earlier council's §5.1 with this council's additions (marked **new**).

| Place | Change |
|---|---|
| §2.4 `K_m` | **new:** fifth agreement `A_txt`, weight 0.2 (§5.6). |
| §2.6 Journal | **new:** becomes "Hod: journal and chat intake"; producer key names; the `hod` fidelity of §5.6. |
| §2.8 `W_m` | **new:** column `Journal` → `Hod` (same 0.08). |
| §3.4 per-module gating | The gate is applied once, in the gather; a closed vessel puts no key in it; rules may keep their gate conditions. |
| §3.7 intro, §3.7.1 rows 1-2, §3.7.2 `face` / `feet` / `tail`, §3.7.3, §3.7.4 kalapurusha | As in the earlier council §5.1 (surrounding light; Tikkunei Zohar 17a; Pardes 8:23 basis; Tav; gathered `jyotish.positions.*`). **new:** row `journal` → `hod`. |
| §4.1 Shape | **new:** `extra` of Jyotish is read as `jyotish.extra.*`; `intake` joins the module list as an open object owned by the Hod analyser; the observation's scale fields are the gather's `measure`. |
| §4.3 | **new:** `journal.*` row: producer names; `intake.*`: see the intake analysis document. |
| §5 scene contract | `explain[...].inputs` entries carry `route` (station and letters). |
| §6.1 Steps | load (snapshot at as-of) → letters → **Da'at** (clarity main phase) → **Tiferet relay** → **Yesod gather** → sky → metal → form → motion → familiar → clarity compose → style. |
| §6.2 | Clarity main phase is Da'at; its vessel-metadata reads are the masach's. A profile key is readable only as a gathered key; other access to `profile.modules[m]` is the provenance view; a key with no route is listed in `scene.unresolved`. |
| §6.3 | "A dotted name is a gathered profile key". |
| §6.5 pseudocode | `snapshot = store.snapshot(subject, as_of)`; `active = bind(snapshot)`; `daat = clarity_main(snapshot)`; `g = descend(...)`; `Env(g, scene, …)`; `explain[name].inputs` with `g.route(k)`. |

### 3.4 `modules/structure/` (done in this council)

- `tree.json` `ruling`: `namespace_stations`; `design_edges` with a `kind` on each (`line`,
  `surround`, `provenance`, `write`) and the missing sources (Da'at's `consistency` on Bet,
  the Hod `analysis_tool` on Qof), provenance edges from the vessels, the `insights.*` write;
  `design_nodes` named for `modules/descent/`; `gather_contract`; `design_verification`;
  `proposals` (inputs below Keter, the 12 empty paths), status proposed.
- `audit.py`: `verify_design()` (errors fail the run), `route_for_key()`, a "routes by namespace"
  table and the proposals in the printout.
- `tests/test_audit.py`: 15 tests; the real tree passes and 12 corrupted copies fail.
  CI step "Tree audit tests" appended to `.github/workflows/ci.yml`.

### 3.5 Outside the named files (listed, not changed)

`docs/modules/intake.md` and `modules/intake/export.py` (the line sidecars and `--subject` of §5.8 below),
`docs/modules/consistency.md` §5 (divergence kind `text`), `docs/ARCHITECTURE.md` flow diagram
(analysis tool → `intake.*` → Qof), `docs/modules/symbols.md` (:73-74, "through the gather").

---

## 4. Inputs below Keter, and the empty paths, in plain words

### 4.1 Inputs below Keter

**The situation.** On the Ari tree, Keter (the subject's raw inputs) has only three channels:
to Chokhmah (Jyotish), to Binah (PAS) and to Tiferet. The answer sheets and text exports that
go to QCAE, RAADS-R, SOI-R, Anima / Animus and the intake have no channel of their own, so the
audit lists them as off-path.

**The two choices.**

- *Leave them off-path.* The tree shows these deliveries as not on any channel.
- *Route them via Bet.* Draw them down the middle line from Keter to Tiferet, then out along
  Tiferet's channel to each station: QCAE by Bet and Lamed, RAADS-R by Bet and Nun, SOI-R by Bet
  and Samekh, the intake by Bet and Ayin, Anima / Animus by Bet and Resh.

**Recommendation: route via Bet, as a label only.** The scholar's text is direct: in Etz Chaim
1:2 the line "passes and descends from circle to circle until the end of all of them, and
through this line extends the light needed for each one." It does not skip a circle. The
architect's objection is also right: in code the answers go straight to their scorer and never
pass through the Borderline composite. So the tree records the route, and the code does nothing
different. `tree.json` `ruling.proposals.input_routes` holds the five routes; the audit checks
that each is a real chain of channels. If the owner prefers off-path, nothing in code changes
either; only the drawing does.

### 4.2 The 12 empty paths

**The situation.** Ten of the 22 channels carry a feed. The earlier audit proposed a feed for
each of the other twelve, so that every channel would be used.

**The rule we propose.** Use a channel when one module actually uses a value from the other, and
not otherwise. An unused channel is not a defect (Pardes 7:1: channels multiply as faces turn
toward each other). A feed nobody computes would be a value in the drawing that does not exist
in the system.

| Path | Proposed feed | Verdict | Plainly |
|---|---|---|---|
| 1 Shin | Jyotish timing → PAS | reject | PAS is scored from fixed test scores; the date of a reading is already recorded on it |
| 3 Mem | chat timeline ↔ SOI-R behaviour | adopt with the intake analysis | the analysis will produce evidence about behaviour that Da'at compares with SOI-R |
| 4 Bet | supplementary screeners → Borderline | defer | no screener is specified |
| 5 Gimel | Jyotish timing → QCAE retakes | reject | when to retake is an insight shown to the subject, not a value QCAE uses |
| 6 Dalet | PAS rigidity → RAADS-R | defer | no document says how RAADS-R would use it |
| 7 Kaf | QCAE → SOI-R context | defer | as above |
| 8 Peh | chat language ↔ RAADS-R language | adopt with the intake analysis | the analysis measures language; Da'at compares it with the RAADS-R subscale |
| 13 Zayin | Jyotish timing → RAADS-R retakes | reject | as Gimel |
| 15 Tet | PAS Primitive → QCAE context | defer | no document says how QCAE would use it |
| 20 Ayin | text → Borderline (widening gyre, merger, anger) | adopt with the intake analysis, as a Borderline feed with on / fixed / off states | Borderline already runs every feed this way (borderline.md §7) |
| 21 Tzadi | SOI-R desire → Anima / Animus routing | defer the feed (the descent of `soir.*` stays) | the routing rules read no SOI-R value |
| 22 Qof | partner speech → Anima / Animus observer polarity, face | adopt with the intake analysis, as evidence (the descent of `intake.*` / `journal.*` stays) | a partner's words about the subject are evidence; the observer rating stays the measured value |

Result if accepted: 4 adopted (each waits for the analyser), 5 deferred, 3 rejected.

---

## 5. Question 2: the chat intake consumer

### 5.1 Pipeline

```mermaid
flowchart LR
  SEQ[("synth/NAME/sequence.jsonl")] --> S1
  CH["chunk_NNN.txt + manifest.json<br/>+ chunk_NNN.lines.jsonl (new)"] --> S2
  ST["stats --journal"] --> POOL
  subgraph HOD["Hod: intake analysis (proposed, modules/intake/analysis/)"]
    S1["Stage 1 · count (stdlib)<br/>language markers, affect lexicon,<br/>timing, initiation, latency, silences"]
    S2["Stage 2 · code (LLM)<br/>codebook per chunk → JSON findings<br/>with line references"]
    POOL["Stage 3 · pool (stdlib)<br/>letters → actors per chunk,<br/>merge, confidence"]
    S1 --> POOL
    S2 --> POOL
  end
  POOL -->|"append intake.* / journal.* observation"| P[("profile store")]
  P -->|"Qof 22 → gather → Tav 10"| OUT["insights, write-up, scene"]
  P -->|"mayin nukvin: A_txt, text divergences, hod fidelity"| DA["Da'at"]
  BENCH["benchmark: synthetic narratives<br/>with planted factors"] -.-> S2
  BENCH -.-> POOL
```

### 5.2 What to extract

Four groups (detail: [`nlp-engineer.md`](nlp-engineer.md) §2):

- **A. Language markers** (counted): pronoun rates, absolutist words, negations, certainty and
  hedges, mental-state words about self and others, questions, lexical diversity, time
  orientation, topic recurrence. The subject's own text only; quoted lines and other speakers
  excluded.
- **B. Affect** (lexicon, then time series): valence, arousal, dominance; anger, anxiety,
  sadness, joy; daily variability and instability; affect synchrony with each partner.
- **C. Relational patterns** (chats): initiation, reply latency and its asymmetry, length
  asymmetry, silences and what follows them, apologies and repair, reassurance seeking,
  idealisation and devaluation swings, abandonment and fusion language, distress-then-care
  sequences, long one-sided runs.
- **D. Evidence for other modules' axes**, each finding with its line references: Borderline
  DSM criteria and the nine Bollas constructs; RAADS-R language, social relatedness,
  circumscribed interests; QCAE perspective-taking and contagion; SOI-R behaviour and desire;
  Anima / Animus observer evidence and faces. PAS indirect waits for a scoring.

The analyser writes **evidence** keys, never a module's own key.

### 5.3 How

**Hybrid.** Stage 1 counts with stdlib code and word lists (reproducible, testable in CI, every
rate has a denominator). Stage 2 codes constructs a lexicon cannot see, with an LLM. Stage 3
pools chunk findings into subject-level keys with confidence.

**Model:** `claude-opus-5-5` (1M-token context, so a 235,000-character chunk of about 60k tokens
fits with room; $4 / $20 per million input / output tokens). Run through **Message Batches**
(half price, results keyed by `custom_id`), with **structured outputs** (a JSON schema in
`output_config.format`; this model does not accept a forced tool choice), effort set explicitly
(`medium` to start), the system prompt and codebook cached, and `stop_reason` checked for
refusals (a refused chunk counts as not analysed). About $0.16 per chunk in a batch before
caching. Whether a cheaper model (`claude-sonnet-5-5`, `claude-haiku-5-5`) is good enough is for
the owner to decide on benchmark numbers. The `anthropic` SDK is a dependency of the analyser
only; CI tests stage 2 with recorded responses.

### 5.4 Keys

| Key | Type |
|---|---|
| `intake.messages`, `.reactions`, `.chunks_total` | integer |
| `intake.actors` | list of actor ids |
| `intake.subject`, `intake.rel.primary` | actor id |
| `intake.coverage` | `full` / `sample` |
| `intake.first_day`, `.last_day` | date |
| `intake.span_days` | integer |
| `intake.subject_share` | 0-1 |
| `intake.lang.{i, we, you, absolutist, negation, certainty, tentative, mental_self, mental_other, mean_words}` | number per 1,000 words (`mean_words`: words) |
| `intake.lang.{question_share, mattr}` | 0-1 |
| `intake.affect.{valence_mean}` | −1..1 |
| `intake.affect.{valence_sd, instability}` | ≥ 0 |
| `intake.affect.{arousal_mean}` | 0-1 |
| `intake.affect.{anger, anxiety, sadness, joy}` | per 1,000 words |
| `intake.rel.<actor>.{initiation_share}` | 0-1 |
| `intake.rel.<actor>.{reply_minutes_median, reply_ratio, length_ratio}` | number |
| `intake.rel.<actor>.{silences, swings}` | integer |
| `intake.rel.<actor>.synchrony` | −1..1 |
| `intake.evidence.<target key>` | `{direction −1..1, strength 0-1, n, chunks, confidence 0-1, refs: [{chunk, lines}]}` |
| `intake.content.themes` | list of `{theme, share}` |
| `intake.content.pattern` | category (a word, never a score) |
| `journal.*` (19 keys of `stats --journal`, producer names) | as intake.md §9.7 |
| `journal.lang.*`, `journal.affect.*`, `journal.evidence.<target key>`, `journal.content.themes` | as the intake keys |

Observation per run: `instrument` `intake-analysis`, `instrument_version`, `observed_at`,
`confidence`, `items_answered` (chunks analysed), `items_total`, `rater` / `source`
`computed`; measure fields `model`, `codebook_version`, `lexicon_version`, `coverage`. A new
export, model or codebook appends a new take.

### 5.5 Confidence

Per evidence key: `confidence = calib_t × (1 − exp(−n_eff / 4)) × agree × cover`, where
`calib_t` is the benchmark precision for the target (0.5 until measured), `n_eff` counts
independent findings (one per day), `agree` is stage 1 / stage 2 agreement and two-seed
agreement (0.8 when not available), `cover` is chunks analysed over chunks exported. The
observation's confidence is the word-weighted mean, capped by `cover`.

### 5.6 Text evidence at Da'at

- **Consistency:** a fifth agreement in `K_m`, `A_txt` (weight 0.2): for each target key with
  evidence, `1 − |norm(target) − (direction + 1)/2|`, weighted by evidence confidence × strength.
- **Divergences:** a disagreement below 0.33 with evidence confidence ≥ 0.6 is listed in
  `consistency.divergences` with kind `text` and the evidence refs. Whether the subject sees a
  prompt for it is the owner's call.
- **Hod fidelity:** the `journal` row becomes `hod` (journal and chat): coverage from the
  subject's own words in both, × `cover`; retakes from the span; consistency from `A_txt`
  between the two halves of the span; confidence from benchmark calibration × recency.

  *Amended 2026-12-13 by tree-council-4 (TC4-11, C4-7): how Hod's own fidelity is worked out stays as written: coverage from the subject's own words. The figure row that shows it also takes the Babylonian stand-in, a reading that is not the person's own words (C4-2).*

Text evidence changes the *measure* of a vessel (fidelity, consistency), never another station's
value. It reaches stations as values only through an adopted feed (Ayin, Peh, Mem, Qof) that
the receiving module declares.

### 5.7 Engineering concerns

Cache stage 2 by `sha256(chunk) + model + codebook + schema`; map letters to actors per chunk
before pooling and fail on a mismatch; exclude quoted material, other speakers and system lines
from the subject's markers; sampled exports lower `cover`, never extrapolate; pool by dated
lines so days split across chunks are not double counted; lexicon markers only where a lexicon
exists for the language; reactions count for timing, not words; latency from UTC, daily series
by the export's local day; stream the sequence in stage 1; benchmark every model or codebook
change before it writes to a profile (the intake module's own preface: "auditing fictitious
narratives against benchmark").

### 5.8 Changes the intake needs (listed, not made)

`export-analysis` writes `chunk_NNN.lines.jsonl` (`line → message id, actor, kind`) and takes
`--subject <actor>`; the manifest records `subject`. A new `analyze` command (or a sibling
package `modules/intake/analysis/`) runs the three stages and writes the observation.

---

## 6. Decisions for the owner

1. Inputs below Keter: record on Bet as a label (recommended), or leave off-path.
2. The 12 empty paths: accept the verdicts of §4.2, or choose per path.
3. Package name and place for the relay and gather (`modules/descent/` proposed).
4. Scale fields as `measure` carried by the gather, not provenance (recommended).
5. Journal key names: the producer's (`journal.words`, `journal.entries_count`), recommended.
6. The `hod` row replacing `journal` in the fidelity tables and zone matrix.
7. The extractor model (`claude-opus-5-5` proposed) and whether a cheaper one is tried on the
   benchmark.
8. Whether text divergences are shown to the subject as prompts.

---

## Appendix: `audit.py` (excerpt), run 2026-12-10, exit code 0

```
INTEGRITY: OK
DESIGN (ruling.design_edges, routes, namespaces, proposals): OK
...
  as found: 51 edges read into Malkhut from outside Yesod (19 tracked, 32 untracked), from 11 stations; 7 edges enter from Yesod
  ruled design (ruling.design_edges): 0 edges into Malkhut from outside Yesod

ROUTES BY NAMESPACE (what the gather records on each key; ruling.namespace_stations, ruling.routes)
| namespace    | station  | route                  | letters        |
|--------------|----------|------------------------|----------------|
| anima_animus | yesod    | 10                     | Tav            |
| borderline   | tiferet  | 9 10                   | Resh Tav       |
| clarity      | daat     | 4 9 10                 | Bet Resh Tav   |
| consistency  | daat     | 4 9 10                 | Bet Resh Tav   |
| intake       | hod      | 22 10                  | Qof Tav        |
| journal      | hod      | 22 10                  | Qof Tav        |
| jyotish      | chokhmah | 14 9 10                | Chet Resh Tav  |
| pas          | binah    | 16 9 10                | Yod Resh Tav   |
| qcae         | chesed   | 17 9 10                | Lamed Resh Tav |
| raadsr       | gevurah  | 18 9 10                | Nun Resh Tav   |
| soir         | netzach  | 21 10                  | Tzadi Tav      |
| subject      | keter    | 4 9 10                 | Bet Resh Tav   |
| symbol       | letters  | with the binding's key | -              |

PROPOSALS FOR THE OWNER (proposed; docs/audit/architecture-council/resolution.md section 4)
  inputs below Keter: route via Bet, as a label on the input delivery only: ...
    qcae 4 17; raadsr 4 18; soir 4 19; intake 4 20; journal 4 20; anima_animus 4 9
  empty paths: adopt 4, defer 5, reject 3
```

Run: `python3 modules/structure/audit.py`; tests:
`python3 -m unittest discover -s modules/structure/tests -v`.
