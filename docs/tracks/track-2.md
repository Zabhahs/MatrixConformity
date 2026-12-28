# Build track 2: the cards, the soul, the Tree of Life and the garden

Started 2026-12-26 on the owner's order: "initiate & oversee fable sessions to address incomplete
features; they are authorized to orchestrate using ponytail". This page is the track's own record:
phase by phase, what is built, what is not, and every decision taken. The phases are those of the
third plan in `implementation_plan.md`: 8, 9 (the renderer and client parts), 11a, 11b and 12.

How the work is done: a lead session plans and checks; builders on Sonnet and Opus build each piece
at the ponytail level "full"; a fresh agent that did not build a phase verifies it before it is
reported. The branch is `claude/track-2-cards-soul-garden`. Each phase goes to the integration
branch as a pull request.

## Decisions taken by delegation

The owner delegated open points in the twenty-first statement of `docs/VISION.md`. Each decision
below is the plan's recommended answer. Each names what undoes it.

| Decision | What was built | What undoes it |
|---|---|---|
| S1 Sphere states | Five states (dark, kindled, revealed, whole, deepened) from the data at each station. Da'at is hidden until two instruments have been compared | Edit the thresholds in `modules/structure/spheres.json` |
| S2 What a sphere opens | Every single-module reading in full: insights, the write-up sections, what would reveal more | The insights filter and section table read by `server/examrunner/tree.py` |
| S3 The clickable anima / animus | The scene names the operative figure. It opens the Yesod reading | The `figure` block in `modules/visualizer/resolver/resolve.py` |
| G1 Meters | Plants and the level follow the total count of days, so the garden never shrinks. The streak counts consecutive local days | `meters` in `modules/visualizer/maps/garden.json` |
| G2 Density | 84 daily plants and 12 of each specialty at most. Past that, older plants grow instead | `density` in the same file |
| L2 The card faces | Six faces drawn from the question's own answer format (two halves, a row of stones, a dial, a ladder, a written answer, an instruction). Each block of questions has its own suit picture | The table FACES in `ui/prototype/js/live/cards.js` |
| L3 Cards or a plain list | The person's own choice on the device wins over what the server dealt. The answer records which one was used | `presentation` handling in `ui/prototype/js/live/hand.js` |
| L9 Changing an answer | Back lays the last card on the table again. A changed answer is sent once | The same file |
| L11 The old exam runner | Where the server has hands, the whole-instrument runner shows only with owner access, the development login, or `live.html?runner=1`. Where it has none, the exams stay for everyone | The function runnerOpen in `ui/prototype/js/live.js` |
| G3 The maxims | One maxim a day in the file's order, counted from the person's first day | `counted_from` in `modules/garden/maxims.json` (`"date"` gives everyone the same maxim on a date) |

Choices the builders made inside those decisions:

- **Where an insight sits.** An insight shows at the station that holds its module. One that reads
  two modules shows at both. Following the descent routes instead would put nearly everything at
  Tiferet and Yesod. Undone in one filter of `server/examrunner/tree.py`.
- **A percent in a divergence prompt is written in words**, with the wording the exam runner already
  uses, so no score is on screen.
- **The tree overview is light and a sphere's sheet is one more call.** One large call would build
  every write-up each time the tree opens.
- **Days are numbered by first sign-in time**, so a later change of time zone cannot renumber plants.
- **The first signed-in request of a local day records the day.** Signing in alone records nothing.
- **Where the plants stand.** In rows behind the soul, to its right and left. Day 1's plant is to the
  right, in plain view. The whole garden turns to face the opening shot, which differs by birth
  place. Undone in `bed` and `rows` of `modules/visualizer/maps/garden.json`.
- **A plant grows by 0.08 a day, up to 1.24 times its first size.** Same file, `grow_step` and
  `size_max`.
- **Hands or exams is asked of the server once for each page load.** A missing hand route means the
  exams stay. Nothing is guessed from a failed call.
- **A tap on the soul raises it into the tree.** The reading of its texture stays under "Explain
  this". A second tap on an anima or animus soul opens the Yesod reading (S3).

## Things only the owner can supply

| Thing | What ships now | Where it goes |
|---|---|---|
| The maxims | An empty list with its format. No maxim is shown and none is invented | `modules/garden/maxims.json` |
| The level names and thresholds | Five placeholder levels at 7, 30, 90, 180 and 365 days, marked as placeholders | `levels` in `modules/visualizer/maps/garden.json` |
| Approval of the plants and animals | Fourteen kinds designed for this project, listed in `docs/modules/garden.md` | The same map; the models are in the renderer |

## Open points passed up

1. **Should a person's export hold their sign-in days?** The export route says it returns everything.
   The new sign-in days are not in it, because adding them changes an output the old-build
   comparison watches. Choices: add a list of days to the export (a few lines and one new allowed
   difference), or leave them out. Recommended: add it. Until answered the days are stored and
   travel in the store bundle. Either choice is undone with no change to stored data.
2. **Keter is whole with very little.** A module that has no clarity figure counts as clear. So
   Keter is whole as soon as anything is held there, and entering birth data twice makes it
   deepened. Choices: leave it, or make Keter need the birth record. It is data in
   `modules/structure/spheres.json` either way. Nothing was changed.
3. **Hod and Malkhut cannot become whole yet.** Hod needs the chat intake and the journal, and the
   server has no route to upload either until the journal phase. The sheet still lists them under
   what would reveal more.
4. **The old-build comparison.** Settled by the overseer (X31, X32). This track's gate is now PASS
   with 0 differences.
5. **A new person's first plant is faint.** On a nearly empty profile the picture is coarse and grey
   and mostly the plant's gold glow shows. Choices: leave it; or draw the garden at full detail
   whatever the profile's clarity (the garden is then the one clear thing in a hazy scene).
   Recommended: the second, after the owner has seen both. Nothing was changed.
6. **A wide soul hides part of a full garden.** At day 365 about 40% of the plants stand behind a
   wide hazy soul in the opening shot. Other camera angles show them. Choices: leave it, widen the
   bed, or raise the camera. No recommendation until the owner has seen the pictures.
7. **Questions for the server side of the hand** (passed to the overseer for track 1): finishing a
   hand carries no date; whether the dealt presentation is stored for each hand; what a changed
   answer after the hand closed does; what `changes` means for a reopened card.

## Phase 11a: the Tree of Life endpoint and scene data — built, verified

Built by a Sonnet builder; verified by a fresh Opus agent, whose four findings were fixed.

- `GET /api/me/tree`: every station with its name, state, stage in words and modules, and the 22
  paths. `GET /api/me/tree/{station}`: one sphere opened, with its insights, write-up sections,
  what would reveal more, and at Da'at the prompts on answers that point different ways.
- The scene gained `tree` (sphere positions, states, paths, the operative figure) and the style
  gained `circle` (the four alchemical colours and the seven metal glyphs).
- The four sample scenes were re-resolved. Each gained those fields. The only value that moved is
  the hash of the style map.
- Not built here, because another track owns the source: the group insights and the cards laid at a
  station. Both lists are empty until then.
- What the verifier found and what was done: the write-up table named three section ids that do not
  exist, so Yesod and Malkhut showed no write-up (fixed, with a test on every id); a sentence about
  Keter was untrue (corrected); the percent wording was a second copy (the runner's is used now);
  one insight showed at no station (it shows at Malkhut now).

## Phase 12: the garden of the mind — built; the data side verified; the drawing's verification under way

- Built: migration 0009 (the `login_day` table, for SQLite and PostgreSQL); the pure functions for
  the two meters and the level in `modules/garden/`; the garden map; `scene.garden` in the resolver;
  `GET /api/me/garden`; the day recorded on the first signed-in request of a local day.
- The scene carries a garden only when the server passes the login days, so the sample scenes did
  not move.
- The data side was verified by a fresh Opus agent on SQLite and PostgreSQL. Its findings were fixed:
  the maxim's day count could go below zero; a zone stored later now re-dates the days (zone_set in
  `server/examrunner/garden.py`); a creature could stand on a plant.
- The drawing: `modules/visualizer/renderer/garden.js`. Five everyday plants, three special plants
  for the 3rd, 5th and 7th day of a run, six creatures. All designed for this project and listed in
  `docs/modules/garden.md`. Six screenshots are kept with the renderer's check.
- Placement: day 1's plant is in the opening shot, clear of the soul, for 60 of 60 test accounts on
  desktop and phone. The renderer's check fails if one is missed.
- Today (track 1's screen) carries the garden's meters and maxim; a test runs it against the real
  garden module.
- Not checked: a real phone or graphics card; birth places near the poles.

## Phase 8: the card hand — built and verified; the verifier's findings being fixed

- The item controls moved to `ui/prototype/js/live/controls.js`, shared by the runner and the cards.
- The card faces: `ui/prototype/js/live/cards.js`. Verified by a fresh Opus agent: 2,518 saved
  values over every question, none wrong. Its findings were fixed.
- The hand: `ui/prototype/js/live/hand.js`, against the routes in `docs/design/daily-loop-api.md`.
  A hand of seven, one card at a time, a discard pile, the spread at the end.
- A fault found on the way, older than this track: the 0 to 10 scale of the AACS showed 1 to 11 and
  stored one less than the number tapped. Fixed in commit 381d9dd, with a browser test. Stored
  answers were not rewritten.
- The hand's verification (a fresh Opus agent with its own strict stand-in for the server): the
  normal path is sound. Four faults must be fixed before a server with hand routes goes live: a
  digit key saved the wrong number in the plain list; one failed call showed the whole exam list;
  a quick Skip erased an answer; an answered card was asked again after reopening. A fixer is on
  all of its findings.
- Not checked: the hand against track 1's real routes; a real phone; Safari or Firefox; a spoken
  screen reader.

## Phase 11b: the soul's rise, the circle, the spheres — built, not yet merged; verification under way

Built by an Opus builder on its own branch: the soul rises into the tree on a tap, the alchemical
circle, the ten spheres in their states, a sheet for each sphere, the clickable anima or animus.
Paths and stations are read from the tree's data at run time. Known weak points: the arms are hard
to see on low-clarity souls; two sphere targets are under 44 px on a phone.

## Phase 9: the end-of-hand sequence and the delta in the renderer — not started

It waits on the hand (phase 8) and on track 1's end-of-hand result. Today the end of a hand has a
"See the soul" button.
