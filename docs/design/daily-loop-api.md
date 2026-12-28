# The daily loop: the routes and their shapes

Written by build track 1 on 2026-12-26, before the code. Tracks 2 and 3 build their clients against
this page. It covers phases 4, 5, 7, 9, 10 and 14 of the third plan in `implementation_plan.md`.

**The rule for changes.** A shape on this page changes only by adding: a new field, a new route, a
new value at the end of a list of allowed values. A client ignores a field it does not know and
treats a missing field as "not built yet". Any other change goes through the overseer first.

**What each row is.** Each route gives the request, the response and an example. The column
"Phase" says which phase makes it work. Until that phase is merged the route answers 404.

## 1. What holds for every route

- JSON in, JSON out. Every route needs `Authorization: Bearer <token>`, as today.
- An error is `{"error": "<plain words>"}` with a 4xx or 5xx status. Some errors add a `reason`
  (a fixed word a client can test) and other fields; each is listed with its route.
- Dates are the person's local date, `YYYY-MM-DD`. Times are ISO 8601 in UTC unless a field says
  local.
- The local date comes from the account's time zone. A client sends its zone once, with
  `?tz=Area/City` on the `today` route or through the settings route. With no zone stored the
  server uses UTC.
- No instrument score is in any response. Readings are words.
- The sign-in token renews itself: when less than half its life is left the server extends it, at
  most once a day. Clients do nothing for this.

## 2. Phase 4: Today, settings, the daily sky

### 2.1 `GET /api/me/today`

Query: `tz` (optional, an IANA zone such as `Europe/Vienna`). When given and valid it is stored on
the account. An unknown zone is 400.

The response is the whole landing screen in one call. Keys arrive phase by phase; the table says
which phase adds each.

| Key | Type | Phase | What it is |
|---|---|---|---|
| `local_date` | text | 4 | today for this person |
| `tz` | text | 4 | the zone used; `"UTC"` when none is stored |
| `soul` | object | 4 | `stage`: the emergence stage in words, or null with an empty profile. `moved_since_yesterday`: true when the stage differs from the one the profile had when the person's local yesterday began |
| `sky` | object | 4 | `babylonian` and `jyotish`, each `{ready, summary, reason}`; see below |
| `nudge` | object or null | 4 | at most one: `{id, text, href}` |
| `settings` | object | 4 | the same object the settings route returns |
| `course` | object or null | 7 | the open course; null before one is started |
| `hands` | object | 7 | today's hands; see 4.2 |
| `last_result` | object or null | 9 | the end-of-hand result of the newest finished hand today; see 5.1 |
| `horoscope` | object | 10 | see 6.1 |
| `prompts` | object | 14 | `{open: <count>}`: conflicting-answer prompts not yet explained |

Other tracks add their own keys. The first is `garden` (phase 12, track 2): `{meters, level, maxim}`,
present once the garden is merged. They do not change the keys above.

`sky.babylonian` is ready unless the server has no working ephemeris driver; then it has
`ready: false` and `reason: "engine_unavailable"`. `sky.jyotish` has `ready: false` and
`reason: "birth_time_and_place_needed"` until the account has a birth time and place; `summary` is
then null. `summary` is one line for the folded card.

`nudge.href` is a client route in the form the page already uses (`#/birth`, for example). Two
nudges come before any other: `BIRTH-DATA` with no birth data yet, then `ABOUT-YOU` while the two
"About you" answers are missing.

`settings.tz` is null until a zone is stored; the top-level `tz` then says `"UTC"`.

The soul's picture is not in this payload: the screen draws it from `GET /api/me/scene`, a second
call.

Example (phase 4 only):

```json
{
  "local_date": "2026-12-26",
  "tz": "Europe/Vienna",
  "soul": {"stage": "Struggle", "moved_since_yesterday": false},
  "sky": {
    "babylonian": {"ready": true, "summary": "Day 17 of Kislimu. The Moon wanes in the Twins.", "reason": null},
    "jyotish": {"ready": false, "summary": null, "reason": "birth_time_and_place_needed"}
  },
  "nudge": {"id": "JY-BIRTH-TIME", "text": "Enter the time from your birth certificate", "href": "#/birth"},
  "settings": {"tz": "Europe/Vienna", "home_place": null, "presentation": null}
}
```

### 2.2 `PUT /api/me/settings`

Request: any of these fields; a field left out is not changed.

| Field | Type | Meaning |
|---|---|---|
| `tz` | text | an IANA zone |
| `home_place` | object or null | `{geonameid}`, `{query}` or `{lat, lon, name?}`, as the birth route takes a place; null clears it |
| `presentation` | `"cards"`, `"list"` or null | how hands are shown; null lets the server assign one (decision L3) |

Response 200: the settings.

```json
{"tz": "Europe/Vienna",
 "home_place": {"name": "Vienna", "lat": 48.2085, "lon": 16.3721, "geonameid": 2761369},
 "presentation": null}
```

Errors: 400 for an unknown zone, a place out of range or an unknown `presentation`; 422 for a
`geonameid` that names no place.

### 2.3 `GET /api/me/sky/babylonian` and `GET /api/me/sky/jyotish`

Query: `date` (optional, a local date; default today).

Both cards have one shape, so one client component draws both. Facts are label and value in
words. The server adds facts by adding rows; a client draws whatever rows arrive.

| Key | Type | What it is |
|---|---|---|
| `kind` | `"babylonian"` or `"jyotish"` | |
| `local_date` | text | the date the card is for |
| `title` | text | the card's heading |
| `summary` | text | one line, the same as in `today` |
| `computed_for` | object | `{name, lat, lon}`: the place the sky was read at |
| `sections` | list | each `{id, title, facts: [{label, value, note?}]}` |
| `insights` | list | Jyotish only: the timing cards that hold on this date, each in the card shape `GET /api/me/insights` already returns. Empty for Babylonian |
| `birth_version` | number or null | the version of the birth record the card was made with |

Section ids, Babylonian: `calendar`, `moon`, `planets`, `visibility`, `eclipses`, `seasons`,
`beside_your_birth` (only with birth data). Section ids, Jyotish: `periods`, `saturn`, `grahas`,
`counted_from_birth`. No omens are shown (decision P5) and no transit meanings (decision P4).

Errors: `GET /api/me/sky/jyotish` is 409 with `reason: "birth_time_and_place_needed"` until the
account has a birth time and place. Either card is 503 with `reason: "engine_unavailable"` when the
server has no ephemeris driver or the driver fails. A bad `date` is 400.

```json
{
  "kind": "babylonian",
  "local_date": "2026-12-26",
  "title": "Today in the Babylonian sky",
  "summary": "Day 17 of Kislimu. The Moon wanes in the Twins.",
  "computed_for": {"name": "Vienna", "lat": 48.2, "lon": 16.4},
  "sections": [
    {"id": "calendar", "title": "The day",
     "facts": [{"label": "Babylonian date", "value": "17 Kislimu, year 2337 of the Seleucid Era"},
               {"label": "The day changes", "value": "at sunset, 16:05", "note": "sunset at Vienna"}]},
    {"id": "moon", "title": "The Moon",
     "facts": [{"label": "Sign", "value": "The Twins (MAŠ.TAB.BA)"},
               {"label": "Phase", "value": "waning, a little over half lit"}]}
  ],
  "insights": [],
  "birth_version": 1
}
```

Opening a card is recorded as the day's activity. Nothing in the response shows this.

## 3. Phase 5: verified birth time

### 3.1 `PUT /api/me/birth` and `GET /api/me/birth` (existing; fields added)

The request may add `time_source`: one of `memory`, `family`, `birth_certificate`,
`hospital_record`, `other_record`, `unknown`. Left out, it is stored as null. The responses add
`version` (a number, 1 for the first record), `time_source` and `time_attested_at`. Nothing else
about these two routes changes. A screen that saves the birth form again must send back the source
it loaded: a `PUT` without `time_source` stores null.

### 3.2 `POST /api/me/birth/time`

Changes the time only; the date and place are kept.

Request:

| Field | Type | Meaning |
|---|---|---|
| `time` | text, `HH:MM` | the local clock time as written on the record |
| `time_source` | text | one of the six values above |
| `time_uncertainty_min` | number, optional | default by source: 5 for the three record sources (decision P8) |
| `note` | text, optional | for example the issuing office |
| `fold` | 0 or 1, optional | which of a repeated hour, as the birth route takes it |

Response 200:

| Key | Type | What it is |
|---|---|---|
| `birth` | object | the new record, in the shape of `GET /api/me/birth` |
| `version` | number | the new version |
| `jyotish`, `babylonian` | text | `"computed"` or the reason it was not, as the birth route returns |
| `changes` | object | `jyotish` and `babylonian`, each a list of `{field, label, before, after, shift_days?}`; values are words and dates |

A fact that did not change is not in `changes`. `shift_days` is on period dates only.

```json
{
  "birth": {"date": "1990-03-14", "time": "06:42", "time_source": "birth_certificate",
            "time_uncertainty_min": 5, "place_name": "Vienna", "version": 2},
  "version": 2,
  "jyotish": "computed",
  "babylonian": "computed",
  "changes": {
    "jyotish": [
      {"field": "lagna", "label": "Rising sign", "before": "Aquarius", "after": "Pisces"},
      {"field": "mahadasha_2", "label": "Start of the Venus period", "before": "2031-05-02",
       "after": "2031-04-11", "shift_days": -21}
    ],
    "babylonian": []
  }
}
```

Errors: 404 with no birth data yet; 400 for a bad time or source; 409 with
`reason: "ambiguous_local_time"` and `candidates`, exactly as the birth route answers.

### 3.3 `GET /api/me/birth/history`

Response 200, newest first. The current record is the first entry, with `superseded_at` null. With
no birth data the list is empty.

```json
{"versions": [
  {"version": 2, "time": "06:42", "time_source": "birth_certificate", "time_uncertainty_min": 5,
   "created_at": "2026-12-26T10:02:11Z", "superseded_at": null},
  {"version": 1, "time": "06:30", "time_source": "memory", "time_uncertainty_min": 30,
   "created_at": "2026-12-20T18:40:03Z", "superseded_at": "2026-12-26T10:02:11Z"}
]}
```

## 4. Phase 7: the course and the hands

A course is one exam session that holds every instrument. Its id is an ordinary session id, so the
existing answer routes work on it unchanged. No route deals a whole instrument.

### 4.1 `POST /api/me/course`

Request: `{}`. Starts the course, or returns the open one (200 instead of 201).

```json
{"session_id": "s-4f2a9c", "number": 1, "cards_total": 391, "cards_done": 0,
 "instruments_total": 10, "instruments_done": 0, "started_at": "2026-12-26T09:00:00Z"}
```

This object is also the `course` key of `today`.

### 4.2 `GET /api/me/hand` and `POST /api/me/hand`

`GET` returns today's current hand. If none is dealt today it deals hand 1 first. Query: `number`
(optional, 1 to 3) reads an earlier hand of today.

`POST` with `{}` deals the next hand and returns it with 201.

The hand:

| Key | Type | What it is |
|---|---|---|
| `local_date` | text | |
| `session_id` | text | the course; answers go to this session |
| `number` | number | 1, 2 or 3 |
| `cap` | number | hands allowed a day (3) |
| `status` | `"open"` or `"done"` | |
| `presentation` | `"cards"` or `"list"` | how to show it (decision L3); echo it in each answer's `meta` |
| `dealt_at`, `done_at` | time or null | |
| `cards` | list | in dealing order; see below |
| `progress` | object | `{answered, total}`: question cards only |
| `result` | object or null | the end-of-hand result once the hand is done (phase 9) |
| `can_deal_next` | true or false | whether `POST` would deal another hand now |

A card is one of two kinds.

`kind: "question"`: the question shape the runner already serves (`exam`, `item`, `exam_title`,
`block`, `block_title`, `instructions`, `text`, `response`, `display`, and `part_b`, `answers_for`,
`prefill` when present), plus:

- `group`: the thematic group's id
- `position`: 1 to 7
- `saved`: null, or what is stored for this card: `{answer, skipped}`

`kind: "instruction"`: `{kind, exam, exam_title, block, block_title, instructions}`. It comes before
the first card of a block the person has not seen instructions for. It takes no answer and does not
count among the 7.

```json
{
  "local_date": "2026-12-26", "session_id": "s-4f2a9c", "number": 1, "cap": 3,
  "status": "open", "presentation": "cards",
  "dealt_at": "2026-12-26T09:00:02Z", "done_at": null,
  "cards": [
    {"kind": "instruction", "exam": "soir", "exam_title": "SOI-R", "block": "main",
     "block_title": null, "instructions": "Please respond honestly to the following statements."},
    {"kind": "question", "exam": "soir", "item": "4", "exam_title": "SOI-R", "block": "main",
     "block_title": null, "instructions": "Please respond honestly to the following statements.",
     "text": "Sex without love is OK.",
     "response": {"type": "likert", "options": null, "min": 1, "max": 9},
     "display": null, "group": "soir-attitude-casual", "position": 1, "saved": null}
  ],
  "progress": {"answered": 0, "total": 7},
  "result": null,
  "can_deal_next": false
}
```

Errors of `GET` and `POST`: 409 `reason: "no_course"` before a course is started. Errors of `POST`
alone: 409 `reason: "hand_open"` while the current hand is not done; 409 `reason: "cap"` with
`cap` past the day's limit; 409 `reason: "nothing_to_deal"` when the course has no card left.

### 4.3 Answering a card (existing routes; one field added)

`PUT /api/exam-sessions/{session_id}/answers/{exam}/{item}` and
`POST /api/exam-sessions/{session_id}/answers:batch`, unchanged, with one optional field in each
answer body:

```json
{"answer": 7, "op_id": "c1-0007", "client_at": "2026-12-26T09:01:10Z",
 "meta": {"hand": 1, "presentation": "cards", "ms_on_card": 5300, "changes": 1}}
```

`meta` fields are all optional. `ms_on_card` is the time the card was on screen, in milliseconds;
`changes` is how many times the answer was changed before it was sent. The server adds the group,
the local date and the shown pole itself. A card set aside is sent as nothing: it stays unanswered
and comes first in the next hand. A skip is `{"skip": true}`, as today.

### 4.4 `POST /api/me/hand/{number}/finish`

Request: `{}`. Closes today's hand of that number. Cards without an answer carry over. Safe to
repeat: a second call returns the same result.

Response 200: the hand as in 4.2, with `status: "done"` and `result` filled once phase 9 is merged
(null before).

Errors: 404 when no hand of that number was dealt today.

### 4.5 `GET /api/me/path`

The course as a map. No scores; progress is cards and words.

```json
{
  "course": {"session_id": "s-4f2a9c", "number": 1, "cards_total": 391, "cards_done": 14,
             "instruments_total": 10, "instruments_done": 0},
  "instruments": [
    {"exam": "soir", "title": "Revised Sociosexual Orientation Inventory", "short_title": "SOI-R",
     "station": "netzach", "status": "started", "locked_reason": null,
     "cards_done": 7, "cards_total": 9,
     "groups": [{"id": "soir-attitude-casual", "idea": "Sex and commitment",
                 "status": "done", "cards_done": 3, "cards_total": 3}]}
  ],
  "side": [{"id": "pas_wechsler", "status": "available"},
           {"id": "verified_birth_time", "status": "available"}],
  "stages": [{"name": "Struggle", "reached": true}, {"name": "Shake off", "reached": false}],
  "retakes": [{"module": "qcae", "available_on": "2027-01-20"}]
}
```

An instrument's `status` is `locked`, `available`, `started` or `done`. A group's is `waiting`,
`started` or `done`. `locked_reason` is words ("after PASQ"). 409 `reason: "no_course"` before a
course is started.

## 5. Phase 9: after a hand

### 5.1 The end-of-hand result

It is the `result` of a finished hand (4.2, 4.4) and the `last_result` of `today`.

| Key | Type | What it is |
|---|---|---|
| `hand` | number | |
| `cards` | object | `{answered, skipped, carried_over}` |
| `groups_closed` | list | each `{id, exam, idea, reading}`; `reading` is `{band, text}` in words, or null when too few cards were answered to read it |
| `instruments_completed` | list | each `{exam, title}` |
| `stations_fed` | list | each `{id, name, cards}`: the stations this hand's cards belong to |
| `stage` | object | `{before, after, changed}`: stage names in words |
| `previous` | text or null | pass it to the scene route to play what changed; treat it as opaque |
| `prompts` | list | phase 14; see 7.1. Empty before |

```json
{
  "hand": 1,
  "cards": {"answered": 7, "skipped": 0, "carried_over": 0},
  "groups_closed": [{"id": "soir-attitude-casual", "exam": "soir", "idea": "Sex and commitment",
                     "reading": {"band": "leaning open", "text": "Your answers lean toward ..."}}],
  "instruments_completed": [],
  "stations_fed": [{"id": "netzach", "name": "Netzach", "cards": 7}],
  "stage": {"before": "Struggle", "after": "Struggle", "changed": false},
  "previous": "2026-12-26T09:00:02Z",
  "prompts": []
}
```

### 5.2 `GET /api/me/scene` (existing; one query field added)

`?previous=<value>` with the `previous` of an end-of-hand result. The response is the scene as
today; its clarity block then carries the delta the resolver already works out against the earlier
scene. Without `previous` nothing changes. A `previous` the server cannot read is ignored.

## 6. Phase 10: the horoscope

### 6.1 The `horoscope` key of `today`

| Key | Type | What it is |
|---|---|---|
| `facts` | list | each `{source, label, value}`; `source` is `"babylonian"` or `"jyotish"`; a few of the day cards' facts |
| `synchronicities` | list | each `{id, title, text, basis}`, the strongest first; `basis` is `"sourced"` or `"proposed"`. Empty when none fires |
| `station_of_day` | object or null | `{id, name, reason}`: the station the day points to, with the reason in words |
| `away` | object or null | after a lapse: `{days, lines}`; `lines` is a list of sentences on what passed in the sky |

```json
{
  "facts": [{"source": "babylonian", "label": "The Moon", "value": "waning in the Twins"},
            {"source": "jyotish", "label": "Running period", "value": "Venus, Mercury, Ketu"}],
  "synchronicities": [{"id": "SYN-MOON-NATAL-SIGN", "title": "The Moon is in your birth Moon's sign",
                       "text": "Today the Moon passes through the Twins, where it stood at your birth.",
                       "basis": "proposed"}],
  "station_of_day": {"id": "yesod", "name": "Yesod", "reason": "The Moon is in your birth Moon's sign."},
  "away": null
}
```

## 7. Phase 14: conflicting answers

### 7.1 A prompt

`{id, text, input, explanation}`: the same shape as an entry of `follow_ups` in a session's state
today. `input` is `"short_text"`. `explanation` is null until the person has written one.

Prompts appear in three places: the `prompts` list of an end-of-hand result (those new since the
last hand), the count in `today`, and the list route below.

### 7.2 `GET /api/me/prompts`

```json
{"session_id": "s-4f2a9c",
 "prompts": [{"id": "D-QCAE-RAADS-3", "text": "Two answers point different ways: ... Explain the difference and why.",
              "input": "short_text", "explanation": null, "raised_on": "2026-12-26", "hand": 2}]}
```

Open prompts first, then explained ones, newest first. An empty list with no course.

### 7.3 `POST /api/exam-sessions/{session_id}/explanations` (existing; now also for the course)

Request `{"id": "<prompt id>", "text": "<up to 2000 characters>"}`, as today. For the course
session it works while the course is open. Response 200: `{"prompts": [...]}` as in 7.2 for the
course session; a finished ordinary session keeps today's response. The explanation is also kept as
a journal entry of kind `explanation` once the journal (phase 13) is merged.

Errors: 400 without an id or text; 404 for an unknown id; 409 when the profile store refuses it.

## 8. Adding a screen to the page

The live page loads small scripts from `ui/prototype/js/live/`. A track adds a script tag before
`js/live.js` in `ui/prototype/live.html` and registers its screen in its own file:

```js
MC.screen("hand", "Your hand", function (body, parts, h1) {
  MC.load(body, "/api/me/hand", function (data) { body.innerHTML = "..."; });
});
```

`MC.load` draws the loading state, the error and Retry. Today leaves an empty element with the id
`todayHands` under the soul; the hand's script fills it by setting `MC.todayHands` to a function
that takes the element and the `today` payload.

## 9. Not on this page

Garden, journal, reflection, the tree, the Homunculus, reminders and the shrine belong to other
phases and tracks. Each adds its own routes and its own keys to `today`.
