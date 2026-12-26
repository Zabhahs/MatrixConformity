# Putting the proof of concept on the web: Vercel, a container host and Supabase

This guide takes the owner from their existing Vercel team and Supabase organisation to the app running on
the web, at an address such as `https://<project>.vercel.app/`. The owner does every step; nothing here
has been deployed by anyone else.

Written 2026-12-13. Prices and limits below were read that day from the sources named beside them; they
change, so check them on the page before you pay for anything.

Contents: [How the pieces fit](#how-the-pieces-fit) · [Before you start](#before-you-start) ·
[The steps](#the-steps) · [Settings table](#every-setting-and-where-it-is-set) ·
[Choices that are yours](#choices-that-are-yours) · [Container hosts compared](#container-hosts-compared) ·
[What was checked and what was not](#what-was-checked-and-what-was-not) · [Trying it locally](#trying-the-layout-on-your-own-computer)

---

## How the pieces fit

Three services, each doing one job:

| Piece | What runs there | Why there |
|---|---|---|
| **Vercel** | The page you open (the live edition, `ui/prototype/live.html`) and the soul renderer: plain files. | Vercel serves files fast from many places. |
| **A container host** (Google Cloud Run is the recommendation) | The app's server: the exams, the scoring, the chart engines (programs compiled from C++), the insights and the write-up. It is the same server that runs in the Codespace today, packed as a container image by `server/Dockerfile`. | The chart engines are native programs and the server is one long-running process; Vercel's functions are not made for that (see [What was checked](#what-was-checked-and-what-was-not)). |
| **Supabase** | The database (PostgreSQL) that keeps accounts, answers and profiles. Only the database: the app keeps its own sign-in (guest and the owner passphrase). | A managed database survives restarts of the container. |

**One address for everything.** The browser only ever talks to the Vercel address. When the page asks for
something under `/api/`, Vercel passes the request on to the container and hands the answer back. This
is a *rewrite*: a rule in `vercel.json` that forwards a path to another address without the browser
seeing it. The container's address is a setting in the Vercel project (`MC_API_ORIGIN`), so moving the
container to another host needs no change to the code.

Because the page and the API share one address, no cross-site settings (CORS) are needed, and sign-in
keeps working: the app's sign-in is a token the page keeps and sends with each request, not a cookie.

```
browser ── https://<project>.vercel.app/ui/prototype/live.html ──> Vercel (files)
        └─ https://<project>.vercel.app/api/...  ──> Vercel ──> container (MC_API_ORIGIN) ──> Supabase
```

## Before you start

- Your Vercel team and your Supabase organisation (you have both).
- An account with the container host. For Google Cloud Run: a Google Cloud project. Whether Google asks
  for a card or a billing account was not checked (see [What was checked](#what-was-checked-and-what-was-not)).
- The repository on GitHub, which Vercel and the container host build from.
- A terminal with the repository, for step 1 and the optional step 4. The Codespace terminal works.

## The steps

Each step says what it does, what it costs, what you will see, and how to undo it.

### 1. Make a passphrase for the hosted app

**What it does.** Owner access works with a passphrase. The server keeps only a *hash* of it (a
scrambled form from which the passphrase cannot be read back). A new one for the hosted app keeps it
apart from the default one whose hash is in the repository.

In a terminal with the repository:

```sh
cd server
python -m examrunner owner-hash
```

Type a passphrase of 12 characters or more, twice. Keep the passphrase somewhere safe (a password
manager).

**Costs.** Nothing.
**You will see.** One line starting with `pbkdf2_sha256$`. That line is the value for
`MC_OWNER_PASS_HASH` in step 5.
**Undo.** Run it again for a new passphrase and put the new line in place of the old one.

### 2. Create the Supabase project

**What it does.** Makes the database.

In the Supabase dashboard, inside your organisation, choose **New project**:

- **Name**: anything, for example `matrixconformity`.
- **Database password**: let Supabase generate one, and keep it in your password manager. It goes into
  the connection string in step 3.
- **Region**: the same part of the world as the container (see [Region](#choices-that-are-yours)). For
  example AWS `us-east-1` with Cloud Run `us-east4`.

Then turn the **Data API** off: open the project's **Data API** integration page and switch
**Enable Data API** off. The Data API is Supabase's automatic web interface to your tables. This app never
uses it: it reaches the database only through its own server. Supabase's documentation says new tables in
the `public` schema are granted to its anonymous role by default, so "a new table is reachable through the
Data API the moment it lands"; with the Data API off, "none of the auto-generated REST endpoints respond"
(supabase.com/docs/guides/api/securing-your-api).

**Costs.** On the Free plan, nothing: two free projects across the organisations where you are Owner or
Administrator (paused projects do not count), a 500 MB database per project and 5 GB of data transfer
(supabase.com/docs/guides/platform/billing-on-supabase). A free project with little activity for 7 days
is *paused* (stopped until you restore it from the dashboard; it can be restored for 90 days, and Supabase
emails a warning first) (supabase.com/docs/guides/platform/free-project-pausing). On Pro: $25 a month
plus compute; paid plans include $10 of compute credit a month, which covers one Micro project (about
$10 a month); paid projects are never paused (supabase.com/docs/guides/platform/manage-your-usage/compute).
Which plan your organisation is on was not checked.
**You will see.** The project's dashboard after a minute or two.
**Undo.** Project settings, **Delete project**. This is permanent and cannot be undone
(supabase.com/docs/guides/platform/delete-project).

### 3. Copy the connection string

**What it does.** Gets the address the server uses to reach the database.

On the project's dashboard, press **Connect** and choose **Session pooler**. It looks like this:

```
postgresql://postgres.<project-ref>:[YOUR-PASSWORD]@aws-<...>.pooler.supabase.com:5432/postgres
```

(Copy the whole string from the dashboard: the exact host name is Supabase's to choose.)

Put your database password in place of `[YOUR-PASSWORD]`. If the password has characters such as `@`,
`:`, `/`, `?` or `#`, write them in their `%` form (`@` is `%40`), or generate a password without them.
Then add these settings at the end:

```
?sslmode=require&keepalives=1&keepalives_idle=30
```

- `sslmode=require` makes the connection encrypted always. Without it the client may fall back to an
  unencrypted connection, and Supabase does not enforce encryption by default
  (supabase.com/docs/guides/platform/ssl-enforcement).
- `keepalives` keeps an idle connection from being dropped silently on the way.

Why the *session pooler*: it is reachable over IPv4 on every plan and is meant for a long-running
server; the *direct connection* (`db.<project-ref>.supabase.co`) needs IPv6 or a paid IPv4 add-on
(supabase.com/docs/guides/database/connecting-to-postgres). The *transaction pooler* (port 6543) also
works with this server now (it never prepares statements on the database, which that mode does not
support), but the session pooler is the one meant for this kind of server.

**Costs.** Nothing.
**You will see.** A long line. Treat it like a password: anyone who has it can read and change the data.
It goes only into the container host's settings (step 5), never into the repository.
**Undo.** Reset the database password in the project's database settings; the old string stops working.

### 4. Optional: move what is in the Codespace

**What it does.** Copies accounts, answers and profiles from the Codespace's stores into Supabase. Skip it
to start empty. Do it before anyone signs in to the hosted app: the import only loads into empty stores.

In the Codespace terminal:

```sh
cd server
MC_DATA_DIR=data python -m examrunner export-bundle -o /tmp/mc-bundle
pip install -r requirements-pg.txt
read -rs MC_URL   # paste the connection string from step 3, then press Enter (it is not shown)
MC_DB="$MC_URL" MC_PROFILE_DB="$MC_URL" python -m examrunner import-bundle /tmp/mc-bundle
```

The `MC_DATA_DIR=data` part matters: the Codespace's stores are in `server/data`, and a terminal you opened
yourself does not have that setting (only the script that starts the app does). Without it the export looks
in the current folder, creates two empty stores there, and exports nothing of yours.

**Costs.** Nothing beyond the database's own allowance.
**The readings table.** The import also makes the readings table again from the answers it loaded (it is left out of the
bundle; `docs/modules/profile.md` §3.10) and runs `ANALYZE`, so it takes longer than the copy alone (23 to 29 s for 313
people on a local PostgreSQL, measured). Drop it with `python3 -m uprofile --db "$MC_URL" drop-readings` (run from `modules/profile`).
**You will see.** `runner: <n> rows` and `profile: <n> rows` from the export, and the same again from the
import. If the export says `runner: 0 rows`, it found no accounts: it was not reading `server/data`, so do not
import it. (Checked here against a scratch data folder: `runner: 0 rows` without `MC_DATA_DIR`, `runner: 3 rows` with it.)
**Undo.** Delete and re-create the Supabase project (step 2), or leave it: the Codespace keeps its copy.

### 5. Create the container service

**What it does.** Runs the app's server from `server/Dockerfile`.

For Google Cloud Run (the recommendation; the console's own names for these fields were not checked
from here and may differ):

1. In the Cloud Run console, create a service that builds from your GitHub repository with a Dockerfile.
   - Dockerfile: `server/Dockerfile`; build context: the repository root.
   - The build compiles the chart engines and downloads the GeoNames place list (about 165,000 places)
     into the image, so a build takes some minutes.
2. Region: the one chosen in step 2.
3. Allow unauthenticated requests (the page is public; the app does its own sign-in).
4. Resources: 1 CPU, 512 MiB memory. **Minimum instances 1, maximum instances 1.** The server keeps two
   things in its own memory (which sessions are being finished, and the owner sign-in attempt counter),
   so exactly one copy must run. Minimum 1 keeps it warm; minimum 0 lets it sleep (see
   [Container host](#choices-that-are-yours)).
5. Port: leave the host's default. The host tells the server its port in `PORT`, and the server listens
   there.
6. Environment variables (secret ones marked; use the host's secret storage for those if it offers it):

   | Name | Value |
   |---|---|
   | `MC_DB` | the connection string from step 3 (secret) |
   | `MC_PROFILE_DB` | the same connection string (secret). Both stores live in the one database |
   | `MC_OWNER_PASS_HASH` | the line from step 1 |
   | `MC_TRUST_PROXY` | `1` |
   | `MC_GUEST_LOGIN` | `1` if others should try it from a link; leave unset for owner access only |

   `MC_PUBLIC_URL` comes in step 10, once the Vercel address is known.

**Costs.** Cloud Run, from cloud.google.com/run/pricing (read 2026-12-13): with request-based billing,
1 CPU, 512 MiB and minimum 1 instance, about **$9.86 a month** for the idle time (730 hours at
$0.0000025 per CPU-second plus 0.5 GiB at $0.0000025 per GiB-second); active time costs $0.000024 per
CPU-second after the monthly free tier (180,000 CPU-seconds, 360,000 GiB-seconds, 2 million requests).
With minimum 0 instances, probably $0 at proof-of-concept traffic (an estimate, not a measured figure).
Always-on instance-based billing would be about $44.71 a month. The cost of the image builds (Cloud
Build) and of storing the image was not priced here.
**You will see.** A service with an address such as `https://<service>-<id>.<region>.run.app`.
**Undo.** Delete the service. Deleting stops all its charges; the database is untouched.

### 6. Check the server

**What it does.** Confirms the server started and reaches the database.

Open `https://<service address>/healthz` in a browser.

**Costs.** Nothing.
**You will see.** `{"ok": true, "db": "ok", "profile_db": "ok"}`.

If the service never starts, or Cloud Run refuses the new revision because the container did not listen on
its port, the usual cause is the database connection string: the server connects to the database before it
starts listening, and stops with the error if it cannot (a wrong password, a wrong host, a paused project).
Read the service's logs for the `OperationalError` line, and check the string in step 5 against step 3.
(Checked here: a wrong address makes the process exit within seconds with `psycopg.OperationalError:
connection failed`.) `/healthz` answers 503 with an error name only when the database goes away *after* the
server has started.
**Undo.** Nothing to undo.

### 7. Import the repository into Vercel

**What it does.** Makes the Vercel project that serves the page.

In your Vercel team: **Add New**, **Project**, choose the repository.

- Framework preset: **Other**. Root directory: the repository root.
- Leave the build and output settings alone: `vercel.json` in the repository sets them
  (`bash tools/build_site.sh _site`, which copies the page, the renderer and its shaders into `_site`;
  nothing else of the repository is published).

**Costs.** Your team's plan; its price was not checked here.
**You will see.** A first deployment at `https://<project>.vercel.app/`. The page opens, but anything that
needs the server fails until step 8.
**Undo.** Project settings, **Delete project**.

### 8. Tell Vercel where the server is

**What it does.** Sets the container's address for the `/api/` rewrite.

In the Vercel project: **Settings**, **Environment Variables**, add:

| Name | Value | Environments |
|---|---|---|
| `MC_API_ORIGIN` | the service address from step 5, without a `/` at the end, for example `https://<service>-<id>.<region>.run.app` | Production and Preview |

Then redeploy (Deployments, the latest one, **Redeploy**) so the setting takes effect.

**Costs.** Nothing.
**You will see.** `https://<project>.vercel.app/api/health` answers `{"ok": true}`. This is the first
check that Vercel forwards requests to the server; it was not possible to try it before a real
deployment (see [What was checked](#what-was-checked-and-what-was-not)).
**Undo.** Delete the variable and redeploy; `/api/` stops reaching the server.

### 9. First use

Open `https://<project>.vercel.app/`. It opens the live edition. Sign in with owner access (the
passphrase from step 1) or **Continue as guest** if you turned guest sign-in on. Enter birth data, take
an exam, look at the insights, the write-up, the soul and the export: the same as in the Codespace.

**Costs.** Normal use on the plans above.
**Undo.** Nothing to undo.

### 10. Set the public address on the server

**What it does.** Tells the server its public address, the Vercel one. The server uses it to build the
addresses Google and Apple send people back to after signing in, and the page it returns them to.

On the container service, add `MC_PUBLIC_URL` = `https://<project>.vercel.app` (no `/` at the end) and
deploy the new revision.

**Costs.** Nothing.
**You will see.** No visible change for guest and owner sign-in, which do not use it.
**Undo.** Remove the variable.

### 11. Optional: your own domain

In the Vercel project: **Settings**, **Domains**, add the domain and follow Vercel's DNS instructions.
Then change `MC_PUBLIC_URL` on the container to the new address (step 10). Once Google and Apple sign-in
are set up, their consoles need the new callback addresses too
(`https://<domain>/api/auth/google/callback` and `/api/auth/apple/callback`).

**Costs.** The domain's own price; Vercel's domain prices were not checked.
**Undo.** Remove the domain in Vercel and put `MC_PUBLIC_URL` back.

### 12. Keeping it running

- **Updates.** A push to the repository's main branch makes Vercel publish the page again. The container
  is rebuilt when the host is set to build on each push (Cloud Run's repository builds can be); otherwise
  deploy a new revision by hand.
- **Logs.** The server writes one JSON line per request to its standard error output; the container host
  shows them.
- **A paused database.** On Supabase's Free plan a project with little activity for 7 days is paused
  (Supabase says a few requests to the database each day over the week is typically enough to stop it). The
  running app then answers errors and `/healthz` answers 503; a restart while it is paused does not start
  (step 6). Restore the project from the Supabase dashboard. Cloud Run does not run the image's
  `HEALTHCHECK`, so nothing queries the database by itself: use of the app a few times a day, or a daily
  visit to `/healthz` from any outside monitor, counts as activity. Whether Supabase counts a `/healthz`
  query was not checked. Pro never pauses.
- **The data folder is memory on Cloud Run.** The image keeps its data folder (`/data`) on the instance's own
  disk, and on Cloud Run that disk is held in the instance's memory. The server saves one chart-sphere file
  per birth there (a few hundred KiB each) and never deletes them, so many births on one running instance
  add up against the 512 MiB. They are lost when the instance restarts, which is harmless (they are made
  again). If many guests are expected, raise the memory (step 5) or restart now and then; bounding the
  cache is a code change that has not been made. The 50 MiB figure below is one browser, not many guests.
- **The database dropped the connection.** The server reconnects by itself on the next request (tested
  here: see below). A request that was in the middle of writing when the connection dropped fails once
  and can be repeated.
- **Previews.** Vercel's preview deployments (one per branch) use the same `MC_API_ORIGIN`, so they talk to
  the same server and database as production.
- **The container's own address** stays reachable directly, not only through Vercel. That is fine for the
  proof of concept (see [Choices](#choices-that-are-yours)).

## Every setting and where it is set

| Setting | Set where | Value | Notes |
|---|---|---|---|
| `MC_API_ORIGIN` | Vercel project, Environment Variables | the container's address | used by the `/api/` rewrite in `vercel.json` |
| `MC_DB` | container host (secret) | Supabase session pooler string with `sslmode=require` | the runner's store: accounts, sign-in sessions, birth data, exam sessions and answers |
| `MC_PROFILE_DB` | container host (secret) | the same string | the profile store |
| `MC_OWNER_PASS_HASH` | container host | the `owner-hash` line (step 1) | without it (and with the development login off), the server makes a one-time passphrase at start, prints it once in its log and keeps the hash in its data folder; on a host without a lasting disk that folder is lost at each restart, so there is a new passphrase each time |
| `MC_PUBLIC_URL` | container host | `https://<project>.vercel.app` or your domain | step 10 |
| `MC_TRUST_PROXY` | container host | `1` | the owner sign-in attempt counter counts per visitor address, read from the first entry of `X-Forwarded-For`. Anyone who calls the container's own address directly can set that entry, so the per-address count then protects nothing; the overall cap still holds |
| `MC_GUEST_LOGIN` | container host | `1` or unset | your choice; off by default |
| `PORT` | the container host sets it | (automatic) | the server listens on `MC_PORT`, else `PORT`, else 8750 |
| `MC_HOST`, `MC_DATA_DIR`, `MC_GEONAMES_DB`, `MC_GEONAMES_BUILD`, `MC_LOG_LEVEL`, `MC_ASTROLOG`, `MC_ASTROLOG_EPHE`, `MC_JYOTISH_DRV`, `MC_JYOTISH_EPHE`, `MC_BABYLONIAN_DRV`, `MC_BABYLONIAN_EPHE` | the image sets them (`server/Dockerfile`) | leave them | listen on all addresses, the place list and the three chart engines built into the image |
| `MC_SERVE_UI` | leave unset (on) | | the container also serves the page at its own address; harmless |
| `MC_CORS_ORIGINS` | not set | | not needed: one address for page and API |
| `MC_DEV_LOGIN` | not set (off) | | the development login stays off in public |
| `GOOGLE_*`, `APPLE_*` | container host, later | | when Google and Apple sign-in are set up (`docs/modules/server.md` §2) |

## Choices that are yours

Each with the recommendation first, and what holds until you decide.

| Choice | Recommendation | Meanwhile |
|---|---|---|
| **Container host** | Google Cloud Run, request-based billing, 1 CPU, 512 MiB, minimum 1 and maximum 1 instance: about $9.86 a month, warm. It is the only host priced here from its own page. Minimum 0 costs about $0 if a slow first request after a quiet spell is acceptable (that start-up time was not measured). Fly.io, Render and Railway stay candidates once their prices are read. | Nothing is hosted; the Codespace remains the live edition. |
| **Region** | One region for the container and the database, the one nearest you, for example Cloud Run `us-east4` with Supabase AWS `us-east-1`. This matters more than usual here: the server keeps one connection to the database for each store, so the distance to the database is paid for every statement of a request (measured below). The page itself is served from Vercel's network everywhere. | Nothing holds. |
| **Your own domain** | Start on `<project>.vercel.app`; add a domain later (step 11). | The vercel.app address. |
| **Guest sign-in in public** | On (`MC_GUEST_LOGIN=1`) if others should see the proof of concept from a link; off if only you will use it. With it on, each call to the guest sign-in creates a new account and profile, and nothing limits how many calls: a script could fill the 500 MB free database. Turn it off again when the link is no longer shared. | Off: the server's default; the image does not set it. |
| **Owner passphrase** | A new one for the hosted app (step 1). | Whatever the host has. With none set, the server makes a one-time passphrase at each start and prints it once in its log. |
| **Supabase Data API** | Off (step 2). Required in practice, not a nicety: the server creates all its tables (accounts, sign-in records, birth data, answers, profiles) in the `public` schema without row-level security, so with the Data API on they are readable and writable through the project's public (publishable) key. With it off, Supabase's security advisor will warn that the tables lack row-level security; that warning is expected. After step 2, you can check it: the project's `https://<ref>.supabase.co/rest/v1/` address should refuse requests. | Whatever the project was created with, which may be on. |
| **Supabase plan** | Free for the proof of concept, accepting a pause after 7 quiet days (restorable from the dashboard). Pro is $25 a month plus compute, with Micro covered by the $10 credit, and never pauses. | Your organisation's current plan (not checked). |
| **Preview deployments** | Let them share the production server and database. | That is what happens. |
| **Everything on Vercel later** (its container runtime) | Not for this step. Try it in a preview once the two in-memory parts (the finish guard and the attempt counter) live in the database. | The external container host. |
| **Direct access to the container's address** | Leave it open for the proof of concept. A secret header that Vercel adds and the server checks is possible later, and is the stronger answer once the link goes beyond you: it would make the owner sign-in attempt counter's address trustworthy and keep strangers from calling the container directly. Not built. | Open. |
| **One address, or a separate API address** | One address through the Vercel rewrite (built). A separate `api.<domain>` with `MC_CORS_ORIGINS` and a `window.MC_API_BASE` setting stays possible; the server already answers the browser's cross-site checks. | One address. |

## Container hosts compared

Read 2026-12-13 in the planning step. Only Cloud Run's page could be opened from that session; the
others' pages were refused by the session's network settings, so they have no price here.

| Host | Fits this server | Monthly cost | Source | Not known |
|---|---|---|---|---|
| Google Cloud Run, request-based, 1 CPU, 512 MiB, min 1 / max 1 (recommended) | Yes: runs the image as one always-warm copy. The outgoing IP version was not checked; it does not matter with the session pooler (IPv4). | About $9.86 for idle time; active time $0.000024 per CPU-second after the free tier (180,000 CPU-seconds, 360,000 GiB-seconds, 2 million requests) | cloud.google.com/run/pricing (opened) | Whether a card or billing account is needed; fractional CPU; max instances must be set to 1 |
| Google Cloud Run, request-based, min 0 / max 1 | Yes, but it sleeps when idle, so the first request after a quiet spell waits for a start | Probably $0 at proof-of-concept traffic (estimate) | cloud.google.com/run/pricing (opened) | The start-up time (server start, database connection, schema check) was not measured |
| Google Cloud Run, instance-based billing, 1 CPU, 512 MiB, always on | Yes | About $44.71 | cloud.google.com/run/pricing (opened) | Card requirement |
| Fly.io | Not checked. Supabase's docs name Fly.io machines as an example of long-running servers suited to the direct connection | No figure (fly.io/docs/about/pricing could not be opened) | none opened | Sleeping, card requirement |
| Render | Not checked. Supabase lists Render as IPv4-only, so it would use the session pooler | No figure (render.com/pricing could not be opened) | supabase.com/docs/guides/platform/ipv4-address (the IPv4 note only) | Sleeping, card requirement |
| Railway | Not checked | No figure (railway.com/pricing could not be opened) | none opened | Sleeping, card requirement |
| Vercel's container runtime (everything on Vercel) | Not for this step: the server's finish guard and attempt counter are in its own memory, and nothing found says such a function can be held to one copy. A later option | No figure; a search summary says only that it uses Vercel's Active CPU pricing | search summary of vercel.com/docs/functions/runtimes/container | In beta; the one-copy limit and the image-size limit were not found |

## What was checked and what was not

Checked here, on 2026-12-13, with the commands named (none of it on Vercel, Supabase or Google):

- **The stores on a real PostgreSQL server.** PostgreSQL 16.15 was started locally (`tools/local_pg.sh`).
  The PostgreSQL tests that had always been skipped pass: the whole HTTP flow with both stores on
  PostgreSQL (`EndToEndPostgres.test_flow`) and the profile store's PostgreSQL tests. Then the whole server
  suite and the whole profile suite were run with every test's stores on PostgreSQL
  (`UPROFILE_TEST_PG_ALL=1`): server suite 214 tests, OK (3 skipped: the SQLite backup test and 2 that
  need a locally built Astrolog); profile suite 96 tests, OK (3 skipped, about the SQLite file itself).
  On SQLite: 214 OK (13 skipped: 11 that need PostgreSQL, the same 2) and 96 OK (2 skipped, PostgreSQL only).
  (Rerun on 2026-12-20 after the storage changes of the development branch; the counts above were 204 and 93.)
- **Encrypted connections.** The local server was given a certificate, with a database user that may
  connect only encrypted. The app ran on a URL with `sslmode=require`; the database reported both stores'
  connections encrypted (`tests.test_pg_hosting`).
- **Dropped connections.** With the app running on PostgreSQL, its connection was ended from the database
  side (as a pooler or a restart does). Before this step, every request then failed (`/healthz` answered
  503 `AdminShutdown`) until a restart. Now the server reconnects and the next request succeeds; a
  connection lost in the middle of a write is not repeated silently.
- **Pooler forms.** The session pooler, transaction pooler and direct connection string forms are read
  by the driver's own parser with their `sslmode`; the server no longer prepares statements on the
  database, so the transaction pooler can be used. No Supabase pooler was connected to.
- **The Vercel layout, locally.** `tools/vercel_standin.py` builds the site with the same script Vercel
  runs, applies `vercel.json`'s routes in order and forwards `/api/` to the server. A headless browser
  (Chromium) went through it: the address opens the live edition; Continue as guest; birth data with a
  place from the list; one SOI-R exam (9 questions) to Finish; insights; the write-up and its Markdown
  download; the soul (WebGL, the renderer module and all six shaders loaded from the site's address);
  Profile & export and the JSON download. No score appeared on any screen, every `/api/` request went to
  the site's own address, no page error. Once with the stores on SQLite, once on PostgreSQL
  (`tests.test_vercel_layout`).
- **The container image.** `server/Dockerfile` was built here with Docker 29.9.3 (without the GeoNames
  download: `--build-arg GEONAMES=0`), with two lines added to a scratch copy so the build could reach the
  internet through this session's proxy. The image is 498 MB unpacked (146 MB compressed). It contains
  the three chart engines and psycopg 3.3.10, runs as an unprivileged user, and has no `PORT` or `MC_PORT`
  of its own. Run with `PORT=9000` and both stores on the local PostgreSQL over `sslmode=require`, it
  listened on 9000, Docker's health check reported healthy, and the same browser run through the stand-in
  passed against it, computing a real Jyotish chart, a real Babylonian reading and the chart sphere.

Checked in the second round (2026-12-19), after two reviews of the step:

- Step 4: the export was run from a scratch folder with and without `MC_DATA_DIR`: `runner: 0 rows`
  without, `runner: 3 rows` with. The guide now carries the setting.
- Step 6: the server was started with a wrong database address: the process exited at start with
  `psycopg.OperationalError: connection failed`, so it never answers `/healthz`. The guide now says so.
- A failed read on the runner store left its PostgreSQL connection unusable (the new test failed before the
  fix and passes after it); fixed in `examrunner/db.py`.
- The registry skip now still checks the pivot views on every open (new tests in the profile suite).
- Taken from the reviews, not run: that Cloud Run ignores the image's `HEALTHCHECK`; that Cloud Run's
  writable disk is memory; that guest sign-in has no limit (read in `server/examrunner/app.py`).

Not checked:

- Nothing was deployed. No Vercel, Supabase or Google account was used.
- The container image has not been built or run from the merged code (2026-12-20). It was built and run
  from the hosting branch only (2026-12-13), before storage groups 2 to 4 changed what a chart take stores.
- Whether Vercel's rewrite forwards the request's query string, which `Host` header it sends to the
  container, its time limit and body-size limit for rewrites, and whether it passes the visitor's address
  in `X-Forwarded-For` to an outside address. Cloud Run picks the service by the `Host` header (general
  knowledge, not checked here); step 8's `/api/health` check is the first real test. The stand-in forwards the query string and sets `Host` to the container's.
- Whether the `x-vercel-enable-rewrite-caching: 0` header works when set in `routes`. Vercel's
  documentation shows it in `headers`, which cannot be combined with `routes`, and `routes` is needed to
  read `MC_API_ORIGIN`. Every API answer, and both redirects, already say `Cache-Control: no-store`, and
  Vercel's rewrite caching follows the server's cache headers.
- The whole of `vercel.json` against Vercel's schema (its address was refused from this session). Its
  `routes` were checked: they pass the routes schema and the route normalisation of Vercel's own
  `@vercel/routing-utils` package (version 6.6.2, from npm). The other keys (`framework`,
  `installCommand`, `buildCommand`, `outputDirectory`) were not checked by a tool.
- The image with the GeoNames place list built in (`GEONAMES=1`), its size and its build time.
- How long the container takes to start on the host, and its memory use under real load. Here, sampled
  once a second while one browser went through the whole flow (stores on SQLite, the fixture places
  instead of GeoNames), the container used at most 50 MiB.
- The cost of Cloud Build and of storing the image; whether Google Cloud asks for a card.
- Prices, sleeping and card requirements for Fly.io, Render and Railway; the price of Vercel's container
  runtime.
- The plans your Vercel team and Supabase organisation are on; Vercel's deployment-protection defaults
  for preview addresses.
- Whether Supabase's pause counts the health checks as activity.
- The database size per guest account (each guest creates an account and profile rows; the free database
  is 500 MB).
- The Supabase dashboard and the Cloud Run console: the names of buttons and fields in the steps come from
  Supabase's documentation and from general knowledge of the console, not from opening them.

Measured here, and worth knowing: the profile store (`server/examrunner/pipeline.py`, `ProfileStore.open`)
used to open a new database connection for each use, and each open also re-wrote the whole key registry
(418 statements, each one a trip across the network to a hosted database). The registry write is
skipped when the registry has not changed. The connection is now opened once and kept for the life of the
process on PostgreSQL (SQLite still opens one per use). On a local PostgreSQL, finishing an exam (11 uses of
the store) took about 350 ms (265 to 372 ms over six runs) with a connection per use and about 100 ms with the kept
connection (96 and 120 ms as medians of two runs; about 115 ms on SQLite); `/api/me` took about 35 ms and now
about 15 ms. Saving birth data uses the store 3 times,
finishing an exam 11, the export 4. A hosted database is further away than a local one, so each statement
still pays the distance: that is why the container and the database should sit in one region. If the
database drops the connection, the next use reopens it by itself.

## Trying the layout on your own computer

One command runs the whole local check (the stand-in, the server and the headless browser):

```sh
cd server && python3 -m unittest tests.test_vercel_layout -v
```

To click through it yourself: start the server (`./server/run.sh`), then in a second terminal

```sh
python3 tools/vercel_standin.py --api-origin http://127.0.0.1:8750
```

and open http://127.0.0.1:8080/. Stop each with Ctrl-C.

To run the PostgreSQL tests locally (PostgreSQL's server programs must be installed, for example the
`postgresql-16` package):

```sh
eval "$(tools/local_pg.sh start /tmp/mc-pg --ssl | grep ^export)"
(cd server && python3 -m unittest tests.test_storage tests.test_pg_hosting -v)
(cd modules/profile && python3 -m unittest uprofile.tests.test_durable -v)
UPROFILE_TEST_PG_ALL=1 sh -c 'cd server && python3 -m unittest discover -s tests -t .'   # every test on PostgreSQL
tools/local_pg.sh stop /tmp/mc-pg
```
