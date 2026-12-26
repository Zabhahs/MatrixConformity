# QCAE scorer (modules/qcae)

> **2026-12-12, readings as keys** (docs/VISION.md, fifteenth, sixteenth and nineteenth statements).
> `qcae.perspective_taking_stability` is written to `values` (no longer `extra.proposed`), and
> `qcae.contagion_vs_perspective` (`modules/qcae/signals.py`, 0–1, read by Borderline's coordinate) is
> a key of the take. `extra.proposed.ptarousal` keeps only how the stability was made (status, basis,
> items answered). The PT spread across takes is no longer stored (a value made from the module's own
> earlier values that nothing reads; `scoring.pt_spread` still computes it). `extra.responses` and
> `extra.ptarousal_responses` stay: they are the answers, which the profile store files as response
> rows (the standalone CLI path has no other store for them). The exam runner leaves
> `extra.ptarousal_responses` out of a take that carried the six answers over from an earlier observation
> (X21, 2026-12-20): `carried_over` names where they are. Where this page says the stability sits
> under `extra.proposed`, read `values`.

Code: `modules/qcae/` (Python 3 standard library). Tests: `modules/qcae/tests/`.
Scoring follows [`qcae.md`](qcae.md), which is the source of record. This page describes the
code. Where the code had to assume something, the assumption is marked **proposed**.

## 1. Use

Run from `modules/`:

```
python3 -m qcae score RESPONSES.json                  # print the modules.qcae entry
python3 -m qcae score RESPONSES.json --snapshot       # wrap it in a profile snapshot
python3 -m qcae score NEW.json --previous OLD.json    # a retake: OLD becomes history
python3 -m qcae score RESPONSES.json --at 2026-12-01T10:00:00Z --source transcribed --out OUT.json
python3 -m unittest discover -s qcae/tests -t . -v    # tests (also a CI step)
```

Exit code 2 and a message on stderr for an invalid file (an answer outside 1-4, an item number
outside 1-31 or 1-6, no `qcae` object).

## 2. Input

The responses format of `modules/consistency` (`check.load_responses`), so the consistency
module's `--filled` output can be scored directly:

```json
{
  "qcae":      {"_at": "2026-12-01T10:00:00Z", "1": 4, "2": {"answer": 3}, "3": 3, "...": "..."},
  "ptarousal": {"1": 3, "2": 2, "3": 3, "4": 4, "5": 2, "6": 3}
}
```

- Item numbers are **EMERGE's** (items grouped by subscale, 1-31), as in `qcae.md`. They are not
  the published form's order.
- An answer is 1-4 (Strongly disagree … Strongly agree), or an object with `answer`. `null` is
  unanswered. Keys starting with `_` are ignored, except `qcae._at` and `qcae._meta`.
- `qcae._meta` may carry `observed_at`, `source`, `confidence`, `retake_count` and
  `observation_id`. Each overrides the default described below.
- `ptarousal` is optional.

Example: `modules/qcae/tests/fixtures/responses_example.json`.

## 3. Scoring

As in `qcae.md`, Scoring:

| Key | Items (EMERGE) | Range |
|---|---|---|
| `qcae.perspective_taking` | 1-10 | 10-40 |
| `qcae.online_simulation` | 11-19, 17 reversed | 9-36 |
| `qcae.cognitive` | Perspective Taking + Online Simulation | 19-76 |
| `qcae.emotion_contagion` | 20-23 | 4-16 |
| `qcae.peripheral_responsivity` | 24-27, 24, 25 and 27 reversed | 4-16 |
| `qcae.proximal_responsivity` | 28-31 | 4-16 |
| `qcae.affective` | the three affective subscales | 12-48 |
| `qcae.total` | Cognitive + Affective | 31-124 |
| `qcae.split` | see below | −1 to 1 |

Reversal: 1 ↔ 4, 2 ↔ 3 (`5 − x`).

**`qcae.split`** = (cognitive − 19) / 57 − (affective − 12) / 36: each score as a fraction of
its own range, cognitive minus affective, rounded to 4 decimals. Positive means cognitive ahead.
**Proposed:** the sign direction (open in `TODO.md`; this is the reading of
`profile.schema.json`, `maps/forms.json` and the insights rules) and the rounding (as in
`modules/visualizer/samples/sample_full.json`, whose split values this formula reproduces).

**Missing answers (proposed).** `qcae.md` does not say how to handle missing answers. The scorer
does not prorate. A subscale is scored only when all its items are answered. A scale is scored
only when all its subscales are, and total and split only when both scales are. Keys that
cannot be scored are left out of `values`, and the missing items are listed in
`extra.missing_items`.

## 4. Output

A `modules.qcae` entry in the format of `modules/visualizer/schema/profile.schema.json`
(`--snapshot` wraps it in `schema_version` / `snapshot_id` / `as_of` / `modules`):

- `observation`: `instrument` "QCAE", `observed_at` (the `--at` option, `_meta.observed_at`,
  `qcae._at`, else now), `confidence`, `retake_count`, `rater` "self", `source` (default
  `in_app`), `items_answered`, `items_total` 31.
  - `confidence` defaults to 0.80 × the source factor (in-app 1.0, transcribed 0.95), from
    `docs/visualizer/clarity-and-scene.md` §2.5.
  - `retake_count` is the number of earlier takes in the history.
- `values`: exactly the nine keys above. These are the `qcae.*` keys that the schema allows and
  that `modules/insights/rules` and `modules/visualizer/maps` read. A test checks both lists
  against the code.
- `history`: with `--previous`, the previous entry's history plus the previous entry itself,
  oldest first (retakes append).
- `extra`: raw `responses`, `missing_items`, `reversed_items`, the item order, the split
  definition, `ptarousal_responses`, and `proposed` (section 5).

The other `qcae.*` names in the consumer files are not module values:

- `qcae.contagion_vs_perspective` is a Borderline feed. The Borderline module computes it from
  `qcae.emotion_contagion` and `qcae.perspective_taking` (`borderline.md`, feed table).
- `qcae.coverage`, `.retakes`, `.consistency` and `.confidence` are arguments to clarity
  components.

`docs/audit/decisions-council/rulings.json` did not exist when this was written. Key names
follow `qcae.md` and the schema.

## 5. Proposed supplement and readings

Both appear under `extra.proposed` and not under `values`. The schema's `qcae` `values` object
admits only the nine keys above. To make them profile values, the key would need to be accepted
and added to the schema.

**`ptarousal`** (Perspective Taking Under Arousal, 6 items, draft). Source:
`modules/instruments/borderline_pas.json` block `ptarousal` and
`docs/instruments/borderline-and-pas.md` §5.1. Items keyed `−` (2 and 5) are reversed (`5 − x`).
Instability = (mean of the six − 1) / 3. `qcae.perspective_taking_stability` (proposed key)
= 1 − instability. Both are reported, rounded to 4 decimals, and only when all six items are
answered. A test checks the keying against the instrument file.

**`qcae.perspective_taking_spread`** (proposed name and definition). The instrument document
asks for the item-free reading "the spread of `qcae.perspective_taking` across retakes" beside
the stability score. The scorer reports it as (max − min) of Perspective Taking across all takes
in the history plus this one, divided by 30 (the range width), 0-1. It needs at least two
takes.
