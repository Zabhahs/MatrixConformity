# Decisions council: clinical / construct position

Councilor: clinical and construct expert. Remit: whether each score means what its key says,
whether the borderline composite reflects the clinical constructs it names, and how the app
handles answers that disclose self-harm. Written independently of the other two positions.

Access marks: **repo** (read in this repository, with line numbers), **recall** (from knowledge
of the published work, not re-read here). Confidence: **high**, **medium**, **low**.

## 1. Overlap leftovers

### A. Split-response merges: keep both

Cognitive empathy (QCAE Perspective Taking / Online Simulation) and autistic social
relatedness are related but not the same construct. The project's cross-check exists to see
whether two instruments built on different theories agree (repo, `docs/OBJECTIVE.md:226-231`;
`docs/visualizer/clarity-and-scene.md:142`). The camouflaging rule in the insights engine reads
exactly a *disagreement* between them (repo, `docs/audit/overlap-council/resolution.md:53-55`).
A shared answer erases that signal for three items. RAADS-R also asks the period (now / before
16) in its own options, which a developmental history needs. **Keep both; close.**
Confidence: high.

### B. Psychometric-only merges: keep both

QCAE 21 and 23 differ in the affect caught ("worrying and panicky" against "nervous"); 24 and 25
differ in the medium and in "completely caught up" (repo, `docs/modules/qcae.md:74-82`). PASQ
22, 29 and 57 ask about grades, test scores and an intelligence frame; PASQ 30 and 52 ask about
social fatigue after activity against tiredness in general. The differences are small but real,
and the PASQ's key is unknown, so nothing is gained clinically. **Keep both; close.**
Confidence: medium.

### C. Contested keeps

| Group | Vote | Reason | Confidence |
|---|---|---|---|
| `qcae3-raadsr3` | keep | Poor monitoring of one's intrusiveness and repeated surprise at being told one was rude are the same pragmatic deficit seen from inside and from outside; a strong claim of the first with frequent surprise at the second is clinically informative (insight) | medium |
| `raadsr62-4` | drop | Both are RAADS-R Language items about prosody; a usual normal tone with occasional unnoticed volume errors is the common presentation, not an inconsistency | high |
| `pasq52-raadsr69` | drop | Withdrawal when tired is near-universal; a preference for solitude "as much as I can" is a trait. Flagging (b) with "never" pathologises the ordinary answer | high |
| `pasq62-raadsr21` | drop | Performance anxiety before public speaking is the most common social fear in the general population (recall: Stein, Walker & Forde 1996, *Arch. Gen. Psychiatry* 53(2), 169-174); RAADS-R 21 is about following multi-party conversation | high |
| `pasq33-qcae29` | drop | A logical, detail-oriented self-description does not deny being an understanding friend; the construct member's reason holds (repo, `docs/audit/overlap-council/resolution.md:79`) | high |

### D. `paibor10-pasq47`: drop stands

Anger *control* (regulation, PAI-BOR feature 10, repo `docs/modules/borderline.md:153`) and
anger *threshold* ("easily angered") are separable facets; DSM criterion 8 names both
("inappropriate, intense anger or difficulty controlling anger", repo :66), which is why the
`dcs` block has two items for it (repo, `docs/instruments/borderline-and-pas.md:111-112`).
Confidence: high.

### E. Relation corrections: ratify

The five pairs are compatible statements (repo, `docs/audit/overlap-council/resolution.md:130-139`).
Confidence: high.

### F. PASQ 57: school years

"I have had ... A's and B's in school subjects" is a history of school attainment (repo,
`modules/consistency/registry/items.json`, PASQ 57). Confidence: high.

## 2. TMF, AACS, routing, polarity

- **TMF 7-point:** accept. It separates sexual-orientation groups that the BSRI does not (repo,
  `docs/instruments/jungian.md:58`), which matters because routing steps 1 and 3 act on gay,
  lesbian and bisexual subjects (repo, `docs/modules/anima-animus.md:46-48`). Confidence: high.
- **Neutral band:** 3.5-4.5 raw. Clinically there is no norm for "neither"; the band should be
  the region a respondent would describe as "neither masculine nor feminine", which on a 1-7
  bipolar scale is the middle category. Confidence: medium.
- **AACS:** not adopted (no items, one study). **Agency/communion:** no; McKenzie's proposal
  (repo, `docs/research/anima-animus-routing.md:967-970`) is a theoretical reframing without an
  instrument the project can administer. Confidence: high.
- **C1 and C2:** the owner ruled on 2026-12-10 (repo, `docs/research/anima-animus-routing.md:800-809`)
  and the module implements it (repo, `docs/modules/anima-animus.md:44-52`). No clinical reason
  to reopen. Ratify. Confidence: high.
- **Conscious position:** self-rated. In clinical practice the subject's own account of their
  gender position is primary; an observer's view is collateral information. Confidence: medium.

## 3. Formulas and the self-harm response

### SOI-R

Average, 9-point by default (manual, repo `docs/modules/soi-r.md:35-47`). The author advises
dimensional analysis and no cut-off (repo, :68-70); an average on 1-9 reads as "how often /
how much" directly. Confidence: high.

### Borderline coordinate

The coordinate should rest on the clinical criteria first and the psychoanalytic frame second:

- **DSM-5-TR criteria vector, 0.30.** The nine criteria are the most widely validated
  description of the disorder (repo, `docs/modules/borderline.md:50-70`).
- **AMPD (Section III), 0.20.** Level of personality functioning is the dimensional severity
  the DSM's alternative model and ICD-11 both rest on (repo, :72-80; Weekers et al. 2019 and
  Krueger et al. 2012, recall).
- **PAI-BOR features, 0.20,** weighted by network centrality: the module says the central
  features carry the most weight in the coordinate (repo, `docs/modules/borderline.md:200-202`).
  Central in the high-BPD group: loneliness (12, reversed), reckless (23), too impulsive (21),
  intense moods (4); in the low-BPD and full sample: chronic emptiness (5), intense moods (4),
  sudden mood shifts (1), happy person (14, reversed) (repo, :136-143). Weight 2.0 for these
  seven, 1.0 for the rest, until the node-strength values are transcribed.
- **ICD-11 severity, 0.10** (PDS-ICD-11).
- **Bollas, 0.10.** The essay is the project's frame (repo, `docs/OBJECTIVE.md:105-109`) but
  the scale is a draft (repo, `docs/instruments/borderline-and-pas.md:354-360`).
- **Feeds, 0.10.** Only feeds that carry a borderline direction. The RAADS-R feeds are a
  *differential* (autistic overlap that can look like relational instability; repo,
  `docs/modules/borderline.md:181-182`) and must not raise the coordinate; they belong in
  `borderline.states.autistic_overlap`. The Jyotish feeds are timing windows (repo, :186-187),
  not severity.

CPTSD stays out of the coordinate and in `borderline.cptsd.*` and `borderline.states.cptsd`: the
module keeps it "as separate dimensions" (repo, `docs/OBJECTIVE.md:147-149`). Range 0-1.
Confidence: medium (structure), low (weights).

### Fidelity formula

No clinical objection; ratify. Confidence: medium.

### Response to positive answers on `dcs.5a` and `dcs.5b`

These two items ask about deliberate self-harm and about suicidal thoughts, threats or attempts
over two years (repo, `modules/instruments/borderline_pas.json`, items 8-9). Any instrument that
asks this is, in clinical and research use, paired with a response to a positive answer: the
C-SSRS screen version routes positive answers to a next step (Posner et al. 2011, *Am. J.
Psychiatry* 168(12), 1266-1277, recall); positive responses to PHQ-9 item 9 predict later
attempts (Simon et al. 2013, *Psychiatr. Serv.* 64(12), 1195-1202, recall). Asking does not
increase ideation (Dazzi et al. 2014, recall), so the items themselves can stay.

My recommendation, as a parameterised default the owner can change:

- **Action `support_card`:** after any answer above "Never" on either item, before the next
  question, show one plain card that names that support is available now and lists the crisis
  line for the account's country, with an international directory as fallback. The exam
  continues when the subject chooses. Shown once per session.
- **Options the owner can choose instead:** `none` (score only) and `support_card_and_pause`
  (the exam is paused until the subject chooses to continue or stop).
- **Scoring is unchanged** and the card shows no score, so the owner's no-scores rule holds
  (wave brief).
- **Threshold** 1 (Rarely) on the 0-4 scale. Any endorsement is the clinical convention for
  these items; a higher threshold would miss "rarely" ideation, which is the commonest
  positive answer.

Proposed card text (plain, no score, no legal wording): "Thank you for answering. If you are
thinking about hurting yourself or ending your life, you don't have to deal with it alone.
You can talk to someone now:" followed by the country's line. Example entries for the table,
to be checked when the table is filled: United States and Canada, call or text 988; United
Kingdom and Ireland, Samaritans 116 123; Australia, Lifeline 13 11 14; elsewhere, the
directory at findahelpline.com.

Confidence: high that a response should be available and parameterised; the choice among the
three actions is the owner's.

## 4. Key names

| Key | Vote | Reason | Confidence |
|---|---|---|---|
| `borderline.cptsd.*` | `ptsd`, `affect_dysregulation`, `negative_self_concept`, `disturbed_relationships`, `impairment` | The ITQ's own subscale names (Cloitre et al. 2018, *Acta Psychiatr. Scand.* 138(6), 536-546, recall; repo `docs/instruments/borderline-and-pas.md:66`); ICD-11 uses "disturbances in self-organisation: affect dysregulation, negative self-concept, disturbances in relationships". The clarity proposal's `affect_regulation` names the capacity, not the problem | high |
| `borderline.icd11.*` | `severity`, `pattern.1-9`, `pattern.count`, `pattern.score` | The Borderline pattern is a qualifier made of nine descriptors (repo, `docs/modules/borderline.md:94-105`); one key per descriptor plus a count and a mean | high |
| `borderline.ampd.*` | ratify the seven | The Section III names (repo, `docs/modules/borderline.md:77-80`) | high |
| `borderline.states.*` | ratify the seven | The examples the module lists (repo, :203-204) | high |
| `borderline.features.*` | ratify 1-24 | The paper's numbering (repo, :146-155) | high |
| `borderline.bollas.*` | no clinical view; either slug set | — | — |
| `pas.normal_level`, `pas.digit_symbol`, `qcae.split` | defer to the psychometric position | — | — |
| `qcae.split` sign | cognitive minus affective | Matches OBJECTIVE's reading: "high cognitive with low affective" first (repo, `docs/OBJECTIVE.md:227`) | high |
| `journal.*`, `consistency.*` | the producing modules' names | — | high |

## 5. OBJECTIVE.md against module documents

- **Bollas: nine constructs.** Catastrophe affinity ("the unconsciously devoted victim") and
  retreat and return are in the module (repo, `docs/modules/borderline.md:47-48`) and are
  distinct from the vertiginous self (thrill at the edge) and from fullness/emptiness. OBJECTIVE
  lists seven (repo, `docs/OBJECTIVE.md:110-123`). Amend OBJECTIVE. Confidence: medium (the
  two are the module's readings of the essay; the essay itself is not in the repository).
- **RAADS-R "structure" subscale:** RAADS-R has four subscales, none called structure (repo,
  `docs/modules/raads-r.md:146-150`). "Structure" fits Circumscribed Interests (restricted,
  repetitive, ordered interests). Confidence: high.
- **QCAE split:** module wins (normalised gap). Confidence: high.
- **Anima axes:** no clinical view.
