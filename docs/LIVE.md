# The live edition: launch it from GitHub and use it

The live edition is the whole app running for real: the exam runner API, the live UI
(`ui/prototype/live.html`), the full GeoNames place search (about 172,000 places) and the real
Jyotish chart (the AstroFAIT / Swiss Ephemeris driver in `modules/astrofait`). It runs in a GitHub
Codespace, a cloud machine opened from the repository page. Nothing is installed on your computer;
a browser is enough.

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Zabhahs/MatrixConformity?quickstart=1)

Contents: [1. Sign-in](#1-sign-in-guest-or-owner) ·
[2. Launch](#2-launch-the-codespace) · [3. Use the app](#3-use-the-app) ·
[4. Your data](#4-your-data) · [5. Stop, restart, resume](#5-stop-restart-resume) ·
[6. Troubleshooting](#6-troubleshooting) · [7. Reference](#7-reference)

---

## 1. Sign-in: guest or owner

The **Sign in** screen offers both:

- **Continue as guest**: no name, no password. Each guest gets a fresh, private account. The browser
  remembers it, so coming back in the same browser shows the same answers and results;
  **Sign out** (or clearing the browser's site data) leaves it, and the next guest sign-in starts a
  new one. For a lasting profile of your own, use owner access.
- **Owner access**: the owner passphrase. It works out of the box: its hash is kept in
  `server/owner_pass_hash.default` and loaded by `.devcontainer/start.sh` (and `server/run.sh`).
  The passphrase itself is not in the repository.

**Your own owner passphrase instead (optional).** A Codespaces secret named `MC_OWNER_PASS_HASH`
replaces the default:

1. Make the hash, in any terminal that has the repository (the codespace terminal works too):

   ```sh
   cd server
   python -m examrunner owner-hash
   ```

   Type a passphrase of 12 characters or more, twice. It prints one line starting with
   `pbkdf2_sha256$600000$`. Copy that whole line.
2. Add the secret: GitHub → your profile picture → **Settings** → **Codespaces** → **Secrets** →
   **New secret**. Name: `MC_OWNER_PASS_HASH`. Value: the line you copied. **Repository access**:
   choose this repository. **Add secret**.
3. If a codespace is already open, GitHub offers to reload it to pick up the secret: accept, or
   stop and restart the codespace (§5).

To change the default for everyone instead, put the new line in `server/owner_pass_hash.default`.

**Letting other people in.** The codespace's address is private at first: only you, signed in to
GitHub, can open it. To let anyone with the address use the app (as guests):
**Ports** tab → right-click port **8750** → **Port Visibility** → **Public**, then share the
address. The app runs only while your codespace is running (§5).

---

## 2. Launch the codespace

**One click:** the **Open in GitHub Codespaces** button above (it reopens your existing codespace
if you have one).

**From the repository page:**

1. Click the green **Code** button → **Codespaces** tab.
2. **Create codespace on main**. For another branch, a larger machine or to set the secret at
   creation, use **⋯** → **New with options…** (it lists `MC_OWNER_PASS_HASH` as a recommended
   secret).

**What happens:**

1. **First start: about 2-4 minutes.** The creation log runs `.devcontainer/post-create.sh` in three
   steps:
   - `1/3 Python packages` (`server/requirements.txt`)
   - `2/3 GeoNames place database` (downloads `cities1000` from download.geonames.org)
   - `3/3 Jyotish driver` (compiles it from `modules/astrofait`, then checks it on a test chart:
     `Jyotish driver ok`)
2. The editor opens with this guide. A terminal at the bottom runs `.devcontainer/start.sh`, which
   prints the sign-in line and then:

   ```
   examrunner listening on http://127.0.0.1:8750/
   ```
3. The app opens in a new browser tab by itself. If it does not: **Ports** tab (next to
   **Terminal**) → the row **MatrixConformity app**, port **8750** → the globe icon
   (**Open in Browser**). Its address looks like `https://<codespace-name>-8750.app.github.dev/`.

If the browser blocked the pop-up, allow pop-ups for `github.dev`, or use the **Ports** tab.

The codespace also opens in VS Code on your computer (**⋯** → **Open in VS Code**, with the
GitHub Codespaces extension); the app then opens at `http://localhost:8750/`.

---

## 3. Use the app

After sign-in the app opens on **Today** (§3.9).

The left rail has every screen: **Today**, **Begin** (Sign in, Birth data), **Measure** (Cards, or Exams on a server without hands of cards),
**See** (Insights, Write-up, Soul), **Keep** (Profile & export). The top bar shows the **Live**
chip, your account id, **Demo** (the static prototype with its sample soul; it does not touch your
data) and **Sign out**.

### 3.1 Sign in

Either **Continue as guest** (top bar shows **Guest**), or enter the passphrase under **Owner
access passphrase** → **Sign in with owner access**. You stay signed in in that browser until you
**Sign out** or the session ends (`MC_SESSION_DAYS`, 30 days; the app then says "Your sign-in has
ended" and returns here).

### 3.2 Birth data

The Jyotish engine computes your sidereal chart and dasha timeline from these.

1. **Birth date** and **Local clock time** (the time on the clock where you were born; the time
   zone and daylight saving at that date are worked out from the place). Tick **I don't know the
   time** if you do not know it.
2. **How exact is the time?** Documented, ± 5 min, ± 15 min, ± 30 min or ± 2 hours.
3. **How do you know the time?** Memory, family, birth certificate, hospital record, another
   record or not sure.
4. **Birth place**: type a few letters, then click the place in the list (each shows its time
   zone). "Chosen: …" confirms it.
5. **Save**. The **Stored** panel shows date, time, place, time zone, UTC, **Clock check** and
   **Chart: computed**.

**Skip for now** goes on to the cards, or to the exams; birth data can be added or changed any time.

**Time from a record** shows once a place is stored. The Jyotish card has the same button. It
opens a screen with your record now. Type the time as it is written on the birth certificate,
hospital record or other record, say which it is, add a note if you like (such as the issuing
office), and press **Work it out again**. Nothing is uploaded. If the clocks showed that time
twice, it asks which. **What changed** then lists, for Jyotish and for the Babylonian reading,
each fact before and after, and by how many days a period date moved. **Versions** below lists
every time you have saved, with its source. The screen is drawn by
`ui/prototype/js/live/birth.js`.

### 3.3 Exams

A server that has hands of cards shows **Cards**: a person answers seven questions at a time
(`docs/ui/frutiger-aero.md` 4.5.2). The exams below are then for testing. They show with owner access or
the development login; with any other sign-in, open `live.html?runner=1#/exams`.

A server without hands of cards shows **Exams** to everyone, and no **Cards**.

Tick one or more exams, then **Start**. Questions that several exams share are asked once.

| Exam | Questions |
| --- | --- |
| Anima / Animus: routing form, polarity (TMF) and stage blocks | 44 |
| Borderline and PAS draft blocks | 73 |
| PAS: weighted Wechsler subtest scores (entry form) | 11 |
| PAS Indirect Assessment Inventory (PASQ), Primitive level | 70 |
| PAS Indirect Assessment Inventory (PASQ), Basic level | 75 |
| Questionnaire of Cognitive and Affective Empathy (QCAE) | 31 |
| Ritvo Autism Asperger Diagnostic Scale-Revised (RAADS-R) | 92 |
| Revised Sociosexual Orientation Inventory (SOI-R) | 9 |
| Jungian type modes (eight-mode set) | 24 |

**Resume the open session** appears when a session was left part-way; it picks up where you were.

### 3.4 Exam runner

One question at a time. The top line names the exam and block and how many are left.

- **Choice questions**: click an answer, or press its number key (**1-9**). It moves on by itself.
- **Number, date, time or text questions**: type the answer, then **Next** (or **Enter**, except
  in text boxes).
- **I don't know**: shown where the question allows it.
- **Before the age of 16**: some RAADS-R questions add a second row; pick it, then the answer.
- **Skip**: leaves that question unanswered.

When all are answered: **Finish** scores the session into your profile. If some answers point
different ways, the next page lists them with a box for each: say in a few words how they fit
together and **Save** (optional; both answers are kept as given). From there: **See insights**,
**Read the write-up**, **See the soul**, or **Take more exams**.

To retake, go to **Exams** again. Every take is kept; the write-up compares with the last one.

### 3.5 Insights

Things you can act on, drawn from your profile (birth data and every finished exam).

### 3.6 Write-up

The full written reading. **Markdown** downloads `writeup.md`; **HTML** downloads `writeup.html`.

### 3.7 Soul

Your profile as a living image, with the sky from your chart. **Pause** stops and restarts the
animation.

### 3.8 Profile & export

Which parts of your profile hold something, and since when. **Export everything (JSON)** downloads
`matrixconformity-export.json`: the account, birth data, the profile with every score, insights,
the write-up and the exam sessions.

### 3.9 Today and the daily sky

**Today** is the first screen after sign-in. The day is your own local date; the browser sends its
time zone. From top to bottom:

- **The soul**: a still picture, with its stage in words. "It took shape since yesterday" shows
  when the stage moved. **See the soul** opens the living view.
- **Today in the Babylonian sky** and **Your Jyotish today**: one line each. Tap a card to open
  it. The Jyotish card needs your birth time and place; until then it says **Add your birth time
  and place** and opens Birth data.
- At most one suggestion for what to do next.

An open card lists the facts of the day under headings. The Jyotish card also shows the insights
about the running periods. **Back to Today** returns. The screens are drawn by
`ui/prototype/js/live/today.js` and `ui/prototype/js/live/sky.js`; a new screen file builds on
`ui/prototype/js/live/shell.js`.

---

## 4. Your data

- Everything is stored in the codespace, in `server/data/` (the account and exam sessions, the
  profile store, the GeoNames database, the logs). It is not committed to the repository.
- It stays for as long as the codespace exists, across stops and restarts. Deleting the codespace
  deletes it: export first (§3.8) or make a backup:

  ```sh
  cd server && python -m examrunner backup        # -> server/data/backups/<time>/
  ```

  then right-click the backup folder in the file explorer → **Download…**.
- Read the stored data with plain SQL from the codespace terminal (more examples:
  `docs/modules/profile.md` §3.6):

  ```sh
  cd server
  python -m examrunner query --current             # latest value of every axis
  python -m examrunner query --runner --views      # answers and sessions
  ```
- Logs: the server terminal shows start-up lines and errors; structured logs (one JSON object per
  line) are in `server/data/mc-log.jsonl` (format: `docs/modules/logging.md`).

---

## 5. Stop, restart, resume

| To | Do |
| --- | --- |
| Restart the server | In its terminal, `Ctrl+C`, then `bash .devcontainer/start.sh` |
| Start it after closing its terminal | **Terminal** → **New Terminal**, then `bash .devcontainer/start.sh` (it says so if the app is already running) |
| More detail in the logs | `MC_LOG_LEVEL=DEBUG bash .devcontainer/start.sh` (after `Ctrl+C`) |
| Rerun the setup | `bash .devcontainer/post-create.sh` (safe to rerun; skips what is already built) |
| Stop the codespace | github.com/codespaces → **⋯** next to it → **Stop codespace**. An idle codespace also stops by itself (after 30 minutes by default). |
| Come back later | The **Open in GitHub Codespaces** button, or github.com/codespaces → its name. The server starts again by itself. |
| Start over with no data | Delete the codespace (github.com/codespaces → **⋯** → **Delete**) and create a new one |

Codespaces usage counts against your GitHub account's monthly Codespaces allowance; a stopped
codespace uses only storage.

---

## 6. Troubleshooting

| What you see | What to do |
| --- | --- |
| The browser tab did not open | **Ports** tab → port **8750** → globe icon. If port 8750 is not listed, the server is not running: see the next row. |
| Port 8750 is missing, or the page does not load | Look at the terminal running `start.sh` for an error. Restart it: `bash .devcontainer/start.sh`. |
| "Setup has not finished" in the terminal | `start.sh` runs the setup itself, then starts the app; wait for `examrunner listening on …`. |
| The creation log failed at step 2 (GeoNames) | A download hiccup: `bash .devcontainer/post-create.sh`, then `bash .devcontainer/start.sh`. |
| The owner passphrase is not accepted | If you set an `MC_OWNER_PASS_HASH` secret, it replaces the default: use the passphrase you made it from, or remove the secret and restart the codespace. After 5 wrong tries, wait 15 minutes. |
| "Continue as guest" is missing | The server was started without `MC_GUEST_LOGIN=1`: restart it with `bash .devcontainer/start.sh`. |
| A guest's answers are gone | The guest signed out, or used another browser or a private window: each makes a new guest account. |
| No places appear under Birth place | Type at least a few letters and wait a moment. If none ever appear, check that `server/data/geonames.sqlite` exists; if not, rerun the setup. |
| "Chart" is not computed after Save | Check `modules/jyotish/build/drv` exists; if not, `bash .devcontainer/post-create.sh` rebuilds it. |
| "Your sign-in has ended" | Sign in again; nothing is lost. |
| Someone else cannot open the app | The port is still private: **Ports** tab → right-click port 8750 → **Port Visibility** → **Public** (§1). |

---

## 7. Reference

- Setup files: `.devcontainer/devcontainer.json` (Python 3.12 image, port 8750, the optional
  `MC_OWNER_PASS_HASH` secret), `.devcontainer/post-create.sh` (packages, GeoNames, Jyotish driver)
  and `.devcontainer/start.sh` (starts `server/run.sh` with the real driver, the full place
  database, guest and owner sign-in, the development login off and INFO logs).
- Sign-in on the server side: `docs/modules/server.md` §3.1 (owner), §3.2 (guest).
- Settings: any `MC_*` variable set before `start.sh` wins (`docs/modules/server.md`,
  `docs/modules/logging.md`).
- Running it on your own computer instead: `./server/run.sh`, then open http://127.0.0.1:8750/
  (`--offline` uses a ~100-place fixture instead of downloading GeoNames).
- Testing the alpha and reporting findings: `docs/ALPHA-QA.md`.
- Putting the proof of concept on the web (Vercel for the page, a container host for the server, Supabase
  for the database), step by step: `docs/DEPLOY.md`.
