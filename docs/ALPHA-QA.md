# Alpha QA from GitHub (Codespaces)

The whole app runs in a GitHub Codespace, opened from the repository page: the exam runner API, the
live UI, the full GeoNames place search and the real Jyotish chart (the AstroFAIT / Swiss
Ephemeris driver, built during setup). Nothing needs to be installed on your computer.

Setup files: `.devcontainer/devcontainer.json`, `.devcontainer/post-create.sh` (packages,
GeoNames, Jyotish driver) and `.devcontainer/start.sh` (starts `server/run.sh` on port 8750).

The full guide to launching and using the live edition (every screen, your data, stopping and
restarting, troubleshooting) is [LIVE.md](LIVE.md). This page is the alpha test and how to report
what you find.

## 1. Sign-in

Two ways, both on the **Sign in** screen ([LIVE.md](LIVE.md) §1):

- **Continue as guest**: no name or password; a fresh private account for that browser.
- **Owner access**: the owner passphrase (the default one, or your own set through the
  `MC_OWNER_PASS_HASH` Codespaces secret).

The development login stays off in the codespace.

## 2. Open the codespace

1. On the repository page, click **Code** → **Codespaces**.
2. Click **Create codespace on `<branch>`** for the branch to test. To pick another branch or set
   the secret at creation time, use **⋯** → **New with options…** (it lists `MC_OWNER_PASS_HASH`
   as a recommended secret).
3. The first start takes a few minutes. The creation log shows three steps: Python packages, the
   GeoNames place database (about 172,000 places from download.geonames.org) and the Jyotish
   driver (built from the AstroFAIT source kept in `modules/astrofait`, then checked on a test
   chart).
4. When it is ready, a terminal runs `.devcontainer/start.sh`, which starts the server and prints
   `examrunner listening on …`. The **Ports** tab lists **MatrixConformity app** on port 8750; the
   browser tab usually opens by itself. Otherwise click the globe icon next to port 8750.

Reopening the codespace later starts the server again; if it is already running the terminal says
so. Your data stays in `server/data/` for as long as the codespace exists.

## 3. Take the whole test

1. **Sign in**: **Continue as guest**, or enter the passphrase under **Owner access passphrase**,
   then **Sign in with owner access**.
2. **Birth data**: date, time (and how sure you are of it, in minutes), and the birth place: type a
   few letters and pick it from the list. **Save** computes the Jyotish chart.
3. **Exams**: tick every exam (nine), then **Start**. Answer each question; **Skip** is there for
   any you do not want to answer. Some RAADS-R questions also ask about before the age of 16.
4. When all are answered, **Finish** scores the session. Where answers point different ways, a box
   asks how they fit together; answering is optional.
5. **Insights**, **Write-up** (also as Markdown or HTML), **Soul** (the scene, with the sky from
   your chart), **Profile & export**.
6. To retake, **Exams** again. Every take is kept; the write-up compares with the last one.

## 4. Logs

- The terminal running the server shows the start-up lines and errors.
- Structured logs, one JSON object per line at INFO level, are in `server/data/mc-log.jsonl`
  (`MC_LOG_FILE`; format: `docs/modules/logging.md`). For more detail, restart the server with
  `MC_LOG_LEVEL=DEBUG bash .devcontainer/start.sh`.
- The stored data can be read with plain SQL from the codespace terminal
  (examples: `docs/modules/profile.md` §3.6):

  ```sh
  cd server
  python -m examrunner query --current                  # latest value of every axis
  python -m examrunner query --runner --views           # answers and sessions
  ```

## 5. Report a finding

1. **Profile JSON**: **Profile & export** → **Export everything (JSON)** downloads
   `matrixconformity-export.json` to your computer. It holds the account, birth data, the profile
   with every score, insights, the write-up and the exam sessions.
2. **Logs**: in the codespace's file explorer, right-click `server/data/mc-log.jsonl` →
   **Download…**.
3. Open an issue with the **Alpha QA finding** template (**Issues** → **New issue**) and attach
   both files. If GitHub does not take a file type, zip it first, for example in the codespace
   terminal: `cd server/data && python -m zipfile -c qa-logs.zip mc-log.jsonl`.

A copy of both stores at any moment: `cd server && python -m examrunner backup` (written to
`server/data/backups/<time>/`).
