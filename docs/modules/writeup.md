# Write-up engine (modules/writeup)

> **2026-12-12**: the write-up reads the same gather, in which every reading is a key and nothing is
> named `extra` (docs/VISION.md, fifteenth statement). Borderline's gate follows its own answered items
> (seventeenth statement); the self-harm flag is still raised through a closed gate.

The write-up is the profile in words, at Malkhut. It reads the profile only through the Yesod
gather, fills one set of templates per module plus a synthesis, adds the insights engine's own
text, and renders Markdown and HTML. Status: proposed.

```sh
cd modules
python3 -m writeup check                                        # template rules (below)
python3 -m writeup run --profile visualizer/samples/sample_full.json --format md|html|json [--basis] [--asof D]
python3 -m writeup run --gathered gathered.json                 # python3 -m descent gather output
python3 -m unittest discover -s writeup/tests -t . -v
```

```python
import writeup
doc = writeup.build(snapshot)            # or writeup.build(gathered=g, insights_result=r)
writeup.markdown(doc); writeup.html_document(doc); writeup.html_fragment(doc)
```

## 1. Where it reads

`writeup/source.py` `gather(snapshot, as_of)` is the only read path
(`docs/audit/architecture-council/resolution.md` §2). It calls `visualizer.resolver.resolve.gather()`,
which runs the symbol binding and Da'at once and passes their `symbol.active` and `clarity.*` to
`descent.descend()`, so the write-up reads the fidelity, gates and letters the scene reads
(`docs/audit/data-chain/review.md` 10); `source.py` stays the one place to change if that entry
point changes. The gathered view goes into the insights engine's `Snapshot.from_gather()` and
evaluation `Context`, so templates and insight rules see the same values, measures and timing
windows.

## 2. Templates

`templates/<file>.json`, one per section: `{section, title, order, paragraphs: [...]}`. A
paragraph is an insights rule cut down to what a paragraph needs:

| Field | Meaning |
|---|---|
| `id` | unique across all files |
| `kind` | `p` (paragraph) or `li` (list item) |
| `requires` | keys (or `family.*`) that must be present; otherwise the paragraph is skipped |
| `when` | condition in the insights expression language (`modules/insights/expr.py`); numbers are free here |
| `says` | the text. Slots: `{=expr}`, `{timing.start|end|left|next|…}`, bare categorical keys |
| `timing` | `{window}`: a Jyotish window (`mahadasha`, `antardasha`, `pratyantardasha`, `sade_sati_phase`, `dhaiya`) |
| `threshold_disclosure` | `[{threshold, why}]`: the thresholds the text may name |
| `status`, `basis` | `sourced`, `proposed` or `owner`; the document behind it |

`templates/tables.json` holds the write-up's word tables (bands, PAS level words, sign and
nakshatra names, stage names, Bollas names, counts, and what a Babylonian reading was given and
lacks: `bab_level_given`, `bab_level_missing`, `bab_day_place`). They are merged over the insights tables
(`modules/insights/rules/tables.json`), which are reused for the PAS, Jyotish, stage, figure,
type and Borderline texts, and the Babylonian names and omen lines (`bab_*`; docs/modules/insights.md
11.5). The Babylonian section says what the insights rules say, in prose: the date, the seven
bodies by god and sign, the planets not seen, the birth-month eclipse, the omen lines as list items
(verbatim), and, while there is no Jyotish reading, what adds it (it will stand beside this one).
A Babylonian date ("3 Ṭebētu, year 2300 of the Seleucid Era", or the window's days without a time,
"2, 3 or 4 Ṭebētu") counts as an exact date.

| Order | Section | File |
|---|---|---|
| 1 | The whole profile (synthesis) | `synthesis.json` |
| 2 | Timing: dasha and Sade Sati | `timing.json` |
| 3 | The Babylonian sky of your birth (beside Timing when both readings exist: they complement each other, implementation_plan.md D7) | `babylonian.json` |
| 4 | PAS | `pas.json` |
| 5 | Empathy (QCAE) | `qcae.json` |
| 6 | RAADS-R | `raadsr.json` |
| 7 | Sociosexual orientation (SOI-R) | `soir.json` |
| 8 | Anima / Animus | `anima_animus.json` |
| 9 | Borderline composite | `borderline.json` |
| 10 | Where your answers disagreed | `consistency.json` |
| 11 | Your writing | `writing.json` |
| 12 | What the insights point to | built in `engine.py`: the top six fired insights, the engine's own title, text and timing |
| 13 | Changes since the last take | `changes.json` (needs an earlier take; words only: rose, fell, held) |
| | Vocabulary | the lexicon names and first sentences of `symbol.active` |

The tone follows the UI prototype's write-up section (`ui/prototype/js/app.js`, `renders.writeup`):
second person, plain, a reading rather than a verdict.

## 3. Words, not numbers

Same rule as the insights engine: no score in any text. Exact dates, periods and dasha lengths
may appear; a threshold may be named only through `threshold_disclosure` with a reason.
`python3 -m writeup check` runs `insights.keys.disclosure_problems` unchanged on every paragraph
and on the write-up tables, plus: every expression parses, every function and threshold exists,
every `lookup()` table exists, and every required key has a route to Yesod
(`insights.keys.route_problems`). CI runs it. The tests also render `sample_full.json` and
assert that no digit is left in the template text once exact dates and spans are removed.

Values become words through `lookup()` into word tables (for a fraction of a range:
`lookup('band5', round(clamp(frac(k), 0, 1) * 4))` → very low, low, in the middle, high, very
high), through `if(...)` with word branches, and through the insights word functions.

## 4. Self-harm answers

Owner decision of 2026-12-10 (`docs/audit/decisions-council/rulings.json` `safety`): no card
during the exam; a positive answer is raised in the analysis. When
`borderline.flags.self_harm_positive` is true, the synthesis says so and the Borderline section
names it as the fifth DSM-5-TR criterion, weighed with the other eight, in the same register as
every other finding.

## 5. Output

`build()` returns `{writeup, version, as_of, snapshot_id, subject_id, sections: [{id, title,
order, blocks: [{kind, text, id, status, basis}]}], vocabulary, skipped, notes}`. `skipped` lists
each paragraph left out and the key or value it lacked. `--basis` (Markdown, HTML) shows each
block's id, status and basis.

## 6. Assumed here (proposed)

- The section order, the band cut (five equal bands of a key's range) and the threshold of
  "close together" for `qcae.split` (0.15).
- The animus stage short names ("the man of physical power", "of action", "of the word", "of
  meaning") and the routing-step wording.
- Six insights in the write-up.
- The self-harm wording.

## 7. Found while building

- `insights` `agree()` and `raads()` take key names but are not in `Context.RAW`, so they receive
  values and fail (`item count of 30 is not documented`). On `sample_full.json`, `QCAE-PT-HIGH` and `QCAE-PROX-HIGH`
  are blocked at run time for this reason. The write-up uses `item_mean()` and explicit thresholds instead. Fixed:
  both are now in `RAW` in `modules/insights/engine.py`.
