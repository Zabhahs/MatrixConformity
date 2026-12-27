# Track 3: the journal, reflection, the Homunculus, install and reminders

This is the record of build track 3. It is written for the owner. It says, phase by phase, what
is built, what is not, and every decision taken on the way.

The track was started on 2026-12-26 under the owner's order to "initiate & oversee fable sessions
to address incomplete features". It covers phases 13, 13b, 14 (the client part), 15, 16 and 17 of
the third plan in `implementation_plan.md`. The work is on the branch
`claude/track-3-journal-homunculus`. Each phase goes to the integration branch as a pull request.
Nothing here is deployed. No paid model was called. No money was spent.

## Journal entry function for other tracks

Other tracks write a journal entry by calling one function, "add_entry in
server/examrunner/journal.py":

```python
from examrunner import journal

entry = journal.add_entry(db, account_id, text, kind="written", ref=None, exercise_id=None)
```

- `db` is the server's store object (the App's `db`). `account_id` is the account's id, as
  `authenticate()` gives it. `text` is the entry's words.
- `kind` is one of `written`, `import`, `explanation`, `reflection`.
- `ref` is an outside id. For an explanation it is the prompt's id, for example `D-QCAE-RAADS-3`.
  A second call with the same account, kind `explanation` and `ref` replaces the first entry's
  text. It does not add a second entry.
- It returns the stored entry as a dict with at least `id`, `kind`, `ref`, `text`, `created_at`.
- Track 1 calls it from the explanations route as
  `journal.add_entry(db, account_id, text, kind="explanation", ref=prompt_id)`.

The function arrives with phase 13. Until phase 13 is merged the module does not exist.

## Decisions taken by delegation

The owner delegated open points in the twenty-first statement of `docs/VISION.md` ("Ask the
questions and auto resolve open points in line with my sensibilities"). Each decision below takes
the plan's recommendation. Each names what undoes it.

| Decision | What was taken | What undoes it |
|---|---|---|
| J1, import paths | The in-app journal and file import first, with new Google Keep and Evernote adapters, and a token route an Apple Shortcut can post to. The native share extension waits for the store wrapper. | Say "J1: drop" and name the path to remove. Each import path is one adapter file. |
| J2, storage | Journal entries live in the main database behind the storage adapter. They are in the export. They go when the account is deleted. The import token is separate and can be revoked. | Say "J2: separate store". The entries move through the export and import bundle. |
| Migration numbers | The journal is migration 0010, the Homunculus 0011, push 0012. The plan's file names said 0008, 0009 and 0010. The numbers were reserved per track so four tracks do not collide. The migration runner applies any number not yet recorded, so a lower number arriving later is still applied. This was checked in "migrate in modules/profile/uprofile/adapter.py". | Nothing to undo. It is a numbering matter only. |
| The account's time zone | The journal reads the account's zone through one function. It returns UTC until track 1's zone column lands. | It switches itself when the column exists. |

| The reflection table, J-R1 | The table from profile to exercise is in the code as proposed data. While its status says "proposed", only its last row chooses, the row for a person with no signal. Every person is offered the same exercise. Nothing is chosen from the profile. | Write "approved" as the status in "modules/reflection/mapping.json". |
| The export and explanations | An explanation of conflicting answers is stored as a journal entry of kind `explanation`. The export lists the journal. The comparison with the old build has one new allowed entry that names exactly that key. | Say "explanations out of the export". It is one line in "export in server/examrunner/journal.py". |
| H1, H3 to H7 | Taken as the plan recommends, as data in "modules/homunculus/stance.json". | Each is a value in that file. |

## Phase by phase

### Phase 13: the in-app journal and import. Built.

What is built:

- A journal screen. A person writes a page, reads the list, searches it, and deletes a page.
  A page written with no connection is kept on the device and sent later.
- Import of files: Markdown, text, HTML, Day One, Google Keep Takeout, Evernote, and a ZIP of
  these. The answer lists what was added, what was already there, and what was left out and why.
- Import tokens for an Apple Shortcut. A token opens journal import and nothing else. Only its
  hash is stored. It can be revoked.
- Entries are in the export. They go when the account row is deleted.
- Three counts go to the profile: the number of entries, the words, the span of days. No text
  of an entry goes to the profile.

Who checked it: the builder (Sonnet) ran its tests. A second helper (Opus) that did not build it
attacked it. It found three serious faults and eight smaller ones. All were fixed and each fix
has a test. The token's scope, the separation between accounts, the ZIP paths and the page's
handling of HTML held under attack.

What is not built or not checked:

- No real Google Takeout, Evernote export or Apple Shortcut was tried. The adapters were tested
  on small files written for the tests.
- No real phone, Safari or screen reader was tried.
- Account deletion does not exist in the server yet. The journal tables go with the account row.
  Whoever builds account deletion must also clear the three journal counts in the profile store.
- Times show in UTC until the account's time zone exists.
- Signing out does not warn about a page that has not been sent. The page stays on the device
  and is sent at the next sign-in to the same account.

Things added that nobody ordered. Each is the owner's to keep or remove:

| What | Where | Why it is there |
|---|---|---|
| An import request may be 32 MB. Other requests keep the old 256 KB. | "MAX_IMPORT in server/examrunner/journal.py" | A Takeout ZIP does not fit in 256 KB. A Takeout with many photos may still be too big. |
| A ZIP may unpack to 256 MB. | "MAX_UNZIPPED" in the same file | A small ZIP can unpack to a very large size. |
| "Delete this page?" is asked before a delete. | "ui/prototype/js/live/journal.js" | A delete cannot be taken back. |
| Search reads the first 500,000 bytes of distinct words of one entry. | "modules/intake/store.py" | The PostgreSQL index has a size limit. |
| 50 entries a page. Binned Keep notes are left out. Chat exports are refused as "not a journal format". | "server/examrunner/journal.py", "modules/intake/adapters/keep.py" | Builder's choices. |

One open point from this phase. A page with very deeply nested quotes grows when it is imported,
because each quote level adds a mark to every line. About 56 KB can become 16 MB of stored text.
Larger input could exhaust the server's memory. The choices: (A, recommended) keep at most about
20 levels of quote marks, a one-line change that loses only nesting beyond that; (B) leave it.
B holds until the owner answers. It was not added because it is a limit nobody ordered.

### Phase 13b: reflection. Research and module built. Route and screen not yet built.

What is built:

- The research in `docs/research/reflection/`: 22 exercises a person can do alone in writing,
  each with its source, and a proposed table of 27 rows from profile to exercise.
- The module in `modules/reflection/`: the exercises and the table as data, and the choice of the
  day's exercise. What goes to the screen carries no method name, no family and no source.

What the owner should know:

- No wording was invented. Of 91 prompts, 4 are short phrases from a source, 79 restate a step a
  source describes, and 8 are empty and wait for the owner. An exercise with an empty prompt is
  not offered. So 14 of 22 exercises can be offered today.
- 27 journal articles were opened and read at the cited passage or in summary. The books and the
  public worksheets could not be opened from the build machine. They are marked as not verified.
- Nine rows of the table rest on published evidence. Eighteen are the researcher's judgement and
  are marked so.
- Rows keyed on a profile value have no cut-off anywhere, so they cannot be switched on yet.
- The research gave no row to a person who marked self-harm. With the table approved, such a
  person could still be offered an exercise through another row. The research asks the owner
  what should be offered to that person.
- No one with clinical training has read any of it.

### Phase 15: the Homunculus as the guide. Built. His look and name wait for the owner.

What is built:

- His lines as data: 60 lines for greeting, before the hand, one reaction after the hand, after
  the soul is seen, idle states, invitations, and "what is this?". The first week is gentler.
  He is silent during a hand. No model is called.
- A route that gives the day's lines, and his corner of the screen with his figure.
- His figure, drawn in code in the project's low-poly style: a being of black soot in a corked
  round flask on a small iron stand. Pictures: `docs/tracks/img/homunculus-figures.png` and
  `docs/tracks/img/homunculus-corner-360.png`.

Who checked it: a second helper (Opus) that did not build it. It found no score reaching a line
or the screen, no way to inject HTML, and no leak between accounts. It found thirteen faults of
behaviour. All were fixed.

What is empty and waits for the owner:

- **His look.** The plan says concept art goes to the owner before he is built. He was built to
  the owner's description in words, and the pictures above are for approval. To change him, edit
  the poses in "modules/visualizer/renderer/homunculus.js".
- **His name.** The field is empty. He has a line that asks for a name after the first week, but
  there is nowhere to store a name yet. That storage comes with phase 16's server part.
- **His voice.** The lines are a first draft for the owner to read.

What does not work yet, and why:

- He cannot say that something is new. Nothing stores what the person saw last. Until then he
  says nothing about what is new, and eight lines cannot appear.
- The hand of cards, the tree and the garden are other tracks' work. Until they land he stays on
  his arrival lines. The hand's client must call three functions that his corner offers.
- His clock is UTC until the account's time zone exists. He may be asleep in a person's afternoon.
- On a 360 px screen his flask covers the right end of one field on the first form until the
  page is scrolled.

Two points the owner may want to rule on:

- If the new insight is the one that says the person marked self-harm, his invitation would show
  that insight's title in the corner of the screen. No exception was added.
- His teasing lines about a slow card do not know what the card asked.

### Phase 16: the Homunculus conversation. The module is built. The server part and the screen are not yet built.

No money was spent. No model was called. No key was asked for. The only provider is a fake one
that answers from recorded replies written for the tests.

What is built in `modules/homunculus/`: the context builder (words only), the stance as data,
the provider seam with the fake provider, the checks on a reply before it is stored, memory as
plain functions, and an evaluation of 14 scenarios on recorded replies.

The scripted response to self-harm: the trigger, the end of the conversation, the referral-card
flag and the support-services file are built. The words of the response are not built. This was
passed to the owner through the overseer on 2026-12-27.

What is empty and waits for the owner: the support services per country, the model per route
(decision H2), and how permission and disclosure are given (X1).

### Phases 14 and 17. Not started.
