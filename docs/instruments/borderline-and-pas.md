# Instruments: Borderline Constructs and PAS Basic / Contact Levels

Survey, verdicts, drafted items and validation status for the instrument gaps that
`docs/modules/consistency.md` §1 and §10 and `docs/index/dimensions.md` §6 record for the
Borderline and PAS modules:

| Gap | What is missing | Section |
|---|---|---|
| 4 | PAI-BOR item text; the DSM-5-TR, AMPD, ICD-11, CPTSD and Bollas constructs of `docs/modules/borderline.md` have no feed | §2 |
| 5 | PASQ Basic level (`pasqbques.js` skipped by `tools/pasf_kb.py`) | §3 |
| 6 | PASQ Contact level (not developed by PASF) | §4 |
| 7 | Other inputs with no instrument (`docs/index/dimensions.md` §6) | §5 |

Gaps 1 to 3 (AACS, the anima / animus stage item bank, SL-TDI) are covered elsewhere.

The machine-readable form of every drafted item is `modules/instruments/borderline_pas.json`:
one entry per item (id, construct, text, response scale, anchors, keyed direction, subscale,
profile key, status `draft`), one entry per block (verdict, profile keys, scoring formula), and
one entry per source (citation, access, licence).

## 1. Conventions

**Access** follows the Symbol Lexicon (`docs/modules/symbols.md:89-90`): `full text` (read in
this project), `quotation` (read as quoted in another source opened here, including this
repository's own documents), `search result` (seen in a search listing or abstract), `recall`
(stated from knowledge of the work, not re-read here). Licence statements marked `recall` could
not be checked against the publisher's or distributor's own page, because those hosts were not
reachable from this session (§7).

**Response scales used by the drafted items**

| Scale id | Points | Anchors | Time frame |
|---|---|---|---|
| `freq5_2y` | 0-4 | 0 Never · 1 Rarely · 2 Sometimes · 3 Often · 4 Very often | the past two years (the ICD-11 persistence window, `docs/modules/borderline.md:80`) |
| `agree5` | 1-5 | 1 Strongly disagree · 2 Disagree · 3 Neither agree nor disagree · 4 Agree · 5 Strongly agree | in general, as an adult |
| `qcae4` | 1-4 | 1 Strongly disagree · 2 Slightly disagree · 3 Slightly agree · 4 Strongly agree (QCAE's anchors, `docs/modules/qcae.md:34`) | in general |

**Keying:** `+` means agreement or frequency raises the score; `-` means the item is reversed
before scoring (`agree5`: 6 − x; `qcae4`: 5 − x).

**Profile keys:** the module documents name some keys only as wildcards
(`borderline.bollas.*`, `borderline.icd11.*`). Where a drafted block needs a member of a
wildcard, the member name is a proposed slug taken from the construct's name in the module
document, and is marked proposed. Keys that the module documents do not name at all
(`pas.<dim>.compensation_state`, `pas.contact_stability`, `qcae.perspective_taking_stability`)
are marked proposed in the same way.

## 2. Gap 4: PAI-BOR and the Borderline constructs

### 2.1 Extant instruments surveyed

| Instrument | Items, format, subscales | Validation (citation, sample, reliability, validity) | Licence and availability of item text | Access |
|---|---|---|---|---|
| **PAI-BOR** (Morey, 1991) | 24 items, 4-point (False, Slightly True, Mainly True, Very True: recall); total plus Affective Instability, Identity Disturbance, Negative Relationships, Self-Harm (6 items each) | Southward & Cheavens (2018): N = 4,386; total ≥ 38 against a structured interview (n = 229) gave sensitivity 88.0%, specificity 88.4%, AUC .95; network centrality of the 24 features (`docs/modules/borderline.md:117-133`) | Proprietary; sold by PAR (Psychological Assessment Resources). Item text not publicly released; the paper prints feature labels only (`docs/modules/borderline.md:146`) | quotation (repository); publisher: recall |
| **MSI-BPD** (Zanarini et al., 2003) | 10 yes/no items, one per DSM criterion and two for criterion 9 (paranoia, dissociation); total 0-10; cut-off 7 | Original: sensitivity .81, specificity .85 at ≥ 7; .87 / .90 under age 30; .90 / .93 under age 25 (as reported by Mirkovic et al., 2020). Mirkovic et al. (2020), French adolescents, 84 BPD patients plus controls: one factor, α = .87. Dias & Natividade (2024), Brazil: one factor, 2-week retest ICC = .802 (n = 90), sensitivity .88 / specificity .65 at ≥ 7 | Item text printed in open-access validation papers (Mirkovic et al., 2020, Table 1; article CC BY 4.0). No licence statement for the instrument itself was found in the sources opened | full text (validation papers); original: quotation |
| **BSL-23** (Bohus et al., 2009) | 23 items, 0 (none) to 4 (very strong), past week; one factor; optional behaviour supplement | Original German samples: α = .97 (N = 379), .94 (N = 147), .96 (N = 35); retest r = .82; discriminates BPD from other disorders (mean effect size 1.13). Nicastro et al. (2016), French, N = 265: α = .94, retest r = .841 | Distributed free by its authors with copyright retained (recall) | full text (Nicastro et al., 2016); original: quotation |
| **FFBI** (Mullins-Sweatt et al., 2012) and **FFBI-SF** (DeShong et al., 2016) | FFBI 120 items, 12 facets built as maladaptive variants of five-factor traits; FFBI-SF 48 items (4 per facet), 5-point (recall) | Facet and total convergence with BPD interview and self-report measures (recall). The FFBI-SF is in current use (OSF preregistrations seen) | Free for research from the authors (recall) | search result (FFBI-SF); recall |
| **PDQ-4 BPD scale** (Hyler, 1994) | 9 true / false items, one per criterion | High sensitivity, low specificity as a screen (recall) | Copyrighted by the author; use by permission (recall) | recall |
| **SCID-5-SPQ** BPD items (First et al., 2016) | Yes / no screening questions for the SCID-5-PD interview (BPD set: recall 15) | Screening companion to the SCID-5-PD interview (recall) | Proprietary; sold and licensed by American Psychiatric Association Publishing | recall |
| **Borderline Personality Inventory** (Leichsenring, 1999) | 53 true / false items; scales Identity Diffusion, Primitive Defences, Impaired Reality Testing, Fear of Closeness; 20-item cut-off scale; built on Kernberg's borderline personality organization | Original German clinical and non-clinical samples (recall) | German test published by Hogrefe (recall); English wording printed in the 1999 article (recall) | recall |
| **LPFS-BF 2.0** (Weekers et al., 2019) | 12 items, 4-point (format: recall); self-functioning and interpersonal functioning (identity, self-direction, empathy, intimacy) | Two-factor structure; severity benchmarks published (Polish adults, PMC11816430, title seen); measurement invariance in Norwegian clinical sample (PMC12257444, title seen) | Free for clinical and research use (recall) | search result |
| **PID-5** and **PID-5-BF** (Krueger et al., 2012) | PID-5 220 items, 25 facets, 5 domains; PID-5-BF 25 items, 5 per domain (Negative Affectivity, Detachment, Antagonism, Disinhibition, Psychoticism), 0-3 | Many validations, including the brief form in community and clinical samples (titles seen: PMC9429596, PMC7890813, PMC13672673). PID5BF+M (Bach et al., 2020) adds the ICD-11 Anankastia domain | Copyright American Psychiatric Association; APA's online-measures page permits reproduction without permission by researchers and by clinicians for their patients (recall; psychiatry.org not reachable) | search result |
| **PDS-ICD-11** (Bach et al., 2021) | 14 items; ICD-11 personality disorder severity (recall) | Used across 35 countries alongside LPFS-BF 2.0 (OSF preregistration abstract) | Free (recall) | search result |
| **SASPD** (Olajide et al., 2018) | 9 items, 0-3; ICD-11 severity | Original UK samples (recall) | Item text published in the article (recall) | recall |
| **PiCD** (Oltmanns & Widiger, 2018) | 60 items; ICD-11 trait domains | PMC5930359 (title seen) | Free for research (recall) | search result |
| **ITQ** (Cloitre et al., 2018) | 18 items: 6 PTSD, 6 Disturbances in Self-Organization (affect dysregulation, negative self-concept, disturbed relationships, 2 each), 6 functional impairment; 0 Not at all to 4 Extremely (recall) | Many national validations (titles seen: Danish against clinician interview, PMC8128127; Dari, PMC9848235) | Free for clinical and research use, distributed by the authors (recall) | quotation (item count, OSF abstract); recall |
| **Bollas constructs** | No published instrument found | — | — | — |

### 2.2 Verdicts

| Construct block | Profile keys | Verdict | Instrument(s) and licence |
|---|---|---|---|
| 24-feature network | `borderline.features.*` | **Adopt extant.** The feature vector, the centrality weights and the ≥ 38 cut-off are properties of the PAI-BOR items; they do not transfer to another scale | PAI-BOR, under a PAR licence. No project items are drafted for the 24 labels: writing an item for each label would rebuild a proprietary scale from its publisher's item content |
| DSM-5-TR criteria 1-9 and count | `borderline.dsm.1` … `.9`, `borderline.dsm.count` | **Adopt extant plus a short project supplement.** MSI-BPD gives presence per criterion and the count; it does not give the per-criterion severity the module scores (`docs/modules/borderline.md:58-59`) | MSI-BPD (item text published; licence as in §2.1) plus `dcs` (18 items, §2.3) |
| AMPD (Section III) | `borderline.ampd.identity`, `.self_direction`, `.empathy`, `.intimacy`, `.negative_affectivity`, `.antagonism`, `.disinhibition` (proposed members of `borderline.ampd.*`) | **Adopt extant.** | LPFS-BF 2.0 (Criterion A, free) and PID-5-BF (Criterion B, APA permission statement). QCAE's declared feed (`qcae.contagion_vs_perspective`) still informs empathy and intimacy |
| ICD-11 severity and Borderline pattern | `borderline.icd11.severity`, `borderline.icd11.pattern.1` … `.9`, `.pattern.count` (proposed) | **Adopt extant plus a short project supplement.** Seven of the nine descriptors match the DSM criteria; descriptors 4 (rash action under high negative affect) and 9 (psychotic-like features under arousal) differ | PDS-ICD-11 for severity (free); `dcs` for descriptors 1-3 and 5-8; `icd11bp` (4 items, §2.4) for descriptors 4 and 9 |
| ICD-11 Complex PTSD | `borderline.cptsd.ptsd`, `.affect_dysregulation`, `.negative_self_concept`, `.disturbed_relationships`, `.impairment` (proposed) | **Adopt extant.** | ITQ (free). Its PTSD score also feeds `borderline.states.ptsd` |
| Bollas constructs (nine) | `borderline.bollas.*` | **Generate a new short instrument.** | `bollas`, 18 items (§2.5) |

### 2.3 DSM-5-TR Criterion Severity supplement (`dcs`)

Two items per criterion, written to the criterion text in `docs/modules/borderline.md:45-56`.
Response scale `freq5_2y`. Instruction: "Over the past two years, how often has this been true
of you?"

**Scoring.** `borderline.dsm.k` = (item *k*a + item *k*b) / 8, range 0-1.
`borderline.dsm.count` = number of criteria with `borderline.dsm.k` ≥ 0.5 (proposed threshold:
both items at Sometimes or above on average). The MSI-BPD yes-count (0-10) is stored beside it.
The declared feeds on criterion 4 (`soir.behavior`, `soir.desire_behavior_gap`) combine with
`borderline.dsm.4` under the feed states of `docs/modules/borderline.md` §7; no weight is set
here.

#### Items: `dcs` (18 items)

| ID | Item | Key | Subscale | Profile key | Meant to capture |
|---|---|---|---|---|---|
| `dcs.1a` | When I thought someone close to me might leave, I did desperate things to keep them. | + | criterion_1 | `borderline.dsm.1` | The 'frantic efforts' of criterion 1: behaviour aimed at preventing a real or imagined departure. |
| `dcs.1b` | The thought of being left by someone I depend on filled me with panic. | + | criterion_1 | `borderline.dsm.1` | The fear that drives criterion 1, apart from what is done about it. |
| `dcs.2a` | My view of someone close to me swung between thinking they were wonderful and thinking they were awful. | + | criterion_2 | `borderline.dsm.2` | The alternation between idealisation and devaluation named in criterion 2. |
| `dcs.2b` | My close relationships went through intense ups and downs. | + | criterion_2 | `borderline.dsm.2` | The instability and intensity of relationships in criterion 2. |
| `dcs.3a` | My sense of who I am changed sharply from one period to the next. | + | criterion_3 | `borderline.dsm.3` | Markedly unstable self-image (criterion 3). |
| `dcs.3b` | I was unsure what I really valued or wanted from my life. | + | criterion_3 | `borderline.dsm.3` | Unstable sense of self as goals and values (criterion 3). |
| `dcs.4a` | I acted on impulse in ways that harmed me, for example with money, sex, alcohol or drugs, driving, or eating. | + | criterion_4 | `borderline.dsm.4` | Impulsivity across the areas criterion 4 lists; the sex area is also fed by soir.behavior. |
| `dcs.4b` | I did things on the spur of the moment that I regretted soon after. | + | criterion_4 | `borderline.dsm.4` | Impulsive action with cost, apart from the area. |
| `dcs.5a` | I hurt myself on purpose when I was upset. | + | criterion_5 | `borderline.dsm.5` | Self-mutilating behaviour (criterion 5). |
| `dcs.5b` | I thought about, threatened or attempted ending my life. | + | criterion_5 | `borderline.dsm.5` | Suicidal ideation, threats, gestures or behaviour (criterion 5). |
| `dcs.6a` | My mood changed sharply within a few hours in reaction to what was happening around me. | + | criterion_6 | `borderline.dsm.6` | Marked reactivity of mood (criterion 6). |
| `dcs.6b` | I had spells of intense sadness, irritability or anxiety that lasted hours rather than days. | + | criterion_6 | `borderline.dsm.6` | The episodic dysphoria lasting a few hours that criterion 6 describes. |
| `dcs.7a` | I felt empty inside. | + | criterion_7 | `borderline.dsm.7` | Feelings of emptiness (criterion 7). |
| `dcs.7b` | I felt a hollowness that nothing seemed to fill. | + | criterion_7 | `borderline.dsm.7` | The chronic, unfillable quality of criterion 7. |
| `dcs.8a` | My anger was stronger than the situation called for. | + | criterion_8 | `borderline.dsm.8` | Inappropriate intensity of anger (criterion 8). |
| `dcs.8b` | I had trouble controlling my temper. | + | criterion_8 | `borderline.dsm.8` | Difficulty controlling anger (criterion 8). |
| `dcs.9a` | When I was under stress, I became suspicious that people were against me. | + | criterion_9 | `borderline.dsm.9` | Transient, stress-related paranoid ideation (criterion 9). |
| `dcs.9b` | When I was under stress, I felt unreal, cut off from myself, or as if things around me were not real. | + | criterion_9 | `borderline.dsm.9` | Severe dissociative symptoms under stress (criterion 9). |

### 2.4 ICD-11 Borderline pattern supplement (`icd11bp`)

Response scale `freq5_2y`.

**Scoring.** `borderline.icd11.pattern.k` = `borderline.dsm.k` for k = 1, 2, 3, 5, 6, 7, 8.
`borderline.icd11.pattern.4` = (`icd11bp.1` + `icd11bp.2`) / 8.
`borderline.icd11.pattern.9` = (`dcs.9a` + `dcs.9b` + `icd11bp.3` + `icd11bp.4`) / 16.
`borderline.icd11.pattern.count` = number of descriptors ≥ 0.5.
`borderline.icd11.severity` = the PDS-ICD-11 total as its authors score it.

#### Items: `icd11bp` (4 items)

| ID | Item | Key | Subscale | Profile key | Meant to capture |
|---|---|---|---|---|---|
| `icd11bp.1` | When I was very upset, I acted before I thought. | + | descriptor_4 | `borderline.icd11.pattern.4` | Descriptor 4: a tendency to act rashly in states of high negative affect (acting, not impulsivity in general). |
| `icd11bp.2` | Things I did in moments of intense distress caused me serious problems later. | + | descriptor_4 | `borderline.icd11.pattern.4` | Descriptor 4: the potentially self-damaging consequence of rash action under negative affect. |
| `icd11bp.3` | When my feelings were running very high, I heard, saw or sensed things that other people did not. | + | descriptor_9 | `borderline.icd11.pattern.9` | Descriptor 9: psychotic-like features in situations of high affective arousal, which the DSM criterion does not name. |
| `icd11bp.4` | When my feelings were running very high, I became convinced of things about people that I later realised were not true. | + | descriptor_9 | `borderline.icd11.pattern.9` | Descriptor 9: transient, arousal-bound beliefs that resolve when arousal falls. |

### 2.5 Borderline Desire Scale (`bollas`)

Two items per construct, written to the construct descriptions in
`docs/modules/borderline.md:27-37`. Response scale `agree5`. Two items are reversed
(`bollas.2`, `bollas.14`) so that the scale is not answered by agreement alone.

**Scoring.** Reverse `-` items (6 − x). `borderline.bollas.<construct>` = (mean of its two
items − 1) / 4, range 0-1. `borderline.bollas.total` = mean of the nine construct scores.
Construct slugs (proposed): `turbulence`, `borderline_objects`, `widening_gyre`,
`merger_through_affliction`, `fullness_emptiness`, `screen_objects`, `vertiginous_self`,
`catastrophe_affinity`, `retreat_and_return`.

#### Items: `bollas` (18 items)

| ID | Item | Key | Subscale | Profile key | Meant to capture |
|---|---|---|---|---|---|
| `bollas.1` | When things are calm between me and the people close to me, I find myself stirring something up. | + | turbulence | `borderline.bollas.turbulence` | Turmoil sought in place of the object: calm is disturbed rather than kept. |
| `bollas.2` | I am content when my relationships are quiet and uneventful. | - | turbulence | `borderline.bollas.turbulence` | Reverse pole: ordinary calm is tolerated and enough. |
| `bollas.3` | There is a grievance or cause I can return to whenever I want to feel something strongly. | + | borderline_objects | `borderline.bollas.borderline_objects` | An object on the border of inside and outside that can be conjured at will to escalate feeling. |
| `bollas.4` | Thinking about one particular person can set off intense feelings in me at any moment, even when they are nowhere near. | + | borderline_objects | `borderline.bollas.borderline_objects` | A partner held as a borderline object, available inside whatever the outer situation. |
| `bollas.5` | Once something upsets me, I go over it again and again in my head without getting anywhere. | + | widening_gyre | `borderline.bollas.widening_gyre` | 'Thinking and thinking and thinking again about x' without resolution. |
| `bollas.6` | When I talk about something that upset me, I keep going even when I can see the listener is overwhelmed. | + | widening_gyre | `borderline.bollas.widening_gyre` | Talk that floods the self and overwhelms the listener. |
| `bollas.7` | I feel closest to someone after we have been through an upset together. | + | merger_through_affliction | `borderline.bollas.merger_through_affliction` | Closeness reached through shared turbulence: 'breaking bread in the communion of turbulence'. |
| `bollas.8` | I sometimes find that I have made someone close to me as upset as I am. | + | merger_through_affliction | `borderline.bollas.merger_through_affliction` | Bringing about distress in the other as the route to merger. |
| `bollas.9` | After a stretch of intense feeling, I am left feeling hollow. | + | fullness_emptiness | `borderline.bollas.fullness_emptiness` | Emptiness as the absence of the turbulent object once it has passed. |
| `bollas.10` | I swing between being flooded with feeling and feeling nothing at all. | + | fullness_emptiness | `borderline.bollas.fullness_emptiness` | The cycle of being stirred up and then abandoned. |
| `bollas.11` | I prefer to settle things with people through clear agreements rather than through feelings. | + | screen_objects | `borderline.bollas.screen_objects` | Conflict managed by agreements and assurances, outside the primary object. |
| `bollas.12` | In some of my relationships I say the right things while feeling very little. | + | screen_objects | `borderline.bollas.screen_objects` | The affectless, contractual false self. |
| `bollas.13` | I feel most alive when things are close to falling apart. | + | vertiginous_self | `borderline.bollas.vertiginous_self` | 'The catastrophic feels enlivening.' |
| `bollas.14` | I prefer a life that is calm and predictable. | - | vertiginous_self | `borderline.bollas.vertiginous_self` | Reverse pole: no pull toward the edge. |
| `bollas.15` | I am drawn to people and situations in crisis. | + | catastrophe_affinity | `borderline.bollas.catastrophe_affinity` | The pull toward disaster and victim work. |
| `bollas.16` | I tend to end up as the one who is hurt or wronged. | + | catastrophe_affinity | `borderline.bollas.catastrophe_affinity` | The 'unconsciously devoted victim'. |
| `bollas.17` | After an emotional storm, I withdraw from everyone until I have recovered. | + | retreat_and_return | `borderline.bollas.retreat_and_return` | Withdrawal into isolation to recover. |
| `bollas.18` | After I have pulled away to recover, I go back to the same person or situation that upset me. | + | retreat_and_return | `borderline.bollas.retreat_and_return` | Return to the object of desire after the retreat. |

## 3. Gap 5: PASQ Basic level

### 3.1 Fetch

`https://www.pasf.org/pasq/pasqbques.js` was fetched on 2026-12-10 (HTTP 200, 14,875 bytes),
with its driver `pasqblev.js` (10,596 bytes) and the page `pasqb.htm` (3,089 bytes). The files
are in the session scratchpad, `/tmp/claude-0/s/067666732709/scratchpad/pasq_basic/`, and not
in the repository or the knowledgebase. SHA-256:

| File | SHA-256 |
|---|---|
| `pasqbques.js` | `a07dd1ed4f45573f335ee4736e50cf96e3ab3a60fad6892e01d7cd2bb8779a03` |
| `pasqblev.js` | `f3bbed003bbf1df70810d040423c99bf22e6c416d746ca422194b522038b33fd` |
| `pasqb.htm` | `30b2f6cddba253fbfee2d81470fad7eb44517f485fe119cdb75105d676c4b50d` |

### 3.2 What the file holds

| Property | Value |
|---|---|
| Items per respondent | 36 (`totques = 36`; the driver shows "n (of 36)") |
| Distinct stems in the file | 72: each of the 36 positions has two versions, chosen by the respondent's primitive pole on its dimension |
| Dimension per position | Positions 1-2, 7-8, 13-14, 19-20, 25-26, 31-32 read E-I (`d1` = E or I); 3-4, 9-10, … 33-34 read R-F (`d2` = R or F); 5-6, 11-12, … 35-36 read A-U (`d3` = A or U). 12 items per dimension |
| Input required first | The three primitive poles (`pasqb.htm` asks for the "Intellectual", "Procedural" and "Social" dimensions before it starts) |
| Format | Two options (a) / (b), shown in random order and recorded in their natural order |
| Scoring | Server-side: answers are posted to `iairesultb.php`. The key is not in the files |
| Page status note | "This Indirect Assessment Inventory is under development and being refined" (`knowledgebase/pasf/pasq/index.htm.md`); "Scoring Algorithm Version 2.0. February 2026" |
| Licence | Copyright 2006-2026 Personality Assessment System Foundation (`knowledgebase/pasf/copyright.htm.md`). The GNU GPL grant on that page covers the Formula Calculator code only; no licence for reuse of the questionnaire text is stated |
| Published reliability or validity | None found. PASF's own summary: "Questionnaire measures have been tried, none of which are satisfactory. They violate the basic assumption of the theory, which may be why they do not work well." (`knowledgebase/pasf/summary.htm.md:185`) |

**Key, read from the wording (proposed).** In most of the 72 stems, option (a) describes the
primitive tendency left as it is and option (b) describes its opposite acquired (for an R
stem, (a) not noticing another's feelings, (b) disliking having missed them; for a U stem,
(a) making social mistakes, (b) being good socially). In a few the direction is not clear from
the wording alone (I1, U11, U23, U29, A17, where the letter is the primitive pole and the
number the position). The proposed key is (a) → uncompensated, (b) → compensated, for every
item. This matches
the driver's note that answers are recorded in a fixed "natural" order. It is an inference, to
be confirmed against PASF's key.

**Scoring onto the profile keys (proposed).** Per dimension, *b* = number of (b) answers out
of 12. `pas.<dim>.compensation`: *b* 0-2 → u+; 3-5 → u; 6 → o (PASF's notation for "not
quite compensated", `knowledgebase/pasf/symbols.php.md:304`; `docs/modules/pas.md:324` lists
only u+, u, c, c+); 7-9 → c; 10-12 → c+.

### 3.3 Verdict

**Adopt extant plus a short project supplement.** The PASQ Basic level is the only Basic-level
inventory written to the PAS model, and its full text is now in hand. Adopting it needs three
things from PASF: permission to present the item text inside this system (the text is PASF
copyright with no reuse licence), the scoring key behind `iairesultb.php` (or confirmation of
the proposed key above), and any thresholds of its Version 2.0 algorithm. The supplement
(`pasqbs`) reads what the PASQ does not: whether a compensation is held as suppressed or
repressed (`docs/OBJECTIVE.md:63-64`; `docs/modules/pas.md:28`).

### 3.4 Compensation-state supplement (`pasqbs`)

Four items per dimension: two for awareness of the compensation as acquired (the original
tendency "not completely lost to awareness", suppressed) and two for defended tension
(conflict "below the individual's awareness" with tension and anxiety that persist, repressed;
`knowledgebase/pasf/nontech.htm.md:165-167`). Each item is filled with `{natural}` and
`{acquired}` text for the subject's primitive pole. Response scale `agree5`.

| Dimension | Pole | `{natural}` | `{acquired}` |
|---|---|---|---|
| E-I | E | outgoing and caught up in what is going on around me | quiet, self-contained and inward |
| E-I | I | self-contained and absorbed in my own thoughts | outgoing and caught up in what is going on around me |
| R-F | R | steady, literal and fixed on the task in front of me | sensitive to feelings and to everything going on around me |
| R-F | F | sensitive to feelings and easily drawn by everything going on around me | steady, controlled and fixed on the task in front of me |
| A-U | A | at ease taking on whatever social role a situation calls for | the same person with everyone, whatever the situation |
| A-U | U | the same person with everyone, whatever the situation | at ease taking on whatever social role a situation calls for |

The fills paraphrase the PASF definitions of the poles (E perceptual and environment-dependent,
I ideational and self-sufficient; R regulated-literal, F flexible-sensitive; A role adaptive,
U role uniform; `knowledgebase/pasf/model1.php.md`, `symbols.php.md:11`).

**Scoring.** Per dimension: awareness Aw = (mean of the two `awareness` items − 1) / 4;
defended tension T = (mean of the two `defended_tension` items − 1) / 4.
`pas.<dim>.compensation_state` (proposed key) = `none` if `pas.<dim>.compensation` is u or u+;
otherwise `repressed` if Aw < 0.5 and T ≥ 0.5, else `suppressed`.

#### Items: `pasqbs` (12 items)

| ID | Item | Key | Subscale | Profile key | Meant to capture |
|---|---|---|---|---|---|
| `pasqbs.1` | I know that I had to learn to be {acquired}; it did not come naturally to me. | + | ei.awareness | `pas.ei.compensation_state` | Insight into the compensation as acquired: the original tendency is not lost to awareness (suppressed). |
| `pasqbs.2` | I can still feel the pull to be {natural}, even when I act otherwise. | + | ei.awareness | `pas.ei.compensation_state` | The primitive tendency still felt from inside, held down rather than out of awareness. |
| `pasqbs.3` | When I am being {acquired}, I feel a strain that I cannot explain. | + | ei.defended_tension | `pas.ei.compensation_state` | Tension whose source the person cannot see: the mark of repressed compensation. |
| `pasqbs.4` | People who are openly {natural} irritate me more than I can account for. | + | ei.defended_tension | `pas.ei.compensation_state` | Defensive rejection of one's own primitive pattern seen in others. |
| `pasqbs.5` | I know that I had to learn to be {acquired}; it did not come naturally to me. | + | rf.awareness | `pas.rf.compensation_state` | Insight into the compensation as acquired: the original tendency is not lost to awareness (suppressed). |
| `pasqbs.6` | I can still feel the pull to be {natural}, even when I act otherwise. | + | rf.awareness | `pas.rf.compensation_state` | The primitive tendency still felt from inside, held down rather than out of awareness. |
| `pasqbs.7` | When I am being {acquired}, I feel a strain that I cannot explain. | + | rf.defended_tension | `pas.rf.compensation_state` | Tension whose source the person cannot see: the mark of repressed compensation. |
| `pasqbs.8` | People who are openly {natural} irritate me more than I can account for. | + | rf.defended_tension | `pas.rf.compensation_state` | Defensive rejection of one's own primitive pattern seen in others. |
| `pasqbs.9` | I know that I had to learn to be {acquired}; it did not come naturally to me. | + | au.awareness | `pas.au.compensation_state` | Insight into the compensation as acquired: the original tendency is not lost to awareness (suppressed). |
| `pasqbs.10` | I can still feel the pull to be {natural}, even when I act otherwise. | + | au.awareness | `pas.au.compensation_state` | The primitive tendency still felt from inside, held down rather than out of awareness. |
| `pasqbs.11` | When I am being {acquired}, I feel a strain that I cannot explain. | + | au.defended_tension | `pas.au.compensation_state` | Tension whose source the person cannot see: the mark of repressed compensation. |
| `pasqbs.12` | People who are openly {natural} irritate me more than I can account for. | + | au.defended_tension | `pas.au.compensation_state` | Defensive rejection of one's own primitive pattern seen in others. |

## 4. Gap 6: PASQ Contact level

### 4.1 Extant instruments surveyed

| Instrument | Status |
|---|---|
| PASQ Contact level | "Not Yet Implemented" (`knowledgebase/pasf/pasq/pasqc.htm.md`) |
| Wechsler Information, Comprehension, Object Assembly | The PAS's own Modification indicators (`docs/modules/pas.md:37-41`). Performance tests, not questions |
| Jackson's Multidimensional Aptitude Battery | Named by PASF as "an alternative for compensation and modification variables" (`knowledgebase/pasf/summary.htm.md:183`). A performance battery, proprietary (recall: Sigma Assessment Systems) |
| Any self-report of PAS Modification | None found |

### 4.2 Verdict

**Generate a new short instrument** (`pasqc`, 15 items). It reads Modification as the PAS
sources define it at each dimension, plus the stability of the Contact level under stress
that the Borderline feed `pas.contact` names (`docs/modules/borderline.md:164`).

Modification reads in the same direction for both poles of a dimension: a high Information
score is "a sign that modification took place" for both E and I; a high Comprehension score is
modification for both R and F; a low Object Assembly score is modification for both A and U
(`knowledgebase/pasf/wechsler.php.md:105`, `:163`, and the Object Assembly section). The items
therefore need no pole fill.

| Dimension | Modification as the source defines it | Items |
|---|---|---|
| E-I (Information) | The adult acquires retained, ideational knowledge (E) or turns ideational skill to external events (I) | `pasqc.1`-`.4` |
| R-F (Comprehension) | Practical, procedural judgment used "appropriately and relevantly" | `pasqc.5`-`.8` |
| A-U (Object Assembly) | "Motivational anxiety for personality change": dissatisfaction with the Basic adjustment, change undertaken, concern with others' expectations | `pasqc.9`-`.12` |
| Contact stability | The Contact level is "the first to break down under stress" (`docs/modules/pas.md:29`) | `pasqc.13`-`.15` |

**Scoring.** Reverse `-` items (6 − x). Per dimension M = (mean of its four items − 1) / 4.
`pas.<dim>.modification`: M < 0.25 → u+; 0.25 ≤ M < 0.50 → u; 0.50 ≤ M < 0.75 → c;
M ≥ 0.75 → c+. `pas.contact_stability` (proposed key) = 1 − (mean of `pasqc.13`-`.15` after
reversal − 1) / 4.

#### Items: `pasqc` (15 items)

| ID | Item | Key | Subscale | Profile key | Meant to capture |
|---|---|---|---|---|---|
| `pasqc.1` | As an adult I have made a point of keeping up with what is going on in the world. | + | ei | `pas.ei.modification` | Information read as modification: the adult has turned ideational skill toward, or acquired attention to, external events. |
| `pasqc.2` | Since leaving school I have built up a broad store of general knowledge. | + | ei | `pas.ei.modification` | Acquired, retained general knowledge (the Information subtest's content). |
| `pasqc.3` | I make an effort to remember facts I come across, even when they are of no use to me right away. | + | ei | `pas.ei.modification` | The disciplined retention that the E must acquire and the I must turn outward. |
| `pasqc.4` | Outside my own interests, I pay little attention to news or general knowledge. | - | ei | `pas.ei.modification` | Reverse pole: unmodified, still working on inherent skills alone. |
| `pasqc.5` | In everyday practical matters, I know the sensible thing to do and I do it. | + | rf | `pas.rf.modification` | Comprehension read as modification: practical, procedural judgment used appropriately. |
| `pasqc.6` | As an adult I have come to understand the reasons behind social rules and customs, not just the rules themselves. | + | rf | `pas.rf.modification` | Conventional judgment acquired and understood after the Basic level stabilised. |
| `pasqc.7` | When a situation calls for following procedure, I can set my own inclinations aside and follow it. | + | rf | `pas.rf.modification` | Control of the inherent tendency (R discipline, or F effort) in procedural situations. |
| `pasqc.8` | I often find I have misjudged what was expected of me in practical situations. | - | rf | `pas.rf.modification` | Reverse pole: unmodified practical judgment. |
| `pasqc.9` | As an adult I set out to change the way I come across to people. | + | au | `pas.au.modification` | Object Assembly read as modification: change undertaken from dissatisfaction with the Basic adjustment. |
| `pasqc.10` | I am not satisfied with the way I naturally deal with people. | + | au | `pas.au.modification` | The 'motivational anxiety for personality change'. |
| `pasqc.11` | I pay close attention to what other people expect of me. | + | au | `pas.au.modification` | Concern with others' expectations, which the source ties to modified A-U states. |
| `pasqc.12` | I am comfortable with the way I deal with people and see no need to change it. | - | au | `pas.au.modification` | Reverse pole: favourable self-perception and no motive to modify. |
| `pasqc.13` | Under heavy stress, the manner I show the world falls away and an older way of being comes through. | + | stability | `pas.contact_stability` | The Contact level as the first layer to break down under stress. |
| `pasqc.14` | The person people meet at first is not the person they find when I am under pressure. | + | stability | `pas.contact_stability` | Gap between the first-impression surface and the self under pressure. |
| `pasqc.15` | Under stress I come across to people much the same as I usually do. | - | stability | `pas.contact_stability` | Reverse pole: a Contact level that holds under stress. |

## 5. Gap 7: other inputs with no instrument

From `docs/index/dimensions.md` §6 and `docs/modules/borderline.md`, outside gaps 1-3:

| Need | Where recorded | Verdict | Instrument(s) and licence |
|---|---|---|---|
| Related-states vector: anxiety, depressive, PTSD and CPTSD, dissociative, narcissistic (autistic overlap is fed by RAADS-R); "optional supplementary screeners" not specified | `docs/modules/borderline.md:192-193`; §6 items 16, 19 | **Adopt extant.** | `borderline.states.anxiety`: GAD-7 (7 items, 0-3; no permission needed, recall). `.depressive`: PHQ-9 (9 items, 0-3; no permission needed, recall). `.ptsd`, `.cptsd`: ITQ (§2.1). `.dissociative`: DES-B (8 items; APA online measure, reproducible without permission, recall). `.narcissistic`: B-PNI (28 items, 0-5; vulnerable and grandiose narcissism; free for research, recall). Member names under `borderline.states.*` are proposed |
| "Unstable perspective taking" (the borderline signature: high affective contagion with unstable perspective taking) | `docs/OBJECTIVE.md:235`; §6 item 22 | **Generate a short supplement to the QCAE** (`ptarousal`, 6 items, §5.1). No published scale measures perspective taking under arousal; the QCAE measures its level, not its stability | Project items; plus the item-free spread of `qcae.perspective_taking` across retakes |
| Anima / Animus Integration axis: projection → integration, anchored on attachment, emotional intelligence, ego development | `docs/OBJECTIVE.md:204-215`; §6 item 28 | **Adopt extant** for the three anchors; the axis itself has no profile key yet | Attachment: ECR-S (12 items, 7-point; free for research, recall). Emotional intelligence: TEIQue-SF (30 items, 7-point; free for academic research, licensed commercially, recall). Ego development: Washington University Sentence Completion Test (Hy & Loevinger, 1996; stems published in the manual, scoring by trained raters, recall) |
| Positive / negative face of each figure | `docs/modules/anima-animus.md:115-117`; §6 item 29 | Part of the stage item bank (gap 2) | Not drafted here |
| PASQ Primitive scoring key | §6 item 15; `docs/modules/consistency.md` §1 | Not an instrument gap. The fetched driver `pasqblev.js` carries the note "Randomly reverse the choices from the 'natural' order in which they occur with E, R, A, H always the A choice. Make the answers recorded the 'natural' order", which states the pole of option (a) for the Primitive inventory; which dimension each Primitive item reads is still not in hand | PASF |
| Chat Intake output to PAS ("reading speeches") | §6 item 6 | Not an instrument gap: no questionnaire is missing | — |

### 5.1 Perspective Taking Under Arousal (`ptarousal`)

Response scale `qcae4` (the QCAE's own anchors, so the block can be given in the same sitting).

**Scoring.** Reverse `-` items (5 − x). Instability = (mean of the six items − 1) / 3.
`qcae.perspective_taking_stability` (proposed key) = 1 − instability. The spread of
`qcae.perspective_taking` across retakes is reported beside it.

#### Items: `ptarousal` (6 items)

| ID | Item | Key | Subscale | Profile key | Meant to capture |
|---|---|---|---|---|---|
| `ptarousal.1` | When I am upset with someone, I lose sight of how things look from their side. | + | instability | `qcae.perspective_taking_stability` | Perspective taking that drops out under negative affect toward the other. |
| `ptarousal.2` | In an argument, I can still work out why the other person is reacting as they are. | - | instability | `qcae.perspective_taking_stability` | Reverse pole: perspective taking held under conflict. |
| `ptarousal.3` | Once my feelings run high, I cannot imagine what the other person might be thinking. | + | instability | `qcae.perspective_taking_stability` | Arousal as the condition under which perspective taking fails. |
| `ptarousal.4` | After I calm down, I see the other person's point of view quite differently from how I saw it in the moment. | + | instability | `qcae.perspective_taking_stability` | State dependence shown by the change once arousal falls. |
| `ptarousal.5` | Even when I am hurt, I can usually tell what someone meant. | - | instability | `qcae.perspective_taking_stability` | Reverse pole: intact reading of intent when hurt. |
| `ptarousal.6` | How well I understand other people depends a lot on my mood. | + | instability | `qcae.perspective_taking_stability` | Self-observed mood dependence of perspective taking. |

## 6. Validation status

### 6.1 Status of each drafted block

| Block | Items | Status | Convergent instrument(s) |
|---|---|---|---|
| `dcs` | 18 | Draft. No published reliability or validity evidence | MSI-BPD (per criterion and count), BSL-23 (total), PAI-BOR where licensed |
| `icd11bp` | 4 | Draft. No published reliability or validity evidence | PDS-ICD-11, PID5BF+M (Disinhibition, Negative Affectivity), MSI-BPD items 3 and 6-7 |
| `bollas` | 18 | Draft. No published reliability or validity evidence | BSL-23, MSI-BPD; no instrument measures the constructs themselves, so convergent evidence is indirect |
| `pasqbs` | 12 | Draft. No published reliability or validity evidence | PASQ Basic (compensated versus uncompensated); Wechsler Arithmetic, Similarities, Picture Completion deviations where a Wechsler profile exists |
| `pasqc` | 15 | Draft. No published reliability or validity evidence | Wechsler Information, Comprehension, Object Assembly deviations from NL29 (`docs/modules/pas.md`) |
| `ptarousal` | 6 | Draft. No published reliability or validity evidence | QCAE Perspective Taking (level), QCAE Emotion Contagion |

### 6.2 Evidence each block needs

| Evidence | What it is | Target | Sample |
|---|---|---|---|
| Internal consistency | Cronbach's α (or ω) per scale of three or more items; inter-item r for the two-item `dcs`, `icd11bp` and `bollas` constructs | α ≥ .70 per scale; two-item r ≥ .40 | ≥ 200 for stable estimates and a factor analysis of each block |
| Test-retest | ICC between two administrations 2 to 8 weeks apart | ICC ≥ .70 | 40 people per block detects ICC .80 against a null of .60 (two occasions, one-sided α .05, power .80; Fisher-z approximation computed here) |
| Convergent validity | Correlation with the named extant instrument | r ≥ .50 for the same construct | 85 people detect r = .30 (two-sided α .05, power .80; computed here); 200 give a 95% CI of about ±.12 around r = .50 |
| Criterion agreement (PAS blocks) | Agreement of `pasqbs` / PASQ Basic symbols and `pasqc` symbols with the Wechsler-derived symbols | Weighted κ on the four symbols | Subjects with a scored Wechsler profile; ≥ 100 |
| Discriminant validity | Lower correlation with an unrelated scale than with the convergent one | Steiger's test of the difference | Same pilot sample |

A pilot of 200 adults, with a retest of 40 to 60 of them after 2 to 8 weeks and the
convergent instruments given in the same sitting, covers every row except the Wechsler
criterion, which needs subjects with a scored Wechsler profile.

### 6.3 How the system's own data can accumulate the evidence

- **Store item-level answers with time stamps.** Every administration of a drafted block keeps
  each item's raw answer, the scale id, and the date, under the item ids of
  `modules/instruments/borderline_pas.json`.
- **Retakes give test-retest.** Any subject who retakes a block 2 to 8 weeks after the first
  administration contributes a pair. ICC per scale is computed once 40 pairs exist, and
  re-computed as pairs are added. Pairs further apart than 8 weeks are kept apart and read as
  stability, not reliability.
- **The consistency module gives convergent evidence.** Registering the drafted items in
  `modules/consistency/registry/items.json` (with their text, scale, keying and subscale) and
  adding overlap groups between them and the adopted instruments turns every respondent into a
  convergent observation. Candidate groups: `dcs.1a`-`.9b` with the MSI-BPD item for the same
  criterion; `dcs.7a`/`.7b` and `bollas.9` with `paibor.5` (chronic emptiness); `dcs.8a`/`.8b`
  with `paibor.10` and `pasq.47(b)` (anger, already grouped as `paibor10-pasq47`);
  `dcs.6a` with `paibor.1` and `paibor.4`; `ptarousal.*` at scale level with
  `qcae.[1..10]` (flipped). Each group's divergences, pooled across respondents, give the
  between-instrument correlation.
- **Item analysis at 200.** Once a block has 200 complete administrations: corrected
  item-total correlations, α per scale, a factor analysis against the subscale structure, and
  a list of items to revise.
- **Fidelity.** The `docs/OBJECTIVE.md` fidelity inputs (coverage, retakes, consistency,
  confidence) can read the block's current ICC and α as its confidence term, so that a block
  with no evidence yet contributes less to the Clarity channel than a validated instrument.

## 7. Sources and access

| Source | Access | Licence |
|---|---|---|
| BPD Foundation Australia, Diagnostic Criteria (DSM-5-TR BPD criteria, DSM-5 Section III, ICD-11 PD and Borderline pattern, ICD-11 CPTSD), https://www.bpdfoundation.org.au/diagnostic-criteria.php, as set out in docs/modules/borderline.md:39-109 | quotation | Criteria text as quoted in the repository; the project items are original wording written to those criteria. |
| Zanarini, M. C., Vujanovic, A. A., Parachini, E. A., Boulanger, J. L., Frankenburg, F. R., & Hennen, J. (2003). A screening measure for BPD: The McLean Screening Instrument for Borderline Personality Disorder (MSI-BPD). Journal of Personality Disorders, 17(6), 568-573. https://doi.org/10.1521/pedi.17.6.568.25355 | quotation | Item text printed in open-access validation papers (e.g. Mirkovic et al., 2020, BMC Psychiatry 20:222, Table 1, CC BY 4.0 article). No licence statement for the instrument itself was found in the sources opened. |
| Mirkovic, B., Speranza, M., Cailhol, L., Guelfi, J.-D., Perez-Diaz, F., Corcos, M., Robin, M., & Pham-Scottez, A. (2020). Validation of the French version of the McLean screening instrument for borderline personality disorder (MSI-BPD) in an adolescent sample. BMC Psychiatry, 20, 222. https://doi.org/10.1186/s12888-020-02643-8 (PMC7216676) | full text | Article CC BY 4.0. |
| Dias, D. S., & Natividade, J. C. (2024). Brazilian adaptation of the McLean Screening Instrument for Borderline Personality Disorder. Trends in Psychiatry and Psychotherapy, 46, e20220486. https://doi.org/10.47626/2237-6089-2022-0486 (PMC11140767) | full text | Article CC BY. |
| Bohus, M., Kleindienst, N., Limberger, M. F., Stieglitz, R. D., Domsalla, M., Chapman, A. L., Steil, R., Philipsen, A., & Wolf, M. (2009). The short version of the Borderline Symptom List (BSL-23): Development and initial data on psychometric properties. Psychopathology, 42(1), 32-39. https://doi.org/10.1159/000173701 | quotation | Distributed free of charge by its authors (Central Institute of Mental Health, Mannheim) with copyright retained (recall; the distributor's site was not reachable). |
| Nicastro, R., Prada, P., Kung, A.-L., Salamin, V., Dayer, A., Aubry, J.-M., Guenot, F., & Perroud, N. (2016). Psychometric properties of the French borderline symptom list, short form (BSL-23). Borderline Personality Disorder and Emotion Dysregulation, 3, 4. https://doi.org/10.1186/s40479-016-0038-0 (PMC4901495) | full text | Article CC BY 4.0. |
| Morey, L. C. (1991). Personality Assessment Inventory: Professional manual. Odessa, FL: Psychological Assessment Resources (PAR). | recall | Proprietary; sold by PAR. Item text not publicly released (docs/modules/borderline.md:146). |
| Southward, M. W., & Cheavens, J. S. (2018). Identifying core deficits in a dimensional model of Borderline Personality Disorder features: A network analysis. Clinical Psychological Science, 6(5), 685-703. https://doi.org/10.1177/2167702618769560 (PMC6402351) | quotation | Figures as quoted in docs/modules/borderline.md:111-146; the PMC copy could not be re-opened in this session. |
| Mullins-Sweatt, S. N., Edmundson, M., Sauer-Zavala, S., Lynam, D. R., Miller, J. D., & Widiger, T. A. (2012). Five-factor measure of borderline personality traits. Journal of Personality Assessment, 94(5), 475-487. | recall | Free for research from the authors (recall). |
| DeShong, H. L., Mullins-Sweatt, S. N., Miller, J. D., Widiger, T. A., & Lynam, D. R. (2016). Development of a short form of the Five-Factor Borderline Inventory. Assessment, 23(3), 342-352. | search result | Free for research from the authors (recall). |
| Hyler, S. E. (1994). Personality Diagnostic Questionnaire-4 (PDQ-4). New York: New York State Psychiatric Institute. | recall | Copyrighted by the author; use by permission (recall). |
| First, M. B., Williams, J. B. W., Benjamin, L. S., & Spitzer, R. L. (2016). SCID-5-PD and SCID-5-SPQ (Structured Clinical Interview for DSM-5 Personality Disorders, Screening Personality Questionnaire). Arlington, VA: American Psychiatric Association Publishing. | recall | Proprietary; sold and licensed by American Psychiatric Association Publishing. |
| Leichsenring, F. (1999). Development and first results of the Borderline Personality Inventory: A self-report instrument for assessing borderline personality organization. Journal of Personality Assessment, 73(1), 45-63. | recall | German original published as a test by Hogrefe (recall); English item text appears in the 1999 article (recall). |
| Weekers, L. C., Hutsebaut, J., & Kamphuis, J. H. (2019). The Level of Personality Functioning Scale-Brief Form 2.0: Update of a brief instrument for assessing level of personality functioning. Personality and Mental Health, 13(1), 3-14. | search result | Free for clinical and research use (recall). |
| Krueger, R. F., Derringer, J., Markon, K. E., Watson, D., & Skodol, A. E. (2012). Initial construction of a maladaptive personality trait model and inventory for DSM-5. Psychological Medicine, 42(9), 1879-1890. | recall | PID-5 and PID-5-BF are copyright American Psychiatric Association; APA's online measures page states they may be reproduced without permission by researchers and by clinicians for use with their patients (recall; psychiatry.org was not reachable). |
| Bach, B., Kerber, A., Aluja, A., Bastiaens, T., Keeley, J. W., Claes, L., et al. (2020). International assessment of DSM-5 and ICD-11 personality disorder traits: Toward a common nosology in DSM-5.1. Psychopathology, 53(3-4), 179-188 (PID5BF+M). | search result | Free for research (recall). |
| Bach, B., Brown, T. A., Mulder, R. T., Newton-Howes, G., Simonsen, E., & Sellbom, M. (2021). Development and initial evaluation of the ICD-11 personality disorder severity scale: PDS-ICD-11. Personality and Mental Health, 15(3), 223-236. | search result | Free for research and clinical use (recall). |
| Olajide, K., Munjiza, J., Moran, P., O'Connell, L., Newton-Howes, G., Bassett, P., et al. (2018). Development and psychometric properties of the Standardized Assessment of Severity of Personality Disorder (SASPD). Journal of Personality Disorders, 32(1), 44-56. | recall | Item text published in the article; free for research (recall). |
| Oltmanns, J. R., & Widiger, T. A. (2018). A self-report measure for the ICD-11 dimensional trait model proposal: The Personality Inventory for ICD-11. Psychological Assessment, 30(2), 154-169. (PMC5930359) | search result | Free for research (recall). |
| Cloitre, M., Shevlin, M., Brewin, C. R., Bisson, J. I., Roberts, N. P., Maercker, A., Karatzias, T., & Hyland, P. (2018). The International Trauma Questionnaire: Development of a self-report measure of ICD-11 PTSD and complex PTSD. Acta Psychiatrica Scandinavica, 138(6), 536-546. | quotation | Free of charge for clinical and research use, distributed by the authors (recall; the distributor's site was not reachable). Item count 18 quoted from an OSF preregistration abstract (archive.org, osf-registrations-u4dgs-v1). |
| Spitzer, R. L., Kroenke, K., Williams, J. B. W., & Löwe, B. (2006). A brief measure for assessing generalized anxiety disorder: The GAD-7. Archives of Internal Medicine, 166(10), 1092-1097. | recall | No permission required to reproduce, translate, display or distribute (Pfizer statement, recall). |
| Kroenke, K., Spitzer, R. L., & Williams, J. B. W. (2001). The PHQ-9: Validity of a brief depression severity measure. Journal of General Internal Medicine, 16(9), 606-613. | recall | No permission required to reproduce, translate, display or distribute (Pfizer statement, recall). |
| Dalenberg, C., & Carlson, E. (2010). Severity of Dissociative Symptoms - Adult (Brief Dissociative Experiences Scale, DES-B). American Psychiatric Association, DSM-5 online assessment measures. | recall | APA online measure; may be reproduced without permission by researchers and clinicians (recall). |
| Schoenleber, M., Roche, M. J., Wetzel, E., Pincus, A. L., & Roberts, B. W. (2015). Development of a brief version of the Pathological Narcissism Inventory. Psychological Assessment, 27(4), 1520-1526. | search result | Free for research (recall). |
| Wei, M., Russell, D. W., Mallinckrodt, B., & Vogel, D. L. (2007). The Experiences in Close Relationship Scale (ECR)-Short Form: Reliability, validity, and factor structure. Journal of Personality Assessment, 88(2), 187-204. | recall | Item text published in the article; free for research (recall). |
| Petrides, K. V. (2009). Psychometric properties of the Trait Emotional Intelligence Questionnaire (TEIQue). In C. Stough, D. H. Saklofske, & J. D. A. Parker (Eds.), Assessing emotional intelligence (pp. 85-101). Springer. | recall | Free for academic research from the London Psychometric Laboratory; commercial use licensed (recall). |
| Hy, L. X., & Loevinger, J. (1996). Measuring ego development (2nd ed.). Mahwah, NJ: Lawrence Erlbaum. | recall | Sentence stems published in the manual; scoring requires trained raters using the manual (recall). |
| Bollas, C. (1996). Borderline desire. International Forum of Psychoanalysis, 5, 5-9, as set out in docs/modules/borderline.md:19-37 | quotation | Constructs as quoted in the repository; the project items are original wording. |
| PAS Foundation. PAS Indirect Assessment Inventory (index, Basic and Contact pages), https://www.pasf.org/pasq/index.htm, pasqb.htm, pasqc.htm; question file https://www.pasf.org/pasq/pasqbques.js and driver pasqblev.js (fetched 2026-12-10 to the session scratchpad). | full text | Copyright 2006-2026 Personality Assessment System Foundation (copyright.htm). The GNU GPL grant on that page covers the Formula Calculator programming code only; no licence for reuse of the questionnaire text is stated. |
| PAS Foundation. The PAS Model (model1.php), A Non-Technical Introduction (nontech.htm), Wechsler Scores and the PAS (wechsler.php), PAS Symbols (symbols.php), as mirrored in knowledgebase/pasf/. | full text | Copyright 2006-2026 Personality Assessment System Foundation. |
| PAS Foundation. Summary (summary.htm), knowledgebase/pasf/summary.htm.md:185: "Questionnaire measures have been tried, none of which are satisfactory. They violate the basic assumption of the theory, which may be why they do not work well." | full text | Copyright 2006-2026 Personality Assessment System Foundation. |
| Reniers, R. L. E. P., Corcoran, R., Drake, R., Shryane, N. M., & Völlm, B. A. (2011). The QCAE: A Questionnaire of Cognitive and Affective Empathy. Journal of Personality Assessment, 93(1), 84-95; as set out in docs/modules/qcae.md | quotation | As recorded in docs/modules/qcae.md. |
| MatrixConformity, docs/OBJECTIVE.md:63-64 (Compensation states none / suppressed / repressed) and :235 (high affective contagion with unstable perspective taking as the borderline signature) | full text | Project document. |

**Hosts.** Opened from this session: `www.pasf.org` (PASQ files), `pmc.ncbi.nlm.nih.gov`
(search pages and two MSI-BPD papers and one BSL-23 paper before PMC began answering with a
browser check), `archive.org` (search API, for OSF preregistration abstracts),
`www.ebi.ac.uk` (reachable, not used), `doi.org` (redirects only). Refused by the network
policy: `pubmed.ncbi.nlm.nih.gov`, `europepmc.org`, `www.parinc.com`, `www.psychiatry.org`,
`www.traumameasuresglobal.com`, `www.zi-mannheim.de`, `eric.ed.gov`, `www.ptsd.va.gov`,
`api.crossref.org`, `scholar.google.com`, `www.tandfonline.com`, `psycnet.apa.org`,
`www.phqscreeners.com`, `link.springer.com`, `www.sciencedirect.com`, `openpsychometrics.org`,
`ipip.ori.org`, `www.frontiersin.org`. `journals.sagepub.com` answered 403.
