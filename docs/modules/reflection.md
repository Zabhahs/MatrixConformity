# Reflection: the guided exercises

Phase 13b. Code and data are in `modules/reflection/`.

**Two of the 27 rows are on: row 7 and the default row 27.** The owner decided this by
delegation (decision J-R1). Rows that rest on published evidence, and have a trigger that can be read
today, are on. Rows that are the researcher's judgement, or need a cut-off nobody has set, stay
proposed. A person who marked self-harm is offered what everyone is offered. The 8 empty prompts stay
empty.

Each row in `mapping.json` has its own `status`. Only a row marked "approved" chooses. To switch a row
off, write "proposed" as its status. To switch one on, write "approved". Its `basis` says why it is on
or off.

## What is built

- `exercises.json`: the 22 exercises, copied from the research file without changes.
- `mapping.json`: the 27 rows of the table, each with its status, and the entry for a conflicting-answers prompt.
- `select.py`: picks one exercise for one day. The top of the file lists what it takes and returns.

The server route and the screen are outside this module (see "The route and the screen", at the end).

## How an exercise is chosen

Only an exercise with wording for every prompt can be chosen, and only an approved row or entry chooses.
The sources are tried in this order. Today only 3 and 4 can choose.

1. An open conflicting-answers prompt. It offers the "before, during, after" exercise (`abc_log`).
   "What happened and what I made of it" comes first once its prompt is written.
2. The card the person hesitated on in today's hand. That is the slowest card, when it took at least
   twice the hand's middle time. Its line points to the rows about that line.
3. The rows whose insight has fired.
4. The last row (row 27), when none of the above has an exercise to offer.

In each row the first exercise is offered. The second is offered if the first was done yesterday.
When several exercises qualify, the account and the date pick one.
Yesterday's exercise is not repeated when another one qualifies.

The same day gives the same exercise. The choice is made from what was known when the person's day
began, at their midnight. A questionnaire finished today counts from tomorrow. A page of yesterday's
that reaches the server today does not move today's choice. Four things still can: a new time zone, a
deleted page of yesterday's exercise, a finish begun yesterday and completed today, and a change to
the table or the rules while the day runs.

The research also proposed taking the strongest insight first. That is not done. The account and the
date choose among all the insights that have rows.

The screen gets the title, the minutes, the prompts and the fields. It gets no method name and no source.

## Which rows are on

| Row | On when | Offered today | Evidence |
|---|---|---|---|
| 7 | RAADSR-TOTAL has fired | `self_monitoring_goal` (`step_checklist` has an empty prompt) | Published, close |
| 27 | no other row that is on has an exercise to offer | `activity_plan` (`values_ratings` has an empty prompt) | The default row |

- Row 7 stands on Li and colleagues (2023), a review of 16 studies in which autistic adolescents and adults
  recorded their own behaviour. That is what `self_monitoring_goal` asks. In the studies someone else taught
  the method, so they do not show what it does alone. Most of the exercise's steps come from another article.
- Row 7's cut-off is 65, the one the questionnaire's authors published.

## Which rows are off, and why

### Rows with published evidence that need a cut-off nobody has set

| Row | Keyed on | What is missing |
|---|---|---|
| 1 | BL-STATE-DEPRESSIVE, `borderline.states.depressive` | The insight's cut-off, 0.5, is only proposed |
| 2 | `borderline.states.depressive` with `borderline.states.anxiety` | The values have no cut-off |
| 4 | BL-DSM-6-HIGH, `polar.mood` | The insight's cut-off, 0.75, is only proposed. The line has none |
| 5 | BL-DSM-8-HIGH | The insight's cut-off, 0.75, is only proposed. Both exercises also have an empty prompt |
| 6 | RAADSR-TOTAL with `polar.mood` | The line has no cut-off |
| 8 | RAADSR-TOTAL with `polar.stress` | The line has no cut-off |
| 9 | `borderline.cptsd.negative_self_concept` | The value has no cut-off |

- The app does not ask the questionnaires behind the values of rows 1, 2 and 9. A cut-off alone will not
  bring those rows to life.
- `borderline.cptsd.negative_self_concept` has a threshold inside one insight rule, together with two
  other values. The research did not count it, and neither does this module.
- A row keyed on a profile value alone also needs a change in `select.py`, which reads no profile value.

### Row 3: the exercise on offer is not the one the study tested

Row 3 is keyed on BL-CORE-EMOTION. Its published study tested acting against an emotion's urge
(`opposite_action`), whose words are not yet supplied. The row would offer `chain_analysis` instead, and
that pairing is the researcher's judgement. So the row stays proposed.

- The insight compares three groups of answers and takes the largest. It has no cut-off, so it also fires
  for a person whose answers are all at zero.
- One of the 12 answers in its emotion group is about hurting oneself when upset.

### Rows that are the researcher's judgement

Rows 10 to 26, and the entry for a conflicting-answers prompt. The research found no study for these
pairings. Rows 15, 16, 19, 20 and 21 also have no trigger that can be read today. The same is true of the
conflicting-answers entry, because the server passes no open prompt to the choice.

### Exercises waiting for wording

One prompt is empty in each.

| Exercise | Empty step |
|---|---|
| `check_facts` | 1 |
| `opposite_action` | 4 |
| `pros_cons_urge` | 1 |
| `thought_record` | 6 |
| `test_a_prediction` | 4 |
| `cue_plan` | 4 |
| `step_checklist` | 4 |
| `values_ratings` | 3 |

- A row that is on never offers one of these. It offers its other exercise.
- Rows 7 and 27 each have one exercise with wording, so each offers the same one every day.

### Open points for the owner

- Some number scales have no range in the sources. `activity_record` and `activity_plan` have two
  each. Until a range is set, the screen draws them as plain number boxes.
- Self-harm has no row and no special case. A person who marked it is offered what everyone is offered,
  from the rows that are on for them. Today that is `self_monitoring_goal` or `activity_plan`.

## How to change each

| To change | Edit |
|---|---|
| a prompt, a title, minutes, a scale's range | `modules/reflection/exercises.json` |
| who is offered what, and whether a row is on (its `status`) | `modules/reflection/mapping.json` |
| the order of the sources, or a cut-off | `modules/reflection/select.py` (`_tiers`, `_on`) |
| what "hesitated" means | `modules/homunculus/lines.py` (`LINGER_RATIO`, shared with the Homunculus) |

When writing an empty prompt, also set that step's and that exercise's wording status.

Check a change from `modules/` with `python3 -m unittest discover -s reflection/tests -t .`

## The route and the screen

The code is `server/examrunner/reflection.py`. The screen is the Reflection part of the journal
(`ui/prototype/js/live/journal.js`).

| Route | Does |
|---|---|
| `GET /api/me/reflection/today` | `{exercise, done_today}`. `exercise` is `{id, title, minutes, steps: [{prompt, fields}], reason}` or null |
| `POST /api/me/reflection` | `{exercise_id, answers: {field name: value}, op_id, at?}`. Keeps one journal entry of kind `reflection` with the exercise id. A value is text, a number, or a list of those. The same `op_id` twice keeps one entry. 400 for an unknown exercise, one without wording for every prompt, or no answer at all |

- The day is the date in the account's time zone, or the UTC date when it has none.
- The insights are the ones that had fired on the profile when the day began. They are read only while a
  row other than the default one is approved.
- The server passes no open prompts and no hand to the choice: it has no hands yet. The
  conflicting-answer prompts of phase 14 are drawn by `ui/prototype/js/live/reflect.js`.
- The screen shows one step a page, with Back, Next and Keep. It shows the title and the prompts.
  What is kept without a connection is sent later. A half-filled exercise is lost if the page is reloaded.
- Once one is kept, the screen says "Kept for today." and shows no exercise until the next day.
  One still waiting to be sent counts only on the UTC date it was written. A refused one does not count.
