# Overlap council: reconciliation record

Inputs: the brief the three members answered; their opinions
(`docs/audit/overlap-council/{psychometric,linguistic,construct}.md`,
`modules/consistency/council/{psychometric,linguistic,construct}.json`, 98 objects each, keyed by
`id` in the psychometric and linguistic files and by `group_id` in the construct file); the
module and its registries. Owner decisions in force: the RAADS-R cover-page gender is the gender
the subject identifies with (same field as Anima / Animus `gender_identity`); no numeric score
is shown to the end user, and internal values are kept.

All three files cover the same 98 group ids as `registry/overlaps.json`, with none missing and
none extra.

## Rules applied

1. A unanimous verdict stands.
2. With two of three, the majority stands, unless the dissent names a concrete downstream loss
   that the majority did not address; then both items are kept, and the ruling says so.
3. Where all three differ, both items are kept.
4. Lexical and semantic gaps: the mean of the members' values (a missing value is left out).
   Combined rank: the mean of the three members' ranks, ties broken by the mean of the two
   gaps; 1 = safest merge.
5. Relation: corrected where at least two members judged that the registry's relation does not
   hold.

## Counts

| | merge | merge-with-split-response | keep-both | drop-overlap |
|---|---|---|---|---|
| psychometric | 6 | 3 | 84 | 5 |
| linguistic | 2 | 3 | 87 | 6 |
| construct | 2 | 0 | 91 | 5 |
| **Ruling** | **2** | **0** | **92** | **4** |

By rule: 85 unanimous (2 merge, 80 keep-both, 3 drop-overlap), 10 decided by majority, and 3
kept because the dissent names a loss the majority did not address. No group had three
different verdicts.

## Groups 1-3: split-response majority, kept

`qcae7-raadsr68`, `qcae8-raadsr44` and `qcae19-raadsr6`: the psychometric and linguistic members
voted merge-with-split-response, and the construct member voted keep-both. The dissent makes two
points.

- **A present-tense QCAE answer can only be written back as "only now" or "never".** The
  majority addressed this. Part B (before 16) restores the period, and the code now rebuilds
  all four RAADS-R options from the two parts.
- **One shared answer would make QCAE Cognitive and RAADS-R Social Relatedness partly the same
  measurement.** Three readings treat these two scores as independent:
  - the sourced cross-check `qcae_cognitive-raadsr_social_relatedness`;
  - the clarity pair `qcae.cognitive` / `raadsr.social_relatedness`
    (`modules/visualizer/maps/clarity.json:1498-1500`);
  - the insights cross rules in `modules/insights/rules/cross.json`. Line 18: "Two separate
    instruments point the same way". Line 44: "The cross-check fails ... more likely recent,
    situational". Lines 63-68: the camouflaging rule.

  These references exist as cited. The psychometric member listed the cross-check as a score
  dependency ("would then contain one shared answer") but offered no remedy. The linguistic
  member did not mention it. Neither addressed the clarity pair or the insights rules.

Ruling: keep both (`ask_both`). The split-response merge is left open for the owner, and its
fallback wording is stored in each group's `ask_once` field.

## Contested groups

| Group | Votes (P / L / C) | Ruling | Reason |
|---|---|---|---|
| `qcae7-raadsr68` | S / S / K | keep-both | Two of three for merge-with-split-response (dissent: construct, keep-both). The construct member's dissent names a concrete downstream loss that the majority did not address: one shared answer would sit in both QCAE Cognitive and RAADS-R Social Relatedness, the two scores that the sourced cross-check (qcae_cognitive-raadsr_social_relatedness), the clarity pair qcae.cognitive / raadsr.social_relatedness (modules/visualizer/maps/clarity.json:1498-1500) and the insights cross rules (modules/insights/rules/cross.json: 'two separate instruments point the same way', 'the cross-check fails', camouflaging) read as independent. The psychometric member noted the shared answer in the cross-check but gave no remedy; the linguistic member did not mention it. The split response does answer the dissent's other point (the period is kept). Ruling: keep both (ask_both). The split-response merge is left open for the owner, with the fallback wording below. |
| `qcae8-raadsr44` | S / S / K | keep-both | Two of three for merge-with-split-response (dissent: construct, keep-both). The construct member's dissent names a concrete downstream loss that the majority did not address: one shared answer would sit in both QCAE Cognitive and RAADS-R Social Relatedness, the two scores that the sourced cross-check (qcae_cognitive-raadsr_social_relatedness), the clarity pair qcae.cognitive / raadsr.social_relatedness (modules/visualizer/maps/clarity.json:1498-1500) and the insights cross rules (modules/insights/rules/cross.json: 'two separate instruments point the same way', 'the cross-check fails', camouflaging) read as independent. The psychometric member noted the shared answer in the cross-check but gave no remedy; the linguistic member did not mention it. The split response does answer the dissent's other point (the period is kept). Ruling: keep both (ask_both). The split-response merge is left open for the owner, with the fallback wording below. |
| `qcae19-raadsr6` | S / S / K | keep-both | Two of three for merge-with-split-response (dissent: construct, keep-both). The construct member's dissent names a concrete downstream loss that the majority did not address: one shared answer would sit in both QCAE Cognitive and RAADS-R Social Relatedness, the two scores that the sourced cross-check (qcae_cognitive-raadsr_social_relatedness), the clarity pair qcae.cognitive / raadsr.social_relatedness (modules/visualizer/maps/clarity.json:1498-1500) and the insights cross rules (modules/insights/rules/cross.json: 'two separate instruments point the same way', 'the cross-check fails', camouflaging) read as independent. The psychometric member noted the shared answer in the cross-check but gave no remedy; the linguistic member did not mention it. The split response does answer the dissent's other point (the period is kept). Ruling: keep both (ask_both). The split-response merge is left open for the owner, with the fallback wording below. |
| `qcae3-raadsr3` | D / K / K | keep-both | Two of three for keep-both (dissent: psychometric, drop-overlap). The dissent names no downstream loss the majority left unaddressed; the majority stands. Dissent: Sensing that one is intruding (self-monitoring without feedback) is not the same as being surprised by feedback about rudeness, which is often about content. The two items do not ask the same thing. |
| `raadsr62-4` | K / D / K | keep-both | Two of three for keep-both (dissent: linguistic, drop-overlap). The linguistic member's dissent (drop) names a concrete loss: 'usually normal tone' and 'sometimes too loud or soft, not aware of it' are compatible, so with the flip a consistent pair is flagged. The majority did not address it. Ruling: keep both, as the majority; the drop is left open for the owner. |
| `qcae24-25` | M / K / K | keep-both | Two of three for keep-both (dissent: psychometric, merge). The dissent names no downstream loss the majority left unaddressed; the majority stands. Dissent: Both are reverse-keyed Peripheral Responsivity items stating detachment while watching a film. QCAE 25 adds 'play' and 'completely caught up'. There is no cut point; the subscale and totals stay computable. |
| `qcae21-23` | M / K / K | keep-both | Two of three for keep-both (dissent: psychometric, merge). The dissent names no downstream loss the majority left unaddressed; the majority stands. Dissent: Both are forward-keyed Emotion Contagion items about catching anxiety from others. 'Worrying and panicky' and 'nervous' are the same affect class. There is no cut point. |
| `pasq22-29-57` | M / K / K | keep-both | Two of three for keep-both (dissent: psychometric, merge). The dissent names no downstream loss the majority left unaddressed; the majority stands. Dissent: All three are about school attainment, with the same poles (above average against C or average) and the same period (school years). Item 29 says tests and 57 adds an intelligence frame. The PASQ has no published key or norms. |
| `pasq30-52` | M / K / K | keep-both | Two of three for keep-both (dissent: psychometric, merge). The dissent names no downstream loss the majority left unaddressed; the majority stands. Dissent: Both are about social energy when depleted: still enjoy people (a) against withdraw (b). Item 30(b) adds 'enjoy reading'. Same period (now) and same poles. |
| `pasq52-raadsr69` | K / D / K | keep-both | Two of three for keep-both (dissent: linguistic, drop-overlap). The dissent names no downstream loss the majority left unaddressed; the majority stands. Dissent: A state-conditional ('when I am tired ... withdraw') against an unconditional trait ('as much as I can'). Withdrawal when tired is near-universal, so neither answer implies the other. |
| `pasq62-raadsr21` | K / D / K | keep-both | Two of three for keep-both (dissent: linguistic, drop-overlap). The dissent names no downstream loss the majority left unaddressed; the majority stands. Dissent: Public-speaking nerves are a normative experience. PASQ (b) 'would get nervous before I got up to speak' is endorsed by most people; RAADS-R 21 is about multi-party conversation. Different situations. |
| `pasq33-qcae29` | K / K / D | keep-both | Two of three for keep-both (dissent: construct, drop-overlap). The construct member's dissent (drop) names a concrete loss: no pole of PASQ 33 denies QCAE 29, so a flag reads a coherent profile as inconsistent. The majority did not address it. Ruling: keep both, as the majority; the drop is left open for the owner. |
| `paibor10-pasq47` | D / K / D | drop-overlap | Two of three for drop-overlap (dissent: linguistic, keep-both). The dissent names no downstream loss the majority left unaddressed; the majority stands. Dissent: Control over anger (regulation) against threshold ('easily angered', lifetime). The PAI-BOR wording is absent and PAI-BOR is not administered. |

## Merged groups (applied)

| Group | Final wording | Taken from | Response format | Mapping rule |
|---|---|---|---|---|
| `raadsr_cover_gender-anima_gender_identity` | What gender do you identify with? | construct (stem), linguistic (options) | Single choice: Man / Woman / Non-binary / Not sure or prefer not to say (stored as man, woman, non-binary, unknown). | anima_animus.gender_identity = the answer; raadsr.cover.gender = the same value through value_map; unknown leaves the cover field blank. |
| `raadsr_cover_age-jyotish_birth_date` | What is your date of birth? | linguistic | Date (day, month, year). | jyotish.birth_date = the answer; raadsr.cover.age = whole years from the birth date to raadsr.cover.date, else to the time the birth date was answered. A birth date is never derived from an age. |

Wording choice:

- **Gender.** The construct member's stem "What gender do you identify with?" is the shortest
  of the three and names the meaning the owner set. The options come from the linguistic
  member: "Not sure or prefer not to say" covers both cases that `unknown` stores. The
  psychometric member's version, "The gender I identify with:", was a field label rather than a
  question.
- **Age.** The linguistic member's "What is your date of birth?" is a plain question; the
  other two named the field.

Both changes to administered wording affect RAADS-R cover-page fields only, and the cover page
has no scoring use (`docs/modules/raads-r.md:26-29`). The gender line is filled from the Anima /
Animus answer, and the age line is computed from the birth date.

## Fallback wordings (open to the owner, not applied)

| Group | Wording | Taken from | Response format | Mapping rule |
|---|---|---|---|---|
| `qcae7-raadsr68` | I can tell when someone says one thing but means something else. | psychometric (RAADS-R 68's own wording) | Part A: Strongly disagree / Slightly disagree / Slightly agree / Strongly agree (QCAE 1-4). Part B: 'Was this true of you before you were 16?' Yes / No. | QCAE 7 = A (1-4, forward). RAADS-R 68 (normative 0/1/2/3): now = A >= 3, young = B Yes; now and young -> now_and_young (0), now only -> only_now (1), young only -> only_young (2), neither -> never (3). |
| `qcae8-raadsr44` | I can tell whether someone is interested in, or bored by, what I am saying. | linguistic | Part A: Strongly disagree / Slightly disagree / Slightly agree / Strongly agree (QCAE 1-4). Part B: 'Was this true of you before you were 16?' Yes / No. | QCAE 8 = A (1-4, forward). RAADS-R 44 (symptom 3/2/1/0, stated in the negative): now = A <= 2, young = B No; now and young -> now_and_young (3), now only -> only_now (2), young only -> only_young (1), neither -> never (0). |
| `qcae19-raadsr6` | I can "put myself in other people's shoes" (imagine how things look from their point of view). | linguistic | Part A: Strongly disagree / Slightly disagree / Slightly agree / Strongly agree (QCAE 1-4). Part B: 'Was this true of you before you were 16?' Yes / No. | QCAE 19 = A (1-4, forward). RAADS-R 6 (normative 0/1/2/3): now = A >= 3, young = B Yes; options as for qcae7-raadsr68. |
| `qcae24-25` | When I watch a film or play, I usually stay emotionally detached and don't get caught up in it. | construct (override wording) | QCAE 4-point agreement (1-4). | QCAE 24 = QCAE 25 = the rating; both are reverse-scored by the QCAE key (5 - rating). |
| `qcae21-23` | I get worried or nervous when the people around me seem worried, nervous or panicky. | construct (override wording) | QCAE 4-point agreement (1-4). | QCAE 21 = QCAE 23 = the rating (both forward). |
| `pasq22-29-57` | In school, my grades and test scores were usually (a) above average, mostly A's and B's. (b) about average, mostly C's. | psychometric and construct (combined) | PASQ forced choice (a) / (b). | PASQ 22 = PASQ 29 = PASQ 57 = the chosen option ((a) above average; (b) average). |
| `pasq30-52` | After an active day with people, or when I am tired, I usually (a) feel better staying involved with the people and things around me. (b) withdraw and want to be left alone. | construct (override wording) | PASQ forced choice (a) / (b). | PASQ 30 = PASQ 52 = the chosen option. |

Wording choice for the fallbacks:

- **`qcae7-raadsr68`.** RAADS-R 68's own sentence (psychometric). The 4-point agreement
  absorbs QCAE 7's "quickly" (linguistic), and the RAADS-R item keeps its wording.
- **`qcae8-raadsr44`.** The linguistic stem. It drops "easily", so that disagreement is the
  contradictory of RAADS-R 44's "cannot", and it repairs the "interested or bored with"
  construction that both sources share.
- **`qcae19-raadsr6`.** The linguistic stem: RAADS-R 6's "can", plus a gloss of the idiom.
  RAADS-R itself scores idiom difficulty (items 7 and 66). The psychometric member noted that
  "find it easy" raises the bar for a RAADS-R "true".
- **`qcae24-25`, `qcae21-23` and `pasq30-52`.** The construct member's override wording. It
  carries both items' content, whereas the psychometric wording narrows to one.
- **`pasq22-29-57`.** The psychometric and construct wordings are nearly identical. The common
  form is used.

## Relation corrections (applied)

| Group | From | To | Why |
|---|---|---|---|
| `qcae17-raadsr6` | opposite pole | same construct | All three: 'sometimes find it difficult' does not negate 'can put myself in other people's shoes' (linguistic: 'the relation is same construct, not opposite pole'). |
| `raadsr26-21` | opposite pole | same construct | All three: liking group conversation and finding it intimidating can both be true; the items are not complements. |
| `pasq35-raadsr76` | opposite pole | same construct | All three: the implication runs one way only; PASQ 35(b) 'don't change between groups' does not imply RAADS-R 76. |
| `qcae17-19` | opposite pole | same construct | Psychometric and linguistic: 'sometimes difficult' is compatible with 'easy', so the opposite-pole flip overstates the conflict. |
| `qcae26-raadsr38` | opposite pole | same construct | Psychometric and linguistic: disagreeing with 'often deeply involved' does not entail 'do not connect and cannot feel'. |

Only the linguistic member stated a relation change in so many words (`qcae17-raadsr6`). In the
other four, at least two members gave reasons that deny the registry's definition of `opposite
pole` ("the same statement worded in the opposite direction"): the two statements are
compatible, or the implication runs one way only. In every corrected group the flip is kept.
The threshold moves from 0.5 to 0.67 and the weight from 1.0 to 0.5. No member judged any other
group's relation misclassified.

## Defect found by the construct member

The construct member noted that a RAADS-R → RAADS-R `ask_once` derivation passes through the
`now` footing. Running the checker confirmed it. With `raadsr33-62` and `raadsr62-4` set to
`ask_once`:

| raadsr.62 answered | raadsr.33 derived, before | raadsr.33 after | raadsr.4 (flipped) derived, before | raadsr.4 after |
|---|---|---|---|---|
| only_young | never | only_young | only_now | only_now |
| now_and_young | only_now | now_and_young | never | never |

Before the fix, the reversed derivations were right only by coincidence of the 0/1 footing. The
fix is in `modules/consistency/check.py`, `Checker._derive_answer`:

- RAADS-R from RAADS-R now carries the four-option answer as given;
- a reversed item maps now_and_young ↔ never and only_now ↔ only_young
  (`RAADS_PERIOD_FLIP`).

The rule text in `registry.Registry._rule` states the same.

The split response is implemented in the same module:

- **Response data.** `ask_once.split` is set on the group. Part A is the QCAE rating. Part B is
  `before_16` (Yes / No) on the same answer record.
- **Rebuilding the option.** The RAADS-R option comes from `RAADS_FROM_PARTS`, with both parts
  reversed for a flipped RAADS-R member. Without Part B nothing is derived. Part B is kept in
  `derived_from` and in the filled responses.
- **Planner.** It shows the merged wording, the source wording and `part_b`.
- **Validation.** The registry checks that a split group has a rated canonical item and a
  RAADS-R member.

Schema extensions:

- `status: dropped` (not compared, not derived, not counted in `confidence`);
- `ask_once` (`wording`, `response_format`, `mapping_rule`, optional `options`, optional
  `split`);
- `council`.

They are documented in `docs/modules/consistency.md` sections 3, 3.4, 5, 6 and 12.

## Questions saved

| Exam | Under the rulings | If every open merge is adopted |
|---|---|---|
| RAADS-R | 2 | 5 |
| QCAE | 0 | 2 |
| PASQ | 0 | 3 |
| Others | 0 | 0 |
| **Total** | **2** | **10** |

## Decisions left open for the owner

See `docs/modules/consistency.md` section 12.5. In short:

- the three split-response merges (groups 1-3);
- the four merges proposed by the psychometric member only (`qcae24-25`, `qcae21-23`,
  `pasq22-29-57`, `pasq30-52`);
- the five kept groups with a drop vote (`qcae3-raadsr3`, `raadsr62-4`, `pasq52-raadsr69`,
  `pasq62-raadsr21`, `pasq33-qcae29`);
- the dropped `paibor10-pasq47`, which had one keep vote;
- the five relation corrections.

## Full record

P psychometric, L linguistic, C construct; K keep-both, M merge, S merge-with-split-response, D
drop-overlap. Each member cell: lexical gap / semantic gap / verdict / rank.

| # | ID | Items | P lex / sem / verdict / rank | L lex / sem / verdict / rank | C lex / sem / verdict / rank | Mean lex | Mean sem | Rank | Ruling | Reason |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `qcae7-raadsr68` | qcae.7, raadsr.68 | 0.20 / 0.40 / S / 8 | 0.20 / 0.30 / S / 3 | 0.15 / 0.45 / K / 4 | 0.18 | 0.38 | 4 | keep-both (2 of 3 split; dissent's loss unaddressed) | Two of three for merge-with-split-response; the construct dissent's loss (shared answer in QCAE Cognitive and RAADS-R SR) is unaddressed: keep both. See 'Groups 1-3'. |
| 2 | `qcae8-raadsr44` | qcae.8, raadsr.44 (flipped) | 0.30 / 0.50 / S / 9 | 0.40 / 0.35 / S / 5 | 0.25 / 0.50 / K / 9 | 0.32 | 0.45 | 6 | keep-both (2 of 3 split; dissent's loss unaddressed) | Two of three for merge-with-split-response; the construct dissent's loss (shared answer in QCAE Cognitive and RAADS-R SR) is unaddressed: keep both. See 'Groups 1-3'. |
| 3 | `qcae19-raadsr6` | qcae.19, raadsr.6 | 0.25 / 0.35 / S / 7 | 0.20 / 0.30 / S / 4 | 0.15 / 0.45 / K / 5 | 0.20 | 0.37 | 5 | keep-both (2 of 3 split; dissent's loss unaddressed) | Two of three for merge-with-split-response; the construct dissent's loss (shared answer in QCAE Cognitive and RAADS-R SR) is unaddressed: keep both. See 'Groups 1-3'. |
| 4 | `qcae17-raadsr6` | qcae.17, raadsr.6 (flipped) | 0.55 / 0.55 / K / 73 | 0.65 / 0.45 / K / 40 | 0.45 / 0.55 / K / 48 | 0.55 | 0.52 | 54 | keep-both | Unanimous. |
| 5 | `qcae19-raadsr15` | qcae.19, raadsr.15 (flipped) | 0.65 / 0.60 / K / 91 | 0.70 / 0.55 / K / 58 | 0.50 / 0.65 / K / 83 | 0.62 | 0.60 | 82 | keep-both | Unanimous. |
| 6 | `qcae26-raadsr38` | qcae.26, raadsr.38 (flipped) | 0.55 / 0.50 / K / 66 | 0.65 / 0.40 / K / 29 | 0.45 / 0.60 / K / 78 | 0.55 | 0.50 | 59 | keep-both | Unanimous. |
| 7 | `qcae24-raadsr38` | qcae.24, raadsr.38 | 0.55 / 0.45 / K / 55 | 0.60 / 0.45 / K / 30 | 0.50 / 0.65 / K / 84 | 0.55 | 0.52 | 57 | keep-both | Unanimous. |
| 8 | `qcae4-raadsr25` | qcae.4, raadsr.25 (flipped) | 0.70 / 0.55 / K / 84 | 0.65 / 0.45 / K / 41 | 0.55 / 0.55 / K / 66 | 0.63 | 0.52 | 65 | keep-both | Unanimous. |
| 9 | `qcae27-raadsr25` | qcae.27, raadsr.25 | 0.70 / 0.65 / K / 89 | 0.60 / 0.50 / K / 42 | 0.50 / 0.70 / K / 88 | 0.60 | 0.62 | 76 | keep-both | Unanimous. |
| 10 | `qcae6-raadsr28` | qcae.6, raadsr.28 (flipped) | 0.65 / 0.50 / K / 74 | 0.70 / 0.45 / K / 45 | 0.55 / 0.55 / K / 67 | 0.63 | 0.50 | 63 | keep-both | Unanimous. |
| 11 | `qcae2-raadsr45` | qcae.2, raadsr.45 (flipped) | 0.75 / 0.55 / K / 85 | 0.75 / 0.50 / K / 59 | 0.65 / 0.60 / K / 79 | 0.72 | 0.55 | 79 | keep-both | Unanimous. |
| 12 | `qcae9-raadsr60` | qcae.9, raadsr.60 (flipped) | 0.70 / 0.50 / K / 81 | 0.70 / 0.45 / K / 46 | 0.60 / 0.60 / K / 75 | 0.67 | 0.52 | 71 | keep-both | Unanimous. |
| 13 | `qcae3-raadsr3` | qcae.3, raadsr.3 (flipped) | 0.80 / 0.70 / D / 97 | 0.80 / 0.55 / K / 82 | 0.75 / 0.65 / K / 86 | 0.78 | 0.63 | 92 | keep-both | Two of three for keep-both (dissent: psychometric, drop-overlap). The dissent names no downstream loss the majority left unaddressed; the majority stands. |
| 14 | `qcae10-raadsr37` | qcae.10, raadsr.37 | 0.65 / 0.50 / K / 75 | 0.70 / 0.45 / K / 47 | 0.60 / 0.60 / K / 76 | 0.65 | 0.52 | 68 | keep-both | Unanimous. |
| 15 | `qcae29-raadsr37` | qcae.29, raadsr.37 | 0.65 / 0.55 / K / 83 | 0.75 / 0.50 / K / 60 | 0.55 / 0.65 / K / 85 | 0.65 | 0.57 | 80 | keep-both | Unanimous. |
| 16 | `qcae29-raadsr48` | qcae.29, raadsr.48 | 0.70 / 0.60 / K / 87 | 0.75 / 0.50 / K / 61 | 0.60 / 0.65 / K / 87 | 0.68 | 0.58 | 84 | keep-both | Unanimous. |
| 17 | `raadsr1-37-53` | raadsr.1, raadsr.37, raadsr.53 | 0.50 / 0.35 / K / 27 | 0.45 / 0.30 / K / 19 | 0.40 / 0.30 / K / 13 | 0.45 | 0.32 | 14 | keep-both | Unanimous. |
| 18 | `raadsr6-15` | raadsr.6, raadsr.15 (flipped) | 0.60 / 0.55 / K / 90 | 0.70 / 0.55 / K / 85 | 0.50 / 0.55 / K / 80 | 0.60 | 0.55 | 91 | keep-both | Unanimous. |
| 19 | `raadsr33-62` | raadsr.33, raadsr.62 | 0.40 / 0.40 / K / 34 | 0.40 / 0.30 / K / 14 | 0.35 / 0.30 / K / 6 | 0.38 | 0.33 | 12 | keep-both | Unanimous. |
| 20 | `raadsr62-49` | raadsr.62, raadsr.49 (flipped) | 0.70 / 0.45 / K / 76 | 0.75 / 0.45 / K / 83 | 0.60 / 0.45 / K / 49 | 0.68 | 0.45 | 73 | keep-both | Unanimous. |
| 21 | `raadsr62-4` | raadsr.62, raadsr.4 (flipped) | 0.70 / 0.45 / K / 77 | 0.70 / 0.50 / D / 95 | 0.60 / 0.45 / K / 50 | 0.67 | 0.47 | 77 | keep-both | Two of three for keep-both (dissent: linguistic, drop-overlap). The linguistic member's dissent (drop) names a concrete loss: 'usually normal tone' and 'sometimes too loud or soft, not aware of it' are compatible, so with the flip a consistent pair is flagged. The majority did not address it. Ruling: keep both, as the majority; the drop is left open for the owner. |
| 22 | `raadsr36-57` | raadsr.36, raadsr.57 | 0.55 / 0.30 / K / 35 | 0.55 / 0.30 / K / 31 | 0.45 / 0.30 / K / 10 | 0.52 | 0.30 | 25 | keep-both | Unanimous. |
| 23 | `raadsr19-29` | raadsr.19, raadsr.29 | 0.60 / 0.35 / K / 47 | 0.60 / 0.30 / K / 36 | 0.55 / 0.30 / K / 18 | 0.58 | 0.32 | 33 | keep-both | Unanimous. |
| 24 | `raadsr34-46-71` | raadsr.34, raadsr.46, raadsr.71 | 0.45 / 0.25 / K / 20 | 0.45 / 0.20 / K / 12 | 0.40 / 0.25 / K / 14 | 0.43 | 0.23 | 9 | keep-both | Unanimous. |
| 25 | `raadsr23-47` | raadsr.23, raadsr.47 | 0.60 / 0.40 / K / 48 | 0.65 / 0.40 / K / 62 | 0.60 / 0.40 / K / 42 | 0.62 | 0.40 | 48 | keep-both | Unanimous. |
| 26 | `raadsr26-21` | raadsr.26, raadsr.21 (flipped) | 0.55 / 0.45 / K / 51 | 0.65 / 0.40 / K / 63 | 0.55 / 0.40 / K / 38 | 0.58 | 0.42 | 47 | keep-both | Unanimous. |
| 27 | `raadsr26-72` | raadsr.26, raadsr.72 | 0.60 / 0.45 / K / 56 | 0.60 / 0.40 / K / 55 | 0.55 / 0.40 / K / 39 | 0.58 | 0.42 | 45 | keep-both | Unanimous. |
| 28 | `raadsr43-72` | raadsr.43, raadsr.72 | 0.60 / 0.40 / K / 49 | 0.55 / 0.35 / K / 43 | 0.55 / 0.35 / K / 26 | 0.57 | 0.37 | 38 | keep-both | Unanimous. |
| 29 | `raadsr11-77` | raadsr.11, raadsr.77 | 0.70 / 0.40 / K / 60 | 0.60 / 0.35 / K / 48 | 0.60 / 0.35 / K / 31 | 0.63 | 0.37 | 41 | keep-both | Unanimous. |
| 30 | `raadsr61-69` | raadsr.61, raadsr.69 | 0.65 / 0.40 / K / 52 | 0.65 / 0.40 / K / 64 | 0.60 / 0.35 / K / 32 | 0.63 | 0.38 | 44 | keep-both | Unanimous. |
| 31 | `raadsr30-63` | raadsr.30, raadsr.63 | 0.50 / 0.30 / K / 28 | 0.50 / 0.20 / K / 15 | 0.45 / 0.25 / K / 11 | 0.48 | 0.25 | 13 | keep-both | Unanimous. |
| 32 | `raadsr24-56` | raadsr.24, raadsr.56 | 0.55 / 0.35 / K / 44 | 0.60 / 0.35 / K / 49 | 0.55 / 0.30 / K / 19 | 0.57 | 0.33 | 36 | keep-both | Unanimous. |
| 33 | `raadsr32-50` | raadsr.32, raadsr.50 | 0.65 / 0.40 / K / 61 | 0.65 / 0.40 / K / 65 | 0.60 / 0.35 / K / 33 | 0.63 | 0.38 | 51 | keep-both | Unanimous. |
| 34 | `raadsr7-66` | raadsr.7, raadsr.66 | 0.45 / 0.20 / K / 29 | 0.45 / 0.15 / K / 9 | 0.45 / 0.20 / K / 40 | 0.45 | 0.18 | 26 | keep-both | Unanimous. |
| 35 | `raadsr27-7` | raadsr.27, raadsr.7 | 0.65 / 0.35 / K / 80 | 0.60 / 0.30 / K / 37 | 0.60 / 0.30 / K / 62 | 0.62 | 0.32 | 60 | keep-both | Unanimous. |
| 36 | `raadsr68-27` | raadsr.68, raadsr.27 (flipped) | 0.65 / 0.50 / K / 88 | 0.70 / 0.45 / K / 80 | 0.55 / 0.50 / K / 81 | 0.63 | 0.48 | 89 | keep-both | Unanimous. |
| 37 | `raadsr44-45` | raadsr.44, raadsr.45 | 0.65 / 0.40 / K / 53 | 0.70 / 0.40 / K / 79 | 0.60 / 0.30 / K / 27 | 0.65 | 0.37 | 52 | keep-both | Unanimous. |
| 38 | `raadsr25-28` | raadsr.25, raadsr.28 | 0.55 / 0.35 / K / 36 | 0.45 / 0.30 / K / 20 | 0.45 / 0.30 / K / 12 | 0.48 | 0.32 | 21 | keep-both | Unanimous. |
| 39 | `raadsr58-23` | raadsr.58, raadsr.23 | 0.65 / 0.45 / K / 86 | 0.65 / 0.40 / K / 66 | 0.60 / 0.50 / K / 82 | 0.63 | 0.45 | 83 | keep-both | Unanimous. |
| 40 | `raadsr5-64` | raadsr.5, raadsr.64 | 0.65 / 0.35 / K / 45 | 0.60 / 0.30 / K / 38 | 0.55 / 0.30 / K / 20 | 0.60 | 0.32 | 34 | keep-both | Unanimous. |
| 41 | `raadsr20-22-54` | raadsr.20, raadsr.22, raadsr.54 | 0.60 / 0.35 / K / 40 | 0.55 / 0.30 / K / 32 | 0.55 / 0.35 / K / 43 | 0.57 | 0.33 | 37 | keep-both | Unanimous. |
| 42 | `raadsr18-48` | raadsr.18, raadsr.48 | 0.65 / 0.40 / K / 54 | 0.65 / 0.40 / K / 67 | 0.60 / 0.35 / K / 34 | 0.63 | 0.38 | 49 | keep-both | Unanimous. |
| 43 | `raadsr73-67` | raadsr.73, raadsr.67 | 0.60 / 0.40 / K / 57 | 0.60 / 0.35 / K / 50 | 0.60 / 0.35 / K / 35 | 0.60 | 0.37 | 43 | keep-both | Unanimous. |
| 44 | `qcae17-19` | qcae.19, qcae.17 (flipped) | 0.55 / 0.30 / K / 17 | 0.55 / 0.30 / K / 33 | 0.45 / 0.35 / K / 21 | 0.52 | 0.32 | 23 | keep-both | Unanimous. |
| 45 | `qcae13-19` | qcae.19, qcae.13 | 0.45 / 0.35 / K / 16 | 0.55 / 0.30 / K / 34 | 0.50 / 0.40 / K / 22 | 0.50 | 0.35 | 24 | keep-both | Unanimous. |
| 46 | `qcae15-19` | qcae.19, qcae.15 | 0.65 / 0.35 / K / 30 | 0.65 / 0.30 / K / 51 | 0.55 / 0.35 / K / 23 | 0.62 | 0.33 | 35 | keep-both | Unanimous. |
| 47 | `qcae24-26` | qcae.26, qcae.24 (flipped) | 0.55 / 0.30 / K / 18 | 0.55 / 0.30 / K / 35 | 0.45 / 0.30 / K / 28 | 0.52 | 0.30 | 27 | keep-both | Unanimous. |
| 48 | `qcae25-26` | qcae.26, qcae.25 (flipped) | 0.55 / 0.30 / K / 19 | 0.60 / 0.30 / K / 39 | 0.50 / 0.30 / K / 41 | 0.55 | 0.30 | 32 | keep-both | Unanimous. |
| 49 | `qcae24-25` | qcae.24, qcae.25 | 0.40 / 0.15 / M / 3 | 0.35 / 0.15 / K / 7 | 0.30 / 0.15 / K / 3 | 0.35 | 0.15 | 3 | keep-both | Two of three for keep-both (dissent: psychometric, merge). The dissent names no downstream loss the majority left unaddressed; the majority stands. |
| 50 | `qcae21-23` | qcae.21, qcae.23 | 0.45 / 0.20 / M / 6 | 0.55 / 0.15 / K / 18 | 0.50 / 0.20 / K / 36 | 0.50 | 0.18 | 15 | keep-both | Two of three for keep-both (dissent: psychometric, merge). The dissent names no downstream loss the majority left unaddressed; the majority stands. |
| 51 | `qcae30-31` | qcae.30, qcae.31 | 0.60 / 0.30 / K / 21 | 0.55 / 0.20 / K / 21 | 0.60 / 0.30 / K / 44 | 0.58 | 0.27 | 28 | keep-both | Unanimous. |
| 52 | `qcae11-16` | qcae.11, qcae.16 | 0.60 / 0.30 / K / 22 | 0.55 / 0.25 / K / 25 | 0.55 / 0.30 / K / 15 | 0.57 | 0.28 | 16 | keep-both | Unanimous. |
| 53 | `qcae14-18` | qcae.14, qcae.18 | 0.50 / 0.30 / K / 15 | 0.30 / 0.15 / K / 6 | 0.45 / 0.30 / K / 7 | 0.42 | 0.25 | 7 | keep-both | Unanimous. |
| 54 | `soir4-5` | soir.4, soir.5 | 0.75 / 0.30 / K / 41 | 0.70 / 0.25 / K / 52 | 0.70 / 0.30 / K / 63 | 0.72 | 0.28 | 50 | keep-both | Unanimous. |
| 55 | `soir5-6` | soir.5, soir.6 (flipped) | 0.75 / 0.35 / K / 50 | 0.70 / 0.30 / K / 56 | 0.70 / 0.40 / K / 77 | 0.72 | 0.35 | 62 | keep-both | Unanimous. |
| 56 | `soir7-9` | soir.7, soir.9 | 0.45 / 0.25 / K / 13 | 0.40 / 0.15 / K / 8 | 0.45 / 0.25 / K / 45 | 0.43 | 0.22 | 18 | keep-both | Unanimous. |
| 57 | `soir2-3` | soir.2, soir.3 | 0.50 / 0.35 / K / 23 | 0.45 / 0.20 / K / 13 | 0.40 / 0.35 / K / 51 | 0.45 | 0.30 | 29 | keep-both | Unanimous. |
| 58 | `pasq1-8-15-50` | pasq.1(a), pasq.8(a), pasq.15(a), pasq.50(a) | 0.45 / 0.30 / K / 10 | 0.45 / 0.25 / K / 10 | 0.45 / 0.45 / K / 29 | 0.45 | 0.33 | 11 | keep-both | Unanimous. |
| 59 | `pasq22-29-57` | pasq.22(a), pasq.29(a), pasq.57(a) | 0.45 / 0.20 / M / 4 | 0.55 / 0.30 / K / 26 | 0.45 / 0.35 / K / 16 | 0.48 | 0.28 | 10 | keep-both | Two of three for keep-both (dissent: psychometric, merge). The dissent names no downstream loss the majority left unaddressed; the majority stands. |
| 60 | `pasq13-27-41` | pasq.13(a), pasq.27(a), pasq.41(a) | 0.65 / 0.40 / K / 31 | 0.70 / 0.40 / K / 68 | 0.55 / 0.50 / K / 52 | 0.63 | 0.43 | 46 | keep-both | Unanimous. |
| 61 | `pasq49-55-56` | pasq.49(a), pasq.55(a), pasq.56(a) | 0.70 / 0.40 / K / 37 | 0.80 / 0.45 / K / 84 | 0.65 / 0.55 / K / 68 | 0.72 | 0.47 | 64 | keep-both | Unanimous. |
| 62 | `pasq18-19-40` | pasq.18(a), pasq.19(a), pasq.40(a) | 0.45 / 0.30 / K / 11 | 0.45 / 0.25 / K / 11 | 0.40 / 0.50 / K / 46 | 0.43 | 0.35 | 20 | keep-both | Unanimous. |
| 63 | `pasq46-53-54` | pasq.46(a), pasq.53(a), pasq.54(a) | 0.70 / 0.40 / K / 38 | 0.75 / 0.40 / K / 71 | 0.70 / 0.55 / K / 71 | 0.72 | 0.45 | 61 | keep-both | Unanimous. |
| 64 | `pasq16-45-51` | pasq.16(a), pasq.45(a), pasq.51(a) | 0.50 / 0.30 / K / 14 | 0.50 / 0.25 / K / 16 | 0.50 / 0.45 / K / 37 | 0.50 | 0.33 | 19 | keep-both | Unanimous. |
| 65 | `pasq30-52` | pasq.30(a), pasq.52(a) | 0.45 / 0.20 / M / 5 | 0.55 / 0.25 / K / 23 | 0.45 / 0.25 / K / 8 | 0.48 | 0.23 | 8 | keep-both | Two of three for keep-both (dissent: psychometric, merge). The dissent names no downstream loss the majority left unaddressed; the majority stands. |
| 66 | `pasq37-44` | pasq.37(a), pasq.44(a) | 0.60 / 0.40 / K / 25 | 0.65 / 0.35 / K / 53 | 0.55 / 0.50 / K / 53 | 0.60 | 0.42 | 39 | keep-both | Unanimous. |
| 67 | `pasq6-7-14-42` | pasq.6(a), pasq.7(a), pasq.14(a), pasq.42(a) | 0.65 / 0.40 / K / 32 | 0.65 / 0.35 / K / 54 | 0.60 / 0.50 / K / 55 | 0.63 | 0.42 | 42 | keep-both | Unanimous. |
| 68 | `pasq21-28` | pasq.21(a), pasq.28(a) | 0.55 / 0.40 / K / 24 | 0.50 / 0.25 / K / 17 | 0.50 / 0.35 / K / 24 | 0.52 | 0.33 | 17 | keep-both | Unanimous. |
| 69 | `pasq35-69-70` | pasq.35(a), pasq.69(a), pasq.70(a) | 0.65 / 0.40 / K / 33 | 0.75 / 0.40 / K / 72 | 0.60 / 0.55 / K / 60 | 0.67 | 0.45 | 55 | keep-both | Unanimous. |
| 70 | `pasq61-67` | pasq.61(a), pasq.67(a) | 0.55 / 0.25 / K / 12 | 0.55 / 0.30 / K / 27 | 0.50 / 0.40 / K / 30 | 0.53 | 0.32 | 22 | keep-both | Unanimous. |
| 71 | `pasq47-68` | pasq.47(a), pasq.68(a) | 0.65 / 0.45 / K / 42 | 0.65 / 0.45 / K / 69 | 0.60 / 0.55 / K / 61 | 0.63 | 0.48 | 58 | keep-both | Unanimous. |
| 72 | `pasq26-39` | pasq.26(a), pasq.39(a) | 0.70 / 0.40 / K / 39 | 0.85 / 0.45 / K / 86 | 0.75 / 0.50 / K / 72 | 0.77 | 0.45 | 67 | keep-both | Unanimous. |
| 73 | `pasq34-raadsr76` | pasq.34(b), raadsr.76 | 0.25 / 0.55 / K / 43 | 0.35 / 0.45 / K / 24 | 0.35 / 0.50 / K / 25 | 0.32 | 0.50 | 31 | keep-both | Unanimous. |
| 74 | `pasq35-raadsr76` | pasq.35(a), raadsr.76 (flipped) | 0.50 / 0.55 / K / 68 | 0.60 / 0.50 / K / 70 | 0.55 / 0.55 / K / 56 | 0.55 | 0.53 | 66 | keep-both | Unanimous. |
| 75 | `pasq13-raadsr23` | pasq.13(a), raadsr.23 | 0.60 / 0.45 / K / 62 | 0.60 / 0.45 / K / 57 | 0.55 / 0.45 / K / 47 | 0.58 | 0.45 | 56 | keep-both | Unanimous. |
| 76 | `pasq6-raadsr23` | pasq.6(a), raadsr.23 | 0.65 / 0.45 / K / 69 | 0.70 / 0.45 / K / 73 | 0.60 / 0.50 / K / 57 | 0.65 | 0.47 | 69 | keep-both | Unanimous. |
| 77 | `pasq52-raadsr69` | pasq.52(b), raadsr.69 | 0.65 / 0.50 / K / 78 | 0.70 / 0.50 / D / 94 | 0.60 / 0.60 / K / 64 | 0.65 | 0.53 | 86 | keep-both | Two of three for keep-both (dissent: linguistic, drop-overlap). The dissent names no downstream loss the majority left unaddressed; the majority stands. |
| 78 | `pasq58-raadsr69` | pasq.58(b), raadsr.69 | 0.65 / 0.45 / K / 70 | 0.70 / 0.45 / K / 74 | 0.60 / 0.50 / K / 58 | 0.65 | 0.47 | 70 | keep-both | Unanimous. |
| 79 | `pasq37-raadsr77` | pasq.37(a), raadsr.77 | 0.65 / 0.45 / K / 71 | 0.70 / 0.45 / K / 75 | 0.60 / 0.50 / K / 59 | 0.65 | 0.47 | 72 | keep-both | Unanimous. |
| 80 | `pasq44-raadsr43` | pasq.44(a), raadsr.43 | 0.60 / 0.45 / K / 63 | 0.55 / 0.40 / K / 44 | 0.55 / 0.50 / K / 54 | 0.57 | 0.45 | 53 | keep-both | Unanimous. |
| 81 | `pasq41-raadsr5` | pasq.41(b), raadsr.5 | 0.65 / 0.45 / K / 72 | 0.70 / 0.45 / K / 76 | 0.65 / 0.55 / K / 69 | 0.67 | 0.48 | 75 | keep-both | Unanimous. |
| 82 | `pasq32-raadsr63` | pasq.32(a), raadsr.63 | 0.65 / 0.45 / K / 79 | 0.70 / 0.45 / K / 77 | 0.65 / 0.60 / K / 73 | 0.67 | 0.50 | 81 | keep-both | Unanimous. |
| 83 | `pasq62-raadsr21` | pasq.62(b), raadsr.21 | 0.60 / 0.45 / K / 64 | 0.65 / 0.50 / D / 93 | 0.60 / 0.60 / K / 65 | 0.62 | 0.52 | 78 | keep-both | Two of three for keep-both (dissent: linguistic, drop-overlap). The dissent names no downstream loss the majority left unaddressed; the majority stands. |
| 84 | `pasq42-raadsr47` | pasq.42(a), raadsr.47 | 0.60 / 0.45 / K / 65 | 0.70 / 0.45 / K / 78 | 0.65 / 0.55 / K / 70 | 0.65 | 0.48 | 74 | keep-both | Unanimous. |
| 85 | `pasq48-raadsr22` | pasq.48(a), raadsr.22 | 0.70 / 0.50 / K / 82 | 0.70 / 0.50 / K / 81 | 0.65 / 0.60 / K / 74 | 0.68 | 0.53 | 87 | keep-both | Unanimous. |
| 86 | `pasq33-raadsr9` | pasq.33(a), raadsr.9 | 0.70 / 0.65 / D / 95 | 0.70 / 0.55 / D / 96 | 0.75 / 0.75 / D / 96 | 0.72 | 0.65 | 97 | drop-overlap | Unanimous. |
| 87 | `pasq33-raadsr37` | pasq.33(b), raadsr.37 | 0.30 / 0.55 / K / 46 | 0.35 / 0.50 / K / 28 | 0.30 / 0.50 / K / 17 | 0.32 | 0.52 | 30 | keep-both | Unanimous. |
| 88 | `pasq33-qcae29` | pasq.33(b), qcae.29 | 0.65 / 0.55 / K / 67 | 0.75 / 0.55 / K / 87 | 0.65 / 0.65 / D / 95 | 0.68 | 0.58 | 90 | keep-both | Two of three for keep-both (dissent: construct, drop-overlap). The construct member's dissent (drop) names a concrete loss: no pole of PASQ 33 denies QCAE 29, so a flag reads a coherent profile as inconsistent. The majority did not address it. Ruling: keep both, as the majority; the drop is left open for the owner. |
| 89 | `pasq35-qcae3` | pasq.35(a), qcae.3 | 0.75 / 0.70 / D / 94 | 0.75 / 0.55 / D / 97 | 0.70 / 0.60 / D / 94 | 0.73 | 0.62 | 96 | drop-overlap | Unanimous. |
| 90 | `raadsr_cover_gender-anima_gender_identity` | raadsr.cover.gender, anima_animus.gender_identity | 0.30 / 0.05 / M / 2 | 0.30 / 0.00 / M / 1 | 0.20 / 0.10 / M / 1 | 0.27 | 0.05 | 1 | merge | Unanimous. |
| 91 | `raadsr_cover_age-jyotish_birth_date` | raadsr.cover.age, jyotish.birth_date | 0.35 / 0.00 / M / 1 | 0.40 / 0.00 / M / 2 | 0.30 / 0.05 / M / 2 | 0.35 | 0.02 | 2 | merge | Unanimous. |
| 92 | `anima_orientation-soir_desire` | anima_animus.orientation, soir.[7..9] | 0.90 / 0.70 / D / 98 | 0.85 / 0.65 / D / 98 | 0.90 / 0.80 / D / 97 | 0.88 | 0.72 | 98 | drop-overlap | Unanimous. |
| 93 | `anima_presentation-aacs_self` | anima_animus.presentation, aacs.[1..6] | – / 0.45 / K / 92 | – / 0.45 / K / 92 | – / 0.50 / K / 92 | – | 0.47 | 93 | keep-both | Unanimous. |
| 94 | `qcae_cognitive-raadsr_social_relatedness` | qcae.[1..19], raadsr.[1..80] (flipped) | – / 0.55 / K / 93 | – / 0.50 / K / 91 | – / 0.55 / K / 93 | – | 0.53 | 94 | keep-both | Unanimous. |
| 95 | `paibor1-7` | paibor.1, paibor.7 (flipped) | 0.60 / 0.25 / K / 58 | 0.60 / 0.35 / K / 88 | – / 0.25 / K / 90 | 0.60 | 0.28 | 85 | keep-both | Unanimous. |
| 96 | `paibor13-21` | paibor.13, paibor.21 | 0.40 / 0.20 / K / 26 | 0.30 / 0.15 / K / 22 | – / 0.20 / K / 89 | 0.35 | 0.18 | 40 | keep-both | Unanimous. |
| 97 | `paibor22-24` | paibor.22, paibor.24 (flipped) | 0.60 / 0.25 / K / 59 | 0.65 / 0.35 / K / 89 | – / 0.25 / K / 91 | 0.62 | 0.28 | 88 | keep-both | Unanimous. |
| 98 | `paibor10-pasq47` | paibor.10, pasq.47(b) | 0.70 / 0.55 / D / 96 | 0.70 / 0.45 / K / 90 | – / 0.70 / D / 98 | 0.70 | 0.57 | 95 | drop-overlap | Two of three for drop-overlap (dissent: linguistic, keep-both). The dissent names no downstream loss the majority left unaddressed; the majority stands. |
