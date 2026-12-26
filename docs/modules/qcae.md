# QCAE: Questionnaire of Cognitive and Affective Empathy

**Source of record:** Reniers, R. L., Corcoran, R., Drake, R., Shryane, N. M., & Völlm, B. A.
(2011). The QCAE: a Questionnaire of Cognitive and Affective Empathy. *Journal of Personality
Assessment, 93*(1), 84–95. https://doi.org/10.1080/00223891.2010.528484

Items and scoring as listed by EMERGE: https://emerge.ucsd.edu/r_3punmrvubfwa4xc/

The item numbers below are EMERGE's, which lists the items grouped by subscale and numbers them
1–31 in that order. The published form uses a different item order. What independent sources
establish about the published form:

- Reverse-scored items: one Online Simulation item and three of the four Peripheral
  Responsivity items (McDonald, UNSW outcome-measure sheet for the QCAE; Queirós et al., 2018,
  *PLoS ONE* 13(6): e0197755). This matches the key below (17; 24, 25, 27).
- Published numbering by source scale: items 1–6 come from the Interpersonal Reactivity Index,
  7–14 from the Empathy subscale of the Impulsiveness-Venturesomeness-Empathy Inventory, 15–29
  from the Empathy Quotient, 30–31 from the Hogan Empathy Scale (UNSW sheet).
- In the published numbering Peripheral Responsivity is items 2, 11, 17 and 29, and item 17 is
  "It is hard for me to see why some things upset people so much" (Queirós et al., 2018). That
  item is number 27 below.

The full published item order is printed in Reniers et al. (2011), which is not in hand.

## Construct

A 31-item measure of empathy. Its items come from the Interpersonal Reactivity Index, the
Impulsiveness Venturesomeness Empathy Inventory, the Empathy Quotient and the Hogan Empathy
Scale. It has two scales, Cognitive Empathy and Affective Empathy, each split into subscales.
It was tested in the United Kingdom with female and male adolescents and adults.

## Response options

1 Strongly disagree · 2 Slightly disagree · 3 Slightly agree · 4 Strongly agree

Items marked * are reverse scored.

## Items

### Cognitive Empathy

**Perspective Taking**

1. I can easily work out what another person might want to talk about.
2. I can tell if someone is masking their true emotion.
3. I can sense if I am intruding, even if the other person does not tell me.
4. I am good at predicting how someone will feel.
5. I am good at predicting what someone will do.
6. I am quick to spot when someone in a group is feeling awkward or uncomfortable.
7. I can pick up quickly if someone says one thing but means another.
8. I can easily tell if someone else is interested or bored with what I am saying.
9. I can easily tell if someone else wants to enter a conversation.
10. Other people tell me I am good at understanding how they are feeling and what they are
    thinking.

**Online Simulation**

11. I try to look at everybody's side of a disagreement before I make a decision.
12. Before criticizing somebody, I try to imagine how I would feel if I was in their place.
13. When I am upset at someone, I usually try to "put myself in his shoes" for a while.
14. I always try to consider the other fellow's feelings before I do something.
15. I sometimes try to understand my friends better by imagining how things look from their
    perspective.
16. I can usually appreciate the other person's viewpoint, even if I do not agree with it.
17. I sometimes find it difficult to see things from the "other guy's" point of view.*
18. Before I do something I try to consider how my friends will react to it.
19. I find it easy to put myself in somebody else's shoes.

### Affective Empathy

**Emotion Contagion**

20. I am happy when I am with a cheerful group and sad when the others are glum.
21. It worries me when others are worrying and panicky.
22. People I am with have a strong influence on my mood.
23. I am inclined to get nervous when others around me seem to be nervous.

**Peripheral Responsivity**

24. I usually stay emotionally detached when watching a film.*
25. I am usually objective when I watch a film or play, and I don't often get completely
    caught up in it.*
26. I often get deeply involved with the feelings of a character in a film, play, or novel.
27. It is hard for me to see why some things upset people so much.*

**Proximal Responsivity**

28. I often get emotionally involved with my friends' problems.
29. Friends talk to me about their problems as they say that I am very understanding.
30. It affects me very much when one of my friends seems upset.
31. I get very upset when I see someone cry.

## Scoring

| Score | Items | Range |
|---|---|---|
| Perspective Taking | 1–10 | 10–40 |
| Online Simulation | 11–19 (17 reversed) | 9–36 |
| **Cognitive Empathy** | Perspective Taking + Online Simulation | 19–76 |
| Emotion Contagion | 20–23 | 4–16 |
| Peripheral Responsivity | 24–27 (24, 25, 27 reversed) | 4–16 |
| Proximal Responsivity | 28–31 | 4–16 |
| **Affective Empathy** | the three affective subscales | 12–48 |
| **Total QCAE** | Cognitive + Affective | 31–124 |

Reverse scoring on the 4-point scale: 1 ↔ 4, 2 ↔ 3.

## Profile dimensions

`qcae.perspective_taking`, `qcae.online_simulation`, `qcae.cognitive`,
`qcae.emotion_contagion`, `qcae.peripheral_responsivity`, `qcae.proximal_responsivity`,
`qcae.affective`, `qcae.total`

MatrixConformity also stores a derived `qcae.split`. It is the gap between the cognitive and
affective scores, each first expressed as a fraction of its own range. This is a project
addition; it is not part of the published instrument.

Two more keys of the QCAE take (2026-12-12; docs/VISION.md, fifteenth and sixteenth statements: no
tested value outside the registry, and each reading in its home module's namespace):

- `qcae.perspective_taking_stability` (0–1, proposed): how well perspective taking holds when the
  person is stirred up, from the six PT-arousal items of the draft `borderline_pas` exam. It was kept
  in the take's `extra.proposed` until then.
- `qcae.contagion_vs_perspective` (0–1, proposed, `modules/qcae/signals.py`): the mean of emotion
  contagion on its range and perspective-taking weakness. It was the Borderline feed signal
  `qcae_signature`; Borderline's coordinate now reads it from here.

The spread of perspective taking across takes is not stored (nineteenth statement: a value made from
the module's own values that nothing reads); the function pt_spread in modules/qcae/scoring.py computes it
on request.

**What a new take stores (2026-12-19, docs/design/essence.md, Build plan group 3).** The answers (31, and the six
perspective-under-arousal answers when the session gave them; the profile store files both as answer rows), the
provenance, and `readings_version` (the version of modules/qcae/readings.py). No `qcae.*` value: the ten readings
(`qcae.perspective_taking`, `online_simulation`, `cognitive`, `emotion_contagion`, `peripheral_responsivity`,
`proximal_responsivity`, `affective`, `split`, `perspective_taking_stability` and `contagion_vs_perspective`) are worked
out by `work_out` in modules/qcae/readings.py when the vessel is opened, equal to what the scorer made.
`qcae.total` is removed (held "removed"; nothing reads it): it is dropped when any take is opened. When the session
gave no perspective-under-arousal answers and an earlier one did, the take records where it carried the group over from
(`carried_over` in its observation) and still keeps its copy of the six rows in `extra`: dropping it is not ruled by the owner. A take stored before keeps its stored readings
and opens exactly as before. The scorer in modules/qcae/scoring.py still makes every value; the exam runner leaves out
what the opening can make (`Pipeline.essence_only` in server/examrunner/pipeline.py).

## Decisions council rulings (proposed)

`docs/audit/decisions-council/resolution.md` §6 and `rulings.json` `keys.qcae`; proposed until the owner ratifies them.

- **`qcae.split`** = `(qcae.cognitive − 19) / 57 − (qcae.affective − 12) / 36`, range −1 to 1.
  Positive: cognitive above affective (the narcissistic / antagonistic direction of OBJECTIVE
  §2.7); negative: affective above cognitive (the autistic direction). It is the range-normalised
  gap, not the gap between raw totals.
- **Counted once in fidelity:** the clarity cross-check `qcae.cognitive` / `raadsr.social_relatedness`
  is skipped in `K_m` when the consistency module compared the group
  `qcae_cognitive-raadsr_social_relatedness` (`docs/visualizer/clarity-and-scene.md` §2.4).

Added on 2026-12-20 (group 7 of the essence change, docs/design/essence.md; resolutions X4 and T1 of docs/OPEN-ITEMS.md, decided by delegation): QCAE works out its share of three polar lines: `qcae.polar_share.READ`, `qcae.polar_share.FEEL` (from the 31 answers) and `qcae.polar_share.STRESS` (from the six perspective-under-arousal answers), each six numbers. Nothing of this is stored by any take: it is worked out when the vessel is opened, by `modules/polar/home.py` (a library over `modules/polar/score.py`), held `passage` in the registry, and leaves on this sphere's first channel with its other readings. A person's screen shows none of it. A take with no answers of the sphere has none, and an old take (stored before its answers) none. See docs/modules/polar.md and docs/design/polar-axes.md section (g).
