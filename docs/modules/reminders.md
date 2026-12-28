# Install and reminders

## The installed app

`ui/prototype/manifest.webmanifest`, `sw.js`, `icons/` and `js/live/install.js`.

- **Kept for use without a network:** `live.html` and the stylesheets and scripts it names, the fonts, the icons, the
  soul renderer and its shaders. They come from the network first and from the cache when there is none, so a new
  deploy shows at the next load. `VERSION` in `sw.js`, changed, drops the old cache when the new worker takes over.
- **API answers:** not kept, except the day's screens (`/api/me/homunculus/today`, and `/api/me/today` and
  `/api/me/sky/babylonian|jyotish` once built), kept for the current day, per sign-in, and dropped on sign-out.
- **Writing without a network:** the page keeps answers and journal entries itself and sends them when the connection
  returns.
- **Sharing into the journal:** on a phone that offers the installed app in its share menu, the worker takes the
  shared text and hands it to the page in the address fragment, which is not sent to any server. The text is kept
  for the person signed in until they save the page or empty the box. With nobody signed in it is not kept, and the
  page asks them to sign in and share it again.

## Reminders

The person turns the reminder on, at a time of day, on the Profile screen or from `window.MCInstall.askReminder()`.
The Homunculus's invitation also opens that question. "No, thanks" there ends his asking.
`python -m examrunner remind` sends what is due; run it every few minutes, at most 75 minutes apart.
`--dry-run` prints who is due and writes nothing.

An account is due when its reminder is on, it has a device to send to, its local time is within 75 minutes after the
reminder time, nothing was sent for that day, today's visit is not done, and the cadence gives that day:

| Days since the last visit | Sent |
|---|---|
| 0 to 2 | daily |
| 3 to 7 | every other day (days 4 and 6) |
| 8 to 30 | weekly (14, 21, 28) |
| 31 to 90 | monthly (60, 90) |
| over 90 | nothing until the person returns |

The numbers are from `docs/audit/loop-council/retention-designer.md` 4.2 (decision L13). The paper also ties the
weekly and monthly reminders to a sky or personal event; there is no event data yet, so they go by the calendar.

"Today's visit is done" is read from `daily_plan` (a `completed_at` or `done_at` on today's row) once that table
exists. Push times are in the account's time zone, UTC until one is stored. A time that the clocks skip on a day
is sent at the next minute there is. The calendar file names no zone: its time is the calendar's own local time. The
text is in `server/examrunner/reminder.json`.

## The sender

`push.py` has one interface, `send(subscription, message)`, and one implementation, `RecordingSender`, which keeps
what it would have sent and sends nothing. A Web Push sender is still to be turned on: it needs message encryption
and a signed VAPID header, which the standard library does not provide, and a VAPID key pair from the owner. It is
chosen in `push.sender`. It should delete a subscription the push service reports as gone.
