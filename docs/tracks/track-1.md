# Build track 1: the daily loop on the server

Started 2026-12-26 on the owner's order: "initiate & oversee fable sessions to address incomplete
features; they are authorized to orchestrate using ponytail". This file says, phase by phase, what
is built, what is not, and every decision taken on the way.

The track covers phases 4, 5, 6, 7, 9, 10 and 14 of the third plan in `implementation_plan.md`.
Of phase 9 and phase 14 it covers the server and the profile store; the renderer and the hand and
reflection screens belong to tracks 2 and 3.

## How decisions are recorded here

The owner delegated open points (VISION, 21st statement: "Ask the questions and auto resolve open
points in line with my sensibilities"). Where the plan gives a recommendation, the track takes it.
Each entry says what was decided, what the other choice was, and the word that undoes it. A point
only the owner can supply (the groups' approval, texts, names) is not settled here: the track builds
a default that can be switched, and lists the point under "Waiting for the owner".

## The route contract (before phase 4)

Built: `docs/design/daily-loop-api.md`, every route of the track with its request, its response and
an example. Tracks 2 and 3 build their screens against it. Pull request 16.

Decisions, by delegation:

| What | Decided | The other choice | Undone by |
|---|---|---|---|
| How a hand ends | The client calls a finish route. Cards without an answer carry over to the next hand. | The server closes the hand by itself when the seventh answer arrives. | "close hands automatically" |
| Cards or the plain list (decision L3) | The server picks one per account, so it is the same on every device. A setting overrides it. | The screen draws lots each time. | "let the screen choose" |
| The two sky cards | One shape for both: sections of label and value, in words. | A separate shape per card. | "separate card shapes" |
| Group ids | Lowercase with hyphens, no dots. | Dotted ids. | "dotted group ids" |

Checked: the migration runner (`migrate` in `modules/profile/uprofile/adapter.py`) applies every
numbered file not yet recorded. A lower number that arrives after a higher one is still applied, so
the numbers reserved per track cannot make a migration be skipped. Checked by reading the code, by
the track lead. Not run against a store.

## Phase 4: Today, the local date, the daily sky

Built, reviewed, fixed. Every suite passes and the comparison with the old build passes.

What is built:

- The account has a time zone and a home place. The person's local date comes from the zone.
- Two day cards, Babylonian and Jyotish. Facts in words only. No omens and no transit meanings.
- The `today` route: the date, the soul's stage in words, the two cards' one-line summaries, one nudge.
- Settings. A sign-in that renews itself.
- The Today screen (now the landing), the two sky screens, and a small shell that other tracks'
  screens register through.

What is not built: the tithi, yoga, karana and vara, and the times the Moon enters and leaves a
nakshatra. They are outside the plan's file list for this phase.

Decisions, by delegation:

| What | Decided | The other choice | Undone by |
|---|---|---|---|
| Where a signed-in person lands | Today, for everyone. A nudge leads a new person to birth data and the two "About you" answers. | A person with neither lands on the birth screen, as before. | "new accounts land on birth" |
| "It took shape since yesterday" | Shown when the stage differs from the one the profile had when local yesterday began. | Only when yesterday's practice moved it, not today's. | "yesterday's practice only" |
| The soul on Today | The existing renderer draws one still frame. Today makes two calls (the day and the scene). | A picture saved once a day in the browser; one call, more code. | "save the daily picture" |
| A day card after a birth, place or zone change | The card is made again. | Earlier days' cards stay as first shown. | "keep old day cards" |
| A day card while a birth change is running | Cards wait for it. All card requests share one lock in the server. | A lock per account; more code. | "lock cards per account" |
| "Today is your Babylonian birth day" | The month, the day and the intercalary mark must all recur. | The month name and the day only. | "birth day by month and day" |
| One recorded date moves | On a mahadasha's first day the old code kept the sub-period lords of the mahadasha before. Fixed; the Seattle chart on 2083-01-14 now reads Moon, Moon. Listed in the comparison's allowed list. | Leave the stale lords. | "restore the old rounding" |

Checked, and by whom: the builders' own tests; an independent reviewer (a fresh Opus agent) ran the
routes against the contract key by key, the date logic across the date line and clock changes, the
periods on every day of three charts, the caches, the sign-in renewal, the migrations on SQLite and
PostgreSQL, with the real ephemeris drivers; the lead ran every suite ("Ran 1457 tests ... OK") and
the comparison ("PASS ... 0 with differences"), and looked at the Today screenshot at 360 px.

Not checked: a real phone, a screen reader, the dark theme, Today at 320 px, more than one server
process, a place where the Sun does not set (the reviewer checked the fallback on two such places,
the tests do not).

Known limits: a day card's first view makes about ten driver calls. A date far past the stored
Saturn coverage can read "Neither Sade Sati nor Dhaiya" wrongly. Any signed-in person can ask for
any date.

## Phase 5: verified birth time

Built, reviewed, fixed. Checks as for phase 4.

What is built: the birth record has a version, a time source and a history. A route changes the
time only and returns what changed in the two readings, in words and dates. A screen asks "How do
you know the time?", takes a time from a record, and shows what changed and the versions.

What is not built: a precision field on the new screen (the 5 minute default of decision P8
applies); the ascendant's position in the change list; the soul before and after.

Decisions, by delegation:

| What | Decided | The other choice | Undone by |
|---|---|---|---|
| Two sources that agree | Counted as two only when both sources are known and differ. | An unrecorded earlier source also counts. | "count unknown sources" |
| The attested time | Set only for the three record sources. | Set for any source. | "attest every source" |
| Saving the birth form again | The form sends back the source it loaded. The route itself stores nothing when the field is left out, as the contract says. | The route keeps the old source by itself. | "the route keeps the source" |
| The person's export | It now carries the settings, the birth record's versions and the days' activity. | Leave them out. | "leave them out of the export" |

Open, small, not yet fixed: after a first time is added to a record that had none, the screen says
"Nothing in this reading changed" for Jyotish, where there was no earlier reading to compare. The
route needs to say which it is. On the birth form "How exact is the time?" stays visible when "I
don't know the time" is ticked (it was so before this track).

Not checked: a change between two different times end to end. The test drivers know one time per
birth, so that case is tested on made-up chart values, and by the reviewer once with real drivers.

## Phase 6: the thematic groups

Built, reviewed, fixed. Checks as for phase 4.

What is built: 119 groups over 391 cards, each inside one subscale and one block. 64 groupings are
sourced, 55 proposed. A reading in words for 115 of them. One insight rule per read group. The set
is in `docs/design/thematic-groups.md` with ten open choices.

The count: the plan says 361 cards and about 52 hands. The definitions give 391, because PAI-BOR
(24 cards) and AACS (6) became exams after the count. 106 are forced-choice, as planned. A full
round is about 56 to 58 hands.

Decisions, by delegation:

| What | Decided | The other choice | Undone by |
|---|---|---|---|
| The self-harm cards (DCS 5a and 5b, PAI-BOR 17) | Dealt like any card. No group reading speaks of them; the existing rule stays the one voice. The averaged reading had told a person who marked thoughts of ending their life "seldom or not at all". | A reading from the highest of the items; a wording of the owner's. | one data field per group |
| Three groups whose names said what the person did not say | Dealt, no reading. | A reading with new names. | one data field per group |
| Bands | Five, between the group's two named ends. | Three. | "three bands" |
| The least answered to read a group | More than half its cards. | Every card. | "read only whole groups" |
| PASQ Basic | A group holds cards of one pole, so PASQ Primitive is dealt first. | Groups that mix poles. | "mix the poles" |
| Group size | At most 7. Thirty-three groups have two cards, most in the Borderline drafts, whose subscales are that small. | Join small groups across subscales. | "join small groups" |

Checked: the reviewer's own script for coverage and counts; 34 bands by hand; every group's item
wordings read once; the rule check ("305 rules, 0 problems"). Not checked: the groupings against
published papers (only this repository's documents were used); any screen, since nothing shows a
group reading until phase 9.

## Phase 7: the course and the dealer of hands

Not started.

## Phase 9: rescoring after a hand (server and profile store)

Not started.

## Phase 10: the daily horoscope

Not started.

## Phase 14: conflicting answers (server)

Not started.

## Waiting for the owner

1. **The thematic groups, as a set** (`docs/design/thematic-groups.md`). The build uses the draft
   meanwhile. Every idea, band and insight text is a draft of ours. The page lists ten choices with
   a recommendation each; the first to read is choice 2, the self-harm cards.
2. **Where a new person lands.** Today, with a nudge, is built. The other choice is the birth screen
   first. Undone by one line.
3. **One call or two on Today.** The plan says one call per screen; Today makes two. Recommended:
   leave it until data or battery use shows a problem.
