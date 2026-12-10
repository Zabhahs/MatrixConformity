# Overlap council: psychometric opinion

Member: `psychometric`. Scope: the 98 groups in `modules/consistency/registry/overlaps.json`. Machine-readable copy: `modules/consistency/council/psychometric.json` (same rows, keyed by `id`).

## Verdict counts

| Verdict | Groups |
|---|---|
| `merge` | 6 |
| `merge-with-split-response` | 3 |
| `keep-both` | 84 |
| `drop-overlap` | 5 |
| **Total** | **98** |

Merges that change the administered wording or format of a normed instrument (QCAE, RAADS-R): 5 (`qcae24-25`, `qcae21-23`, and the three split-response groups). Merges that change posted PASQ wording (no published norms): 2. Merges of unscored RAADS-R cover fields: 2.

## How the gaps were judged

- **Lexical gap**: distance between the wordings in words, syntax, polarity, qualifiers (often, usually, easily, sometimes), the stated period, and whose report it is (self, others' report, reputation). For PASQ the option on the group's `pole` is compared, and the other option counts too, because a forced choice is answered against it. `n/a` means a member's wording is not in the repository.
- **Semantic gap**: distance in the measured construct and in scoring: subscale or facet, keying (forward, reverse or normative), response scale and anchors, period, and whether one side can be derived from the other without information loss. A RAADS-R answer encodes endorsement and onset period (before 16), and a 4-point present-tense agreement carries neither the period nor RAADS-R's distinction between 'only now' and 'now and young'. A RAADS-R answer carries no intensity, so it cannot recover QCAE's 'slightly' against 'strongly'. A PASQ forced choice is answered against a second option that is rarely the negation of the partner item. SOI-R items map onto 9-point agreement or frequency scales with no partner item in another instrument.
- **Within one instrument**, deriving an item from another keeps the score computable but counts one answer twice. Variance rises, alpha can no longer be computed from the administration, and published factor solutions (QCAE's five factors, SOI-R's three 3-item facets) lose an indicator. The test applied is whether the construct and any cut point survive. The cut-point leverage of one derived RAADS-R item (at most 3 points) is .10 of the Social Relatedness cut, .19 of Sensory Motor, .20 of Circumscribed Interests and .75 of Language (cut 4). QCAE and SOI-R have no cut points, and the PASQ has no key or norms.
- Reverse-keyed and normative items paired with forward items (all `opposite pole` groups within one instrument) are the instruments' acquiescence control and are kept.
- **Rank**: verdict tier first (merge, split, keep-both, drop), then the composite 0.4 x lexical + 0.6 x semantic + scoring impact. Scoring impact is 0 for cover fields, .05 for PASQ, .08 for QCAE, .10 for SOI-R, and .10 plus the cut-point leverage for RAADS-R (+.02 across exams). Groups with unavailable wording or a scale side get .25. A missing lexical gap counts as 1.

## Table

| Group id | Items | Lexical gap | Semantic gap | Verdict | Replacement wording | Mapping rule | Rank | Reason |
|---|---|---|---|---|---|---|---|---|
| `raadsr_cover_age-jyotish_birth_date` | raadsr.cover.age, jyotish.birth_date | 0.35 | 0.00 | merge | Date of birth (the Jyotish birth_date field). | raadsr.cover.age = whole years from jyotish.birth_date to the RAADS-R administration date (raadsr.cover.date, else the answer's timestamp). | 1 | Age is fully determined by the birth date and the administration date. The cover field has no scoring use. |
| `raadsr_cover_gender-anima_gender_identity` | raadsr.cover.gender, anima_animus.gender_identity | 0.30 | 0.05 | merge | The Anima/Animus gender_identity field: 'The gender I identify with:' man / woman / non-binary / prefer not to say (stored as unknown). | raadsr.cover.gender = anima_animus.gender_identity (same value). | 2 | Owner decision: the cover-page 'gender' means the gender the subject identifies with, which is the same field as gender_identity. The cover field has no scoring use. |
| `qcae24-25` | qcae.24, qcae.25 | 0.40 | 0.15 | merge | I usually stay emotionally detached when I watch a film or play. | QCAE 24 = A; QCAE 25 = A; both are then reverse-scored by the key (5 - A). | 3 | Both are reverse-keyed Peripheral Responsivity items stating detachment while watching a film. QCAE 25 adds 'play' and 'completely caught up'. There is no cut point; the subscale and totals stay computable. |
| `pasq22-29-57` | pasq.22(a), pasq.29(a), pasq.57(a) | 0.45 | 0.20 | merge | In school, my grades and test results were usually (a) above average, mostly A's and B's. (b) about average, mostly C's. | PASQ 22 = PASQ 29 = PASQ 57 = the chosen option ((a) above average; (b) average). | 4 | All three are about school attainment, with the same poles (above average against C or average) and the same period (school years). Item 29 says tests and 57 adds an intelligence frame. The PASQ has no published key or norms. |
| `pasq30-52` | pasq.30(a), pasq.52(a) | 0.45 | 0.20 | merge | When I am tired after a day with people, I usually (a) still feel better staying involved with people and things around me. (b) withdraw and just want to be left alone. | PASQ 30 = PASQ 52 = the chosen option. | 5 | Both are about social energy when depleted: still enjoy people (a) against withdraw (b). Item 30(b) adds 'enjoy reading'. Same period (now) and same poles. |
| `qcae21-23` | qcae.21, qcae.23 | 0.45 | 0.20 | merge | I get nervous when people around me seem worried or nervous. | QCAE 21 = A; QCAE 23 = A (both forward). | 6 | Both are forward-keyed Emotion Contagion items about catching anxiety from others. 'Worrying and panicky' and 'nervous' are the same affect class. There is no cut point. |
| `qcae19-raadsr6` | qcae.19, raadsr.6 | 0.25 | 0.35 | merge-with-split-response | I find it easy to put myself in other people's shoes. | QCAE 19 = A (1-4, forward). RAADS-R 6 (normative): now = (A >= 3), young = (B = Yes); now and young -> 0; now only -> 1; young only -> 2; neither -> 3 (options as in qcae7-raadsr68). | 7 | Same idiom, same direction. QCAE adds 'find it easy' (ease) and says 'somebody else'; RAADS-R says 'can' and 'other people'. QCAE 19 is forward-keyed Online Simulation; RAADS-R 6 is a normative Social Relatedness item. A split response carries the QCAE intensity and the RAADS-R period. |
| `qcae7-raadsr68` | qcae.7, raadsr.68 | 0.20 | 0.40 | merge-with-split-response | I can tell when someone says one thing but means something else. | QCAE 7 = A (1-4, forward). RAADS-R 68 (normative): now = (A >= 3), young = (B = Yes); now and young -> 'True now and when I was young' (0); now only -> 'True only now' (1); young only -> 'True only when I was younger than 16' (2); neither -> 'Never true' (3). | 8 | Same statement and direction. QCAE adds 'pick up quickly' (speed); RAADS-R adds the onset period through its answer. QCAE 7 is forward-keyed Perspective Taking on 4-point agreement; RAADS-R 68 is a normative Social Relatedness item (0/1/2/3). The only real gap is the response format, which a split response carries. |
| `qcae8-raadsr44` | qcae.8, raadsr.44 flipped | 0.30 | 0.50 | merge-with-split-response | I can tell if someone is interested or bored with what I am saying. | QCAE 8 = A (1-4, forward). RAADS-R 44 (symptom; the stem is its negation): now = (A <= 2), young = (B = No); now and young -> 'True now and when I was young' (3); now only -> 'True only now' (2); young only -> 'True only when I was younger than 16' (1); neither -> 'Never true' (0). | 9 | QCAE 'can easily tell' against RAADS-R 'cannot tell': a polarity reversal with an intensity qualifier. Disagreeing with 'easily' is not the same as 'cannot', so the stem drops 'easily'. RAADS-R 44 is a symptom item; answered through a positive stem it loses its negative wording, which shifts the sheet's balance of symptom and normative wording by one item. |
| `pasq1-8-15-50` | pasq.1(a), pasq.8(a), pasq.15(a), pasq.50(a) | 0.45 | 0.30 | keep-both |  |  | 10 | Items 1 and 50 would merge, but not the group. Item 8 adds 'always' (growing up), and item 15 changes the reference group to 'people with the same amount of education', so it reads capacity beyond attainment, the distinction PAS's Normal Level rests on. The PASQ key is not in the repository. |
| `pasq18-19-40` | pasq.18(a), pasq.19(a), pasq.40(a) | 0.45 | 0.30 | keep-both |  |  | 11 | Items 19 and 40 are conditional on threat ('chips are down'). In PAS theory, stress strips the Contact and Basic adjustments back toward the Primitive, so the conditional items may carry the level distinction. The key is not in the repository. |
| `pasq61-67` | pasq.61(a), pasq.67(a) | 0.55 | 0.25 | keep-both |  |  | 12 | Close in content, but item 61 is school years and item 67 is lifelong ('normally have been able'), and 67(b) adds not finishing tasks. The period may be what separates PAS levels; the key is not in the repository. |
| `soir7-9` | soir.7, soir.9 | 0.45 | 0.25 | keep-both |  |  | 13 | SOI-R 9 restricts SOI-R 7 to 'spontaneous', 'in everyday life' and 'someone you have just met', so its frequency is bounded by item 7's. Copying 7 to 9 overstates 9. Desire has 3 items (alpha .86); its 3-indicator factor would be left with 2. |
| `pasq16-45-51` | pasq.16(a), pasq.45(a), pasq.51(a) | 0.50 | 0.30 | keep-both |  |  | 14 | Items 16 and 45 are close. Item 51 adds the surface-against-inner dissociation ('even though I might not show it / might appear to be listening'), which is the Contact-against-Primitive distinction PAS reads. |
| `qcae14-18` | qcae.14, qcae.18 | 0.50 | 0.30 | keep-both |  |  | 15 | QCAE 14 is about the other fellow's feelings ('always'); QCAE 18 is about friends' reactions. The target (a general other against friends) and the object (feelings against reactions) differ. |
| `qcae13-19` | qcae.19, qcae.13 | 0.45 | 0.35 | keep-both |  |  | 16 | QCAE 13 is conditional ('when I am upset at someone') and about effort ('try'); QCAE 19 is about ease (ability). |
| `qcae17-19` | qcae.19, qcae.17 flipped | 0.55 | 0.30 | keep-both |  |  | 17 | Reverse-keyed against forward-keyed within Online Simulation. QCAE 17 is the scale's only reverse item there, and 'sometimes difficult' is compatible with 'easy'. |
| `qcae24-26` | qcae.26, qcae.24 flipped | 0.55 | 0.30 | keep-both |  |  | 18 | A reverse/forward pair inside Peripheral Responsivity. Merging leaves the subscale's direction balance on one answer. |
| `qcae25-26` | qcae.26, qcae.25 flipped | 0.55 | 0.30 | keep-both |  |  | 19 | A reverse/forward pair inside Peripheral Responsivity; same reason as 24-26. |
| `raadsr34-46-71` | raadsr.34, raadsr.46, raadsr.71 | 0.45 | 0.25 | keep-both |  |  | 20 | Near-identical idea (the same stimulus feels different) over three stimulus domains: sudden change in sound, colour or texture; clothes or temperature; loudness 'even though I know it has not changed' (with insight). Deriving two items can move Sensory Motor by up to 6 points against a cut of 16 (non-ASD mean 5.26). |
| `qcae30-31` | qcae.30, qcae.31 | 0.60 | 0.30 | keep-both |  |  | 21 | QCAE 30 is about a friend who 'seems upset' (an inferred state, close other); QCAE 31 is about anyone visibly crying (an explicit cue). |
| `qcae11-16` | qcae.11, qcae.16 | 0.60 | 0.30 | keep-both |  |  | 22 | QCAE 11 is a deliberate procedure before a decision; QCAE 16 is the capacity to appreciate a view despite disagreeing. |
| `soir2-3` | soir.2, soir.3 | 0.50 | 0.35 | keep-both |  |  | 23 | The partner sets overlap, but neither contains the other: one-occasion partners and partners without commitment interest are different counts. Behavior has 3 items (alpha .85). |
| `pasq21-28` | pasq.21(a), pasq.28(a) | 0.55 | 0.40 | keep-both |  |  | 24 | Item 28 is reputation ('life of the party'), which adds extraversion (E-I) to item 21's social adaptiveness (A-U). The two may read different PAS factors. |
| `pasq37-44` | pasq.37(a), pasq.44(a) | 0.60 | 0.40 | keep-both |  |  | 25 | Item 37 is about intimacy against avoidance of close relationships (attachment); item 44 is about self-disclosure, against reluctance with people 'I don't know very well'. |
| `paibor13-21` | paibor.13, paibor.21 | 0.40 | 0.20 | keep-both |  |  | 26 | Feature labels only ('do things impulsively' against 'too impulsive'). The wording is the publisher's and not in the repository, so no single item can be written. The PAI-BOR is not administered. |
| `raadsr1-37-53` | raadsr.1, raadsr.37, raadsr.53 | 0.50 | 0.35 | keep-both |  |  | 27 | Three normative Social Relatedness items with distinct adjectives: sympathetic (affective), understanding (cognitive or tolerant), and compassionate (affective, as a reputation: 'considered'). Deriving two removes 2 of the 17 normative items, which shifts the sheet's acquiescence balance and up to 6 points of SR (cut 31). |
| `raadsr30-63` | raadsr.30, raadsr.63 | 0.50 | 0.30 | keep-both |  |  | 28 | RAADS-R 63 adds a preference for sameness and reactivity to 'small changes'; RAADS-R 30 is about sudden changes to one's own way of doing things. On Circumscribed Interests (cut 15) a derived item can move 3 points. |
| `raadsr7-66` | raadsr.7, raadsr.66 | 0.45 | 0.20 | keep-both |  |  | 29 | Two idiom samples of the same comprehension construct. On Language the cut is 4 (alpha .789, the lowest), so one derived item can move up to 3 of the 4 points to the cut. The construct is nearly identical, but the scoring leverage is the highest in the sheet. |
| `qcae15-19` | qcae.19, qcae.15 | 0.65 | 0.35 | keep-both |  |  | 30 | QCAE 15 is about effortful, occasional imagining with friends; QCAE 19 is about the general ease of perspective taking. |
| `pasq13-27-41` | pasq.13(a), pasq.27(a), pasq.41(a) | 0.65 | 0.40 | keep-both |  |  | 31 | Inner ease (13), social know-how (27) and reputation (41); the (b) options are nervous, anxious and awkward. The periods differ: growing up, always, growing up. |
| `pasq6-7-14-42` | pasq.6(a), pasq.7(a), pasq.14(a), pasq.42(a) | 0.65 | 0.40 | keep-both |  |  | 32 | Four settings and periods: new activities now, high school, playground, school in general. The behaviours are talking to strangers, starting conversations, joining groups, and comfort across settings. |
| `pasq35-69-70` | pasq.35(a), pasq.69(a), pasq.70(a) | 0.65 | 0.40 | keep-both |  |  | 33 | Item 35 is sensing what a group expects; item 69 is behaving like the group (growing up); item 70 is being well liked by acting as the group wanted (early school). Their (b) options differ: not changing, difficulty changing, and nervous in new groups. |
| `raadsr33-62` | raadsr.33, raadsr.62 | 0.40 | 0.40 | keep-both |  |  | 34 | Rhythm and tone are different components of prosody. These are the only two normative Sensory Motor items; deriving one leaves Sensory Motor with a single reverse-worded item. |
| `raadsr36-57` | raadsr.36, raadsr.57 | 0.55 | 0.30 | keep-both |  |  | 35 | Same subscale and direction. RAADS-R 36 is the experience (pain from sound); RAADS-R 57 is the coping behaviour (covering ears) and adds examples. On Sensory Motor (cut 16) a derived item can move 3 points. |
| `raadsr25-28` | raadsr.25, raadsr.28 | 0.55 | 0.35 | keep-both |  |  | 36 | RAADS-R 25 is about feelings in general during talk; RAADS-R 28 is about the specific self-conscious and social emotions (embarrassment, jealousy). |
| `pasq49-55-56` | pasq.49(a), pasq.55(a), pasq.56(a) | 0.70 | 0.40 | keep-both |  |  | 37 | Only the (b) options share fear of rejection. The (a) options differ: confidence in making impressions, precocious social maturity, and being chosen by peers. |
| `pasq46-53-54` | pasq.46(a), pasq.53(a), pasq.54(a) | 0.70 | 0.40 | keep-both |  |  | 38 | Attraction to organised situations, writing style and game learning (growing up): three behavioural domains for the rules-against-feelings contrast. |
| `pasq26-39` | pasq.26(a), pasq.39(a) | 0.70 | 0.40 | keep-both |  |  | 39 | School subjects liked in the past against occupational identity now. Item 26(a) includes English grammar and 26(b) music; item 39's one-word options carry status and identity connotations. |
| `raadsr20-22-54` | raadsr.20, raadsr.22, raadsr.54 | 0.60 | 0.35 | keep-both |  |  | 40 | Three distinct camouflage strategies: imitation (20), pleasing others under obligation (22), and explicit rules (54). Each carries separate information. |
| `soir4-5` | soir.4, soir.5 | 0.75 | 0.30 | keep-both |  |  | 41 | SOI-R 4 is an abstract moral permissiveness; SOI-R 5 is imagined personal comfort with multiple casual partners. Attitude has 3 items (alpha .87); deriving one leaves 2 independent answers. |
| `pasq47-68` | pasq.47(a), pasq.68(a) | 0.65 | 0.45 | keep-both |  |  | 42 | Item 68 bundles calm, stable and even insensitive against sensitive, intuitive and 'feeling'. That is a broad R-F reactivity item, of which anger is one element; item 47 is anger threshold only. |
| `pasq34-raadsr76` | pasq.34(b), raadsr.76 | 0.25 | 0.55 | keep-both |  |  | 43 | The wording of PASQ 34(b) and RAADS-R 76 is nearly the same, but PASQ 34 is forced-choice: option (a) ('take advantage of my getting along well') is not the negation of 76, so a RAADS-R 'never' cannot be turned into a PASQ choice. RAADS-R carries a period; PASQ says 'usually'. |
| `raadsr24-56` | raadsr.24, raadsr.56 | 0.55 | 0.35 | keep-both |  |  | 44 | RAADS-R 24 is about being interrupted on a special interest; RAADS-R 56 is about difficulty changing the subject, plus distress when the other person changes it. |
| `raadsr5-64` | raadsr.5, raadsr.64 | 0.65 | 0.35 | keep-both |  |  | 45 | RAADS-R 5 is about acting in social situations ('often'); RAADS-R 64 is about making friends, framed as a 'mystery' (lack of knowledge). |
| `pasq33-raadsr37` | pasq.33(b), raadsr.37 | 0.30 | 0.55 | keep-both |  |  | 46 | The wording of 33(b) and RAADS-R 37 is close, but the PASQ is forced-choice against 'logical, attends to details'. Choosing (a) does not mean not understanding, so no RAADS-R answer can be derived from the PASQ choice, or the choice from the answer. |
| `raadsr19-29` | raadsr.19, raadsr.29 | 0.60 | 0.35 | keep-both |  |  | 47 | RAADS-R 19 is about clothes, with feel prioritised over look; RAADS-R 29 is about ordinary textures on the skin, compared with others ('do not bother others'). Both are tactile, but the content and the comparison differ. |
| `raadsr23-47` | raadsr.23, raadsr.47 | 0.60 | 0.40 | keep-both |  |  | 48 | RAADS-R 47 adds dating and social situations in general to 'meeting new people'. Both are normative Social Relatedness items. |
| `raadsr43-72` | raadsr.43, raadsr.72 | 0.60 | 0.40 | keep-both |  |  | 49 | RAADS-R 43 is about talking things over (disclosure) with friends; RAADS-R 72 is about shared meals with family and friends (companionship). |
| `soir5-6` | soir.5, soir.6 flipped | 0.75 | 0.35 | keep-both |  |  | 50 | SOI-R 6 is the Attitude facet's only reverse-coded item and is about commitment as a precondition. Merging removes the facet's direction balance. |
| `raadsr26-21` | raadsr.26, raadsr.21 flipped | 0.55 | 0.45 | keep-both |  |  | 51 | Normative against symptom wording within Social Relatedness, so this is an acquiescence-control pair. Liking group conversation and finding it intimidating can both be true, so they are not complements. |
| `raadsr61-69` | raadsr.61, raadsr.69 | 0.65 | 0.40 | keep-both |  |  | 52 | RAADS-R 61 is reputation ('considered a loner by those who know me best'); RAADS-R 69 is preference ('like to be by myself'). The source of the report differs. |
| `raadsr44-45` | raadsr.44, raadsr.45 | 0.65 | 0.40 | keep-both |  |  | 53 | RAADS-R 44 is about inferring the listener's interest; RAADS-R 45 is about decoding nonverbal cues. One is an inference, the other cue reading. |
| `raadsr18-48` | raadsr.18, raadsr.48 | 0.65 | 0.40 | keep-both |  |  | 54 | RAADS-R 18 is recognising a need for comfort (cognitive); RAADS-R 48 is the helping effort (behavioural). |
| `qcae24-raadsr38` | qcae.24, raadsr.38 | 0.55 | 0.45 | keep-both |  |  | 55 | Same direction, but 'usually stay detached' (a habit, possibly chosen) differs from 'cannot feel' (an incapacity). QCAE 24 is reverse-keyed Peripheral Responsivity; RAADS-R 38 is a Social Relatedness symptom item with onset period. |
| `raadsr26-72` | raadsr.26, raadsr.72 | 0.60 | 0.45 | keep-both |  |  | 56 | RAADS-R 26 is about a group of several people in any setting; RAADS-R 72 is about family and friends, with eating. The intimacy level differs. |
| `raadsr73-67` | raadsr.73, raadsr.67 | 0.60 | 0.40 | keep-both |  |  | 57 | RAADS-R 73 is intolerance of disliked single stimuli; RAADS-R 67 is anxiety or fear in multisensory environments. |
| `paibor1-7` | paibor.1, paibor.7 flipped | 0.60 | 0.25 | keep-both |  |  | 58 | Feature labels only. A symptom item against its reverse-scored (RS) counterpart, the instrument's acquiescence control. The PAI-BOR is proprietary and is not administered by any module. |
| `paibor22-24` | paibor.22, paibor.24 flipped | 0.60 | 0.25 | keep-both |  |  | 59 | Feature labels only. A symptom item against its RS counterpart, kept for acquiescence control. |
| `raadsr11-77` | raadsr.11, raadsr.77 | 0.70 | 0.40 | keep-both |  |  | 60 | RAADS-R 11 is about missing people when apart (attachment); RAADS-R 77 is about wanting close friends (affiliative motive). |
| `raadsr32-50` | raadsr.32, raadsr.50 | 0.65 | 0.40 | keep-both |  |  | 61 | RAADS-R 32 is about conversational start and stop control; RAADS-R 50 is about a perseverative thought pushing speech regardless of the listener. |
| `pasq13-raadsr23` | pasq.13(a), raadsr.23 | 0.60 | 0.45 | keep-both |  |  | 62 | PASQ 13 is about growing up and RAADS-R 23 carries its period in the answer. 'At ease with people I didn't know' is not the same as 'meeting new people is easy'. The forced-choice and four-option formats cannot be derived from each other. |
| `pasq44-raadsr43` | pasq.44(a), raadsr.43 | 0.60 | 0.45 | keep-both |  |  | 63 | PASQ 44 is disclosure to others in general, with (b) limited to strangers; RAADS-R 43 is talking things over with friends. |
| `pasq62-raadsr21` | pasq.62(b), raadsr.21 | 0.60 | 0.45 | keep-both |  |  | 64 | PASQ 62 is anticipatory public-speaking anxiety; RAADS-R 21 is being intimidated in multi-person conversation. |
| `pasq42-raadsr47` | pasq.42(a), raadsr.47 | 0.60 | 0.45 | keep-both |  |  | 65 | PASQ 42 is about school settings, and its (b) is 'adequately in only a few' situations, not discomfort; RAADS-R 47 is about dating and social comfort, with its period in the answer. |
| `qcae26-raadsr38` | qcae.26, raadsr.38 flipped | 0.55 | 0.50 | keep-both |  |  | 66 | QCAE covers film, play or novel and says 'often deeply involved'; RAADS-R covers movies and is double-barrelled ('do not connect and cannot feel'). Disagreeing with 'often deeply involved' does not entail 'cannot feel'. The items sit in Peripheral Responsivity (affective) and Social Relatedness. |
| `pasq33-qcae29` | pasq.33(b), qcae.29 | 0.65 | 0.55 | keep-both |  |  | 67 | PASQ 33(b) is a self-label inside a forced choice; QCAE 29 is a friends-confide report scored in Proximal Responsivity on a 4-point agreement scale. |
| `pasq35-raadsr76` | pasq.35(a), raadsr.76 flipped | 0.50 | 0.55 | keep-both |  |  | 68 | PASQ 35(b) ('don't change very much between groups') is not difficulty reading expectations, so the forced choice is not the negation of RAADS-R 76. |
| `pasq6-raadsr23` | pasq.6(a), raadsr.23 | 0.65 | 0.45 | keep-both |  |  | 69 | PASQ 6 is a behaviour (talking with many in new activities, against only a few); RAADS-R 23 is ease. Option (b) is a preference, not difficulty. |
| `pasq58-raadsr69` | pasq.58(b), raadsr.69 | 0.65 | 0.45 | keep-both |  |  | 70 | PASQ 58 is the ability to be alone (b) against the inability to be alone (a); RAADS-R 69 is a preference for solitude. PASQ states 'today, just as when young'. |
| `pasq37-raadsr77` | pasq.37(a), raadsr.77 | 0.65 | 0.45 | keep-both |  |  | 71 | PASQ 37 is a willingness to be close and to share, against avoidance; RAADS-R 77 is wanting close friends. Wanting a thing and showing it differ. |
| `pasq41-raadsr5` | pasq.41(b), raadsr.5 | 0.65 | 0.45 | keep-both |  |  | 72 | PASQ 41 is reputation while growing up (likeable against awkward); RAADS-R 5 is self-reported know-how, with its period in the answer. |
| `qcae17-raadsr6` | qcae.17, raadsr.6 flipped | 0.55 | 0.55 | keep-both |  |  | 73 | 'Sometimes find it difficult' and 'can put myself in shoes' are both true of many people, so they are not logical opposites. QCAE 17 is the only reverse-keyed Online Simulation item and controls acquiescence there. |
| `qcae6-raadsr28` | qcae.6, raadsr.28 flipped | 0.65 | 0.50 | keep-both |  |  | 74 | QCAE 6 is about spotting awkwardness in a group quickly; RAADS-R 28 is about understanding embarrassment or jealousy (self-conscious and social emotions) in general. The polarity and the target emotions differ. |
| `qcae10-raadsr37` | qcae.10, raadsr.37 | 0.65 | 0.50 | keep-both |  |  | 75 | QCAE 10 is others' report that I understand their feelings and thoughts; RAADS-R 37 is a trait self-label, and 'understanding' is ambiguous between comprehending and tolerant. One is a reputation report, the other a self-description. |
| `raadsr62-49` | raadsr.62, raadsr.49 flipped | 0.70 | 0.45 | keep-both |  |  | 76 | RAADS-R 62 is a self-judgement of tone; RAADS-R 49 is others' feedback about voice quality (flat, childish, high-pitched). The source of the report and the feature differ. |
| `raadsr62-4` | raadsr.62, raadsr.4 flipped | 0.70 | 0.45 | keep-both |  |  | 77 | Normal tone against volume errors without awareness. RAADS-R 4 adds lack of insight, which is central to its meaning. |
| `pasq52-raadsr69` | pasq.52(b), raadsr.69 | 0.65 | 0.50 | keep-both |  |  | 78 | PASQ 52 is state-conditional ('when I am tired'); RAADS-R 69 is a general preference ('as much as I can'). |
| `pasq32-raadsr63` | pasq.32(a), raadsr.63 | 0.65 | 0.45 | keep-both |  |  | 79 | PASQ 32 is about being a person of habits (neutral, possibly valued); RAADS-R 63 is about distress at small changes. |
| `raadsr27-7` | raadsr.27, raadsr.7 | 0.65 | 0.35 | keep-both |  |  | 80 | RAADS-R 27 is general literalness with a consequence ('miss what people are trying to say'); RAADS-R 7 is a specific idiom. Both are in Language (cut 4). |
| `qcae9-raadsr60` | qcae.9, raadsr.60 flipped | 0.70 | 0.50 | keep-both |  |  | 81 | QCAE 9 is about another person's bid to enter a conversation; RAADS-R 60 is about one's own turn-taking in a dyad. Each reads a different pragmatic signal. |
| `pasq48-raadsr22` | pasq.48(a), raadsr.22 | 0.70 | 0.50 | keep-both |  |  | 82 | PASQ 48(a) is role versatility as a capacity in elementary school (A-U); RAADS-R 22 is camouflaging as an obligation ('have to'). Option (b) of PASQ 48 is not the negation. |
| `qcae29-raadsr37` | qcae.29, raadsr.37 | 0.65 | 0.55 | keep-both |  |  | 83 | QCAE 29 is double-barrelled (friends confide in me, and they say I am understanding) and is scored in Proximal Responsivity (affective). RAADS-R 37 is a normative Social Relatedness trait label. |
| `qcae4-raadsr25` | qcae.4, raadsr.25 flipped | 0.70 | 0.55 | keep-both |  |  | 84 | QCAE 4 is about predicting someone's future feeling; RAADS-R 25 is about reading feelings online during talk. They also differ in polarity ('good at' against 'difficult') and in period. |
| `qcae2-raadsr45` | qcae.2, raadsr.45 flipped | 0.75 | 0.55 | keep-both |  |  | 85 | QCAE 2 is about detecting a masked emotion (inference beyond the cues); RAADS-R 45 is about decoding face, hand and body cues while someone talks. The cue level differs from the inference level, and the polarity is opposite. |
| `raadsr58-23` | raadsr.58, raadsr.23 | 0.65 | 0.45 | keep-both |  |  | 86 | These cross subscales: RAADS-R 58 is Language (small talk, a pragmatic skill) and RAADS-R 23 is Social Relatedness (ease meeting new people). Both are normative. |
| `qcae29-raadsr48` | qcae.29, raadsr.48 | 0.70 | 0.60 | keep-both |  |  | 87 | QCAE 29 is about others bringing problems to me; RAADS-R 48 is about my effort to help when they do. They are related prosocial items but not the same response. |
| `raadsr68-27` | raadsr.68, raadsr.27 flipped | 0.65 | 0.50 | keep-both |  |  | 88 | These cross subscales: Social Relatedness (normative) and Language (symptom). Detecting insincerity or irony is not the same as literal interpretation. |
| `qcae27-raadsr25` | qcae.27, raadsr.25 | 0.70 | 0.65 | keep-both |  |  | 89 | QCAE 27 is a reverse-keyed Peripheral Responsivity (affective) item about finding others' upset disproportionate. RAADS-R 25 is about reading feelings during talk, a cognitive and social-relatedness reading. |
| `raadsr6-15` | raadsr.6, raadsr.15 flipped | 0.60 | 0.55 | keep-both |  |  | 90 | These cross subscales: Social Relatedness (normative) and Language (symptom, cut 4). A merge would move answer variance between subscales with separate cut points. |
| `qcae19-raadsr15` | qcae.19, raadsr.15 flipped | 0.65 | 0.60 | keep-both |  |  | 91 | RAADS-R 15 is scored in Language (cut 4), not Social Relatedness. 'Cannot imagine what it would be like to be someone else' asks about imaginative identification; QCAE 19 asks about the ease of taking a perspective. The negated 'cannot' and the 'easy' stem are asymmetric. |
| `anima_presentation-aacs_self` | anima_animus.presentation, aacs.[1..6] (6 items) | n/a | 0.45 | keep-both |  |  | 92 | Not assessable at wording level: the AACS wording, anchors and sign convention are absent. Presentation is a single 1-7 routing rating; the AACS is a 6-item scale validated as an observer rating (alpha .964). Neither can replace the other. |
| `qcae_cognitive-raadsr_social_relatedness` | qcae.[1..19] (19 items), raadsr.[1..80] (39 items) | n/a | 0.55 | keep-both |  |  | 93 | A sourced scale-level cross-check of two different constructs: cognitive empathy, and autistic social traits with onset period. Its value is the comparison. Item merges in groups 1-16 would make it partly circular. |
| `pasq35-qcae3` | pasq.35(a), qcae.3 | 0.75 | 0.70 | drop-overlap |  |  | 94 | Sensing what a group expects of me (role adaptation, A-U) is not sensing that I am intruding (perspective taking on a dyadic boundary). The shared verb 'sense' is the only overlap. |
| `pasq33-raadsr9` | pasq.33(a), raadsr.9 | 0.70 | 0.65 | drop-overlap |  |  | 95 | PASQ 33(a) is a logical, detail-using problem solver, set against an understanding person; RAADS-R 9 is detail over gestalt (weak central coherence). The PASQ contrast is thinking against feeling, not local against global processing. |
| `paibor10-pasq47` | paibor.10, pasq.47(b) | 0.70 | 0.55 | drop-overlap |  |  | 96 | 'Little control over anger' (dyscontrol once angry) and 'easily angered' (a low threshold) are distinct facets of anger: trait anger against anger control. The PAI-BOR wording is not in the repository. |
| `qcae3-raadsr3` | qcae.3, raadsr.3 flipped | 0.80 | 0.70 | drop-overlap |  |  | 97 | Sensing that one is intruding (self-monitoring without feedback) is not the same as being surprised by feedback about rudeness, which is often about content. The two items do not ask the same thing. |
| `anima_orientation-soir_desire` | anima_animus.orientation, soir.[7..9] (3 items) | 0.90 | 0.70 | drop-overlap |  |  | 98 | Orientation 'asexual' (an absence of sexual attraction) does not entail an absence of fantasy or arousal, which SOI-R Desire counts. Asexual people commonly report both. This is a conditional plausibility check, not a redundancy, and it cannot be merged. |

## Merge details

### `raadsr_cover_age-jyotish_birth_date` (merge, rank 1)

- **Replacement:** Date of birth (the Jyotish birth_date field).
- **Response format:** Date.
- **Mapping:** raadsr.cover.age = whole years from jyotish.birth_date to the RAADS-R administration date (raadsr.cover.date, else the answer's timestamp).
- **Scores that depend on it:** Nothing in RAADS-R scoring; Jyotish chart.
- **Administered wording:** The RAADS-R cover field is not asked; it is computed. It has no scoring use.
- **Judgement:** Definition kept; the derivation is exact.

### `raadsr_cover_gender-anima_gender_identity` (merge, rank 2)

- **Replacement:** The Anima/Animus gender_identity field: 'The gender I identify with:' man / woman / non-binary / prefer not to say (stored as unknown).
- **Response format:** Single choice: man, woman, non-binary, unknown.
- **Mapping:** raadsr.cover.gender = anima_animus.gender_identity (same value).
- **Scores that depend on it:** Nothing in RAADS-R scoring (the cover fields have no scoring use, docs/modules/raads-r.md:26-29); Anima/Animus routing step 3 and 4.
- **Administered wording:** The RAADS-R cover field is administered in the Anima/Animus wording. No RAADS-R norm is split by gender in the repository's documents.
- **Judgement:** Definition kept (owner decision).

### `qcae24-25` (merge, rank 3)

- **Replacement:** I usually stay emotionally detached when I watch a film or play.
- **Response format:** QCAE 4-point agreement (1-4).
- **Mapping:** QCAE 24 = A; QCAE 25 = A; both are then reverse-scored by the key (5 - A).
- **Scores that depend on it:** QCAE Peripheral Responsivity (items 24-27; 24, 25, 27 reversed; 4-16), Affective (12-48), Total (31-124), qcae.split, Borderline empathy axes. No cut point.
- **Administered wording:** Yes: both published wordings are replaced by one. Peripheral Responsivity then has 3 independent answers, one counted twice; Reniers et al.'s alphas and their five-factor structure were obtained on 4 separately answered items.
- **Judgement:** Definition kept: the subscale still measures absorption in fiction. Its variance rises, and its alpha can no longer be computed from the administration.

### `pasq22-29-57` (merge, rank 4)

- **Replacement:** In school, my grades and test results were usually (a) above average, mostly A's and B's. (b) about average, mostly C's.
- **Response format:** PASQ forced choice (a)/(b).
- **Mapping:** PASQ 22 = PASQ 29 = PASQ 57 = the chosen option ((a) above average; (b) average).
- **Scores that depend on it:** The PASQ algorithm, whose key (factor, pole) is not in the repository. The PASQ has no published norms or reliabilities ('research in progress and not a validated tool', docs/modules/pas.md:249-250).
- **Administered wording:** Yes: three posted PASQ stems become one. There are no published PASQ norms or cut points for the change to invalidate.
- **Judgement:** Definition kept for the content (school attainment). Whether the key weights the three items differently cannot be checked.

### `pasq30-52` (merge, rank 5)

- **Replacement:** When I am tired after a day with people, I usually (a) still feel better staying involved with people and things around me. (b) withdraw and just want to be left alone.
- **Response format:** PASQ forced choice (a)/(b).
- **Mapping:** PASQ 30 = PASQ 52 = the chosen option.
- **Scores that depend on it:** The PASQ algorithm (key not in the repository). PASQ 52 is also in group pasq52-raadsr69, which would compare the merged answer.
- **Administered wording:** Yes: two posted PASQ stems become one, and 30(b)'s 'enjoy reading' is dropped. There are no published PASQ norms.
- **Judgement:** Definition kept (E-I social energy). 'Enjoy reading' was the only ideational cue in 30(b).

### `qcae21-23` (merge, rank 6)

- **Replacement:** I get nervous when people around me seem worried or nervous.
- **Response format:** QCAE 4-point agreement (1-4).
- **Mapping:** QCAE 21 = A; QCAE 23 = A (both forward).
- **Scores that depend on it:** QCAE Emotion Contagion (items 20-23, 4-16), Affective, Total, qcae.split; the Borderline contagion-against-perspective feed (qcae.contagion_vs_perspective). No cut point.
- **Administered wording:** Yes: both published wordings are replaced by one. Emotion Contagion then has 3 independent answers, one counted twice; the published alphas and factor structure were obtained on 4.
- **Judgement:** Definition kept: anxiety contagion is still measured. Note that this subscale feeds the Borderline contagion axis, where the doubled item has extra weight.

### `qcae19-raadsr6` (merge-with-split-response, rank 7)

- **Replacement:** I find it easy to put myself in other people's shoes.
- **Response format:** Part A (now): QCAE 4-point agreement (1-4). Part B: 'Was this true of you before you were 16?' Yes / No.
- **Mapping:** QCAE 19 = A (1-4, forward). RAADS-R 6 (normative): now = (A >= 3), young = (B = Yes); now and young -> 0; now only -> 1; young only -> 2; neither -> 3 (options as in qcae7-raadsr68).
- **Scores that depend on it:** QCAE Online Simulation (items 11-19, 17 reversed, 9-36), Cognitive, Total, split; RAADS-R Social Relatedness (cut 31), Total (cut 65); the scale-level cross-check.
- **Administered wording:** Yes: RAADS-R 6 gains 'find it easy' and both items change format. Published norms, cut points and reliabilities were obtained on the original wordings.
- **Judgement:** Definition kept. 'Find it easy' slightly raises the bar for a RAADS-R 'true', which leans the normative item toward the symptom side.

### `qcae7-raadsr68` (merge-with-split-response, rank 8)

- **Replacement:** I can tell when someone says one thing but means something else.
- **Response format:** Part A (now): Strongly disagree / Slightly disagree / Slightly agree / Strongly agree (1-4). Part B: 'Was this true of you before you were 16?' Yes / No.
- **Mapping:** QCAE 7 = A (1-4, forward). RAADS-R 68 (normative): now = (A >= 3), young = (B = Yes); now and young -> 'True now and when I was young' (0); now only -> 'True only now' (1); young only -> 'True only when I was younger than 16' (2); neither -> 'Never true' (3).
- **Scores that depend on it:** QCAE Perspective Taking (items 1-10, range 10-40), Cognitive (19-76), Total (31-124), qcae.split; no QCAE cut point. RAADS-R Social Relatedness (39 items, 0-117, cut 31), Total (0-240, cut 65). Also group qcae_cognitive-raadsr_social_relatedness, which would then contain one shared answer.
- **Administered wording:** Yes: QCAE 7 loses 'pick up quickly' and is answered with an added period question; RAADS-R 68 is answered on a 4-point agreement plus a yes/no instead of its four time-framed options. QCAE norms and reliabilities (Reniers et al. 2011) and RAADS-R cut points, sensitivity/specificity and alphas (Ritvo et al. 2011) were obtained on the original wording and formats.
- **Judgement:** Definition kept. The mapping reproduces RAADS-R's endorsement-by-period structure exactly; the only approximation is the dichotomy 'Slightly agree' = true.

### `qcae8-raadsr44` (merge-with-split-response, rank 9)

- **Replacement:** I can tell if someone is interested or bored with what I am saying.
- **Response format:** Part A (now): QCAE 4-point agreement (1-4). Part B: 'Was this true of you before you were 16?' Yes / No.
- **Mapping:** QCAE 8 = A (1-4, forward). RAADS-R 44 (symptom; the stem is its negation): now = (A <= 2), young = (B = No); now and young -> 'True now and when I was young' (3); now only -> 'True only now' (2); young only -> 'True only when I was younger than 16' (1); neither -> 'Never true' (0).
- **Scores that depend on it:** QCAE Perspective Taking, Cognitive, Total, split; RAADS-R Social Relatedness (cut 31) and Total (cut 65); the scale-level cross-check.
- **Administered wording:** Yes: QCAE 8 loses 'easily'; RAADS-R 44's negative ('cannot tell') wording is replaced by a positive stem and a reversed mapping, and its format changes as in qcae7-raadsr68. Published norms, cut points and reliabilities were obtained on the original wordings.
- **Judgement:** Definition kept, at a lower margin than qcae7-raadsr68: answering a negatively worded symptom item through a positive stem removes a known method effect, so RAADS-R 44 scores may sit slightly lower than on the sheet.

