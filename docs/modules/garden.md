# The garden of the mind

The owner asked for it in the fourth statement of `docs/VISION.md`. Each day you sign in adds one
plant to the landscape. This page covers the server, the data and the drawing. The Today screen is
not built yet.

## What is stored

One row for each account and each day with a sign-in: the local date and the time of the first
signed-in request that day. Rows are never deleted.

The local date uses the account's time zone when the account has one. Today no account has one,
so the date is the UTC date.

`zone_set(db, account_id, tz)` in `server/examrunner/garden.py` is for the code that first stores an
account's zone, and nothing calls it yet. It re-dates the account's rows from the time each one keeps,
so a run of days stays a run. A row whose new date another row already holds is left as it is.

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

## How it is drawn

The code is `modules/visualizer/renderer/garden.js`. The garden belongs to the world, not to the
soul: solid low-poly shapes, lit by the same Sun, Moon and mist as the land. Each plant and each
creature has its own model, designed for this project.

- **Movement.** Plants sway slowly and their feet stand still. Each creature has one small loop.
  The wickmoth circles. The pebbleback plods round a small ring. The quillnap breathes. The
  inkwader dips its beak. The foldear folds its ears. The ribbonfin swims a figure of eight.
  When the device asks for reduced motion, all of it stands still.
- **Today's plant.** A soft gold glow stands behind the newest plant and a few motes rise round it.
  When the day went into an older plant, the mark is on that plant.
- **Light.** The lanternreed's pods, the spoonleaf's bead and the wickmoth's belly glow at night.
  At night the plants also keep a little of their own colour, so the kinds can be told apart.
- **Where the plants stand.** On the ground the opening shot shows, in two halves right and left of
  the soul. The camera looks up at the sky, so that ground starts about 7.6 units behind the soul.
  Day 1's plant stands to the right of the soul, in plain view. Later everyday plants fill outward
  from there. The rosebush and the other special kinds start on the left.
- **The opening shot.** It looks a different way for different birth places. The renderer turns the
  whole garden to face it. If a person's birth data changes, the garden turns with the shot.
- **What the camera sees.** Day 1's plant is in the opening shot for all 60 accounts tried, on a
  desktop and on a phone, and clear of the soul. At day 365 the whole garden is in the opening shot
  on a desktop and in the app's phone picture. On a tall full-screen phone about eight or nine plants
  in ten are. A wide, hazy soul (a profile with little in it yet) hides about four in ten of a full
  garden. The other angles show part of the garden, and one of the five looks up from below and shows
  no ground.
- **Early profiles.** The picture of a profile with little in it is coarse and grey. The plants are
  drawn with finer corners than the rest of that picture, or they would fall apart. Day 1's plant is
  still faint there: mostly its gold glow shows.
- **Size.** The plants stay below the soul's head.
- **The whole-globe view** is too far away to show plants.

The pictures are the `sample_full-garden-*` files in `modules/visualizer/renderer/screens/`.
`modules/visualizer/renderer/headless_check.cjs` makes them. It also checks that day 1's plant is in
the opening shot and clear of the soul, for 60 accounts, and prints the shares above.

## Choices you can change in the data

A plant keeps its place only while the numbers and kinds in `modules/visualizer/maps/garden.json`
are unchanged: changing the kinds, bed, rows or caps re-places plants in gardens already grown.

| Choice | Where | Now |
|---|---|---|
| Which meter the plants and the level follow | `meters` in `garden.json` | total |
| How many plants can be seen | `density` in `garden.json` | 84 daily, 12 of each special kind |
| How much a full garden grows | `grow_step` and `size_max` in `garden.json` | 0.08 for each day, up to 1.24 times |
| Where they stand | `bed` and `rows` in `garden.json` | rows 7.9 to 17.8 units behind the soul, both sides of it |
| Levels | `levels` in `garden.json` | placeholders |
| Maxim order | `counted_from` in `maxims.json` | from each person's first day |
