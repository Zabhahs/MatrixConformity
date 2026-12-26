# The Homunculus as the guide

Code: `modules/homunculus/` (Python 3 standard library). Phase 15 of `implementation_plan.md`, first
part: his character and his lines. There is no conversation and no model call.

## What is built

| File | Role |
|---|---|
| `character/homunculus.md` | who he is, how he speaks, what he never does as the guide. Yours to change |
| `lines/guide.json` | everything he says: 60 lines, as data. Yours to change |
| `lines/guide.schema.json` | the shape of that file, checked by the tests |
| `modules/homunculus/lines.py` | given the day, picks what he says: `today(day)`. The day it takes is described at the top of the file |
| `tests/test_lines.py` | the checks named below |

Not built here: the server route, his figure in the flask, and the screen that shows the lines.

## What he says, and when

| Slot | When | Lines |
|---|---|---|
| interface | "what is this?" for the journal, the hand, the soul, the tree, the garden, the flask | 6 |
| greeting | on opening the app: nothing done yet, sky read, hand done, soul seen, journal written | 17 |
| before_hand | sky read, hand not started | 4 |
| hand_reaction | once, after a hand: one card took long, all were quick, or all were even | 11 |
| after_reveal | the soul seen: something new has come up, or nothing has | 5 |
| idle | what he is doing: asleep, reading, pressed to the glass, turning a page, at rest | 7 |
| invitation | at most one, after the soul is seen, with its reason | 10 |

- During a hand he says nothing.
- For the first seven days he uses the gentler lines (`"week": "first"`).
- An invitation has one of three reasons, in this order: a new insight; the flask has no name yet
  (days eight to fourteen); one card took long and the journal is not yet written. With no reason
  there is no invitation.
- "Took long" means at least twice the hand's median time; "quick" means every card under three
  seconds. Both are proposed values, at the top of `modules/homunculus/lines.py`.
- Variants take turns by date, so the same line does not come two days running where there are two.
- What he says about the person is the insight engine's own text inside his line. No score is read.

## Changing his lines

Edit `text` in `lines/guide.json`. A line may hold these placeholders:

| Placeholder | Becomes |
|---|---|
| `{insight.new.title}` | the title of the new insight; a rule's id in place of `new` names that insight; `text`, `action` and `timing` in place of `title` give its other words |
| `{profile.jyotish.mahadasha}` | a profile value that is a name, here the ruling planet |
| `{hand.longest_card}` | "first" to "seventh": the card that took longest |
| `{name}` | the name he was given |

A line whose placeholder has nothing to fill it is left out that day and another of its slot is used,
so each slot and state keeps at least one line without a placeholder. To add a variant, copy a line,
give it a new `id` and keep its `when`. Of the lines whose `when` holds, those with the most
conditions are used: that is how a line for one particular insight goes before the general one.

Check a change from `modules/` with `python3 -m unittest discover -s homunculus/tests -t .`

## Waiting for you

- **His name.** Decision H8 recommends that he asks the person to name him at the end of the first
  week, and the line that does so is written. The `name` field in `lines/guide.json` is empty; the
  lines work without it.
- **His look.** Your direction is recorded under decision H8. Concept art comes to you for approval
  before his figure is built.
- **His voice.** The lines and the character sheet are a first draft for you to read.
