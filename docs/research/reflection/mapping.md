# Reflection: which exercise for which profile (a proposal)

**Rows 7 and 27 are in force (decision J-R1). The other rows are still proposed.** Each row's status, and the reason for it, is in `modules/reflection/mapping.json`. The table was written on 2026-12-26.

## How to read it

- **Signal** is a profile key or an insight id from this repository. An insight id is "on" when its own rule is true. Its cut-offs already exist in the insights rules.
- A key that starts with "polar" is one of the two-pole lines in `docs/design/polar-axes.md`. Its position runs from -1 to +1. No cut-off exists for "leans toward a pole", so the table only names the pole. `borderline.states.anxiety` and `borderline.cptsd.negative_self_concept` have no cut-off either. This is question 4 in `README.md`.
- **First** and **second** are exercise ids. Their steps and sources are in `exercises.md`.
- **Basis** is one of three:
  - **Published, close**: a study tested this exercise, or something close to it, with people like this.
  - **Published, whole treatment**: a study tested a whole course of treatment with people like this. The exercise is one part of it, so the study does not show what the exercise does alone.
  - **Judgement**: the pairing is the researcher's own. This round found no study that supports it, and it did not search for each row separately.

## The table

| # | Signal | First | Second | Why | Basis | Source |
|---|---|---|---|---|---|---|
| 1 | BL-STATE-DEPRESSIVE; `borderline.states.depressive` | activity_record | activity_plan | Recording the day and then planning valued activities is the core of a treatment made for low mood. | Published, close | Wang and Feng 2022, a review. The studies had a therapist or a programme, and many were small. |
| 2 | `borderline.states.depressive` with `borderline.states.anxiety` | thought_record | problem_solving | Looking at a thought twice is the main tool for re-examining thoughts. | Published, close, for the first. Judgement for the second. | Ezawa and Hollon 2023: across 4 studies and 353 clients, more of this work in therapy went with better results (r = .35). That is a link, not proof of cause. |
| 3 | BL-CORE-EMOTION | opposite_action | chain_analysis | Both start from an emotion and the urge it brings. | Published, close, and mixed | Sauer-Zavala et al. 2020: 8 adults. Five of 8 kept or improved their gains, but the group tests were not significant. |
| 4 | BL-DSM-6-HIGH; `polar.mood` toward "moods and temper swing" | check_facts | chain_analysis | A fast shift is easier to follow when the event and the reading of it are written apart. | Published, whole treatment | Neacsiu et al. 2010: 108 women. Use of the skills explained the fall in depression. |
| 5 | BL-DSM-8-HIGH | opposite_action | check_facts | Anger brings a clear urge, which can be checked and reversed. | Published, whole treatment | Neacsiu et al. 2010: use of the skills explained the gain in control of anger, but not changes in how anger was held in or shown. |
| 6 | RAADSR-TOTAL together with `polar.mood` toward "moods and temper swing" | chain_analysis | check_facts | The order of events is laid out one link at a time. | Published, whole treatment | Bemmouna et al. 2025: 63 autistic adults. Regulation of emotion improved against a waiting list. |
| 7 | RAADSR-TOTAL | step_checklist | self_monitoring_goal | Written steps and self-recording have been studied with autistic people. | Published, close | Aydin et al. 2024: 15 studies, very large effect, weak study quality, average age 14. Li et al. 2023: 16 studies. The people were taught the method by someone else. |
| 8 | RAADSR-TOTAL together with `polar.stress` toward "comes apart under pressure" | values_ratings | thought_naming | Paper exercises on values and on distance from thoughts were part of a course for autistic adults. | Published, whole treatment | Pahnke et al. 2023: 39 autistic adults. Stress fell against usual care. Depression and anxiety did not differ. |
| 9 | `borderline.cptsd.negative_self_concept` | qualities_record | values_writing | A log of good evidence answers a poor view of oneself. | Published, whole treatment | Griffioen et al. 2017: 30 people. The course with this log raised self-esteem, and so did the other course. There was no untreated group. |
| 10 | BL-DSM-4-HIGH; `polar.care` toward "impulsive, acts against myself" | pros_cons_urge | chain_analysis | The urge is weighed before it is acted on, and afterwards the path to it is traced. | Judgement | |
| 11 | BL-DSM-1-HIGH | check_facts | thought_naming | The fear of being left is set beside what happened. | Judgement | |
| 12 | BL-DSM-2-HIGH; `polar.bonds` toward "stormy, clinging relationships" | request_script | chain_analysis | A request that is written first is easier to make plainly. | Judgement | |
| 13 | BL-DSM-3-HIGH; BL-CORE-IDENTITY; `polar.self` toward "unsure of who I am" | values_writing | stand_for | Writing what matters gives a line to come back to. | Judgement | |
| 14 | BL-DSM-7-HIGH | bulls_eye | activity_record | It shows which part of life is far from what the person values. | Judgement | |
| 15 | `borderline.states.anxiety`; `polar.ease` toward "shy, nervous with people" | test_a_prediction | thought_record | A feared outcome is written down, tried and compared. | Judgement | Clément et al. 2019 is a plan for a trial of this in social anxiety. It reports no result. |
| 16 | `polar.stress` toward "comes apart under pressure" | problem_solving | support_contract | One problem is cut into steps, and help is named. | Judgement | |
| 17 | RAADSR-SM; `raadsr.polar.senses` toward "my senses are easily overwhelmed" | abc_log | cue_plan | The log shows which surroundings come before the overload. The plan changes them. | Judgement | |
| 18 | X-BORDERLINE-OR-SENSORY | abc_log | chain_analysis | The insight says two causes are possible. The log collects what tells them apart. | Judgement | |
| 19 | `polar.focus` toward "easily distracted" | cue_plan | step_checklist | A cue in the right place, and a list to come back to. | Judgement | |
| 20 | `polar.open` toward "keeps my feelings to myself" | request_script | values_writing | The person finds the words on paper first. | Judgement | |
| 21 | `polar.fits` toward "changes myself to fit in" | toward_away | stand_for | It separates what is done to escape discomfort from what is done for its own sake. | Judgement | |
| 22 | QCAE-EC-HIGH | thought_naming | check_facts | It puts some distance between the person and a mood they caught from someone else. | Judgement | |
| 23 | QCAE-PT-LOW | request_script | problem_solving | The other person's side gets its own line on the page. | Judgement | |
| 24 | SOIR-BEHAVIOR-OVER-ATTITUDE | bulls_eye | toward_away | The insight is a gap between acts and values. The exercise measures such a gap. | Judgement | |
| 25 | PAS-REPRESSION | toward_away | values_writing | The insight speaks of a tension the person cannot trace. The exercise lists what they do to get away from it. | Judgement | |
| 26 | JOURNAL-SPARSE | cue_plan | self_monitoring_goal | It turns "write more often" into a place and a time. | Judgement | |
| 27 | None of the above | values_ratings | activity_plan | Neither needs a difficulty to start from. | Judgement | |

Nine of the 27 rows rest on published evidence in some way (rows 1 to 9). Of these, rows 1, 2, 3 and 7 are close to the exercise itself. The other 18 are judgement.

**Left out on purpose: self-harm.** BL-SELF-HARM-MARKED, BL-DSM-5-HIGH and `borderline.flags.self_harm_positive` have no row. Other rows can still be on for the same person. Which exercise such a person gets, if any, is question 3 in `README.md`.

## How the day's hand could feed the choice

This is judgement, not evidence.

1. The person answers a hand of 7 cards. The plan already proposes that the journal prompt comes from the card they hesitated on (L10).
2. Most questions sit on one of the 21 lines. The file `modules/polar/data/key.json` says which. So the hesitated card points to a line, and the line points to a row above.
3. Example: the person hesitates on "It can be very intimidating for me to talk to more than one person at the same time." That question is on the line EASE. Row 15 offers `test_a_prediction`.
4. This needs time on card to be recorded. That is point L11 in `docs/design/open-points.md`, which is still open.
5. Not every line has a row, and some questions are on no line. Then the choice falls back to the profile.

## How an open conflicting-answers prompt could feed the choice

This is judgement, not evidence.

1. The consistency check lists pairs of answers that point different ways in `consistency.divergences`. The count still without an explanation is `consistency.unexplained`. The insight is NEXT-DIVERGENCES.
2. Phase 14 will ask the person to explain such a pair. That prompt stays as it is planned.
3. The exercise can follow it. `check_facts` fits most pairs: the two answers go in as facts, and the person writes what they made of each.
4. If both answers are about the same kind of situation at different times, `abc_log` fits better, because it collects new examples.
5. The explanation and the exercise would both be journal entries, so the later analysis reads them together.

## A proposed order when several rows are on

1. An open conflicting-answers prompt.
2. The card the person hesitated on today.
3. The insight that is on with the highest strength. The insights engine already gives each one a strength.
4. A polar line that leans to a named pole.
5. Row 27.

If the first exercise was done recently, the second is offered. How long "recently" is has not been set.

## Sources named in the table

All of these were opened and read online on 2026-12-26, some of them in part. `README.md` says how.

- Aydin, O., Sulu, M. D., & Ari-Arat, C. (2024). A Meta-Analysis of Self-Management Interventions in Teaching Daily Living Skills to Autistic Individuals. *Journal of Autism and Developmental Disorders*, 55(7), 2377-2392. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12167301/>
- Bemmouna, D., Rabot, E., Coutelle, R., Lefebvre, F., Weibel, S., & Weiner, L. (2025). Dialectical Behaviour Therapy to Treat Emotion Dysregulation in Autistic Adults without Intellectual Disability: A Randomised Controlled Trial. *Psychotherapy and Psychosomatics*, 94(4), 247-262. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12083952/>
- Clément, C., Lin, J., & Stangier, U. (2019). Efficacy of Behavioral Experiments in Cognitive Therapy for Social Anxiety Disorder: Study protocol for a randomized controlled trial. *Trials*, 20. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6921437/>
- Ezawa, I. D., & Hollon, S. D. (2023). Cognitive restructuring and psychotherapy outcome: A meta-analytic review. *Psychotherapy*, 60(3), 396-406. <https://pmc.ncbi.nlm.nih.gov/articles/PMC10440210/>
- Griffioen, B. T., van der Vegt, A. A., de Groot, I. W., & de Jongh, A. (2017). The Effect of EMDR and CBT on Low Self-esteem in a General Psychiatric Population. *Frontiers in Psychology*, 8, 1910. <https://pmc.ncbi.nlm.nih.gov/articles/PMC5682328/>
- Li, Y.-F., Byrne, S., Yan, W., & Ewoldt, K. B. (2023). Self-Monitoring Intervention for Adolescents and Adults with Autism: A Research Review. *Behavioral Sciences*, 13(2), 138. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9952041/>
- Neacsiu, A. D., Rizvi, S. L., & Linehan, M. M. (2010). Dialectical behavior therapy skills use as a mediator and outcome of treatment for borderline personality disorder. *Behaviour Research and Therapy*, 48(9), 832-839. <https://pmc.ncbi.nlm.nih.gov/articles/PMC2914145/>
- Pahnke, J., Jansson-Fröjmark, M., Andersson, G., Bjureberg, J., Jokinen, J., Bohman, B., & Lundgren, T. (2023). Acceptance and commitment therapy for autistic adults: A randomized controlled pilot study in a psychiatric outpatient setting. *Autism*, 27(5), 1461-1476. <https://pmc.ncbi.nlm.nih.gov/articles/PMC10291362/>
- Sauer-Zavala, S., Cassiello-Robbins, C., Woods, B. K., Curreri, A., Wilner, J. G., & Rassaby, M. (2020). Countering Emotional Behaviors in the Treatment of Borderline Personality Disorder. *Personality Disorders*, 11(5), 328-338. <https://pmc.ncbi.nlm.nih.gov/articles/PMC7483202/>
- Wang, X., & Feng, Z. (2022). A Narrative Review of Empirical Literature of Behavioral Activation Treatment for Depression. *Frontiers in Psychiatry*, 13, 845138. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9082162/>
