# SOI-R scorer

> **2026-12-12, readings as keys** (docs/VISION.md, fifteenth to nineteenth statements). The norm
> position was stored as the take's `soir.norm.*` keys until T8 (2026-12-19: a new take stores none and the position is worked out when it is opened; an older take keeps them) (`sex`, `group`, `age_outside_table`,
> `z.<scale>`, `mean.<scale>`, and `refused` when none could be read), not as `extra.norm` /
> `extra.norm_refused`; where the row was found (table, page, file, form, the age, the key that chose
> the sex) and the group's SDs are `extra.norm_source`. The 0–1 gap readings (`extra.desire_behavior_gap`)
> are no longer computed (`scoring.gap_readings` removed): SOI-R is not a Borderline feed. `extra` keeps
> `item_codes` (the answers; the profile store files them as response rows), `missing_items`, `ranges`
> and `norm_source`. A take stored before this is read forward by the gather (`modules/descent/legacy.py`).
> Where this page says `extra.norm`, read the keys.
>
> **2026-12-19, Build plan group 3 (T8).** The keys are now worked out when the vessel is opened and a new take of the
> exam runner stores none of them: it keeps its answers, `extra.norm_source` and `about_you_from`, the observation each
> About you answer was given in. The scorer still makes every key (`observe.build`); the runner leaves out what the
> opening makes. See docs/modules/soi-r.md.

Code: `modules/soir/`. Scoring rules: `docs/modules/soi-r.md`. Output format:
`modules/visualizer/schema/profile.schema.json` (`modules.soir`).

## Running

From `modules/`:

```
python3 -m soir score FILE                    # print the modules.soir block
python3 -m soir score FILE --snapshot         # wrap it in a profile snapshot
python3 -m soir score FILE --aggregation sum --form 5-point
python3 -m soir score - < FILE                # read stdin
python3 -m soir config                        # aggregation and form in force, and their basis
python3 -m unittest discover -s soir/tests -t . -v
```

Errors go to stderr with exit code 2.

## Input

```json
{
  "observation_id": "obs-soir-1",
  "observed_at": "2026-11-22T19:00:00Z",
  "source": "in_app",
  "retake_count": 0,
  "form": "9-point",
  "aggregation": "average",
  "behavior_format": "coded",
  "responses": {"1": "2", "2": 1, "3": 3, "4": 6, "5": 5, "6": 4, "7": 6, "8": 4, "9": 5}
}
```

Only `responses` is required. Items are keyed `"1"` to `"9"` (or `"soir.1"` ...); `null` marks an
unanswered item.

- Items 4 to 9: the integer code, 1 to 9 (9-point) or 1 to 5 (5-point).
- Items 1 to 3: the integer code, or the response label (`"0"`, `"5-6"`, `"20 or more"`; on the
  5-point form `"2-3"`, `"4-7"`, `"8 or more"`). With `"behavior_format": "count"`, integers are
  open-format partner counts and are recoded to the rating scale.
- `form` is the version the subject answered. `aggregation` may be set per input.
- `source` is one of the schema's sources; it sets the confidence (below).

## Scoring

Per `docs/modules/soi-r.md`: items 1 to 3 recoded to the rating scale, item 6 reversed
(`top + 1 - code`), then each facet aggregated over its items.

| Key | Items | Range, average | Range, sum |
|---|---|---|---|
| `soir.behavior` | 1-3 | 1..top | 3..3·top |
| `soir.attitude` | 4-6 | 1..top | 3..3·top |
| `soir.desire` | 7-9 | 1..top | 3..3·top |
| `soir.global` | 1-9 | 1..top | 9..9·top |
| `soir.desire_behavior_gap` | `soir.behavior − soir.desire` | −(top−1)..top−1 | −3(top−1)..3(top−1) |

`top` is 9 or 5. A facet is scored only when all its items are answered; `soir.global` needs all
nine, the gap needs Behavior and Desire. Averages are rounded to 4 decimals.

The sign of the gap follows `docs/modules/borderline.md` section 7: positive is behaviour above
desire, negative is desire above behaviour.

## Configuration: aggregation and form

Each of the two settings is taken from the first of:

1. **explicit**: `--aggregation` / `--form`, or the input's `aggregation` / `form`. A flag that
   contradicts the input is an error.
2. **council**: `docs/audit/decisions-council/rulings.json`, read at scoring time when it exists
   (`--rulings PATH` points elsewhere). A SOI-R ruling is any object that names SOI-R (in its key,
   or in an `id`, `topic`, `question`, `subject`, `module`, `key`, `title` or `name` field) and
   either has `aggregation` / `form` fields or says so in a `ruling`, `decision`, `verdict`,
   `resolution`, `outcome` or `value` text ("sum", "average"/"mean"; "9-point", "5-point").
3. **proposed**: average, 9-point. This is Penke & Asendorpf's (2008) published scoring. Status
   `proposed` until the council rules.

## Output

The `modules.soir` block:

- `observation`: `instrument` "SOI-R", `instrument_version`, `observed_at` (the input's or now),
  `confidence`, `retake_count`, `rater` "self", `source`, `items_answered`, `items_total` 9, and
  **`aggregation`** and **`form`**, which `modules/insights` (`soir_frac`) and
  `modules/visualizer/maps/clarity.json` read to find each key's range. `scoring` records where
  each setting came from (`aggregation_basis`, `form_basis`: explicit / council / proposed), an
  overall `status`, and the council file used.
- `values`: the profile keys above that the schema admits under `modules.soir.values`.
- `extra`:
  - `item_codes` (keyed codes, item 6 already reversed), `missing_items`;
  - `ranges` of every key under the configuration in force;
  - `desire_behavior_gap`: `direction` (`behavior_above_desire`, `desire_above_behavior`,
    `equal`), `behavior_above_desire` and `sexual_avoidance`, each a 0..1 magnitude
    (the gap over its widest possible value, zero in the other direction). `sexual_avoidance` is
    the desire-above-behaviour reading of `docs/modules/borderline.md` section 7, which Borderline
    stores as `borderline.sexual_avoidance`. The 0..1 normalisation is **proposed**.
  - `held_values`: keys that consumers read but the schema does not yet admit under `values`.
    Today that is `soir.desire_behavior_gap` (read by `visualizer/maps/forms.json` and the
    Borderline feed of the same name). The scorer reads the schema when it runs, so the key
    moves to `values` as soon as the schema lists it.

The keys emitted are exactly the `soir.*` keys the insights rules and visualizer maps read
(`soir.behavior`, `soir.attitude`, `soir.desire`, `soir.global`, `soir.desire_behavior_gap`); a
test checks this against those files.

**Confidence**: 0.83 (global alpha, both forms) × source factor (in_app 1.0, transcribed 0.95,
otherwise 1.0), per `docs/visualizer/clarity-and-scene.md` section 2.5.

No cut-off or category ("restricted" / "unrestricted") is produced: the author recommends
analysing SOI-R dimensionally.

## Norms

`modules/soir/norms.json` holds the author's published norm tables (both forms, every table, as
published; `docs/research/soir-norms/source.md`), and `modules/soir/norms.py` reads a score
against them: `cell(form, sex, age, key)` gives the published row of the subject's age group,
`to_item_mean(value, aggregation, key)` puts a sum on the tables' item-average basis, and
`z(...)` is `(item average - M) / SD`. `observe.build` calls `reading(...)` when the caller passes
the profile values (`inp["profile_values"]`: `subject.*`, as the server's pipeline does) and stores
the result on the take as `extra.norm`, or the reason for none as `extra.norm_refused`. That is the
only place the norm position is computed: the gather carries it with the SOI-R `measure` and
`modules/insights` reads it from there (`docs/modules/insights.md` 11.4). The age is whole years by
the shared helper `consistency.check.age_on` (`norms.age_at`).

`soir/tests/test_norms.py` checks the transcription against what the source implies (eight rows
per group, means inside the item range, age groups that add up to their parent table, the
samples' sizes, Cohen's d against the means, Table 2 of the article) and the reading.
