# Reflection: the guided exercises

Phase 13b. Code and data are in `modules/reflection/`.

**The table of who is offered what is proposed. The owner has not approved it (decision J-R1).**
While the status in `mapping.json` says "proposed", only the table's last row chooses: the row for
a person with no signal. Nothing is chosen from the profile, from the hand or from an open prompt.
Every person is then offered the same exercise. When the owner approves the table, the status is
set to "approved" and the whole table chooses. This was decided by delegation on 2026-12-27. The
word that undoes it is "approved" in that one file.

## What is built

- `exercises.json`: the 22 exercises, copied from the research file without changes.
- `mapping.json`: the 27 rows of the proposed table, and the entry for a conflicting-answers prompt.
- `select.py`: picks one exercise for one day. The top of the file lists what it takes and returns.

The server route and the screen are outside this module (see "The route and the screen", at the end).

## How an exercise is chosen

Only an exercise with wording for every prompt can be chosen. The sources are tried in this order.

1. An open conflicting-answers prompt. It offers the "before, during, after" exercise (`abc_log`).
   "What happened and what I made of it" comes first once its prompt is written.
2. The card the person hesitated on in today's hand. That is the slowest card, when it took at least
   twice the hand's middle time. Its line points to the rows about that line.
3. The rows whose insight has fired.
4. The last row (row 27), when none of the above has an exercise to offer.

In each row the first exercise is offered. The second is offered if the first was done yesterday.
When several exercises qualify, the account and the date pick one. While the table is proposed, the
same day gives the same one. Once it is approved, a changed list of insights can move the choice
within a day.
Yesterday's exercise is not repeated when another one qualifies.

The research also proposed taking the strongest insight first. That is not done. The account and the
date choose among all the insights that have rows.

The screen gets the title, the minutes, the prompts and the fields. It gets no method name and no source.

## What is switched off, and why

Today only the last row is on, because the table is not approved. The server also passes no hand.
The notes below about other rows and the hesitated card say what happens once those change.

### Rows waiting for the owner's cut-offs (research question 4)

A row keyed on a profile value needs a point at which it counts. The table has none.

| Row | Keyed on | Exercises |
|---|---|---|
| 2 | `borderline.states.depressive` with `borderline.states.anxiety` | `thought_record`, `problem_solving` |
| 6 | RAADSR-TOTAL with `polar.mood` | `chain_analysis`, `check_facts` |
| 8 | RAADSR-TOTAL with `polar.stress` | `values_ratings`, `thought_naming` |
| 9 | `borderline.cptsd.negative_self_concept` | `qualities_record`, `values_writing` |
| 15 | `borderline.states.anxiety`, `polar.ease` | `test_a_prediction`, `thought_record` |
| 16 | `polar.stress` | `problem_solving`, `support_contract` |
| 19 | `polar.focus` | `cue_plan`, `step_checklist` |
| 20 | `polar.open` | `request_script`, `values_writing` |
| 21 | `polar.fits` | `toward_away`, `stand_for` |

- Once approved, and with a hand, the hesitated card can reach rows 6, 8, 15, 16, 19, 20 and 21, because they are about a line.
  Rows 6 and 8 also need their insight. Rows 15 and 19 have no wording yet.
- Once approved, rows 1, 4, 10, 12, 13 and 17 work through their insight. Their profile value alone does nothing.
- `qualities_record` is on row 9 only, so nobody is offered it today.
- The app does not ask the questionnaires behind the three borderline values above. A cut-off alone
  will not switch on rows 2 and 9. Row 1's insight rests on the same kind of value.
- `borderline.cptsd.negative_self_concept` has a threshold inside one insight rule, together with two
  other values. The research did not count it, and neither does this module.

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

- Once approved, row 5 (anger) is on, but both its exercises are waiting. It falls through to the other sources.
- Row 27 offers only `activity_plan` today. A person with nothing else gets it every day.

### Open points for the owner

- Some number scales have no range in the sources. `activity_record` and `activity_plan` have two
  each. Until a range is set, the screen draws them as plain number boxes.
- Self-harm has no row and no special case (research question 3). The other rows still apply. So
  `chain_analysis` can be offered to a person who marked self-harm. So can `pros_cons_urge`, once its
  prompt is written.

## How to change each

| To change | Edit |
|---|---|
| a prompt, a title, minutes, a scale's range | `modules/reflection/exercises.json` |
| who is offered what | `modules/reflection/mapping.json` |
| the order of the sources, or a cut-off | `modules/reflection/select.py` (`_tiers`, `_on`) |
| what "hesitated" means | `modules/homunculus/lines.py` (`LINGER_RATIO`, shared with the Homunculus) |

When writing an empty prompt, also set that step's and that exercise's wording status.
On approval, set the status in `mapping.json` to "approved".

Check a change from `modules/` with `python3 -m unittest discover -s reflection/tests -t .`

## The route and the screen

The code is `server/examrunner/reflection.py`. The screen is the Reflection part of the journal
(`ui/prototype/js/live/journal.js`).

| Route | Does |
|---|---|
| `GET /api/me/reflection/today` | `{exercise, done_today}`. `exercise` is `{id, title, minutes, steps: [{prompt, fields}], reason}` or null |
| `POST /api/me/reflection` | `{exercise_id, answers: {field name: value}, op_id, at?}`. Keeps one journal entry of kind `reflection` with the exercise id. A value is text, a number, or a list of those. The same `op_id` twice keeps one entry. 400 for an unknown exercise, one without wording for every prompt, or no answer at all |

- The day is the UTC date until accounts carry a time zone.
- The insights are the ones that fired on the profile. They are read only once the table is approved.
- The server passes no open prompts and no hand to the choice: it has no hands yet. The
  conflicting-answer prompts of phase 14 are drawn by `ui/prototype/js/live/reflect.js`.
- The screen shows one step a page, with Back, Next and Keep. It shows the title and the prompts.
  What is kept without a connection is sent later. A half-filled exercise is lost if the page is reloaded.
- Once one is kept, the screen says "Kept for today." and shows no exercise until the next day.
  One still waiting to be sent counts only on the UTC date it was written. A refused one does not count.
