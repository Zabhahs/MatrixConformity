# The garden of the mind

The owner asked for it in the fourth statement of `docs/VISION.md`. Each day you sign in adds one
plant to the landscape. This page covers the server and the data. The drawing and the Today screen
are not built yet.

## What is stored

One row for each account and each day with a sign-in: the local date and the time of the first
signed-in request that day. Rows are never deleted.

The local date uses the account's time zone when the account has one. Today no account has one,
so the date is the UTC date.

`zone_set(db, account_id, tz)` in `server/examrunner/garden.py` is for the code that first stores an
account's zone, and nothing calls it yet. It re-dates the account's rows from the time each one keeps,
oldest first. A row whose new date another row already holds is left as it is.

## The two meters

- **Total.** Every day you have signed in. It never falls. The plants and the level follow it.
- **Streak.** Days in a row. A missed day starts it again. The bonuses will follow it when built.

## The level

The ladder is in `modules/visualizer/maps/garden.json`. It stands at 7, 30, 90, 180 and 365 days.
The level names are placeholders. The owner gives the names and may change the days.

## The maxim of the day

The owner's maxims go in the list in `modules/garden/maxims.json`, one string each. The list is
empty now, so there is no maxim. Each person starts at the top of the list on their first day and
moves one line each calendar day. After the last line it starts again. Set `counted_from` to
`date` and everyone reads the same maxim on a given date.

## Where to read it

- `GET /api/me/garden` returns the two meters, the level, the maxim and the garden.
- `GET /api/me/scene` carries the same garden. See `docs/visualizer/clarity-and-scene.md`.
- For another screen on the server: `meters_and_maxim` in `server/examrunner/garden.py`.

## Choices you can change in the data

A plant keeps its place only while the numbers and kinds in `modules/visualizer/maps/garden.json`
are unchanged: changing the kinds, rings or caps re-places plants in gardens already grown.

| Choice | Where | Now |
|---|---|---|
| Which meter the plants and the level follow | `meters` in `garden.json` | total |
| How many plants can be seen | `density` in `garden.json` | 84 daily, 12 of each special kind |
| Where they stand | `rings` in `garden.json` | rings round the plinth |
| Levels | `levels` in `garden.json` | placeholders |
| Maxim order | `counted_from` in `maxims.json` | from each person's first day |
