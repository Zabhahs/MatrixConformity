# Exam flow: Back / Next, save-as-you-go and resume, phone layout

Research and design only; no code was changed. Line numbers are as of commit `45d98ff`.
Behaviour marked *observed* was checked against a running server (`MC_DEV_LOGIN=1`, static
geocoder) with headless Chromium through Playwright at 320 × 568 and 390 × 844.

---

## 1. Findings: how a test session works today

### 1.1 Server

**Creating a session.** `POST /api/exam-sessions {exams}` (`server/examrunner/app.py:91`,
`:381-382`) calls `Runner.create` (`server/examrunner/runner.py:69-81`). This builds the whole
administration sequence once with `exams.administration()` (`modules/exams/sequence.py:13-56`) and
freezes it as JSON in `exam_session.sequence`, status `open`. The id is `xs-` plus 12 random bytes
(`runner.py:77`). Each sequence entry has `exam, block, item, respondent, response_format, asked`
plus `show_if`, `fills`, `allow_unknown`, `registry`, and `merged` (the merged wording, options,
`part_b` and `answers_for`) when they apply (`sequence.py:36-50`). Items the ask-once planner
suppresses keep `asked: false` (`sequence.py:43-46`).

**Schema.** `server/examrunner/migrations/0001_init.sql:51-73`:
- `exam_session(id, account_id, exams, sequence, plan, status, created_at, finished_at,
  consistency, scored)`. It has no `updated_at` and no stored position.
- `answer(session_id, exam, item, answer, before_16, skipped, via, answered_at)`, primary key
  `(session_id, exam, item)`. One row per item. There is no revision, no client time, no
  operation id and no history.
- `0002_query.sql` adds an index on `(account_id, created_at)` and the views `v_answer` and
  `v_exam_session`.
- Migrations are plain SQL files in a subset shared by SQLite and PostgreSQL, applied in order by
  `uprofile.adapter.migrate` (`server/examrunner/db.py:15-26`). A new `0003_*.sql` file is
  picked up automatically.

**Next question.** `GET …/next` (`app.py:93`) calls `Runner.next_question` (`runner.py:146-154`),
which returns `pending[0]` from `_pending` (`runner.py:96-121`). `_pending` walks the frozen
sequence and drops:
- items that are already answered (`key in ans`, so skipped items count as answered),
- items with `asked: false`,
- non-subject blocks,
- items whose `show_if` is not met by the current answers (`:106-113`),
- `fills` items when the profile has no primitive PAS pole (`:114-119`).

The pending list is recomputed from the database on every call, so the server already holds the
exact position: it is the first pending item.

**Recording an answer.** `POST …/answers {exam, item, answer | skip: true, before_16?}`
(`app.py:94`, `runner.py:227-261`):
- The item must be in the *pending* set (`runner.py:233-236`). An item that has already been
  answered or skipped is refused with 400 "is not a question waiting in this session".
  *Observed:* re-posting `anima_animus.sex` after answering it returns that 400.
- The value is checked against the options or the type (`check_answer`, `runner.py:188-225`).
- The answer, plus one row for each `answers_for` item (`via = "<exam>.<item>"`), is written in
  one transaction with `INSERT … ON CONFLICT … DO UPDATE` (`runner.py:251-260`).
- `answered_at` is the server time (`runner.py:237`).
- The response is the next question.

So the storage layer already upserts. Only the pending-set guard stops an answer from being
changed.

**Persistence per answer.** Every accepted answer is committed before the response is sent
(`runner.py:255`). Nothing else is persisted: not the position, not unsent answers, not
half-typed text.

**State.** `GET /api/exam-sessions/{sid}` (`app.py:92`, `runner.py:123-132`) returns status,
`progress {answered, remaining}` (the answered count is rows with `via IS NULL`, `:128`), plan,
times and follow-ups. It does not return the answers or the list of items.

**Finishing.** `POST …/finish` (`app.py:393-424`) moves the session from `open` to `finishing`
to `scored`. `finished_at` is fixed on the first claim. The pipeline gets
`Runner.by_exam(sid)` (`runner.py:264-270`: every non-skipped row) and
`consistency_responses(sid)` (`:286-299`). After that, `answer` refuses all writes because the
status is not `open` (`runner.py:230-231`). The pipeline is idempotent per session: an
observation stored as `<module>-<sid>` is not scored again (`pipeline.py:273-275`,
`app.py:394-397` docstring). The consequence is that re-scoring a session after an answer
changed would silently keep the old observation. Finish does **not** check that nothing is
pending; only the client waits for `done` before offering Finish (`live.js:238-241`).

**Session lookup.** No route lists an account's sessions. Routes are at `app.py:74-102`. The
handler only answers GET/POST/PUT/HEAD (`app.py:684`). Without the id, an open session cannot be
found again from the UI.

**Auth.** A Bearer token with a 30-day lifetime (`config.py:56`, `app.py:118-132`). An expired
or unknown token gets 401 on every route.

### 1.2 Exam content that matters for going back

| Feature | Where | Effect on Back/edit |
|---|---|---|
| `show_if` branching | 73 items: `anima_animus.partner_presentation` (shown when `orientation` is homosexual or bisexual) and the PASQ Basic block, where each of 36 positions has an E/I, R/F or A/U variant keyed on `primd1-3` (`modules/exams/defs/pasqb.json`) | Changing a controlling answer hides answered dependents and reveals unanswered ones. **Unsafe today if editing were allowed:** `score_pas` keys Basic answers by item *order* (`server/examrunner/pipeline.py:149-156`), and E1 and I1 share an order. If a stale E1 and a new I1 were both stored, one would silently overwrite the other in the scorer input. `by_exam` and `consistency_responses` would also pass a hidden `partner_presentation` to the scorers. |
| `fills` | 12 `borderline_pas.pasqbs.*` items; wording filled from the profile's primitive PAS pole (`runner.py:114-119`, `:163-166`) | Depends on the profile, not on session answers, so Back cannot change it. Safe. |
| `prefill` | `pasqb.primd1-3` (pole letter from the profile, `runner.py:180-184`) | It is only a suggested default. On revisit, the stored answer must win over the prefill. |
| Merged ask-once (`answers_for`) | from `modules/consistency/plan.py:55,72` | One screen writes several rows. The existing upsert already rewrites all of them together (`runner.py:252-260`), so an edit stays consistent. The target items have `asked: false` and are never navigated to. |
| Split response `part_b` (`before_16`) | merged registry items | Two inputs on one screen. Both must be restored on revisit. |
| `allow_unknown` | `anima_animus.presentation`, `partner_presentation` | The answer `"unknown"` must restore as selected. |
| Randomised option order | the display notes of `pasq` and `pasqb.basic` say "show the two options in random order" (block `display`) | **Not implemented**: `live.js` renders definition order and the server does not shuffle. If shuffling is added, it must be seeded by `sid + item` so that Back shows the same order. |
| Timed items | none | `pas_wechsler` is an entry form for *already measured* scaled scores, ten `integer 0-19` fields including Digit Symbol (`pas_wechsler.json`, block `subtests`). No exam has a time limit, stopwatch or speeded task, so nothing makes Back unsafe on timing grounds. |
| `required` | 10 `pas_wechsler` items | Not enforced by the server; Skip is always offered. Unchanged by this design. |
| Observer blocks | `anima_animus.polarity_observer` | Excluded from the subject's path (`runner.py:104`). Unchanged. |

### 1.3 Client (`ui/prototype/js/live.js`)

- **Session id.** Kept only in `localStorage["mc-live-session"]` (`live.js:7`, `:204`, `:210`).
  It is not in the URL.
- **Resume.** `renders.run` (`live.js:211-219`) reads the stored id, then GETs the state and
  `/next`. After a reload on the same device, the user lands on the first pending item
  (*observed*). Lost on reload: the selected but unsubmitted option, a selected `part_b`, and
  typed text.
- **Session id lost on sign-out or expiry.** `signOut()` clears `SESSION_KEY` (`live.js:63`), and
  `api()` calls `signOut(true)` on any 401 (`live.js:31`). An expired sign-in in the middle of a
  test therefore throws away the session id. Since no route lists sessions, the open session is
  orphaned: its answers sit in the database, but the UI can only start a new session. Any non-OK
  response to the state GET (`live.js:215`), including a transient 500, also deletes the id.
- **No offline or failure handling.** `fetch` rejections are not caught anywhere in `api()`
  (`live.js:24-35`) or `send()` (`live.js:285-290`). *Observed offline:* tapping an option
  marks it checked, nothing else happens, no message appears, the console logs
  `TypeError: Failed to fetch`, and the answer is gone.
- **Double submit.** Option buttons submit on click (`live.js:259-264`) and there is no in-flight
  guard. *Observed* (race-dependent, seen on the first of two runs): a fast double tap sends two
  POSTs. The second is refused and its error, "anima_animus.sex_at_birth is not a question
  waiting in this session", appears under the *next* question.
- **Auto-advance.** It is unconditional (`live.js:263`). `docs/ui/frutiger-aero.md:650` specifies
  no auto-advance under reduced motion; `live.js` ignores this.
- **No Back.** Only Skip and Next (`live.js:256-257`). Progress is only "N to go" (`:247`).
- **Focus.** `inp.focus()` runs on every text, number or date item (`live.js:272`), which pops the
  soft keyboard on phones before the question has been read. Option items do not move focus to
  the new question, so screen readers are not told it changed.
- **Keys.** Keys 1-9 pick an option (`live.js:325-330`). Enter submits single-line inputs.

### 1.4 The static prototype (`ui/prototype/js/app.js`) differs

It already has **Back**, "Answer later" and Next (`app.js:456-457`), ArrowLeft/ArrowRight for
items (`:494`), "item N of M" with a progress tube (`:451`), and a 380 ms auto-advance that is
off under reduced motion (`:468`). It keeps answers only in memory. Its navigation vocabulary is
the model to bring into `live.js`.

### 1.5 Phone layout (observed, `live.html` + `css/aero.css`)

- **Horizontal overflow at 320 px.** `scrollWidth` is 381 px on a choice item and 387 px on a
  Likert item. The top bar (Live chip, the subject id, Demo, Sign out) does not shrink, so the
  whole page pans sideways.
- **7-point Likert breaks into a two-column zigzag.** The inline style
  `minmax(120px,1fr)` for more than six options (`live.js:223`) gives 1 2 / 3 4 / 5 6 / 7. The
  scale stops reading as a line, and unlabeled points render as "2 2" (key plus value).
- **Next and Skip sit in the flow.** They are at y ≈ 483-609 at the end of the card, not pinned,
  and move with content length. On a long PASQ forced-choice item they fall below the fold.
- **The `.runner .stem` style never applies.** `#runner` in `live.html:114` has no `runner`
  class, so `aero.css:444` does not match and the question uses the generic 28 px `h1`.
- **No safe-area handling.** `viewport-fit=cover` is set (`live.html:5`), but no `env(safe-area-*)`
  is used anywhere in `aero.css`.
- **No navigation below 980 px.** The rail is hidden (`aero.css:575`) and `live.html` has no dock,
  unlike `index.html:416`. This is not part of the runner, but the runner's bottom bar must leave
  room for a dock if one is added.
- **Hover-only motion.** `.opt:hover` translates the option (`aero.css:342`) and sticks on touch.
  `.opt` itself is 56 px high (`aero.css:336`), and buttons are 44 px (`aero.css:201`), which is
  good.

---

## 2. Gaps

1. An answer cannot be changed: the server refuses items that are not pending (`runner.py:233-236`).
2. The client cannot reach earlier items: there is no endpoint that returns the session's items
   with their stored answers, and no endpoint that presents an arbitrary item.
3. Branch edits are unsafe for scoring: hidden-but-stored answers reach `by_exam`,
   `consistency_responses` and `score_pas`.
4. The client loses an answer on any network failure, with no feedback.
5. Replays are not idempotent: a retried POST whose first attempt committed gets 400.
6. The session id is not recoverable after sign-in expiry, sign-out, a 5xx, a new device or a
   cleared storage. There is no list of open sessions.
7. Nothing records where the user *was*, only where the first gap is.
8. On phones: horizontal overflow, a broken 7-point scale, unpinned controls, no safe-area
   insets, keyboard popping on load, and hover effects sticking on touch.

---

## 3. Design

### 3.1 Concepts

- **Path**: the ordered list of items the subject sees in this session. It is the frozen
  sequence filtered by `asked`, `respondent == "subject"`, `fills` resolvable, and `show_if`
  satisfied by the *current* answers. The path is recomputed from answers, never stored.
- **Visible answer**: a stored answer whose item is on the path. Only visible answers are scored,
  counted or exported as answers.
- **Frontier**: the first path item with no stored row (neither answered nor skipped). It is the
  same as today's `pending[0]`.
- **Cursor**: the item on screen. It is stored on the device at once, and on the server with a
  debounce, so that "resume exactly where they were" includes having gone back to an earlier
  item.

### 3.2 Navigation

**Back** (bottom-left) moves the cursor to the previous path item. It is disabled on the first
item. It works on answered, skipped and unanswered items. Going back never deletes anything.

**Next** (bottom-right, primary):
- On an item that already has a stored answer or skip, it moves to the next path item. It
  re-saves only if the value on screen differs from the stored one.
- On an unanswered item, it is enabled once a value is chosen. It saves, then moves.
- With nothing chosen, Next is inactive (`aria-disabled`, keeps focus). Tapping it shows "Choose
  an answer, or skip" inline, as today.
- Next never jumps past the frontier. The only way past an unanswered item is to answer it or
  press **Skip this question**, a quiet text button under the options, as now (`live.js:270`).
- On the last path item, Next reads **Review and finish** and opens the finish screen. Back from
  the finish screen returns to the last item.

**Auto-advance.** On choice and Likert items at the frontier, a tap selects, saves, and moves
on after 250 ms of visible confirmation. Exceptions:
- `prefers-reduced-motion` (`frutiger-aero.md:650`),
- items with `part_b`,
- text, number and date items,
- **revisited items**: when the user came back on purpose, a tap changes the answer and stays,
  and Next moves on.

**Changing an answer that drives `show_if`** (`orientation`, `pasqb.primd1-3`):
- The server stores the new value and recomputes the path. Dependents that are now hidden keep
  their rows, but leave the path, scoring and progress. Newly visible items are unanswered.
- The frontier moves back to the first of them. Next from the changed item leads straight into
  them.
- The progress label updates. No dialog is shown and nothing is deleted, so changing back
  restores the earlier dependents exactly.

**Merged ask-once items.** Editing one rewrites its `answers_for` rows in the same transaction,
which is the existing behaviour.

**After finish.** Once the status is `finishing` or `scored`, the session is read-only. Back/Next
are not shown, and the finished screen is shown, as now. Editing a scored session would need
re-scoring, and the pipeline deliberately skips observations already stored for that session
(§1.1). Re-opening is listed under §6 as a possible later feature, not part of this design.

**Timed items.** There are none (§1.2), so there is nothing to build. If a timed task is added
later, the definition should carry the timing and the path should treat a timed block as one
step that Back cannot re-enter. This is noted for whoever adds one; no schema change is proposed
now.

**Progress indicator.** At the top of the question card: `QCAE · Question 12 of 74`, and a
thin progress tube (`tube()` style, as in `app.js:451`) filled to visible answers ÷ path length.
"Of N" can change after a branch edit; that is correct and needs no comment. Counts are
not scores (`frutiger-aero.md:85`). The exam title is the short title (`catalogue()` already
carries `short_title`, `runner.py:56`); the block title goes under it in small type, truncated
to one line.

**Keyboard**, active when the run screen is shown and focus is not in a text field:

| Key | Action |
|---|---|
| `1`-`9` | choose that option (existing) |
| `ArrowUp` / `ArrowDown` | move focus and selection within the option group (radiogroup pattern, roving `tabindex`) |
| `ArrowLeft` / `ArrowRight` | Back / Next (same as `app.js:494`) |
| `Enter` | Next |
| `Escape` | blur a text field, so the keys above apply again |

In text fields, `Enter` in an `<input>` is Next, and `Enter` in a `<textarea>` is a newline.
`Ctrl/Cmd+Enter` is Next from anywhere.

**Swipe.** None by default. On iOS, a horizontal swipe from the screen edge is browser history
back, and a swipe from mid-screen collides with vertical scrolling on long items. A mis-swipe that
skips a question is worse than an extra tap. (Owner decision D3.)

**Focus.**
- On every item change, focus moves to the question heading (`h1#h-run`, `tabindex="-1"`,
  `preventScroll`) and the card scrolls to its top. Screen readers announce the new question;
  Tab reaches the first option, or the selected one when revisiting.
- Text fields are focused automatically only when `matchMedia('(pointer: fine)')` matches, so the
  keyboard does not cover the question on phones.
- After Back, focus goes to the heading, not to the Back button. Back stays in the same place,
  so repeated taps keep working.

**Browser history.** The URL becomes `#/run/<session_id>`, one history entry for the session, not
one per item. The browser's Back button leaves the runner. Nothing is lost, because every answer
is already saved (§3.3).

### 3.3 Persistence: server as source of truth, device outbox in front of it

**Write path.** For every answer:

1. The client writes an *operation* to the device outbox (`localStorage`) synchronously:
   `{op_id, exam, item, answer | skip, before_16?, client_at}`.
2. The client updates its local copy of the session and advances. The UI never waits on the
   network.
3. The outbox flushes in order to the server, which upserts idempotently.
4. On a 2xx response, the operation is removed. On a network error, timeout or 5xx, it stays and
   is retried.

`localStorage` is enough. An operation is at most about 4 KB (`TEXT_MAX`, `runner.py:17`), and a
whole session's outbox is far under the quota. Writes are synchronous, so the operation is on
disk before the tap handler returns, and that survives the tab being killed. IndexedDB adds an
async API for no gain here.

**Server rules for an answer write** (`Runner.save_answer`, which replaces `answer`):

- **Accepted items.** Any item in the session's sequence with `asked: true` and
  `respondent: "subject"`, whether or not it is pending and whether or not it is currently on
  the path. Accepting off-path items makes replay order-independent. Visibility is applied on
  read.
- **Session status.** It must be `open`; otherwise 409 `{error, status}`. A finished session is
  a terminal state for the outbox, not a retryable error.
- **Validation.** The same `check_answer` and `part_b` checks as today. A failure is a 400,
  terminal for that operation.
- **Idempotency.** If the stored row's `op_id` equals the incoming `op_id`, return 200 with the
  stored row, unchanged.
- **Ordering across devices.** If the stored row has `client_at` later than the incoming
  `client_at`, keep the stored row and return 200 with `superseded: true` and the stored value.
  The client then overwrites its local copy, so an offline phone that comes back with older
  answers does not undo newer ones made on a laptop. Otherwise the server upserts the row and
  its `answers_for` rows in one transaction, sets `client_at` and `op_id`, and increments
  `revision` when the value or skip actually changed. `answered_at` stays as the server time of
  the change.
- **Response.** The saved row and the session summary, i.e. progress and frontier (shapes in
  §4.1).

**Reads that apply visibility.** `by_exam`, `consistency_responses` and `state().progress` read
only visible answers through one helper, `visible_answers(account_id, row)`. That closes Gap 3
for `score_pas` (no stale E/I twin can reach it) and for `partner_presentation`.

**Finish checks the outbox and the frontier.**
- The client enables Finish only when the outbox is empty and the server summary says
  `remaining == 0`.
- The server also refuses `finish` with 409 "N questions are still unanswered" when the path has
  unanswered items. Today only the client guards this (§1.1).

**Cursor.**
- The client writes `{exam, item}` to `localStorage` on every move.
- It PUTs the cursor to the server 1.5 s after the last move, and immediately on `pagehide`
  (with `keepalive`).
- Resume order: device cursor if it is newer than the server's, then server cursor, then
  frontier. A cursor pointing at an item no longer on the path falls back to the frontier.

**Resume on load** (`renders.run`):

1. Session id from `#/run/<sid>`, else `localStorage`, else `GET /api/exam-sessions?status=open`.
   With exactly one open session, offer it on the Exams screen as **Continue: QCAE + SOI-R ·
   23 of 60**. With several, list them, newest first.
2. `GET /api/exam-sessions/{sid}/script` returns every subject item presented, with its stored
   answer, `show_if`, and `cursor`.
3. Apply any local outbox operations for this session on top, since they are newer than the
   server copy.
4. Show the cursor item and start the outbox flush.

Having the whole script on the device also means a user who goes offline can keep answering and
moving Back/Next for the rest of the session. `show_if` (`equals` / `in` on one item of the same
exam) is evaluated in the client with the same rule as `runner.py:106-113`. `fills` are already
resolved by the server when the script is built.

**Sign-in expiry in the middle of a test.**
- A 401 no longer clears the session id or the outbox. Today `signOut(true)` clears
  `SESSION_KEY` (`live.js:63`); in the new design, the outbox and cursor are keyed by subject id.
- The runner shows a sign-in sheet over the question: "Sign in again to keep saving. Your answers
  are kept on this device."
- After sign-in as the same subject, the flush resumes. If a different account signs in, that
  subject's outbox stays on the device and is never sent under the other account.
- A deliberate **Sign out** with unsent operations asks: "N answers are not saved yet. Sign out
  anyway?" (owner decision D5).

**Flush loop.**
- Single flight: one request at a time.
- When more than one operation is queued, use `POST …/answers:batch`; otherwise use the
  single-item PUT.
- Timeout: 10 s, with `AbortController`.
- Backoff: 1, 2, 4, 8, 16, then 30 s, with ±20 % jitter.
- Triggers: a new operation, the `online` event, `visibilitychange` to visible, `pageshow`, and
  the backoff timer.
- On `pagehide` or visibility hidden, send the remaining queue once with `fetch(…, {keepalive:
  true})`. `sendBeacon` cannot carry the Authorization header. Thanks to `op_id`, a beacon that
  did land and is sent again on the next load is a no-op.
- Coalescing: a new operation for an item that already has an unsent operation replaces it and
  moves to the end of the queue. Only the latest value per item is sent, and a controlling item's
  final value is ordered after the dependents edited before it.

**Response handling:**

| Response | Outbox action | UI |
|---|---|---|
| 2xx | remove the operation; apply `superseded` values locally | save state "Saved" |
| 400 | remove the operation; mark the item "Not saved: \<server message\>" and return the cursor to it on the next Next | inline under that item |
| 401 | pause | sign-in sheet (above) |
| 404 | stop; keep the queue | "This session is no longer available." + link to Exams |
| 409 (session not open) | stop; drop the queue for this session | the finished screen, from a GET of the state |
| network error / timeout / 5xx / 429 | keep; back off (honour `Retry-After`) | "Offline · will sync" or "Saving…" |

**Save state.** It sits in the centre of the bottom bar, 0.85 rem, muted, with an icon. Its
`aria-live="polite"` region announces only state *changes* into offline and back to saved.
- **Saved** (check): the queue is empty.
- **Saving…**: shown only when an operation has been pending for more than 600 ms, so fast saves
  never flicker.
- **Offline · will sync** (cloud-off): `navigator.onLine` is false, or the last attempt failed
  with a network error or timeout.
- **Sign in to keep saving**: paused on a 401.

**Client state machine** (two independent machines):

```
Runner:  loading ──script ok──▶ answering(cursor) ──Next on last──▶ review
            │                       ▲   │ Back/Next/answer              │ Finish (queue empty, remaining 0)
            │ 404/gone              └───┘                               ▼
            ▼                                                        finishing ──200──▶ finished
         gone                     any state ──409 not open──▶ finished
                                  any state ──401──▶ auth_wait ──signed in──▶ previous state

Sync:    idle(Saved) ──op queued──▶ pending ──send──▶ in_flight ──2xx──▶ (queue empty? idle : pending)
                                                          │ net/5xx/timeout
                                                          ▼
                                                     backoff(Offline · will sync) ──timer/online/visible──▶ in_flight
         in_flight ──401──▶ paused_auth ──signed in──▶ pending
         in_flight ──409/404──▶ stopped
```

**Two tabs or two devices.** Both write through the same idempotent upsert, and `client_at`
ordering keeps the newer answer. Each tab listens to the `storage` event on its outbox and cursor
keys, and re-reads the session when another tab of the same browser changes it. A second device
picks up the server state on its next load or `visibilitychange`; the client then refetches the
script if the server's `updated_at` is newer than the local copy. Live push is not needed.

**Duplicate submits.** The UI ignores repeat taps on the same option within 400 ms. Every
operation also carries an `op_id`, and the server answers a replay with 200, so a double tap or
a retry after a lost response can no longer produce an error. CSS `touch-action: manipulation`
on options removes the double-tap-to-zoom delay.

### 3.4 Mobile test screen

**Structure** (run screen, under 600 px wide):

```
┌──────────────────────────── safe-area top ──┐
│ compact top bar: brand · [Exit test]         │  (Live chip, subject id and Demo hidden < 600px)
├─────────────────────────────────────────────┤
│ QCAE · Question 12 of 74                     │  caption + progress tube
│ How far do you agree…  (instructions, small) │
│                                              │
│ Question text (clamp 1.2rem–1.6rem)          │
│                                              │
│ [ options ]                                  │  scrolls if long
│ Skip this question                           │  text button, 44px high
│                                              │
├─────────────────────────────────────────────┤
│ [◀ Back]        Saved ✓         [Next ▶]     │  sticky bar
└──────────────────────── safe-area bottom ───┘
```

**Bottom bar.** `position: sticky; bottom: 0` inside the run section. It has
`padding: 10px max(12px, env(safe-area-inset-left)) max(10px, env(safe-area-inset-bottom))
max(12px, env(safe-area-inset-right))`, a glass background and a top hairline. Back is a 48 px
pearl button with icon and label. Next is a 48 px aqua button with min-width 120 px, placed
bottom-right in the natural right-thumb zone. The save state sits between them. The run section
gets `padding-bottom` equal to the bar's height, so the last option is never hidden.

**Targets.** Every control is at least 44 × 44 px. Options stay at 56 px (`aero.css:336`).
Likert chips are at least 44 px in both directions, with an 8 px gap between adjacent targets.

**Option layouts**, chosen by the client from the response format, with a CSS container query on
the question card (`container-type: inline-size`):
- **Choice / forced choice / labelled options**: one full-width option per row (as today at
  ≤ 6). The two-column `minmax(120px)` inline style (`live.js:223`) is removed. PASQ statements
  become two stacked cards.
- **Likert, ≤ 5 points**: a single horizontal row of equal chips (`repeat(n, 1fr)`) showing the
  number, with the endpoint labels in small type under the first and last chip. At 320 px:
  5 × 52 + 4 × 6 = 284 px, which fits a 288 px content width.
- **Likert, 6-7 points**: the same row when the card is at least 344 px wide (7 × 44 + 6 × 6).
  Below that, a vertical list in order 1 → 7, each row 48 px high, with the endpoint labels
  inline ("1 · very masculine"). It is never two columns, so the scale always reads as one line.
- **Unlabeled points** show only the number, without a duplicated key and value.
- **9-option count bands** (SOI-R): a vertical list on phones.
- **Number, integer, date and time**: native inputs. Integer gets `inputmode="numeric"`, number
  gets `inputmode="decimal"`, all get `enterkeyhint="next"` (`"done"` on the last item) and
  `autocomplete="off"`. The 16 px font (`--t-body`, `aero.css:65`) prevents iOS zoom-on-focus.

**No hover dependence.** Wrap `.opt:hover` and `.btn:hover` in `@media (hover: hover)`. Add
`:active` pressed states and `-webkit-tap-highlight-color: transparent`. The selected state is
conveyed by fill, a check icon and `aria-checked`, never by hover.

**Soft keyboard (text items).**
- Add `interactive-widget=resizes-content` to the viewport meta. On Chrome Android, the layout
  viewport then shrinks with the keyboard, and the sticky bar rides above it.
- On iOS Safari, which ignores it, a `visualViewport` resize listener toggles `.kb-open` on the
  run section when the visual viewport is under 75 % of the layout height and a text field has
  focus. Under `.kb-open` the sticky bar is hidden and an in-flow **Next** appears directly under
  the field, so the keyboard never covers the control.
- The textarea grows with its content up to 40 vh.
- Typed text goes to the device outbox as a *draft* (debounced 500 ms, not sent to the server),
  so a killed app keeps the half-typed text. It is sent as an answer only on Next.

**Landscape phones** (`max-height: 500px` and landscape):
- Hide the top bar on the run screen and keep Exit in the bottom bar.
- Lay out the card in two columns: the question on the left, options on the right, scrolling
  independently.
- Show Likert rows horizontally (there is width).
- The sticky bar shrinks to 44 px.

**Other fixes.**
- Give `#runner` the `runner` class so the stem style (`aero.css:444`) applies. Change that style
  to `clamp(1.2rem, 1rem + 1.2vw, 1.6rem)` and drop its `min-height: 3.9em` on phones.
- Make the top bar shrink at 320 px to remove the horizontal overflow: hide `#who` and Demo
  below 600 px, and let Sign out move to the Exams screen.
- Use `min-height: 100dvh` instead of `100vh` (`aero.css:111`, `:372`).
- **Exit test** goes to the Exams screen. It needs no confirmation, because nothing can be lost.

---

## 4. Changes, file by file

### 4.1 API

| Route | Status | Shape |
|---|---|---|
| `GET /api/exam-sessions?status=open` | [NEW] | `{sessions: [{session_id, exams, short_titles, status, progress: {answered, total}, created_at, updated_at}]}`, newest `updated_at` first |
| `GET /api/exam-sessions/{sid}/script` | [NEW] | `{session_id, status, updated_at, cursor: {exam, item} \| null, frontier: {exam, item} \| null, items: [ {...present() output, show_if?, state: {answered: bool, skipped: bool, answer, before_16, revision}} ]}`. All subject items with `asked: true` whose `fills` resolve, in sequence order, *including* those whose `show_if` is unmet (the client needs them for offline branching). `present()` (`runner.py:156-185`) is reused per item; the response is gzipped (`app.py:614-621`). |
| `PUT /api/exam-sessions/{sid}/answers/{exam}/{item}` | [NEW] | Request `{answer \| skip: true, before_16?, op_id, client_at}`. Response 200 `{saved: {exam, item, answer, before_16, skipped, revision, answered_at, client_at}, superseded: bool, session: {status, updated_at, progress: {answered, remaining, total}, frontier}}`. Errors: 400 validation, 404 session or item, 409 `{error, status}` when not open. |
| `POST /api/exam-sessions/{sid}/answers:batch` | [NEW] | `{ops: [ {exam, item, answer \| skip, before_16?, op_id, client_at} ]}` is applied in order, each op in its own transaction. The response is `{results: [{op_id, ok, status, saved?, superseded?, error?}], session: {...}}`. A failing op does not stop later ops; 409 for a closed session stops at once. |
| `POST /api/exam-sessions/{sid}/answers` | [MODIFY] | Kept for compatibility and existing tests. It is routed to `save_answer`, so revisits are allowed, and it accepts optional `op_id` / `client_at`. The response is unchanged (the next question, `runner.py:261`) plus `saved`. |
| `PUT /api/exam-sessions/{sid}/cursor` | [NEW] | `{exam, item, client_at}` → 204. It is ignored when `client_at` is older than the stored one. |
| `GET /api/exam-sessions/{sid}` | [MODIFY] | `progress` gains `total` and counts visible answers only. The response adds `updated_at` and `cursor`. |
| `POST /api/exam-sessions/{sid}/finish` | [MODIFY] | 409 `{error, remaining}` when the path has unanswered items. |

The `answers:batch` path segment uses a colon. It fits the `[\w-]+` routes when written as
its own pattern, `r"/api/exam-sessions/([\w-]+)/answers:batch"`, which must be placed before the
generic answer routes in `App.routes`. `/answers/batch` would also work if the owner prefers.

### 4.2 Files

- **[NEW] `server/examrunner/migrations/0003_answer_edits.sql`**
  ```sql
  -- Exam runner store, migration 3: answers that can be changed and replayed; where the subject was.
  ALTER TABLE answer ADD COLUMN revision INTEGER NOT NULL DEFAULT 1;
  ALTER TABLE answer ADD COLUMN client_at TEXT;
  ALTER TABLE answer ADD COLUMN op_id TEXT;
  ALTER TABLE exam_session ADD COLUMN cursor TEXT;
  ALTER TABLE exam_session ADD COLUMN cursor_at TEXT;
  ALTER TABLE exam_session ADD COLUMN updated_at TEXT;
  CREATE INDEX IF NOT EXISTS exam_session_open ON exam_session (account_id, status, updated_at);
  ```
  This is valid on SQLite and PostgreSQL. The views in `0002_query.sql` select named columns and
  keep working.

- **[MODIFY] `server/examrunner/runner.py`**
  - `_path(account_id, row, ans)`: the visible items. Today's filter body (`:102-120`) without
    the `key in ans` exclusion.
  - `_pending`: becomes `[q for q in _path(...) if key not in ans]`.
  - `visible_answers(account_id, row)`: answers whose item is on the path, plus their `via` rows.
  - `save_answer(account_id, sid, exam, item, body)`: §3.3 rules. It replaces the pending guard
    (`:233-236`) with a lookup in the full sequence (`asked and respondent == "subject"`), and
    extends the `INSERT … ON CONFLICT` (`:257-260`) with `revision`, `client_at` and `op_id`. It
    compares stored and incoming `client_at` *inside* the `db.lock` transaction and touches
    `exam_session.updated_at`.
  - `answer(...)`: a thin wrapper over `save_answer` that returns `next_question`.
  - `script(account_id, sid)`, `set_cursor(...)` and `open_sessions(account_id)`.
  - `state()`: visible-only progress, plus `total`, `cursor` and `updated_at`.
  - `by_exam(sid)` and `consistency_responses(sid)`: take `account_id` and read
    `visible_answers`. The callers in `app.py:413` are updated to match.
  - `create()`: sets `updated_at`.

- **[MODIFY] `server/examrunner/app.py`**
  - Routes (`:91-96`): add the NEW routes above, with `answers:batch` before the per-item PUT.
  - `finish` (`:393-424`): check the frontier before claiming the session.
  - `export` (`:475-490`): see D2.
  - The handler already serves PUT (`:684`). CORS already allows PUT (`:602`).

- **[MODIFY] `ui/prototype/js/live.js`** (the runner section, `:209-330`, rewritten)
  - `Session`: script, local answers and path computation (`show_if` as in `runner.py:106-113`).
  - `Outbox`: `localStorage` key `mc-outbox:<subject_id>:<sid>`, enqueue/coalesce/flush/backoff,
    keepalive on `pagehide`, the `storage` event.
  - Cursor (`mc-cursor:<subject_id>:<sid>`) and drafts (`mc-draft:<subject_id>:<sid>:<exam>.<item>`).
  - `renderItem`: Back / Next / Skip, restore of stored `answer` / `part_b` / `unknown`,
    auto-advance rules, focus rules, layout class per response format.
  - Save-state indicator.
  - `api()` (`:24-35`): catch network errors and return `{status: 0, network: true}`. On a 401,
    the runner shows the sign-in sheet instead of calling `signOut(true)`, and `signOut` no longer
    clears the session id or outbox (`:63`).
  - `renders.run` (`:211-219`): resume order §3.3. A non-404 failure no longer deletes the id
    (`:215`).
  - `renders.exams` (`:188-198`): **Continue** from `GET ?status=open`.
  - Routing: `#/run/<sid>`. `route()` (`:40-48`) already splits on `/`, so the sid is read from
    the second segment.
  - Keys (`:325-330`): the full table in §3.2.

- **[MODIFY] `ui/prototype/live.html`**
  - Viewport meta (`:5`): add `interactive-widget=resizes-content`.
  - `#runner` (`:114`): add `class="runner"`.
  - A save-state live region (`role="status"`) inside the bar the runner renders.
  - The small live-only styles (`:10-20`): the `.err` and `.live-hidden` precedent.

- **[MODIFY] `ui/prototype/css/aero.css`**
  - New `.run-bar` (sticky, safe-area).
  - `.likert-row` / `.likert-list` with `@container` rules.
  - `@media (hover: hover)` around the hover rules at `:212`, `:342`, `:390`, `:426`, `:545`.
  - `.opt { touch-action: manipulation }`.
  - `100dvh`.
  - `.kb-open` rules.
  - The landscape rule.
  - Phone top-bar rules in the `max-width: 600px` block (`:590-611`).
  - The `.runner .stem` size (`:444`).

- **[MODIFY] `ui/prototype/js/app.js`**: optional, to keep the demo matching. Move its Back/Next
  bar into the same `.run-bar` markup, and switch its 7-point layout to the Likert row/list. It
  has no persistence (demo only).

- **[MODIFY] `docs/modules/server.md` §5**: describe the new routes, the answer-change semantics,
  visible answers, the finish check, and `migrations/0003`.

- **[MODIFY] `docs/ui/frutiger-aero.md` §2.8 and the accessibility list**: the run bar, the
  Likert layouts, the save state, the keyboard table, the landscape rule.

- **[NEW] `server/tests/test_exam_flow.py`** and **[NEW] `server/tests/browser/exam_flow.js`**
  (§5).

---

## 5. Tests

### 5.1 `server/tests/test_exam_flow.py` (unittest, `App.dispatch` without a socket, `helpers.config` / `tempdir`, as in `test_review_fixes.py`)

Navigation and editing:

1. `test_change_earlier_answer`: answer three QCAE items, then PUT a new value for the first.
   Expect 200, `revision == 2`, the new value in `script`, and progress `answered` unchanged.
2. `test_post_answers_accepts_revisit`: the legacy `POST …/answers` for an answered item returns
   200, the next question is unchanged, and the value is updated.
3. `test_skip_then_answer`: skip an item, then answer it. `skipped` becomes 0 and progress counts
   it once.
4. `test_answer_then_skip`: changing an answer into a skip stores `skipped = 1`, and `by_exam`
   omits it.
5. `test_merged_edit_rewrites_answers_for`: with a decisions file that merges a QCAE/RAADS-R pair,
   edit the merged item. Every `via` row carries the new value and the same `answered_at`.
6. `test_part_b_round_trip`: `before_16` is stored, returned in `script`, and changed on an edit.
7. `test_unknown_round_trip`: `presentation = "unknown"` is restored in `script`.

Branching and scoring safety:

8. `test_show_if_flip_hides_and_reveals`: in `pasqb`, set `primd1 = E` and answer `E1`, `E2`;
   then set `primd1 = I`. Expect `I1`/`I2` unanswered on the path and frontier = `I1`, while
   `E1`/`E2` rows still exist but are absent from `state().progress`, `by_exam` and
   `consistency_responses`.
9. `test_show_if_flip_back_restores`: set `primd1` back to `E`. `E1`/`E2` are visible and answered
   again, and nothing was deleted.
10. `test_pasqb_scoring_ignores_hidden_twin`: after test 8, answer `I1`..`I36` and finish. The
    stored PAS Basic input contains the I answers only, with no order collision
    (`pipeline.py:155`).
11. `test_partner_presentation_hidden_after_orientation_change`: answer it under `bisexual`, then
    change to `heterosexual`. It is not in `by_exam["anima_animus"]` at finish.

Idempotency and ordering:

12. `test_replay_same_op_id`: the same PUT twice gives 200 both times, `revision` 1, and one row.
13. `test_batch_in_order`: a batch of `[primd1=E, E1, primd1=I]` gives all ok, final `primd1=I`,
    `E1` stored but hidden.
14. `test_batch_partial_failure`: one invalid option in the middle gives that result 400 and the
    others ok.
15. `test_older_client_at_superseded`: a PUT with `client_at` T2, then one with T1 < T2, returns
    `superseded: true` and keeps the T2 value.
16. `test_off_path_item_accepted`: a PUT for `I1` while `primd1 = E` gives 200, stored, not visible.
17. `test_non_subject_or_unasked_item_refused`: `anima_animus.polarity_observer.*` gives 404 (or
    400), as does a suppressed `asked: false` item.

Session lifecycle:

18. `test_write_after_finish_is_409`: finish, then PUT gives 409 with `status: "scored"`; a batch
    also gives 409.
19. `test_finish_refused_with_unanswered`: 409 `{remaining: n}`; after answering or skipping the
    rest, 200.
20. `test_open_sessions_list`: two open sessions and one scored. `?status=open` returns the two,
    newest `updated_at` first, and only the caller's account. Another account sees none.
21. `test_cursor_round_trip_and_stale_ignored`: PUT the cursor at T2, then at T1, and the stored
    cursor stays T2. `script.cursor` returns it.
22. `test_script_contents`: every subject `asked` item with resolvable `fills` appears in sequence
    order with `show_if`. Observer items are excluded. No item carries a score, a `scoring_ref`
    or a `reverse_keyed` flag (scores never reach a screen).
23. `test_expired_token_then_resume`: expire the auth row, PUT gives 401; sign in again as the
    same dev subject, replay the same `op_id`, get 200 and one row.
24. `test_migration_0003_adopts_existing_store`: open a store made with migrations 1-2 that holds
    answers. After migration, `revision = 1` and `client_at` is null, and edits work (pattern of
    `test_storage.py:57`).
25. `test_concurrent_puts_same_item`: two threads PUT different values with distinct `client_at`.
    The final row is the later `client_at`, with no exception (the `db.lock` in `runner.py:255`).

### 5.2 Headless browser check: `server/tests/browser/exam_flow.js`, driven by `server/tests/test_exam_flow_browser.py`

The Python test starts `serve(app, port=0)` in a thread, as `LiveUI` in `test_e2e.py:157` does,
and runs `node exam_flow.js <base_url>` with `subprocess`. It skips with a reason when `node` or
`require('playwright')` is unavailable. The script uses `chromium.launch()` and nothing is
installed. Each check prints one JSON line, and the Python side asserts on them.

1. **Back/Next.** At 390 × 844 (`isMobile`, `hasTouch`): answer three items by tap, press Back
   twice. The first item shows its stored option `aria-checked="true"`. Change it, press Next
   twice, and the server's `script` has the new value.
2. **Reload resume at a revisited item.** Go Back to item 2, then `page.reload()`. Item 2 is
   shown (the cursor), not the frontier.
3. **Offline.** `context.setOffline(true)`; answer two items. The save state reads "Offline ·
   will sync" and `localStorage` holds two operations. `setOffline(false)`: within 5 s the state
   is "Saved", the outbox is empty, and the server has both answers.
4. **Killed tab.** Offline, answer one item, close the page; open a new page on the same context
   online. The answer reaches the server and the UI resumes on the next item.
5. **Flaky network.** `page.route('**/answers**')` fails the first two requests with
   `route.abort('timedout')`, then continues. The answer is stored exactly once (`revision` 1)
   with no error text shown.
6. **Double tap.** Two `click()`s on the same option in one task. No error text is shown, one
   server row exists, and the cursor advanced one item.
7. **Auth expiry.** Delete the auth row server-side, then answer. The sign-in sheet appears and
   the outbox keeps the operation; dev sign-in as the same subject flushes it. The session id is
   still in the URL and storage.
8. **Branch edit in the UI.** In `pasqb`, set `primd1 = E`, answer `E1`, go Back to `primd1`,
   choose `I`, press Next. The question shown is `I1`, and "of N" is unchanged at 39.
9. **Phone layout at 320 × 568:**
   - `document.documentElement.scrollWidth <= 320` on choice, Likert-7 and PASQ items;
   - the bounding box of every `.opt`, `.likert-row button`, Back and Next is ≥ 44 × 44;
   - Likert-7 options are in one row (same `top`) or one column (same `left`), never two
     columns;
   - Next's bottom edge is ≤ `innerHeight` without scrolling (sticky);
   - the bar's computed `padding-bottom` uses `env(safe-area-inset-bottom)` (check the
     stylesheet text).
10. **Landscape 844 × 390.** No horizontal overflow, Next visible, the question and the options
    both inside the viewport.
11. **Soft keyboard proxy.** On a text item at 390 × 844, focusing the textarea then calling
    `page.setViewportSize({width: 390, height: 420})` gives `.kb-open` and an in-flow Next
    visible under the field.
12. **Keyboard.** Desktop 1280 × 800: `2` selects option 2, `ArrowLeft` goes Back, `ArrowRight`
    goes Next, focus lands on `#h-run` after each move, and `Enter` in a text `<input>` advances.
13. **Reduced motion.** `page.emulateMedia({reducedMotion: 'reduce'})`: a tap selects without
    advancing.
14. **No score on screen.** After finish, the page text contains no digits that follow
    "score" or "%" (the same guard as `test_e2e.py`'s LiveUI flow).

Screenshots at 320 × 568, 390 × 844 and 844 × 390 go to `docs/research/daily-practice/shots/`
when `MC_SHOTS=1` is set.

---

## 6. Decisions for the owner

Each item gives the recommendation first.

- **D1. Answers after Finish.** *Recommend: locked.* A finished session is read-only; to change
  answers, take the exam again (a new session and a new take, which the profile already keeps
  as history). The alternative is a **Reopen** action that sets the status back to `open` and
  re-scores on the next finish. That requires the pipeline to replace the observations
  `<module>-<sid>` instead of skipping them (`pipeline.py:273`), which changes the
  meaning of an observation id.
- **D2. Hidden answers after a branch change.** *Recommend: keep the rows, exclude them from
  scoring and progress, and leave them out of `GET /api/me/export`'s `answers` list (or list them
  with `"hidden": true`).* Keeping them makes flip-back lossless. The alternative, deleting them
  on the flip, is simpler to explain but loses typed work if the subject flips back.
- **D3. Swipe.** *Recommend: no swipe navigation.* The alternative is swipe-right = Back only
  (horizontal travel > 60 px, more than 2× the vertical travel, starting more than 24 px from
  either screen edge), never swipe-left = Next.
- **D4. Answer history.** *Recommend: no history table; the `revision` counter only.* Which
  answers a subject changed, and how often, could interest the analysis later. If wanted, add an
  `answer_change(session_id, exam, item, old, new, at)` table in the same migration.
- **D5. Sign out with unsent answers.** *Recommend: ask once ("N answers are not saved yet. Sign
  out anyway?").* The alternatives are to sign out silently and keep the outbox on the device for
  that subject's next sign-in, or to block sign-out until synced.
- **D6. Auto-advance on revisited items.** *Recommend: off; tap changes the answer, Next moves.*
  The alternative is always auto-advance (except under reduced motion and on `part_b` items),
  as on first pass.
- **D7. Exam titles on phones.** *Recommend: show `short_title` in the runner caption.* Full
  titles like "Anima / Animus: routing form, polarity (TMF) and stage blocks" take two to three
  lines at 320 px (observed).
- **D8. Randomised option order for PASQ** (the block `display` notes, currently not implemented).
  *Recommend: implement it with a per-session-and-item seed, so Back always shows the same
  order.* This is out of scope here, but if it is ever built without a seed it would break Back.
