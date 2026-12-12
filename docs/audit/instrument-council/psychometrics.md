# Instrument council: psychometrics

Seat: psychometrics. Resolves `docs/VISION.md`, eleventh statement, as corrected by the twelfth.
2026-12-12.

## 1. SOI-R norms with no cut-off

Penke's own note (`docs/research/soir-norms/source.md`): sociosexuality is dimensional, "no natural
cut-off". The tables give M and SD, not percentiles, so the reading is the one
`modules/soir/norms.py` already computes: **z = (item average − M) / SD**, per facet and global, on
the form taken. No percentile is derived (that would assume a distribution the files do not give).

**Norm row.** `subject.gender_identity` first (man → male row, woman → female row); else
`subject.sex_at_birth` if male or female; else the **pooled row** of both sexes for that age group,
exact from the published N, M, SD: M = (n₁M₁ + n₂M₂)/N; SD² = [(n₁−1)SD₁² + (n₂−1)SD₂² +
n₁n₂/N·(M₁−M₂)²]/(N−1) (a plain mean of two SDs understates the spread). Age: whole years from
`subject.birth.date` to the take; outside a table's bands, the nearest band (under 18 → 18-20;
9-point over 50 → '>40'), recorded as `age_outside_table: true`.

**Where it goes.** z and the row used are written on the SOI-R observation (`extra.norm`), not as
new profile keys.

**Insights.** The five SOIR gap rules already fire on a sign comparison and carry size in
`strength` (`clamp(soir_frac(a) − soir_frac(b), 0, 1)·0.8 + 0.2`); descriptive rules (Jyotish, PAS
Basic) fire on `true` and give direction in words. The four SOIR-*-NORM rules become one,
SOIR-NORM-POSITION: `when: true`; `says` names the facet furthest from its group mean by |z| and
whether it sits above or below (no number on screen); `strength` =
`clamp(abs(soir_frac(k) − soir_norm_frac(k)), 0, 1)·0.8 + 0.2`, with `soir_norm_frac(k)` =
(M − 1)/(top − 1). Nothing is gated; `T.soir_norm` is deleted.

## 2. AACS: a new module, not redundant with the BPD questions

**(a) BPD questions on identity or sense of self.**

| Item | Wording | Redundant with an AACS item? |
|---|---|---|
| `paibor` 2 (Identity Problems) | My attitude about myself changes a lot. | No |
| `paibor` 5 | Sometimes I feel terribly empty inside. | No |
| `paibor` 11 | I often wonder what I should do with my life. | No |
| `dcs.3a` (criterion 3) | My sense of who I am changed sharply from one period to the next. | No |
| `dcs.3b` | I was unsure what I really valued or wanted from my life. | No |
| `dcs.7a` | I felt empty inside. | No |
| `dcs.9b` | … felt unreal, cut off from myself … | No |
| `pasqc.13–15` (stability) | the manner shown to the world falls away under stress | No |
| LPFS-BF identity 1-3 (`modules/borderline/data/params.json`) | not a runner exam; no wording in repo | No |

These read the stability, clarity and fullness of the self. The AACS places the self on one
masculine–feminine continuum, now. The one point of contact is change over time: the AACS items
ask the present only, and no AACS rule reads retake spread as instability (PAI-BOR 2 and `dcs.3a`
read that). "Feels" means one's felt position on the continuum, not emptiness or mood.

**(b) Items and scale (project wordings).** Instruction: "Place yourself on this line for each
question. 0 = extremely masculine, 5 = equally masculine and feminine, 10 = extremely feminine."
11 points, 0–10, feminine high (the project's polarity direction), labels at 0, 5, 10.

| Id | Article's content | Item |
|---|---|---|
| `aacs.1` | should be | Where do you think you should be? |
| `aacs.2` | would place themself | Where would you place yourself? |
| `aacs.3` | looks | How do you look? |
| `aacs.4` | feels | How do you feel in yourself? |
| `aacs.5` | does | What do you do (your activities and behaviour)? |
| `aacs.6` | interests | What are your interests? |

Score: `aacs.continuum` = mean of the six / 10, 0–1, feminine high, 5 of 6 answered (as the TMF).

**(c) Where it lives.** Like `qcae`: `modules/aacs/` (`scoring.py`, `cli.py`, `__main__.py`,
`tests/`); slots in `modules/consistency/registry/items.json` under exam `aacs`, from which
`python -m exams build` writes `modules/exams/defs/aacs.json`; profile key `aacs.continuum` in
`modules/profile/uprofile/registry/axes.json` and the profile schema; one insight in
`modules/insights/rules/aacs.json` (`when: true`, side of the centre in words); module doc
`docs/modules/aacs.md`. The existing `aacs` slots, which the anima_animus scorer remaps to
`tmf_1..6` (`scorer.py` line 56), become the new module's six items; the TMF is read only from its
own `tmf_*` items in `anima_animus`, which stays as is.

## 3. Demographics asked again

- `modules/exams/defs/anima_animus.json`, `routing`: `sex_at_birth`, `sex_now`, `gender_identity` —
  filled from `subject.*`; `sex_now` derived (man → male, woman → female).
- `modules/exams/defs/raadsr.json`, `cover`: `cover.age`, `cover.gender` — derived only; the
  fallbacks in `modules/raadsr/scorer.py` (`_gender`, `_age`) read the profile.
- `modules/insights/engine.py` `SOIR_NORM_SEX` reads `anima_animus.input.sex_now/sex_at_birth`.
- `ui/prototype/js/app.js` describes the Anima form as "Routing questions: sex, identity…".

## Recommended changes

1. `modules/insights/rules/thresholds.json` → delete `soir_norm`.
2. `modules/insights/rules/soir.json` → four SOIR-*-NORM rules replaced by SOIR-NORM-POSITION (§1).
3. `modules/insights/engine.py` → norm sex from `subject.gender_identity`, `subject.sex_at_birth`, else pooled; add `soir_norm_frac`.
4. `modules/soir/norms.py`, `norms.json` (`use`) → pooled row, nearest band with flag; no cut.
5. `modules/soir/tests/test_norms.py`, `modules/insights/tests/test_soir_norms.py` → to match.
6. Profile registry, schema, server → `subject.sex_at_birth`, `subject.gender_identity`.
7. `modules/exams/defs/anima_animus.json`, `modules/anima_animus/routing.py` → routing sex and gender from `subject.*`.
8. `modules/raadsr/scorer.py` → cover age and gender from the profile only.
9. `modules/consistency/registry/items.json` → `aacs` exam: six AACS items, 11-point, module `aacs`; then `python3 -m consistency build` and `python -m exams build`.
10. `modules/anima_animus/scorer.py`, `config.py`, `tests/fixtures/exam_form.json` → drop the `aacs` → `tmf_*` remap and `aacs_*` aliases.
11. New `modules/aacs/`, `modules/insights/rules/aacs.json`, `docs/modules/aacs.md`; `aacs.continuum` in axes and schema; CI step.
12. `modules/visualizer/maps/clarity.json` → `anima_presentation-aacs_self` re-pointed to `tmf_*`.
13. `TODO.md` §3 and §6, `docs/research/aacs/proposed-form.md` → ruled as above.
14. `ui/prototype/js/app.js` → Anima form without the sex and identity questions; AACS listed.
