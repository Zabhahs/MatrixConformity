# Architecture council: data / systems architect

Position on the two questions put to the council on 2026-12-10. The other positions are
[`lurianic-scholar.md`](lurianic-scholar.md) and [`nlp-engineer.md`](nlp-engineer.md). The
reconciled ruling is [`resolution.md`](resolution.md).

Inputs read: `docs/audit/council/resolution.md` (§4.4, §5), `modules/structure/tree.json`
(`ruling`), `modules/structure/audit.py`, `modules/visualizer/schema/profile.schema.json`,
`modules/visualizer/maps/*.json`, `docs/visualizer/clarity-and-scene.md` (§2, §3.4, §3.7, §4-6),
`modules/insights/{profile,engine,cli,keys}.py`, `docs/modules/insights.md`,
`docs/modules/intake.md`, `docs/index/intake-*.md`, `docs/modules/consistency.md` §5.

**State of the profile store.** `modules/profile/` did not exist in the working tree when this
was written. The design therefore binds to the one contract the store must honour in any case:
the snapshot shape of `profile.schema.json` (`as_of`, `modules.<m>.{observation, values,
key_meta, history, extra}`). Whatever the SQL schema, the store needs to offer three calls:

| Call | Returns | Used by |
|---|---|---|
| `append(subject_id, namespace, observation)` | observation id | every station (writes its own vessel); Malkhut for `insights.*` |
| `snapshot(subject_id, as_of)` | a `profile.schema.json` document holding only observations with `observed_at` ≤ `as_of` | the descent (below) |
| `observation(id)` | one observation with its metadata | provenance views |

---

## Question 1: the relay and the gather as software

### 1.1 Where it sits

The store is the vessels. The relay and the gather are **pure functions over one snapshot**,
not SQL views and not part of the store:

- they need Da'at's results (gates, fidelities), which are computed in Python from the whole
  snapshot, not per row;
- route recording needs `tree.json`, which is not in the database;
- a pure function on a JSON document can be tested in CI without a database.

The store may push the as-of filter into SQL (`WHERE observed_at <= :as_of`) for speed; the gather
checks it again, because it is the gather's contract, not the store's.

Proposed package: `modules/descent/` (`relay.py`, `gather.py`, `provenance.py`, `tests/`).
It is a separate package so that the store stays the vessels only, and the resolver, insights
and the write-up all import one gather.

### 1.2 Interfaces

```python
# modules/descent/gather.py  (proposed)
Route = tuple[int, ...]                      # channel numbers, ending in 10 (Tav)

@dataclass(frozen=True)
class Gathered:
    key: str                                 # full profile key, "qcae.cognitive"
    value: object
    namespace: str                           # "qcae"
    station: str                             # "chesed"
    route: Route                             # (17, 9, 10)
    letters: tuple[str, ...]                 # ("Lamed", "Resh", "Tav")
    observation_id: str | None
    surround: bool                           # clarity.gate.*, clarity.<m>, clarity.daat, clarity.total

@dataclass
class Gather:
    as_of: date
    snapshot_id: str
    keys: dict[str, Gathered]
    measure: dict[str, dict]                 # per namespace: the scale fields (see 1.4)
    closed: list[str]                        # namespaces whose gate was closed
    unresolved: list[dict]                   # {"where", "key", "reason"}
    def get(self, key, default=None): ...    # the value, or default
    def has(self, key) -> bool: ...          # also "ns.*" patterns
    def route(self, key) -> Route | None: ...
    def values(self) -> dict[str, object]: ...   # flat view for expression evaluators

def tiferet_relay(snapshot: dict, daat: dict, tree: dict) -> dict[str, Gathered]: ...
def yesod_gather(relay: dict[str, Gathered], snapshot: dict, daat: dict,
                 active_symbols: list[dict], tree: dict, as_of: date) -> Gather: ...
def descend(snapshot: dict, tree: dict, lexicon: dict, as_of: date | None = None) -> Gather:
    """snapshot -> letters -> Da'at -> relay -> gather; what every output calls."""

# modules/descent/provenance.py  (proposed)
class Provenance:
    """Malkhut's only direct view of a vessel: ruling.provenance_fields and gathered keys."""
    def __init__(self, snapshot: dict, gather: Gather, tree: dict): ...
    def of(self, namespace: str) -> dict: ...  # observed_at, confidence, retake_count, rater,
                                               # source, instrument, instrument_version,
                                               # items_answered, items_total, station, route
    def __getattr__(self, name): raise ProvenanceError(name)   # nothing else is reachable
```

### 1.3 What each step does

| Step | Reads | Writes | Notes |
|---|---|---|---|
| `snapshot(as_of)` | store | snapshot dict | SQL may filter by date |
| letters | snapshot, lexicon | `symbol.active` with `via.key` | unchanged from clarity-and-scene §6.4 |
| Da'at (`clarity_main`) | vessel metadata, `consistency.*`, values for retest and cross-checks | `clarity.*` | the masach; a station step, so its direct vessel reads are lawful |
| relay | snapshot, Da'at | dict of `Gathered` for `subject`, `consistency`, `clarity`, `jyotish` (+ `jyotish.extra.*`), `pas`, `qcae`, `raadsr`, `borderline` | copies each key with station and route; merges nothing; gates nothing |
| gather | relay, snapshot, Da'at, symbols | `Gather` | as-of check; gates; adds `soir.*`, `intake.*`, `journal.*`, `anima_animus.*`, `symbol.active`; stamps routes; measure; refuses unknown and Malkhut namespaces |

The relay is thin. I would fold it into the gather (one function, route stamped from
`ruling.routes`), but keeping it as its own function costs nothing and lets the audit and the
tests name it. Either is acceptable to me.

### 1.4 Two things the 2026-12-10 ruling did not cover

1. **Scale fields are not provenance.** `insights` reads `soir.observation.aggregation`,
   `anima_animus.observation.polarity_range` and others through `f_meta()`; clarity reads
   `birth_time_uncertainty_min`. Without them a value cannot be normalised. They are not in
   `ruling.provenance_fields`. They must travel *with the values*, so the gather carries them as
   `Gather.measure[namespace]`.
2. **As-of re-reads of Jyotish belong to Chokhmah.** `insights/profile.py`
   `_recompute_jyotish()` rewrites `jyotish.mahadasha` etc. when `--asof` differs from the
   snapshot date. That is an output computing a station's value. Move it into an as-of reader
   registered by the Jyotish station (`jyotish.at(extra, as_of)`) that the gather's as-of step
   calls before stamping. Outputs then receive dated values.

### 1.5 Change list

The full per-file list is in [`resolution.md`](resolution.md) §3; my additions to it:

- `modules/visualizer/maps/*.json`: no rule rewrites are needed for the line. Every map reads
  dotted names, and dotted names resolve against `Gather`. Only three kinds of literal name
  change: `engine:*` → `jyotish.extra.*` (skybox 9 inputs, rules 2, 14, 30, 31, 39, 41; familiar 1
  input), `birth.date` → `subject.birth.date` (familiar input and rules 0, 5, 6), and motion's
  free-text input "jyotish engine: …" → the four `jyotish.extra.*` keys.
- `clarity.json`: add `"stations": {"main": "daat", "compose": "malkhut"}`. Its main-phase
  vessel reads (`<module>.observation.*`, `history`, `key_meta`) are Da'at's.
- `modules/insights/`: load through `descend()`; `extra` → `jyotish.extra.*`; drop
  `load_intake_manifest` (Hod writes `intake.*` itself); `check` verifies routes.

### 1.6 Verification

`audit.py` should fail CI, not only print, when the ruled design breaks: a design edge on a
channel that does not join its two stations, a station that enters the descent on a channel
other than the first of its route, a Malkhut node without the gather as its inlet, an as-found
reader with no design edge, a provenance read from anything but the vessels, a Malkhut node read
as a source.

---

## Question 1b: inputs below Keter, and the empty paths

**Inputs below Keter.** Leave them off-path. An answer sheet is handed to its scorer; it is not
a value that descends. Drawing it through Bet and Tiferet suggests a dependency on the Borderline
composite that does not exist, and a lineage tool that follows the drawing would be wrong. If the
owner wants the tree to show them on channels, I accept it as a **label with its own kind**
(`input`), never as a hop through the relay.

**Empty paths.** Adopt nothing speculative. A feed is a value that some computation consumes.
Of the 12 proposals, only those the intake analysis will actually produce and some module will
read are real: Peh (language ↔ `raadsr.language`), Ayin (text → Borderline) and Qof (partner
speech → Anima / Animus evidence), and Mem if SOI-R behaviour is compared with the chat
timeline. The Jyotish "timing tags" (Shin, Gimel, Zayin) are `observed_at` plus the period
lists, which every output already has; they are not feeds. The rest wait for a module document
to define the computation.

---

## Question 2: the chat intake consumer

The engineering of the extractor is the NLP engineer's. Constraints from the data side:

1. **Two namespaces, one station.** `intake.*` (conversations) and `journal.*` (the subject's
   own writing), both Hod, both descending Qof. No third namespace for the analysis: its
   outputs are `intake.*` / `journal.*` keys whose observation names the analyser as
   `instrument`.
2. **Evidence keys mirror their target keys.** `intake.evidence.<target key>`, e.g.
   `intake.evidence.raadsr.language`. Da'at then pairs evidence with the measured value by string
   operation, with no lookup table.
3. **One observation per analysis run**, appended like any other: `instrument`
   `"intake-analysis"`, `instrument_version`, `observed_at`, `confidence`, `items_answered`
   (chunks analysed), `items_total` (chunks in the export), `source` `"computed"`, plus measure
   fields `model`, `codebook_version`, `coverage`.
4. **Re-runs append.** A new export or a new model version is a retake; history keeps the old
   take, so retest agreement works on text evidence as on questionnaires.
5. **Line-to-record mapping.** Evidence must point back to message ids for `context` / `mine`.
   The chunk text has no ids. The export should write a sidecar `chunk_NNN.lines.jsonl`
   (`line → message id`), or the analyser re-derives it from `sequence.jsonl`. The sidecar is
   cheaper and exact.
6. **Journal key names.** Use the producer's names (`journal.words`, `journal.entries_count`,
   `journal.span_days`) and change the two readers (`clarity.json` `tables.journal`,
   `insights/rules/writing.json`). The producer exists and is tested; the readers carry
   placeholders.
