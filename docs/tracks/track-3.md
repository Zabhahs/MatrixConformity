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

## Phase by phase

(Each phase is filled in as it is finished.)
