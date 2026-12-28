# Insights (modules/insights)

The insights module turns a completed profile into statements a subject can act on. It reads a
Universal Profile snapshot through the Yesod gather (`modules/descent`, `descend()`;
docs/audit/architecture-council/resolution.md §2), evaluates a set of JSON rules against it, ranks what fires, fills each
rule's text from the subject's own values, and returns the result as JSON for the UI and as
Markdown for the write-up. It also writes the result back to the profile as the `insights.*`
observation.

Rules come in four kinds:

- **single-module**: one exam's values read on their own (a PAS compensation pattern, a RAADS-R
  subscale past its cut, the running dasha);
- **cross-module**: two or more exams read together (QCAE's empathy split against RAADS-R Social
  Relatedness, SOI-R behaviour against desire with the PAS Digit Symbol, a Borderline criterion
  count inside Sade Sati);
- **writing**: the subject's journal and chat intake (volume, rhythm and span today; content
  analysis is a named input that does not exist yet);
- **data**: which exam to take or retake next, which answers to revisit.

## 1. Command line

Run from `modules/`. Standard library only.

```
python3 -m insights run (--profile SNAPSHOT.json | --gathered GATHERED.json) [--asof YYYY-MM-DD]
                        [--top N] [--format json|md] [--observation OUT.json] [--no-basis]
python3 -m insights check                 # validate rules against the module docs, the lexicon and the tree
python3 -m insights catalogue [--blocked] # rule catalogue (or the blocked list) as Markdown
```

| Option | Effect |
|---|---|
| `--profile` | Snapshot in the profile format (`modules/visualizer/schema/profile.schema.json`; the Universal Profile store's `snapshot(as_of)` export), or a flat object of profile keys. It is passed through `descent.descend()`; the engine reads only the gathered keys. |
| `--gathered` | A gathered snapshot written by `python3 -m descent gather --profile SNAPSHOT.json`, read as is. |
| `--asof` | Passed to the gather: the date the timing windows, ages and "ends soon" readings are computed for. Default: the snapshot's `as_of`. A snapshot dated after it is refused (exit 2; export the snapshot at that date). When it is later than the snapshot, the gather's Jyotish as-of reader re-reads the running dasha and Saturn status from the period lists (`jyotish.extra.*`) where they cover the date, and each change is listed under `notes`. |
| `--top N` | Show only the N highest-ranked insights (across all groups). |
| `--format` | `json` (default; for the UI) or `md` (for the write-up). |
| `--observation` | Also write the `insights.*` observation (section 8) to this file. |
| `--no-basis` | Markdown: leave out the small id / status / basis line under each insight. |

`check` exits 1 when it finds a problem. It verifies, for every rule: required fields present;
`status` and `group` valid; every `requires` key named in a module document's "Profile
dimensions" section (or in the open keys of section 3); every expression parses; every threshold
and function exists; every key an expression reads is declared in `requires`; every symbol id
(also those reachable through `symbols_from` tables) exists in `modules/symbols/lexicon`; every
lookup table exists; every timing window is a known kind; every `docs/...` file the basis cites
exists; every undefined threshold names who defines it; every `requires` key has a route to Yesod
(`route_for_key()` of `modules/structure/audit.py`; otherwise "requires X, which has no route to
Yesod").

## 2. Files

| File | Contents |
|---|---|
| `modules/insights/expr.py` | Condition-language tokenizer, parser and evaluator. |
| `modules/insights/profile.py` | The engine's view of a gathered snapshot (`Snapshot.from_gather()`): values from the gather, metadata from the provenance view and the gather's `measure`, earlier takes, Jyotish timing windows from `jyotish.extra.*`. |
| `modules/insights/engine.py` | Rule loading, evaluation context and functions, ranking, templates, JSON / Markdown / observation output. |
| `modules/insights/keys.py` | Profile keys parsed from the module documents; rule validation, including the route check. |
| `modules/insights/cli.py` | Command line. |
| `modules/insights/rules/*.json` | Rules: `pas`, `qcae`, `raadsr`, `soir`, `anima_animus`, `borderline`, `jyotish`, `babylonian`, `cross`, `writing`, `data`, `groups`. |
| `modules/insights/rules/thresholds.json` | Every named threshold (`T.name`): documented cut points, response-label anchors, engine parameters, and the values no document defines yet (`null`). |
| `modules/insights/rules/tables.json` | Lookup tables used by templates (pole names, PAS readings, stage names, lord texts, Sade Sati texts and actions, symbol lists; the Babylonian gods, signs, months, lands, eclipse types and omen lines, `bab_*`). |
| `modules/insights/tests/` | unittest suite and fixtures (section 13). |

## 3. Inputs

**Gathered keys.** Every value comes from the Yesod gather (`modules/descent`): the snapshot's
values after the as-of step and the gates, each with its station and route. Observation metadata
(confidence, retake_count, items_answered / items_total, observed_at, rater, source) comes from the
provenance view, per vessel and per key observed on its own; scale fields (SOI-R `aggregation` and
`form`, Anima / Animus `polarity_range`, `polarity_feminine_high` and `type_range`, Borderline
`value_range`, Jyotish `birth_time_uncertainty_min`) from the gather's `measure`; earlier takes
from the gather's history. Every reading is a key of its namespace since 2026-12-12 (docs/VISION.md,
fifteenth statement; nothing in the gather is named `extra`): the Jyotish lists are `jyotish.periods.*`
and `jyotish.saturn.*`, the Babylonian detail `babylonian.calendar.*`, `babylonian.eclipses` and the
fields of `babylonian.positions.<Body>` (read by the `bab_*` functions: the Moon's sign range, the
calendar and the eclipse records). Both readings are gathered when both exist: they complement each
other (implementation_plan.md D7). Ranges (`RANGES`) are read from the module that defines each key:
`qcae.scoring`, `raadsr.key`, and the 0–1 readings in `pas.signals`, `qcae.signals`, `raadsr.signals`
and `anima_animus.scorer` (stage means 1–5, face scores −4…4).

**Keys.** Module keys are the ones the module documents list under "Profile dimensions". Keys of
namespaces that have no module document:

| Key | Named in |
|---|---|
| `journal.words`, `journal.entries_count`, `journal.span_days` | the producer's names (`python3 -m intake stats --journal`, docs/modules/intake.md 9.7). Since 2026-12-13 (T11 of docs/OPEN-ITEMS.md) the journal take keeps the entries, and these three counts are worked out from them when the vessel is opened; the gather carries them as before |
| `consistency.divergences` (items with `exam`, `magnitude`, explanation; a divergence's modules are those of `items[].exam`) | docs/modules/consistency.md 5 |
| `intake.messages`, `intake.coverage`, `intake.chunks_total`, `intake.actors`, `intake.first_day`, `intake.last_day`, `intake.span_days` | docs/audit/architecture-council/resolution.md 5.4: the `intake.*` observation the Hod analyser writes; it descends by Qof (22) and Tav. Since 2026-12-13 `intake.span_days` is worked out from the first and last day when the vessel is opened |

Keys that name inputs no module produces yet, usable only in rules marked `blocked_until`:
`journal.content.*` (content analysis of the subject's writing), `intake.content.*` (the Hod
analyser, resolution.md §5; both move to the open keys when it writes them), `pas.indirect.*` (PAS indirect assessment by reading
speeches; no scoring is specified).

**Jyotish timing.** `jyotish.periods.mahadasha`, `jyotish.periods.antardasha`,
`jyotish.periods.pratyantardasha` (rows of `lord`, `start`, `end`),
`jyotish.saturn.transits` (rows of `phase`, `start`, `end`) and
`jyotish.saturn.sade_sati_cycles`. Where a list is absent the engine falls back: the
pratyantardasha window from `jyotish.pratyantardasha_window`; the Sade Sati phase window from the cycle that holds the
date (marked as cycle dates); a sub-period's successor from the fixed Vimshottari order.

## 4. Rule format

One JSON object per rule, in a list per file.

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Unique id. Prefix by source: `PAS-`, `QCAE-`, `RAADSR-`, `SOIR-`, `AA-`, `BL-`, `JY-`, `BAB-`, `X-` (cross-module), `JOURNAL-`, `INTAKE-`, `WRITING-`, `NEXT-`, `GR-` (thematic groups). |
| `title` | yes | Heading shown to the subject; a template like `says` (section 5.4), so a timing title can name the time actually left. |
| `group` | yes | `now`, `pattern`, `relationship`, `timing` or `next_step` (section 7). |
| `modules` | yes | The modules the rule reads. Two or more (other than `insights`) makes it cross-module. |
| `requires` | yes | Profile keys that must be present; a key ending in `.*` needs at least one key under it. A rule with an absent key is skipped and reported with the exam that supplies the key. |
| `when` | yes | Condition (section 5). The rule fires when it is true. |
| `when_text` | yes | The condition in words, for the catalogue. |
| `strength` | yes | Expression giving 0–1 (clamped). A strength of 0 does not show. |
| `says` | yes | Template (section 5.4) for the insight text. |
| `do` | yes | List of templates: the actions. |
| `symbols` | yes | Lexicon ids attached to the insight (may be empty). |
| `symbols_from` | no | `[{"table": T, "key": K}]` or `[{"table": T, "expr": E}]`: more lexicon ids looked up by a value. |
| `timing` | no | `{"window": KIND, "says": TEMPLATE, "required": BOOL}`: the timing window attached to the insight (section 9). With `required`, a rule whose window is not in the snapshot is skipped. |
| `blocked_until` | no | `{"by", "what", "ref"}`: the rule waits for an input no module produces yet. |
| `status` | yes | `sourced` (the reading is stated in a source the repo holds) or `proposed` (the project's own reading). |
| `basis` | yes | Where the condition and the reading come from. |
| `threshold_disclosure` | no | `[{"threshold": T, "aligns_with": MODULE or null, "why": TEXT}]`: the thresholds (`T.name`) this rule may name, with their number, in the text the subject reads, the module whose result the crossing aligns with (null when the crossing is itself the insight), and why it matters to the reading. Section 10.1. |

## 5. Condition language

Infix expressions over profile keys, named thresholds and function calls; `and`, `or`, `not`,
comparisons and `in`; arithmetic `+ - * /`.
A key that is absent raises *missing* (the rule is skipped and the exam that unlocks it reported);
a threshold or scale no document defines raises *undefined* (the rule is listed as blocked).
Templates fill `{key}`, `{=expression}` and `{timing.field}` slots.

### 5.1 Grammar

```
expr    := or
or      := and ("or" and)*
and     := not ("and" not)*
not     := "not" not | cmp
cmp     := sum (("==" | "!=" | "<" | "<=" | ">" | ">=" | "in" | "not in") sum)?
sum     := prod (("+" | "-") prod)*
prod    := unary (("*" | "/") unary)*
unary   := "-" unary | atom
atom    := NUMBER | 'string' | true | false | null | KEY | T.NAME | NAME "(" args ")" | "[" args "]" | "(" expr ")"
KEY     := module.part(.part)*   (a final .* names a family of keys)
```

`and` and `or` short-circuit, so `has(x) and x > 3` is safe when `x` is absent.

### 5.2 Thresholds

`T.name` reads `rules/thresholds.json`. Each entry has `value`, `kind` (`documented`, `anchor`,
`engine`, `undefined`), `meaning` and `basis`; an `undefined` entry has `value: null`,
`defined_by` (the module whose document must define it) and `ref`. A rule whose `when` or
`strength` names a `null` threshold is **blocked until defined**: it is not evaluated, and it is
listed in the output's `blocked` with the module that must define the value. When the module
defines it, filling in `value` turns the rule on.

| Kind | Examples |
|---|---|
| documented | RAADS-R subscale cuts 31 / 15 / 4 / 16, total 65; ASD-group means; DSM five-or-more rule |
| anchor | QCAE mean item 3 ("slightly agree") and 2 ("slightly disagree") as high and low |
| engine | "ends soon" 30 days, retake after 180 days, 50,000 journal words as a full corpus (section 12) |
| proposed | set in the 2026-12-10 review once the scorers fixed their ranges (`status: proposed`; section 11.4): Borderline coordinate, criterion, Bollas, feature, state and axis highs and the criterion low; Anima / Animus stage flatness, polarity gap sizes, SL-TDI low; QCAE perspective-taking instability; observation confidence low. |
| undefined | PAS indirect scoring |

### 5.3 Functions

Functions marked *key* take key names, not values.

| Function | Returns |
|---|---|
| `has(k)` *key* | Key present. |
| `frac(k)` *key* | Value as a fraction of its range: documented range (QCAE, RAADS-R), SOI-R scale from `aggregation` and `form`, Borderline `value_range`, Anima / Animus `polarity_range` / `type_range`. Undefined otherwise. |
| `span(k)` *key* | Width of that range. |
| `item_mean(k)` *key* | Score divided by the documented item count (QCAE, RAADS-R). |
| `soir_item(k)`, `soir_frac(k)` *key* | SOI-R facet on the item scale; as a fraction of it. Undefined without `aggregation` and `form`. |
| `soir_norm_z(k)` *key* | SOI-R facet or global score against the author's norm table for the subject's row (identity, else sex at birth, else both sexes pooled) and age group on the form taken: `(item average - M) / SD`, as the SOI-R take stored it (`extra.norm`, from `modules/soir/norms.py`; section 11.4). Missing without a birth date, or when the take predates it; an age outside the tables reads the nearest group; undefined without `aggregation` and `form`. |
| `soir_norm_frac(k)` *key* | The group's mean (stored on the take) on the facet's 0-1 range: `(M - 1) / (top - 1)`. |
| `soir_norm_far()`, `soir_norm_side()`, `soir_norm_group()` | Words: the facet (Behavior, Attitude, Desire) furthest from its group's mean by `abs(z)`; `above`, `below` or `at` its mean; who the row describes. |
| `soir_norm_gap()` | `abs(soir_frac(k) - soir_norm_frac(k))` for that facet: the strength of SOIR-NORM-POSITION. |
| `aacs_side()` | Words: on which side of the AACS line's centre `aacs.continuum` sits. |
| `prev(k)`, `delta(k)` *key* | Value in the latest earlier take; current minus that. Missing without history. |
| `conf(k)`, `retakes(k)`, `age_days(k)` *key* | Observation confidence, retake count, days since `observed_at`. |
| `top_key(f.*)`, `top_value(f.*)`, `second_value(f.*)` *key* | Name and value of the highest key in a family; the second-highest value. |
| `ramp(x, a, b)`, `clamp(x, lo, hi)`, `if(c, a, b)`, `abs`, `min`, `max`, `mean`, `round(x, n)`, `len`, `pct(x)`, `cat(...)`, `join(list)` | Arithmetic and text helpers. `ramp` is 0 at `a`, 1 at `b`, linear between. |
| `lookup(table, value)` | Entry of a `tables.json` table. |
| `argmax(x1, ...)`, `share_max(...)` | 1-based index of the largest; largest as a share of the sum. |
| `meta(module, field)`, `has_meta(module, field)`, `asof()` | Observation fields; the as-of date. |
| `pole(sym)`, `plus(sym)`, `comp(sym)`, `ds_band(sym)` | PAS: pole letter; whether `+`; `u`/`c` without `+`; Digit Symbol band (chart `l+ l m h h+` and prose `u+ u c c+` to `very_low` … `very_high`). |
| `pas_basic()`, `pas_cluster()`, `pas_appear(dim)`, `pas_dims(kind)` | PAS Basic code (`EcFuAc`), convergent cluster (`ifu`), pole a dimension appears as (the opposite when compensated), dimensions that are `compensated`, `uncompensated`, `modified`, `unmodified`, `unmodified_plus`, `repression` (`X+` with `c+`) or `late_surface` (uncompensated, modified). |
| `stage_top(fig)`, `stage_share(fig)`, `stage_top_prev(fig)`, `type_frac(mode)`, `polarity_dir()`, `polarity_span()` | Anima / Animus: highest stage, its share, previous highest stage, SL-TDI mode as fraction of `type_range`, which way the self rating lies from the observer's (needs `polarity_feminine_high`), polarity scale width. |
| `feeds_with_state(s)` | Borderline feed ids in state `on`, `fixed` or `off`. |
| `divergences()`, `unexplained()`, `div_items(list)` | Consistency divergences; those without an explanation; their items as text. |
| `bab_sign(body)`, `bab_signs(body)`, `bab_omens(family)` | Babylonian: a body's sign key; its signs over the span the birth can fall in (two for the Moon when `sign_uncertain`); the ids in `babylonian.omens` of one family of `bab_omen_family` (`place`, `come_forth`, `sign_place`, `sign_region`). |
| `days_left(kind)`, `days_to_start(kind)`, `window_next(kind)`, `has_window(kind)`, `lord_years(lord)`, `birth_shift_days()` | Jyotish windows (section 9); Vimshottari years; days the mahadasha boundaries move for the recorded birth-time uncertainty (minutes × 13.176°/day ÷ 1440 ÷ 13°20′ × lord years × 365.25). |
| `best_exam()`, `best_exam_count()`, `second_exam()`, `incomplete()`, `taken()`, `single_takes()`, `oldest_single_module()`, `oldest_single_days()`, `min_confidence()`, `min_confidence_module()` | Data: the exam that unlocks the most skipped rules and how many; observations with unanswered items; self-report exams taken; those never retaken; the oldest of those; the lowest observation confidence. |

### 5.4 Templates

`title`, `says`, `do` and `timing.says` are text with slots: `{key}` (the value), `{=expression}`
(any expression above) and `{timing.field}` of the rule's window: `start`, `end`, `next_start`
(dates, written "1 May 2027"), `left`, `until`, `since` (exact calendar spans from the as-of date
to the end, to the start, and from the start: "19 days", "3 months and 2 days", "1 year, 4 months
and 2 days"), `label`, `next`, and the raw `days_left`, `days_to_start`, `years_left`. Lists join
with commas. A slot that cannot be filled makes the rule skipped (missing key) or blocked
(undefined), never shown half-filled. What a slot may show is limited by section 10.1.

Functions for the subject's text: `agree(k)` (QCAE: the response label nearest the item mean),
`raads(k)` (RAADS-R against cut and autistic-group mean, in words), `dur(days)` (exact span),
`date(d)`, `minutes(n)`, `words(n)` (a number spelled out), `cap(text)`, `names(modules)`,
`feed_names(state)`, `div_text(divergences)`, `freq(per_week)`, `count_words(n)`,
`best_exam_name()`, `and_list(list)` ("a, b and c"). Babylonian (section 11.5): `bab_sky()` (the
seven bodies by god and sign, in the horoscopes' order), `bab_hidden()` (the planets invisible at
the birth), `bab_month()`, `bab_date()` ("3 Ṭebētu, year 2300 of the Seleucid Era"; without a time
the window's days, "2, 3 or 4 Ṭebētu, …", from `calendar.dates`),
`bab_eclipse()` (the birth-month eclipse with its Babylonian and civil dates), `bab_omen_lines(family)`
(the family's omens quoted whole from `bab_omen`).

## 6. Evaluation

For each rule, in order:

0. **Group rules.** A rule that needs a thematic group's reading (`docs/modules/exams.md`, The groups) is left
   out of the run while that reading is absent. It is not listed as skipped and does not count in `unlock`.
1. **Blocked until defined.** A `blocked_until` field, or a `null` threshold in `when` or
   `strength`: listed under `blocked` (`kind: until_defined`) with `by`, `what`, `ref`.
2. **Skipped.** A `requires` key absent: listed under `skipped` with the missing keys and the
   exam that supplies them (`unlocked_by`). The same counts build `unlock`: for each exam, how
   many rules it would unlock, most first.
3. **Evaluated.** `when`, then `strength`, then the templates. A key found absent during
   evaluation (an earlier take, a window date) skips the rule as in step 2. A scale or field the
   observation does not record (SOI-R scoring, polarity sign convention) lists the rule as
   blocked with `kind: runtime`.
4. **Ranked and grouped** (sections 7 and 8).

## 7. Ranking and groups

```
fidelity(key) = clarity.<module of the key>, Da'at's fidelity F_m as the gather carries it
                (modules/visualizer/resolver/fidelity.py; none for subject.*, consistency.*, intake.*)
fidelity      = geometric mean of fidelity(key) over the keys the rule read that Da'at measures
                (0.7 when it measures none of them)
rank          = strength × fidelity × status weight (sourced 1.0, proposed 0.85)
```

There is one fidelity formula, Da'at's. The engine reads the gather that
`visualizer.resolver.resolve.gather()` makes (`profile.outputs_gather`): the symbol binding and Da'at
run once, and their `symbol.active`, `clarity.*` and gates reach the insights, the write-up and the
scene alike (`docs/audit/data-chain/review.md` 10). A vessel Da'at closes (no coverage) contributes
no key here either; `borderline.flags.self_harm_positive` passes a closed gate (owner's decision of
2026-12-10, `descent/gather.py` `RAISED_THROUGH_GATES`).

Items are sorted by rank (then id) and placed in their group. `--top N` keeps the N
highest-ranked across groups.

| Group | Holds |
|---|---|
| `now` | What is active in the subject's state at this reading (Digit Symbol, the Borderline count and states, the borderline empathy signature). |
| `pattern` | Stable structure (PAS levels and cluster, RAADS-R, the autistic empathy signature, journal volume). |
| `relationship` | How the subject relates (QCAE, SOI-R, Anima / Animus, PAS A-U and R-F with QCAE and RAADS-R). |
| `timing` | Running periods and transits, and readings placed inside them. |
| `next_step` | What to take, retake, complete, revisit or add. |

## 8. Profile namespace `insights.*`

`--observation` writes, and `engine.observation()` returns:

```json
{"observation": {"instrument": "insights", "instrument_version": "1.0.0", "observed_at": "...",
                 "rater": "computed", "source": "computed", "retake_count": 0, "snapshot_id": "..."},
 "values": {
   "insights.active":  [{"id", "group", "strength", "rank", "status",
                         "inputs": {key: {"value", "route": [17, 9, 10]}},
                         "text", "actions": [...], "timing": {"kind", "label", "start", "end"}}],
   "insights.unlock":  [{"exam", "count"}],
   "insights.blocked": ["rule id", ...]}}
```

`insights.active` is ordered by rank. `inputs` holds every profile value the rule required with the
route it descended by (channel numbers ending in 10, Tav), so an insight can be traced to the
answers behind it and to the station they came from. In the JSON result each fired item carries
`routes: {key: route}` beside `inputs`. `insights.*` is Malkhut's own record: the gather never
reads it back as a source.

## 9. Timing windows

A rule's `timing.window` is one of `mahadasha`, `antardasha`, `pratyantardasha`,
`sade_sati_phase`, `dhaiya`, `sade_sati_cycle`, `next_sade_sati`. The window holding the as-of
date is attached to the insight as `timing` (`kind`, `label`, `start`, `end`, `days_left`,
`days_to_start`, `years_left`, `next`, `next_start`, and the filled `timing.says` as `text`).
"Soon" readings use `days_left` against the engine thresholds `window_soon_days` (30) and
`md_end_soon_days` (730), and `days_to_start` against `next_sade_sati_soon_days` (730).

## 10. JSON output and UI presentation

```json
{"engine": "insights", "version", "as_of", "snapshot_id", "subject_id", "notes": [...],
 "summary": {"rules", "fired", "shown", "skipped_missing", "blocked_until_defined", "blocked_runtime"},
 "groups": {"now": [ITEM], "pattern": [...], "relationship": [...], "timing": [...], "next_step": [...]},
 "unlock": [{"exam", "count", "rules", "keys"}],
 "skipped": [{"id", "missing", "unlocked_by"}],
 "blocked": [{"id", "kind", "by", "what", "ref"}]}
ITEM = {"id", "title", "group", "modules", "strength", "fidelity", "rank", "status", "inputs",
        "text", "actions", "symbols": [{"id", "name", "means"}], "basis", "timing"?}
```

How the UI is expected to show it:

- Five tabs or sections in the group order above; inside each, cards in rank order. A card shows
  the title, the text, the actions as a checklist, and, when present, the timing line with a bar
  from `start` to `end` marked at the as-of date.
- Symbols appear as chips under the card; a chip opens the lexicon entry (`id`) and shows
  `means` on hover.
- Cross-module cards (two or more `modules`) carry the module badges, so the subject sees which
  exams agree.
- `strength` and `fidelity` drive the card's emphasis (size or opacity); `basis` and `inputs`
  sit behind an expander.
- `unlock` becomes the "What more exams would add" list, each entry linking to the exam.
- `blocked` is a developer view: what each module still has to define.

The Markdown format follows the same order: a section per group, a sub-heading per insight,
the text, the timing line (*When:*), the actions as bullets, the vocabulary line, an optional
`<sub>` line with id, status and basis, then "What more exams would add" (counts in words).

### 10.1 Scores are not shown to the subject (owner's decision)

The owner's decision, in the owner's words:

> "The actual numeric score does not need to be revealed to the end user at all."

refined by the owner to:

> "you can give exact dates, time periods, and dasas given that these are kind of important, but
> don't tell them what their RAADS score is for instance unless it is relevant (you exceed the X
> point threshold, aligning with Y result from Z module...)"

How the insights layer carries it out:

- **Machine fields keep every number.** `inputs`, `strength`, `fidelity`, `rank`, the `timing`
  fields, `unlock` counts and the `insights.*` observation are unchanged, for the UI and the
  system.
- **The subject's text (`title`, `text`, `actions`, timing line) shows no scores**: no subscale
  sums, totals, item means, percentages, criterion counts or strengths. A magnitude is said in
  words: the instrument's own response labels (QCAE "nearest 'slightly agree'"), "strongly",
  "past the point the instrument treats as significant", "stands out most", "noticeably".
- **Timing is exact**: dates, time periods, the dasha, antardasha and pratyantardasha lords with
  their start and end dates, Sade Sati phases with their dates, and the time left ("ends on 1 May
  2027, in 2 months"). A Babylonian date is a date ("3 Ṭebētu, year 2300 of the Seleucid Era", or the
  window's days, "2, 3 or 4 Ṭebētu";
  `bab_date()`, `bab_eclipse()`).
- **A threshold may be named with its number** where the insight is about crossing it and that
  matters to the reading, above all where it ties to another module's result ("your Social
  Relatedness has reached the instrument's 31-point threshold, which matches the empathy pattern
  from your QCAE"). The subject's own score still does not appear. Each such rule declares it in
  `threshold_disclosure`; 21 rules do (13 cross-module, aligned with QCAE, PAS, Borderline,
  Anima / Animus or Jyotish; 8 single-module, where the crossing of a published cut is itself the
  insight: the RAADS-R total and subscale cuts and the DSM five-or-more rule).
- **`check` enforces it**: literal digits in user text are refused (instrument names such as
  DSM-5-TR and ICD-11 excepted); a `{key}` slot may show only a name-valued key (the dasha lords,
  intake actors); a `{=expression}` slot may show only words, names, table text, dates and spans,
  or a threshold listed in the rule's `threshold_disclosure`; each disclosed threshold must be
  used and give a reason; table texts carry no numbers. `tests/test_disclosure.py` also renders
  every fired insight on the fixtures and samples and fails on any digit that is not a date, a
  span or a declared threshold.

## 11. Rule catalogue

### 11.1 Counts

305 rules: 80 sourced, 225 proposed. 115 of the proposed are the group rules of `groups.json`, added on
2026-12-26. The other 190: 80 sourced, 110 proposed (eight added on 2026-12-12 for the readings that left the takes'
`extra` and for what SOI-R and Anima / Animus say beside Borderline after the gather: BL-CORE-EMOTION,
BL-CORE-INTERPERSONAL, BL-CORE-IDENTITY, QCAE-PT-UNDER-AROUSAL, X-DESIRE-AHEAD-CLOSENESS,
X-BEHAVIOR-AHEAD-IMPULSE, X-POLARITY-GAP-CLOSENESS, X-FIRST-STAGE-IDENTITY; all proposed, words only,
continuous strength, no new threshold, every combination computed in the rule from the keys it reads).

| Group | Rules |
|---|---|
| now | 25 |
| pattern | 184 |
| relationship | 58 |
| timing | 15 |
| next_step | 23 |

| File | Rules | What it covers |
|---|---|---|
| `pas.json` | 29 | Each primitive pole; compensation, non-compensation and modification per dimension; repression, late surface, unmodified-plus, no / full compensation; Basic type and convergent cluster; undisciplined A; the five Digit Symbol bands; primitive changed between takes; later Wechsler form. |
| `qcae.json` | 19 | High and low on each of the five subscales; the cognitive-affective split both ways; both high, both low; contagion over perspective taking; change between takes; perspective taking under arousal against everyday perspective taking (QCAE-PT-UNDER-AROUSAL). |
| `raadsr.json` | 9 | Total and each subscale against its cut; subscale-only; sensory without social; crossing the cut between takes; retest due. |
| `soir.json` | 7 | Each facet gap by sign; the norm position (the facet furthest from its group's mean, and its side, no cut-off); record the scoring. |
| `aacs.json` | 1 | The side of the line's centre where the AACS self form places the subject. |
| `anima_animus.json` | 15 | Anima and animus stage; both; divergent routing; negative and positive faces; stage moved up; flat stages, polarity gap sizes, low carrier mode; polarity direction; carrier function; observer missing. |
| `borderline.json` | 36 | DSM five-or-more and below; the self-harm flag raised (BL-SELF-HARM-MARKED); strongest criterion; coordinate high and moved; each criterion high and identity low; eight Bollas constructs, four central features, depressive state, Antagonism, all-three CPTSD; the heaviest related state; feeds off or fixed; the core difficulty that weighs most (BL-CORE-EMOTION, -INTERPERSONAL, -IDENTITY: the largest of the three feature-group means, computed in the rule). |
| `jyotish.json` | 12 | Running mahadasha, antardasha, pratyantardasha; same lord; each ending soon; Sade Sati phase; next Sade Sati; Dhaiya; Saturn period inside Sade Sati; birth-time shift. |
| `babylonian.json` | 9 | The Babylonian sky, beside the Jyotish rules when both readings exist (section 11.5): the seven bodies by sign and god; the Babylonian date; planets invisible at the birth; the birth-month eclipse with its land and Jupiter's presence; the omen lines of MLC 2190, TCL 6 14 (come forth; sign places) and LBAT 1593; birth time (and place) to add Jyotish, while it is absent. |
| `cross.json` | 34 | Cross-module (below); since 2026-12-12 also SOI-R beside Borderline (X-DESIRE-AHEAD-CLOSENESS, X-BEHAVIOR-AHEAD-IMPULSE) and Anima / Animus beside Borderline (X-POLARITY-GAP-CLOSENESS, X-FIRST-STAGE-IDENTITY), replacing what the removed rising feeds contributed (VISION statement 17). |
| `writing.json` | 12 | Journal volume, rhythm, sparseness, short span; chat volume and sampled export; no writing; both kinds; journal reaching before Sade Sati; journal content, chat content, PAS from writing (blocked). |
| `data.json` | 7 | Exam that unlocks most; unfinished exams; oldest single reading; unexplained divergences; consistency check not run; Jyotish period lists missing; low confidence. |
| `groups.json` | 115 | One rule for each thematic group of `modules/exams/groups.json` that is read: the band its cards give, in words, and one thing to do with it. |

Cross-module rules (two or more exam modules): 35, the 34 of `cross.json` plus
`X-JOURNAL-BEFORE-SADE-SATI` (journal with Jyotish). By pair: QCAE with RAADS-R 5, QCAE with PAS 5,
QCAE with Borderline 1, SOI-R with PAS 2, SOI-R with QCAE 1, SOI-R with Borderline 3, Anima / Animus
with Borderline 4, with consistency 1, with PAS 1, PAS with RAADS-R 3, PAS with Borderline 2,
RAADS-R with Borderline 2, Jyotish with PAS 1, with Borderline 1, with QCAE 1, with the self-report
retakes 1, with the journal 1.

Blocked until a module defines a value: 3 (PAS indirect scoring 1, journal content analysis 1,
chat content analysis 1). Until the 2026-12-10 review it was 39, then 7 until the SOI-R norm
tables came in on 2026-12-12; section 11.4.

### 11.2 All rules

Generated by `python3 -m insights catalogue`. Status "(blocked)" marks a rule listed in 11.3.
The 115 group rules are left out here: they are all alike, and `docs/design/thematic-groups.md` lists the groups.

| id | group | modules | inputs | condition | status |
|---|---|---|---|---|---|
| AA-ANIMA-STAGE | relationship | anima_animus | `anima_animus.figure.operative`, `anima_animus.anima.stage.1`, `anima_animus.anima.stage.2`, `anima_animus.anima.stage.3`, `anima_animus.anima.stage.4` | operative figure is anima or both; reads the highest of anima.stage.1-4 | sourced |
| AA-ANIMUS-STAGE | relationship | anima_animus | `anima_animus.figure.operative`, `anima_animus.animus.stage.1`, `anima_animus.animus.stage.2`, `anima_animus.animus.stage.3`, `anima_animus.animus.stage.4` | operative figure is animus or both; reads the highest of animus.stage.1-4 | sourced |
| AA-BOTH | relationship | anima_animus | `anima_animus.figure.operative` | operative figure is both | proposed |
| AA-DIVERGENT | relationship | anima_animus | `anima_animus.figure.divergent`, `anima_animus.figure.operative`, `anima_animus.figure.basis`, `anima_animus.figure.divergent_steps` | figure.divergent is true | sourced |
| AA-FACE-NEGATIVE-ANIMUS | relationship | anima_animus | `anima_animus.animus.face`, `anima_animus.figure.operative` | animus.face is negative and the animus is operative | sourced |
| AA-FACE-NEGATIVE-ANIMA | relationship | anima_animus | `anima_animus.anima.face`, `anima_animus.figure.operative` | anima.face is negative and the anima is operative | proposed |
| AA-FACE-POSITIVE | relationship | anima_animus | `anima_animus.figure.operative`, `anima_animus.anima.face`, `anima_animus.animus.face` | the operative figure's face is positive | proposed |
| AA-STAGE-MOVED-UP | now | anima_animus | `anima_animus.figure.operative`, `anima_animus.anima.stage.1`, `anima_animus.anima.stage.2`, `anima_animus.anima.stage.3`, `anima_animus.anima.stage.4`, `anima_animus.animus.stage.1`, `anima_animus.animus.stage.2`, `anima_animus.animus.stage.3`, `anima_animus.animus.stage.4` | the operative figure's highest stage is higher than in the previous take | proposed |
| AA-STAGE-FLAT | relationship | anima_animus | `anima_animus.anima.stage.1`, `anima_animus.anima.stage.2`, `anima_animus.anima.stage.3`, `anima_animus.anima.stage.4`, `anima_animus.animus.stage.1`, `anima_animus.animus.stage.2`, `anima_animus.animus.stage.3`, `anima_animus.animus.stage.4` | both figures' highest stage share at or below T.aa_stage_flat (0.3; an even spread is 0.25; proposed) | sourced |
| AA-POLARITY-DIRECTION | relationship | anima_animus | `anima_animus.polarity.self`, `anima_animus.polarity.observer`, `anima_animus.polarity.gap` | polarity.gap is not 0 (direction read with the recorded sign convention) | sourced |
| AA-POLARITY-GAP-LARGE | relationship | anima_animus | `anima_animus.polarity.gap` | abs(polarity.gap) at or above T.aa_polarity_gap_large (two TMF points, 2/6; proposed) | proposed |
| AA-POLARITY-GAP-SMALL | relationship | anima_animus | `anima_animus.polarity.gap` | abs(polarity.gap) at or below T.aa_polarity_gap_small (one TMF point, 1/6; proposed) | proposed |
| AA-TYPE-CARRIER | pattern | anima_animus | `anima_animus.type.inferior`, `anima_animus.type.dominant`, `anima_animus.figure.operative` | type.inferior and type.dominant present | sourced |
| AA-TYPE-CARRIER-LOW | pattern | anima_animus | `anima_animus.type.inferior`, `anima_animus.type.IS`, `anima_animus.type.ES`, `anima_animus.type.IN`, `anima_animus.type.EN`, `anima_animus.type.IT`, `anima_animus.type.ET`, `anima_animus.type.IF`, `anima_animus.type.EF` | score of the inferior mode at or below T.aa_type_low (0.25, mean item 2 of 1-5; proposed) | proposed |
| AA-OBSERVER-MISSING | next_step | anima_animus | `anima_animus.polarity.self` | polarity.self present and polarity.observer absent | sourced |
| AACS-SIDE | now | aacs | `aacs.continuum` | always: the side of the line's centre, in words | proposed |
| BAB-SKY | pattern | babylonian | `babylonian.positions.*` | always, when the Babylonian positions are known; the Moon's two signs when babylonian.moon_sign_uncertain | sourced |
| BAB-MONTH | pattern | babylonian | `babylonian.month`, `babylonian.day`, `babylonian.input_level` | always, when the Babylonian month and day are known | proposed |
| BAB-VISIBILITY | pattern | babylonian | `babylonian.visibility.*` | at least one planet's babylonian.visibility is invisible | proposed |
| BAB-ECLIPSE | pattern | babylonian | `babylonian.eclipse.kind`, `babylonian.eclipse.land`, `babylonian.eclipse.jupiter_present`, `babylonian.month` | babylonian.eclipse.kind is lunar or solar (an eclipse in the birth's Babylonian month) | proposed |
| BAB-OMEN-PLACE | pattern | babylonian | `babylonian.omens`, `babylonian.positions.*` | babylonian.omens holds an MLC 2190 line (the place of Jupiter, Venus, Mercury; the Moon rising in latitude) | sourced |
| BAB-OMEN-COME-FORTH | pattern | babylonian | `babylonian.omens` | babylonian.omens holds a TCL 6 14 'has come forth' line (obv. 27-33, rev. 7-9) | sourced |
| BAB-OMEN-SIGN-PLACE | pattern | babylonian | `babylonian.omens`, `babylonian.moon_sign` | babylonian.omens holds a TCL 6 14 'place of' sign line (obv. 22-25; the Moon's sign, when certain) | proposed |
| BAB-OMEN-SIGN-REGION | pattern | babylonian | `babylonian.omens`, `babylonian.moon_sign` | babylonian.omens holds an LBAT 1593 'born in the region of' line (the Moon's sign, when certain) | proposed |
| NEXT-BABYLONIAN-TO-JYOTISH | next_step | babylonian | `babylonian.input_level` | there is a Babylonian reading and no Jyotish reading, because the birth time (or the time and place) is missing | proposed |
| BL-DSM-FIVE | now | borderline | `borderline.dsm.count` | DSM criterion count 5 or more (the DSM-5-TR five-or-more rule) | sourced |
| BL-SELF-HARM-MARKED | now | borderline | `borderline.flags.self_harm_positive` | borderline.flags.self_harm_positive is true (dcs.5a or dcs.5b answered at or above the flag's threshold) | sourced |
| BL-DSM-BELOW | pattern | borderline | `borderline.dsm.count` | DSM criterion count 1 to 4 | sourced |
| BL-DSM-TOP | pattern | borderline | `borderline.dsm.1`, `borderline.dsm.2`, `borderline.dsm.3`, `borderline.dsm.4`, `borderline.dsm.5`, `borderline.dsm.6`, `borderline.dsm.7`, `borderline.dsm.8`, `borderline.dsm.9` | always, when the nine criterion scores are present and one is above zero | proposed |
| BL-COORDINATE-HIGH | now | borderline | `borderline.coordinate` | borderline coordinate at or above T.bl_coordinate_high (0.5 of its 0-1 range; proposed) | proposed |
| BL-COORDINATE-CHANGED | pattern | borderline | `borderline.coordinate` | coordinate moved by at least 10% of its recorded range since the previous reading | proposed |
| BL-DSM-1-HIGH | pattern | borderline | `borderline.dsm.1` | DSM criterion 1 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | sourced |
| BL-DSM-2-HIGH | pattern | borderline | `borderline.dsm.2` | DSM criterion 2 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | proposed |
| BL-DSM-3-HIGH | pattern | borderline | `borderline.dsm.3` | DSM criterion 3 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | sourced |
| BL-DSM-4-HIGH | pattern | borderline | `borderline.dsm.4` | DSM criterion 4 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | proposed |
| BL-DSM-5-HIGH | pattern | borderline | `borderline.dsm.5` | DSM criterion 5 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | proposed |
| BL-DSM-6-HIGH | pattern | borderline | `borderline.dsm.6` | DSM criterion 6 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | sourced |
| BL-DSM-7-HIGH | pattern | borderline | `borderline.dsm.7` | DSM criterion 7 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | proposed |
| BL-DSM-8-HIGH | pattern | borderline | `borderline.dsm.8` | DSM criterion 8 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | proposed |
| BL-DSM-9-HIGH | pattern | borderline | `borderline.dsm.9` | DSM criterion 9 severity at or above T.bl_criterion_high (0.75 of 0-1; proposed) | proposed |
| BL-DSM-3-LOW | pattern | borderline | `borderline.dsm.3` | DSM criterion 3 (identity disturbance) at or below T.bl_criterion_low (0.25 of 0-1; proposed) | proposed |
| BL-BOLLAS-TURBULENCE | pattern | borderline | `borderline.bollas.turbulence_as_primary_object` | Bollas construct 'Turbulence as primary object' at or above T.bl_bollas_high (0.75, mean answer 4 of 1-5; proposed) | proposed |
| BL-BOLLAS-WIDENING | pattern | borderline | `borderline.bollas.widening_gyre` | Bollas construct 'Widening gyre' at or above T.bl_bollas_high (0.75, mean answer 4 of 1-5; proposed) | proposed |
| BL-BOLLAS-MERGER-AFFLICTION | pattern | borderline | `borderline.bollas.merger_through_affliction` | Bollas construct 'Merger through affliction' at or above T.bl_bollas_high (0.75, mean answer 4 of 1-5; proposed) | proposed |
| BL-BOLLAS-FULLNESS-EMPTINESS | pattern | borderline | `borderline.bollas.fullness_and_emptiness` | Bollas construct 'Fullness and emptiness' at or above T.bl_bollas_high (0.75, mean answer 4 of 1-5; proposed) | proposed |
| BL-BOLLAS-SCREEN-SELF | pattern | borderline | `borderline.bollas.screen_objects_and_the_contractual_false_self` | Bollas construct 'Screen objects and the contractual false self' at or above T.bl_bollas_high (0.75, mean answer 4 of 1-5; proposed) | proposed |
| BL-BOLLAS-VERTIGINOUS | pattern | borderline | `borderline.bollas.vertiginous_self` | Bollas construct 'The vertiginous self' at or above T.bl_bollas_high (0.75, mean answer 4 of 1-5; proposed) | proposed |
| BL-BOLLAS-CATASTROPHE | pattern | borderline | `borderline.bollas.catastrophe_affinity` | Bollas construct 'Catastrophe affinity' at or above T.bl_bollas_high (0.75, mean answer 4 of 1-5; proposed) | proposed |
| BL-BOLLAS-RETREAT-RETURN | pattern | borderline | `borderline.bollas.retreat_and_return` | Bollas construct 'Retreat and return' at or above T.bl_bollas_high (0.75, mean answer 4 of 1-5; proposed) | proposed |
| BL-FEATURE-4 | pattern | borderline | `borderline.features.4` | PAI-BOR feature 4 (Intense moods) at or above T.bl_feature_high (2/3, PAI-BOR 'mainly true'; proposed) | sourced |
| BL-FEATURE-1 | pattern | borderline | `borderline.features.1` | PAI-BOR feature 1 (Sudden mood shifts) at or above T.bl_feature_high (2/3, PAI-BOR 'mainly true'; proposed) | sourced |
| BL-FEATURE-5 | pattern | borderline | `borderline.features.5` | PAI-BOR feature 5 (Chronic emptiness) at or above T.bl_feature_high (2/3, PAI-BOR 'mainly true'; proposed) | sourced |
| BL-FEATURE-23 | pattern | borderline | `borderline.features.23` | PAI-BOR feature 23 (Reckless person) at or above T.bl_feature_high (2/3, PAI-BOR 'mainly true'; proposed) | sourced |
| BL-STATE-DEPRESSIVE | now | borderline | `borderline.states.depressive` | depressive state weight at or above T.bl_state_high (0.5 of 0-1; proposed) | proposed |
| BL-STATE-TOP | now | borderline | `borderline.states.*` | always, when related-state weights are present and one is above zero | proposed |
| BL-AMPD-ANTAGONISM | relationship | borderline | `borderline.ampd.antagonism` | Section III Antagonism at or above T.bl_axis_high (0.5 of 0-1; proposed) | proposed |
| BL-CPTSD-ALL | now | borderline | `borderline.cptsd.affect_dysregulation`, `borderline.cptsd.negative_self_concept`, `borderline.cptsd.disturbed_relationships` | all three CPTSD disturbances at or above T.bl_axis_high (0.5 of 0-1; proposed) | sourced |
| BL-FEED-OFF | next_step | borderline | `borderline.feeds.*` | one or more feeds recorded as off or fixed | sourced |
| X-AUTISTIC-SIGNATURE-CONFIRMED | pattern | qcae, raadsr | `qcae.cognitive`, `qcae.affective`, `raadsr.social_relatedness` | QCAE cognitive low (mean item 2 or less) with affective intact or high, and RAADS-R Social Relatedness at or above 31 | sourced |
| X-AUTISTIC-SIGNATURE-UNCONFIRMED | pattern | qcae, raadsr | `qcae.cognitive`, `qcae.affective`, `raadsr.social_relatedness` | QCAE cognitive low with affective intact or high, and RAADS-R Social Relatedness below 31 | sourced |
| X-SOCIAL-COST-NOT-READING | pattern | qcae, raadsr | `qcae.cognitive`, `raadsr.social_relatedness` | QCAE cognitive high (mean item 3 or more) and RAADS-R Social Relatedness at or above 31 | proposed |
| X-PT-LOW-SR | relationship | qcae, raadsr | `qcae.perspective_taking`, `raadsr.social_relatedness` | QCAE Perspective Taking low and RAADS-R Social Relatedness at or above 31 | sourced |
| X-SPLIT-COG-PAS-R | relationship | qcae, pas | `qcae.cognitive`, `qcae.affective`, `pas.rf.primitive`, `pas.rf.compensation` | QCAE cognitive high and affective low, and PAS R-F appears Regulated (R primitive uncompensated, or F compensated) | proposed |
| X-SPLIT-COG-PAS-F | relationship | qcae, pas | `qcae.cognitive`, `qcae.affective`, `pas.rf.primitive`, `pas.rf.compensation` | QCAE cognitive high and affective low, and PAS R-F primitive F | proposed |
| X-CONTAGION-PAS-F | relationship | qcae, pas | `qcae.emotion_contagion`, `pas.rf.primitive` | QCAE Emotion Contagion high and PAS R-F primitive F | proposed |
| X-CONTAGION-LOW-PAS-R | relationship | qcae, pas | `qcae.emotion_contagion`, `pas.rf.primitive`, `pas.rf.compensation` | QCAE Emotion Contagion low and PAS R-F primitive R, uncompensated | proposed |
| X-BORDERLINE-EMPATHY-SIGNATURE | now | qcae, borderline | `qcae.emotion_contagion`, `qcae.perspective_taking`, `borderline.dsm.count` | QCAE Emotion Contagion high, Perspective Taking low, and DSM criterion count 5 or more | sourced |
| X-DESIRE-HELD-PAS-COMP | relationship | soir, pas | `soir.desire`, `soir.behavior`, `pas.ei.primitive`, `pas.ei.compensation`, `pas.ei.modification`, `pas.rf.primitive`, `pas.rf.compensation`, `pas.rf.modification`, `pas.au.primitive`, `pas.au.compensation`, `pas.au.modification` | SOI-R Desire above Behavior and at least one PAS dimension compensated | proposed |
| X-BEHAVIOR-AHEAD-DS-EXTREME | now | soir, pas | `soir.desire`, `soir.behavior`, `pas.digit_symbol` | SOI-R Behavior above Desire and PAS Digit Symbol extreme (u+/l+ or c+/h+) | sourced |
| X-BEHAVIOR-AHEAD-CONTAGION | relationship | soir, qcae | `soir.desire`, `soir.behavior`, `qcae.emotion_contagion` | SOI-R Behavior above Desire and QCAE Emotion Contagion high | proposed |
| X-BEHAVIOR-AHEAD-CRITERION-4 | now | soir, borderline | `soir.desire`, `soir.behavior`, `borderline.dsm.1`, `borderline.dsm.2`, `borderline.dsm.3`, `borderline.dsm.4`, `borderline.dsm.5`, `borderline.dsm.6`, `borderline.dsm.7`, `borderline.dsm.8`, `borderline.dsm.9` | SOI-R Behavior above Desire and DSM criterion 4 (impulsivity) the highest of the nine | sourced |
| X-POLARITY-GAP-DIVERGENCES | next_step | anima_animus, consistency | `anima_animus.polarity.gap`, `consistency.divergences` | TMF self and observer ratings differ and at least one cross-exam divergence has no explanation | proposed |
| X-NEGATIVE-FACE-CRITERIA | relationship | anima_animus, borderline | `anima_animus.figure.operative`, `anima_animus.anima.face`, `anima_animus.animus.face`, `borderline.dsm.count` | operative figure shows its negative face, and DSM criterion count 5 or more | sourced |
| X-DIVERGENT-FIGURE-RELATIONSHIPS | relationship | anima_animus, borderline | `anima_animus.figure.divergent`, `borderline.dsm.1`, `borderline.dsm.2`, `borderline.dsm.3`, `borderline.dsm.4`, `borderline.dsm.5`, `borderline.dsm.6`, `borderline.dsm.7`, `borderline.dsm.8`, `borderline.dsm.9` | figure answers diverge across steps, and DSM criterion 2 or 3 is the highest of the nine | proposed |
| X-SLTDI-PAS-EI | pattern | anima_animus, pas | `anima_animus.type.dominant`, `pas.ei.primitive`, `pas.ei.compensation` | SL-TDI dominant attitude differs from PAS E-I as it appears (primitive, or its opposite if compensated) | proposed |
| X-DS-LOW-SADE-SATI | timing | pas, jyotish | `pas.digit_symbol`, `jyotish.sade_sati_phase` | PAS Digit Symbol low or very low, during any Sade Sati phase | proposed |
| X-CRITERIA-IN-SADE-SATI | timing | borderline, jyotish | `borderline.dsm.count`, `jyotish.sade_sati_phase` | DSM criterion count 5 or more, during any Sade Sati phase | sourced |
| X-BORDERLINE-OR-AUTISTIC-SOCIAL | pattern | borderline, raadsr | `borderline.dsm.count`, `raadsr.social_relatedness` | at least one DSM criterion counts, and RAADS-R Social Relatedness at or above 31 | sourced |
| X-BORDERLINE-OR-SENSORY | pattern | borderline, raadsr | `borderline.dsm.count`, `raadsr.sensory_motor` | at least one DSM criterion counts, and RAADS-R Sensory Motor at or above 16 | sourced |
| X-PAS-U-SOCIAL | relationship | pas, raadsr | `pas.au.primitive`, `pas.au.compensation`, `raadsr.social_relatedness` | PAS A-U appears role-Uniform and RAADS-R Social Relatedness at or above 31 | proposed |
| X-PAS-I-SOCIAL | relationship | pas, raadsr | `pas.ei.primitive`, `pas.ei.compensation`, `raadsr.social_relatedness` | PAS E-I primitive I, uncompensated, and RAADS-R Social Relatedness at or above 31 | proposed |
| X-PAS-A-PT-HIGH | relationship | pas, qcae | `pas.au.primitive`, `pas.au.compensation`, `qcae.perspective_taking` | PAS A-U appears role-Adaptive and QCAE Perspective Taking high | proposed |
| X-CI-PAS-R | pattern | raadsr, pas | `raadsr.circumscribed_interests`, `pas.rf.primitive` | RAADS-R Circumscribed Interests at or above 15 and PAS R-F primitive R | proposed |
| X-LANGUAGE-PT-LOW | relationship | raadsr, qcae | `raadsr.language`, `qcae.perspective_taking` | RAADS-R Language at or above 4 and QCAE Perspective Taking low | proposed |
| X-REPRESSION-CRITERIA | now | pas, borderline | `pas.ei.primitive`, `pas.ei.compensation`, `pas.ei.modification`, `pas.rf.primitive`, `pas.rf.compensation`, `pas.rf.modification`, `pas.au.primitive`, `pas.au.compensation`, `pas.au.modification`, `borderline.dsm.count` | a PAS dimension with a strong primitive and intense compensation (repression), and at least one DSM criterion | sourced |
| X-DS-EXTREME-MOOD | now | pas, borderline | `pas.digit_symbol`, `borderline.dsm.1`, `borderline.dsm.2`, `borderline.dsm.3`, `borderline.dsm.4`, `borderline.dsm.5`, `borderline.dsm.6`, `borderline.dsm.7`, `borderline.dsm.8`, `borderline.dsm.9` | PAS Digit Symbol extreme and DSM criterion 6 (affective instability) the highest of the nine | sourced |
| X-RETAKE-AFTER-PERIOD-CHANGE | next_step | jyotish, pas, qcae, raadsr, soir, anima_animus | `jyotish.antardasha` | antardasha ends within 30 days and at least one self-report exam has been taken only once | proposed |
| X-SATURN-SPLIT-COG | timing | jyotish, qcae | `jyotish.mahadasha`, `qcae.cognitive`, `qcae.affective` | Saturn mahadasha and QCAE cognitive high with affective low | proposed |
| NEXT-EXAM | next_step | insights | none | some rule is waiting on an exam not yet taken | proposed |
| NEXT-INCOMPLETE | next_step | insights | none | an observation records fewer items answered than items total | proposed |
| NEXT-RETAKE | next_step | insights | none | a self-report exam taken once, 180 or more days ago | proposed |
| NEXT-DIVERGENCES | next_step | consistency | `consistency.divergences` | at least one cross-exam divergence without an explanation | sourced |
| NEXT-CONSISTENCY-RUN | next_step | consistency | none | two or more self-report exams and no consistency check | sourced |
| NEXT-JYOTISH-PERIODS | next_step | jyotish | `jyotish.mahadasha`, `jyotish.antardasha` | Jyotish present but jyotish.extra lacks the antardasha list | proposed |
| NEXT-CONFIDENCE-LOW | next_step | insights | none | lowest recorded observation confidence below T.confidence_low (0.5; proposed) | proposed |
| JY-MD | timing | jyotish | `jyotish.mahadasha` | always, when the mahadasha is known | sourced |
| JY-AD | timing | jyotish | `jyotish.mahadasha`, `jyotish.antardasha` | antardasha lord differs from the mahadasha lord | sourced |
| JY-MD-AD-SAME | timing | jyotish | `jyotish.mahadasha`, `jyotish.antardasha` | antardasha lord equals mahadasha lord (the first sub-period of a mahadasha) | sourced |
| JY-PD | timing | jyotish | `jyotish.pratyantardasha`, `jyotish.antardasha` | always, when the pratyantardasha is known | sourced |
| JY-AD-ENDS-SOON | timing | jyotish | `jyotish.antardasha` | the running antardasha ends within 30 days | proposed |
| JY-PD-ENDS-SOON | timing | jyotish | `jyotish.pratyantardasha` | the running pratyantardasha ends within 30 days | proposed |
| JY-MD-ENDS | timing | jyotish | `jyotish.mahadasha` | the running mahadasha ends within 730 days | proposed |
| JY-SS-PHASE | timing | jyotish | `jyotish.sade_sati_phase` | Saturn in the 12th, 1st or 2nd sign from the natal Moon | proposed |
| JY-SS-NEXT | timing | jyotish | `jyotish.sade_sati_phase` | not in Sade Sati, and the next cycle starts within 730 days | proposed |
| JY-DHAIYA | timing | jyotish | `jyotish.dhaiya` | Saturn in the 4th or 8th sign from the natal Moon | proposed |
| JY-SATURN-DOUBLE | timing | jyotish | `jyotish.mahadasha`, `jyotish.sade_sati_phase` | Saturn mahadasha and any Sade Sati phase | proposed |
| JY-BIRTH-TIME | next_step | jyotish | `jyotish.mahadasha` | birth-time uncertainty shifts the mahadasha boundaries by 7 days or more | proposed |
| PAS-EI-E | pattern | pas | `pas.ei.primitive` | pas.ei.primitive is E or E+ | sourced |
| PAS-EI-I | pattern | pas | `pas.ei.primitive` | pas.ei.primitive is I or I+ | sourced |
| PAS-RF-R | pattern | pas | `pas.rf.primitive` | pas.rf.primitive is R or R+ | sourced |
| PAS-RF-F | pattern | pas | `pas.rf.primitive` | pas.rf.primitive is F or F+ | sourced |
| PAS-AU-A | relationship | pas | `pas.au.primitive` | pas.au.primitive is A or A+ | sourced |
| PAS-AU-U | relationship | pas | `pas.au.primitive` | pas.au.primitive is U or U+ | sourced |
| PAS-EI-COMP | pattern | pas | `pas.ei.primitive`, `pas.ei.compensation` | pas.ei.compensation is c or c+ | sourced |
| PAS-RF-COMP | pattern | pas | `pas.rf.primitive`, `pas.rf.compensation` | pas.rf.compensation is c or c+ | sourced |
| PAS-AU-COMP | relationship | pas | `pas.au.primitive`, `pas.au.compensation` | pas.au.compensation is c or c+ | sourced |
| PAS-EI-UNCOMP | pattern | pas | `pas.ei.primitive`, `pas.ei.compensation` | pas.ei.compensation is u or u+ | sourced |
| PAS-RF-UNCOMP | pattern | pas | `pas.rf.primitive`, `pas.rf.compensation` | pas.rf.compensation is u or u+ | sourced |
| PAS-AU-UNCOMP | relationship | pas | `pas.au.primitive`, `pas.au.compensation` | pas.au.compensation is u or u+ | sourced |
| PAS-EI-MOD | pattern | pas | `pas.ei.primitive`, `pas.ei.modification` | pas.ei.modification is c or c+ | sourced |
| PAS-RF-MOD | pattern | pas | `pas.rf.primitive`, `pas.rf.modification` | pas.rf.modification is c or c+ | sourced |
| PAS-AU-MOD | relationship | pas | `pas.au.primitive`, `pas.au.modification` | pas.au.modification is c or c+ | sourced |
| PAS-MOD-UPLUS | pattern | pas | `pas.ei.primitive`, `pas.ei.compensation`, `pas.ei.modification`, `pas.rf.primitive`, `pas.rf.compensation`, `pas.rf.modification`, `pas.au.primitive`, `pas.au.compensation`, `pas.au.modification` | any of pas.ei/rf/au.modification is u+ | sourced |
| PAS-LATE-SURFACE | now | pas | `pas.ei.primitive`, `pas.ei.compensation`, `pas.ei.modification`, `pas.rf.primitive`, `pas.rf.compensation`, `pas.rf.modification`, `pas.au.primitive`, `pas.au.compensation`, `pas.au.modification` | on some dimension compensation is u/u+ and modification is c/c+ | sourced |
| PAS-REPRESSION | now | pas | `pas.ei.primitive`, `pas.ei.compensation`, `pas.ei.modification`, `pas.rf.primitive`, `pas.rf.compensation`, `pas.rf.modification`, `pas.au.primitive`, `pas.au.compensation`, `pas.au.modification` | on some dimension the primitive carries + and compensation is c+ | sourced |
| PAS-COMP-NONE | pattern | pas | `pas.ei.primitive`, `pas.ei.compensation`, `pas.ei.modification`, `pas.rf.primitive`, `pas.rf.compensation`, `pas.rf.modification`, `pas.au.primitive`, `pas.au.compensation`, `pas.au.modification` | all three compensations and all three modifications are u or u+ | sourced |
| PAS-COMP-MAX | pattern | pas | `pas.ei.primitive`, `pas.ei.compensation`, `pas.ei.modification`, `pas.rf.primitive`, `pas.rf.compensation`, `pas.rf.modification`, `pas.au.primitive`, `pas.au.compensation`, `pas.au.modification` | all three compensations and all three modifications are c or c+ | sourced |
| PAS-BASIC-CLUSTER | pattern | pas | `pas.ei.primitive`, `pas.ei.compensation`, `pas.rf.primitive`, `pas.rf.compensation`, `pas.au.primitive`, `pas.au.compensation` | all three primitives and compensations present | sourced |
| PAS-A-UNDISCIPLINED | relationship | pas | `pas.au.primitive`, `pas.au.compensation`, `pas.au.modification` | pas.au is A+ u+ u+ | sourced |
| PAS-DS-VERY-LOW | now | pas | `pas.digit_symbol` | pas.digit_symbol is l+ (chart) or u+ (prose) | sourced |
| PAS-DS-LOW | now | pas | `pas.digit_symbol` | pas.digit_symbol is l (chart) or u (prose) | sourced |
| PAS-DS-MODERATE | now | pas | `pas.digit_symbol` | pas.digit_symbol is m (chart) or c (prose) | sourced |
| PAS-DS-HIGH | now | pas | `pas.digit_symbol` | pas.digit_symbol is h | sourced |
| PAS-DS-VERY-HIGH | now | pas | `pas.digit_symbol` | pas.digit_symbol is h+ (chart) or c+ (prose) | sourced |
| PAS-PRIMITIVE-CHANGED | next_step | pas | `pas.ei.primitive`, `pas.rf.primitive`, `pas.au.primitive` | a primitive pole differs from the previous PAS take | sourced |
| PAS-FORM-LATER | next_step | pas | `pas.ei.primitive` | the PAS observation's test_form is 'later' | sourced |
| QCAE-PT-HIGH | relationship | qcae | `qcae.perspective_taking` | Perspective Taking items average 3 (Slightly agree) or more | proposed |
| QCAE-PT-LOW | relationship | qcae | `qcae.perspective_taking` | Perspective Taking items average 2 (Slightly disagree) or less | proposed |
| QCAE-OS-HIGH | relationship | qcae | `qcae.online_simulation` | Online Simulation items average 3 or more | proposed |
| QCAE-OS-LOW | relationship | qcae | `qcae.online_simulation` | Online Simulation items average 2 or less | proposed |
| QCAE-EC-HIGH | now | qcae | `qcae.emotion_contagion` | Emotion Contagion items average 3 or more | proposed |
| QCAE-EC-LOW | relationship | qcae | `qcae.emotion_contagion` | Emotion Contagion items average 2 or less | proposed |
| QCAE-PER-HIGH | pattern | qcae | `qcae.peripheral_responsivity` | Peripheral Responsivity items average 3 or more | proposed |
| QCAE-PER-LOW | relationship | qcae | `qcae.peripheral_responsivity` | Peripheral Responsivity items average 2 or less | proposed |
| QCAE-PROX-HIGH | relationship | qcae | `qcae.proximal_responsivity` | Proximal Responsivity items average 3 or more | proposed |
| QCAE-PROX-LOW | relationship | qcae | `qcae.proximal_responsivity` | Proximal Responsivity items average 2 or less | proposed |
| QCAE-SPLIT-COG | relationship | qcae | `qcae.cognitive`, `qcae.affective` | cognitive items average 3 or more and affective items 2 or less | proposed |
| QCAE-SPLIT-AFF | relationship | qcae | `qcae.cognitive`, `qcae.affective` | affective items average 3 or more and cognitive items 2 or less | proposed |
| QCAE-BOTH-HIGH | relationship | qcae | `qcae.cognitive`, `qcae.affective` | cognitive and affective items both average 3 or more | proposed |
| QCAE-BOTH-LOW | relationship | qcae | `qcae.cognitive`, `qcae.affective` | cognitive and affective items both average 2 or less | proposed |
| QCAE-CONTAGION-OVER-PT | relationship | qcae | `qcae.emotion_contagion`, `qcae.perspective_taking` | Emotion Contagion items average 3 or more and Perspective Taking items 2 or less | proposed |
| QCAE-CONTAGION-UNSTABLE-PT | relationship | qcae | `qcae.emotion_contagion`, `qcae.perspective_taking` | Emotion Contagion items average 3 or more and Perspective Taking moved by at least T.qcae_pt_instability (3 points) since the previous take (proposed) | proposed |
| QCAE-CHANGE-AFF | now | qcae | `qcae.affective` | affective empathy moved by at least 10% of its range since the previous take | proposed |
| QCAE-CHANGE-COG | now | qcae | `qcae.cognitive` | cognitive empathy moved by at least 10% of its range since the previous take | proposed |
| RAADSR-TOTAL | pattern | raadsr | `raadsr.total` | raadsr.total >= 65 | sourced |
| RAADSR-SR | relationship | raadsr | `raadsr.social_relatedness` | raadsr.social_relatedness >= 31 | sourced |
| RAADSR-CI | pattern | raadsr | `raadsr.circumscribed_interests` | raadsr.circumscribed_interests >= 15 | sourced |
| RAADSR-LANG | relationship | raadsr | `raadsr.language` | raadsr.language >= 4 | sourced |
| RAADSR-SM | now | raadsr | `raadsr.sensory_motor` | raadsr.sensory_motor >= 16 | sourced |
| RAADSR-SUBSCALE-ONLY | pattern | raadsr | `raadsr.total`, `raadsr.social_relatedness`, `raadsr.circumscribed_interests`, `raadsr.language`, `raadsr.sensory_motor` | total below 65 and at least one subscale at or above its cut point | sourced |
| RAADSR-SENSORY-WITHOUT-SOCIAL | now | raadsr | `raadsr.sensory_motor`, `raadsr.social_relatedness` | sensory_motor >= 16 and social_relatedness < 31 | proposed |
| RAADSR-CROSSED-CUT | next_step | raadsr | `raadsr.total` | raadsr.total and the previous take fall on different sides of 65 | sourced |
| RAADSR-RETEST-DUE | next_step | raadsr | `raadsr.total` | RAADS-R taken once, at least 365 days ago | sourced |
| SOIR-DESIRE-OVER-BEHAVIOR | relationship | soir | `soir.desire`, `soir.behavior` | soir.desire > soir.behavior | proposed |
| SOIR-BEHAVIOR-OVER-DESIRE | relationship | soir | `soir.desire`, `soir.behavior` | soir.behavior > soir.desire | proposed |
| SOIR-DESIRE-OVER-ATTITUDE | relationship | soir | `soir.desire`, `soir.attitude` | soir.desire > soir.attitude | proposed |
| SOIR-BEHAVIOR-OVER-ATTITUDE | relationship | soir | `soir.behavior`, `soir.attitude` | soir.behavior > soir.attitude | proposed |
| SOIR-ATTITUDE-OVER-BEHAVIOR | relationship | soir | `soir.behavior`, `soir.attitude` | soir.attitude > soir.behavior | proposed |
| SOIR-NORM-POSITION | relationship | soir | `soir.behavior`, `soir.attitude`, `soir.desire` | always: a position against the published norms, with no cut-off | proposed |
| SOIR-RECORD-SCORING | next_step | soir | `soir.desire` | the SOI-R observation lacks aggregation or form | sourced |
| JOURNAL-VOLUME | pattern | journal | `journal.words`, `journal.entries_count`, `journal.span_days` | journal word count above zero | proposed |
| JOURNAL-RHYTHM | pattern | journal | `journal.words`, `journal.entries_count`, `journal.span_days` | at least one entry a week on average over the span | proposed |
| JOURNAL-SPARSE | next_step | journal | `journal.words`, `journal.entries_count`, `journal.span_days` | fewer than one entry a week on average over the span | proposed |
| JOURNAL-SHORT-SPAN | next_step | journal | `journal.span_days` | journal span under 180 days | proposed |
| JOURNAL-CONTENT | pattern | journal | `journal.content.*` | when journal content analysis exists | proposed (blocked) |
| INTAKE-VOLUME | pattern | intake | `intake.messages`, `intake.actors`, `intake.span_days` | chat intake export with messages | proposed |
| INTAKE-SAMPLE | next_step | intake | `intake.coverage` | manifest coverage is sample | sourced |
| INTAKE-CONTENT | relationship | intake | `intake.content.*` | when chat content analysis exists | proposed (blocked) |
| PAS-INDIRECT | pattern | pas, journal, intake | `pas.indirect.*` | when an indirect PAS scoring exists | proposed (blocked) |
| WRITING-NONE | next_step | journal, intake | none | no journal and no chat intake | proposed |
| WRITING-BOTH | next_step | journal, intake | `journal.words`, `intake.messages` | both journal and chat intake present | proposed |
| X-JOURNAL-BEFORE-SADE-SATI | timing | journal, jyotish | `journal.span_days`, `jyotish.sade_sati_phase` | in Sade Sati, and the journal span is longer than the time since the cycle began | proposed |

### 11.3 Rules blocked until a module defines a value

Generated by `python3 -m insights catalogue --blocked`. Each rule is written against the named
value; it runs once the module's document defines the value and `rules/thresholds.json` carries
it (or, for `blocked_until`, once the input exists). The items match docs/index/dimensions.md
section 6.

| id | blocked by | value needed |
|---|---|---|
| JOURNAL-CONTENT | Journal content analysis | journal.content.*: no module reads the content of the subject's writing |
| INTAKE-CONTENT | Chat intake analysis | intake.content.*: 'the analysis tool' is named in the intake document and not built |
| PAS-INDIRECT | PAS | pas.indirect.*: indirect assessment ('reading speeches') has no scoring specified |

Rules can also be blocked at run time (`kind: runtime`) when an observation does not record a
field the reading needs: SOI-R `aggregation` and `form` (all `soir_frac` strengths), Anima /
Animus `polarity_feminine_high` (polarity direction) and `polarity_range`, Borderline
`value_range` (coordinate change).

### 11.4 Module values still missing

Review of 2026-12-10, run once every scorer existed. Profiles were built end to end: the exam
runner (`server/examrunner`, dev login, birth data through the static geocoder and the Jyotish
stub driver) took every exam twice with four answer patterns (option cycling, all top, all bottom,
all middle); the scorers wrote to the profile store (`modules/profile`); the export went through
the Yesod gather (`modules/descent`) into the engine. The fixture `tests/fixtures/profile_cross.json`
(with the intake observation) and the two visualizer samples were run beside them.
`server/tests/test_insights_review.py` repeats the end-to-end run in CI.

**Result.** 175 rules. 134 fire on at least one of the seven profiles (92 on the end-to-end
profiles alone). 7 were blocked until a value is defined. The other 34 evaluate false on these
answers (a Dhaiya, a next Sade Sati inside two years, a negative animus face) or need a value the
in-app battery does not produce (below). Since 2026-12-12 the SOI-R norm reading is defined
(below, SOI-R norms), so 3 remain blocked. On the end-to-end all-top profile the sex answers are
"unknown", so SOIR-NORM-POSITION reads the pooled row; with an identity recorded it reads that sex's
row (`server/tests/test_insights_review.py`).

**Still blocked (3).**

| Rule(s) | Missing value | Why it is missing |
|---|---|---|
| PAS-INDIRECT | `pas.indirect.*` | No scorer emits it: PAS indirect assessment by reading speeches has no scoring. |
| JOURNAL-CONTENT | `journal.content.*` | No scorer emits it: nothing reads the content of the subject's writing. |
| INTAKE-CONTENT | `intake.content.*` | No scorer emits it: the Hod analyser that would write it is not built. |

**Thresholds set in this review (all `proposed`).** Each became definable when the scorer fixed
its range; `rules/thresholds.json` holds the basis of each.

| Threshold | Value | Reading | Rules it turned on |
|---|---|---|---|
| `aa_stage_flat` | 0.3 | each figure's highest stage share at most 0.3 (an even spread is 0.25) | AA-STAGE-FLAT |
| `aa_polarity_gap_large` | 0.3333 | two points on the 7-point TMF scale | AA-POLARITY-GAP-LARGE |
| `aa_polarity_gap_small` | 0.1667 | one TMF point, the width of the neutral band | AA-POLARITY-GAP-SMALL |
| `aa_type_low` | 0.25 | mean item answer of 2 or less on 1-5 | AA-TYPE-CARRIER-LOW |
| `bl_coordinate_high` | 0.5 | middle of the coordinate's 0-1 range | BL-COORDINATE-HIGH |
| `bl_criterion_high` | 0.75 | half way from met (0.5, the `dsm.count` line) to the maximum | BL-DSM-1-HIGH … BL-DSM-9-HIGH |
| `bl_criterion_low` | 0.25 | half way from absent to met | BL-DSM-3-LOW |
| `bl_bollas_high` | 0.75 | mean answer 4 ("agree") or more on 1-5 | the eight BL-BOLLAS-* rules |
| `bl_feature_high` | 0.6667 | PAI-BOR "mainly true" (2 of 0-3) or more | BL-FEATURE-1, -4, -5, -23 |
| `bl_state_high` | 0.5 | middle of each screener's 0-1 range | BL-STATE-DEPRESSIVE |
| `bl_axis_high` | 0.5 | ITQ item level counted as endorsed (2 of 0-4); AMPD domain means half way | BL-AMPD-ANTAGONISM, BL-CPTSD-ALL |
| `qcae_pt_instability` | 3 | Perspective Taking moved by 3 points between takes (a tenth of 10-40, as `change_min_frac`) | QCAE-CONTAGION-UNSTABLE-PT |
| `confidence_low` | 0.5 | an observation's recorded confidence below 0.5 | NEXT-CONFIDENCE-LOW |

**SOI-R norms (2026-12-12).** The author's published norm tables are in `modules/soir/norms.json`,
transcribed as published (`docs/research/soir-norms/source.md`). They give the mean (M) and SD of
each facet and of the global score per sex and age group, as item averages, for the 9-point and
the 5-point form; no percentiles. The reading is a position with no cut-off (docs/VISION.md eleventh
statement; `docs/audit/instrument-council/resolution.md` A). One rule, SOIR-NORM-POSITION, always
fires and names in words the facet furthest from its group's mean (by `abs(soir_norm_z)`) and on
which side; strength `clamp(soir_norm_gap(), 0, 1) * 0.8 + 0.2`. Neither the score nor the norm is
shown (`TODO.md` §2). There is no second Desire-minus-Behavior gap from the norms
(`soir.desire_behavior_gap` reads that).

| Part | Reading |
|---|---|
| Row | `subject.gender_identity` (man → male, woman → female), else `subject.sex_at_birth` if male or female, else both sexes pooled exactly from N, M and SD (`docs/modules/soi-r.md`, Norms); only `subject.*` is read, the one store of both answers |
| Age | whole years on the SOI-R take's `observed_at` (the as-of date if absent), from `subject.birth.date`; outside a table, the nearest group |
| Table | the age table of each file (9-point: the whole sample; 5-point: heterosexual participants) |
| Age bounds | '>40' (9-point) read as 41-50, the sample's age range; '>45' (5-point) with no upper end, as the file gives none |

Where it is computed: once, at the SOI-R take (`soir.observe` calls `soir.norms.reading` with the
`subject.*` values the pipeline passes), stored on the take as the keys `soir.norm.sex`,
`soir.norm.group`, `soir.norm.age_outside_table`, `soir.norm.z.<scale>` and `soir.norm.mean.<scale>`
(since 2026-12-12, docs/VISION.md, fifteenth statement; before, `extra.norm`, which the gather reads
forward for a take stored earlier). The `soir_norm_*` functions read those keys
(`soir.observe.norm_block`); the engine does not recompute the row, the age or z
(`docs/audit/data-chain/review.md` 6). An answer to "About you" given or changed after the take reaches
the norm at the next take.

What the rule does when the data does not fit:

- **No birth date in the profile**: skipped, missing `subject.birth.date`.
- **A birth date, but the take was scored before it was given**: skipped, missing `soir.norm.z.*`
  (unlocked by the next SOI-R take).
- **The take refused a norm** (a birth date after the take): blocked at run time with the take's
  reason (`soir.norm.refused`).
- **Sum aggregation**: the score is divided by its item count first (`norms.to_item_mean`).
  **No `aggregation` or `form`**: blocked at run time, as the other SOI-R rules.

**Key-name mismatches.** None: every key a rule requires is the name a scorer writes. One
pipeline fault hid a value: when a session held both the PAS Wechsler form and the PASQ, the PASQ
take was stored last and became current, so `pas.digit_symbol` never reached the profile and the
nine Digit Symbol rules were skipped. The Wechsler take is now stored last
(`server/examrunner/pipeline.py`, `score_pas`).

**Values the in-app battery does not produce.** The rules are defined and run when these values
arrive from outside the exam runner (scorer input files, CLI ingest); through the runner alone
they are skipped.

| Missing value | Why | Rules |
|---|---|---|
| `anima_animus.polarity.observer`, `.gap` | The observer polarity form is not offered: it needs a way to invite an observer (docs/modules/server.md, open point 1). | AA-POLARITY-DIRECTION, AA-POLARITY-GAP-LARGE, AA-POLARITY-GAP-SMALL, X-POLARITY-GAP-DIVERGENCES |
| `borderline.ampd.*` | LPFS-BF 2.0 and PID-5-BF are scorer inputs, not runner exams. Since 2026-12-12 `empathy` and `intimacy` are no longer filled from the QCAE signature (VISION statement 17), so in-app no AMPD key comes. | BL-AMPD-ANTAGONISM |
| `borderline.cptsd.*`, `borderline.states.ptsd`, `.cptsd` | ITQ is a scorer input, not a runner exam. | BL-CPTSD-ALL |
| `borderline.states.anxiety`, `.depressive`, `.dissociative`, `.narcissistic` | GAD-7, PHQ-9, DES-B and B-PNI are scorer inputs, not runner exams. | BL-STATE-DEPRESSIVE |
| `journal.*`, `intake.*` | `journal.entries_count`, `journal.words` and `journal.span_days` are written by the app's journal. The other keys are written by `python3 -m intake` and the profile store's CLI ingest; the server has no upload for chat intake. | JOURNAL-VOLUME, JOURNAL-RHYTHM, JOURNAL-SPARSE, JOURNAL-SHORT-SPAN, INTAKE-VOLUME, INTAKE-SAMPLE, WRITING-BOTH, X-JOURNAL-BEFORE-SADE-SATI |
| `qcae.perspective_taking_stability` | Scored by the QCAE scorer from the `ptarousal` block of `borderline_pas`, and a key of the take since 2026-12-12 (VISION statement 15). Produced whenever the six PT-arousal items are answered. | QCAE-PT-UNDER-AROUSAL |

**Self-harm flag.** `borderline.flags.self_harm_positive` is raised in the analysis by
BL-SELF-HARM-MARKED (group `now`), in words, with no support card, as the owner decided ("i dont
want a support card. i am not here to infantilize people. after they mark it, it can be raised in
the analysis phase."). The key is in `docs/modules/borderline.md` Profile dimensions and in the
schema (`borderline.flags.*`).

### 11.5 The Babylonian sky

`rules/babylonian.json` reads the `babylonian.*` keys of docs/modules/babylonian.md. The reading is
computed on every birth and complements Jyotish (implementation_plan.md D7).

- **Beside Jyotish.** Both namespaces are gathered, so the `BAB-*` rules fire beside the `JY-*`
  rules. Ranking uses key fidelity (section 7), so on a full profile the Jyotish cards (confidence
  1.0) rank above the Babylonian ones (0.55). NEXT-BABYLONIAN-TO-JYOTISH fires only while there is
  no Jyotish reading (`not has(jyotish.lagna)`) and says that Jyotish will stand beside this reading.
  A profile with Jyotish and no Babylonian reading lists the Babylonian sky as what unlocks its rules,
  like any other missing reading.
- **Words.** The bodies are named by their gods with the planet ("Sîn (the Moon)"), signs by
  translation, MUL.APIN writing and western name on first mention ("the Great One (GU.LA,
  Aquarius)"), from `bab_god`, `bab_body`, `bab_sign`, `bab_sign_short`, `bab_month`, `bab_land`,
  `bab_eclipse_type` and `bab_eae` in `rules/tables.json`.
- **Omens.** `bab_omen` holds every omen of `modules/babylonian/data/omens.json` as protasis and
  apodosis, verbatim ("…", "(?)" and "[…]" kept); the three numerals of the TCL 6 14 sign lines
  (forty, thirty, forty) are written as words (section 10.1). `tests/test_babylonian.py` compares
  the table with the data file. One rule per family: MLC 2190 (each place line introduced by the
  body's place, as the tablet does), TCL 6 14 "has come forth", TCL 6 14 sign places, LBAT 1593
  regions; the status follows the omen records (the sign lines are `proposed`). An omen id the
  table does not hold is ignored (the visualizer samples carry placeholder ids).
- **Eclipse.** The birth-month eclipse, its land by the Enūma Anu Enlil month scheme and Jupiter's
  presence, with the Jupiter-in-eclipse omen when Jupiter was present: the Chaldean practice behind
  the warning to Alexander. The omen is given as Akkullanu quotes "the Series" in SAA 10 90 (ORACC),
  "If during the eclipse, Jupiter stands there: well-being for the king, a famous noble will die in
  his stead". `proposed`: months I, VII, VIII, IX and XII of the month scheme were not found stated in
  SAA 8 / SAA 10 and are from search extracts (docs/research/babylonian-sky/alexander.md 4).
- **Birth data, not exam items.** The Babylonian observation's `items_answered` and `confidence`
  count the birth data given (D3), so NEXT-INCOMPLETE and NEXT-CONFIDENCE-LOW leave it out
  (`Context.BIRTH_READINGS`); NEXT-BABYLONIAN-TO-JYOTISH names what is missing.
- **Calanus** is not in the reading (implementation_plan.md D5).

## 12. Tuning

| Name | File:line | Current value | Effect |
|---|---|---|---|
| DEFAULT_CONFIDENCE | modules/insights/engine.py:20 | 0.7 | `conf()` when an observation records no confidence; the fidelity of a rule none of whose keys Da'at measures. Key fidelity itself is Da'at's (`maps/clarity.json` tables). |
| STATUS_WEIGHT | modules/insights/engine.py:21 | sourced 1.0, proposed 0.85 | How much a proposed reading ranks below a sourced one of equal strength. |
| MOON_DEG_PER_MIN | modules/insights/engine.py:27 | 13.176 / 1440 | Lunar motion used for the birth-time shift. |
| unlock list length | modules/insights/engine.py:1117 | 6 | Exams listed under "What more exams would add" in Markdown. |
| window_soon_days | modules/insights/rules/thresholds.json:192 | 30 | A sub-period "ends soon" (JY-AD-ENDS-SOON, JY-PD-ENDS-SOON, X-RETAKE-AFTER-PERIOD-CHANGE). |
| md_end_soon_days | modules/insights/rules/thresholds.json:246 | 730 | A mahadasha is "in its last two years" (JY-MD-ENDS). |
| next_sade_sati_soon_days | modules/insights/rules/thresholds.json:198 | 730 | Next Sade Sati announced (JY-SS-NEXT). |
| retake_days_default | modules/insights/rules/thresholds.json:204 | 180 | A single reading this old is due for a retake (NEXT-RETAKE). |
| raadsr_retest_days | modules/insights/rules/thresholds.json:68 | 365 | RAADS-R retest due (RAADSR-RETEST-DUE). |
| change_min_frac | modules/insights/rules/thresholds.json:210 | 0.1 | Change between takes, as a share of the range, that counts as a move (QCAE-CHANGE-*, BL-COORDINATE-CHANGED). |
| journal_words_full | modules/insights/rules/thresholds.json:216 | 50000 | Journal words counted as a full corpus (JOURNAL-VOLUME strength and text). |
| journal_span_short | modules/insights/rules/thresholds.json:222 | 180 | Journal span below which JOURNAL-SHORT-SPAN fires. |
| journal_weekly | modules/insights/rules/thresholds.json:228 | 1/7 | Entries per day separating JOURNAL-RHYTHM from JOURNAL-SPARSE. |
| intake_messages_full | modules/insights/rules/thresholds.json:234 | 20000 | Messages counted as a full chat record (INTAKE-VOLUME strength). |
| birth_shift_days_notable | modules/insights/rules/thresholds.json:240 | 7 | Birth-time shift of the mahadasha boundaries that triggers JY-BIRTH-TIME. |
| qcae_item_high | modules/insights/rules/thresholds.json:74 | 3.0 | QCAE mean item counted as high ("slightly agree"). |
| qcae_item_low | modules/insights/rules/thresholds.json:80 | 2.0 | QCAE mean item counted as low ("slightly disagree"). |
| proposed thresholds | modules/insights/rules/thresholds.json, `kind: proposed` | section 11.4 | The Anima / Animus, Borderline, QCAE instability and confidence cuts set in the 2026-12-10 review. |
| rule strengths | modules/insights/rules/*.json, `strength` | per rule | Order of insights inside a group. |

Documented values (RAADS-R cuts and means, the DSM five-or-more rule) are in the same file with
`kind: documented`; they follow their module documents, not tuning.

## 13. Tests

```
cd modules && python3 -m unittest discover -s insights/tests -t .
```

| File | Covers |
|---|---|
| `test_expr.py` | Precedence, `in`, parse errors, unknown functions, key and threshold discovery; missing keys, null thresholds, short-circuiting, item means and fractions, PAS, SOI-R and family functions. |
| `test_engine.py` | Skipping with the unlocking exam, the unlock map and NEXT-EXAM, until-defined and runtime blocks; rank = strength × fidelity × status, fidelity equal to the scene's `clarity.<module>` and lowered by an unexplained divergence, `--top`; template slots and number formatting, no open slots in any fired text; timing windows from period lists and fallbacks, `--asof` re-reading the dasha and Saturn status, window rules by date, birth-time shift; cross-module rules on the fixture; the intake observation; observation shape, lexicon symbols, CLI JSON / Markdown / observation file; gathered snapshot: routes beside `inputs` and in the observation, `jyotish.extra.*` read from values, measure and provenance, the route check, `--gathered`, an earlier `--asof` refused. |
| `test_disclosure.py` | Section 10.1: the rule files pass; score slots, literal numbers and undeclared thresholds are refused; rendered text on the fixtures and samples carries no score; machine fields keep the numbers; timing titles match the time left; exact spans and dates. |
| `test_babylonian.py` | Section 11.5: the rules fire on the Babylonian samples and fixtures; the sky in the horoscopes' order with the Moon's two signs; the Babylonian date; the eclipse's land, with and without Jupiter (the omen as quoted in SAA 10 90); the invisible planets; the omen table verbatim against `modules/babylonian/data/omens.json`; placeholder omen ids ignored; the rules fire beside the Jyotish rules, which outrank them on a full profile, and the next step is left out once a Jyotish chart exists; no Calanus; no digit but dates. |
| `test_soir_norms.py` | Section 11.4, SOI-R norms: no threshold and one rule, SOIR-NORM-POSITION, firing at the mean too; the furthest facet and its side in words, no digits; strength follows the distance; sums divided by the item count; the row from the identity, the sex at birth, both sexes pooled, never from the Anima / Animus inputs; age at the take; the nearest age group outside a table; skipped without a birth date; blocked without `aggregation` and `form`; the take is the source: the gather carries the stored `extra.norm`, and an identity or birth date saved after the take does not change the insight. |
| `test_rules.py` | `check` clean; at least 60 rules, unique ids; every `requires` key in a module document's key list; every symbol id in the lexicon; parseable conditions with a basis; keys read are declared; undefined thresholds name their module; cross-module share; all groups used. |

Fixtures: `tests/fixtures/profile_cross.json` (every exam module, Jyotish period lists and Saturn
transit segments, one earlier take of QCAE and of the Borderline coordinate) and
`tests/fixtures/intake_observation.json` (the `intake.*` observation of a sampled two-actor chat
export, added to a snapshot as its `intake` vessel), and `tests/fixtures/babylonian_{date,place,eclipse}.json`
(Babylonian engine output from the real driver, ingested and exported by the profile store:
1990-01-01 by date only and with a place, 1990-02-10 by date only, a lunar eclipse with Jupiter
present). The visualizer samples `modules/visualizer/samples/sample_full.json`,
`sample_jyotish_only.json`, `sample_babylonian_only.json` and `sample_babylonian_place.json` are also
run.
