# The Homunculus as the guide

Code: `modules/homunculus/` (Python 3 standard library). Phase 15 of `implementation_plan.md`, first
part: his character and his lines. The conversation (phase 16) is described from "The conversation"
on. Nothing here calls a model.

## What is built

| File | Role |
|---|---|
| `character/homunculus.md` | who he is, how he speaks, what he never does as the guide. Yours to change |
| `lines/guide.json` | everything he says: 61 lines, as data. Yours to change |
| `lines/guide.schema.json` | the shape of that file, checked by the tests |
| `modules/homunculus/lines.py` | given the day, picks what he says: `today(day)`. The day it takes is described at the top of the file |
| `tests/test_lines.py` | the checks named below |
| `server/examrunner/homunculus.py` | the route `GET /api/me/homunculus/today`: what the server holds, mapped onto the day `lines.py` reads |
| `modules/visualizer/renderer/homunculus.js` | his figure in the flask |
| `ui/prototype/js/live/homunculus.js`, `ui/prototype/css/homunculus.css` | his corner of the screen |

His clock is the account's time zone, UTC until one is stored (the Today screen stores it).

The page tells the route which steps of the loop it saw done and the last hand's seconds. It also tells the
server when the insights or the soul screen is opened, and the server keeps the ids of the insights of that
moment. An insight that is not among them is new. Until the page has said so once, what is new is not known:
he says nothing about it, is not pressed to the glass, and makes no invitation for a new insight.

He does not open his panel by himself: his figure is roused until he is tapped. The one exception is his
reaction at the end of a hand.

## What he says, and when

| Slot | When | Lines |
|---|---|---|
| interface | "what is this?" for the journal, the hand, the soul, the tree, the garden, the flask | 6 |
| greeting | on opening the app: nothing done yet, sky read, hand done, soul seen, journal written | 17 |
| before_hand | sky read, hand not started | 4 |
| hand_reaction | once, after a hand: one card took long, all were quick, or all were even | 11 |
| after_reveal | the soul seen: something new has come up, or nothing has | 5 |
| idle | what he is doing: asleep, reading, pressed to the glass, turning a page, at rest | 7 |
| invitation | at most one, after the soul is seen, with its reason | 11 |

- During a hand he says nothing.
- For the first seven days he uses the gentler lines (`"week": "first"`).
- An invitation has one of four reasons, in this order: a new insight; the flask has no name yet
  (days eight to fourteen); one card took long and the journal is not yet written; no reminder has been chosen yet, on or
  off (phase 17). With no reason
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
- **His look.** Your direction is recorded under decision H8. His figure is built to it and awaits your
  approval.
- **His voice.** The lines and the character sheet are a first draft for you to read.

# The conversation

Phase 16 of `implementation_plan.md`. This part is the module; the server and the screen are described
under "The server and the screen" at the end.

## What it is

The person writes to him, and he answers from what the record holds. One turn goes like this:

1. The message is read for the phrases of the self-harm trigger. If one is there, the scripted
   response is used and nothing else runs.
2. The context is built: his character, his stance, the examples, the day, what he may cite, and the
   conversation so far. It holds words only. No score is put in it.
3. A provider writes the reply and names the sources it rests on.
4. The reply is checked. Every source must exist. Every number, date, planet and period lord in it
   must be in the context. A reply that fails is dropped and never shown.
5. Only a reply that is shown counts against the person's allowance. A refused or dropped one does not.

| File in `modules/homunculus/` | Role |
|---|---|
| `stance.json` | his moves (ground, press, credit, step), how he meets each kind of reply, the three intensities (gentle, even, fierce), the trigger phrases. Yours to change |
| `examples.jsonl` | ten short exchanges in his voice. Yours to change |
| `context.py` | builds the context |
| `provider.py` | what a provider must take and return, and the fake one |
| `grounding.py` | the checks on a reply |
| `memory.py` | session summaries, commitments and folios. Each can be listed and removed |
| `scripted.py`, `scripted/` | the scripted response and the support services |
| `conversation.py` | one turn, from the message to the result |
| `eval/`, `cli.py` | the evaluation |
| `schema/` | the shapes of the data files, checked by the tests |

The first seven days are gentle unless the person chooses otherwise. After that he is "even".

## What is fake

The only provider is `FakeProvider` in `modules/homunculus/provider.py`. It returns replies written in
advance. The replies in `eval/recorded.json` were written by hand for the tests. No model wrote them, so
the evaluation shows that the checks work. It does not show how well he talks.

Run it from `modules/` with `python3 -m homunculus eval`. It prints each scenario and ends with an
error if one goes wrong.

## The scripted response

When the trigger fires, no provider is called. The conversation ends, and the result carries the
support services and the flag for the referral card. The services come from
`scripted/support_services.json`. The server passes no country, so it gets the whole list. The module can
pick one country's services.

Not built: the three parts in his own words (`laugh`, `spite` and the fixed sentence).

## What you turn on later

A real provider: one new class beside the fake one, with the same `reply`. The setting that chooses it,
and the model for each route (decision H2), are in `server/examrunner/config.py` (below).

## Empty and waiting for you

- **The support services per country**, in `scripted/support_services.json`: country code, name, phone,
  text line, web address, hours. The list is empty, so the referral card has nothing to show yet.
- **The scripted parts in his own words.** See above.
- **His name.** The `name` field in `lines/guide.json`.
- **His look.** The approval of the concept art.
- **The model per route** (decision H2).

## The server and the screen

The code is `server/examrunner/homunculus.py`, the tables are in
`server/examrunner/migrations/0011_homunculus.sql`, and the screen is `ui/prototype/js/live/homunculus.js`.
The routes are listed in `docs/modules/server.md` §17.

**One turn.** The server looks up the day, the draught and what he may cite, runs the turn, and stores the
person's message with his reply. A refused or dropped turn stores no message, and the text stays in the box. A
scripted turn stores the person's message.

**The draught.** He has 6 replies a day. Each entry the person writes in the journal that day adds 2
(`PER_ENTRY` in `server/examrunner/homunculus.py`). Extra hands add nothing until the dealer exists. Only a reply
that is shown uses one up. The draught is checked before
the provider is called. Deleting a conversation gives nothing back. On the screen the draught is the liquid in
his flask, without a number. When it is out, the box becomes a one-line journal box, and a line kept there tops
it up.

**What he brings.** The insights as the screens get them, the ruling planet, the commitments that are due, and
the 20 newest folios. Journal text comes in only when `MC_HOMUNCULUS_JOURNAL` is on; it is off by default. When
it is on, up to 5 entries are found by the message's three longest words. The sky is not brought yet.

**Folios.** When the first reply of a new conversation is shown, the one before it ends, and the provider is asked
for a summary of it and for what the person said they would do. So that first reply does not have the summary yet.
A scripted answer does not end the one before it. Both pass the same checks as a reply. The person can open and
remove each one on his shelf. Deleting a conversation removes what was kept from it.

**The stream.** A reply is checked whole before any of it is sent, so the stream is of checked text: the words
arrive one by one, but they are all known when the first one leaves.

**His name.** The person writes it when he asks. An empty name takes it back.

**Cost.** Every call to a provider is a row in `usage_ledger` with its tokens and its cost in millionths of a
dollar. The fake provider's price is zero.

| Setting | Default | Meaning |
|---|---|---|
| `MC_HOMUNCULUS_REPLY` | `fake:fake` | provider and model for his replies, as `provider:model` |
| `MC_HOMUNCULUS_SUMMARY` | `fake:fake` | the same for the summaries |
| `MC_HOMUNCULUS_PRICES` | none | dollars per million tokens, in and out: `model=3/15,other=0.5/2`. The server does not start with a model that has no price, or a provider it does not know |
| `MC_HOMUNCULUS_DRAUGHT` | `6` | his replies a day before the top-ups |
| `MC_HOMUNCULUS_JOURNAL` | off | bring journal entries into his context |

**Turning on a real provider.** Write its class, add it to `PROVIDERS` in `server/examrunner/homunculus.py`, and
set the first three settings.

**Trying it now.** The fake provider answers only the messages in
`server/examrunner/fixtures/homunculus_replies.json`, spelled exactly as there, for example "Hello.". Those
replies are fixtures written by hand. Any other message gets no answer and costs nothing from the draught.
