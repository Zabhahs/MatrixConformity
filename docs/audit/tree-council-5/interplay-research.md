# How the measured dimensions relate: the evidence for transformations at the spheres

For the fifth tree council, on VISION statement 37. Written 2026-12-27. This paper is about the data only. What each
sefirah does in the tradition is left to the other seats.

## 1. Short answer

- **Yes, some of the dimensions really do interplay.** The best evidence joins three of them: empathy (QCAE), autistic traits
  (RAADS-R) and borderline features (the Borderline composite with PAI-BOR). Research shows which parts overlap and which
  parts tell them apart.
- **The most useful new readings are contrasts and "read this in the light of that".** Averages are the least useful: they
  hide the very pattern that carries the meaning.
- **None of them needs to alter an instrument's value.** Every operation below makes a new named reading beside the original
  ones. The originals travel on unchanged.
- **Three findings touch what the project says today** (section 5). The largest: "feels more than understands" is treated as
  the autistic direction, but the research finds the same shape in borderline personality disorder. The empathy balance cannot say which it is
  without a second instrument.
- **The PAS has thin support outside its own circle.** Meetings with PAS are mostly theory. One is better than theory: a low
  Digit Symbol score has a well-replicated second explanation in autistic people.
- **The two sky readings have no measured link to any instrument here.** Tests of astrology against personality have mostly
  found nothing. Their part in the interplay is symbolic.

**What this means for the decision.** Recommendation: build the first three rows of the ranking in section 7 first. They have the
strongest evidence and use answers the project already collects. The cost is three small readings, their wording and their
tests. The alternative is to give every sphere a transformation at once; it looks complete, but about half would rest on
symbol or theory alone. If the owner does not answer, nothing changes: this paper altered no
code and no result. Undoing it means deleting this one file.

## 2. The project's dimensions

Stations are from `modules/structure/tree.json`. The registry of every key is
`modules/profile/uprofile/registry/axes.json` (422 entries).

| Station | Source | What it really yields | Where |
|---|---|---|---|
| Keter | The subject's record | Birth date, time and place; sex at birth; gender identity. Wechsler subtest scores enter here too and are scored at Binah | registry, module `subject`; `docs/modules/pas-scorer.md` |
| Chokhmah | Jyotish | Rising sign, Moon sign, birth star, body positions, planetary periods, the two Saturn windows. Categories and dates, not amounts of a trait | `docs/modules/jyotish.md` |
| Binah | PAS | Three dimensions: Externalizer-Internalizer, Regulated-Flexible, Role Adaptive-Role Uniform. Each has a primitive, a compensation and a modification level. Also Normal Level and Digit Symbol, and five 0-1 readings: contact instability, repression, episodic, regression, stress. Its reference corpus is `knowledgebase/pasf` | `docs/modules/pas.md`; `modules/pas/signals.py` |
| Da'at | Consistency check and clarity | Differences between answers to like questions, the unexplained ones, a 0-1 score per exam. The registry holds 98 groups of questions | `docs/modules/consistency.md`; `modules/consistency/registry/overlaps.json` |
| Chesed | QCAE | Cognitive empathy (Perspective Taking, Online Simulation). Affective empathy (Emotion Contagion, Peripheral Responsivity, Proximal Responsivity). Project additions: the split between the two, and contagion against perspective | `docs/modules/qcae.md`; `modules/qcae/signals.py` |
| Gevurah | RAADS-R | Social Relatedness, Circumscribed Interests, Language, Sensory Motor, total; published cut points 31, 15, 4, 16 and 65. Project addition: autistic overlap | `modules/raadsr/key.py`; `modules/raadsr/signals.py` |
| Tiferet | Borderline composite with PAI-BOR | Nine DSM criteria, seven DSM-5 alternative-model axes, ICD-11 pattern, complex-trauma axes, nine Bollas themes, 24 features. PAI-BOR: Affective Instability, Identity Problems, Negative Relationships, Self-Harm. One 0-1 coordinate | `docs/modules/borderline.md`; `docs/modules/borderline-scorer.md` |
| Netzach | SOI-R | Behavior, Attitude, Desire, global score, and the desire-behaviour gap | `docs/modules/soi-r.md` |
| Hod | Babylonian reading; chat intake; journal | Body positions, month, eclipse, visibility and omen lines. From text: only counts and dates (words, entries, span, message share) | `docs/modules/babylonian.md`; `docs/modules/intake.md` |
| Yesod | Anima / Animus; AACS; pooled polar positions | Stage spread per figure, face, eight type modes, self-rated and observer-rated masculine-feminine position and their gap. AACS: one masculine-feminine position. Fifteen pooled lines such as "reads people" and "holds together under pressure" | `docs/modules/anima-animus.md`; `docs/modules/aacs.md`; `modules/descent/pool.py` |
| Malkhut | Insights, write-up, soul image | Outputs only. No new measurement | `modules/insights`; `docs/modules/writeup.md` |

**The nine feeds into Borderline** (`FEED_IDS` in `modules/borderline/feeds.py`):

- PAS: contact, compensation, Digit Symbol, regression.
- RAADS-R: Social Relatedness, Sensory Motor.
- QCAE: contagion against perspective.
- Jyotish: planetary period and Sade Sati. These two are recorded only.

Under the coordinate rule in force, only the PAS and QCAE feeds move the number, and together they weigh 0.10. RAADS-R does not enter it
(`docs/audit/decisions-council/rulings.json`; `modules/borderline/data/ruling_adapter.json`).

**What the project already found about shared questions**

- The overlap council judged 98 groups: 2 merged, 92 kept as both, 4 dropped (`docs/audit/overlap-council/resolution.md`).
- 17 groups join QCAE and RAADS-R: 16 pairs of questions and one whole-scale check. Two question pairs are nearly identical.
- The construct member warned that one shared answer would make cognitive empathy and Social Relatedness "partly the same
  measurement". That is why the pairs stayed separate.
- The instrument council kept the AACS and the older masculine-feminine rating as two readings, and kept the AACS out of
  Borderline (`docs/audit/instrument-council/resolution.md`).

**What already meets.** `modules/insights/rules/cross.json` holds 34 rules that read two or more modules. The commonest
meetings are QCAE with RAADS-R (5) and PAS with QCAE (5). By the project's own marking 12 are "sourced" and 22 "proposed".
"Sourced" there means stated in a source the repository holds. It does not mean tested in research. These rules speak at the
very end, at Malkhut. None creates a reading that a lower sphere can use.

**One gap to know about.** No text analysis exists yet. The registry reserves names for language and feeling readings, but
no module produces them. Any "said against written" reading needs that built first.

## 3. How to read the sources

Numbers in brackets point to section 9, which gives each source's address and how much of it I read. **[F]** means I read
the full text, or large parts of it. **[A]** means I read only the abstract. Search results I could not open are in section
10 and support no rating here.

Two size measures recur. A difference between groups (d or g) is small near 0.2, medium near 0.5, large near 0.8. A
correlation (r) is small near 0.1, medium near 0.3, large near 0.5.

Most studies compare diagnosed groups. The project reads one person's position on a scale. Moving from one to the other is
an inference, and it lowers confidence in every row.

## 4. What the literature says, pair by pair

### 4.1 Cognitive and affective empathy (within QCAE)

- The instrument's authors found five factors, and that a two-part structure, cognitive and affective, fitted best. Reniers and
  others, 2011 [1, A].
- A Portuguese study of 562 people supported both structures; five factors did slightly better. Queirós and others, 2018 [2, A].
- A Turkish study of 412 people did not support the two-part split. It advises care with the two totals. Gica and others,
  2021 [3, A].
- Self-rated cognitive empathy explains only about 1% of performance on empathy tests (85 studies, 14,327 people). Its
  authors object to using it as a proxy for ability. Murphy and Lilienfeld, 2019 [4, A].

**Meaning.** The contrast is reasonable. The subscales should stay visible beside it. "Says they read people well" is
accurate. "Reads people well" is not shown by QCAE.

### 4.2 Empathy and autistic traits

- The largest review (226 studies) found much lower cognitive empathy in autistic people (g = -0.85). Affective empathy was
  only slightly lower (g = -0.17), and not reliably so in the best studies. Cusson and others, 2025 [5, A].
- The same review found less empathic concern (g = -0.59) but more personal distress at others' feelings (g = 0.67).
- An earlier review of 51 studies also found the difference specific to certain parts. Song and others, 2019 [6, F].
- With the QCAE itself, 28 autistic adults scored lower than 24 others on perspective taking, online simulation, cognitive
  empathy and peripheral responsivity. Shirayama and others, 2022 [7, A].
- **The balance matters in itself.** Among 304 autistic and 289 other people, autistic people were likelier to
  feel more than they understand (odds ratio 4.51), with no difference in overall empathy. Moseley and others, 2025 [8, F].
- The same shape appeared with autistic traits in 163 children. Georgiou and others, 2026 [9, A]. A 2026 review calls it
  "empathic disequilibrium" and sets it out as a working idea. Shalev and Uzefovsky [10, A]. These balance papers share
  authors, so they are not fully independent.
- In children, difficulty naming one's own feelings accounted for much of the difference in distress and perspective taking.
  Raman and others, 2023 [11, A]. The large review did not find that effect. The project does not measure it.

**Meaning.** Lower cognitive empathy beside high RAADS-R is well replicated. The contrast as a reading of its own has some
studies.

### 4.3 Empathy and borderline features

- Emotion contagion is clearly higher in borderline personality disorder or high borderline traits (size 1.10, 1,797
  people). Empathic concern is no different (0.06). Blunden and others, 2024 [12, A].
- A small early study found the opposite balance to controls: patients were higher in affective than cognitive empathy.
  Harari and others, 2010 [13, A].
- On tests of reading minds, the difficulty is modest (d = 0.36). It lies in reasoning about minds, not in reading faces. A
  marked error is **over-reading**: seeing more in others' minds than is there (d = 0.60). Bora, 2021 [14, A]. An earlier
  review of 17 studies agrees on reasoning against reading. Németh and others, 2018 [15, A].
- One small study used the QCAE and reported lower cognitive empathy in 40 patients than in 23 people with other disorders.
  Axiaq and others, 2025 [16, F]. I give it no weight. Its printed effect size (0.70) does not match its printed averages,
  which would give a far larger one, and the groups differ greatly in sex.

**Meaning.** Contagion with borderline features is well supported. The project's existing contagion-against-perspective reading
points the right way. Its contagion half is firmer than its perspective half.

### 4.4 Autistic traits and borderline features

- **Overlap.** On an autism questionnaire, people with borderline personality disorder scored above controls (d = 1.08) and
  below autistic people. On a general empathy questionnaire they did not differ from controls, while autistic people scored
  much lower. The borderline group had only 23 people. Dudas and others, 2017 [17, F].
- **Not the same people.** Pooled diagnoses overlap little: 4% borderline among autistic people, 3% autistic among
  borderline. The authors could not settle whether misdiagnosis occurs. May and others, 2021 [18, A]. A later review found
  preliminary signs of raised autism in personality disorder. Gillett and others, 2023 [19, A].
- **What tells them apart.** The best direct comparison had 51 autistic and 51 borderline participants, all women or
  assigned female at birth. Barnicot and others, 2026 [20, F].

| Higher in the autistic group | Size | Higher in the borderline group | Size |
|---|---|---|---|
| Sensory differences | 1.19 | Identity difficulties | 1.36 |
| Social cognition difficulty | 1.10 | Distress when alone | 1.35 |
| Insistence on sameness | 1.10 | Losing control when distressed | 1.33 |
| Repetitive movement | 1.09 | No way to calm oneself | 1.18 |
| Camouflaging | 1.01 | Emotional reactivity | 1.06 |

- Five measures together sorted 95.1% of that sample correctly. It had left out people with clear signs of both, which makes
  sorting easier.
- Emotion difficulty is raised in both: higher in autistic people than in controls, milder than in borderline (724 people).
  Bemmouna and others, 2023 [21, A].
- Camouflaging did not separate the two among women in another study of 225. Gracia and others, 2026 [22, A]. The two
  studies disagree on this.
- RAADS-R rises with general distress. In 42 people admitted for severe self-harm, higher scores went with more anxiety,
  depression, trauma symptoms and relationship problems. Kildahl and others, 2025 [23, A].
- As a screen in mental health services, RAADS-R was "fair" (sensitivity 0.75, specificity 0.71). Its authors
  say it can guide referral. Brugha and others, 2020 [24, A].

**Meaning.** Sensory load and sameness point one way. Unsettled identity and trouble being alone point the other. Social and
emotional difficulty is shared ground and should not decide it.

### 4.5 Sociosexual orientation (SOI-R) with the others

**With autistic traits: more reserve about casual sex.**

- Among 199 adults, social autistic traits went with less interest in short-term partners: r = -0.32 in women, -0.11 in men.
  A path model supported the link. Del Giudice and others, 2010 [25, F].
- In 413 members of one sexual subculture, high autistic traits went with more restricted sociosexuality. Wignall and
  others, 2025 [26, A].
- 50 autistic adults reported lower libido than 53 others. Bejerot and Eriksson, 2014 [27, F].

**With empathy: little or nothing found directly.**

- In 300 men, the SOI-R and general empathy correlated at -0.10, too weak to be reliable. Herzberg and others, 2026 [28, F].
- Unrestricted sociosexuality is repeatedly tied to callous and manipulative traits, for example in Semenyna and others,
  2025 [29, A]. The project does not measure those, and they are not the same as low empathy.

**With borderline features: the act, not the orientation.**

- 40 women with borderline personality disorder protected themselves less in sex and had more compulsive sexual behaviour
  than 40 controls. Finkenstaedt and others, 2024 [30, A].
- In a Taiwanese cohort (669 patients), sexually transmitted infections were about four times as likely (hazard ratio 4.17).
  Chen and others, 2019 [31, A].
- I found no study that correlates the SOI-R with borderline features. One project measured both, but in separate samples.
  Birkás and others, 2020 [32, A].

**With masculine and feminine self-description: the best supported of the four.**

- In 1,457 heterosexual young adults, sexual **behaviour** followed masculine traits, whatever the person's sex.
  **Desire** followed sex only. **Attitude** followed both. Rammsayer and others, 2017 [33, A].
- In 403 students, more masculine traits went with less commitment and less sexual inhibition. León and others, 2021
  [34, F].
- In the 300 men above, SOI-R rose with assertive ("masculine") traits (0.22) and not with caring ("feminine") traits (0.01)
  [28, F].

### 4.6 Masculinity-femininity with empathy and autistic traits

- In those 300 men, empathy went with caring traits (about 0.5), and not with assertive ones (-0.05) [28, F].
- Autistic adults described themselves as less "masculine" in the sense of assertive and leading, both men and women. Their
  own sense of being gender-typical did not differ [27, F].
- **The catch.** These studies score masculine and feminine traits as two separate amounts. The AACS and the project's older
  rating are one line from masculine to feminine. One line cannot show "high in both" or "low in both". So these findings
  carry over only in part.

### 4.7 Wechsler profile with autistic traits and empathy

- **Processing speed is the replicated finding.** Autistic people score about one standard deviation below average on it,
  with reasoning in the typical range. Autistic adults averaged 86.7 on processing speed against about 97 on verbal and
  perceptual reasoning. Wilson, 2023 [35, F]. A second review of 31 studies agrees. Mortari Ferreira and others, 2026 [36, A].
- The lowest scores tend to be on Coding [35], the newer name for Digit Symbol. In 16 adults with high-functioning autism,
  Digit Symbol was relatively poor. Spek and others, 2008 [37, A].
- **Block Design high, Comprehension low** is the classic pattern. It was found in 35 autistic adults by Goldstein and
  others, 2001 [38, A]. It is not stable: Spek found Comprehension a relative **strength** in Asperger syndrome [37].
- Wilson says the profile is "not sufficiently sensitive or specific to use for diagnostic purposes" [35]. Siegel and
  others, 1996, say the same of IQ profiles in autism [39, A].
- **With empathy.** In people without autism, a test of reading eyes rises with verbal and full IQ (18 studies).
  Peñuelas-Calvo and others, 2019 [40, A]. That is a performance test, not the QCAE. I found no study linking the QCAE to
  Wechsler subtests.
- **With personality in general.** Intelligence relates weakly to personality: openness 0.20, neuroticism -0.09 (162,636
  people). Anglim and others, 2022 [41, A].

### 4.8 What the PAS claims, and its standing

**The claim.** Personality grows from how a person uses their abilities. Digit Span is read for Externalizer-Internalizer,
Block Design for Regulated-Flexible, Picture Arrangement for Role Adaptive-Role Uniform. Other subtests show how far each
was later compensated or modified (`docs/modules/pas.md`).

**The evidence.**

- The fullest review is by a PAS author. Krauskopf (reprinted 1999) lists failures as well as successes [42, F]:
  - One study of about 1,900 test records found no PAS pattern that matched college majors. Patients and students differed
    mainly in overall level.
  - Six of seven predictions failed in a study of heroin addicts.
  - Regulated-Flexible was "highly related" to field dependence, a known thinking style, though its predicted link to pain tolerance failed.
  - He concludes there is "a lot of evidence of validity, at least concurrent and construct", some of prediction, and that
    measurement reliability "really do[es] get in the way".
- The same review reports that Turner, Willerman and Horn (1976) concluded "mostly nonsupport", which Saunders (1982)
  disputed. I could not read either paper.
- An independent-journal study found the PAS picked out a patient group well and gave descriptions with "distinct
  resemblance" to another system. A PAS author was among its writers. Henrichs and others, 1982 [43, A].
- Externalizer-Internalizer related to inkblot measures in normal adults, but the correlations were "relatively poor".
  Lumpkin and others, 1986 [44, A].
- On the wider idea of reading subtest patterns: in 1,656 children, scatter did not help predict school achievement
  and shape added only 5 to 8%. The authors did not support the practice. Watkins and Glutting, 2000 [45, A].

**Honest standing.** A coherent theory with a modest, old and mostly in-house record. I found no modern independent
validation. I found none at all for the PAS questionnaire form; the project's scorer page itself says its key is
provisional (`docs/modules/pas-scorer.md`).

### 4.9 Self-report and language use

- A model built on the Facebook language of 66,732 people agreed with their own and with others' ratings, and added something
  beyond others' ratings. Park and others, 2015 [46, A].
- In 694 blogs, word use related to personality in many ways. Yarkoni, 2010 [47, A].
- Saying "I" more often goes with depression, but weakly (r = 0.10, 4,754 people). It marks general distress and not
  depression as such. Tackman and others, 2019 [48, A].
- **Borderline.** Results conflict. Simple word counts showed no consistent difference in self-reference; negative tone was
  higher than in non-psychiatric controls. Welch and others, 2024 [49, A]. A speech study found more first-person verbs and
  simpler sentences (33 patients, 31 controls). Felletár and others, 2025 [50, A].
- **Autistic traits.** 32 autistic adults used fewer feeling words than 32 others when answering emotional scenes. This went
  with autistic features but not with a questionnaire on naming feelings. Ryan and Cogan, 2023 [51, A].

**Meaning.** Text carries real but small signals. It is a second witness on distress and feeling. It cannot recover a QCAE,
RAADS-R or PAI-BOR score. I found no study that tried it on private journals against these instruments.

### 4.10 Consistency, insight, and the view from outside

- Inconsistent answers to like questions did **not** mark worse data on one major personality test. Protocols with high
  inconsistency were as reliable and valid as the others. Kurtz and Parrish, 2001 [52, A].
- Within-person consistency does help detect careless answering when carelessness is truly present. Goldammer and others,
  2024 [53, A]. The two fit together: carelessness makes inconsistency, but inconsistency does not prove carelessness.
- An unclear sense of self matters in borderline features. Bad moods led to urges to self-harm only when self-concept was
  unclear. Scala and others, 2018 [54, A]. This measures felt unclarity, not contradictory answers across tests. The step
  from one to the other is the project's own.
- On average, people do not rate themselves better than those who know them do (152 samples). Kim and others, 2019 [55, A].
- For borderline features, self and informant agree poorly, and informants saw them with more precision (1,387 people).
  Balsis and others, 2018 [56, A].
- For autistic traits, 62 autistic adults and their informants also agreed poorly. Watt and others, 2026 [57, A].

**Meaning.** A contradiction is worth keeping and asking about. It should not be scored as poor insight. A second person's
view adds real information.

### 4.11 The sky readings and the instruments

- 52 students could pick out their real personality-test profile, but not their real birth-chart reading. Wyman and Vyse,
  2008 [58, A].
- 733 students in two countries took seven scales. Sun sign showed no link, except anxiety in one of the two samples. Abdel-Khalek and Lester,
  2006 [59, A].
- A known trap: people who **know** what their sign should mean shift slightly towards it. Belief in astrology and
  extraversion correlated at 0.22 in "positive"-sign students. Chico and Lorenzo-Seva, 2006 [60, A].
- These tests mostly use Western Sun signs or charts. I opened no test of Jyotish periods, Sade Sati or birth stars against
  any instrument here, and none of Babylonian omens. A test of Indian astrologers is listed in section 10.

**Meaning.** Interplay of the sky readings with the instruments is symbolic. What they can honestly give is a **frame**: a
time window, an image, a name.

## 5. Three findings that touch the present build

1. **"Feels more than understands" is not only the autistic direction.** `docs/modules/qcae.md` calls a negative split "the
   autistic direction". Borderline patients show the same shape [13], and contagion is strongly raised there [12]. The split
   needs RAADS-R and PAI-BOR beside it before it is named.
2. **Agreement between QCAE and RAADS-R is partly built in.** The confirming rule in `modules/insights/rules/cross.json` says
   "Two separate instruments point the same way". They ask some near-identical questions (16 pairs), so some agreement comes
   from the wording. The agreement is still worth having; it is worth less than two independent witnesses.
3. **A very low Digit Symbol score is read as mood swings, and moves the borderline coordinate.** `episodic` in
   `modules/pas/signals.py` gives 1 for a very low score. It is one of up to five feed signals sharing a weight of 0.10, so it adds at
   most about 0.02 when all five are present. In autistic people, slow processing is the best replicated explanation [35, 36].
   No insight sets that reading beside the PAS one today.

I changed nothing. Each is a decision for the council or the owner.

## 6. The meeting points

**Strength** is one of: replicated, some studies, a single study, theory only, none. **Where** is the first sphere at which
both have arrived if data descends in the traditional order. On the side-pillar course (course C in `question.md`), most
right-with-left pairs first meet at Yesod instead, except where the Borderline feeds bring them to Tiferet.

**No row alters an instrument's value.** Each output is a new reading beside the originals, so that column is not repeated.
"Source's own limit" is filled only where a source states one.

| # | What meets | Where | Relation | Strength | Operation and named output | What it adds | Source's own limit |
|---|---|---|---|---|---|---|---|
| 1 | RAADS-R, PAI-BOR | Tiferet | Overlap, with parts that differ | Some studies; one direct comparison with large effects | **Told apart.** Set Sensory Motor and Circumscribed Interests against Identity Problems and Self-Harm, each on its own scale. Leave the shared social and mood scales out of the deciding. Four results: first pattern, second, both, neither | Says which of two roads leads to the same outward trouble | "Screening measures alone may be insufficient to differentiate between autism and BPD" [20] |
| 2 | QCAE cognitive, QCAE affective, RAADS-R | Gevurah | Contrast, then moderation | Replicated for the parts; some studies for the balance | **Empathy balance.** The existing split, plus how far it leans, read with or without high Social Relatedness | "Feels more than understands" as a lasting pattern, or as something needing another explanation | Self-rating is not a proxy for ability [4]. Totals need care [3] |
| 3 | QCAE Emotion Contagion, PAI-BOR Affective Instability | Tiferet | Overlap | Replicated | **Borrowed weather.** Both high: moods that swing and are also caught from others. Only one high: swings from within, or catching without swinging | Shows where a mood may be coming from | None stated |
| 4 | QCAE Perspective Taking, PAI-BOR Negative Relationships | Tiferet | Moderation | Replicated on tests; weak for self-report | **Reading or over-reading.** High self-rated reading beside stormy relationships raises the question of seeing too much in others | A question neither scale can raise alone | Self-rating is not a proxy for ability [4] |
| 5 | Digit Symbol, RAADS-R | Gevurah | One changes what the other means | Replicated for slow processing; theory only for the PAS reading | **Two explanations of pace.** A low score beside high RAADS-R carries both: slow processing, and the PAS mood reading | Stops one symbol being read one way only | "Not sufficiently sensitive or specific" for diagnosis [35] |
| 6 | Block Design and Comprehension, RAADS-R | Gevurah | Overlap | Some studies, conflicting | **Pattern first, people second.** Block Design above Comprehension beside high Social Relatedness | Little beyond RAADS-R itself | Profile not valid for diagnosis [39] |
| 7 | PAS Regulated-Flexible, QCAE Emotion Contagion | Chesed | Claimed overlap; tension when they differ | Theory only | **Insulation or openness.** Same direction: one temperament described twice. Opposite: held as a tension | A story about how the openness is handled | None stated |
| 8 | PAS Role Adaptive-Role Uniform, RAADS-R Social Relatedness | Gevurah | Claimed overlap | Theory only | **Role and cost.** Adaptive on the outside with high social difficulty: effort behind ease | Names a hidden cost | None stated |
| 9 | QCAE cognitive, RAADS-R Social Relatedness, both high | Gevurah | Tension | Theory only for this pairing | **Learned reading.** Says they read people, and social life still costs them. Exists now as an insight | Keeps a real contradiction in view | None stated |
| 10 | SOI-R facets, AACS or the masculine-feminine rating | Yesod | Overlap, different for each facet | Some studies, one large | **Wanted, allowed, done.** Read behaviour and attitude beside the masculine-feminine position. Leave desire out: it followed sex only | Tells a style of acting from a strength of wanting | None stated |
| 11 | SOI-R, RAADS-R | Netzach | Moderation | Some studies | **Two kinds of reserve.** Restricted by attitude, or willing in attitude and desire but with little behaviour beside high Social Relatedness | Separates "does not want" from "finds it hard to reach" | One study calls its result preliminary [26] |
| 12 | SOI-R behaviour above desire, PAI-BOR Self-Harm | Netzach | Overlap in risky acts | Some studies on sexual risk; none with the SOI-R | **Act ahead of wish.** Exists now as an insight | Marks sex as one place impulse may show | None stated |
| 13 | SOI-R, QCAE | Netzach | No known relation | A single study in men: near zero | None recommended | Nothing. An open attitude to sex is not low empathy | None stated |
| 14 | AACS or masculine-feminine rating, QCAE | Yesod | Overlap with caring traits | A single study in men; trait scales unlike the project's | **Inner image and warmth.** Position on the line beside affective empathy, noted when they part | Links the soul image to how a person meets others | None stated |
| 15 | AACS or masculine-feminine rating, RAADS-R | Yesod | Mostly no relation | A single study | None recommended | Self-perceived typicality did not differ | None stated |
| 16 | Self-rated and observer-rated position | Yesod | Two witnesses | Some studies that self and others differ; none on this trait | **Seen by self, seen by other.** The existing gap, carried as two views | The only outside view in the whole profile | None stated |
| 17 | Any self-report theme, the same theme in the person's text | Hod, or Yesod for later themes | Two witnesses | Replicated but small for mood and broad traits; conflicting for borderline | **Said and written.** Agree, differ, or not enough text. Best theme: distress and feeling words | Evidence in the person's own words | "I" words mark distress, not depression [48] |
| 18 | Da'at's differences, PAI-BOR Identity Problems | Tiferet | Possible overlap | Theory only for this link | **Held tension.** Two readings that disagree are carried as a pair, with the person's explanation, never averaged | Makes contradiction part of the portrait | Inconsistency did not mean invalid answers [52] |
| 19 | PAS compensation, Da'at's differences | Binah on down | Compensation | Theory only | **Learned against given.** A primitive and its compensated look shown as two layers | Depth: what was there first and what was learned | None stated |
| 20 | Jyotish periods, any retaken instrument | Any sphere | None known | None | **Dated window.** Mark which period a take fell in. No claim that the period caused the score | A timeline and an image | None stated |
| 21 | Babylonian omen lines, any instrument | Hod | None known | None | **Named image.** The omen stands beside the reading as a picture | Poetry and setting | None stated |

## 7. The ten most useful

Ranked by evidence first, then by what each adds to a final profile. Numbers in brackets are table rows.

1. **Told apart** (1). Borderline features and autistic traits, by the scales that differ. One direct study with large
   effects, others in support. It answers the profile's hardest question.
2. **Empathy balance** (2). Feeling against understanding, read in the light of RAADS-R. Parts replicated; the balance has
   some studies.
3. **Borrowed weather** (3). Contagion beside unstable mood. Replicated. Half of it already feeds Tiferet.
4. **Two explanations of pace** (5). Low Digit Symbol read two ways. Replicated for processing speed, theory for the PAS side.
   It corrects a one-sided reading in use now. It needs Wechsler scores, so many people will not have it.
5. **Wanted, allowed, done** (10). The SOI-R's three facets beside the masculine-feminine position. Some studies, one large.
6. **Two kinds of reserve** (11). SOI-R in the light of RAADS-R. Some studies, modest effects.
7. **Seen by self, seen by other** (16). Some studies that the second view adds something. None on this very trait. The
   data already exists.
8. **Said and written** (17). Replicated but small, and best on distress. High value, but the text reader is not built.
9. **Held tension** (18). Theory only for the link to identity. High value: it is the one operation that works at every
   sphere, and it keeps disagreement from being averaged away.
10. **Reading or over-reading** (4). Replicated on tests, weak from questionnaires. Useful as a question to the person.

**Just outside.** Row 14, inner image and warmth, would rise if the project measured masculine and feminine as two amounts. Row 12
already speaks as an insight.

**How they could travel.** Each output can be carried down like any other reading, beside the ones it came from. Rows 1 and 2
could then be read by the write-up and the soul image as well as by the insights. That turns today's end-of-line comments into
values that later spheres can use.

## 8. What is only symbolic, or only theory

**Symbolic** (no measured link found):

- Jyotish with every instrument, including the present rules that join Sade Sati or a Saturn period to Digit Symbol, empathy
  or the borderline criteria.
- The Babylonian reading with every instrument.
- The sphere at which any two dimensions meet. The order comes from the tradition. No study speaks to it.
- The four stages and two faces of the anima and animus. I searched for no test of these and cite none.

**Theory only** (a psychological claim, not tested for this pairing):

- PAS with QCAE, and PAS with RAADS-R, other than processing speed.
- PAS repression or "return to the primitive" with borderline criteria.
- Contradictory answers as a sign of an unsettled identity.

A symbolic meeting can still do honest work: a name, an image, a season. In this paper's terms it would not supply a value.

## 9. Sources read

Addresses beginning `europepmc.org` are the record pages of Europe PMC. I read those records through its search service.

**Empathy, autism, borderline**

1. Reniers, Corcoran, Drake, Shryane, Völlm (2011). https://europepmc.org/article/MED/21184334 [A]
2. Queirós, Fernandes, Reniers and others (2018). https://europepmc.org/article/MED/29856825 [A]
3. Gica, Büyükavşar, Iyisoy, Güleç (2021). https://europepmc.org/article/MED/34526847 [A]
4. Murphy, Lilienfeld (2019). https://europepmc.org/article/MED/31120296 [A]
5. Cusson, Meilleur, Bernhardt, Soulières, Mottron (2025). https://europepmc.org/article/MED/40743600 [A]
6. Song, Nie, Shi, Zhao, Yang (2019). https://europepmc.org/article/PMC/PMC6794557 [F, in part]
7. Shirayama, Matsumoto, Hamatani and others (2022). https://europepmc.org/article/MED/35210528 [A]
8. Moseley, Shalev, Gregory, Uzefovsky (2025). https://europepmc.org/article/PMC/PMC12851870 [F, in part]
9. Georgiou, Shalev, Fanti, Uzefovsky (2026). https://europepmc.org/article/MED/41652210 [A]
10. Shalev, Uzefovsky (2026). https://europepmc.org/article/MED/41274848 [A]
11. Raman, Ringold, Jayashankar and others (2023). https://europepmc.org/article/MED/37626517 [A]
12. Blunden, Henry, Pilkington, Pizarro-Campagna (2024). https://europepmc.org/article/MED/39236884 [A]
13. Harari, Shamay-Tsoory, Ravid, Levkovitz (2010). https://europepmc.org/article/MED/20045198 [A]
14. Bora (2021). https://europepmc.org/article/MED/34530941 [A]
15. Németh, Mátrai, Hegyi and others (2018). https://europepmc.org/article/MED/30248485 [A]
16. Axiaq, MacIntyre, Steele, Hayward (2025). https://pmc.ncbi.nlm.nih.gov/articles/PMC12242113/ [F; a conference abstract]
17. Dudas, Lovejoy, Cassidy, Allison, Smith, Baron-Cohen (2017). https://europepmc.org/article/PMC/PMC5590952 [F, in part]
18. May, Pilkington, Younan, Williams (2021). https://europepmc.org/article/MED/34608760 [A]
19. Gillett, Leeves, Patel, Prisecaru, Spain, Happé (2023). https://europepmc.org/article/MED/35986511 [A]
20. Barnicot, Thompson, Turner, Mandy, McCabe, Stark, Parker (2026). https://europepmc.org/article/PMC/PMC13087160 [F, in part]
21. Bemmouna, Lagzouli, Weiner (2023). https://europepmc.org/article/MED/38110995 [A]
22. Gracia, Resa, Timerman, Gómez (2026). https://europepmc.org/article/MED/41496675 [A]
23. Kildahl, Langjord, Pedersen and others (2025). https://europepmc.org/article/MED/40319453 [A]
24. Brugha, Tyrer, Leaver and others (2020). https://europepmc.org/article/MED/31899844 [A]

**Sociosexuality, masculinity-femininity**

25. Del Giudice, Angeleri, Brizio, Elena (2010). https://europepmc.org/article/PMC/PMC3153759 [F, in part]
26. Wignall, Moseley, McCormack (2025). https://europepmc.org/article/MED/37535338 [A]
27. Bejerot, Eriksson (2014). https://europepmc.org/article/PMC/PMC3909328 [F, in part]
28. Herzberg, Brunner, Wildfang, Troche (2026). https://europepmc.org/article/PMC/PMC13597548 [F, in part]
29. Semenyna, Vasey, Honey (2025). https://europepmc.org/article/MED/40032708 [A]
30. Finkenstaedt, Biedermann, Schröder and others (2024). https://europepmc.org/article/MED/38329531 [A]
31. Chen, Lin, Wang and others (2019). https://europepmc.org/article/MED/30981998 [A]
32. Birkás, Meskó, Zsidó, Ipolyi, Láng (2020). https://europepmc.org/article/MED/32581952 [A]
33. Rammsayer, Borter, Troche (2017). https://europepmc.org/article/MED/27834495 [A]
34. León, Abengózar Sánchez, Augusto-Landa, García-Martínez (2021). https://europepmc.org/article/PMC/PMC8345740 [F, in part]

**Wechsler profiles and the PAS**

35. Wilson (2023). https://pmc.ncbi.nlm.nih.gov/articles/PMC11110614/ [F, in part, through a page-reading tool]
36. Mortari Ferreira, de Souza Silva and others (2026). https://europepmc.org/article/MED/41590022 [A]
37. Spek, Scholte, van Berckelaer-Onnes (2008). https://europepmc.org/article/MED/17879152 [A]
38. Goldstein, Beers, Siegel, Minshew (2001). https://europepmc.org/article/MED/11686649 [A]
39. Siegel, Minshew, Goldstein (1996). https://europepmc.org/article/MED/8863091 [A]
40. Peñuelas-Calvo, Sareen, Sevilla-Llewellyn-Jones, Fernández-Berrocal (2019). https://europepmc.org/article/MED/30406435 [A]
41. Anglim, Dunlop, Wee, Horwood, Wood, Marty (2022). https://doi.org/10.31234/osf.io/ar6g3 [A, preprint record]
42. Krauskopf, "Validity and the PAS Since 1973" (reprinted 1999). https://www.pasf.org/pasfj/valid.pdf [F, in the project's
    own copy, `knowledgebase/pasf/pasfj/valid.pdf.md`]
43. Henrichs, Krauskopf, Amolsch (1982). https://europepmc.org/article/MED/16367638 [A]
44. Lumpkin, Pasternak, Cooper, Pasnak (1986). https://europepmc.org/article/MED/3748728 [A]
45. Watkins, Glutting (2000). https://europepmc.org/article/MED/11147107 [A]

**Language, consistency, other people's views**

46. Park, Schwartz, Eichstaedt and others (2015). https://europepmc.org/article/MED/25365036 [A]
47. Yarkoni (2010). https://europepmc.org/article/MED/20563301 [A]
48. Tackman, Sbarra, Carey and others (2019). https://europepmc.org/article/MED/29504797 [A]
49. Welch, Luo, Ambroise and others (2024). https://europepmc.org/article/MED/39536504 [A]
50. Felletár, Vincze, Gosztolya and others (2025). https://europepmc.org/article/MED/41250263 [A]
51. Ryan, Cogan (2023). https://europepmc.org/article/MED/35394243 [A]
52. Kurtz, Parrish (2001). https://europepmc.org/article/MED/11393463 [A]
53. Goldammer, Stöckli, Escher, Annen, Jonas, Antonakis (2024). https://europepmc.org/article/MED/39147948 [A]
54. Scala, Levy, Johnson and others (2018). https://europepmc.org/article/MED/29388895 [A]
55. Kim, Di Domenico, Connelly (2019). https://europepmc.org/article/MED/30481113 [A]
56. Balsis, Loehle-Conger, Busch, Ungredda, Oltmanns (2018). https://europepmc.org/article/MED/28857585 [A]
57. Watt, Weber, Lim, Young (2026). https://europepmc.org/article/MED/41910940 [A]

**Astrology**

58. Wyman, Vyse (2008). https://europepmc.org/article/MED/18649494 [A]
59. Abdel-Khalek, Lester (2006). https://europepmc.org/article/MED/16796119 [A]
60. Chico, Lorenzo-Seva (2006). https://europepmc.org/article/MED/17305205 [A]

## 10. What I could not open, find or check

**Not opened.** The session's network does not reach these pages. I saw only a search engine's summary, except for Turner,
where I saw the record with no abstract. Nothing in sections 6 and 7 rests on them.

| Source | What the search summary said | Address |
|---|---|---|
| Carlson (1985), *Nature*, double-blind test of astrology | Astrologers matched charts to personality tests no better than chance. Later writers dispute the analysis | https://doi.org/10.1038/318419a0 |
| Narlikar and others (2009), *Current Science* | Indian astrologers judged birth charts slightly worse than a coin toss | https://dspace.sctimst.ac.in/items/3265748c-7e53-44ed-b8fa-2616bb56f8fc |
| Hartmann, Reuter, Nyborg (2006) | No link between birth date and personality or intelligence in over 15,000 people | https://nlsinfo.org/bibliography |
| Koutsoumpis and others (2022), *Psychological Bulletin* | Word categories explained about 5% of self-rated personality, more of others' ratings | https://research.tilburguniversity.edu/en/publications/the-kernel-of-truth-in-text-based-personality-assessment-a-meta-a/ |
| A 2015 study of autistic-like traits and sociosexuality (authors not seen) | More restricted sociosexuality in 107 men with higher traits | https://link.springer.com/article/10.1007/s40750-015-0034-4 |
| A 2015 study of empathy and sociosexuality (authors and date not confirmed) | Higher cognitive empathy went with **higher** sociosexuality, more so with high affective empathy. It would qualify row 13 | https://link.springer.com/article/10.1007/s40806-015-0027-3 |
| Turner, Willerman, Horn (1976) on the PAS | Reported as mostly non-supporting by Krauskopf [42] | https://europepmc.org/article/MED/956429 |

**Searched for and not found:**

- Any study that gives RAADS-R, QCAE and PAI-BOR to the same people. Row 1 is assembled from studies using sister scales.
- QCAE with PAI-BOR; SOI-R with any borderline measure; QCAE with Wechsler subtests; the AACS with anything here.
- PAS with QCAE, RAADS-R or borderline features.
- Private journals compared with any of these instruments.

**Limits of this paper:**

- Most sources were read as abstracts. Abstracts show the main result and hide weaknesses.
- One reader did the searching and the rating. No second person checked the ratings.
- The searches were targeted, not a systematic review. Contrary studies may exist.
- No operation was tried on real or sample profiles. How often each would say something is unknown.
- I did not read the other seats' papers. I did not test any route through the tree.
