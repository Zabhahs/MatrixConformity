# Architecture council: NLP / text-analysis engineer

Position on the two questions put to the council on 2026-12-10. The other positions are
[`data-systems-architect.md`](data-systems-architect.md) and
[`lurianic-scholar.md`](lurianic-scholar.md). The reconciled ruling is
[`resolution.md`](resolution.md). Everything here is **proposed**.

Inputs read: `docs/modules/intake.md` (§1, §3, §9), `docs/index/intake-output.md` (§7),
`docs/index/intake-journal.md` (§6), `modules/insights/profile.py` (`load_intake_manifest`),
`modules/insights/rules/writing.json`, `docs/modules/{borderline,raads-r,qcae,soi-r,anima-animus,pas}.md`,
`docs/visualizer/clarity-and-scene.md` §2, `docs/modules/consistency.md` §5.

---

## 1. The process end to end, as it stands

```
exports ─ingest─► normalized records ─► index.sqlite + per-speaker logs
          ─actors apply─► synthesize ─► sequence.jsonl (+ report.json)
          ─export-analysis─► chunk_NNN.txt + manifest.json   ◄── nothing reads these
          ─stats --journal─► 19 journal.* keys                ◄── nothing reads these either
```

What the chunks give an analyser: day-headed lines `HH:MM <letter>: text`, reactions as
` / [<reaction> by <letter>]`, entries as `[entry] <title>` plus paragraph lines, at most 235,000
characters per chunk (about 55-65k tokens of English), letters reassigned at random per chunk
and balanced across chunks. What they do not give: message ids per line, which actor is the
subject, reply targets, and the time zone (times are local wall time).

Gaps to close before analysis (changes in `modules/intake`, listed, not made):

| Gap | Fix |
|---|---|
| Evidence cannot point back to a message | write `chunk_NNN.lines.jsonl` beside each chunk: `{line, message_id, actor, kind}` |
| The subject is not named | `export-analysis --subject <actor>`; the manifest records it |
| Letters change per chunk | the analyser maps letters to actors per chunk from `manifest.chunks[].labels` before any aggregation |
| Replies and reactions are flattened | the analyser reads `sequence.jsonl` for reply targets and timestamps (latency, initiation); chunk text is for language |

## 2. What to extract

Four groups. Group A is counted, group B is measured over time, groups C and D are coded.

### A. Language markers (deterministic, lexicon and counts)

Per speaker, own text only (quoted `> ` lines excluded; entries and messages kept apart):

- volume: words, messages / entries, mean and median length, share of the conversation;
- function words: first person singular and plural, second person, third person (rates per
  1,000 words);
- absolutist words (*always, never, completely, nothing*), negations, certainty and tentative
  hedges;
- mental-state words about self and about others (*think, feel, want, believe* with their
  subject), the basis for perspective-taking evidence;
- questions, exclamations, lexical diversity (moving-average type-token ratio over 500-word
  windows), time orientation (past / present / future verb share);
- topic recurrence: the share of a speaker's text that returns to the same few topics across
  days (needed for "widening gyre" and for circumscribed interests).

### B. Affect (lexicon, then time series)

Valence, arousal and dominance per message from a VAD lexicon; anger, anxiety, sadness, joy
rates from an emotion lexicon. From these: daily means, variability, **instability** (mean
squared successive difference of daily valence, the standard index of affective instability),
spikes, and **affect synchrony** between the subject and each partner (lagged correlation of
daily valence).

### C. Relational patterns (chats only; from `sequence.jsonl` timing plus coding)

Per subject-partner pair: initiation share, reply latency each way and its asymmetry, message
length asymmetry, silences longer than 7 days and what follows them (retreat and return),
apologies, repair attempts, reassurance seeking, idealisation and devaluation of the partner
(sentiment toward partner mentions over time and its swings), abandonment language, fusion
language ("we" against "I" in conflict), distress disclosure followed by the partner's care
(merger through affliction), long one-sided runs (overwhelming the listener).

### D. Evidence for other modules' axes (coded with evidence lines)

| Target key | Evidence in text |
|---|---|
| `borderline.dsm.1` … `.9` | abandonment language (1); idealisation / devaluation swings (2); identity statements that contradict across time (3); impulsive acts reported (4); self-harm language (5); affective instability from B (6); emptiness language (7); anger expression (8); dissociative or paranoid language under stress (9) |
| `borderline.bollas.*` | the nine constructs of borderline.md §1, each with its textual signature (widening gyre: topic recurrence plus long runs; merger through affliction: distress-then-care sequences; retreat and return: silences followed by bursts) |
| `raadsr.language`, `.social_relatedness`, `.circumscribed_interests` | literal reading of figurative speech, topic recurrence, reciprocity of turns |
| `qcae.perspective_taking`, `.online_simulation`, `.emotion_contagion` | mental-state language about others; affect synchrony |
| `soir.behavior`, `.desire` | reported sexual activity and stated desire, as counts of mentions |
| `anima_animus.polarity.observer` | a partner's descriptions of the subject (masculine / feminine attributes); evidence, never the rating |
| `anima_animus.anima.face`, `.animus.face`, projection | the subject's descriptions of partners: idealised or devalued contrasexual figures |
| `pas.indirect.*` | Gittinger's "reading speeches" (pas.md): no scoring exists; extraction waits for one |

The analyser never writes a module's own key. It writes `intake.evidence.<target key>` and
`journal.evidence.<target key>`.

## 3. How: hybrid, in three stages

| Stage | Method | Why |
|---|---|---|
| 1. Count | stdlib Python: tokeniser, open word lists for function words, absolutist words, hedges; a VAD and an emotion lexicon loaded from data files; timing from `sequence.jsonl` | reproducible to the byte, cheap, testable in CI, gives every rate its denominator |
| 2. Code | an LLM over each chunk with a fixed codebook, returning JSON that cites line numbers | the constructs in group D are not word counts; a lexicon cannot see idealisation turning into devaluation |
| 3. Pool | stdlib Python: map letters to actors, merge chunk findings into subject-level evidence, compute confidence, write one observation | deterministic given the stage 2 output |

Lexicon-only cannot code group C/D constructs. LLM-only loses the denominators, costs more and
drifts between model versions. The hybrid lets stage 1 serve as a check on stage 2 (section 5).

### 3.1 Model and call shape

- **Model:** `claude-opus-5-5` (1M context, 128K output, $4 / $20 per million input / output
  tokens). A chunk at the current 235,000-character budget is far below the context window, so
  the chunk budget needs no change. A cheaper model (`claude-sonnet-5-5` at $2 / $10, or
  `claude-haiku-5-5`) is the owner's choice; measure it on the benchmark (section 6) before
  switching.
- **Message Batches**: the analysis is not interactive; batches cost half and return results
  keyed by `custom_id` (use `<export hash>:<chunk>`).
- **Structured outputs** (`output_config.format` with a JSON schema): the per-chunk result is
  validated by the API. Forced `tool_choice` is not accepted by this model; structured outputs
  replace it.
- **Effort** set explicitly (the model's default is `medium`); start at `medium` and raise it
  only where the benchmark shows a gain.
- **Prompt caching** on the system prompt and codebook, which are the same for every chunk.
- **Refusals**: check `stop_reason` for `refusal` before reading content; a refused chunk is
  recorded as not analysed (`items_answered` excludes it), never as "no evidence".
- **Dependency:** the official `anthropic` Python SDK, in the analyser only. The rest of the
  repository stays standard library; CI tests stage 2 with recorded responses.

Cost at the current budget: about 60k input and 4k output tokens per chunk, about $0.32 per
chunk at list price and $0.16 in a batch, before cache savings. A 2-million-character export is
about nine chunks.

### 3.2 Per-chunk result schema (stage 2)

```json
{
  "chunk": "chunk_003.txt",
  "codebook_version": "1",
  "findings": [
    {
      "target": "borderline.bollas.widening_gyre",
      "speaker": "B",
      "direction": 1,
      "intensity": "high",
      "lines": [14, 15, 22, 40],
      "quote_spans": [[14, 0, 80]],
      "note": "returns to the same grievance on three days; partner replies shorter each time"
    }
  ],
  "not_assessable": ["soir.desire"]
}
```

`direction` is −1 / 0 / +1 against the target's high pole; `intensity` is low / mid / high. The
model is asked for observed evidence only, with lines, never for a score of the person.

## 4. Keys

### 4.1 `intake.*` (conversations; one observation per analysis run)

| Key | Type | Notes |
|---|---|---|
| `intake.messages`, `.reactions`, `.chunks_total` | integer | from the manifest (today's `load_intake_manifest`, moved here) |
| `intake.actors` | list of actor ids | |
| `intake.subject` | actor id | new |
| `intake.coverage` | `full` / `sample` | |
| `intake.first_day`, `.last_day` | date | |
| `intake.span_days` | integer | |
| `intake.subject_share` | 0-1 | subject's share of messages |
| `intake.lang.<marker>` | number, per 1,000 words | group A, subject's own text: `i`, `we`, `you`, `absolutist`, `negation`, `certainty`, `tentative`, `mental_self`, `mental_other`, `question_share` (0-1), `mattr` (0-1), `mean_words` |
| `intake.affect.<measure>` | number | `valence_mean` (−1..1), `valence_sd`, `instability` (≥ 0), `arousal_mean` (0-1), `anger`, `anxiety`, `sadness`, `joy` (per 1,000 words) |
| `intake.rel.primary` | actor id | partner with the most exchanged messages |
| `intake.rel.<actor>.<measure>` | number | `initiation_share` (0-1), `reply_minutes_median`, `reply_ratio`, `length_ratio`, `silences` (count > 7 days), `synchrony` (−1..1), `swings` (count) |
| `intake.evidence.<target key>` | object | `{direction −1..1, strength 0-1, n int, chunks int, confidence 0-1, refs [{chunk, lines}]}` |
| `intake.content.themes` | list of `{theme, share}` | unblocks rule INTAKE-CONTENT |
| `intake.content.pattern` | category | the rule's text slot; a category, never a score |

Observation: `instrument` `intake-analysis`, `instrument_version`, `observed_at`, `confidence`,
`items_answered` (chunks analysed), `items_total` (chunks), `rater` / `source` `computed`;
measure fields `model`, `codebook_version`, `lexicon_version`, `coverage`.

### 4.2 `journal.*` (the subject's own writing)

The 19 keys `stats --journal` produces today (intake.md §9.7) stay, under the producer's names:
`journal.entries_count`, `journal.words`, `journal.quoted_words`, `.mean_words`,
`.median_words`, `.max_words`, `.first`, `.last`, `.first_local`, `.last_local`, `.span_days`,
`.active_days`, `.max_gap_days`, `.titled`, `.time_inferred`, `.with_quotes`, `.by_year`,
`.sources`, `.conversations`. Added, as for intake: `journal.lang.*`, `journal.affect.*`,
`journal.evidence.<target key>`, `journal.content.themes`. No `rel.*` (one writer).

## 5. Confidence

Per evidence key:

```
confidence = calib_t × (1 − exp(−n_eff / 4)) × agree × cover
```

- `calib_t`: the benchmark's precision for that target (section 6); 0.5 until measured.
- `n_eff`: independent supporting findings, counting findings in the same day once.
- `agree`: agreement between stage 1 and stage 2 where both speak to the target (e.g. affect
  instability counted vs coded), else 0.8; and agreement between two stage 2 runs with different
  letter permutations (the export already balances letters, so a second seed costs only the
  second run), else 0.8.
- `cover`: chunks analysed / chunks in the export.

Observation confidence: the word-weighted mean over evidence keys, capped by `cover`.

## 6. Benchmark ("auditing fictitious narratives against benchmark")

The intake module is prefaced for exactly this. Build the harness before trusting any key:

1. Generate synthetic conversations and journals with planted factors (one factor at a time:
   an abandonment theme, a widening-gyre pattern, flat affect) and matched controls.
2. Run all three stages; score per target: precision, recall, calibration of `confidence`.
3. Swap one variable at a time (model, effort, codebook wording, chunk budget, letter seed)
   and compare.
4. Store the benchmark set and its expected findings in `modules/intake/benchmark/`; CI runs
   stage 1 and 3 on it with recorded stage 2 responses.

## 7. Text evidence at Da'at

- **Consistency (K_m).** Add a fifth agreement to clarity-and-scene §2.4: `A_txt`, weight 0.2.
  For each target key t of module m with evidence e: `a = 1 − |norm(t) − (e.direction + 1) / 2|`,
  weighted by `e.confidence · e.strength`; mean over targets. Present only when both exist.
- **Divergences.** Where `a < 0.33` and `e.confidence ≥ 0.6`, `consistency check` lists a
  divergence of kind `text` (items: the target key and the evidence refs). Whether the subject
  is shown a prompt for it is a UI decision for the owner.
- **Hod fidelity.** One row `hod` replaces `journal` in clarity's tables: coverage
  `1 − exp(−(own words in journal + subject's chat words) / 20000)` times `cover`; retakes from
  the span (as journal today); consistency from `A_txt` self-agreement across the first and
  second half of the span; confidence `calib` mean × recency.

## 8. Engineering concerns

- Determinism: stage 2 is not byte-reproducible. Cache each chunk result by
  `sha256(chunk text) + model + codebook_version + schema_version` and re-run only on a miss.
- Letters: remap per chunk before pooling; a mismatch between `labels` and the speakers in the
  text fails the run.
- Quoted material, other speakers and system lines never count toward the subject's markers.
- Sampled exports (`--sample N`) lower `cover` and therefore confidence; they never extrapolate.
- Days split across chunks: pooling works on lines with dates, not chunk boundaries.
- Mixed languages: detect per message; lexicon markers only for languages with a lexicon; the
  LLM stage marks others `not_assessable` per target if the codebook is English-only.
- Reactions count as turns for timing, not as words.
- Time: latency from UTC; daily series by the export's local day with its day offset.
- Large stores: stage 1 streams the sequence; memory stays flat as in ingest.
- Model changes are retakes: a new model or codebook appends a new observation; history keeps
  the old.

---

## On Question 1

From the text side I need three things of the gather: `intake.*` and `journal.*` arrive with
route Qof Tav (22, 10); evidence keys arrive intact as objects; and the measure fields
(`model`, `codebook_version`, `coverage`) travel with them, since a consumer must know which
analyser produced a value. On the empty paths, Peh, Ayin, Qof and Mem are the four my outputs
would actually use. On inputs below Keter I have no preference; the exports must not pass
through any composite.
