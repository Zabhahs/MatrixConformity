# AACS-form block: the project's proposed wordings

**These are the project's proposed wordings, not the instrument's text.** Chow & Jeffery (2018)
describe the six items of the Anima-Animus Continuum Scale but do not print their wording or the
numbers on its 11 points (`paper.md`, section "Found: the article's text"). The wordings below are
written from the article's descriptions, for the owner to approve, change or reject. Status of
every item: **proposed**. None is in the exam definitions, the scorer or the runner.

Date: 2026-12-12.

## The scale

11 points, numbered so that feminine is high, to match the project's polarity convention
(`docs/OBJECTIVE.md`, polarity: feminine high; the TMF's 1 very masculine … 7 very feminine).

| Proposed number | Label | From the article |
|---|---|---|
| 0 | Extremely masculine | one end |
| 1–4 | (no label) | not given |
| 5 | Equally masculine and feminine | the centre |
| 6–9 | (no label) | not given |
| 10 | Extremely feminine | the other end |

Alternative numbering for the owner: 1–11 with 6 at the centre. 0–10 is proposed because the
centre falls on 5 and the score normalises as `x / 10`.

## Self form (the self-report form the article calls for)

Instruction (proposed): "Place yourself on the scale for each question. 0 = extremely masculine,
5 = equally masculine and feminine, 10 = extremely feminine."

| Id (proposed) | Article's description | Proposed wording |
|---|---|---|
| `aacs_self_1` | where they thought P should be | Where do you think you should be on this scale? |
| `aacs_self_2` | where they thought P would place themself | Where would you place yourself on this scale? |
| `aacs_self_3` | how P looks | How do you look? |
| `aacs_self_4` | how P feels | How do you feel? |
| `aacs_self_5` | what P does | What you do: your activities and behaviour. |
| `aacs_self_6` | what P's interests are | What your interests are. |

## Observer form (as the article administered it)

Instruction (proposed): "Think of the person you are rating: someone you are very close to, such
as a partner, a family member, a roommate or a close friend, and have known for at least three
years. Place them on the scale for each question. 0 = extremely masculine, 5 = equally masculine
and feminine, 10 = extremely feminine."

| Id (proposed) | Article's description | Proposed wording |
|---|---|---|
| `aacs_obs_1` | where they thought P should be | Where do you think this person should be on this scale? |
| `aacs_obs_2` | where they thought P would place themself | Where do you think this person would place themself on this scale? |
| `aacs_obs_3` | how P looks | How does this person look? |
| `aacs_obs_4` | how P feels | How does this person feel? |
| `aacs_obs_5` | what P does | What this person does: their activities and behaviour. |
| `aacs_obs_6` | what P's interests are | What this person's interests are. |

## Points for the owner

- **Item 1, "should be".** It can be read as an ideal (where the person ought to be) or as where
  the person should be placed on the scale, that is, the rater's own placement. The article's
  variable name R_P (perhaps "rater's placement") fits the second reading; this is not certain.
  The wordings above keep the article's "should be"; for the second reading, item 1 would become
  "Where would you place this person on this scale?" (observer) and the self form would lose its
  ideal item.
- **Item 2 in the self form** is the subject's own placement, so it asks the same as the TMF's
  `tmf_1` "I consider myself as…".
- **Item 4, "feels".** Neither the TMF nor the observer form asks it. "How do you feel?" could be
  heard as a question about mood; a fuller wording is "How do you feel in yourself?"
- **Items 5 and 6** add "your activities and behaviour" and keep "interests" plain, without the
  TMF's "Traditionally, … would be considered as…".
- **Scoring (proposed).** Mean of the six, normalised `mean / 10`, 0 = extremely masculine,
  1 = extremely feminine; the same direction as `anima_animus.polarity.*`. Minimum answered items
  and whether the block replaces, joins or stands beside the TMF are the owner's choice
  (`TODO.md` §3).
- **Evidence.** The article's α = .964 and one-factor result belong to its own wording, observer
  frame and sample. These wordings have none until they are administered.
- **Where this sits in the choice.** This block is option B of `docs/instruments/jungian.md` 1.6
  (A: the TMF in the `aacs` slots with its CC BY attribution; C: both). It would take slots of
  its own (`aacs_self_*`, `aacs_obs_*`), leaving the `aacs` slots the scorer reads as the TMF.
