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
4. **The old-build comparison fails on 12 outputs on `main` itself.** The overseer has this. This
   track's gate is "those 12 and no other".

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

## Phase 12: the garden of the mind — data and server side built; the drawing and the Today screen in progress

- Built: migration 0009 (the `login_day` table, for SQLite and PostgreSQL); the pure functions for
  the two meters and the level in `modules/garden/`; the garden map; `scene.garden` in the resolver;
  `GET /api/me/garden`; the day recorded on the first signed-in request of a local day.
- The scene carries a garden only when the server passes the login days, so the sample scenes did
  not move.
- Run on PostgreSQL once by the builder.
- Not yet verified by a fresh agent. Not yet built: the drawing in the renderer, the maxim and the
  meters on the Today screen.

## Phase 8: the card hand — in progress

The item controls and the card faces are being built. The hand itself is built against the routes
in `docs/design/daily-loop-api.md`.

## Phase 11b: the soul's rise, the circle, the spheres — in progress

## Phase 9: the end-of-hand sequence and the delta in the renderer — not started

It waits on the hand (phase 8) and on track 1's end-of-hand result.
